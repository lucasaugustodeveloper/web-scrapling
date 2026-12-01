"""Data models for the scraper.

These are dataclasses used by the crawler, the discovery layer, the
orchestrator and the ebook builder.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import List, Optional


@dataclass
class Page:
    """A downloaded HTML page.

    Attributes
    ----------
    url: str
        The requested URL.
    content: str
        Raw HTML content.
    """
    url: str
    content: str


@dataclass
class ChapterRef:
    """A reference to a chapter before it is downloaded.

    Attributes
    ----------
    url: str
        Absolute URL of the chapter page.
    title: Optional[str]
        Chapter title if known from the index, else None.
    index: int
        Position in reading order (0-based).
    """
    url: str
    title: Optional[str]
    index: int


@dataclass
class Chapter:
    """A downloaded chapter.

    Attributes
    ----------
    title: str
        Chapter title.
    content: str
        Chapter body as Markdown.
    index: int
        Position in reading order (0-based).
    source_url: str
        Where the chapter was scraped from.
    images: List[str]
        Image URLs found in the chapter body.
    """
    title: str
    content: str
    index: int
    source_url: str
    images: List[str] = field(default_factory=list)


@dataclass
class NovelInfo:
    """Metadata about the whole novel.

    Attributes
    ----------
    title: str
        Novel title.
    author: Optional[str]
        Author name, if available.
    cover_url: Optional[str]
        Cover image URL, if available.
    synopsis: Optional[str]
        Novel synopsis, if available.
    source_url: str
        The index/series page the novel was scraped from.
    slug: str
        Filesystem-safe slug derived from the title.
    """
    title: str
    source_url: str
    slug: str
    author: Optional[str] = None
    cover_url: Optional[str] = None
    synopsis: Optional[str] = None


@dataclass
class Manifest:
    """On-disk manifest describing a scraped novel.

    Written to ``data/<slug>/manifest.json`` and consumed by the ebook
    builder to assemble the final EPUB.
    """
    novel: NovelInfo
    chapters: List[Chapter] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "novel": asdict(self.novel),
            "chapters": [asdict(c) for c in self.chapters],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Manifest":
        return cls(
            novel=NovelInfo(**data["novel"]),
            chapters=[Chapter(**c) for c in data.get("chapters", [])],
        )


@dataclass
class Ebook:
    """Container for the whole e-book (kept for backwards compatibility)."""
    chapters: List[Chapter]
    metadata: dict = field(default_factory=dict)
