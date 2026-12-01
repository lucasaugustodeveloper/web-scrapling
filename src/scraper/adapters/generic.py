"""Generic fallback adapter.

Used when no site-specific adapter claims a URL. It relies on structural
heuristics rather than fixed selectors:

* content   -> the element with the most paragraph text
* title     -> the first <h1>, else the <title> tag
* chapters  -> links whose text/URL mentions "chapter"/"capitulo"
* next      -> a link whose rel or text says "next"/"próximo"

It will not be perfect on every site, but it produces usable output for
most simple blogs and novel sites, and gives the orchestrator a sensible
fallback for discovery.
"""
from __future__ import annotations

from typing import List, Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from ..html2md import biggest_text_block, element_to_markdown
from ..models import ChapterRef, NovelInfo
from ..text import slugify
from .base import SiteAdapter

_NEXT_WORDS = ("next", "próximo", "proximo", "next chapter", "»")
_CHAPTER_WORDS = ("chapter", "capitulo", "capítulo", "cap")


class GenericAdapter(SiteAdapter):
    name = "generic"
    domains: List[str] = []  # never matches via domain; used as fallback

    def get_chapter_list(
        self, soup: BeautifulSoup, series_url: str
    ) -> Optional[List[ChapterRef]]:
        refs: List[ChapterRef] = []
        seen = set()
        for a in soup.find_all("a", href=True):
            text = a.get_text(strip=True).lower()
            href = a["href"]
            hay = f"{text} {href.lower()}"
            if any(w in hay for w in _CHAPTER_WORDS):
                url = urljoin(series_url, href)
                if url in seen:
                    continue
                seen.add(url)
                refs.append(ChapterRef(url=url, title=a.get_text(strip=True) or None,
                                       index=len(refs)))
        return refs or None

    def get_next_chapter_url(
        self, soup: BeautifulSoup, current_url: str
    ) -> Optional[str]:
        for a in soup.find_all("a", href=True):
            rel = " ".join(a.get("rel", [])).lower()
            text = a.get_text(strip=True).lower()
            if "next" in rel or any(w in text for w in _NEXT_WORDS):
                return urljoin(current_url, a["href"])
        return None

    def extract_title(self, soup: BeautifulSoup, page_url: str) -> str:
        h1 = soup.find("h1")
        if h1 and h1.get_text(strip=True):
            return h1.get_text(strip=True)
        if soup.title and soup.title.string:
            return soup.title.string.strip()
        return page_url

    def extract_content(self, soup: BeautifulSoup, page_url: str) -> str:
        return element_to_markdown(biggest_text_block(soup), page_url)

    def extract_novel_info(
        self, soup: BeautifulSoup, series_url: str
    ) -> NovelInfo:
        title = self.extract_title(soup, series_url)
        img = soup.find("img")
        cover = urljoin(series_url, img["src"]) if img and img.get("src") else None
        return NovelInfo(
            title=title,
            source_url=series_url,
            slug=slugify(title),
            cover_url=cover,
        )
