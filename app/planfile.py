"""Read and check plan.json (format: docs/PLAN_FORMAT.md). Free, local, no API calls."""
import json, re
from collections import Counter
from pathlib import Path

ASSET_RE = re.compile(r"^(bg|ch|pr|fx|card)-[a-z0-9]+(-[a-z0-9]+)*-\d{2}$")
WORLDS = {"EDEN", "EXILE", "PAPER", "DESERT", "CURSE", "COSMOS", "GLORY"}
SHOTS = {"wide", "medium", "close", "card"}
ENTERS = {"cut", "rise", "slide_l", "slide_r", "slide_up", "pop", "drop", "fade", "draw", "grow", "ghost", "peek"}
TEXT_STYLES = {"keyword", "stack", "label", "verse_card", "bubble", "big_word", "number", "chapter_title", "note", "dict", "tiles", "emote", "stops", "checklist", "numbered", "counter", "roadmap", "caption_bar", "acronym", "evidence", "sticky", "ruler", "orbit", "branch", "equation", "quote_badge", "bars", "pause", "measure", "progress", "bible_map", "distance", "pyramid", "chapter_card", "word_study", "count_tiles", "date_stamp", "map_inset", "clock", "morph", "choice", "mascot", "recap"}
BUILTIN = ("bg-builtin-grid", "bg-builtin-bible_page", "bg-builtin-desk", "bg-builtin-night", "bg-builtin-glory", "bg-builtin-speedlines", "bg-builtin-library")


def words_of(text):
    return re.findall(r"[A-Za-z0-9']+", text)


def anchor_ok(at, words):
    if isinstance(at, int):
        return 0 <= at < max(1, len(words))
    if isinstance(at, str):
        return at.lower().strip(".,!?") in [w.lower() for w in words] or any(at.lower() in w.lower() for w in words)
    return False


def check(path: Path):
    errors, warnings = [], []
    try:
        plan = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return {"errors": [f"plan.json cannot be read: {e}"], "warnings": [], "stats": {}}
    assets = {a.get("id"): a for a in plan.get("assets", [])}
    cast = plan.get("cast", {})
    scenes = plan.get("scenes", [])
    for aid, a in assets.items():
        if not aid or not ASSET_RE.match(aid):
            errors.append(f"asset id '{aid}' does not follow the naming rule (e.g. pr-apple-01)")
        if a.get("kind") in ("ch", "pr") and not a.get("cutout", False):
            warnings.append(f"{aid}: characters/props should be cutouts on green")
    seen = set()
    for s in scenes:
        sid = s.get("id", "?")
        if sid in seen:
            errors.append(f"{sid}: duplicate scene id")
        seen.add(sid)
        w = words_of(s.get("text", ""))
        if not w:
            errors.append(f"{sid}: no spoken text")
        if s.get("speaker") not in cast:
            errors.append(f"{sid}: speaker '{s.get('speaker')}' is not in cast")
        if s.get("world") not in WORLDS:
            warnings.append(f"{sid}: unknown world '{s.get('world')}'")
        if s.get("shot") not in SHOTS:
            warnings.append(f"{sid}: unknown shot '{s.get('shot')}'")
        for i, L in enumerate(s.get("layers", [])):
            if L.get("asset") not in assets and L.get("asset") not in BUILTIN and not str(L.get("asset")).startswith("fx-builtin-"):
                errors.append(f"{sid} layer {i}: asset '{L.get('asset')}' is not in the assets list")
            e = L.get("enter")
            if e:
                if e.get("type") not in ENTERS:
                    warnings.append(f"{sid} layer {i}: unknown entrance '{e.get('type')}'")
                if "at_word" in e and not anchor_ok(e["at_word"], w):
                    errors.append(f"{sid} layer {i}: entrance word '{e['at_word']}' is not in the line")
        for i, tb in enumerate(s.get("text_blocks", [])):
            if tb.get("style") not in TEXT_STYLES:
                warnings.append(f"{sid} text {i}: unknown style '{tb.get('style')}'")
            if "at_word" in tb and not anchor_ok(tb["at_word"], w):
                errors.append(f"{sid} text {i}: word '{tb['at_word']}' is not in the line")
        for x in s.get("sfx", []):
            if "at_word" in x and not anchor_ok(x["at_word"], w):
                errors.append(f"{sid} sfx: word '{x['at_word']}' is not in the line")
    # anti-repeat (warnings only)
    vts = [s.get("visual_type") for s in scenes]
    for k in range(1, len(vts)):
        if vts[k] and vts[k] == vts[k - 1] and scenes[k].get("intent") != "callback":
            warnings.append(f"{scenes[k].get('id')}: same visual type as the scene before ({vts[k]})")
    cnt = Counter(v for v in vts if v)
    for v, c in cnt.items():
        if len(scenes) >= 10 and c > int(0.22 * len(scenes)):
            warnings.append(f"{v} is used in {c} of {len(scenes)} scenes (cap {int(0.22 * len(scenes))})")
    words = sum(len(words_of(s.get("text", ""))) for s in scenes)
    stats = {"scenes": len(scenes), "assets": len(assets), "words": words,
             "chapters": len(plan.get("chapters", [])), "music_segments": len(plan.get("music_segments", [])),
             "kinds": dict(Counter(a.get("kind") for a in assets.values())),
             "speakers": dict(Counter(s.get("speaker") for s in scenes)),
             "doubt": plan.get("qc", {}).get("doubt_scenes", [])}
    return {"errors": errors, "warnings": warnings, "stats": stats, "title": plan.get("meta", {}).get("title", "")}


def report_text(rep):
    s = rep.get("stats", {})
    lines = [f"Title: {rep.get('title', '')}",
             f"Scenes: {s.get('scenes')}   Words: {s.get('words')}   Chapters: {s.get('chapters')}   "
             f"Music segments: {s.get('music_segments')}",
             f"Assets: {s.get('assets')}  {s.get('kinds')}",
             f"Speakers: {s.get('speakers')}",
             f"Scenes the planner is unsure about: {', '.join(s.get('doubt', [])) or '-'}", ""]
    if rep["errors"]:
        lines += ["PROBLEMS (must fix):"] + [f"  ✗ {e}" for e in rep["errors"]] + [""]
    if rep["warnings"]:
        lines += ["Notes:"] + [f"  • {w}" for w in rep["warnings"][:60]]
    if not rep["errors"] and not rep["warnings"]:
        lines.append("Everything checks out.")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    print(report_text(check(Path(sys.argv[1]))))
