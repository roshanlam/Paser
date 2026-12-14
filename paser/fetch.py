"""Fetching: plain HTTP, headless-browser rendering for JavaScript pages, and robots.txt."""

from __future__ import annotations

import importlib.util
import mimetypes
import os
import queue
import re
import threading
from concurrent.futures import Future
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from urllib import robotparser
from urllib.parse import urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ._base import FetchError

__version__ = "0.2.0"
DEFAULT_USER_AGENT = f"Mozilla/5.0 (compatible; Paser/{__version__}; +https://github.com/roshanlam/Parser)"
ROBOTS_AGENT = "Paser"

# Ask for Markdown first: sites that serve it ("markdown for agents") give the cleanest result.
ACCEPT_MARKDOWN = "text/markdown;q=1.0, text/html;q=0.9, application/xhtml+xml;q=0.9, */*;q=0.8"
ACCEPT_HTML = "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8"


@dataclass
class FetchResponse:
    url: str
    status: int
    content: bytes
    headers: Dict[str, str] = field(default_factory=dict)  # lower-cased keys
    rendered: bool = False
    warning: Optional[str] = None

    @property
    def mimetype(self) -> Optional[str]:
        ctype = self.headers.get("content-type")
        return ctype.split(";")[0].strip().lower() if ctype else None

    @property
    def charset(self) -> Optional[str]:
        m = re.search(r"charset=([\w.:-]+)", self.headers.get("content-type", ""), re.I)
        return m.group(1).strip("\"'") if m else None


def read_local(path: str) -> FetchResponse:
    with open(path, "rb") as fh:
        data = fh.read()
    mimetype, _ = mimetypes.guess_type(path)
    headers = {"content-type": mimetype} if mimetype else {}
    return FetchResponse(url="file://" + os.path.abspath(path), status=200, content=data, headers=headers)


class HttpFetcher:
    """requests-based fetcher with retries, a size cap and connection pooling."""

    def __init__(
        self,
        *,
        timeout: float = 20.0,
        user_agent: str = DEFAULT_USER_AGENT,
        headers: Optional[Dict[str, str]] = None,
        max_bytes: int = 25 * 1024 * 1024,
        retries: int = 2,
        prefer_markdown: bool = True,
    ):
        self.timeout = timeout
        self.max_bytes = max_bytes
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": user_agent,
            "Accept": ACCEPT_MARKDOWN if prefer_markdown else ACCEPT_HTML,
            "Accept-Language": "en-US,en;q=0.8,*;q=0.5",
        })
        if headers:
            self.session.headers.update(headers)
        retry = Retry(
            total=retries, backoff_factor=0.5, status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET", "HEAD"), respect_retry_after_header=True, raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry, pool_connections=32, pool_maxsize=32)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def fetch(self, url: str, timeout: Optional[float] = None) -> FetchResponse:
        try:
            with self.session.get(url, timeout=timeout or self.timeout, stream=True) as resp:
                chunks, size = [], 0
                for chunk in resp.iter_content(64 * 1024):
                    chunks.append(chunk)
                    size += len(chunk)
                    if size > self.max_bytes:
                        raise FetchError(f"response larger than {self.max_bytes} bytes", url=url)
                return FetchResponse(
                    url=resp.url,
                    status=resp.status_code,
                    content=b"".join(chunks),
                    headers={k.lower(): v for k, v in resp.headers.items()},
                )
        except requests.RequestException as exc:
            raise FetchError(f"could not fetch {url}: {exc}", url=url) from exc

    def close(self) -> None:
        self.session.close()


def browser_available() -> bool:
    return importlib.util.find_spec("playwright") is not None


class BrowserFetcher:
    """Renders pages in headless Chromium (Playwright).

    Playwright's sync API is bound to the thread that started it, so one worker
    thread owns the browser and every caller hands it work through a queue. That
    makes this safe to use from many crawler threads and from inside asyncio apps.
    """

    def __init__(self, *, timeout: float = 30.0, user_agent: str = DEFAULT_USER_AGENT,
                 network_idle_timeout: float = 8.0):
        self.timeout = timeout
        self.user_agent = user_agent
        self.network_idle_timeout = network_idle_timeout
        self._jobs: "queue.Queue" = queue.Queue()
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        self._startup_error: Optional[BaseException] = None

    def _ensure_started(self) -> None:
        with self._lock:
            if self._thread is None:
                self._thread = threading.Thread(target=self._run, name="paser-browser", daemon=True)
                self._thread.start()

    def _run(self) -> None:
        try:
            from playwright.sync_api import sync_playwright

            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True)
                context = browser.new_context(user_agent=self.user_agent, java_script_enabled=True)
                while True:
                    job = self._jobs.get()
                    if job is None:
                        break
                    url, future = job
                    if not future.set_running_or_notify_cancel():
                        continue
                    try:
                        future.set_result(self._render(context, url))
                    except BaseException as exc:  # noqa: BLE001 - forwarded to the caller
                        future.set_exception(exc)
                context.close()
                browser.close()
        except BaseException as exc:  # noqa: BLE001
            self._startup_error = exc
            while True:  # fail anything still waiting
                try:
                    job = self._jobs.get_nowait()
                except queue.Empty:
                    break
                if job is not None and job[1].set_running_or_notify_cancel():
                    job[1].set_exception(exc)

    def _render(self, context, url: str) -> FetchResponse:
        from playwright.sync_api import TimeoutError as PlaywrightTimeout

        page = context.new_page()
        try:
            response = page.goto(url, wait_until="domcontentloaded", timeout=self.timeout * 1000)
            try:
                page.wait_for_load_state("networkidle", timeout=self.network_idle_timeout * 1000)
            except PlaywrightTimeout:
                pass
            # Scroll once to trigger lazy-loaded content.
            try:
                page.evaluate("window.scrollTo(0, document.body ? document.body.scrollHeight : 0)")
                page.wait_for_timeout(300)
            except Exception:  # noqa: BLE001
                pass
            html = page.content()
            headers = {k.lower(): v for k, v in (response.all_headers() if response else {}).items()}
            headers["content-type"] = "text/html; charset=utf-8"
            return FetchResponse(
                url=page.url, status=response.status if response else 200,
                content=html.encode("utf-8"), headers=headers, rendered=True,
            )
        finally:
            page.close()

    def fetch(self, url: str) -> FetchResponse:
        if self._startup_error is not None:
            error = str(self._startup_error)
            if "Executable doesn't exist" in error:
                error = "Chromium is not installed; run: playwright install chromium"
            raise FetchError(f"headless browser unavailable: {error.splitlines()[0]}", url=url)
        self._ensure_started()
        future: Future = Future()
        self._jobs.put((url, future))
        try:
            return future.result(timeout=self.timeout + self.network_idle_timeout + 15)
        except FetchError:
            raise
        except Exception as exc:  # noqa: BLE001
            message = str(exc).splitlines()[0]
            if "Executable doesn't exist" in str(exc):
                message = "Chromium is not installed; run: playwright install chromium"
            raise FetchError(f"browser could not render {url}: {message}", url=url) from exc

    def close(self) -> None:
        if self._thread is not None:
            self._jobs.put(None)
            self._thread.join(timeout=10)
            self._thread = None


