"""Test that the EPUB builder produces a valid, multi-chapter EPUB."""
import zipfile

from ebook.builder import build_epub
from scraper.models import Chapter, Manifest, NovelInfo
from scraper.storage import Storage


def test_build_epub_writes_chapters(tmp_path):
    storage = Storage(tmp_path)
    novel = NovelInfo(title="Devourer", source_url="https://x/", slug="devourer")
    chapters = [
        Chapter(title="Cap 1", content="First body", index=0, source_url="u1"),
        Chapter(title="Cap 2", content="Second body", index=1, source_url="u2"),
    ]
    for c in chapters:
        storage.save_chapter(novel, c)
    manifest = Manifest(novel=novel, chapters=chapters)

    out = tmp_path / "book.epub"
    build_epub(manifest, str(out), storage)

    assert out.exists()
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
        assert any("chap_0001" in n for n in names)
        assert any("chap_0002" in n for n in names)
        body = z.read([n for n in names if "chap_0001" in n][0]).decode()
        assert "First body" in body
