"""Pluggable converters, one per content type (same idea as markitdown's DocumentConverter).

Each converter says whether it `accepts` some content and, if so, `convert`s it to a
ConversionResult. Paser tries converters in priority order (lower first).
Register your own with `Paser.register_converter`.
"""

from __future__ import annotations

import csv
import io
import json
import mimetypes
import os
import re
import xml.etree.ElementTree as ET
from typing import List, Optional
from urllib.parse import urlparse

from ._base import ConversionResult, ConvertOptions, Link, StreamInfo
from .html import convert_html, host_key, html_fragment_to_markdown

PRIORITY_SPECIFIC = 0.0  # converters for one specific format
PRIORITY_GENERIC = 10.0  # catch-alls such as plain text


def decode(data: bytes, charset: Optional[str] = None) -> str:
    for enc in filter(None, (charset, "utf-8")):
        try:
            return data.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    try:
        from charset_normalizer import from_bytes

        best = from_bytes(data).best()
        if best is not None:
            return str(best)
    except ImportError:  # pragma: no cover
        pass
    return data.decode("utf-8", errors="replace")


def guess_mimetype(data: bytes, info: StreamInfo) -> Optional[str]:
    """Best guess at the real content type, from headers, extension and the bytes themselves."""
    declared = (info.mimetype or "").lower() or None
    if declared and declared not in ("application/octet-stream", "binary/octet-stream", "text/plain"):
        return declared
    ext = info.extension
    if not ext and info.url:
        ext = os.path.splitext(urlparse(info.url).path)[1]
    if ext:
        by_ext, _ = mimetypes.guess_type("x" + ext)
        if by_ext:
            return by_ext
    head = data[:2048].lstrip().lower()
    if head.startswith(b"%pdf"):
        return "application/pdf"
    if head.startswith((b"<!doctype html", b"<html")) or b"<html" in head[:512] or b"<body" in head:
        return "text/html"
    if head.startswith(b"<?xml") or head.startswith((b"<rss", b"<feed")):
        return "application/xml"
    if head[:1] in (b"{", b"["):
        try:
            json.loads(decode(data))
            return "application/json"
        except ValueError:
            pass
    if data[:4] == b"PK\x03\x04":
        return declared or "application/zip"
    return declared or ("text/plain" if b"\x00" not in data[:1024] else "application/octet-stream")


class DocumentConverter:
    name = "base"

    def accepts(self, data: bytes, info: StreamInfo, mimetype: Optional[str]) -> bool:
        raise NotImplementedError

    def convert(self, data: bytes, info: StreamInfo, options: ConvertOptions) -> ConversionResult:
        raise NotImplementedError


class HtmlConverter(DocumentConverter):
    name = "html"

    def accepts(self, data, info, mimetype):
        return mimetype in ("text/html", "application/xhtml+xml")

    def convert(self, data, info, options):
        return convert_html(data, url=info.url, charset=info.charset, options=options)


