"""Tests for chapter/manifest storage (resumability)."""
from scraper.models import Chapter, Manifest, NovelInfo
from scraper.storage import Storage


def _novel():
    return NovelInfo(title="Devourer", source_url="https://x/", slug="devourer")


def _chapter(i=0, title="Capítulo 1"):
    return Chapter(title=title, content="Body text", index=i, source_url="https://x/1")


class TestStorage:
    def test_save_and_detect_chapter(self, tmp_path):
        s = Storage(tmp_path)
        novel, ch = _novel(), _chapter()
        path = s.save_chapter(novel, ch)
        assert path.exists()
        assert path.read_text(encoding="utf-8").startswith("# Capítulo 1")
        assert s.has_chapter(novel, ch.index, ch.title)

    def test_manifest_roundtrip(self, tmp_path):
        s = Storage(tmp_path)
        m = Manifest(novel=_novel(), chapters=[_chapter(0), _chapter(1, "Two")])
        s.save_manifest(m)
        loaded = s.load_manifest("devourer")
        assert loaded is not None
        assert loaded.novel.title == "Devourer"
        assert [c.title for c in loaded.chapters] == ["Capítulo 1", "Two"]

    def test_load_missing_manifest_returns_none(self, tmp_path):
        assert Storage(tmp_path).load_manifest("nope") is None
