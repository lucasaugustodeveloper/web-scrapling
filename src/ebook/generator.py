"""Generate EPUB from Markdown.

This module defines a simple command‑line entry point that takes a
Markdown file and an output path, and uses `ebooklib` to create an
EPUB.  For the demo we just wrap the whole Markdown file in a single
chapter.
"""
import sys
from pathlib import Path
from ebooklib import epub


def generate_epub(md_path: str, output_path: str) -> None:
    md = Path(md_path).read_text(encoding="utf-8")
    book = epub.EpubBook()
    book.set_identifier("book1")
    book.set_title("Untitled Book")
    book.set_language("en")

    chapter = epub.EpubHtml(title="Chapter 1", file_name="chap_01.xhtml", lang="en")
    html_body = md.replace("\n", "<br>")
    chapter.content = f"<h1>Chapter 1</h1><p>{html_body}</p>"
    book.add_item(chapter)
    book.toc = (epub.Link("chap_01.xhtml", "Chapter 1", "chap_01"),)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    epub.write_epub(output_path, book, {} )


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: python -m ebook.generator <input.md> <output.epub>")
        sys.exit(1)
    generate_epub(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()

# End of file
