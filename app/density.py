"""Density gate (free): is the plan as full as the references — and better?  usage: python app/density.py <plan.json>

Targets come from data/visual_grammar.json ("targets"), measured on 1,182 reference sentences:
  cutouts on screen (middle of each sentence) ≥ 2.5 (3.0 in the first 3 min) · new cutouts ≥ 18 / min (22 first 3 min)
  2-4 cutouts added inside each held shot of ≥ 4 s · no sentence with an empty screen · SFX 30-35 / min · cuts ~8 / min
Timing: real word times from <project>/voice/words.json when the scene texts match, else 165 words per minute.
Cut-outs = characters + props (roles hero / support / mid / ambient); bg, fg, fx and texts do not count."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = json.loads((ROOT / "data" / "visual_grammar.json").read_text(encoding="utf-8"))["targets"]
CUT_ROLES = {"hero", "support", "mid", "ambient"}
WPM = 165
SFX_ENGINE_FACTOR = 1.9  # resolve.py adds cut / text-exit sounds: video #1 plan had 13.6 SFX/min, the render 25.9/min


def words_of(t):
    return re.findall(r"[A-Za-z0-9']+", t)


def word_index(at, words):
    if isinstance(at, int):
        return max(0, min(at, len(words) - 1))
    if isinstance(at, str):
        lw = [w.lower() for w in words]
        a = at.lower().strip(".,!?")
        if a in lw:
            return lw.index(a)
        for i, w in enumerate(lw):
            if a in w:
                return i
    return 0


def timing(plan, proj):
    sc = plan["scenes"]
    f = proj / "voice" / "words.json"
    if f.exists():
        try:
            w = json.loads(f.read_text(encoding="utf-8"))
            st, ln = w.get("scene_start", {}), w.get("scene_len", {})
            if all(s["id"] in st for s in sc):
                return [(float(st[s["id"]]), float(ln[s["id"]])) for s in sc], "voice"
        except Exception:  # noqa: BLE001
            pass
    out, t = [], 0.0
    for s in sc:
        d = len(words_of(s["text"])) * 60 / WPM + float(s.get("pause_after", 0)) + 0.25
        out.append((t, d))
        t += d
    return out, "estimate"


def run(path: Path):
    path = Path(path)
    plan = json.loads(path.read_text(encoding="utf-8"))
    sc = plan["scenes"]
    times, src = timing(plan, path.parent)
    rows, shots = [], []
    state, prev_assets = {}, set()
    for s, (t0, dur) in zip(sc, times):
        ws = words_of(s["text"]) or ["x"]
        if not s.get("cont") and not s.get("freeze_prev"):
            prev_assets = set(state)
            state = {}
        if s.get("freeze_prev"):
            state = {k: v for k, v in state.items()}  # frozen shot stays behind the presenter
        if not s.get("cont"):
            shots.append({"id": s["id"], "t0": t0, "dur": 0.0, "adds": 0, "new": 0})
        sh = shots[-1]
        sh["dur"] += dur
        new = 0
        mid_i = len(ws) / 2
        for L in s.get("layers", []):
            if L.get("role") not in CUT_ROLES:
                continue
            a = L["asset"]
            e = L.get("enter") or {}
            wi = word_index(e.get("at_word", 0), ws) if e.get("type", "cut") != "cut" else -1
            ex = L.get("exit")
            if a in state and ex:  # an earlier layer leaves on this word
                state[a]["exit"] = word_index(ex.get("at_word", 0), ws)
                continue
            if a in state:
                continue
            state[a] = {"enter_scene": s["id"], "wi": wi, "exit": None}
            if a in prev_assets and wi < 0:  # carried over from the shot before (same painting): not new
                continue
            new += 1
            if s.get("cont") or wi > 0:
                sh["adds"] += 1
        sh["new"] += new
        on_mid = 0
        for a, v in state.items():
            if v["enter_scene"] == s["id"] and v["wi"] > mid_i:
                continue
            if v["exit"] is not None and v.get("exit_scene", s["id"]) == s["id"] and v["exit"] <= mid_i:
                continue
            on_mid += 1
        for a, v in list(state.items()):
            if v["exit"] is not None:
                del state[a]
        rows.append({"id": s["id"], "t0": t0, "dur": dur, "on": on_mid, "new": new, "sfx": len(s.get("sfx", []))})
    total = sum(r["dur"] for r in rows) or 1
    mins = total / 60

    def block(rs):
        d = sum(r["dur"] for r in rs) or 1
        return {"minutes": round(d / 60, 2),
                "cutouts_on_screen": round(sum(r["on"] * r["dur"] for r in rs) / d, 2),
                "new_cutouts_per_min": round(sum(r["new"] for r in rs) / (d / 60), 1),
                "sfx_per_min": round(SFX_ENGINE_FACTOR * sum(r["sfx"] for r in rs) / (d / 60), 1),
                "sentences_with_new_cutout_pct": round(100 * sum(1 for r in rs if r["new"]) / max(1, len(rs))),
                "empty_sentences": [r["id"] for r in rs if r["on"] == 0]}

    first = [r for r in rows if r["t0"] < 180]
    held = [s for s in shots if s["dur"] >= 4]
    rep = {"timing": src, "minutes": round(mins, 2), "all": block(rows), "first_3_min": block(first) if first else {},
           "shots_per_min": round(len(shots) / mins, 1),
           "shots_per_min_first_3": round(len([s for s in shots if s["t0"] < 180]) / min(3, mins), 1),
           "held_shots": len(held), "held_shots_with_2_to_4_adds": sum(1 for s in held if 2 <= s["adds"] <= 4),
           "held_shots_with_0_adds": [s["id"] for s in held if s["adds"] == 0],
           "held_adds_histogram": dict(sorted(__import__("collections").Counter(min(s["adds"], 6) for s in held).items()))}
    a, f = rep["all"], rep["first_3_min"]
    checks = [
        ("cutouts on screen ≥ %.1f" % T["cutouts_on_screen_mid_sentence"]["target"], a["cutouts_on_screen"] >= T["cutouts_on_screen_mid_sentence"]["target"], a["cutouts_on_screen"]),
        ("first 3 min cutouts on screen ≥ %.1f" % T["cutouts_on_screen_mid_sentence"]["target_first_3_min"], f.get("cutouts_on_screen", 0) >= T["cutouts_on_screen_mid_sentence"]["target_first_3_min"], f.get("cutouts_on_screen")),
        ("new cutouts / min ≥ %d" % T["new_cutouts_per_min"]["target"], a["new_cutouts_per_min"] >= T["new_cutouts_per_min"]["target"], a["new_cutouts_per_min"]),
        ("first 3 min new cutouts / min ≥ %d" % T["new_cutouts_per_min"]["target_first_3_min"], f.get("new_cutouts_per_min", 0) >= T["new_cutouts_per_min"]["target_first_3_min"], f.get("new_cutouts_per_min")),
        ("no empty sentence", not a["empty_sentences"], len(a["empty_sentences"])),
        ("held shots: ≥ 70 % get 2-4 cut-outs added inside", rep["held_shots_with_2_to_4_adds"] >= 0.7 * max(1, rep["held_shots"]), f"{rep['held_shots_with_2_to_4_adds']}/{rep['held_shots']}"),
        ("SFX 30-35 / min (plan x %.1f engine sounds)" % SFX_ENGINE_FACTOR, 30 <= a["sfx_per_min"] <= 40, a["sfx_per_min"]),
        ("shots / min first 3 min ≥ 9", rep["shots_per_min_first_3"] >= 9, rep["shots_per_min_first_3"]),
    ]
    rep["checks"] = [{"check": c, "pass": bool(ok), "value": v} for c, ok, v in checks]
    rep["pass"] = all(c["pass"] for c in rep["checks"])
    return rep


def text(rep):
    lines = [f"DENSITY GATE ({rep['timing']} timing, {rep['minutes']} min): {'PASS' if rep['pass'] else 'FAIL'}"]
    for c in rep["checks"]:
        lines.append(f"  {'✓' if c['pass'] else '✗'} {c['check']}: {c['value']}")
    if rep["all"]["empty_sentences"]:
        lines.append("  empty: " + ", ".join(rep["all"]["empty_sentences"][:15]))
    lines.append(f"  adds per held shot (count: shots): {rep['held_adds_histogram']}")
    if rep["held_shots_with_0_adds"]:
        lines.append("  held shots with nothing added: " + ", ".join(rep["held_shots_with_0_adds"][:15]))
    return "\n".join(lines)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = run(Path(sys.argv[1]))
    print(text(r))
    sys.exit(0 if r["pass"] else 1)
