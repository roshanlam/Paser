"""Adapters: each tool turns (html_bytes, url) into text, configured for its best main-content mode.

`extract(html, url)` is used on identical snapshots (fair extraction comparison).
`fetch(url)` uses the tool's own fetcher where it has one (live test, incl. JavaScript pages).
`query(html, url, q)` is the tool's own query-focused mode, where one exists.
"""

from __future__ import annotations

import asyncio
import io
import os
import threading
import time
import warnings

import requests

warnings.filterwarnings("ignore")
os.environ.setdefault("CRAWL4AI_NO_CLOUD_NOTICE", "1")

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def http_get(url: str) -> bytes:
    return requests.get(url, headers={"User-Agent": UA}, timeout=30).content


class Tool:
    name = ""
    kind = ""  # "markdown" or "plain text"
    main_content = False  # does it try to isolate the main content?
    own_fetcher = False
    own_query = False

    def extract(self, html: bytes, url: str) -> str:
        raise NotImplementedError

    def fetch(self, url: str) -> str:
        return self.extract(http_get(url), url)

    def query(self, html: bytes, url: str, q: str, budget_tokens: int) -> str:
        raise NotImplementedError


# ---------------------------------------------------------------------------

class PaserTool(Tool):
    name, kind, main_content, own_fetcher, own_query = "paser", "markdown", True, True, True

    def __init__(self):
        from paser import Paser

        self.p = Paser(render="never", respect_robots=False)
        self.live = Paser(render="auto", respect_robots=False)

    def extract(self, html, url):
        return self.p.convert_bytes(html, mimetype="text/html", url=url).markdown

    def fetch(self, url):
        return self.live.convert_url(url).markdown

    def query(self, html, url, q, budget_tokens):
        return self.p.convert_bytes(html, mimetype="text/html", url=url).relevant(q, budget_tokens)


class MarkItDownTool(Tool):
    name, kind, main_content, own_fetcher = "markitdown", "markdown", False, True

    def __init__(self):
        from markitdown import MarkItDown

        self.md = MarkItDown()

    def extract(self, html, url):
        from markitdown import StreamInfo

        res = self.md.convert_stream(io.BytesIO(html), stream_info=StreamInfo(
            mimetype="text/html", extension=".html", url=url, charset="utf-8"))
        return res.markdown

    def fetch(self, url):
        return self.md.convert(url).markdown


class TrafilaturaTool(Tool):
    name, kind, main_content, own_fetcher = "trafilatura", "markdown", True, True

    def extract(self, html, url):
        import trafilatura

        return trafilatura.extract(html, url=url, output_format="markdown", include_links=True,
                                   include_tables=True, include_formatting=True, include_images=True) or ""

    def fetch(self, url):
        import trafilatura

        downloaded = trafilatura.fetch_url(url)
        return self.extract(downloaded, url) if downloaded else ""


class Crawl4AITool(Tool):
    """Uses fit_markdown (PruningContentFilter): crawl4ai's main-content mode."""

    name, kind, main_content, own_fetcher, own_query = "crawl4ai", "markdown", True, True, True

    def __init__(self):
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()
        self.crawler = None

    def _run(self, coro):
        return asyncio.run_coroutine_threadsafe(coro, self.loop).result(timeout=180)

    async def _crawl(self, target, content_filter):
        from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig
        from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

        if self.crawler is None:
            self.crawler = AsyncWebCrawler(config=BrowserConfig(headless=True, verbose=False))
            await self.crawler.start()
        cfg = CrawlerRunConfig(markdown_generator=DefaultMarkdownGenerator(content_filter=content_filter),
                               cache_mode=CacheMode.BYPASS, verbose=False)
        result = await self.crawler.arun(url=target, config=cfg)
        return result.markdown.fit_markdown or result.markdown.raw_markdown or ""

    @staticmethod
    def _as_file(html):
        # crawl4ai's "raw:" mode returned raw HTML for some large pages, so snapshots go in as files.
        import hashlib
        import tempfile

        path = os.path.join(tempfile.gettempdir(), "c4a_" + hashlib.md5(html).hexdigest() + ".html")
        if not os.path.exists(path):
            with open(path, "wb") as fh:
                fh.write(html)
        return "file://" + path

    def extract(self, html, url):
        from crawl4ai.content_filter_strategy import PruningContentFilter

        return self._run(self._crawl(self._as_file(html), PruningContentFilter()))

    def fetch(self, url):
        from crawl4ai.content_filter_strategy import PruningContentFilter

        return self._run(self._crawl(url, PruningContentFilter()))

    def query(self, html, url, q, budget_tokens):
        from crawl4ai.content_filter_strategy import BM25ContentFilter

        return self._run(self._crawl(self._as_file(html), BM25ContentFilter(user_query=q)))


