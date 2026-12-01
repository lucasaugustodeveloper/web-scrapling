"""Tests for the adapter registry and text utilities."""
from scraper.adapters import find_adapter
from scraper.adapters.centralnovel import CentralNovelAdapter
from scraper.adapters.generic import GenericAdapter
from scraper.text import slugify


class TestRegistry:
    def test_centralnovel_resolves_to_specific_adapter(self):
        a = find_adapter("https://centralnovel.com/series/devourer/")
        assert isinstance(a, CentralNovelAdapter)

    def test_unknown_site_falls_back_to_generic(self):
        a = find_adapter("https://some-unknown-site.example/novel")
        assert isinstance(a, GenericAdapter)


class TestSlugify:
    def test_accents_and_spaces(self):
        assert slugify("Dual Cultivation – Capítulo 215") == "dual_cultivation_capitulo_215"

    def test_empty_falls_back(self):
        assert slugify("!!!") == "novel"

    def test_collapses_underscores(self):
        assert slugify("a   b___c") == "a_b_c"
