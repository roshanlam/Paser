"""The Paser class: fetch anything, pick a converter, return clean Markdown."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Union
from urllib.parse import urlparse

from ._base import (
    ConversionResult, ConvertOptions, FetchError, PaserError, RobotsDisallowed, StreamInfo, UnsupportedFormat,
)
from .chunking import Chunk, chunk_markdown, rank_chunks
from .converters import DocumentConverter, default_converters, guess_mimetype
from .fetch import (
    DEFAULT_USER_AGENT, BrowserFetcher, FetchResponse, HttpFetcher, RobotsCache, browser_available,
    looks_dynamic, read_local,
)

RENDER_MODES = ("auto", "always", "never")
Source = Union[str, bytes, os.PathLike]


def is_url(value: str) -> bool:
    return urlparse(value).scheme in ("http", "https")


class Paser:
    """Turn any URL, file or byte string into LLM-ready Markdown.

    >>> paser = Paser()
    >>> result = paser.convert("https://example.com")
    >>> print(result.to_markdown())                 # front matter + clean Markdown
    >>> result.relevant("pricing", max_tokens=800)  # only the sections about pricing
    """

    def __init__(
        self,
        *,
        render: str = "auto",
        timeout: float = 20.0,
        user_agent: str = DEFAULT_USER_AGENT,
        headers: Optional[Dict[str, str]] = None,
        respect_robots: bool = True,
        main_content: bool = True,
        include_images: bool = True,
        prefer_markdown: bool = True,
        max_bytes: int = 25 * 1024 * 1024,
    ):
        if render not in RENDER_MODES:
            raise ValueError(f"render must be one of {RENDER_MODES}")
        self.render = render
        self.options = ConvertOptions(main_content=main_content, include_images=include_images)
        self.http = HttpFetcher(timeout=timeout, user_agent=user_agent, headers=headers,
                                max_bytes=max_bytes, prefer_markdown=prefer_markdown)
        self._user_agent = user_agent
        self._timeout = timeout
        self._browser: Optional[BrowserFetcher] = None
        self.robots: Optional[RobotsCache] = RobotsCache(self.http) if respect_robots else None
        self._converters: List[tuple] = []
        for priority, converter in default_converters():
            self.register_converter(converter, priority)

    # -- converters ------------------------------------------------------------

    def register_converter(self, converter: DocumentConverter, priority: float = 0.0) -> None:
        """Add a converter. Lower priority values are tried first; ties keep newest first."""
        self._converters.insert(0, (priority, converter))
        self._converters.sort(key=lambda pc: pc[0])

    # -- public API ----------------------------------------------------------------

    def convert(self, source: Source, **kwargs) -> ConversionResult:
        """Convert a URL, a local path, or raw bytes."""
        if isinstance(source, bytes):
            return self.convert_bytes(source, **kwargs)
        source = os.fspath(source)
        if is_url(source):
            return self.convert_url(source, **kwargs)
        if source.startswith("file://"):
            source = urlparse(source).path
        if Path(source).is_file():
            return self.convert_file(source)
        raise PaserError(f"not a URL or an existing file: {source}")

    def convert_url(self, url: str, render: Optional[str] = None) -> ConversionResult:
        if self.robots is not None and not self.robots.allowed(url):
            raise RobotsDisallowed(f"robots.txt disallows fetching {url}", url=url)
        response = self.fetch(url, render=render)
        if response.status >= 400:
            raise FetchError(f"HTTP {response.status} for {url}", status=response.status, url=url)
        result = self.convert_response(response)
        result.url = result.url or response.url
        return result

    def convert_file(self, path: Union[str, os.PathLike]) -> ConversionResult:
        response = read_local(os.fspath(path))
        result = self.convert_response(response)
        result.metadata.pop("status", None)
        return result

    def convert_bytes(
        self,
        data: bytes,
        *,
        mimetype: Optional[str] = None,
        url: Optional[str] = None,
        charset: Optional[str] = None,
        extension: Optional[str] = None,
    ) -> ConversionResult:
        return self.convert_stream(data, StreamInfo(url=url, mimetype=mimetype, charset=charset, extension=extension))

    def convert_response(self, response: FetchResponse) -> ConversionResult:
        info = StreamInfo(
            url=response.url, mimetype=response.mimetype, charset=response.charset,
            status=response.status, headers=response.headers, rendered=response.rendered,
        )
        result = self.convert_stream(response.content, info)
        result.metadata.setdefault("status", response.status)
        if response.warning:
            result.metadata["warning"] = response.warning
        result.metadata["fetched_with"] = "browser" if response.rendered else (
            "file" if response.url.startswith("file://") else "http")
        return result

    def convert_stream(self, data: bytes, info: StreamInfo) -> ConversionResult:
        mimetype = guess_mimetype(data, info)
        errors = []
        for _, converter in self._converters:
            try:
                if not converter.accepts(data, info, mimetype):
                    continue
                result = converter.convert(data, info, self.options)
            except Exception as exc:  # noqa: BLE001 - try the next converter
                errors.append(f"{converter.name}: {exc}")
                continue
            result.url = result.url or info.url
            if mimetype:
                result.metadata.setdefault("content_type", mimetype)
            return result
        detail = f" ({'; '.join(errors)})" if errors else ""
        raise UnsupportedFormat(f"no converter could handle {mimetype or 'this content'}{detail}")

    # -- fetching ------------------------------------------------------------------

    @property
    def browser(self) -> BrowserFetcher:
        if self._browser is None:
            self._browser = BrowserFetcher(timeout=max(self._timeout, 30), user_agent=self._user_agent)
        return self._browser

    def fetch(self, url: str, render: Optional[str] = None) -> FetchResponse:
        """Fetch a URL, rendering it in a headless browser when needed (or asked)."""
        mode = render or self.render
        if mode == "always":
            try:
                return self.browser.fetch(url)
            except FetchError:
                return self.http.fetch(url)

        response = self.http.fetch(url)
        if mode == "auto" and response.mimetype in ("text/html", "application/xhtml+xml", None) \
                and browser_available():
            blocked = response.status in (403, 429, 503)
            try:
                dynamic = looks_dynamic(response.content.decode(response.charset or "utf-8", "replace"))
            except LookupError:
                dynamic = False
            if blocked or dynamic:
                try:
                    rendered = self.browser.fetch(url)
                    if rendered.status < 400 or blocked:
                        return rendered
                except FetchError as exc:
                    response.warning = f"page looks JavaScript-rendered but {exc}"
        elif mode == "auto" and response.mimetype in ("text/html", None):
            try:
                if looks_dynamic(response.content.decode(response.charset or "utf-8", "replace")):
                    response.warning = ("page looks JavaScript-rendered; install a browser for full content: "
                                        "pip install 'paser[browser]' && playwright install chromium")
            except LookupError:
                pass
        return response

    def site_overview(self, url: str, limit: int = 200) -> str:
        """A map of a site for agents: its llms.txt if published, else URLs from its sitemap."""
        parts = urlparse(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        try:
            resp = self.http.fetch(origin + "/llms.txt", timeout=10)
            if resp.status == 200 and resp.mimetype in ("text/plain", "text/markdown", None):
                text = resp.content.decode(resp.charset or "utf-8", "replace").strip()
                if text and not text.lstrip().lower().startswith(("<!doctype", "<html")):
                    return f"<!-- {origin}/llms.txt -->\n{text}"
        except FetchError:
            pass
        from .crawler import sitemap_urls

        urls = sitemap_urls(self, url, limit=limit)
        if urls:
            lines = "\n".join(f"- {u}" for u in urls)
            return f"# Sitemap of {parts.netloc}\n\n{len(urls)} URLs (first {limit} at most):\n\n{lines}"
        result = self.convert_url(origin + "/")
        internal = [l for l in result.links if l.internal][:limit]
        lines = "\n".join(f"- [{l.text or l.url}]({l.url})" for l in internal)
        return f"# Links on the home page of {parts.netloc}\n\n{lines}"

    @staticmethod
    def search(results: Iterable[ConversionResult], query: str, max_tokens: int = 3000,
               chunk_tokens: int = 500) -> List[Chunk]:
        """Rank sections across several pages against a query; best first, within a token budget."""
        chunks: List[Chunk] = []
        for result in results:
            chunks.extend(chunk_markdown(result.markdown, max_tokens=chunk_tokens, source=result.url, merge=False))
        picked, used = [], 0
        for chunk in rank_chunks(chunks, query):
            if chunk.score <= 0:
                break
            if used + chunk.tokens > max_tokens:
                continue
            picked.append(chunk)
            used += chunk.tokens
        return picked

    def close(self) -> None:
        if self._browser is not None:
            self._browser.close()
        self.http.close()

    def __enter__(self) -> "Paser":
        return self

    def __exit__(self, *exc) -> None:
        self.close()


def convert(source: Source, **kwargs) -> ConversionResult:
    """One-shot helper: `paser.convert("https://example.com").markdown`."""
    with Paser(**kwargs) as paser:
        return paser.convert(source)
