"""HTTP fetching with retry, rate-limiting and robots.txt respect.

All network access in the project goes through :class:`Fetcher` so the
politeness policy (delay, retries, robots.txt) lives in exactly one place.
"""
from __future__ import annotations

import random
import time
import urllib.robotparser
from typing import Dict, Optional
from urllib.parse import urlparse

import requests

from utils.logger import logger
from .models import Page

_DEFAULT_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)


class FetchError(Exception):
    """Raised when a page cannot be fetched after all retries."""


class Fetcher:
    """Fetch pages politely.

    Parameters
    ----------
    delay: float
        Base delay in seconds between requests to the same host. A random
        jitter of up to 50% is added so requests do not fall into a fixed
        rhythm.
    max_retries: int
        Attempts per URL before giving up (exponential backoff between them).
    respect_robots: bool
        When True, refuse URLs disallowed by the site's robots.txt.
    timeout: float
        Per-request timeout in seconds.
    """

    def __init__(
        self,
        delay: float = 1.0,
        max_retries: int = 3,
        respect_robots: bool = True,
        timeout: float = 20.0,
    ) -> None:
        self.delay = delay
        self.max_retries = max_retries
        self.respect_robots = respect_robots
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({"User-Agent": _DEFAULT_UA})
        self._last_hit: Dict[str, float] = {}
        self._robots: Dict[str, urllib.robotparser.RobotFileParser] = {}

    # -- public ---------------------------------------------------------
    def fetch(self, url: str) -> Page:
        """Fetch a URL and return a Page, honouring politeness rules."""
        if self.respect_robots and not self._allowed(url):
            raise FetchError(f"Blocked by robots.txt: {url}")
        self._throttle(url)

        last_exc: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            try:
                resp = self._session.get(url, timeout=self.timeout)
                if resp.status_code in (429, 500, 502, 503, 504):
                    raise FetchError(f"HTTP {resp.status_code}")
                resp.raise_for_status()
                return Page(url=url, content=resp.text)
            except Exception as exc:  # noqa: BLE001 - re-raised as FetchError
                last_exc = exc
                wait = 2 ** (attempt - 1) + random.random()
                logger.warning(
                    "Fetch attempt %d/%d failed for %s (%s); retrying in %.1fs",
                    attempt, self.max_retries, url, exc, wait,
                )
                time.sleep(wait)
        raise FetchError(f"Failed to fetch {url}: {last_exc}")

    # -- internals ------------------------------------------------------
    def _throttle(self, url: str) -> None:
        host = urlparse(url).netloc
        now = time.monotonic()
        last = self._last_hit.get(host)
        if last is not None:
            wait = self.delay + random.uniform(0, self.delay * 0.5)
            elapsed = now - last
            if elapsed < wait:
                time.sleep(wait - elapsed)
        self._last_hit[host] = time.monotonic()

    def _allowed(self, url: str) -> bool:
        parsed = urlparse(url)
        base = f"{parsed.scheme}://{parsed.netloc}"
        rp = self._robots.get(base)
        if rp is None:
            rp = urllib.robotparser.RobotFileParser()
            rp.set_url(f"{base}/robots.txt")
            try:
                rp.read()
            except Exception as exc:  # noqa: BLE001 - treat as allow-all
                logger.warning("Could not read robots.txt for %s: %s", base, exc)
                rp = None  # type: ignore[assignment]
            self._robots[base] = rp  # type: ignore[assignment]
        if rp is None:
            return True
        return rp.can_fetch(_DEFAULT_UA, url)
