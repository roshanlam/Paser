"""Turn results/*.json into results/RESULTS.md."""

import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
from tools import ALL_TOOLS  # noqa: E402

KIND = {t.name: t for t in ALL_TOOLS}


def pct(x):
    return f"{round(100 * x)}%"


def summarize_extract(data):
    rows = []
    for tool, pages in data.items():
        facts = [v for p in pages.values() for v in p["facts"].values()]
        noise = [v for p in pages.values() for v in p["noise"].values()]
        struct = [v for p in pages.values() for v in p["structure"].values()]
        qa = [q for p in pages.values() for q in p["qa"]]
        secs = [p["seconds"] for p in pages.values() if p["seconds"] is not None]
        rows.append({
            "tool": tool,
            "recall": sum(facts) / len(facts),
            "perfect_pages": sum(all(p["facts"].values()) for p in pages.values()),
            "noise": sum(noise) / len(noise),
            "structure": sum(struct) / len(struct),
            "tokens_median": statistics.median(p["tokens"] for p in pages.values()),
            "tokens_total": sum(p["tokens"] for p in pages.values()),
            "ms": 1000 * statistics.median(secs) if secs else None,
            "qa_anywhere": sum(q["anywhere"] for q in qa) / len(qa),
            "qa_first": sum(q["first_1k_tokens"] for q in qa) / len(qa),
            "qa_native": sum(q["native_query"] for q in qa) / len(qa),
            "qa_bm25": sum(q["shared_bm25"] for q in qa) / len(qa),
            "n_pages": len(pages),
        })
    return rows


def main():
    ext = json.load(open(os.path.join(R, "extract.json")))
    live = json.load(open(os.path.join(R, "live.json")))
    crawl = json.load(open(os.path.join(R, "crawl.json")))
    rows = summarize_extract(ext)
    out = ["# Benchmark results", ""]

    out += ["## 1. Extraction on identical snapshots (11 pages)", "",
            "| Tool | Output | Main-content | Content recall | Pages 100% | Boilerplate leaked ↓ | Structure kept | "
            "Median tokens/page ↓ | Median ms/page ↓ |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in sorted(rows, key=lambda r: (-r["recall"], r["noise"])):
        t = KIND[r["tool"]]
        out.append(f"| {r['tool']} | {t.kind} | {'yes' if t.main_content else 'no'} | {pct(r['recall'])} | "
                   f"{r['perfect_pages']}/{r['n_pages']} | {pct(r['noise'])} | {pct(r['structure'])} | "
                   f"{int(r['tokens_median']):,} | {r['ms']:.0f} |")

    out += ["", "## 2. Agentic Q&A: is the answer in what the agent reads? (22 questions, 1,000-token budget)", "",
            "| Tool | Anywhere in output | First 1k tokens | Tool's own query mode | Same BM25 ranker on its output |",
            "| --- | --- | --- | --- | --- |"]
    for r in sorted(rows, key=lambda r: (-r["qa_native"], -r["qa_bm25"])):
        own = pct(r["qa_native"]) if KIND[r["tool"]].own_query else "n/a"
        out.append(f"| {r['tool']} | {pct(r['qa_anywhere'])} | {pct(r['qa_first'])} | {own} | {pct(r['qa_bm25'])} |")

    out += ["", "## 3. Live fetch with each tool's own fetcher (5 pages, 1 JavaScript-only)", "",
            "| Tool | JS-only page | Recall on other 4 | Median seconds/page |", "| --- | --- | --- | --- |"]
    lrows = []
    for tool, pages in live.items():
        js = sum(pages["js_quotes"]["facts"].values()) / len(pages["js_quotes"]["facts"])
        other = [v for k, p in pages.items() if k != "js_quotes" for v in p["facts"].values()]
        secs = statistics.median(p["seconds"] for p in pages.values())
        lrows.append((tool, js, sum(other) / len(other), secs))
    for tool, js, rec, secs in sorted(lrows, key=lambda r: (-r[1], -r[2], r[3])):
        out.append(f"| {tool} | {'✅' if js == 1 else '❌'} | {pct(rec)} | {secs:.2f} |")

    out += ["", "## 4. Site crawl: quotes.toscrape.com, 30-page budget, depth ≤ 3", "",
            "| Crawler | Pages | Seconds | Pages/s | Fact 1 link deep | 2 links deep | 3 links deep |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for name, r in crawl.items():
        qs = {q["depth"]: q["answer_in_top_passages"] for q in r["questions"]}
        out.append(f"| {name} | {r['pages']} | {r['seconds']} | {r['pages_per_sec']} | "
                   + " | ".join("✅" if qs[d] else "❌" for d in (1, 2, 3)) + " |")

    held = os.path.join(HERE, "heldout", "results.txt")
    if os.path.exists(held):
        out += ["", "## 5. Held-out pages (10 pages never used for tuning; see heldout/)", "", "```"]
        out += [l.replace("TOTAL ", "") for l in open(held).read().splitlines()]
        out += ["```"]

    out += ["", "## Per-page content recall (snapshots)", "",
            "| Tool | " + " | ".join(next(iter(ext.values())).keys()) + " |",
            "| --- |" + " --- |" * len(next(iter(ext.values())))]
    for tool, pages in ext.items():
        cells = [pct(sum(p["facts"].values()) / len(p["facts"])) for p in pages.values()]
        out.append(f"| {tool} | " + " | ".join(cells) + " |")
    open(os.path.join(R, "RESULTS.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
