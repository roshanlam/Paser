"""Test 4: crawling a site. Normal mode (throughput) and agentic mode (find a fact N links deep).

Every crawler gets the same start URL, page budget and depth limit. The answer check applies the
same BM25 passage ranking (1,000-token budget) to every crawler's pages, so only the crawl differs.

    python bench_crawl.py
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import tempfile
import time
import warnings

warnings.filterwarnings("ignore")
os.environ.setdefault("CRAWL4AI_NO_CLOUD_NOTICE", "1")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from paser import Crawler, Paser  # noqa: E402
from paser.chunking import chunk_markdown, rank_chunks, tokenize  # noqa: E402
from bench import contains, norm  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "ground_truth.json")))["crawl"]
START, MAX_PAGES, MAX_DEPTH = CFG["start"], CFG["max_pages"], CFG["max_depth"]
BUDGET = 1000


def answer_found(pages: dict, q: str, a: str) -> bool:
    chunks = []
    for url, text in pages.items():
        chunks.extend(chunk_markdown(text, max_tokens=250, source=url, merge=False))
    picked, used = [], 0
    for c in rank_chunks(chunks, q):
        if c.score <= 0 or used + c.tokens > BUDGET:
            continue
        picked.append(c.text)
        used += c.tokens
    return contains(norm("\n".join(picked)), a)


# -- crawlers: each returns {url: text} ----------------------------------------------

def crawl_paser(question=None):
    with Paser(render="never") as p:
        return {r.url: r.result.markdown for r in
                Crawler(p, max_pages=MAX_PAGES, max_depth=MAX_DEPTH, concurrency=4).crawl(START) if r.ok}


def crawl_paser_focused(question):
    with Paser(render="never") as p:
        return {r.url: r.result.markdown for r in
                Crawler(p, max_pages=MAX_PAGES, max_depth=MAX_DEPTH, concurrency=4, query=question).crawl(START)
                if r.ok}


async def _crawl4ai(strategy):
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig
    from crawl4ai.content_filter_strategy import PruningContentFilter
    from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

    cfg = CrawlerRunConfig(deep_crawl_strategy=strategy, cache_mode=CacheMode.BYPASS, verbose=False,
                           markdown_generator=DefaultMarkdownGenerator(content_filter=PruningContentFilter()))
    async with AsyncWebCrawler(config=BrowserConfig(headless=True, verbose=False)) as crawler:
        results = await crawler.arun(START, config=cfg)
    return {r.url: (r.markdown.fit_markdown or r.markdown.raw_markdown or "") for r in results if r.success}


def crawl_crawl4ai_bfs(question=None):
    from crawl4ai.deep_crawling import BFSDeepCrawlStrategy

    return asyncio.run(_crawl4ai(BFSDeepCrawlStrategy(max_depth=MAX_DEPTH, max_pages=MAX_PAGES)))


def crawl_crawl4ai_bestfirst(question):
    from crawl4ai.deep_crawling import BestFirstCrawlingStrategy
    from crawl4ai.deep_crawling.scorers import KeywordRelevanceScorer

    keywords = [w for w in tokenize(question) if len(w) > 2]
    return asyncio.run(_crawl4ai(BestFirstCrawlingStrategy(
        max_depth=MAX_DEPTH, max_pages=MAX_PAGES, url_scorer=KeywordRelevanceScorer(keywords=keywords))))


SCRAPY_SPIDER = r'''
import json, sys, html2text, scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.linkextractors import LinkExtractor
from scrapy.spiders import CrawlSpider, Rule
out = open(sys.argv[1], "w")
class S(CrawlSpider):
    name = "s"
    allowed_domains = ["quotes.toscrape.com"]
    start_urls = [sys.argv[2]]
    rules = [Rule(LinkExtractor(), callback="parse_item", follow=True)]
    def parse_start_url(self, response):
        return self.parse_item(response)
    def parse_item(self, response):
        h = html2text.HTML2Text(baseurl=response.url); h.body_width = 0
        out.write(json.dumps({"url": response.url, "text": h.handle(response.text)}) + "\n")
p = CrawlerProcess({"LOG_LEVEL": "ERROR", "CLOSESPIDER_PAGECOUNT": int(sys.argv[3]), "DEPTH_LIMIT": int(sys.argv[4]),
                    "CONCURRENT_REQUESTS": 4, "ROBOTSTXT_OBEY": True, "DEPTH_PRIORITY": 1,
                    "SCHEDULER_DISK_QUEUE": "scrapy.squeues.PickleFifoDiskQueue",
                    "SCHEDULER_MEMORY_QUEUE": "scrapy.squeues.FifoMemoryQueue"})
p.crawl(S); p.start()
'''


def crawl_scrapy(question=None):
    with tempfile.TemporaryDirectory() as d:
        spider, out = os.path.join(d, "spider.py"), os.path.join(d, "out.jsonl")
        open(spider, "w").write(SCRAPY_SPIDER)
        subprocess.run([sys.executable, spider, out, START, str(MAX_PAGES), str(MAX_DEPTH)], check=True,
                       capture_output=True)
        rows = [json.loads(l) for l in open(out)]
    return {r["url"]: r["text"] for r in rows[:MAX_PAGES]}


CRAWLERS = [
    ("paser (BFS)", crawl_paser, False),
    ("paser (best-first, query-guided)", crawl_paser_focused, True),
    ("crawl4ai (BFS)", crawl_crawl4ai_bfs, False),
    ("crawl4ai (best-first, query-guided)", crawl_crawl4ai_bestfirst, True),
    ("scrapy + html2text (BFS)", crawl_scrapy, False),
]


def main():
    results = {}
    for name, fn, per_question in CRAWLERS:
        print(f"== {name}", flush=True)
        runs = []
        for item in CFG["questions"] if per_question else [None]:
            t0 = time.perf_counter()
            pages = fn(item["q"] if item else None)
            runs.append((item, pages, time.perf_counter() - t0))
        row = {"questions": []}
        first_pages, first_secs = runs[0][1], runs[0][2]
        row.update(pages=len(first_pages), seconds=round(first_secs, 2),
                   pages_per_sec=round(len(first_pages) / first_secs, 2),
                   tokens=sum(len(t) for t in first_pages.values()) // 4)
        for item in CFG["questions"]:
            pages = next((p for it, p, _ in runs if it is item), first_pages)
            reached = any(item["target"] in u for u in pages)
            found = answer_found(pages, item["q"], item["a"])
            row["questions"].append({"q": item["q"], "depth": item["depth"], "target_crawled": reached,
                                     "answer_in_top_passages": found})
            print(f"   depth {item['depth']}: target crawled={reached}, answer found={found}", flush=True)
        print(f"   pages={row['pages']} time={row['seconds']}s ({row['pages_per_sec']} pages/s) "
              f"tokens={row['tokens']}", flush=True)
        results[name] = row
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(results, open(os.path.join(HERE, "results", "crawl.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
    os._exit(0)
