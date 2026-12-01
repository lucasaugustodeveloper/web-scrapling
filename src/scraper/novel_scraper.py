"""Orchestrates a full novel scrape.

Ties together the adapter registry, the fetcher, chapter discovery and
storage into a single :class:`NovelScraper`. Supports resuming an
interrupted run: chapters already on disk are skipped, and the manifest is
rewritten at the end from whatever is present.
"""
from __future__ import annotations

from typing import List, Optional

import bs4

from utils.logger import logger
from .adapters import find_adapter
from .discovery import discover_chapters
from .fetch import Fetcher
from .models import Chapter, ChapterRef, Manifest, NovelInfo
from .storage import Storage


class NovelScraper:
    """Scrape every chapter of a novel and record a manifest.

    Parameters
    ----------
    fetcher:
        The HTTP layer (carries delay/retry/robots policy).
    storage:
        Where chapters and the manifest are written.
    max_chapters:
        Safety cap on the number of chapters.
    """

    def __init__(
        self,
        fetcher: Optional[Fetcher] = None,
        storage: Optional[Storage] = None,
        max_chapters: int = 5000,
    ) -> None:
        self.fetcher = fetcher or Fetcher()
        self.storage = storage or Storage()
        self.max_chapters = max_chapters

    # -- public API -----------------------------------------------------
    def scrape_novel(self, series_url: str, resume: bool = True) -> Manifest:
        """Scrape a whole novel and return its manifest."""
        adapter = find_adapter(series_url)
        logger.info("Using adapter '%s' for %s", adapter.name, series_url)

        novel = self._load_novel_info(adapter, series_url)
        refs = discover_chapters(adapter, self.fetcher, series_url, self.max_chapters)
        chapters = self._scrape_chapters(adapter, novel, refs, resume)

        manifest = Manifest(novel=novel, chapters=chapters)
        self.storage.save_manifest(manifest)
        logger.info(
            "Done: %d chapters for '%s' -> %s",
            len(chapters), novel.title, self.storage.novel_dir(novel),
        )
        return manifest

    # -- internals ------------------------------------------------------
    def _load_novel_info(self, adapter, series_url: str) -> NovelInfo:
        page = self.fetcher.fetch(series_url)
        soup = bs4.BeautifulSoup(page.content, "lxml")
        return adapter.extract_novel_info(soup, series_url)

    def _scrape_chapters(
        self,
        adapter,
        novel: NovelInfo,
        refs: List[ChapterRef],
        resume: bool,
    ) -> List[Chapter]:
        chapters: List[Chapter] = []
        total = len(refs)
        for ref in refs:
            if resume and self.storage.has_chapter(novel, ref.index, ref.title or "chapter"):
                logger.info("[%d/%d] already have %s", ref.index + 1, total, ref.url)
                chapters.append(self._chapter_from_disk(novel, ref))
                continue
            try:
                chapter = self._scrape_one(adapter, ref)
            except Exception as exc:  # noqa: BLE001 - keep going on failure
                logger.error("Failed chapter %s: %s", ref.url, exc)
                continue
            self.storage.save_chapter(novel, chapter)
            chapters.append(chapter)
            logger.info("[%d/%d] scraped %s", ref.index + 1, total, chapter.title)
        chapters.sort(key=lambda c: c.index)
        return chapters

    def _scrape_one(self, adapter, ref: ChapterRef) -> Chapter:
        page = self.fetcher.fetch(ref.url)
        soup = bs4.BeautifulSoup(page.content, "lxml")
        title = adapter.extract_title(soup, ref.url) or ref.title or f"Chapter {ref.index + 1}"
        content = adapter.extract_content(soup, ref.url)
        return Chapter(
            title=title,
            content=content,
            index=ref.index,
            source_url=ref.url,
        )

    def _chapter_from_disk(self, novel: NovelInfo, ref: ChapterRef) -> Chapter:
        title = ref.title or f"Chapter {ref.index + 1}"
        return Chapter(title=title, content="", index=ref.index, source_url=ref.url)
