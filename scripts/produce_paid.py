"""Voice + sound effects + music + mix from the command line (the desktop app's step 3, for agents and servers).
PAID (ai33pro). Without --yes it only prints the cost and stops; with --yes it pays and makes everything through the
never-pay-twice cache (anything made before is reused for free).
usage: python scripts/produce_paid.py <project_dir> [--yes]"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
import ai33, paidcache, produce  # noqa: E402
from cli_common import CACHE, get_key, load_settings  # noqa: E402

proj = Path(sys.argv[1])
st = load_settings()
cache = paidcache.PaidCache(CACHE)
est = produce.estimate(proj, st, cache)
v, s = est["voice"], est["sound"]
print(f"Voice: {v['credits']} credits ({v['total_chars']} characters)")
print(f"Sound effects to make: {', '.join(s['sfx_to_make']) or 'none'}   Music moods to make: {', '.join(s['music_to_make']) or 'none'}")
print(f"TOTAL: {est['credits']} credits (music estimates may be low; check the ai33pro usage page)")
if "--yes" not in sys.argv:
    sys.exit("Nothing paid. Show this cost to the user, and run again with --yes only after they say yes.")
key = get_key()
if not key and est["credits"]:
    sys.exit("No API key: set AI33_API_KEY (environment or .env). Never print or commit the key.")
r = produce.run(proj, st, ai33.Ai33(key), cache, lambda stage, k, n, m: print(stage, k, n, m, flush=True))
print("done:", r["seconds"], "s, missing images:", r["missing_images"] or "none")
