"""Adapter for centralnovel.com.

CentralNovel runs WordPress with the Madara / WP-Manga theme, the de-facto
standard for PT-BR novel scanlation sites. Its markup is stable and well
known:

* series page:    ``/series/<slug>/``
    - chapter list: ``li.wp-manga-chapter > a`` (newest first)
    - title:        ``.post-title h1``
    - cover:        ``.summary_image img`` (data-src or src)
    - synopsis:     ``.summary__content`` / ``#tabmanga .summary_content``
    - author:       ``.author-content a``
* chapter page:   ``/<slug>-capitulo-<n>/``
    - body:         ``.reading-content`` (fallback: ``.text-left``)
    - next link:    ``.next_page`` / ``a[rel=next]`` / ``.nav-next a``

The chapter list on the series page is rendered newest-first, so we reverse
it to get reading order. Some Madara sites lazy-load the chapter list via an
AJAX endpoint (``/ajax/chapters``); if the static list is empty we surface
None so the orchestrator falls back to following "next" links.
"""
from __future__ import annotations

from typing import List, Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from ..html2md import element_to_markdown
from ..models import ChapterRef, NovelInfo
from ..text import slugify
from .base import SiteAdapter

_CONTENT_SELECTORS = [
    ".reading-content",
    ".text-left",
    ".entry-content",
    ".chapter-content",
]
_NEXT_SELECTORS = [
    ".next_page",
    "a[rel='next']",
    ".nav-next a",
    ".next-chapter",
]
_CHAPTER_ITEM = "li.wp-manga-chapter a"


class CentralNovelAdapter(SiteAdapter):
    name = "centralnovel"
    domains = ["centralnovel.com"]

    # -- discovery ------------------------------------------------------
    def get_chapter_list(
        self, soup: BeautifulSoup, series_url: str
    ) -> Optional[List[ChapterRef]]:
        links = soup.select(_CHAPTER_ITEM)
        if not links:
            return None  # let the orchestrator fall back to next-crawling
        refs: List[ChapterRef] = []
        for a in links:  # newest-first on the page; we reverse below
            href = a.get("href")
            if not href:
                continue
            refs.append(
                ChapterRef(
                    url=urljoin(series_url, href),
                    title=a.get_text(strip=True) or None,
                    index=0,
                )
            )
        refs.reverse()  # reading order: oldest first
        for i, ref in enumerate(refs):
            ref.index = i
        return refs

    def get_next_chapter_url(
        self, soup: BeautifulSoup, current_url: str
    ) -> Optional[str]:
        for sel in _NEXT_SELECTORS:
            a = soup.select_one(sel)
            if a and a.get("href"):
                return urljoin(current_url, a["href"])
        return None

    # -- extraction -----------------------------------------------------
    def extract_title(self, soup: BeautifulSoup, page_url: str) -> str:
        for sel in (".breadcrumb li.active", ".c-breadcrumb .active", "h1"):
            el = soup.select_one(sel)
            if el and el.get_text(strip=True):
                return el.get_text(strip=True)
        if soup.title and soup.title.string:
            return soup.title.string.split("-")[0].strip()
        return page_url

    def extract_content(self, soup: BeautifulSoup, page_url: str) -> str:
        for sel in _CONTENT_SELECTORS:
            container = soup.select_one(sel)
            if container:
                text = element_to_markdown(container, page_url)
                if text:
                    return text
        return ""

    def extract_novel_info(
        self, soup: BeautifulSoup, series_url: str
    ) -> NovelInfo:
        title_el = soup.select_one(".post-title h1") or soup.select_one("h1")
        title = title_el.get_text(strip=True) if title_el else series_url

        author = None
        author_el = soup.select_one(".author-content a")
        if author_el:
            author = author_el.get_text(strip=True)

        cover = None
        img = soup.select_one(".summary_image img")
        if img:
            cover = img.get("data-src") or img.get("src")
            if cover:
                cover = urljoin(series_url, cover.strip())

        synopsis = None
        syn_el = soup.select_one(".summary__content") or soup.select_one(
            ".summary_content"
        )
        if syn_el:
            synopsis = syn_el.get_text(" ", strip=True)

        return NovelInfo(
            title=title,
            source_url=series_url,
            slug=slugify(title),
            author=author,
            cover_url=cover,
            synopsis=synopsis,
        )
