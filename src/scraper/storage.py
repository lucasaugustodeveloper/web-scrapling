"""Persistence for scraped chapters and novel manifests.

Layout on disk::

    data/<novel-slug>/
        manifest.json
        chapters/
            0001_some_title.md
            0002_another_title.md

The manifest is the single source of truth for the ebook builder. Each
chapter is also written as an individual Markdown file so progress is
resumable and the content can be inspected without rebuilding the book.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from .models import Chapter, Manifest, NovelInfo


class Storage:
    """Read and write scraped novels under a data directory."""

    def __init__(self, root: str | Path = "data") -> None:
        self.root = Path(root)

    # -- paths ----------------------------------------------------------
    def novel_dir(self, novel: NovelInfo) -> Path:
        return self.root / novel.slug

    def chapters_dir(self, novel: NovelInfo) -> Path:
        return self.novel_dir(novel) / "chapters"

    def manifest_path(self, novel: NovelInfo) -> Path:
        return self.novel_dir(novel) / "manifest.json"

    def chapter_path(self, novel: NovelInfo, chapter: Chapter) -> Path:
        from .text import slugify

        name = f"{chapter.index + 1:04d}_{slugify(chapter.title)}.md"
        return self.chapters_dir(novel) / name

    # -- chapters -------------------------------------------------------
    def save_chapter(self, novel: NovelInfo, chapter: Chapter) -> Path:
        """Write one chapter's Markdown and return its path."""
        path = self.chapter_path(novel, chapter)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# {chapter.title}\n\n{chapter.content}\n", encoding="utf-8")
        return path

    def has_chapter(self, novel: NovelInfo, index: int, title: str) -> bool:
        """Return True when a chapter file already exists (for resume)."""
        from .text import slugify

        name = f"{index + 1:04d}_{slugify(title)}.md"
        return (self.chapters_dir(novel) / name).exists()

    # -- manifest -------------------------------------------------------
    def save_manifest(self, manifest: Manifest) -> Path:
        path = self.manifest_path(manifest.novel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(manifest.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return path

    def load_manifest(self, slug: str) -> Optional[Manifest]:
        path = self.root / slug / "manifest.json"
        if not path.exists():
            return None
        return Manifest.from_dict(json.loads(path.read_text(encoding="utf-8")))