class ReadabilityTool(Tool):
    """readability-lxml (port of Mozilla's Readability) + markdownify."""

    name, kind, main_content = "readability-lxml", "markdown", True

    def extract(self, html, url):
        import markdownify
        from readability import Document

        doc = Document(html, url=url)
        return f"# {doc.short_title()}\n\n" + markdownify.markdownify(doc.summary(html_partial=True),
                                                                       heading_style="ATX")


class NewspaperTool(Tool):
    name, kind, main_content, own_fetcher = "newspaper4k", "plain text", True, True

    def extract(self, html, url):
        from newspaper import Article

        a = Article(url)
        a.download(input_html=html.decode("utf-8", "replace"))
        a.parse()
        return f"{a.title}\n\n{a.text}"

    def fetch(self, url):
        from newspaper import Article

        a = Article(url)
        a.download()
        a.parse()
        return f"{a.title}\n\n{a.text}"


class Html2TextTool(Tool):
    name, kind, main_content = "html2text", "markdown", False

    def extract(self, html, url):
        import html2text

        h = html2text.HTML2Text(baseurl=url)
        h.body_width = 0
        return h.handle(html.decode("utf-8", "replace"))


class GooseTool(Tool):
    name, kind, main_content, own_fetcher = "goose3", "plain text", True, True

    def __init__(self):
        from goose3 import Goose

        self.g = Goose({"browser_user_agent": UA})

    def extract(self, html, url):
        a = self.g.extract(raw_html=html.decode("utf-8", "replace"))
        return f"{a.title}\n\n{a.cleaned_text}"

    def fetch(self, url):
        a = self.g.extract(url=url)
        return f"{a.title}\n\n{a.cleaned_text}"


class InscriptisTool(Tool):
    name, kind, main_content = "inscriptis", "plain text", False

    def extract(self, html, url):
        from inscriptis import get_text

        return get_text(html.decode("utf-8", "replace"))


class HtmlToMarkdownTool(Tool):
    """html-to-markdown (Rust core), whole-page conversion."""

    name, kind, main_content = "html-to-markdown", "markdown", False

    def extract(self, html, url):
        from html_to_markdown import convert

        return convert(html.decode("utf-8", "replace")).content


class JinaReaderTool(Tool):
    """Jina Reader (hosted, r.jina.ai). Snapshots are POSTed so it sees the same HTML."""

    name, kind, main_content, own_fetcher = "jina-reader", "markdown", True, True
    _last = 0.0
    _lock = threading.Lock()

    def _throttle(self):  # free tier: ~20 requests/minute
        with self._lock:
            wait = self._last + 3.2 - time.time()
            if wait > 0:
                time.sleep(wait)
            JinaReaderTool._last = time.time()

    def extract(self, html, url):
        self._throttle()
        r = requests.post("https://r.jina.ai/", json={"url": url, "html": html.decode("utf-8", "replace")},
                          headers={"Accept": "text/plain", "X-Return-Format": "markdown"}, timeout=120)
        r.raise_for_status()
        return r.text

    def fetch(self, url):
        self._throttle()
        r = requests.get("https://r.jina.ai/" + url, headers={"Accept": "text/plain"}, timeout=120)
        r.raise_for_status()
        return r.text


ALL_TOOLS = [PaserTool, MarkItDownTool, TrafilaturaTool, Crawl4AITool, ReadabilityTool, NewspaperTool,
             Html2TextTool, GooseTool, InscriptisTool, HtmlToMarkdownTool, JinaReaderTool]