class FeedConverter(DocumentConverter):
    """RSS 1.0/2.0 and Atom feeds → a Markdown list of entries."""

    name = "feed"

    def accepts(self, data, info, mimetype):
        if mimetype in ("application/rss+xml", "application/atom+xml", "application/rdf+xml"):
            return True
        if mimetype in ("application/xml", "text/xml"):
            head = data[:4096].lower()
            return b"<rss" in head or b"<feed" in head or b"<rdf:rdf" in head
        return False

    @staticmethod
    def _local(tag: str) -> str:
        return tag.rsplit("}", 1)[-1].lower()

    def _child(self, el, *names):
        for child in el:
            if self._local(child.tag) in names:
                return child
        return None

    def _text(self, el, *names) -> str:
        child = self._child(el, *names)
        return "".join(child.itertext()).strip() if child is not None else ""

    def convert(self, data, info, options):
        root = ET.fromstring(data)
        is_atom = self._local(root.tag) == "feed"
        channel = root if is_atom else self._child(root, "channel")
        if channel is None:
            channel = root
        title = self._text(channel, "title") or None
        description = self._text(channel, "subtitle", "description")
        entries = [el for el in root.iter() if self._local(el.tag) in ("item", "entry")]

        lines: List[str] = [f"# {title or 'Feed'}"]
        if description:
            lines.append(description)
        links: List[Link] = []
        base_host = host_key(info.url) if info.url else ""
        for entry in entries:
            entry_title = self._text(entry, "title") or "(untitled)"
            link = ""
            if is_atom:
                for child in entry:
                    if self._local(child.tag) == "link" and child.get("rel", "alternate") == "alternate":
                        link = child.get("href", "")
                        break
            else:
                link = self._text(entry, "link") or self._text(entry, "guid")
            date = self._text(entry, "published", "updated", "pubdate", "date")
            summary_html = self._text(entry, "encoded", "content", "summary", "description")
            summary = html_fragment_to_markdown(summary_html, link or info.url) if summary_html else ""
            lines.append(f"## [{entry_title}]({link})" if link else f"## {entry_title}")
            if date:
                lines.append(f"_{date}_")
            if summary:
                lines.append(summary)
            if link:
                links.append(Link(link, entry_title, bool(base_host) and host_key(link) == base_host))
        meta = {"type": "atom" if is_atom else "rss", "entries": len(entries)}
        if description:
            meta["description"] = description
        return ConversionResult("\n\n".join(lines), title=title, url=info.url, metadata=meta, links=links)


