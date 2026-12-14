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


def _gone(el: Tag) -> bool:
    """True once an element was removed. (bs4's .decomposed does a costly subtree lookup.)"""
    return el.__dict__.get("_decomposed", False) or el.parent is None


def _text_len(el: Tag) -> int:
    return len(" ".join(el.get_text(" ", strip=True).split()))


def host_key(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


# ---------------------------------------------------------------------------
# Metadata
# ---------------------------------------------------------------------------

def _meta_index(soup: BeautifulSoup) -> Dict[str, str]:
    """name/property/itemprop -> content, built in one pass (first occurrence wins)."""
    index: Dict[str, str] = {}
    for tag in soup.find_all("meta"):
        content = " ".join((tag.get("content") or "").split())
        if not content:
            continue
        for attr in ("property", "name", "itemprop"):
            key = tag.get(attr)
            if key and key not in index:
                index[key] = content
    return index


def _meta(index: Dict[str, str], *names: str) -> Optional[str]:
    for name in names:
        if index.get(name):
            return index[name]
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
    mi = _meta_index(soup)
    title_tag = soup.find("title")
    h1 = soup.find("h1")
    title = (
        _meta(mi, "og:title", "twitter:title")
        or (" ".join(title_tag.get_text().split()) if title_tag else None)
        or (h1.get_text(" ", strip=True) if h1 else None)
    )
    canonical = soup.find("link", rel=lambda v: v and "canonical" in v, href=True)
    html_tag = soup.find("html")
    image = _meta(mi, "og:image", "twitter:image")
    feeds = [
        urljoin(url or "", link["href"])
        for link in soup.find_all("link", rel=lambda v: v and "alternate" in v, href=True)
        if (link.get("type") or "").lower() in ("application/rss+xml", "application/atom+xml")
    ]
    meta: Dict[str, Any] = {
        "title": title,
        "description": _meta(mi, "description", "og:description", "twitter:description")
        or _ld_value(ld, "description"),
        "author": _meta(mi, "author", "article:author", "twitter:creator") or _ld_value(ld, "author"),
        "published": _meta(mi, "article:published_time", "datePublished", "date")
        or _ld_value(ld, "datePublished"),
        "modified": _meta(mi, "article:modified_time", "og:updated_time", "dateModified")
        or _ld_value(ld, "dateModified"),
        "site_name": _meta(mi, "og:site_name", "application-name"),
        "type": _meta(mi, "og:type") or _ld_value(ld, "@type"),
        "lang": (html_tag.get("lang") if html_tag else None) or _meta(mi, "og:locale"),
        "canonical": urljoin(url or "", canonical["href"]) if canonical else None,
        "image": urljoin(url or "", image) if image else None,
        "keywords": _meta(mi, "keywords"),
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
            seen[absolute] = Link(absolute, text.strip(), bool(base_host) and host_key(absolute) == base_host,
                                  context=_link_context(a), rel=" ".join(a.get("rel") or []).lower())
        elif not existing.text and text:
            existing.text = text.strip()
    return list(seen.values())


def _link_context(a: Tag, limit: int = 240) -> str:
    """Text of the smallest enclosing element that says more than the anchor itself."""
    own = len(a.get_text(" ", strip=True))
    node = a.parent
    for _ in range(3):
        if not isinstance(node, Tag) or node.name in ("body", "html", "[document]"):
            break
        parts, size = [], 0
        for piece in node.stripped_strings:  # stop reading as soon as the node is too big
            parts.append(piece)
            size += len(piece) + 1
            if size > limit:
                return ""
        text = " ".join(" ".join(parts).split())
        if len(text) > own + 3:
            return text
        node = node.parent
    return ""


# ---------------------------------------------------------------------------
# Cleaning and main-content extraction
# ---------------------------------------------------------------------------

_ALWAYS_REMOVE = (
    "script", "style", "noscript", "template", "svg", "canvas", "iframe", "object", "embed",
    "dialog", "link", "meta", "title", "base",
)
# Form controls are removed after widget detection (see _remove_signup_widgets). <head> is never removed
# wholesale: when a page omits the optional <body> tag, parsers may put the whole page inside it.
_FORM_CONTROLS = ("button", "input", "select", "textarea", "option")
_BOILERPLATE_TAGS = ("nav", "aside")
_BOILERPLATE_OUTSIDE_CONTENT = ("header", "footer")
_BOILERPLATE_ROLES = {
    "navigation", "contentinfo", "complementary", "search", "dialog", "alertdialog", "menu", "menubar",
}
# Comment threads are deliberately NOT boilerplate: on forums, Q&A sites and issue trackers they are the
# content an agent is after.
_UNLIKELY_TOKENS = {
    "ad", "ads", "adv", "advert", "advertisement", "banner", "breadcrumb", "breadcrumbs",
    "cookie", "cookies", "consent", "gdpr", "disqus", "footer", "menu", "navbar", "nav",
    "newsletter", "pagination", "pager", "popup", "modal", "overlay", "promo", "related", "share",
    "sharing", "social", "sidebar", "sponsor", "sponsored", "subscribe", "signup", "skip", "toolbar",
    "widget", "outbrain", "taboola", "masthead", "toc", "dropdown", "headerlink", "permalink",
}
_UNLIKELY_SUBSTRINGS = ("cookie", "consent", "gdpr", "newsletter", "sidebar", "breadcrumb", "advert",
                        "taboola", "outbrain", "popup", "social-share",
                        "interlanguage", "language-selector", "lang-switch", "skip-link", "skiplink")
_MAYBE_TOKENS = {"article", "body", "content", "main", "post", "entry", "story", "prose"}
# Utility-first CSS (Tailwind & co.): class names like "text-2xl", "md:px-4", "w-[30px]" say nothing
# about meaning, so they must not count as hints either way.
_UTILITY_CLASS = re.compile(
    r"[:\[\]/.!]|\d|^-?(text|font|bg|border|rounded|shadow|flex|grid|col|row|gap|space|p[xytrbl]?|"
    r"m[xytrbl]?|[wh]|min|max|inset|top|left|right|bottom|z|order|leading|tracking|items|justify|self|"
    r"place|content|overflow|opacity|transition|duration|ease|decoration|underline|not|sr|hidden|"
    r"block|inline|relative|absolute|fixed|sticky|static|align|whitespace|break|truncate|"
    r"cursor|select|ring|outline|fill|stroke|object|aspect|basis|grow|shrink|float|clear)(-|$)"
)
_HIDDEN_STYLE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden", re.I)
_PROTECTED = {"html", "body", "main", "article", "table", "thead", "tbody", "tr", "td", "th", "pre", "code"}
_BLOCK_TAGS = ["div", "p", "table", "ul", "ol", "dl", "pre", "blockquote", "section", "article", "h1", "h2",
               "h3", "h4", "h5", "h6", "form", "header", "footer", "nav", "aside", "main", "figure", "details"]

_CONTENT_SELECTORS = (
    "#content", "#main-content", "#main", ".main-content", ".post-content", ".entry-content",
    ".article-body", ".article-content", ".markdown-body", "#mw-content-text", ".content",
)


def _class_id_tokens(el: Tag) -> Tuple[str, List[str]]:
    classes = el.get("class") or []
    if isinstance(classes, str):
        classes = classes.split()
    names = [c.lower() for c in classes if not _UTILITY_CLASS.search(c.lower())]
    if el.get("id"):
        names.append(el["id"].lower())
    raw = " ".join(names)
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


def _is_layout_table(table: Tag) -> bool:
    """Tables used for page layout rather than data (after Mozilla Readability's heuristics)."""
    if (table.get("role") or "").lower() in ("presentation", "none"):
        return True
    if table.find("table") is not None:
        return True
    if table.find(["th", "thead", "caption", "colgroup"]) is not None:
        return False
    rows = table.find_all("tr")
    if len(rows) <= 1:
        return True
    if max(len(r.find_all(["td", "th"], recursive=False)) for r in rows) <= 1:
        return True
    return any(cell.find(_BLOCK_TAGS) is not None for cell in table.find_all("td"))


def _unwrap_layout_tables(soup: BeautifulSoup) -> None:
    tables = soup.find_all("table")
    layout = [t for t in tables if _is_layout_table(t)]  # decide first: unwrapping changes nesting
    for table in layout:
        for el in table.find_all(["tbody", "thead", "tfoot", "tr", "td", "th"]):
            if el.find_parent("table") is not table:
                continue
            if el.name in ("tbody", "thead", "tfoot"):
                el.unwrap()
            else:
                el.name = "div"
                el.attrs = {k: v for k, v in el.attrs.items() if k in ("class", "id")}
        table.name = "div"


def _remove_signup_widgets(soup: BeautifulSoup) -> None:
    """Drop newsletter / sign-in boxes: the small block around an e-mail field is never content."""
    for inp in soup.find_all("input"):
        if _gone(inp):
            continue
        hint = " ".join(str(inp.get(a) or "") for a in ("type", "name", "id", "placeholder", "autocomplete"))
        if "email" not in hint.lower() and "e-mail" not in hint.lower():
            continue
        widget = None
        for ancestor in inp.parents:
            if ancestor.name in ("body", "html", "main", "article", "[document]") or _text_len(ancestor) > 600:
                break
            widget = ancestor
        if widget is not None and widget.find(["main", "article"]) is None:
            widget.decompose()


def clean(soup: BeautifulSoup, main_content: bool = True) -> None:
    """Remove scripts, hidden elements and (if main_content) page chrome, in place."""
    for comment in soup.find_all(string=lambda s: isinstance(s, Comment)):
        comment.extract()
    for el in soup.find_all(_ALWAYS_REMOVE):
        el.decompose()
    for el in soup.find_all(True):
        if _gone(el):
            continue
        if (
            el.has_attr("hidden")
            or (el.get("aria-hidden") == "true" and el.name not in _PROTECTED)
            or _HIDDEN_STYLE.search(el.get("style") or "")
        ):
            el.decompose()
    _unwrap_layout_tables(soup)
    if main_content:
        _remove_signup_widgets(soup)
    for el in soup.find_all(_FORM_CONTROLS):
        el.decompose()
    if not main_content:
        return

    body = soup.body or soup
    total = _text_len(body) or 1
    for el in soup.find_all(True):
        if _gone(el) or el.name in _PROTECTED:
            continue
        role = (el.get("role") or "").lower()
        remove = (
            el.name in _BOILERPLATE_TAGS
            or role in _BOILERPLATE_ROLES
            or (el.name in _BOILERPLATE_OUTSIDE_CONTENT
                and (not _inside_content(el) or (el.find("h1") is None and _link_density(el) > 0.5)))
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


def _link_density(el: Tag) -> float:
    text = _text_len(el)
    if not text:
        return 1.0
    return min(sum(_text_len(a) for a in el.find_all("a")) / text, 1.0)


def _text_blocks(root: Tag):
    """Innermost paragraph-like nodes, plus each data table as one block (layout tables are gone by now)."""
    for el in root.find_all(["p", "pre", "blockquote", "div", "td", "li", "dd", "section", "table"]):
        if el.name == "table":
            if el.find_parent("table") is None:
                yield el
        elif el.find_parent("table") is None and el.find(_BLOCK_TAGS) is None:
            yield el


def _density_candidate(body: Tag, share: float = 0.7) -> Optional[Tag]:
    """The deepest element holding `share` of the page's prose.

    Every text block gets a Readability-style score (length, commas), discounted by its link density
    so menus and link lists weigh little. Scores add up through the ancestors; we then descend from
    <body> while a single child still holds `share` of the total. This finds an article body, a list
    of forum comments, or a docs page split into many sections, without picking just one block.
    """
    mass: Dict[int, float] = {}
    nodes: Dict[int, Tag] = {id(body): body}
    total = 0.0
    for block in _text_blocks(body):
        length = _text_len(block)
        if length < 25 and block.name != "table":  # data tables count even when terse
            continue
        if block.name == "table":  # each row of a data table is a unit of information, like a paragraph
            rows = block.find_all("tr")
            score = sum(1 + min(_text_len(r) / 100, 3) for r in rows) * (1 - _link_density(block))
        else:
            score = (1 + block.get_text().count(",") + min(length / 100, 3)) * (1 - _link_density(block))
        if score <= 0:
            continue
        total += score
        node = block
        while node is not None and node is not body:
            nodes[id(node)] = node
            mass[id(node)] = mass.get(id(node), 0.0) + score
            node = node.parent
    if total <= 0:
        return None
    best = body
    while True:
        children = [c for c in best.children if isinstance(c, Tag)]
        heavy = [c for c in children if mass.get(id(c), 0.0) >= share * total]
        if not heavy:
            break
        # Keep a heading with the content it introduces: if the heavy child follows a heading at this
        # level (e.g. <h3>Name</h3><p>Born: ...</p><div>bio</div>), stop here so both stay in.
        if best is not body and any(c.name in ("h1", "h2", "h3") for c in children[:children.index(heavy[0])]):
            break
        best = heavy[0]
    return None if best is body else best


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

    best = _density_candidate(body)
    return best if best is not None else body


_TITLE_SPLIT = re.compile(r"\s+[|–—·•»]\s+")


def find_title_block(soup: BeautifulSoup, root: Tag, title: Optional[str]) -> Optional[Tag]:
    """A short header (title, byline, points...) that sits just outside the chosen content block."""
    if not title or root is (soup.body or soup):
        return None
    core = max(_TITLE_SPLIT.split(title), key=len).strip()
    if len(core) < 8 or core.lower() in " ".join(root.get_text(" ").split()).lower():
        return None
    for el in soup.find_all(["h1", "h2", "a", "span", "div", "strong"]):
        if root in el.parents or el in root.parents or el is root:
            continue
        if " ".join(el.get_text(" ", strip=True).split()) != core:
            continue
        # climb to the child of the lowest common ancestor of the title and the content
        block = el
        while block.parent is not None and root not in block.parent.descendants:
            block = block.parent
        if _text_len(block) <= 1000 and block.find(["main", "article"]) is None:
            return block
        return None
    return None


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
    header = find_title_block(soup, root, title) if options.main_content else None
    _prepare_for_markdown(body, base_url, options.include_images)
    markdown = to_markdown(root)
    if header is not None:
        markdown = f"{to_markdown(header)}\n\n{markdown}"

    # If extraction picked something too small, fall back to the whole (cleaned) body.
    if root is not body and len(markdown) < 300:
        full = to_markdown(body)
        if len(full) > 3 * max(len(markdown), 1):
            markdown = full

    if title and not re.search(r"^# ", markdown[:2000], re.M):
        markdown = f"# {title}\n\n{markdown}" if markdown else f"# {title}"

    metadata["word_count"] = len(markdown.split())
    return ConversionResult(markdown=markdown, title=title, url=url, metadata=metadata, links=links)
