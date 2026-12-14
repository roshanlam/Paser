import functools
import http.server
import json
import threading

import pytest

from paser import Crawler, Paser, chunk_markdown, rank_chunks
from paser.cli import main as cli_main
from paser.crawler import normalize_url
from paser.fetch import looks_dynamic

ARTICLE = """<!doctype html>
<html lang="en"><head>
  <title>Widgets Guide | Acme</title>
  <meta name="description" content="Everything about widgets.">
  <meta property="og:site_name" content="Acme">
  <meta property="article:published_time" content="2024-05-01">
  <link rel="canonical" href="/guide">
  <link rel="alternate" type="application/rss+xml" href="/feed.xml">
  <script type="application/ld+json">{"@type": "Product", "name": "Widget", "offers": {"price": "9.99"}}</script>
  <style>body{color:red}</style>
</head><body>
  <header><a href="/">Acme</a><nav><a href="/a">Products</a> <a href="/b">Pricing</a></nav></header>
  <div class="cookie-banner">We use cookies. Accept?</div>
  <main>
    <article>
      <h1>Widgets Guide</h1>
      <p>Widgets are small, useful things. This guide explains how to install and configure widgets
         for production, with enough detail to be useful to anyone.</p>
      <h2 id="install">Install<a class="headerlink" href="#install">¶</a></h2>
      <p>Run the installer. See <a href="/docs/install?utm_source=x">the install docs</a>.</p>
      <pre><code class="language-python">import widgets
widgets.install()</code></pre>
      <h2>Pricing</h2>
      <p>Widgets cost 9.99 dollars each, with volume discounts for teams.</p>
      <table><tr><td>Plan</td><td>Price</td></tr><tr><td>Basic</td><td>9.99</td></tr></table>
      <img src="/img/w.png" alt="A widget">
      <img src="/img/spacer.gif">
      <p style="display:none">hidden text</p>
    </article>
    <aside>Related: other stuff</aside>
  </main>
  <footer>© Acme. <a href="https://twitter.com/acme">Twitter</a></footer>
  <script>console.log("tracking")</script>
</body></html>"""


@pytest.fixture
def paser():
    with Paser(render="never", respect_robots=False) as p:
        yield p


def test_html_main_content_and_markdown(paser):
    r = paser.convert_bytes(ARTICLE.encode(), mimetype="text/html", url="https://acme.test/guide")
    md = r.markdown
    assert r.title == "Widgets Guide | Acme"
    assert md.startswith("# Widgets Guide")
    for gone in ("cookies", "Products", "Twitter", "Related:", "tracking", "hidden text", "color:red", "¶"):
        assert gone not in md, gone
    assert "```python\nimport widgets\nwidgets.install()\n```" in md
    assert "[the install docs](https://acme.test/docs/install?utm_source=x)" in md
    assert "![A widget](https://acme.test/img/w.png)" in md
    assert "spacer" not in md
    assert "| Plan | Price |" in md and "| Basic | 9.99 |" in md
    assert "and configure widgets for production" in md  # source line breaks collapsed


def test_metadata_and_links(paser):
    r = paser.convert_bytes(ARTICLE.encode(), mimetype="text/html", url="https://acme.test/guide")
    m = r.metadata
    assert m["description"] == "Everything about widgets."
    assert m["site_name"] == "Acme"
    assert m["published"] == "2024-05-01"
    assert m["canonical"] == "https://acme.test/guide"
    assert m["feeds"] == ["https://acme.test/feed.xml"]
    assert m["json_ld"][0]["offers"]["price"] == "9.99"
    links = {l.url: l for l in r.links}
    assert links["https://acme.test/a"].text == "Products" and links["https://acme.test/a"].internal
    assert not links["https://twitter.com/acme"].internal
    assert [h["text"] for h in r.outline] == ["Widgets Guide", "Install", "Pricing"]


def test_full_page_keeps_chrome():
    with Paser(render="never", respect_robots=False, main_content=False) as p:
        md = p.convert_bytes(ARTICLE.encode(), mimetype="text/html").markdown
    assert "Products" in md and "Twitter" in md and "hidden text" not in md


def test_output_formats(paser):
    r = paser.convert_bytes(ARTICLE.encode(), mimetype="text/html", url="https://acme.test/guide")
    doc = r.to_markdown(links=True, structured=True)
    assert doc.startswith('---\ntitle: "Widgets Guide | Acme"\nurl: "https://acme.test/guide"')
    assert "## Links on this page" in doc and "## Structured data (JSON-LD)" in doc
    data = json.loads(r.to_json(query="pricing cost"))
    assert "9.99 dollars" in data["markdown"] and "import widgets" not in data["markdown"]


