"""Tests for the CentralNovel adapter against saved HTML fixtures."""
from pathlib import Path

import bs4
import pytest

from scraper.adapters.centralnovel import CentralNovelAdapter

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def _soup(name: str):
    return bs4.BeautifulSoup((FIXTURES / name).read_text(encoding="utf-8"), "lxml")


@pytest.fixture
def adapter():
    return CentralNovelAdapter()


class TestDiscovery:
    def test_chapter_list_is_reversed_to_reading_order(self, adapter):
        refs = adapter.get_chapter_list(_soup("centralnovel_series.html"),
                                        "https://centralnovel.com/series/devourer/")
        assert refs is not None
        assert [r.url for r in refs] == [
            "https://centralnovel.com/devourer-capitulo-1/",
            "https://centralnovel.com/devourer-capitulo-2/",
            "https://centralnovel.com/devourer-capitulo-3/",
        ]
        assert [r.index for r in refs] == [0, 1, 2]

    def test_chapter_list_none_when_absent(self, adapter):
        assert adapter.get_chapter_list(_soup("centralnovel_chapter.html"),
                                        "https://x.com/") is None

    def test_next_chapter_url(self, adapter):
        url = adapter.get_next_chapter_url(_soup("centralnovel_chapter.html"),
                                           "https://centralnovel.com/devourer-capitulo-1/")
        assert url == "https://centralnovel.com/devourer-capitulo-2/"

    def test_matches_domain(self, adapter):
        assert adapter.matches("https://centralnovel.com/series/devourer/")
        assert adapter.matches("https://www.centralnovel.com/x")
        assert not adapter.matches("https://example.com/")


class TestExtraction:
    def test_title(self, adapter):
        title = adapter.extract_title(_soup("centralnovel_chapter.html"),
                                      "https://centralnovel.com/devourer-capitulo-1/")
        assert title == "Capítulo 1"

    def test_content_excludes_scripts(self, adapter):
        content = adapter.extract_content(_soup("centralnovel_chapter.html"),
                                          "https://centralnovel.com/devourer-capitulo-1/")
        assert "First paragraph" in content
        assert "Second paragraph" in content
        assert "evil" not in content

    def test_novel_info(self, adapter):
        info = adapter.extract_novel_info(_soup("centralnovel_series.html"),
                                          "https://centralnovel.com/series/devourer/")
        assert info.title == "Devourer"
        assert info.author == "Author Name"
        assert info.cover_url == "https://centralnovel.com/covers/devourer.jpg"
        assert info.synopsis == "A synopsis here."
        assert info.slug == "devourer"
