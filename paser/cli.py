"""Command line interface.

    paser https://example.com                       # Markdown to stdout
    paser https://example.com -q "pricing" -t 800   # only the relevant sections
    paser report.pdf page.html -o out/              # files work too
    paser crawl https://docs.example.com -o docs/   # crawl a site into a folder
    paser batch links.txt -o data/                  # every URL in a file
    paser map https://example.com                   # llms.txt / sitemap overview
    paser mcp                                       # run as an MCP server (stdio)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import List, Optional
from urllib.parse import urlparse

from ._base import ConversionResult, PaserError
from .core import RENDER_MODES, Paser
from .crawler import Crawler, CrawlResult
from .fetch import DEFAULT_USER_AGENT, __version__

SUBCOMMANDS = ("convert", "crawl", "batch", "map", "mcp")


def _common(parser: argparse.ArgumentParser) -> None:
    g = parser.add_argument_group("fetching")
    g.add_argument("--render", choices=RENDER_MODES, default="auto",
                   help="use a headless browser: auto (only for JS-heavy pages), always, never")
    g.add_argument("--timeout", type=float, default=20.0, help="seconds per request (default 20)")
    g.add_argument("--user-agent", default=DEFAULT_USER_AGENT)
    g.add_argument("-H", "--header", action="append", default=[], metavar="'Name: value'",
                   help="extra request header (repeatable)")
    g.add_argument("--ignore-robots", action="store_true", help="do not check robots.txt")
    g.add_argument("--no-markdown-negotiation", action="store_true",
                   help="ask servers for HTML instead of preferring text/markdown")

    g = parser.add_argument_group("output")
    g.add_argument("-f", "--format", choices=("markdown", "json"), default="markdown")
    g.add_argument("-q", "--query", help="keep only the sections relevant to this query")
    g.add_argument("-t", "--max-tokens", type=int, help="cap each page at about this many tokens")
    g.add_argument("--full-page", action="store_true",
                   help="keep the whole page (nav, footer...), not just the main content")
    g.add_argument("--no-images", action="store_true", help="drop images")
    g.add_argument("--no-frontmatter", action="store_true", help="omit the YAML metadata header")
    g.add_argument("--links", action="store_true", help="append a list of every link on the page")
    g.add_argument("--structured", action="store_true", help="append the page's JSON-LD structured data")


def _make_paser(args: argparse.Namespace) -> Paser:
    headers = {}
    for raw in args.header:
        name, _, value = raw.partition(":")
        if name.strip():
            headers[name.strip()] = value.strip()
    return Paser(
        render=args.render, timeout=args.timeout, user_agent=args.user_agent, headers=headers or None,
        respect_robots=not args.ignore_robots, main_content=not args.full_page,
        include_images=not args.no_images, prefer_markdown=not args.no_markdown_negotiation,
    )


def render(result: ConversionResult, args: argparse.Namespace) -> str:
    if args.format == "json":
        return result.to_json(query=args.query, max_tokens=args.max_tokens)
    return result.to_markdown(
        frontmatter=not args.no_frontmatter, links=args.links, structured=args.structured,
        query=args.query, max_tokens=args.max_tokens,
    )


def slugify(url: str, max_len: int = 120) -> str:
    p = urlparse(url)
    raw = (p.netloc + p.path + (("_" + p.query) if p.query else "")) if p.netloc else os.path.basename(p.path)
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", raw).strip("_.") or "index"
    return slug[:max_len]


def _write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def _err(message: str) -> None:
    print(f"paser: {message}", file=sys.stderr)


# -- convert ------------------------------------------------------------------

def cmd_convert(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(prog="paser", description="Convert URLs or files to LLM-ready Markdown.")
    parser.add_argument("sources", nargs="+", help="URLs, file paths, or - for stdin")
    parser.add_argument("-o", "--output", help="output file (one source) or directory (several)")
    parser.add_argument("--url", help="base URL for content read from stdin")
    parser.add_argument("--mimetype", help="content type of stdin (default: sniffed)")
    parser.add_argument("--version", action="version", version=f"paser {__version__}")
    _common(parser)
    args = parser.parse_args(argv)

    as_dir = args.output and (len(args.sources) > 1 or args.output.endswith(os.sep) or os.path.isdir(args.output))
    ext = ".json" if args.format == "json" else ".md"
    failures = 0
    with _make_paser(args) as paser:
        for source in args.sources:
            try:
                if source == "-":
                    result = paser.convert_bytes(sys.stdin.buffer.read(), mimetype=args.mimetype, url=args.url)
                else:
                    result = paser.convert(source)
            except PaserError as exc:
                _err(str(exc))
                failures += 1
                continue
            text = render(result, args)
            if not args.output:
                if len(args.sources) > 1:
                    sys.stdout.write(f"\n<!-- source: {source} -->\n")
                sys.stdout.write(text if text.endswith("\n") else text + "\n")
            elif as_dir:
                path = os.path.join(args.output, slugify(result.url or source) + ext)
                _write(path, text)
                _err(f"wrote {path}")
            else:
                _write(args.output, text)
    return 1 if failures == len(args.sources) else 0


# -- crawl / batch --------------------------------------------------------------

def _emit_pages(pages, args: argparse.Namespace) -> int:
    """Write crawl results to a directory (with an index) or stream them to stdout."""
    ext = ".json" if args.format == "json" else ".md"
    index = []
    ok = 0
    for page in pages:  # type: CrawlResult
        if not page.ok:
            _err(f"{page.url}: {page.error}")
            index.append({"url": page.url, "depth": page.depth, "error": page.error})
            continue
        ok += 1
        result = page.result
        text = render(result, args)
        entry = {
            "url": result.url or page.url, "depth": page.depth, "title": result.title,
            "description": result.metadata.get("description"), "tokens": result.tokens,
        }
        if args.output:
            name = slugify(result.url or page.url) + ext
            _write(os.path.join(args.output, name), text)
            entry["file"] = name
            _err(f"[{ok}] {page.url}")
        elif args.format == "json":
            sys.stdout.write(json.dumps(result.to_dict(query=args.query, max_tokens=args.max_tokens),
                                        ensure_ascii=False) + "\n")
        else:
            sys.stdout.write(text + "\n\n---\n\n")
        sys.stdout.flush()
        index.append(entry)

    if args.output:
        with open(os.path.join(args.output, "index.jsonl"), "w", encoding="utf-8") as fh:
            for entry in index:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        lines = ["# Index", "", f"{ok} pages. Each entry links to its Markdown file.", ""]
        for entry in index:
            if "file" in entry:
                desc = f": {entry['description']}" if entry.get("description") else ""
                lines.append(f"- [{entry['title'] or entry['url']}]({entry['file']}) <{entry['url']}>{desc}")
        _write(os.path.join(args.output, "index.md"), "\n".join(lines) + "\n")
        _err(f"wrote {ok} pages and index.md / index.jsonl to {args.output}")
    return 0 if ok else 1


def cmd_crawl(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(prog="paser crawl", description="Crawl a site into LLM-ready Markdown.")
    parser.add_argument("urls", nargs="+", help="start URL(s)")
    parser.add_argument("-o", "--output", help="directory for pages (default: stream to stdout)")
    parser.add_argument("-d", "--depth", type=int, default=2, help="link depth to follow (default 2)")
    parser.add_argument("-n", "--max-pages", type=int, default=50, help="stop after this many pages (default 50)")
    parser.add_argument("-c", "--concurrency", type=int, default=4, help="parallel requests (default 4)")
    parser.add_argument("--include", help="only follow URLs matching this regex")
    parser.add_argument("--exclude", help="never follow URLs matching this regex")
    parser.add_argument("--any-domain", action="store_true", help="follow links to other domains too")
    parser.add_argument("--under-path", action="store_true",
                        help="only follow links under the start URL's directory")
    parser.add_argument("--sitemap", action="store_true", help="seed the crawl from the site's sitemap")
    parser.add_argument("--delay", type=float, default=0.0, help="min seconds between hits to one host")
    _common(parser)
    args = parser.parse_args(argv)
    with _make_paser(args) as paser:
        crawler = Crawler(
            paser, max_pages=args.max_pages, max_depth=args.depth, same_domain=not args.any_domain,
            include=args.include, exclude=args.exclude, concurrency=args.concurrency,
            use_sitemap=args.sitemap, delay=args.delay, stay_under_path=args.under_path,
            query=args.query,  # with -q, follow the links most likely to answer it first
        )
        return _emit_pages(crawler.crawl(*args.urls), args)


def read_url_list(path: str) -> List[str]:
    urls, seen = [], set()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            url = line.strip()
            if url and not url.startswith("#") and url not in seen:
                seen.add(url)
                urls.append(url)
    return urls


def cmd_batch(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(prog="paser batch", description="Convert every URL listed in a file.")
    parser.add_argument("file", help="text file with one URL per line (# comments allowed)")
    parser.add_argument("-o", "--output", default="data", help="output directory (default: data)")
    parser.add_argument("-c", "--concurrency", type=int, default=8, help="parallel requests (default 8)")
    _common(parser)
    args = parser.parse_args(argv)
    urls = read_url_list(args.file)
    if not urls:
        _err(f"no URLs in {args.file}")
        return 1
    with _make_paser(args) as paser:
        crawler = Crawler(paser, max_pages=len(urls), max_depth=0, same_domain=False,
                          concurrency=args.concurrency)
        return _emit_pages(crawler.crawl(*urls), args)


def cmd_map(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(prog="paser map", description="Show a site's llms.txt, or its sitemap.")
    parser.add_argument("url")
    parser.add_argument("-n", "--limit", type=int, default=200)
    _common(parser)
    args = parser.parse_args(argv)
    with _make_paser(args) as paser:
        try:
            print(paser.site_overview(args.url, limit=args.limit))
        except PaserError as exc:
            _err(str(exc))
            return 1
    return 0


def cmd_mcp(argv: List[str]) -> int:
    from .mcp_server import main as mcp_main

    return mcp_main(argv)


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in SUBCOMMANDS:
        command, argv = argv[0], argv[1:]
    else:
        command = "convert"
    handler = {"convert": cmd_convert, "crawl": cmd_crawl, "batch": cmd_batch,
               "map": cmd_map, "mcp": cmd_mcp}[command]
    try:
        return handler(argv)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
