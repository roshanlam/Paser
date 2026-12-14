"""HTML → clean Markdown: metadata, links, boilerplate removal and main-content extraction."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional, Tuple, Union
from urllib.parse import urldefrag, urljoin, urlparse

import markdownify
from bs4 import BeautifulSoup, Comment, Tag

from ._base import ConversionResult, ConvertOptions, Link

try:  # lxml is faster and more forgiving, but optional
    import lxml  # noqa: F401

    _PARSER = "lxml"
except ImportError:  # pragma: no cover
    _PARSER = "html.parser"


def make_soup(data: Union[bytes, str], charset: Optional[str] = None) -> BeautifulSoup:
    if isinstance(data, bytes):
        return BeautifulSoup(data, _PARSER, from_encoding=charset)
    return BeautifulSoup(data, _PARSER)


def _text_len(el: Tag) -> int:
    return len(" ".join(el.get_text(" ", strip=True).split()))


def host_key(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


# ---------------------------------------------------------------------------
# Metadata
# ---------------------------------------------------------------------------

def _meta(soup: BeautifulSoup, *names: str) -> Optional[str]:
    for name in names:
        for attr in ("property", "name", "itemprop"):
            tag = soup.find("meta", attrs={attr: name})
            if tag and tag.get("content", "").strip():
                return " ".join(tag["content"].split())
    return None


def _json_ld(soup: BeautifulSoup) -> List[Any]:
    items: List[Any] = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        raw = script.string or script.get_text()
        if not raw or not raw.strip():
            continue
        try:
            data = json.loads(raw.strip().rstrip(";"))
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and isinstance(item.get("@graph"), list):
                items.extend(item["@graph"])
            else:
                items.append(item)
    return items


def _ld_value(items: List[Any], *keys: str) -> Optional[str]:
    for item in items:
        if not isinstance(item, dict):
            continue
        for key in keys:
            value = item.get(key)
            if isinstance(value, list) and value:
                value = value[0]
            if isinstance(value, dict):
                value = value.get("name")
            if isinstance(value, str) and value.strip():
                return value.strip()
    return None


def extract_metadata(soup: BeautifulSoup, url: Optional[str]) -> Dict[str, Any]:
    ld = _json_ld(soup)
    title_tag = soup.find("title")
    h1 = soup.find("h1")
    title = (
        _meta(soup, "og:title", "twitter:title")
        or (" ".join(title_tag.get_text().split()) if title_tag else None)
        or (h1.get_text(" ", strip=True) if h1 else None)
    )
    canonical = soup.find("link", rel=lambda v: v and "canonical" in v, href=True)
    html_tag = soup.find("html")
    image = _meta(soup, "og:image", "twitter:image")
    feeds = [
        urljoin(url or "", link["href"])
        for link in soup.find_all("link", rel=lambda v: v and "alternate" in v, href=True)
        if (link.get("type") or "").lower() in ("application/rss+xml", "application/atom+xml")
    ]
    meta: Dict[str, Any] = {
        "title": title,
        "description": _meta(soup, "description", "og:description", "twitter:description")
        or _ld_value(ld, "description"),
        "author": _meta(soup, "author", "article:author", "twitter:creator") or _ld_value(ld, "author"),
        "published": _meta(soup, "article:published_time", "datePublished", "date")
        or _ld_value(ld, "datePublished"),
        "modified": _meta(soup, "article:modified_time", "og:updated_time", "dateModified")
        or _ld_value(ld, "dateModified"),
        "site_name": _meta(soup, "og:site_name", "application-name"),
        "type": _meta(soup, "og:type") or _ld_value(ld, "@type"),
        "lang": (html_tag.get("lang") if html_tag else None) or _meta(soup, "og:locale"),
        "canonical": urljoin(url or "", canonical["href"]) if canonical else None,
        "image": urljoin(url or "", image) if image else None,
        "keywords": _meta(soup, "keywords"),
        "feeds": feeds or None,
        "json_ld": ld or None,
    }
    return {k: v for k, v in meta.items() if v not in (None, "", [])}


# ---------------------------------------------------------------------------
# Links
# ---------------------------------------------------------------------------

_SKIP_SCHEMES = ("javascript:", "mailto:", "tel:", "data:", "about:", "blob:")


def extract_links(soup: BeautifulSoup, base_url: Optional[str]) -> List[Link]:
    base = base_url or ""
    base_host = host_key(base) if base else ""
    seen: Dict[str, Link] = {}
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.lower().startswith(_SKIP_SCHEMES):
            continue
        absolute = urldefrag(urljoin(base, href))[0]
        if not absolute.startswith(("http://", "https://")) and base:
            continue
        text = " ".join(a.get_text(" ", strip=True).split())
        if not text:
            img = a.find("img", alt=True)
            text = a.get("title") or a.get("aria-label") or (img["alt"] if img else "")
        existing = seen.get(absolute)
        if existing is None:
            seen[absolute] = Link(absolute, text.strip(), bool(base_host) and host_key(absolute) == base_host)
        elif not existing.text and text:
            existing.text = text.strip()
    return list(seen.values())


# ---------------------------------------------------------------------------
# Cleaning and main-content extraction
# ---------------------------------------------------------------------------

_ALWAYS_REMOVE = (
    "script", "style", "noscript", "template", "svg", "canvas", "iframe", "object",
    "embed", "button", "input", "select", "textarea", "dialog", "link", "meta", "head",
)
_BOILERPLATE_TAGS = ("nav", "aside")
_BOILERPLATE_OUTSIDE_CONTENT = ("header", "footer")
_BOILERPLATE_ROLES = {
    "navigation", "contentinfo", "complementary", "search", "dialog", "alertdialog", "menu", "menubar",
}
_UNLIKELY_TOKENS = {
    "ad", "ads", "adv", "advert", "advertisement", "banner", "breadcrumb", "breadcrumbs", "comment",
    "comments", "cookie", "cookies", "consent", "gdpr", "disqus", "footer", "menu", "navbar", "nav",
    "newsletter", "pagination", "pager", "popup", "modal", "overlay", "promo", "related", "share",
    "sharing", "social", "sidebar", "sponsor", "sponsored", "subscribe", "signup", "skip", "toolbar",
    "widget", "outbrain", "taboola", "masthead", "toc", "dropdown", "headerlink", "permalink",
}
_UNLIKELY_SUBSTRINGS = ("cookie", "consent", "gdpr", "newsletter", "sidebar", "breadcrumb", "advert",
                        "taboola", "outbrain", "popup", "social-share",
                        "interlanguage", "language-selector", "lang-switch", "skip-link", "skiplink")
_MAYBE_TOKENS = {"article", "body", "content", "main", "post", "entry", "text", "story", "prose"}
_HIDDEN_STYLE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden", re.I)
_PROTECTED = {"html", "body", "main", "article", "table", "thead", "tbody", "tr", "td", "th", "pre", "code"}

_CONTENT_SELECTORS = (
    "#content", "#main-content", "#main", ".main-content", ".post-content", ".entry-content",
    ".article-body", ".article-content", ".markdown-body", "#mw-content-text", ".content",
)


def _class_id_tokens(el: Tag) -> Tuple[str, List[str]]:
    classes = el.get("class") or []
    if isinstance(classes, str):
        classes = classes.split()
    raw = " ".join([*classes, el.get("id") or ""]).lower()
    return raw, [t for t in re.split(r"[\s_\-]+", raw) if t]


def _is_unlikely(el: Tag) -> bool:
    raw, tokens = _class_id_tokens(el)
    if not raw:
        return False
    if any(t in _MAYBE_TOKENS for t in tokens):
        return False
    return any(t in _UNLIKELY_TOKENS for t in tokens) or any(s in raw for s in _UNLIKELY_SUBSTRINGS)


def _inside_content(el: Tag) -> bool:
    return el.find_parent(["article", "main"]) is not None


def clean(soup: BeautifulSoup, main_content: bool = True) -> None:
    """Remove scripts, hidden elements and (if main_content) page chrome, in place."""
    for comment in soup.find_all(string=lambda s: isinstance(s, Comment)):
        comment.extract()
    for el in soup.find_all(_ALWAYS_REMOVE):
        el.decompose()
    for el in soup.find_all(True):
        if el.decomposed or el.attrs is None:
            continue
        if (
            el.has_attr("hidden")
            or (el.get("aria-hidden") == "true" and el.name not in _PROTECTED)
            or _HIDDEN_STYLE.search(el.get("style") or "")
        ):
            el.decompose()
    if not main_content:
        return

    body = soup.body or soup
    total = _text_len(body) or 1
    for el in soup.find_all(True):
        if el.decomposed or el.attrs is None or el.name in _PROTECTED:
            continue
        role = (el.get("role") or "").lower()
        remove = (
            el.name in _BOILERPLATE_TAGS
            or role in _BOILERPLATE_ROLES
            or (el.name in _BOILERPLATE_OUTSIDE_CONTENT and not _inside_content(el))
            or (role == "banner" and not _inside_content(el))
            or _is_unlikely(el)
        )
        if not remove:
            continue
        # Never throw away a wrapper that holds the real content.
        if el.find(["main", "article"]) is not None or el.find(attrs={"role": "main"}) is not None:
            continue
        if _text_len(el) > 0.5 * total:
            continue
        el.decompose()


def find_main(soup: BeautifulSoup) -> Tag:
    """Pick the element holding the page's main content (readability-style heuristics)."""
    body = soup.body or soup
    total = _text_len(body)
    if total == 0:
        return body

    def good(el: Tag, share: float = 0.25) -> bool:
        return _text_len(el) >= share * total

    for selector in ("main", "[role=main]"):
        els = soup.select(selector)
        if els:
            best = max(els, key=_text_len)
            if good(best):
                return best

    articles = soup.find_all("article")
    if articles:
        lens = [_text_len(a) for a in articles]
        best_i = max(range(len(lens)), key=lens.__getitem__)
        if lens[best_i] >= 0.6 * sum(lens) and good(articles[best_i]):
            return articles[best_i]

    for selector in _CONTENT_SELECTORS:
        els = soup.select(selector)
        if els:
            best = max(els, key=_text_len)
            if good(best, 0.4):
                return best

    # Text-density scoring: paragraphs vote for their parent and grandparent.
    scores: Dict[int, float] = {}
    nodes: Dict[int, Tag] = {}
    for p in body.find_all(["p", "pre", "blockquote"]):
        length = _text_len(p)
        if length < 25:
            continue
        score = 1 + p.get_text().count(",") + min(length / 100, 3)
        for weight, ancestor in ((1.0, p.parent), (0.5, p.parent.parent if p.parent else None)):
            if isinstance(ancestor, Tag):
                nodes[id(ancestor)] = ancestor
                scores[id(ancestor)] = scores.get(id(ancestor), 0) + score * weight
    if scores:
        def adjusted(key: int) -> float:
            el = nodes[key]
            text = _text_len(el) or 1
            link_text = sum(_text_len(a) for a in el.find_all("a"))
            return scores[key] * (1 - min(link_text / text, 1))

        best = nodes[max(scores, key=adjusted)]
        if good(best, 0.4):
            return best
    return body


