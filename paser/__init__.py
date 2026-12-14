"""Paser: read any website (or document) as clean, LLM-ready Markdown.

    from paser import Paser
    result = Paser().convert("https://example.com")
    result.markdown                       # clean Markdown of the main content
    result.metadata                       # title, description, author, dates, JSON-LD...
    result.links                          # every link, absolute, with its text
    result.relevant("pricing", 800)       # just the sections about pricing
"""

from ._base import (
    ConversionResult, ConvertOptions, FetchError, Link, PaserError, RobotsDisallowed, StreamInfo,
    UnsupportedFormat,
)
from .chunking import Chunk, chunk_markdown, estimate_tokens, rank_chunks
from .converters import PRIORITY_GENERIC, PRIORITY_SPECIFIC, DocumentConverter
from .core import Paser, convert
from .crawler import Crawler, CrawlResult, crawl
from .fetch import __version__

__all__ = [
    "Paser", "convert", "crawl", "Crawler", "CrawlResult", "ConversionResult", "ConvertOptions",
    "DocumentConverter", "StreamInfo", "Link", "Chunk", "chunk_markdown", "rank_chunks", "estimate_tokens",
    "PaserError", "FetchError", "RobotsDisallowed", "UnsupportedFormat",
    "PRIORITY_SPECIFIC", "PRIORITY_GENERIC", "__version__",
]
