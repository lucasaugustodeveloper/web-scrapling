"""Small HTML-to-Markdown helpers shared by adapters.

The project already depends on the ``markdown`` package for the *reverse*
direction (Markdown -> HTML when building the EPUB). For scraping we need
the opposite: a forgiving HTML fragment -> plain-text/Markdown conversion
good enough for prose chapters. We implement a small targeted converter
instead of adding a dependency, because chapter bodies are mostly
paragraphs, bold/italic and the occasional image/heading.
"""
from __future__ import annotations

from typing import List
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

# Tags whose entire subtree is noise inside a chapter body.
_DROP_TAGS = ["script", "style", "noscript", "iframe", "form", "button"]


def _clean_node(node: Tag) -> None:
    """Remove noise elements in-place from a chapter container."""
    for tag in node.find_all(_DROP_TAGS):
        tag.decompose()
    # Common ad / promo containers.
    for tag in node.find_all(
        class_=lambda c: bool(c) and any(
            k in " ".join(c if isinstance(c, list) else [c]).lower()
            for k in ("ads", "advert", "sharedaddy", "code-block")
        )
    ):
        tag.decompose()


def element_to_markdown(container: Tag, base_url: str) -> str:
    """Convert a chapter container element to Markdown text.

    Paragraphs become blank-line-separated text; <br> becomes a newline;
    headings are kept as ATX headings; images become Markdown images with
    absolute URLs.
    """
    _clean_node(container)

    parts: List[str] = []
    for el in container.descendants:
        if not isinstance(el, Tag):
            continue
        name = el.name.lower()
        if name in ("h1", "h2", "h3", "h4"):
            text = el.get_text(strip=True)
            if text:
                level = int(name[1])
                parts.append("#" * level + " " + text)
        elif name == "p":
            text = _inline_text(el, base_url)
            if text:
                parts.append(text)
        elif name == "img" and not el.find_parent("p"):
            src = el.get("src") or el.get("data-src") or ""
            if src:
                parts.append(f"![]({urljoin(base_url, src)})")

    # Deduplicate while preserving order (nested tags can repeat text).
    seen = set()
    out: List[str] = []
    for p in parts:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return "\n\n".join(out).strip()


def _inline_text(p: Tag, base_url: str) -> str:
    """Render a paragraph's inline content, preserving <br> as newlines."""
    for br in p.find_all("br"):
        br.replace_with("\n")
    for img in p.find_all("img"):
        src = img.get("src") or img.get("data-src") or ""
        img.replace_with(f"![]({urljoin(base_url, src)})" if src else "")
    text = p.get_text()
    lines = [ln.strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln).strip()


def biggest_text_block(soup: BeautifulSoup) -> Tag:
    """Return the element with the most paragraph text (generic fallback)."""
    best = soup.body or soup
    best_len = 0
    for el in soup.find_all(["div", "article", "section", "main"]):
        length = sum(len(p.get_text()) for p in el.find_all("p"))
        if length > best_len:
            best_len = length
            best = el
    return best
