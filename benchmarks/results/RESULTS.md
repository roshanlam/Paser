# Benchmark results

## 1. Extraction on identical snapshots (11 pages)

| Tool | Output | Main-content | Content recall | Pages 100% | Boilerplate leaked ↓ | Structure kept | Median tokens/page ↓ | Median ms/page ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paser | markdown | yes | 100% | 11/11 | 0% | 95% | 6,989 | 42 |
| crawl4ai | markdown | yes | 100% | 11/11 | 36% | 100% | 8,226 | 99 |
| html-to-markdown | markdown | no | 100% | 11/11 | 64% | 100% | 10,677 | 6 |
| markitdown | markdown | no | 100% | 11/11 | 82% | 100% | 9,901 | 36 |
| html2text | markdown | no | 100% | 11/11 | 100% | 70% | 12,034 | 12 |
| inscriptis | plain text | no | 100% | 11/11 | 100% | 0% | 10,034 | 7 |
| jina-reader | markdown | yes | 100% | 11/11 | 100% | 85% | 13,872 | 3208 |
| trafilatura | markdown | yes | 90% | 9/11 | 7% | 75% | 6,891 | 15 |
| readability-lxml | markdown | yes | 74% | 8/11 | 0% | 85% | 4,263 | 52 |
| newspaper4k | plain text | yes | 64% | 4/11 | 0% | 5% | 3,227 | 165 |
| goose3 | plain text | yes | 51% | 3/11 | 0% | 0% | 1,574 | 74 |

## 2. Agentic Q&A: is the answer in what the agent reads? (22 questions, 1,000-token budget)

| Tool | Anywhere in output | First 1k tokens | Tool's own query mode | Same BM25 ranker on its output |
| --- | --- | --- | --- | --- |
| paser | 100% | 27% | 100% | 100% |
| newspaper4k | 73% | 36% | n/a | 68% |
| crawl4ai | 100% | 32% | 32% | 100% |
| trafilatura | 82% | 27% | n/a | 82% |
| readability-lxml | 68% | 27% | n/a | 68% |
| html-to-markdown | 100% | 23% | n/a | 100% |
| markitdown | 100% | 18% | n/a | 100% |
| html2text | 100% | 18% | n/a | 100% |
| jina-reader | 100% | 18% | n/a | 100% |
| goose3 | 41% | 14% | n/a | 41% |
| inscriptis | 100% | 9% | n/a | 95% |

## 3. Live fetch with each tool's own fetcher (5 pages, 1 JavaScript-only)

| Tool | JS-only page | Recall on other 4 | Median seconds/page |
| --- | --- | --- | --- |
| paser | ✅ | 100% | 0.18 |
| crawl4ai | ✅ | 100% | 0.46 |
| html-to-markdown | ❌ | 100% | 0.09 |
| inscriptis | ❌ | 100% | 0.10 |
| markitdown | ❌ | 100% | 0.10 |
| html2text | ❌ | 100% | 0.12 |
| jina-reader | ❌ | 100% | 3.31 |
| trafilatura | ❌ | 93% | 0.10 |
| readability-lxml | ❌ | 71% | 0.10 |
| newspaper4k | ❌ | 64% | 0.57 |
| goose3 | ❌ | 50% | 0.16 |

## 4. Site crawl: quotes.toscrape.com, 30-page budget, depth ≤ 3

| Crawler | Pages | Seconds | Pages/s | Fact 1 link deep | 2 links deep | 3 links deep |
| --- | --- | --- | --- | --- | --- | --- |
| paser (BFS) | 30 | 0.63 | 47.9 | ✅ | ❌ | ❌ |
| paser (best-first, query-guided) | 30 | 0.51 | 58.8 | ✅ | ✅ | ✅ |
| crawl4ai (BFS) | 29 | 3.72 | 7.79 | ✅ | ❌ | ❌ |
| crawl4ai (best-first, query-guided) | 30 | 3.32 | 9.04 | ✅ | ✅ | ❌ |
| scrapy + html2text (BFS) | 29 | 0.98 | 29.58 | ✅ | ❌ | ❌ |

## 5. Held-out pages (10 pages never used for tuning; see heldout/)

```
paser (before fixes, commit 01b48df): facts 15/24 = 62%   noise leaked 6/22 = 27%   total tokens 40309
paser: facts 24/24 = 100%   noise leaked 2/22 = 9%   total tokens 78912
markitdown: facts 24/24 = 100%   noise leaked 21/22 = 95%   total tokens 96458
trafilatura: facts 23/24 = 96%   noise leaked 4/22 = 18%   total tokens 73866
crawl4ai: facts 23/24 = 96%   noise leaked 9/22 = 41%   total tokens 80665
readability-lxml: facts 17/24 = 71%   noise leaked 1/22 = 5%   total tokens 52874
newspaper4k: facts 16/24 = 67%   noise leaked 1/22 = 5%   total tokens 29543
html2text: facts 24/24 = 100%   noise leaked 22/22 = 100%   total tokens 114503
goose3: facts 14/24 = 58%   noise leaked 2/22 = 9%   total tokens 20603
inscriptis: crashed on hn2 (TableOutputLimitError: table would render 2.3M characters)
html-to-markdown: facts 24/24 = 100%   noise leaked 16/22 = 73%   total tokens 112835
jina-reader: facts 24/24 = 100%   noise leaked 22/22 = 100%   total tokens 129105
```

## Per-page content recall (snapshots)

| Tool | wikipedia | python_docs | github_readme | mdn | essay | ecommerce | forum | rfc | install_docs | news_blog | postgres_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paser | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| markitdown | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| trafilatura | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0% | 67% | 100% | 100% |
| crawl4ai | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| readability-lxml | 100% | 0% | 100% | 100% | 100% | 100% | 25% | 0% | 100% | 100% | 100% |
| newspaper4k | 50% | 0% | 75% | 67% | 100% | 100% | 50% | 0% | 67% | 100% | 100% |
| html2text | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| goose3 | 0% | 50% | 100% | 33% | 100% | 25% | 25% | 0% | 67% | 67% | 100% |
| inscriptis | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| html-to-markdown | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| jina-reader | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
