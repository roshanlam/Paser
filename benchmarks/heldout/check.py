"""Score Paser (from the package on sys.path) on the held-out pages. Usage: python heldout/check.py [tool]"""
import json, os, sys, time, warnings
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from bench import norm, contains  # noqa: E402
GT = json.load(open(os.path.join(HERE, "ground_truth.json")))["pages"]
META = json.load(open(os.path.join(HERE, "meta.json")))
name = sys.argv[1] if len(sys.argv) > 1 else "paser"
if name == "paser":
    from paser import Paser
    p = Paser(render="never", respect_robots=False)
    run = lambda html, url: p.convert_bytes(html, mimetype="text/html", url=url).markdown
else:
    import tools
    t = {c.name: c for c in tools.ALL_TOOLS}[name]()
    run = t.extract
F = N = Ft = Nt = 0
tok = []
for page, gt in GT.items():
    html = open(os.path.join(HERE, page + ".html"), "rb").read()
    t0 = time.perf_counter(); text = run(html, META[page]["url"]) or ""; dt = time.perf_counter() - t0
    n = norm(text)
    f = [x for x in gt["facts"] if contains(n, x)]; z = [x for x in gt["noise"] if contains(n, x)]
    F += len(f); Ft += len(gt["facts"]); N += len(z); Nt += len(gt["noise"]); tok.append(len(text) // 4)
    print(f"{page:14s} facts {len(f)}/{len(gt['facts'])}  noise {len(z)}/{len(gt['noise'])}  tokens {len(text)//4:>6}  {dt*1000:.0f}ms"
          + (f"  MISSING {[x for x in gt['facts'] if x not in f]}" if len(f) < len(gt['facts']) else "")
          + (f"  LEAKED {z}" if z else ""))
print(f"TOTAL {name}: facts {F}/{Ft} = {F/Ft:.0%}   noise leaked {N}/{Nt} = {N/Nt:.0%}   total tokens {sum(tok)}")
sys.stdout.flush(); os._exit(0)
