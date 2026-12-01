"""Text utilities shared across the scraper."""
from __future__ import annotations

import re
import unicodedata


def slugify(text: str) -> str:
    """Return a filesystem-safe slug for arbitrary text.

    Accents are stripped, everything non-alphanumeric becomes an
    underscore, and runs of underscores collapse to one. Falls back to
    ``"novel"`` for empty input.
    """
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-z0-9]+", "_", text.lower())
    return re.sub(r"_+", "_", text).strip("_") or "novel"
