"""Heading-aware chunking and query relevance ranking (BM25) for Markdown.

Agents rarely need a whole page. These helpers split Markdown into sections that
keep their heading breadcrumb, then rank them against a query so only the
relevant parts are passed on.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")
_WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")

_STOPWORDS = frozenset(
    "a an and are as at be but by for from has have how i in is it its of on or "
    "that the this to was what when where which who why will with you your do does "
    "can i'm me my we our".split()
)


def estimate_tokens(text: str) -> int:
    """Cheap token estimate (~4 characters a token), good enough for budgeting."""
    return math.ceil(len(text) / 4) if text else 0


@dataclass
class Chunk:
    index: int
    text: str
    heading_path: List[str] = field(default_factory=list)
    tokens: int = 0
    score: float = 0.0
    source: Optional[str] = None

    def to_dict(self) -> Dict[str, object]:
        return {
            "index": self.index,
            "source": self.source,
            "heading_path": self.heading_path,
            "tokens": self.tokens,
            "score": round(self.score, 4),
            "text": self.text,
        }


@dataclass
class _Section:
    path: List[str]
    lines: List[str]

    @property
    def text(self) -> str:
        return "\n".join(self.lines).strip()


def _split_sections(markdown: str) -> List[_Section]:
    sections: List[_Section] = []
    stack: List[tuple] = []
    current = _Section(path=[], lines=[])
    in_fence = False
    for line in markdown.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
        match = None if in_fence else _HEADING.match(line)
        if match:
            if current.text:
                sections.append(current)
            level, title = len(match.group(1)), match.group(2).strip()
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, title))
            current = _Section(path=[t for _, t in stack], lines=[line])
        else:
            current.lines.append(line)
    if current.text:
        sections.append(current)
    return sections


def outline(markdown: str) -> List[Dict[str, object]]:
    """List of headings: [{"level": 1, "text": "Title"}, ...]."""
    result = []
    in_fence = False
    for line in markdown.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            m = _HEADING.match(line)
            if m:
                result.append({"level": len(m.group(1)), "text": m.group(2).strip()})
    return result


def _paragraphs(text: str) -> List[str]:
    """Split on blank lines, but never inside a fenced code block."""
    paras, buf, in_fence = [], [], False
    for line in text.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
        if not line.strip() and not in_fence:
            if buf:
                paras.append("\n".join(buf))
                buf = []
        else:
            buf.append(line)
    if buf:
        paras.append("\n".join(buf))
    return paras


def _hard_split(text: str, max_tokens: int) -> List[str]:
    limit = max_tokens * 4
    pieces, buf = [], ""
    for line in text.splitlines(keepends=True):
        while len(line) > limit:
            if buf:
                pieces.append(buf)
                buf = ""
            pieces.append(line[:limit])
            line = line[limit:]
        if len(buf) + len(line) > limit and buf:
            pieces.append(buf)
            buf = ""
        buf += line
    if buf:
        pieces.append(buf)
    return [p.strip("\n") for p in pieces if p.strip()]


def chunk_markdown(markdown: str, max_tokens: int = 800, source: Optional[str] = None,
                   merge: bool = True) -> List[Chunk]:
    """Split Markdown into chunks of at most ~max_tokens, preferring heading boundaries.

    With merge=False every section stays its own chunk (finer grained, better for ranking).
    """
    max_tokens = max(50, max_tokens)
    pieces: List[tuple] = []  # (path, text)
    for section in _split_sections(markdown):
        text = section.text
        if estimate_tokens(text) <= max_tokens:
            pieces.append((section.path, text))
            continue
        buf = ""
        for para in _paragraphs(text):
            for part in ([para] if estimate_tokens(para) <= max_tokens else _hard_split(para, max_tokens)):
                if buf and estimate_tokens(buf) + estimate_tokens(part) + 1 > max_tokens:
                    pieces.append((section.path, buf))
                    buf = ""
                buf = f"{buf}\n\n{part}" if buf else part
        if buf:
            pieces.append((section.path, buf))

    # Merge neighbouring small pieces so chunks are not needlessly tiny.
    merged: List[tuple] = []
    for path, text in pieces:
        if merge and merged and estimate_tokens(merged[-1][1]) + estimate_tokens(text) + 1 <= max_tokens:
            merged[-1] = (merged[-1][0], f"{merged[-1][1]}\n\n{text}")
        else:
            merged.append((path, text))

    return [
        Chunk(index=i, text=text, heading_path=list(path), tokens=estimate_tokens(text), source=source)
        for i, (path, text) in enumerate(merged)
    ]


def _stem(word: str) -> str:
    for suffix in ("ing", "ies", "ed", "es", "s"):
        if len(word) > len(suffix) + 3 and word.endswith(suffix):
            return word[: -len(suffix)] + ("y" if suffix == "ies" else "")
    return word


def tokenize(text: str) -> List[str]:
    return [_stem(w) for w in _WORD.findall(text.lower()) if w not in _STOPWORDS]


def rank_chunks(chunks: Sequence[Chunk], query: str, k1: float = 1.5, b: float = 0.75) -> List[Chunk]:
    """Score chunks against a query with BM25 (plus heading and phrase boosts), best first."""
    terms = tokenize(query)
    if not chunks:
        return []
    if not terms:
        return list(chunks)
    docs = [tokenize(c.text) for c in chunks]
    heads = [set(tokenize(" ".join(c.heading_path))) for c in chunks]
    n = len(docs)
    avgdl = sum(len(d) for d in docs) / n or 1.0
    df = Counter(t for d in docs for t in set(d))
    phrase = " ".join(query.lower().split())
    for chunk, doc, head in zip(chunks, docs, heads):
        tf = Counter(doc)
        score = 0.0
        for term in set(terms):
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            f = tf[term]
            if f:
                score += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * len(doc) / avgdl))
            if term in head:
                score += idf * 0.75
        if len(terms) > 1 and phrase in " ".join(chunk.text.lower().split()):
            score *= 1.5
        chunk.score = score
    return sorted(chunks, key=lambda c: c.score, reverse=True)


def select_relevant(chunks: Iterable[Chunk], query: str, max_tokens: int = 2000) -> List[Chunk]:
    """The best-matching chunks that fit in max_tokens, returned in document order."""
    picked, used = [], 0
    for chunk in rank_chunks(list(chunks), query):
        if chunk.score <= 0:
            break
        if used + chunk.tokens > max_tokens:
            if picked:
                continue
            chunk.text = chunk.text[: max_tokens * 4]
            chunk.tokens = estimate_tokens(chunk.text)
        picked.append(chunk)
        used += chunk.tokens
    return sorted(picked, key=lambda c: (c.source or "", c.index))
