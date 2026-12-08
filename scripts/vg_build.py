"""Visual grammar step 3: labels + sentences -> data/visual_grammar.json (+ numbers for docs/VISUAL_GRAMMAR.md).

Label files: data/vg/labels/*.txt, one line per sentence (hand-labelled from the contact sheets):
    ID | types | hero | props | n | pos | text | cam | add
    types : 1-2 codes from TYPES, main first, joined by "+"   (e.g. PER+ACT)
    hero  : who:pose  ("Jonah:run", "presenter:point", "-" = no character)
    props : comma list of cutout props/objects ("-" = none)
    n     : cutouts on screen at frame 1/2/3 (characters + props), e.g. 1/2/3
    pos   : hero third + prop thirds, e.g. "H:L P:R,C"   (L/C/R, T/B for top/bottom rows optional)
    text  : text devices, comma list from TEXT codes ("-" = none)
    cam   : camera/transition codes, comma list from CAM codes
    add   : how new things arrive inside the sentence (free short note, "-" = nothing new)
Run: .venv/Scripts/python -I scripts/vg_build.py
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent.parent
VG = ROOT / "data" / "vg"

TYPES = {
    "HOOK": "opening tease / promise of the video",
    "PER": "a person is named or introduced",
    "PLACE": "a place / land / city / journey stop",
    "NUM": "a number, amount, size or count",
    "TIME": "a date, era, age or duration",
    "ACT": "a physical action or event happens",
    "EMO": "an emotion or inner state",
    "VERSE": "a Bible quote is read",
    "Q": "a question to the viewer or rhetorical question",
    "CON": "contrast: but / however / instead / versus",
    "LIST": "a list of items / steps",
    "CLAIM": "a statement of fact or teaching point",
    "ARG": "a critic's objection or an argument step",
    "CAUSE": "reason or consequence (because / so / therefore)",
    "DIAL": "someone speaks (dialogue, 'he said')",
    "WORD": "word study: Hebrew/Greek word, meaning of a name",
    "GOD": "God speaks or acts",
    "OBJ": "an object is the focus (ark, idol, coin, tree)",
    "CTA": "viewer address: subscribe / comment / you",
    "LINK": "bridge / signpost ('let's look', 'here's the thing')",
    "SUM": "summary / recap / conclusion",
}
TEXT = {
    "kw": "big keyword", "red": "red/negative keyword", "stack": "2-3 line stack", "sub": "small line above/below keyword",
    "label": "name/place label on a cutout", "plabel": "label under a prop", "verse": "verse card", "num": "big number",
    "q": "question word", "bubble": "speech bubble", "title": "chapter/section title", "dict": "dictionary card",
    "list": "list/checklist", "map": "map labels/route", "date": "date/year", "vs": "A vs B text", "quote": "quote card (non-Bible)",
    "build": "word-by-word build", "swap": "word swaps in place", "tag": "trait tag under a name", "emote": "emote icon (!?)",
    "cta": "subscribe/comment card",
}
CAM = {
    "push": "slow push in", "pull": "pull out", "pan": "pan", "cut": "hard cut", "diss": "dissolve", "whip": "whip/slide",
    "zoomT": "zoom transition", "punch": "fast punch-in", "shake": "shake", "split": "split screen", "still": "no visible move",
    "rack": "rack focus / blur", "freeze": "freeze + presenter interrupt", "track": "tracking move with subject",
}


def parse_labels():
    out = {}
    for p in sorted((VG / "labels").glob("*.txt")):
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [x.strip() for x in line.split("|")]
            if len(parts) < 9:
                parts += ["-"] * (9 - len(parts))
            rid, types, hero, props, n, pos, text, cam, add = parts[:9]
            ns = [int(x) for x in re.findall(r"\d+", n)] or [0]
            out[rid] = {
                "types": [t for t in types.split("+") if t in TYPES] or ["CLAIM"],
                "hero": hero if hero not in ("-", "") else None,
                "props": [x.strip() for x in props.split(",") if x.strip() not in ("-", "")],
                "n": ns,
                "pos": pos if pos != "-" else "",
                "textdev": [x.strip() for x in text.split(",") if x.strip() not in ("-", "")],
                "cam": [x.strip() for x in cam.split(",") if x.strip() not in ("-", "")],
                "add": add if add != "-" else "",
            }
    return out


def stem(w):
    w = w.lower()
    for suf in ("ies", "es", "s", "ing", "ed"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def named(prop, text):
    words = {stem(w) for w in re.findall(r"[a-zA-Z']+", text)}
    return any(stem(w) in words for w in re.findall(r"[a-zA-Z']+", prop) if len(w) > 2)


def pct(c, n):
    return round(100 * c / n) if n else 0


def main():
    sent = json.loads((VG / "sentences.json").read_text(encoding="utf-8"))
    labels = parse_labels()
    rows = []
    for r in sent["rows"]:
        lab = labels.get(r["id"])
        if not lab:
            continue
        lab = dict(lab)
        lab["named"] = [p for p in lab["props"] if named(p, r["text"])]
        rows.append({**{k: r[k] for k in ("id", "video", "window", "t0", "t1", "text")},
                     "dur": round(r["t1"] - r["t0"], 2), "cuts": len(r["cuts_inside"]), **lab})
    prev = {}
    for r in rows:
        key = (r["video"], r["window"])
        before = prev.get(key, set())
        norm = lambda x: re.sub(r"\s*x\d+$", "", x.lower()).strip()
        r["new_props"] = [p for p in r["props"] if norm(p) not in before]
        r["new_named"] = [p for p in r["new_props"] if p in r["named"]]
        prev[key] = {norm(p) for p in r["props"]}
    by_type = defaultdict(list)
    for r in rows:
        for t in r["types"]:
            by_type[t].append(r)  # main or second type
    rules = {}
    for t in TYPES:
        rs = by_type.get(t, [])
        if not rs:
            continue
        n = len(rs)
        nmid = [r["n"][len(r["n"]) // 2] for r in rs]
        nmax = [max(r["n"]) for r in rs]
        heroes = Counter((r["hero"] or "-").split(":")[0] if r["hero"] else "none" for r in rs)
        poses = Counter(r["hero"].split(":")[1] for r in rs if r["hero"] and ":" in r["hero"])
        text_c = Counter(x for r in rs for x in (r["textdev"] or ["none"]))
        cam_c = Counter(x for r in rs for x in (r["cam"] or ["still"]))
        props_all = [p for r in rs for p in r["props"]]
        named_all = [p for r in rs for p in r["named"]]
        added = sum(1 for r in rs if len(r["n"]) > 1 and r["n"][-1] > r["n"][0])
        rules[t] = {
            "meaning": TYPES[t],
            "rows": n,
            "share_pct": pct(n, len(rows)),
            "main_type_rows": sum(1 for r in rs if r["types"][0] == t),
            "cutouts_on_screen": {"median": median(nmid), "mean": round(mean(nmid), 2), "max_mean": round(mean(nmax), 2)},
            "has_prop_pct": pct(sum(1 for r in rs if r["props"]), n),
            "props_per_sentence": round(len(props_all) / n, 2),
            "props_named_by_voice_pct": pct(len(named_all), len(props_all)),
            "new_cutout_inside_sentence_pct": pct(added, n),
            "new_props_per_sentence": round(sum(len(r["new_props"]) for r in rs) / n, 2),
            "new_props_named_by_voice_pct": pct(sum(len(r["new_named"]) for r in rs), sum(len(r["new_props"]) for r in rs)),
            "zero_cutout_pct": pct(sum(1 for r in rs if max(r["n"]) == 0), n),
            "hero_third_pct": {k: pct(sum(1 for r in rs if re.search(r"H:" + k, r["pos"])), n) for k in "LCR"},
            "hero_pct": pct(sum(1 for r in rs if r["hero"]), n),
            "hero_kinds": dict(heroes.most_common(6)),
            "hero_poses": dict(poses.most_common(8)),
            "text_devices_pct": {k: pct(v, n) for k, v in text_c.most_common(8)},
            "camera_pct": {k: pct(v, n) for k, v in cam_c.most_common(6)},
            "cuts_per_sentence": round(mean(r["cuts"] for r in rs), 2),
            "median_dur_s": median(r["dur"] for r in rs),
            "top_props": [p for p, _ in Counter(props_all).most_common(12)],
            "examples": [{"id": r["id"], "say": r["text"], "hero": r["hero"], "props": r["props"], "named": r["named"],
                          "n": r["n"], "pos": r["pos"], "text_devices": r["textdev"], "cam": r["cam"], "add": r["add"]}
                         for r in sorted(rs, key=lambda r: -max(r["n"]))[:6]],
        }
    per_video = {}
    for v in sorted({r["video"] for r in rows}):
        rs = [r for r in rows if r["video"] == v]
        mins = sum(r["dur"] for r in rs) / 60
        per_video[v] = {
            "rows": len(rs),
            "cutouts_on_screen_mean": round(mean(r["n"][len(r["n"]) // 2] for r in rs), 2),
            "has_prop_pct": pct(sum(1 for r in rs if r["props"]), len(rs)),
            "props_named_pct": pct(sum(len(r["named"]) for r in rs), sum(len(r["props"]) for r in rs)),
            "new_props_per_min": round(sum(len(r["new_props"]) for r in rs) / mins, 1),
            "new_props_named_pct": pct(sum(len(r["new_named"]) for r in rs), sum(len(r["new_props"]) for r in rs)),
            "cuts_per_min": round(sum(r["cuts"] for r in rs) / mins, 1),
            "zero_cutout_pct": pct(sum(1 for r in rs if max(r["n"]) == 0), len(rs)),
            "new_inside_sentence_pct": pct(sum(1 for r in rs if len(r["n"]) > 1 and r["n"][-1] > r["n"][0]), len(rs)),
            "type_mix_pct": {k: pct(c, len(rs)) for k, c in Counter(r["types"][0] for r in rs).most_common(8)},
        }
    def block(rs):
        mins = sum(r["dur"] for r in rs) / 60
        return {
            "rows": len(rs), "minutes": round(mins, 1),
            "cutouts_on_screen_mean": round(mean(r["n"][len(r["n"]) // 2] for r in rs), 2),
            "new_props_per_min": round(sum(len(r["new_props"]) for r in rs) / mins, 1),
            "cuts_per_min": round(sum(r["cuts"] for r in rs) / mins, 1),
            "sentence_with_new_prop_pct": pct(sum(1 for r in rs if r["new_props"]), len(rs)),
            "new_cutout_inside_sentence_pct": pct(sum(1 for r in rs if len(r["n"]) > 1 and r["n"][-1] > r["n"][0]), len(rs)),
            "zero_cutout_pct": pct(sum(1 for r in rs if max(r["n"]) == 0), len(rs)),
            "text_pct": {k: pct(v, len(rs)) for k, v in Counter(x for r in rs for x in (r["textdev"] or ["none"])).most_common(12)},
            "camera_pct": {k: pct(v, len(rs)) for k, v in Counter(x for r in rs for x in (r["cam"] or ["still"])).most_common(10)},
            "hero_third_pct": {k: pct(sum(1 for r in rs if re.search(r"H:" + k, r["pos"])), len(rs)) for k in "LCR"},
            "presenter_pct": pct(sum(1 for r in rs if r["hero"] and r["hero"].startswith("presenter")), len(rs)),
            "god_symbol_pct": pct(sum(1 for r in rs if any("god crown" in p.lower() or "god hand" in p.lower() for p in r["props"])), len(rs)),
        }
    overall = {"all": block(rows), "first_3_min": block([r for r in rows if r["window"] == 0]),
               "later_windows": block([r for r in rows if r["window"] > 0])}
    def block(rs):
        mins = sum(r["dur"] for r in rs) / 60
        return {
            "rows": len(rs), "minutes": round(mins, 1),
            "cutouts_on_screen_mean": round(mean(r["n"][len(r["n"]) // 2] for r in rs), 2),
            "new_props_per_min": round(sum(len(r["new_props"]) for r in rs) / mins, 1),
            "cuts_per_min": round(sum(r["cuts"] for r in rs) / mins, 1),
            "sentence_with_new_prop_pct": pct(sum(1 for r in rs if r["new_props"]), len(rs)),
            "new_cutout_inside_sentence_pct": pct(sum(1 for r in rs if len(r["n"]) > 1 and r["n"][-1] > r["n"][0]), len(rs)),
            "zero_cutout_pct": pct(sum(1 for r in rs if max(r["n"]) == 0), len(rs)),
            "text_pct": {k: pct(v, len(rs)) for k, v in Counter(x for r in rs for x in (r["textdev"] or ["none"])).most_common(12)},
            "camera_pct": {k: pct(v, len(rs)) for k, v in Counter(x for r in rs for x in (r["cam"] or ["still"])).most_common(10)},
            "hero_third_pct": {k: pct(sum(1 for r in rs if re.search(r"H:" + k, r["pos"])), len(rs)) for k in "LCR"},
            "presenter_pct": pct(sum(1 for r in rs if r["hero"] and r["hero"].startswith("presenter")), len(rs)),
            "god_symbol_pct": pct(sum(1 for r in rs if any("god crown" in p.lower() or "god hand" in p.lower() for p in r["props"])), len(rs)),
        }
    overall = {"all": block(rows), "first_3_min": block([r for r in rows if r["window"] == 0]),
               "later_windows": block([r for r in rows if r["window"] > 0])}
    out = {
        "version": 1,
        "made": "2026-12-08",
        "source": sent["meta"],
        "how": "10 refs, first 3 min + 2 windows of 3 min (~40 % and ~75 %); sentence = word-timed faster-whisper; 3 frames per sentence (start/mid/end or one per sub-shot); labelled by eye from contact sheets data/vg/sheets/",
        "vocab": {"types": TYPES, "text": TEXT, "cam": CAM},
        "overall": overall,
        "rules_by_type": rules,
        "per_video": per_video,
        "rows": rows,
    }
    hand = VG / "rules_handmade.json"
    if hand.exists():
        out.update(json.loads(hand.read_text(encoding="utf-8")))
    pc = Counter()
    for r in rows:
        for p in r["new_props"]:
            pc[re.sub(r"\(.*?\)", "", re.sub(r"\s*x\d+$", "", p.lower())).strip()] += 1
    out["prop_frequency"] = dict(pc.most_common(120))
    old = VG.parent / "visual_grammar.json"
    # full version (with the reference videos' spoken sentences) stays on this PC; the pushed file has no transcript text
    (VG / "visual_grammar_full.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    pub = json.loads(json.dumps(out))
    for r in pub["rows"]:
        r.pop("text", None)
    for t in pub["rules_by_type"].values():
        for ex in t.get("examples", []):
            ex.pop("say", None)
    old.write_text(json.dumps(pub, ensure_ascii=False, indent=1), encoding="utf-8")
    print("rows", len(rows), "types", {t: v["rows"] for t, v in rules.items()})


if __name__ == "__main__":
    main()
