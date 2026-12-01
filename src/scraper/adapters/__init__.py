"""Site adapters for the scraper.

Each supported site has an adapter implementing :class:`SiteAdapter`.
Use :func:`registry.find_adapter` to resolve the right adapter for a URL.
"""
from .base import SiteAdapter
from .generic import GenericAdapter
from .registry import find_adapter, register_adapter

__all__ = [
    "SiteAdapter",
    "GenericAdapter",
    "find_adapter",
    "register_adapter",
]
