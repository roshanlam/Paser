"""MCP server so any agent (Claude Code, Claude Desktop, Cursor...) can read the web through Paser.

Run:  paser mcp        (or: paser-mcp, python -m paser.mcp_server)
Needs: pip install 'paser[mcp]'
"""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from ._base import PaserError
from .core import Paser
from .crawler import Crawler

INSTRUCTIONS = """\
Paser reads web pages and documents (HTML, PDF, RSS, JSON, CSV...) as clean Markdown.
- read_url: one page. Pass `query` to get only the relevant sections; long pages are paginated.
- get_links: the links on a page, to decide where to go next.
- site_overview: a site's llms.txt or sitemap, to find the right page before reading.
- search_site: crawl part of a site and return the passages that best answer a query.
"""

_paser: Optional[Paser] = None


def _get_paser() -> Paser:
    global _paser
    if _paser is None:
        _paser = Paser()
    return _paser


def read_url(url: str, query: Optional[str] = None, max_tokens: int = 6000, page: int = 1,
             render: str = "auto") -> str:
    """Read a web page (or PDF/feed/JSON/CSV URL) as clean Markdown with a metadata header.

    Args:
        url: http(s) URL to read.
        query: if given, return only the sections most relevant to it.
        max_tokens: budget for the returned text; longer pages are split into pages.
        page: which page to return (1-based) when the document is longer than max_tokens.
        render: "auto" (headless browser only for JavaScript-heavy pages), "always" or "never".
    """
    try:
        result = _get_paser().convert_url(url, render=render)
    except PaserError as exc:
        return f"Error: {exc}"
    header = result.frontmatter()
    if query:
        return f"{header}\n\n{result.relevant(query, max_tokens)}"
    text, total = result.page(page, max_tokens)
    note = ""
    if total > 1:
        note = (f"\n\n[Page {min(page, total)} of {total}. "
                f"Call read_url with page={min(page, total) + 1} for more, or pass a query.]"
                if page < total else f"\n\n[Page {total} of {total}.]")
    return f"{header}\n\n{text}{note}"


def get_links(url: str, same_site_only: bool = False, contains: Optional[str] = None,
              limit: int = 200) -> str:
    """List the links on a page as Markdown: [text](url).

    Args:
        url: page to read links from.
        same_site_only: only links to the same site.
        contains: only links whose text or URL contains this (case-insensitive).
        limit: maximum number of links.
    """
    try:
        result = _get_paser().convert_url(url)
    except PaserError as exc:
        return f"Error: {exc}"
    links = [l for l in result.links if l.internal or not same_site_only]
    if contains:
        needle = contains.lower()
        links = [l for l in links if needle in l.url.lower() or needle in l.text.lower()]
    lines = [f"- [{(l.text or l.url).replace(']', '')}]({l.url})" for l in links[:limit]]
    more = f"\n\n({len(links) - limit} more not shown)" if len(links) > limit else ""
    return f"{len(links)} links on {result.url}:\n\n" + "\n".join(lines) + more


def site_overview(url: str, limit: int = 200) -> str:
    """Map a website: returns its /llms.txt if it has one, else URLs from its sitemap.

    Args:
        url: any URL on the site.
        limit: maximum number of sitemap URLs.
    """
    try:
        return _get_paser().site_overview(url, limit=limit)
    except PaserError as exc:
        return f"Error: {exc}"


def search_site(url: str, query: str, max_pages: int = 15, max_depth: int = 2, max_tokens: int = 4000,
                include: Optional[str] = None, use_sitemap: bool = False) -> str:
    """Crawl a site from `url` and return the passages that best answer `query`, with their sources.

    Args:
        url: where to start crawling.
        query: what you are looking for.
        max_pages: pages to read at most.
        max_depth: link depth to follow from the start URL.
        max_tokens: budget for the returned passages.
        include: optional regex; only follow URLs matching it (e.g. "/docs/").
        use_sitemap: also seed the crawl from the site's sitemap.
    """
    paser = _get_paser()
    crawler = Crawler(paser, max_pages=max_pages, max_depth=max_depth, include=include,
                      use_sitemap=use_sitemap, concurrency=6, query=query)  # follow the most promising links first
    pages = [p for p in crawler.crawl(url) if p.ok]
    if not pages:
        return f"Error: could not read any page starting from {url}"
    results = [p.result for p in pages]
    titles = {r.url: r.title for r in results}
    hits = paser.search(results, query, max_tokens=max_tokens)
    if not hits:
        listing = "\n".join(f"- [{r.title or r.url}]({r.url})" for r in results)
        return f"No passage matched {query!r} in {len(results)} pages read:\n\n{listing}"
    out = [f"Top passages for {query!r} from {len(results)} pages read:"]
    for hit in hits:
        crumb = " › ".join(hit.heading_path)
        out.append(f"### Source: [{titles.get(hit.source) or hit.source}]({hit.source})"
                   + (f"\n_Section: {crumb}_" if crumb else "") + f"\n\n{hit.text.strip()}")
    return "\n\n---\n\n".join(out)


def build_server():
    try:  # mcp >= 2
        from mcp.server.mcpserver import MCPServer as Server
    except ImportError:
        try:  # mcp 1.x
            from mcp.server.fastmcp import FastMCP as Server
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("The MCP server needs the mcp package: pip install 'paser[mcp]'") from exc
    server = Server("paser", instructions=INSTRUCTIONS)
    for fn in (read_url, get_links, site_overview, search_site):
        server.tool()(fn)
    return server


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="paser mcp", description="Run Paser as an MCP server.")
    parser.add_argument("--transport", choices=("stdio", "sse", "streamable-http"), default="stdio")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    build_server().run(transport=args.transport)
    return 0


if __name__ == "__main__":
    sys.exit(main())