def test_relevant_and_pagination():
    sections = [f"## Topic {i}\n\n" + ("filler words here. " * 60) for i in range(10)]
    sections[7] = "## Billing\n\nRefunds are processed within 5 business days of the request."
    from paser import ConversionResult

    r = ConversionResult(markdown="# Doc\n\n" + "\n\n".join(sections))
    rel = r.relevant("how long do refunds take", max_tokens=300)
    assert "Refunds are processed" in rel and "Topic 1" not in rel
    text, total = r.page(1, max_tokens=400)
    assert total > 1 and text.startswith("# Doc")
    assert "truncated" in r.body(max_tokens=400)


def test_chunking_keeps_code_fences_and_headings():
    md = "# A\n\nintro\n\n## B\n\n```\n# not a heading\n\ncode\n```\n\n## C\n\ntext"
    chunks = chunk_markdown(md, max_tokens=50)
    assert all(c.text.count("```") % 2 == 0 for c in chunks)
    big = chunk_markdown("# T\n\n" + "\n\n".join(["word " * 100] * 10), max_tokens=100)
    assert len(big) > 5 and all(c.tokens <= 130 for c in big)
    assert big[-1].heading_path == ["T"]
    assert len(chunk_markdown("## Cats\n\nmeow\n\n## Dogs\n\nwoof", 100)) == 1  # small sections merge
    ranked = rank_chunks(chunk_markdown("## Cats\n\nmeow\n\n## Dogs\n\nwoof bark", 100, merge=False),
                         "dog barking")
    assert ranked[0].heading_path == ["Dogs"]


