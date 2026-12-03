"""Make voice, sounds and mix ONLY from the paid cache (no API key, so it can never spend credits).
If anything is not cached it stops with an error instead of paying. usage: python produce_cached.py <project_dir>"""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
import ai33, produce, paidcache  # noqa: E402

proj = Path(sys.argv[1])
st = json.loads((ROOT / "app_settings.json").read_text(encoding="utf-8"))
cache = paidcache.PaidCache(ROOT / "cache")
est = produce.estimate(proj, st, cache)
if est["credits"]:
    sys.exit(f"Not everything is cached ({est['credits']} credits needed) - use the app, which shows the cost first.")
r = produce.run(proj, st, ai33.Ai33(""), cache, lambda stage, k, n, m: print(stage, k, n, m, flush=True))
print("done:", r["seconds"], "s, missing images:", r["missing_images"] or "none")