# ---------------------------------------------------------------------------
# Markdown conversion
# ---------------------------------------------------------------------------

_LANG_CLASS = re.compile(r"(?:language|lang|highlight-source|brush)[-:]?([\w+#.-]+)", re.I)


def _code_language(el: Tag) -> str:
    for node in (el, el.find("code")):
        if not isinstance(node, Tag):
            continue
        for cls in node.get("class") or []:
            m = _LANG_CLASS.match(cls)
            if m:
                return m.group(1).lower()
        if node.get("data-lang"):
            return node["data-lang"].lower()
    return ""


_ANCHOR_GLYPHS = {"", "#", "¶", "§", "🔗", "link", "permalink", "anchor"}
_SOFT_BREAK = re.compile(r"\s*\n\s*")


def _prepare_for_markdown(root: Tag, base_url: Optional[str], include_images: bool) -> None:
    base = base_url or ""
    # Source HTML line breaks are not meaningful outside <pre>; browsers render them as spaces.
    for text in root.find_all(string=True):
        if "\n" in text and not isinstance(text, Comment) and text.find_parent("pre") is None:
            text.replace_with(_SOFT_BREAK.sub(" ", str(text)))
    for a in root.find_all("a"):
        href = (a.get("href") or "").strip()
        label = a.get_text(strip=True).lower()
        if href.startswith("#") and label in _ANCHOR_GLYPHS:
            a.decompose()  # heading permalink like [¶](#section)
            continue
        if not href or href.startswith("#") or href.lower().startswith(("javascript:", "data:")):
            a.unwrap()  # in-page and script links mean nothing outside the page
        elif base:
            a["href"] = urljoin(base, href)
        # Drop attributes markdownify would otherwise render into the link title.
        if a.attrs is not None:
            a.attrs.pop("title", None)
    for img in root.find_all("img"):
        src = img.get("src") or ""
        if (not src or src.startswith("data:")) and (img.get("data-src") or img.get("data-lazy-src")):
            src = img.get("data-src") or img.get("data-lazy-src")
        alt = " ".join((img.get("alt") or "").split())
        if not include_images or not alt or not src or src.startswith("data:"):
            img.decompose()
            continue
        img.attrs = {"src": urljoin(base, src), "alt": alt}
    for el in root.find_all(["picture", "source", "video", "audio"]):
        if el.name == "picture":
            el.unwrap()
        elif el.name == "source":
            el.decompose()


