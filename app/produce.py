"""Step 3 of the Studio page: voice, music and sound effects, start to finish.
estimate() is free and shows the credits first; run() then does: voice -> real timing -> sound library -> mix."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice, sound, mix, resolve  # noqa: E402


def estimate(project: Path, st, cache):
    v = voice.estimate(project, st, cache)
    tl, _ = resolve.resolve(project, st)  # estimated timing is enough to know which SFX are used
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    s = sound.estimate(plan, tl)
    return {"voice": v, "sound": s, "credits": v["credits"] + s["credits"]}


def run(project: Path, st, api, cache, progress=None):
    def p(stage, k, n, msg):
        if progress:
            progress(stage, k, n, msg)
    info = voice.make_voice(project, st, api, cache, lambda k, n, m: p("Voice", k, n, m))
    p("Timing", 0, 1, "matching every word to the picture")
    tl, missing = resolve.resolve(project, st)
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    sound.make_library(api, cache, plan, tl, lambda k, n, m: p("Sound library", k, n, m))
    p("Mix", 0, 1, "mixing voice, music and sound effects")
    m = mix.run(project, st)
    tl, missing = resolve.resolve(project, st)  # now with the mixed audio attached
    return {"voice": info, "mix": m, "seconds": round(tl["durationInFrames"] / tl["fps"], 1), "missing_images": missing}
