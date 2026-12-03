"""Density check of a plan against the reference targets (free). usage: python plan_stats.py <plan.json>
Uses estimated timing (180 wpm) so it works before the voice exists."""
import json, re, sys
from collections import Counter
from pathlib import Path

WPM = 180


def run(p: Path):
    plan = json.loads(p.read_text(encoding="utf-8"))
    sc = plan["scenes"]
    words = [len(re.findall(r"[A-Za-z0-9']+", s["text"])) for s in sc]
    secs = [w * 60 / WPM + float(s.get("pause_after", 0)) + 0.3 for w, s in zip(words, sc)]
    total = sum(secs)
    mins = total / 60
    # "events": text blocks + non-bg layer entrances + connectors
    ev = [len(s.get("text_blocks", [])) + sum(1 for L in s.get("layers", []) if L.get("role") != "bg" and (L.get("enter") or {}).get("type", "cut") != "cut")
          + len(s.get("connectors", [])) for s in sc]
    bg_changes = 0
    prev = None
    for s in sc:
        bg = next((L["asset"] for L in s.get("layers", []) if L.get("role") == "bg"), None)
        if bg != prev:
            bg_changes += 1
        prev = bg
    kw = sum(1 for s in sc for t in s.get("text_blocks", []) if t.get("style") in ("keyword", "number", "big_word"))
    bare = [s["id"] for s, e in zip(sc, ev) if e == 0]
    gaps = [s["id"] for s, e, t in zip(sc, ev, secs) if t > 3.5 and e < 2]
    cam = Counter((s.get("camera") or {}).get("move", "hold") for s in sc)
    frames = sum(1 for s in sc if (s.get("camera") or {}).get("frame"))
    presenter = sum(1 for s in sc if s.get("freeze_prev"))
    rep = {
        "minutes": round(mins, 1), "scenes": len(sc), "scenes_per_min": round(len(sc) / mins, 1),
        "painting_changes_per_min": round(bg_changes / mins, 1), "keywords_per_min": round(kw / mins, 1),
        "events_per_min": round(sum(ev) / mins, 1), "scenes_with_crops": frames, "presenter_interrupts": presenter,
        "camera": dict(cam), "music_segments": len(plan.get("music_segments", [])), "chapters": len(plan.get("chapters", [])),
        "assets": len([a for a in plan.get("assets", [])]),
    }
    fixes = []
    if rep["scenes_per_min"] < 7: fixes.append("too few scenes per minute (target 9–10): split long sentences")
    if rep["keywords_per_min"] < 3.0: fixes.append("too few keyword titles (target 3.5–4.5 per minute)")
    if rep["events_per_min"] < 20: fixes.append("too little happening (target a new element every 1–3 s ≈ 20–40 per minute)")
    if bare: fixes.append(f"scenes with nothing but a background: {', '.join(bare[:15])}")
    if gaps: fixes.append(f"long scenes with fewer than 2 events: {', '.join(gaps[:15])}")
    if mins > 3 and presenter < mins / 2.5: fixes.append("add presenter interrupts (one every 1–2 min)")
    if mins > 3 and rep["music_segments"] < mins / 4: fixes.append("add music segments (one per chapter / ~2.5 min)")
    if frames < len(sc) * 0.2: fixes.append("use camera.frame crops so one painting carries 3–8 scenes")
    rep["fix"] = fixes or ["looks dense enough"]
    return rep


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=1))