class PdfConverter(DocumentConverter):
    name = "pdf"

    def accepts(self, data, info, mimetype):
        return mimetype == "application/pdf" or data[:5] == b"%PDF-"

    def convert(self, data, info, options):
        try:
            from pdfminer.high_level import extract_text
        except ImportError as exc:
            raise ImportError("PDF support needs pdfminer.six: pip install 'paser[pdf]'") from exc
        text = extract_text(io.BytesIO(data)) or ""
        text = text.replace("\x0c", "\n\n")  # form feed between pages
        text = re.sub(r"[ \t]+\n", "\n", text)
        text = self._drop_vertical_noise(text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        meta = {"type": "pdf"}
        title = self._metadata_title(data)
        if not title:
            title = next((ln.strip() for ln in text.splitlines()
                          if len(ln.strip()) >= 8 and re.search(r"[A-Za-z]{3}", ln)), None)
        return ConversionResult(text, title=title, url=info.url, metadata=meta)

    @staticmethod
    def _drop_vertical_noise(text: str) -> str:
        """Remove runs of 1-2 character lines (rotated margin text such as arXiv stamps)."""
        lines, out, run = text.split("\n"), [], []
        for line in lines + [None]:
            if line is not None and 0 < len(line.strip()) <= 2:
                run.append(line)
                continue
            if len(run) < 4:
                out.extend(run)
            run = []
            if line is not None:
                out.append(line)
        return "\n".join(out)

    @staticmethod
    def _metadata_title(data: bytes):
        try:
            from pdfminer.pdfdocument import PDFDocument
            from pdfminer.pdfparser import PDFParser

            info = PDFDocument(PDFParser(io.BytesIO(data))).info
            raw = info[0].get("Title") if info else None
            if hasattr(raw, "resolve"):
                raw = raw.resolve()
            if isinstance(raw, bytes):
                raw = raw.decode("utf-16") if raw.startswith(b"\xfe\xff") else raw.decode("latin-1")
            raw = (raw or "").strip()
            return raw if len(raw) > 3 else None
        except Exception:  # noqa: BLE001
            return None


class JsonConverter(DocumentConverter):
    name = "json"

    def accepts(self, data, info, mimetype):
        return bool(mimetype) and (mimetype == "application/json" or mimetype.endswith("+json"))

    def convert(self, data, info, options):
        parsed = json.loads(decode(data, info.charset))
        pretty = json.dumps(parsed, indent=2, ensure_ascii=False)
        return ConversionResult(f"```json\n{pretty}\n```", url=info.url, metadata={"type": "json"})


class CsvConverter(DocumentConverter):
    name = "csv"

    def accepts(self, data, info, mimetype):
        return mimetype in ("text/csv", "text/tab-separated-values")

    def convert(self, data, info, options):
        text = decode(data, info.charset)
        try:
            dialect = csv.Sniffer().sniff(text[:4096])
        except csv.Error:
            dialect = csv.excel_tab if "\t" in text[:1024] else csv.excel
        rows = [r for r in csv.reader(io.StringIO(text), dialect) if any(c.strip() for c in r)]
        if not rows:
            return ConversionResult("", url=info.url)
        width = max(len(r) for r in rows)

        def fmt(row):
            cells = [c.replace("|", "\\|").replace("\n", " ").strip() for c in row]
            return "| " + " | ".join(cells + [""] * (width - len(cells))) + " |"

        table = [fmt(rows[0]), "| " + " | ".join(["---"] * width) + " |", *map(fmt, rows[1:])]
        return ConversionResult("\n".join(table), url=info.url, metadata={"type": "csv", "rows": len(rows) - 1})


_MD_LINK = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")


class PlainTextConverter(DocumentConverter):
    """Plain text and Markdown (including sites that serve Markdown to agents directly)."""

    name = "text"

    def accepts(self, data, info, mimetype):
        return bool(mimetype) and (mimetype.startswith("text/") or mimetype in ("application/markdown", "application/xml"))

    def convert(self, data, info, options):
        text = decode(data, info.charset).replace("\r\n", "\n").strip()
        title = None
        m = re.search(r"^# (.+)$", text[:3000], re.M)
        if m:
            title = m.group(1).strip()
        base_host = host_key(info.url) if info.url else ""
        links, seen = [], set()
        for label, url in _MD_LINK.findall(text):
            if url not in seen:
                seen.add(url)
                links.append(Link(url, label, bool(base_host) and host_key(url) == base_host))
        return ConversionResult(text, title=title, url=info.url, metadata={"type": "text"}, links=links)


class MarkItDownConverter(DocumentConverter):
    """Fallback for Office files, EPUB, images, audio... when microsoft/markitdown is installed."""

    name = "markitdown"

    def __init__(self):
        self._md = None

    def accepts(self, data, info, mimetype):
        try:
            import markitdown  # noqa: F401
        except ImportError:
            return False
        return True

    def convert(self, data, info, options):
        from markitdown import MarkItDown

        if self._md is None:
            self._md = MarkItDown()
        ext = info.extension
        if not ext and info.url:
            ext = os.path.splitext(urlparse(info.url).path)[1] or None
        try:
            from markitdown import StreamInfo as MIStreamInfo

            res = self._md.convert_stream(
                io.BytesIO(data),
                stream_info=MIStreamInfo(mimetype=info.mimetype, extension=ext, url=info.url, charset=info.charset),
            )
        except ImportError:  # older markitdown
            res = self._md.convert_stream(io.BytesIO(data), file_extension=ext)
        return ConversionResult(res.text_content, title=getattr(res, "title", None), url=info.url,
                                metadata={"type": "markitdown"})


def default_converters():
    """(priority, converter) pairs registered on every Paser instance."""
    return [
        (PRIORITY_SPECIFIC, HtmlConverter()),
        (PRIORITY_SPECIFIC, FeedConverter()),
        (PRIORITY_SPECIFIC, PdfConverter()),
        (PRIORITY_SPECIFIC, JsonConverter()),
        (PRIORITY_SPECIFIC, CsvConverter()),
        (PRIORITY_GENERIC, PlainTextConverter()),
        (PRIORITY_GENERIC + 10, MarkItDownConverter()),
    ]
