"""Chapter discovery.

Given a series/index URL, produce the ordered list of chapter references.
Two strategies are combined:

1. Table of contents — the adapter extracts the full chapter list from the
   index page. This is fast and reliable when available.
2. Next-link crawl — when no TOC is found, follow "next chapter" links from
   the first chapter until the chain ends. Slower (one request per chapter)
   but works on sites without an index.
"""
from __future__ import annotations

from typing import List, Optional

from utils.logger import logger
from .adapters.base import SiteAdapter
from .fetch import Fetcher
from .models import ChapterRef, Page

import bs4


def discover_chapters(
    adapter: SiteAdapter,
    fetcher: Fetcher,
    series_url: str,
    max_chapters: int = 5000,
) -> List[ChapterRef]:
    """Return the ordered chapter list for a novel.

    Tries the adapter's table-of-contents first; falls back to crawling
    "next chapter" links. The result is de-duplicated by URL and truncated
    to ``max_chapters``.
    """
    refs = _from_toc(adapter, fetcher, series_url)
    if refs:
        logger.info("Discovered %d chapters via table of contents", len(refs))
        return refs[:max_chapters]

    logger.info("No table of contents; falling back to next-link crawl")
    return _from_next_links(adapter, fetcher, series_url, max_chapters)


def _from_toc(
    adapter: SiteAdapter, fetcher: Fetcher, series_url: str
) -> Optional[List[ChapterRef]]:
    page = fetcher.fetch(series_url)
    soup = bs4.BeautifulSoup(page.content, "lxml")
    refs = adapter.get_chapter_list(soup, series_url)
    if not refs:
        return None
    # De-duplicate preserving order, then re-index.
    seen = set()
    out: List[ChapterRef] = []
    for ref in refs:
        if ref.url in seen:
            continue
        seen.add(ref.url)
        ref.index = len(out)
        out.append(ref)
    return out


def _from_next_links(
    adapter: SiteAdapter,
    fetcher: Fetcher,
    start_url: str,
    max_chapters: int,
) -> List[ChapterRef]:
    refs: List[ChapterRef] = []
    seen = set()
    url: Optional[str] = start_url
    while url and url not in seen and len(refs) < max_chapters:
        seen.add(url)
        page: Page = fetcher.fetch(url)
        soup = bs4.BeautifulSoup(page.content, "lxml")
        title = adapter.extract_title(soup, url)
        refs.append(ChapterRef(url=url, title=title, index=len(refs)))
        url = adapter.get_next_chapter_url(soup, url)
    logger.info("Discovered %d chapters via next-link crawl", len(refs))
    return refs
