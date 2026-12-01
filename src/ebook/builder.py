"""Build a multi-chapter EPUB from a scraped novel manifest.

Replaces the single-chapter ``generator.py``. Reads a manifest plus the
per-chapter Markdown files written by the scraper and produces a proper
EPUB with one XHTML file per chapter, a navigable table of contents,
metadata and an optional cover image.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import markdown
import requests
from ebooklib import epub

from scraper.models import Manifest
from scraper.storage import Storage
from utils.logger import logger


def build_epub(manifest: Manifest, output_path: str, storage: Optional[Storage] = None) -> str:
    """Assemble the EPUB and return its path."""
    storage = storage or Storage()
    novel = manifest.novel

    book = epub.EpubBook()
    book.set_identifier(f"web-scrapling-{novel.slug}")
    book.set_title(novel.title)
    book.set_language("pt-br")
    if novel.author:
        book.add_author(novel.author)

    _add_cover(book, novel.cover_url)

    spine = ["nav"]
    toc = []
    for chapter in sorted(manifest.chapters, key=lambda c: c.index):
        body = _chapter_body(storage, manifest, chapter.index, chapter.title)
        html = markdown.markdown(body or chapter.content, extensions=["extra"])
        item = epub.EpubHtml(
            title=chapter.title,
            file_name=f"chap_{chapter.index + 1:04d}.xhtml",
            lang="pt-br",
        )
        item.content = f"<h1>{chapter.title}</h1>{html}"
        book.add_item(item)
        spine.append(item)
        toc.append(item)

    book.toc = tuple(toc)
    book.spine = spine
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    epub.write_epub(output_path, book, {})
    logger.info("Wrote EPUB with %d chapters to %s", len(manifest.chapters), output_path)
    return output_path


def _chapter_body(storage: Storage, manifest: Manifest, index: int, title: str) -> str:
    """Load a chapter's Markdown from disk, stripping its leading title."""
    path = storage.chapters_dir(manifest.novel) / f"{index + 1:04d}_{_safe(title)}.md"
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return "\n".join(lines).strip()


def _safe(text: str) -> str:
    from scraper.text import slugify

    return slugify(text)


def _add_cover(book: epub.EpubBook, cover_url: Optional[str]) -> None:
    if not cover_url:
        return
    try:
        resp = requests.get(cover_url, timeout=20)
        resp.raise_for_status()
    except Exception as exc:  # noqa: BLE001 - cover is optional
        logger.warning("Could not download cover %s: %s", cover_url, exc)
        return
    ext = Path(cover_url.split("?")[0]).suffix or ".jpg"
    book.set_cover(f"cover{ext}", resp.content)
