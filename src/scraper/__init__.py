"""Scraper package: models, adapters, discovery, fetching and orchestration."""
from .models import Chapter, ChapterRef, Ebook, Manifest, NovelInfo, Page
from .novel_scraper import NovelScraper

__all__ = [
    "Chapter",
    "ChapterRef",
    "Ebook",
    "Manifest",
    "NovelInfo",
    "NovelScraper",
    "Page",
]