def test_other_formats(paser):
    rss = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>News</title>
      <item><title>Hello</title><link>https://x.test/1</link><description>&lt;p&gt;Body &lt;b&gt;bold&lt;/b&gt;&lt;/p&gt;</description></item>
    </channel></rss>"""
    r = paser.convert_bytes(rss, mimetype="text/xml", url="https://x.test/feed")
    assert r.title == "News" and "## [Hello](https://x.test/1)" in r.markdown and "**bold**" in r.markdown

    r = paser.convert_bytes(b'{"a": [1, 2]}', url="https://x.test/data.json")
    assert r.markdown.startswith("```json")

    r = paser.convert_bytes(b"name,qty\nbolt,3\nnut|x,4\n", mimetype="text/csv")
    assert r.markdown.splitlines()[:3] == ["| name | qty |", "| --- | --- |", "| bolt | 3 |"]
    assert "nut\\|x" in r.markdown

    r = paser.convert_bytes(b"# Title\n\nSee [docs](https://x.test/docs).", mimetype="text/markdown",
                            url="https://x.test/")
    assert r.title == "Title" and r.links[0].url == "https://x.test/docs"

    r = paser.convert_bytes(b"<html><body><p>sniffed</p></body></html>")
    assert "sniffed" in r.markdown


def test_looks_dynamic():
    assert looks_dynamic('<html><body><div id="root"></div><script src="a.js"></script></body></html>')
    assert looks_dynamic("<html><body><noscript>Please enable JavaScript</noscript><script></script>"
                         "<p>Loading</p></body></html>")
    assert not looks_dynamic(ARTICLE)


def test_normalize_url():
    assert normalize_url("HTTPS://Example.COM:443/a?utm_source=x&b=1#frag") == "https://example.com/a?b=1"
    assert normalize_url("http://example.com") == "http://example.com/"


# -- live local server --------------------------------------------------------------

def _page(title, body, links=()):
    anchors = "".join(f'<li><a href="{href}">{text}</a></li>' for href, text in links)
    return (f"<html><head><title>{title}</title></head><body><nav><ul>{anchors}</ul></nav>"
            f"<main><h1>{title}</h1><p>{body}</p></main></body></html>")


@pytest.fixture
def site(tmp_path):
    nav = [("/index.html", "Home"), ("/docs/a.html", "Doc A"), ("/docs/b.html", "Doc B"),
           ("/private/x.html", "Private"), ("https://elsewhere.test/", "Elsewhere"), ("/logo.png", "Logo")]
    (tmp_path / "docs").mkdir()
    (tmp_path / "private").mkdir()
    (tmp_path / "index.html").write_text(_page("Home", "Welcome to the test site home page.", nav))
    (tmp_path / "docs" / "a.html").write_text(_page("Doc A", "Alpha explains authentication tokens.", nav))
    (tmp_path / "docs" / "b.html").write_text(
        _page("Doc B", "Beta explains rate limits.", nav + [("/docs/c.html", "Doc C")]))
    (tmp_path / "docs" / "c.html").write_text(_page("Doc C", "Gamma is two hops away.", nav))
    (tmp_path / "private" / "x.html").write_text(_page("Private", "Secret.", nav))
    (tmp_path / "robots.txt").write_text("User-agent: *\nDisallow: /private/\n")
    (tmp_path / "llms.txt").write_text("# Test site\n\n- [Doc A](/docs/a.html): auth\n")

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp_path))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_crawl_respects_depth_domain_and_robots(site):
    with Paser(render="never") as p:
        pages = list(Crawler(p, max_depth=1, max_pages=20).crawl(site + "/index.html"))
    ok = {pg.url.replace(site, "") for pg in pages if pg.ok}
    assert ok == {"/index.html", "/docs/a.html", "/docs/b.html"}  # c.html is depth 2
    errors = [pg for pg in pages if not pg.ok]
    assert len(errors) == 1 and "robots.txt" in errors[0].error  # /private/ disallowed


def test_crawl_search_and_overview(site):
    with Paser(render="never") as p:
        pages = [pg.result for pg in Crawler(p, max_depth=2).crawl(site + "/index.html") if pg.ok]
        hits = p.search(pages, "rate limits")
        assert hits and hits[0].source.endswith("/docs/b.html")
        assert "Test site" in p.site_overview(site + "/")


def test_cli_crawl_writes_index(site, tmp_path, capsys):
    out = tmp_path / "out"
    assert cli_main(["crawl", site + "/index.html", "-d", "1", "-o", str(out)]) == 0
    names = {f.name for f in out.iterdir()}
    assert {"index.md", "index.jsonl"} <= names and len([n for n in names if n.endswith(".md")]) == 4
    assert "Doc A" in (out / "index.md").read_text()

    assert cli_main([site + "/docs/a.html", "-q", "authentication", "--no-frontmatter"]) == 0
    assert "Alpha explains authentication tokens." in capsys.readouterr().out


# -- regressions found by the benchmark and the held-out pages ------------------------------

def test_comment_threads_are_content(paser):
    html = b"""<html><body><div class="nav"><a href="/">Home</a> <a href="/new">new</a></div>
    <div class="comments"><div class="comment"><span class="author">alice</span>
      <div class="comment-text">You can mount it locally with curlftpfs and use SVN on top of it.</div></div>
    <div class="comment"><span class="author">bob</span>
      <div class="comment-text">That is exactly what I was thinking, but most people want plug and play.</div></div>
    </div></body></html>"""
    md = paser.convert_bytes(html, mimetype="text/html").markdown
    assert "curlftpfs" in md and "plug and play" in md


def test_layout_tables_become_blocks_but_data_tables_stay(paser):
    html = b"""<html><body><table><tr><td><table><tr><td><p>A long comment paragraph that is laid out
    with nested tables, as old forums do.</p></td></tr></table></td></tr></table>
    <table><tr><th>Plan</th><th>Price</th></tr><tr><td>Basic</td><td>9</td></tr></table></body></html>"""
    md = paser.convert_bytes(html, mimetype="text/html").markdown
    assert "A long comment paragraph" in md and "| A long" not in md
    assert "| Plan | Price |" in md


def test_page_without_body_tag(paser):
    html = (b"<!DOCTYPE html><html lang=en><meta charset=utf-8><title>Essay</title>"
            b"<header><strong>Essay</strong> | <a href=/x>Patreon</a></header>"
            b"<main><p>The body tag is optional in HTML, and this paragraph must survive parsing.</p></main>")
    assert "must survive parsing" in paser.convert_bytes(html, mimetype="text/html").markdown


def test_signup_widget_and_utility_classes(paser):
    html = b"""<html><body><main><article><h1>Post</h1><p>Real article text that matters to the reader.</p>
    <section class="post-email py-10"><h2 class="text-2xl font-bold email-subscribe-heading">Subscribe to updates</h2>
    <form><input type="email" placeholder="Email address"><button>Subscribe</button></form></section>
    </article></main></body></html>"""
    md = paser.convert_bytes(html, mimetype="text/html").markdown
    assert "Real article text" in md and "Subscribe to updates" not in md


def test_heading_stays_with_its_content(paser):
    html = b"""<html><body><div class="header"><a href="/">Site</a> <a href="/login">Login</a></div>
    <div class="details"><h3>Douglas Adams</h3><p><strong>Born:</strong> March 11, 1952 in Cambridge, England</p>
    <div class="description">""" + b"He wrote many books, radio plays, and games, and was a famous humorist. " * 20 + \
        b"""</div></div></body></html>"""
    md = paser.convert_bytes(html, mimetype="text/html").markdown
    assert "Douglas Adams" in md and "Cambridge, England" in md


def test_focused_crawl_follows_the_best_links(site):
    # Doc C is only linked from Doc B, whose text matches the query; within a 4-page budget a
    # breadth-first crawl spends its pages elsewhere, while a focused crawl reaches it.
    def reached(**kwargs):
        with Paser(render="never") as p:
            return {pg.url.replace(site, "") for pg in
                    Crawler(p, max_depth=3, max_pages=4, concurrency=1, **kwargs).crawl(site + "/index.html")}
    assert "/docs/c.html" in reached(query="beta rate limits gamma")
    assert "/docs/c.html" not in reached()
