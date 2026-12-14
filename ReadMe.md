# Paser

![Paser logo](logo.webp)

![Paser demo: a docs page becomes clean Markdown, a question returns only the answering section, and benchmark results against 10 tools](assets/paser-demo.gif)

Paser lets AI agents read any website as clean, LLM-ready **Markdown**. It follows the approach of [microsoft/markitdown](https://github.com/microsoft/markitdown): pluggable converters, a small Python API, a CLI and an MCP server. On top of that it adds what web crawling needs:

- **Main-content extraction.** It removes navigation, headers, footers, cookie banners, ads, sidebars, hidden elements and heading permalinks, and keeps the article. Use `--full-page` to keep everything.
- **Structure-preserving Markdown.** Headings, lists, tables, code blocks with their language, emphasis, and absolute links and image URLs (with alt text) all carry through.
- **Metadata in YAML front matter.** Title, description, author, published and modified dates, site name, language, canonical URL, feeds, and the page's **JSON-LD** structured data (prices, ratings, events…).
- **Query-focused reading.** `--query "refund policy"` returns only the sections that match, ranked with BM25 and keeping their heading breadcrumbs. Use `--max-tokens` to cap the size.
- **Token budgeting and pagination.** Every result reports `tokens`. Long pages split on heading boundaries into pages an agent can request one at a time.
- **JavaScript sites.** Paser detects client-rendered pages (React/Vue/Next shells, "enable JavaScript" notices) and only then renders them in headless Chromium through Playwright.
- **Agent-friendly fetching.** It sends `Accept: text/markdown` first, so sites that publish Markdown for agents return it directly. It also reads `llms.txt` and sitemaps, respects `robots.txt` and `Crawl-delay`, retries with backoff, and caps response size.
- **Query-guided crawling.** Give the crawler a question and it follows the most promising links first. Links are scored by how well the question matches their anchor text, URL and surrounding text, plus the relevance of the page they were found on, with priority for pagination links ("shark search"). Agents reach deep pages within a small page budget.
- **Crawling.** Concurrent breadth-first crawl with depth and page limits, same-domain or under-path scoping, include/exclude regexes, sitemap seeding and tracking-parameter de-duplication. The output folder gets an `index.md` and `index.jsonl`.
- **Formats beyond HTML.** PDF, RSS/Atom, JSON, CSV/TSV, plain text and Markdown. If `markitdown` is installed, it also handles Word, Excel, PowerPoint, EPUB and more.

## Install

```bash
git clone https://github.com/roshanlam/Parser.git && cd Parser
pip install -e .                 # core: requests, beautifulsoup4, markdownify
pip install -e '.[all]'          # + Playwright, PDF, MCP server, lxml
playwright install chromium      # only needed for JavaScript-rendered pages
```

## Command line

```bash
paser https://example.com                                 # Markdown with front matter, to stdout
paser https://docs.python.org/3/library/json.html \
      -q "custom encoder subclass" -t 800                 # only the relevant sections, ≤ ~800 tokens
paser https://shop.test/item/42 --structured --links      # + JSON-LD and the page's link list
paser https://example.com -f json                         # url, title, metadata, outline, markdown, links
paser report.pdf page.html feed.xml -o out/               # local files work too
curl -s https://example.com | paser - --url https://example.com

paser map https://docs.example.com                        # the site's llms.txt, or its sitemap
paser crawl https://docs.example.com/ -d 2 -n 100 -o docs/ --under-path
paser crawl https://blog.test/ --sitemap --include '/posts/' -f json   # JSONL to stdout
paser crawl https://docs.example.com/ -q "rate limits" -n 30            # follow the best links first
paser batch links.txt -o data/                            # every URL in a file
```

Useful flags: `--render auto|always|never`, `--full-page`, `--no-images`, `--no-frontmatter`, `--ignore-robots`, `-H 'Cookie: …'`, `--timeout`, `--user-agent`.

`python main.py` still works. It converts every URL in `links.txt` into `data/`, now as Markdown files plus an index.

Example output:

```markdown
---
title: "Web crawler - Wikipedia"
url: "https://en.wikipedia.org/wiki/Web_crawler"
author: "Contributors to Wikimedia projects"
modified: "2026-11-08T18:25:08Z"
lang: "en"
status: 200
content_type: "text/html"
fetched_with: "http"
tokens: 17138
---

# Web crawler

A **web crawler**, sometimes called a **spider** or **spiderbot** … is an [Internet bot](https://en.wikipedia.org/wiki/Internet_bot) that …
```

## Python

```python
from paser import Paser, Crawler

with Paser() as paser:                       # render="auto", respect_robots=True
    page = paser.convert("https://example.com/pricing")
    page.markdown                            # clean Markdown
    page.title, page.metadata                # description, author, dates, json_ld, feeds…
    page.links                               # [Link(url, text, internal), …]
    page.outline                             # [{"level": 2, "text": "Plans"}, …]
    page.tokens                              # ~token count
    page.relevant("enterprise plan price", max_tokens=600)
    text, total_pages = page.page(2, max_tokens=4000)
    page.to_markdown(links=True, structured=True)
    page.to_dict()

    paser.convert("paper.pdf")               # files, bytes and URLs
    paser.convert_bytes(html_bytes, mimetype="text/html", url="https://x.test/")
    paser.site_overview("https://docs.example.com")   # llms.txt or sitemap

    pages = [p.result for p in Crawler(paser, max_pages=30, max_depth=3, query="rate limits")
             .crawl("https://docs.example.com/") if p.ok]
    for hit in paser.search(pages, "rate limits", max_tokens=2000):   # best passages across pages
        print(hit.source, hit.heading_path, hit.text)
```

### Custom converters

As in markitdown, each format is a `DocumentConverter`. Converters with lower priority values are tried first.

```python
from paser import Paser, DocumentConverter, ConversionResult, PRIORITY_SPECIFIC

class GitHubIssueConverter(DocumentConverter):
    name = "github-issue"
    def accepts(self, data, info, mimetype):
        return mimetype == "text/html" and "/issues/" in (info.url or "")
    def convert(self, data, info, options):
        ...
        return ConversionResult(markdown, title=title, url=info.url)

paser = Paser()
paser.register_converter(GitHubIssueConverter(), PRIORITY_SPECIFIC - 1)
```

## MCP server (Claude Code, Claude Desktop, Cursor, …)

```bash
claude mcp add paser -- paser mcp        # Claude Code
```

Or add it to an MCP client config:

```json
{ "mcpServers": { "paser": { "command": "paser", "args": ["mcp"] } } }
```

| Tool | What it does |
| --- | --- |
| `read_url(url, query?, max_tokens=6000, page=1, render="auto")` | Reads one page as Markdown. Long pages are paginated; a `query` returns only the relevant sections. |
| `get_links(url, same_site_only?, contains?)` | Lists the page's links, to decide where to go next. |
| `site_overview(url)` | Returns the site's `llms.txt`, or else its sitemap URLs. |
| `search_site(url, query, max_pages=15, max_depth=2, include?)` | Crawls part of a site and returns the best-matching passages with their source URLs. |

## Benchmark

`benchmarks/` compares Paser with markitdown, crawl4ai, trafilatura, Jina Reader, readability-lxml, newspaper4k, goose3, html2text, inscriptis, html-to-markdown and Scrapy. It covers 11 page snapshots with hand-written facts, clutter and questions; live fetching, including a JavaScript-only page; a site crawl; and 10 held-out pages used only to check that improvements generalise. See `benchmarks/results/RESULTS.md`.

## Development

```bash
pip install -e '.[dev]' && pytest
```

The tests run offline against fixtures and a local HTTP server.

## Layout

| Module | Role |
| --- | --- |
| `paser/core.py` | `Paser`: dispatches sources to converters and fetching (HTTP, then browser if needed), `site_overview`, `search` |
| `paser/html.py` | HTML cleaning, main-content detection, metadata/JSON-LD/link extraction, Markdown conversion |
| `paser/converters.py` | Converters for HTML, RSS/Atom, PDF, JSON, CSV, text/Markdown, and the markitdown fallback |
| `paser/fetch.py` | HTTP fetcher, Playwright renderer, JavaScript detection, robots.txt cache |
| `paser/chunking.py` | Heading-aware chunking, token estimates, BM25 ranking |
| `paser/crawler.py` | Concurrent crawler, URL normalisation, sitemap discovery |
| `paser/cli.py`, `paser/mcp_server.py` | Command line and MCP server |
