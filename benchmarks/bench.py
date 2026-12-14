"""Benchmark Paser against other HTML→text/Markdown tools.

    python bench.py extract   # Test 1 + 2: extraction quality/speed and agent QA on identical snapshots
    python bench.py live      # Test 3: each tool fetches live URLs itself (incl. a JavaScript-only page)

Outputs: results/<test>.json and results/outputs/<tool>/<page>.md for inspection.
"""

from __future__ import annotations

import json
import os
import re
import statistics
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from paser.chunking import chunk_markdown, select_relevant  # noqa: E402
from tools import ALL_TOOLS  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
GT = json.load(open(os.path.join(HERE, "ground_truth.json")))
META = json.load(open(os.path.join(HERE, "snapshots", "meta.json")))
RESULTS = os.path.join(HERE, "results")
BUDGET = 1000  # tokens an agent is willing to spend per question
CHARS = BUDGET * 4


def norm(text: str) -> str:
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.translate(str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', " ": " "}))
    text = re.sub(r"[*_`#>|\\]", " ", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def contains(haystack_norm: str, needle: str) -> bool:
    return norm(needle) in haystack_norm


def structure(text: str) -> dict:
    return {
        "headings": bool(re.search(r"^#{1,6} \S", text, re.M)),
        "tables": bool(re.search(r"^\s*\|?[\s:]*-{3,}[\s:]*\|", text, re.M)),
        "code": "```" in text or "~~~" in text or "[code]" in text,
    }


def shared_bm25(text: str, q: str) -> str:
    chunks = chunk_markdown(text, max_tokens=250, merge=False)
    return "\n\n".join(c.text for c in select_relevant(chunks, q, BUDGET))


def save_output(tool: str, page: str, text: str) -> None:
    d = os.path.join(RESULTS, "outputs", tool)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, page + ".md"), "w", encoding="utf-8") as fh:
        fh.write(text)


def run_extract(tool_names=None) -> None:
    pages = {k: v for k, v in GT["pages"].items() if not v.get("live_only")}
    out_path = os.path.join(RESULTS, "extract.json")
    results = json.load(open(out_path)) if os.path.exists(out_path) else {}
    for cls in ALL_TOOLS:
        if tool_names and cls.name not in tool_names:
            continue
        print(f"== {cls.name}", flush=True)
        try:
            tool = cls()
        except Exception as exc:  # noqa: BLE001
            print("   could not start:", exc)
            continue
        per_page = {}
        for page, gt in pages.items():
            html = open(os.path.join(HERE, "snapshots", page + ".html"), "rb").read()
            url = META[page]["url"]
            row = {"error": None}
            try:
                runs = 1 if cls.name == "jina-reader" else 3
                times = []
                for _ in range(runs):
                    t0 = time.perf_counter()
                    text = tool.extract(html, url) or ""
                    times.append(time.perf_counter() - t0)
                row["seconds"] = statistics.median(times)
            except Exception as exc:  # noqa: BLE001
                row.update(error=f"{type(exc).__name__}: {exc}"[:300], seconds=None)
                text = ""
                traceback.print_exc(limit=1)
            save_output(cls.name, page, text)
            n = norm(text)
            row["tokens"] = len(text) // 4
            row["facts"] = {f: contains(n, f) for f in gt["facts"]}
            row["noise"] = {f: contains(n, f) for f in gt["noise"]}
            row["structure"] = {k: v for k, v in structure(text).items() if gt["structure"].get(k)}
            qa = []
            for item in gt["questions"]:
                q, a = item["q"], item["a"]
                naive = text[:CHARS]
                native = naive
                if cls.own_query and not row["error"]:
                    try:
                        native = tool.query(html, url, q, BUDGET)[:CHARS]
                    except Exception as exc:  # noqa: BLE001
                        print("   query failed:", exc)
                qa.append({
                    "q": q,
                    "anywhere": contains(n, a),
                    "first_1k_tokens": contains(norm(naive), a),
                    "native_query": contains(norm(native), a),
                    "shared_bm25": contains(norm(shared_bm25(text, q)), a),
                })
            row["qa"] = qa
            per_page[page] = row
            recall = sum(row["facts"].values()) / len(row["facts"])
            print(f"   {page:14s} recall={recall:.2f} tokens={row['tokens']:>6} "
                  f"t={row['seconds'] if row['seconds'] is None else round(row['seconds'], 3)}"
                  + (f"  ERROR {row['error'][:80]}" if row["error"] else ""), flush=True)
        results[cls.name] = per_page
        os.makedirs(RESULTS, exist_ok=True)
        json.dump(results, open(out_path, "w"), indent=1)


LIVE_PAGES = ["js_quotes", "ecommerce", "python_docs", "news_blog", "install_docs"]


def run_live(tool_names=None) -> None:
    out_path = os.path.join(RESULTS, "live.json")
    results = json.load(open(out_path)) if os.path.exists(out_path) else {}
    for cls in ALL_TOOLS:
        if tool_names and cls.name not in tool_names:
            continue
        print(f"== {cls.name}", flush=True)
        tool = cls()
        per_page = {}
        for page in LIVE_PAGES:
            gt = GT["pages"][page]
            url = META[page]["url"]
            row = {"error": None}
            t0 = time.perf_counter()
            try:
                text = tool.fetch(url) or ""
            except Exception as exc:  # noqa: BLE001
                text = ""
                row["error"] = f"{type(exc).__name__}: {exc}"[:300]
            row["seconds"] = time.perf_counter() - t0
            save_output(cls.name, "live_" + page, text)
            n = norm(text)
            row["facts"] = {f: contains(n, f) for f in gt["facts"]}
            row["tokens"] = len(text) // 4
            per_page[page] = row
            recall = sum(row["facts"].values()) / len(row["facts"])
            print(f"   {page:14s} recall={recall:.2f} t={row['seconds']:.2f}s"
                  + (f"  ERROR {row['error'][:80]}" if row["error"] else ""), flush=True)
        results[cls.name] = per_page
        os.makedirs(RESULTS, exist_ok=True)
        json.dump(results, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "extract"
    names = sys.argv[2:] or None
    {"extract": run_extract, "live": run_live}[cmd](names)
    os._exit(0)  # crawl4ai's background loop/browser would otherwise keep the process alive
