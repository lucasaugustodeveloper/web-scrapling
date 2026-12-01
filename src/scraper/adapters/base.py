"""Base contract for site adapters.

An adapter knows how to turn the HTML of one specific site into the
project's data models. There are two halves to every adapter:

* discovery — find the list of chapters (from a table of contents) and
  follow "next chapter" links as a fallback;
* extraction — pull the title and clean body out of a chapter page, and
  the metadata out of a novel index page.

Implementations receive a parsed BeautifulSoup tree plus the page URL and
return plain data. They never perform network I/O themselves; fetching is
the orchestrator's job.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from bs4 import BeautifulSoup

from ..models import ChapterRef, NovelInfo


class SiteAdapter(ABC):
    """Abstract site adapter.

    Attributes
    ----------
    name: str
        Human-readable adapter name (used in logs).
    domains: List[str]
        Domains this adapter handles, e.g. ``["centralnovel.com"]``.
        Matching is done on the URL's netloc (subdomain-insensitive).
    """

    name: str = "base"
    domains: List[str] = []

    # -- discovery ------------------------------------------------------
    @abstractmethod
    def get_chapter_list(
        self, soup: BeautifulSoup, series_url: str
    ) -> Optional[List[ChapterRef]]:
        """Return the full chapter list from a series/index page.

        Return ``None`` (or an empty list) when the page has no usable
        table of contents; the orchestrator then falls back to following
        "next chapter" links.
        """

    @abstractmethod
    def get_next_chapter_url(
        self, soup: BeautifulSoup, current_url: str
    ) -> Optional[str]:
        """Return the absolute URL of the next chapter, or None at the end."""

    # -- extraction -----------------------------------------------------
    @abstractmethod
    def extract_title(self, soup: BeautifulSoup, page_url: str) -> str:
        """Return the chapter title."""

    @abstractmethod
    def extract_content(self, soup: BeautifulSoup, page_url: str) -> str:
        """Return the chapter body as Markdown."""

    @abstractmethod
    def extract_novel_info(
        self, soup: BeautifulSoup, series_url: str
    ) -> NovelInfo:
        """Return novel metadata from a series/index page."""

    # -- helpers --------------------------------------------------------
    def matches(self, url: str) -> bool:
        """Return True when this adapter claims the given URL."""
        from urllib.parse import urlparse

        netloc = urlparse(url).netloc.lower()
        return any(
            netloc == d or netloc.endswith("." + d) for d in self.domains
        )
