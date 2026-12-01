"""Command-line interface for the novel scraper.

Usage::

    python -m scraper.cli <series_url> [--output book.epub]
        [--delay 1.0] [--max-chapters 5000] [--no-resume]
        [--no-epub] [--data-dir data]

Scrapes every chapter of the novel at ``series_url``, writes Markdown per
chapter plus a manifest under ``--data-dir``, and (unless ``--no-epub``)
builds the final EPUB at ``--output``.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ebook.builder import build_epub
from utils.logger import logger
from .fetch import Fetcher
from .novel_scraper import NovelScraper
from .storage import Storage


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="scraper.cli",
        description="Scrape a whole novel and build an EPUB.",
    )
    p.add_argument("url", help="Series/index URL of the novel")
    p.add_argument(
        "-o", "--output",
        help="EPUB output path (default: data/<slug>.epub)",
    )
    p.add_argument("--delay", type=float, default=1.0,
                   help="Seconds between requests (default: 1.0)")
    p.add_argument("--max-chapters", type=int, default=5000,
                   help="Safety cap on number of chapters (default: 5000)")
    p.add_argument("--data-dir", default="data",
                   help="Where chapters/manifest are written (default: data)")
    p.add_argument("--no-resume", action="store_true",
                   help="Re-download chapters even if already on disk")
    p.add_argument("--no-epub", action="store_true",
                   help="Skip EPUB generation (scrape only)")
    p.add_argument("--no-robots", action="store_true",
                   help="Ignore robots.txt (use responsibly)")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    storage = Storage(args.data_dir)
    fetcher = Fetcher(delay=args.delay, respect_robots=not args.no_robots)
    scraper = NovelScraper(fetcher=fetcher, storage=storage,
                           max_chapters=args.max_chapters)

    manifest = scraper.scrape_novel(args.url, resume=not args.no_resume)
    if not manifest.chapters:
        logger.error("No chapters were scraped; aborting before EPUB build.")
        return 1

    if args.no_epub:
        logger.info("Skipping EPUB build (--no-epub).")
        return 0

    output = args.output or str(Path(args.data_dir) / f"{manifest.novel.slug}.epub")
    build_epub(manifest, output, storage)
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
