"""Concurrent, polite site crawler that yields clean Markdown pages."""

from __future__ import annotations

import os
import re
import threading
import time
import xml.etree.ElementTree as ET
from collections import deque
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass
from typing import TYPE_CHECKING, Dict, Iterable, Iterator, List, Optional, Set, Tuple
from urllib.parse import parse_qsl, urlencode, urldefrag, urlparse, urlunparse

from ._base import ConversionResult, FetchError
from .html import host_key

if TYPE_CHECKING:
    from .core import Paser

SKIP_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico", ".bmp", ".tif", ".tiff", ".avif",
    ".mp3", ".mp4", ".m4a", ".wav", ".ogg", ".webm", ".mov", ".avi", ".mkv",
    ".zip", ".gz", ".tgz", ".bz2", ".7z", ".rar", ".tar", ".dmg", ".exe", ".msi", ".apk", ".iso", ".bin",
    ".css", ".js", ".mjs", ".map", ".woff", ".woff2", ".ttf", ".otf", ".eot",
}
_TRACKING = re.compile(r"^(utm_\w+|fbclid|gclid|mc_cid|mc_eid|ref_src|_ga)$", re.I)


def normalize_url(url: str) -> str:
    """Canonical form used to avoid crawling the same page twice."""
    url = urldefrag(url)[0]
    p = urlparse(url)
    scheme, host = p.scheme.lower(), (p.hostname or "").lower()
    port = f":{p.port}" if p.port and not (scheme == "http" and p.port == 80 or scheme == "https" and p.port == 443) else ""
    query = urlencode([(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not _TRACKING.match(k)])
    return urlunparse((scheme, host + port, p.path or "/", "", query, ""))


@dataclass
class CrawlResult:
    url: str
    depth: int
    result: Optional[ConversionResult] = None
    error: Optional[str] = None

    @property
    def ok(self) -> bool:
        return self.result is not None


class Crawler:
    """Breadth-first crawl from one or more start URLs.

    >>> for page in Crawler(Paser(), max_pages=20).crawl("https://docs.example.com/"):
    ...     print(page.url, page.result.title if page.ok else page.error)
    """

    def __init__(
        self,
        paser: "Paser",
        *,
        max_pages: int = 50,
        max_depth: int = 2,
        same_domain: bool = True,
        include: Optional[str] = None,
        exclude: Optional[str] = None,
        concurrency: int = 4,
        use_sitemap: bool = False,
        delay: float = 0.0,
        stay_under_path: bool = False,
    ):
        self.paser = paser
        self.max_pages = max_pages
        self.max_depth = max_depth
        self.same_domain = same_domain
        self.include = re.compile(include) if include else None
        self.exclude = re.compile(exclude) if exclude else None
        self.concurrency = max(1, concurrency)
        self.use_sitemap = use_sitemap
        self.delay = delay
        self.stay_under_path = stay_under_path
        self._hosts: Set[str] = set()
        self._prefixes: List[str] = []
        self._last_hit: Dict[str, float] = {}
        self._lock = threading.Lock()

    def should_follow(self, url: str) -> bool:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if os.path.splitext(p.path)[1].lower() in SKIP_EXTENSIONS:
            return False
        if self.same_domain and host_key(url) not in self._hosts:
            return False
        if self.stay_under_path and not any(url.startswith(prefix) for prefix in self._prefixes):
            return False
        if self.include and not self.include.search(url):
            return False
        if self.exclude and self.exclude.search(url):
            return False
        return True

    def _wait_turn(self, url: str) -> None:
        delay = self.delay
        if self.paser.robots is not None:
            delay = max(delay, self.paser.robots.crawl_delay(url) or 0.0)
        if delay <= 0:
            return
        host = host_key(url)
        while True:
            with self._lock:
                now = time.monotonic()
                ready = self._last_hit.get(host, 0.0) + delay
                if now >= ready:
                    self._last_hit[host] = now
                    return
            time.sleep(ready - now)

    def _fetch(self, url: str) -> ConversionResult:
        self._wait_turn(url)
        return self.paser.convert_url(url)

    def crawl(self, *start_urls: str) -> Iterator[CrawlResult]:
        starts = [normalize_url(u) for u in start_urls]
        self._hosts = {host_key(u) for u in starts}
        self._prefixes = [u.rsplit("/", 1)[0] + "/" for u in starts]
        seen: Set[str] = set(starts)
        frontier: deque = deque((u, 0) for u in starts)
        if self.use_sitemap:
            for start in starts:
                for url in sitemap_urls(self.paser, start, limit=self.max_pages * 2):
                    n = normalize_url(url)
                    if n not in seen and self.should_follow(n):
                        seen.add(n)
                        frontier.append((n, 1))

        submitted = 0
        pool = ThreadPoolExecutor(max_workers=self.concurrency)
        pending: Dict[Future, Tuple[str, int]] = {}
        try:
            while frontier or pending:
                while frontier and len(pending) < self.concurrency and submitted < self.max_pages:
                    url, depth = frontier.popleft()
                    pending[pool.submit(self._fetch, url)] = (url, depth)
                    submitted += 1
                if not pending:
                    break
                done, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in done:
                    url, depth = pending.pop(future)
                    try:
                        result = future.result()
                    except Exception as exc:  # noqa: BLE001 - reported per page
                        yield CrawlResult(url, depth, error=str(exc))
                        continue
                    if depth == 0 and result.url:  # follow the site across a redirect (e.g. to www.)
                        self._hosts.add(host_key(result.url))
                    if depth < self.max_depth:
                        for link in result.links:
                            n = normalize_url(link.url)
                            if n not in seen and self.should_follow(n):
                                seen.add(n)
                                frontier.append((n, depth + 1))
                    yield CrawlResult(url, depth, result=result)
        finally:
            pool.shutdown(wait=False, cancel_futures=True)


def _parse_sitemap(data: bytes) -> Tuple[List[str], List[str]]:
    """Return (page_urls, nested_sitemap_urls)."""
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return [], []
    pages, nested = [], []
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1] == "loc" and el.text:
            parent_is_index = root.tag.rsplit("}", 1)[-1] == "sitemapindex"
            (nested if parent_is_index else pages).append(el.text.strip())
    return pages, nested


def sitemap_urls(paser: "Paser", url: str, limit: int = 500) -> List[str]:
    """Page URLs listed in the site's sitemap(s) (from robots.txt, else /sitemap.xml)."""
    p = urlparse(url)
    origin = f"{p.scheme}://{p.netloc}"
    queue: List[str] = []
    if paser.robots is not None:
        queue.extend(paser.robots.sitemaps(url))
    if not queue:
        queue.append(origin + "/sitemap.xml")
    found: List[str] = []
    visited: Set[str] = set()
    while queue and len(found) < limit and len(visited) < 20:
        sm = queue.pop(0)
        if sm in visited:
            continue
        visited.add(sm)
        try:
            resp = paser.http.fetch(sm, timeout=15)
        except FetchError:
            continue
        if resp.status != 200:
            continue
        data = resp.content
        if sm.endswith(".gz") or data[:2] == b"\x1f\x8b":
            import gzip

            try:
                data = gzip.decompress(data)
            except OSError:
                continue
        pages, nested = _parse_sitemap(data)
        found.extend(pages[: limit - len(found)])
        queue.extend(nested)
    return found


def crawl(start_urls: Iterable[str], **kwargs) -> List[CrawlResult]:
    """One-shot helper: crawl and return every page. Paser options go in `paser_options`."""
    from .core import Paser

    with Paser(**kwargs.pop("paser_options", {})) as paser:
        return list(Crawler(paser, **kwargs).crawl(*start_urls))
