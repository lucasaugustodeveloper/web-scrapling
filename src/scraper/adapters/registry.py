"""Adapter registry.

Site adapters self-register here. :func:`find_adapter` resolves the most
specific adapter for a URL, falling back to :class:`GenericAdapter` when no
registered adapter claims the domain.
"""
from __future__ import annotations

from typing import List

from .base import SiteAdapter
from .centralnovel import CentralNovelAdapter
from .generic import GenericAdapter

_REGISTERED: List[SiteAdapter] = []
_GENERIC = GenericAdapter()


def register_adapter(adapter: SiteAdapter) -> None:
    """Register a site adapter (idempotent by adapter name)."""
    if not any(a.name == adapter.name for a in _REGISTERED):
        _REGISTERED.append(adapter)


def find_adapter(url: str) -> SiteAdapter:
    """Return the adapter for a URL, or the generic fallback."""
    for adapter in _REGISTERED:
        if adapter.matches(url):
            return adapter
    return _GENERIC


# Built-in adapters.
register_adapter(CentralNovelAdapter())
