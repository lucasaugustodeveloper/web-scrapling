"""Simple crawler that fetches a URL and outputs Markdown.

The current implementation is intentionally minimal; it fetches the
raw HTML and uses BeautifulSoup to extract the body text.  The output
is written to stdout so the wrapper script can redirect it.
"""
import sys
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import requests

from .models import Page


def fetch_page(url: str) -> Page:
    response = requests.get(url)
    response.raise_for_status()
    return Page(url=url, content=response.text)


def extract_text(page: Page) -> str:
    soup = BeautifulSoup(page.content, "lxml")
    body = soup.body or soup
    # Simple transformation: heading + paragraph
    title = body.find("h1") or page.url
    title_text = title.get_text(strip=True) if hasattr(title, "get_text") else title
    paragraphs = [p.get_text(strip=True) for p in body.find_all("p")]
    markdown = f"# {title_text}\n\n" + "\n\n".join(paragraphs)
    return markdown


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python -m scraper.crawler <url>")
        sys.exit(1)
    url = sys.argv[1]
    page = fetch_page(url)
    md = extract_text(page)
    print(md)


if __name__ == "__main__":
    main()

# End of file
