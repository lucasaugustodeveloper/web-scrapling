"""Tests for chapter discovery (TOC + next-link fallback)."""
from scraper.adapters.centralnovel import CentralNovelAdapter
from scraper.discovery import discover_chapters
from scraper.models import Page

SERIES_HTML = """
<ul>
  <li class="wp-manga-chapter"><a href="/capitulo-2/">Cap 2</a></li>
  <li class="wp-manga-chapter"><a href="/capitulo-1/">Cap 1</a></li>
</ul>
"""

CH1 = """
<ol class="breadcrumb"><li class="active">Cap 1</li></ol>
<div class="reading-content"><p>one</p></div>
<div class="nav-next"><a href="/capitulo-2/">Next</a></div>
"""
CH2 = """
<ol class="breadcrumb"><li class="active">Cap 2</li></ol>
<div class="reading-content"><p>two</p></div>
"""


class FakeFetcher:
    def __init__(self, pages):
        self.pages = pages

    def fetch(self, url):
        return Page(url=url, content=self.pages[url])


def test_discovers_via_toc():
    fetcher = FakeFetcher({"https://n/": SERIES_HTML})
    refs = discover_chapters(CentralNovelAdapter(), fetcher, "https://n/")
    assert [r.url for r in refs] == ["https://n/capitulo-1/", "https://n/capitulo-2/"]


def test_falls_back_to_next_links():
    pages = {
        "https://n/capitulo-1/": CH1,
        "https://n/capitulo-2/": CH2,
    }
    fetcher = FakeFetcher(pages)
    # An adapter whose TOC always fails, forcing the next-link crawl.
    adapter = CentralNovelAdapter()
    adapter.get_chapter_list = lambda soup, url: None
    refs = discover_chapters(adapter, fetcher, "https://n/capitulo-1/")
    assert [r.url for r in refs] == ["https://n/capitulo-1/", "https://n/capitulo-2/"]