_SPA_ROOT = re.compile(r"""<div[^>]+id=["'](?:root|app|__next|__nuxt|svelte|q-app)["'][^>]*>\s*</div>""", re.I)
_NEEDS_JS = re.compile(r"(enable|turn on|requires?)\s+javascript|javascript\s+(is\s+)?(required|disabled)", re.I)


def looks_dynamic(html: str) -> bool:
    """Guess whether a page needs JavaScript to show its content."""
    from bs4 import BeautifulSoup

    if _SPA_ROOT.search(html):
        return True
    soup = BeautifulSoup(html, "html.parser")
    body = soup.body
    if body is None:
        return bool(soup.find("script"))
    has_scripts = soup.find("script") is not None
    noscript = " ".join(n.get_text(" ", strip=True) for n in body.find_all("noscript"))
    for el in body.find_all(["script", "style", "noscript", "template", "svg"]):
        el.decompose()
    text_len = len(body.get_text(" ", strip=True))
    if has_scripts and text_len < 250:
        return True
    if _NEEDS_JS.search(noscript) and text_len < 1000:
        return True
    return False


class RobotsCache:
    """Caches robots.txt per origin. Unreachable or missing robots.txt means everything is allowed."""

    def __init__(self, fetcher: HttpFetcher, agent: str = ROBOTS_AGENT):
        self.fetcher = fetcher
        self.agent = agent
        self._cache: Dict[str, Optional[robotparser.RobotFileParser]] = {}
        self._lock = threading.Lock()

    def _parser(self, url: str) -> Optional[robotparser.RobotFileParser]:
        parts = urlparse(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        with self._lock:
            if origin in self._cache:
                return self._cache[origin]
        parser: Optional[robotparser.RobotFileParser] = None
        try:
            resp = self.fetcher.fetch(origin + "/robots.txt", timeout=10)
            if resp.status == 200 and (resp.mimetype or "text/plain").startswith("text/plain"):
                parser = robotparser.RobotFileParser()
                parser.parse(resp.content.decode("utf-8", "replace").splitlines())
        except FetchError:
            parser = None
        with self._lock:
            self._cache[origin] = parser
        return parser

    def allowed(self, url: str) -> bool:
        if not url.startswith(("http://", "https://")):
            return True
        parser = self._parser(url)
        return True if parser is None else parser.can_fetch(self.agent, url)

    def crawl_delay(self, url: str) -> Optional[float]:
        parser = self._parser(url)
        delay = parser.crawl_delay(self.agent) if parser else None
        return float(delay) if delay else None

    def sitemaps(self, url: str) -> List[str]:
        parser = self._parser(url)
        return list(parser.site_maps() or []) if parser else []
