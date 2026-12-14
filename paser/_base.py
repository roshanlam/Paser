"""Core data types shared by every part of Paser."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .chunking import Chunk, chunk_markdown, estimate_tokens, outline, select_relevant


class PaserError(Exception):
    """Base class for every error Paser raises."""


class FetchError(PaserError):
    """The resource could not be fetched (network error or HTTP error status)."""

    def __init__(self, message: str, status: Optional[int] = None, url: Optional[str] = None):
        super().__init__(message)
        self.status = status
        self.url = url


class RobotsDisallowed(FetchError):
    """robots.txt forbids fetching this URL."""


class UnsupportedFormat(PaserError):
    """No converter accepted the content."""


@dataclass
class StreamInfo:
    """What we know about a piece of content before converting it."""

    url: Optional[str] = None
    mimetype: Optional[str] = None
    charset: Optional[str] = None
    extension: Optional[str] = None
    status: Optional[int] = None
    headers: Dict[str, str] = field(default_factory=dict)
    rendered: bool = False


@dataclass
class ConvertOptions:
    """Knobs that change how content is turned into Markdown."""

    main_content: bool = True  # strip nav/footers/ads and keep the main content only
    include_images: bool = True  # keep ![alt](src) for images that have alt text


@dataclass
class Link:
    url: str
    text: str = ""
    internal: bool = False
    context: str = ""  # nearby text (e.g. "by Jane Doe (about)"); used to rank links for focused crawling
    rel: str = ""  # rel attribute, e.g. "next"

    def to_dict(self) -> Dict[str, Any]:
        return {"url": self.url, "text": self.text, "internal": self.internal}


# Metadata keys rendered into YAML front matter, in this order.
_FRONTMATTER_KEYS = (
    "description", "author", "published", "modified", "site_name", "type",
    "lang", "canonical", "status", "content_type", "fetched_with", "warning",
)


@dataclass
class ConversionResult:
    """The output of a conversion: clean Markdown plus structured context."""

    markdown: str
    title: Optional[str] = None
    url: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    links: List[Link] = field(default_factory=list)

    # -- derived views -------------------------------------------------------

    @property
    def text_content(self) -> str:  # markitdown-compatible alias
        return self.markdown

    @property
    def tokens(self) -> int:
        """Rough token count of the Markdown (about 4 characters a token)."""
        return estimate_tokens(self.markdown)

    @property
    def outline(self) -> List[Dict[str, Any]]:
        """The heading structure: [{"level": 2, "text": "Install"}, ...]."""
        return outline(self.markdown)

    def chunks(self, max_tokens: int = 800) -> List[Chunk]:
        """Split the Markdown into heading-aware chunks of at most ~max_tokens."""
        return chunk_markdown(self.markdown, max_tokens=max_tokens, source=self.url)

    def relevant(self, query: str, max_tokens: int = 2000) -> str:
        """Only the sections that best match `query`, in document order, within a token budget."""
        sections = chunk_markdown(self.markdown, max_tokens=min(400, max_tokens), source=self.url, merge=False)
        picked = select_relevant(sections, query, max_tokens)
        if not picked:
            return f"_No section of this page matched the query: {query!r}._"
        parts = []
        last = None
        for c in picked:
            if last is not None and c.index != last + 1:
                parts.append("[…]")
            if c.heading_path and not c.text.lstrip().startswith("#"):
                parts.append(f"> Section: {' › '.join(c.heading_path)}")
            parts.append(c.text.strip())
            last = c.index
        return "\n\n".join(parts)

    def page(self, number: int = 1, max_tokens: int = 4000) -> "tuple[str, int]":
        """Return (text, total_pages) for 1-based page `number`, splitting on headings."""
        pages = self.chunks(max_tokens=max_tokens)
        if not pages:
            return "", 1
        number = max(1, min(number, len(pages)))
        return pages[number - 1].text.strip(), len(pages)

    def body(self, query: Optional[str] = None, max_tokens: Optional[int] = None) -> str:
        """The Markdown body, optionally narrowed to a query and/or capped to a token budget."""
        if query:
            return self.relevant(query, max_tokens or 2000)
        if max_tokens and self.tokens > max_tokens:
            text, total = self.page(1, max_tokens)
            return f"{text}\n\n[… truncated: page 1 of {total}; ~{self.tokens} tokens in full]"
        return self.markdown

    # -- serialisation -------------------------------------------------------

    def frontmatter(self) -> str:
        lines = ["---"]
        if self.title:
            lines.append(f"title: {json.dumps(self.title, ensure_ascii=False)}")
        if self.url:
            lines.append(f"url: {json.dumps(self.url)}")
        for key in _FRONTMATTER_KEYS:
            value = self.metadata.get(key)
            if value in (None, "", []):
                continue
            if key == "canonical" and value == self.url:
                continue
            lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
        lines.append(f"tokens: {self.tokens}")
        lines.append("---")
        return "\n".join(lines)

    def to_markdown(
        self,
        *,
        frontmatter: bool = True,
        links: bool = False,
        structured: bool = False,
        query: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Render as an LLM-ready Markdown document."""
        parts = []
        if frontmatter:
            parts.append(self.frontmatter())
        parts.append(self.body(query, max_tokens))
        if structured and self.metadata.get("json_ld"):
            data = json.dumps(self.metadata["json_ld"], indent=2, ensure_ascii=False)
            parts.append(f"## Structured data (JSON-LD)\n\n```json\n{data}\n```")
        if links and self.links:
            items = "\n".join(
                f"- [{(l.text or l.url).replace(']', '')}]({l.url})" for l in self.links
            )
            parts.append(f"## Links on this page\n\n{items}")
        return "\n\n".join(p for p in parts if p).strip() + "\n"

    def to_dict(self, *, query: Optional[str] = None, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        return {
            "url": self.url,
            "title": self.title,
            "metadata": self.metadata,
            "outline": self.outline,
            "tokens": self.tokens,
            "markdown": self.body(query, max_tokens),
            "links": [l.to_dict() for l in self.links],
        }

    def to_json(self, **kwargs: Any) -> str:
        return json.dumps(self.to_dict(**kwargs), ensure_ascii=False, indent=2)

    def __str__(self) -> str:
        return self.markdown