class _Converter(markdownify.MarkdownConverter):
    pass


def to_markdown(root: Tag) -> str:
    converter = _Converter(
        heading_style=markdownify.ATX,
        bullets="-",
        escape_underscores=False,
        escape_asterisks=False,
        code_language_callback=_code_language,
        table_infer_header=True,
    )
    text = converter.convert_soup(root)
    return tidy_markdown(text)


_EMPTY_LINK = re.compile(r"\[\s*\]\([^)]*\)")


def tidy_markdown(text: str) -> str:
    text = _EMPTY_LINK.sub("", text)
    lines, in_fence = [], False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        lines.append(line if in_fence else line.rstrip())
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def html_fragment_to_markdown(html: str, base_url: Optional[str] = None) -> str:
    soup = make_soup(html)
    clean(soup, main_content=False)
    _prepare_for_markdown(soup, base_url, include_images=False)
    return to_markdown(soup)


def convert_html(
    data: Union[bytes, str],
    url: Optional[str] = None,
    charset: Optional[str] = None,
    options: Optional[ConvertOptions] = None,
) -> ConversionResult:
    options = options or ConvertOptions()
    soup = make_soup(data, charset)
    base_tag = soup.find("base", href=True)
    base_url = urljoin(url or "", base_tag["href"]) if base_tag else url

    metadata = extract_metadata(soup, base_url)
    links = extract_links(soup, base_url)
    title = metadata.pop("title", None)

    clean(soup, main_content=options.main_content)
    body = soup.body or soup
    root = find_main(soup) if options.main_content else body
    _prepare_for_markdown(body, base_url, options.include_images)
    markdown = to_markdown(root)

    # If extraction picked something too small, fall back to the whole (cleaned) body.
    if root is not body and len(markdown) < 300:
        full = to_markdown(body)
        if len(full) > 3 * max(len(markdown), 1):
            markdown = full

    if title and not re.search(r"^# ", markdown[:2000], re.M):
        markdown = f"# {title}\n\n{markdown}" if markdown else f"# {title}"

    metadata["word_count"] = len(markdown.split())
    return ConversionResult(markdown=markdown, title=title, url=url, metadata=metadata, links=links)
