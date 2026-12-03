"""plan.json (word anchors, frame fractions) -> build/timeline.json (exact frames) for the Remotion engine.

Word times come from voice/words.json once the voice is made (M4). Until then they are estimated at the
reference pace (176 wpm, small pauses at punctuation) so a preview can render with no voice at all.
Images are read from assets/cut/ (cutouts) or assets/ (backgrounds); build/ becomes the engine's public folder.
usage: python resolve.py <project_dir> [--settings app_settings.json]"""
import json, re, shutil, sys
from pathlib import Path
from PIL import Image

SHOT_ADULT = {"wide": 0.25, "medium": 0.68, "close": 1.2, "card": 0.68}
WPM = 176


def words_of(text):
    return re.findall(r"[A-Za-z0-9']+[.,!?;:]*", text)


def estimate_words(scenes):
    """{scene_id: [[word, start, end], ...]} with times relative to the scene start."""
    out = {}
    per = 60.0 / WPM
    for s in scenes:
        t, ws = 0.0, []
        for w in words_of(s["text"]):
            d = per * (0.6 + 0.08 * len(w.strip(".,!?;:")))  # long words take longer
            ws.append([w, round(t, 3), round(t + d, 3)])
            t += d + (0.28 if w[-1] in ".!?" else 0.14 if w[-1] in ",;:" else 0.0)
        out[s["id"]] = ws
    return out


def find_word(at, ws):
    if isinstance(at, int):
        return max(0, min(at, len(ws) - 1))
    a = str(at).lower().strip(".,!?")
    for i, (w, _, _) in enumerate(ws):
        if w.lower().strip(".,!?;:'") == a:
            return i
    for i, (w, _, _) in enumerate(ws):
        if a in w.lower():
            return i
    return 0


def image_info(project, aid):
    for p in [project / "assets" / "cut" / f"{aid}.png", project / "assets" / f"{aid}.png",
              project / "assets" / f"{aid}.jpg", project / "assets" / f"{aid}.webp"]:
        if p.exists():
            with Image.open(p) as im:
                return p, im.size
    return None, None


def resolve(project: Path, settings: dict | None = None):
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    meta = plan.get("meta", {})
    fps = int(meta.get("fps", 30))
    W, H = meta.get("resolution", [1920, 1080])
    scenes = plan["scenes"]
    assets = {a["id"]: a for a in plan.get("assets", [])}
    wfile = project / "voice" / "words.json"
    real = json.loads(wfile.read_text(encoding="utf-8")) if wfile.exists() else None
    words = real["scenes"] if real else estimate_words(scenes)
    build = project / "build"
    (build / "img").mkdir(parents=True, exist_ok=True)
    missing, used = [], {}

    def img(aid):
        if aid in used:
            return used[aid]
        p, size = image_info(project, aid)
        if not p:
            missing.append(aid)
            used[aid] = None
            return None
        dst = build / "img" / p.name
        if not dst.exists() or dst.stat().st_mtime < p.stat().st_mtime:
            shutil.copy(p, dst)
        used[aid] = {"src": f"img/{p.name}", "aspect": size[0] / size[1]}
        return used[aid]

    out_scenes, frame = [], 0
    for s in scenes:
        ws = words[s["id"]]
        speak_end = ws[-1][2] if ws else 1.0
        if real:  # real voice: frames come from the voice track itself, so picture and sound never drift apart
            a = real["scene_start"][s["id"]]
            frame = round(a * fps)
            dur = max(1, round((a + real["scene_len"][s["id"]]) * fps) - frame)
        else:
            dur = round(max(1.5, speak_end + float(s.get("pause_after", 0)) + 0.35) * fps)

        def fr(at):
            return round(ws[find_word(at, ws)][1] * fps) if ws else 0

        adult = SHOT_ADULT.get(s.get("shot", "medium"), 0.68)
        layers = []
        talker = plan.get("cast", {}).get(s.get("speaker"), {}).get("asset")
        word_frames = [round(a_ * fps) for _, a_, _ in ws]
        for L in s.get("layers", []):
            builtin = (L["asset"][len("bg-builtin-"):] if L["asset"].startswith("bg-builtin-")
                       else L["asset"][len("fx-builtin-"):] if L["asset"].startswith("fx-builtin-") else None)
            info = None if builtin else img(L["asset"])
            a = assets.get(L["asset"], {})
            role = "fx" if L["asset"].startswith("fx-builtin-") else L.get("role", "mid")
            if role == "bg":
                h = 1.0
            elif role == "fx":
                h = L.get("height", 0.5)
            else:
                h = L.get("height") or adult * float(a.get("real_height", 1.0))
            e = L.get("enter") or {"type": "cut"}
            facing, want = a.get("facing"), L.get("face")
            flip = bool(L.get("flip")) or (want in ("left", "right") and facing in ("left", "right") and want != facing)
            layers.append({
                "src": info["src"] if info else None, "aspect": info["aspect"] if info else 1.0,
                "label": L["asset"], "role": role, "x": L.get("x", 0.5), "feetY": L.get("feet_y", 0.95),
                "h": h, "flip": flip, "enter": e.get("type", "cut"),
                "enterFrame": 0 if e.get("type", "cut") == "cut" else max(int(0.25 * fps), fr(e.get("at_word", 0))),
                "motion": L.get("motion", "none" if role == "bg" else "idle_bob"),
                "blur": L.get("blur", 6 if role == "fg" else 0), "parent": L.get("parent"),
                "kind": a.get("kind", "bg" if builtin else "pr"), "rot": L.get("rot", 0), "style": L.get("style"),
                "builtin": builtin,
                "exitFrame": fr(L["exit"]["at_word"]) if isinstance(L.get("exit"), dict) and "at_word" in L["exit"] else None,
                "talk": word_frames if (L.get("talking") or (talker and L["asset"] == talker)) else [],
                "alpha": L.get("alpha", 0.35 if L.get("ghost") else 1), "ghost": bool(L.get("ghost")),
                "aura": bool(L.get("aura")), "color": L.get("color"),
                "cross": fr(L["cross"]["at_word"]) if isinstance(L.get("cross"), dict) else None,
                "poses": [dict(src=pi["src"], aspect=pi["aspect"], frame=fr(p.get("at_word", 0)))
                          for p in L.get("poses", []) for pi in [img(p["asset"])] if pi] or None, "silhouette": bool(L.get("silhouette")), "clip": L.get("clip")})
        texts, stack_i = [], 0
        for tb in s.get("text_blocks", []):
            st = tb.get("style", "keyword")
            y = tb.get("y")
            if y is None:
                if st == "stack":
                    stack_i += 1
                    y = 0.30 + 0.085 * stack_i
                elif st == "label":
                    hero = next((l for l in layers if l["role"] == "hero"), None)
                    y = (hero["feetY"] - hero["h"] - 0.05) if hero else 0.2
                elif st == "note":
                    y = 0.56
                elif st == "big_word":
                    y = 0.42
                else:
                    y = 0.30
            x = tb.get("x")
            if x is None:
                hero = next((l for l in layers if l["role"] == "hero"), None)
                x = hero["x"] if (st == "label" and hero) else 0.7 if st == "note" else 0.5
            if tb.get("y") is None and st in ("keyword", "stack", "number"):
                # keep titles off the hero: if the hero's top reaches the title zone, lift the title block above it
                hero = next((l for l in layers if l["role"] == "hero"), None)
                if hero:
                    top = hero["feetY"] - hero["h"]
                    hw = hero["h"] * hero["aspect"] * H / W / 2
                    if abs(hero["x"] - x) < hw + 0.15 and top < 0.36 + 0.085 * stack_i:
                        lift = max(0.10, top - 0.07) - 0.30
                        y = min(y, y + lift) if lift < 0 else y
                        if y < 0.08:  # no room above: move the title beside the hero instead
                            y = 0.30 + (0.085 * stack_i if st == "stack" else 0)
                            x = 0.24 if hero["x"] >= 0.5 else 0.76
            t0 = fr(tb.get("at_word", 0))
            bld = None
            if tb.get("build"):  # each title word appears when it is spoken (falls back to a steady stagger)
                bld, k0 = [], find_word(tb.get("at_word", 0), ws) if ws else 0
                for i_, tw in enumerate(re.findall(r"[A-Za-z0-9']+", tb.get("text", "").replace("[", "").replace("]", ""))):
                    hit = next((j for j in range(k0, len(ws)) if ws[j][0].lower().strip(".,!?;:'") == tw.lower()), None)
                    if hit is not None:
                        k0 = hit
                        bld.append(round(ws[hit][1] * fps))
                    else:
                        bld.append(t0 + i_ * 6)
            ex = tb.get("exit")
            tiles = None
            if st in ("tiles", "stops", "roadmap"):
                tiles = []
                for it in tb.get("items", []):
                    inf = img(it["asset"]) if it.get("asset") else None
                    tiles.append({"src": inf["src"] if inf else None, "label": it.get("label", ""), "frame": fr(it.get("at_word", 0))})
            texts.append({"style": st, "text": tb.get("text", ""), "ref": tb.get("ref"),
                          "highlight": tb.get("highlight", []), "anim": tb.get("anim", "fade_settle"),
                          "frame": t0, "x": x, "y": y, "rot": tb.get("rot", 0),
                          "behind": tb.get("behind", st == "big_word"), "above": tb.get("above"), "sub": tb.get("sub"),
                          "tone": tb.get("tone"), "size": tb.get("size"), "trait": tb.get("trait"), "edge": tb.get("edge"),
                          "original": tb.get("original"), "translit": tb.get("translit"), "defs": tb.get("defs"),
                          "tiles": tiles, "build": bld, "case": tb.get("case"), "subTone": tb.get("sub_tone"),
                          "plain": bool(tb.get("plain")), "shape": tb.get("shape"), "strikeTo": tb.get("strike_to"),
                          "number": tb.get("number"), "items": tb.get("items"), "traits": tb.get("traits"), "to": tb.get("to"),
                          "itemFrames": [fr(w) for w in tb.get("item_words", [])] or None,
                          "exit": ex.get("type", "cut") if isinstance(ex, dict) else None,
                          "exitFrame": fr(ex["at_word"]) if isinstance(ex, dict) and "at_word" in ex else None})
        # word swaps (B3/B5/B13/B21): a new title/label in the same spot replaces the old one; a verse card replaces titles
        for j, t in enumerate(texts):
            for k_ in range(j):
                o = texts[k_]
                if o.get("exitFrame") is not None or o["frame"] >= t["frame"]:
                    continue
                same_spot = o["style"] == t["style"] and abs(o["x"] - t["x"]) < 0.08 and abs(o["y"] - t["y"]) < 0.05
                card = t["style"] == "verse_card" and o["style"] in ("keyword", "stack", "number", "big_word")
                if (same_spot and t["style"] in ("keyword", "stack", "number", "label", "big_word")) or card:
                    o["exitFrame"], o["exit"] = t["frame"], o.get("exit") or ("fade" if card else "cut")

        def point(ref):
            if isinstance(ref, list):
                return ref
            if isinstance(ref, int) and ref < len(layers):
                l = layers[ref]
                return [l["x"], l["feetY"] - l["h"] * 0.5]
            if isinstance(ref, str) and ref.startswith("t") and ref[1:].isdigit() and int(ref[1:]) < len(texts):
                t = texts[int(ref[1:])]
                return [t["x"], t["y"] + 0.04]
            return [0.5, 0.5]
        conns = []
        for c in s.get("connectors", []):
            ic = img(c["icon"]) if c.get("icon") else None
            conns.append({"type": c.get("type", "arrow"), "from": point(c.get("from")), "to": point(c.get("to")),
                          "frame": fr(c.get("at_word", 0)), "label": c.get("label"),
                          "icon": ic["src"] if ic else None, "iconAspect": ic["aspect"] if ic else 1,
                          "travel": round(float(c.get("travel_s", 2.5)) * fps)})
        # ---- sound effects: the plan's own, then automatic ones like the reference (a hit on most pops/cuts) ----
        sfx = [{"id": x["id"], "frame": fr(x.get("at_word", 0)), "pre_roll": bool(x.get("pre_roll", False)),
                "gain_db": x.get("gain_db", 0)} for x in s.get("sfx", [])]

        # Automatic sounds, amount set in Settings (sfx_level): "less" = only titles, big words, verse cards, hero
        # entrances and chapter changes, 1.5 s apart, quieter · "normal" · "max" = a sound on every text and entrance
        lvl = (settings or {}).get("sfx_level", "normal")
        min_gap = int({"less": 1.5, "normal": 0.6, "max": 0.2}.get(lvl, 0.6) * fps)
        quiet = {"less": -3, "normal": 0, "max": 0}.get(lvl, 0)

        def add(sid, f, pre=False, gain=0):
            if all(abs(f - y["frame"]) > min_gap for y in sfx):
                sfx.append({"id": sid, "frame": f, "pre_roll": pre, "gain_db": gain + quiet, "auto": True})
        small = {"stack": "click", "label": "click", "bubble": "boing", "emote": "boing", "note": "paper_snap", "tiles": "click"}
        kw_cycle = ["pop", "ding", "pop", "whip"]
        for t in texts:
            snd = {"keyword": kw_cycle[len(sfx) % 4], "number": "coin", "counter": "tick", "verse_card": "page_turn",
                   "big_word": "hit", "chapter_title": "page_turn", "dict": "page_turn", "stops": "click", "roadmap": "click",
                   "checklist": "stamp", "numbered": "ding"}.get(t["style"])
            if t["style"] == "keyword" and t.get("tone") == "red":
                snd = "hit"
            if not snd and lvl != "less":
                snd = small.get(t["style"])
            if snd and (t.get("anim") != "cut" or lvl == "max"):
                add(snd, t["frame"], gain=-3 if t["style"] in small else 0)
            if t.get("exit") == "shatter" and t.get("exitFrame") is not None:
                add("thud", t["exitFrame"])
        for L in layers:
            if L["role"] == "bg" or L["enter"] == "cut":
                continue
            if L.get("style") in ("parchment", "photo"):  # a picture lands -> camera click
                add("click", L["enterFrame"])
                continue
            if L["role"] == "hero" or lvl != "less":
                snd = {"rise": "swoosh_up", "drop": "thud", "slide_l": "whip", "slide_r": "whip",
                       "slide_up": "swoosh_up", "pop": "boing" if L["kind"] == "pr" else "pop", "grow": "magic",
                       "ghost": "magic", "fade": "sparkle", "peek": "boing"}.get(L["enter"], "pop")
                add(snd, L["enterFrame"], gain=-2)
        fo = s.get("focus")
        if lvl == "max":
            for c in s.get("connectors", []):
                add("swoosh_up" if c.get("type") == "route" else "whoosh_soft", fr(c.get("at_word", 0)), gain=-5)
            for t in texts:
                if t.get("exitFrame") is not None and t.get("exit") in ("strike", "cut"):
                    add("stamp" if t["exit"] == "strike" else "whip", t["exitFrame"], gain=-4)
                for k_, itf in enumerate(t.get("itemFrames") or []):
                    add("stamp" if t["style"] == "checklist" else "ding", itf, gain=-2)
                for tl_ in (t.get("tiles") or []):
                    add("click", tl_["frame"], gain=-3)
                if t["style"] in ("roadmap", "stops"):  # a photo click on each medallion as it pops in
                    for k_ in range(len(t.get("tiles") or [])):
                        add("click", t["frame"] + k_ * (3 if t["style"] == "roadmap" else 6), gain=-6)
            for L in layers:
                if L.get("cross") is not None:
                    add("stamp", L["cross"])
                for p_ in (L.get("poses") or []):
                    add("click", p_["frame"], gain=-8)
            if fo and fr(fo.get("at_word", 0)) > 0:
                add("riser", fr(fo.get("at_word", 0)), pre=True, gain=-6)
        prev = out_scenes[-1] if out_scenes else None
        if s.get("transition_in") in ("iris", "flash"):
            add("whoosh_soft" if s["transition_in"] == "iris" else "boom_low", 0, pre=s["transition_in"] == "iris")
        if prev and (s.get("transition_in") == "dissolve" or any(c.get("first_scene") == s["id"] for c in plan.get("chapters", []))
                     or (lvl != "less" and prev["world"] != s.get("world"))):
            add("whoosh_soft", 0, pre=True)
        cam = s.get("camera") or {"move": "hold"}
        out_scenes.append({
            "id": s["id"], "from": frame, "dur": dur, "world": s.get("world", "PAPER"), "grade": s.get("grade"),
            "camera": {"move": cam.get("move", "hold"), "amount": cam.get("amount", 1.05), "frame": cam.get("frame")},
            "transitionIn": s.get("transition_in", "cut"), "exitTransition": s.get("exit_transition"),
            "mask": s.get("mask"), "freezePrev": bool(s.get("freeze_prev")), "hud": s.get("hud", True),
            "layers": layers, "texts": texts, "connectors": conns,
            "focus": {"frame": fr(fo.get("at_word", 0)), "blur": fo.get("bg_blur", 5), "grey": fo.get("bg_grey", 0.5)} if fo else None,
            "words": [[w, round(a * fps), round(b * fps)] for w, a, b in ws], "speaker": s.get("speaker"),
            "sfx": sorted(sfx, key=lambda y: y["frame"])})
        frame += dur

    logo = None
    if settings and settings.get("logo_file") and (project.parent.parent / settings["logo_file"]).exists():
        shutil.copy(project.parent.parent / settings["logo_file"], build / "logo.png")
        logo = {"src": "logo.png", "corner": settings.get("logo_corner", "top_right"),
                "widthPct": settings.get("logo_width_pct", 14), "opacity": settings.get("logo_opacity_pct", 18) / 100,
                "marginPct": settings.get("logo_margin_pct", 1.5)}
    chapters, sid_from = [], {x["id"]: x["from"] for x in out_scenes}
    chs = [c for c in plan.get("chapters", []) if c.get("first_scene") in sid_from]
    for i_, c in enumerate(chs):
        ic = img(c["icon"]) if c.get("icon") else None
        chapters.append({"title": c.get("title", ""), "number": c.get("number"), "from": sid_from[c["first_scene"]],
                         "to": sid_from[chs[i_ + 1]["first_scene"]] if i_ + 1 < len(chs) else frame, "icon": ic["src"] if ic else None})
    tl = {"fps": fps, "width": W, "height": H, "durationInFrames": frame, "title": meta.get("title", ""), "chapters": chapters,
          "scenes": out_scenes, "logo": logo, "audio": "voice/mix.wav" if (build / "voice" / "mix.wav").exists() else None,
          "estimatedTiming": real is None}
    (build / "timeline.json").write_text(json.dumps(tl, indent=1), encoding="utf-8")
    return tl, sorted(set(missing))


if __name__ == "__main__":
    proj = Path(sys.argv[1])
    st = None
    if "--settings" in sys.argv:
        st = json.loads(Path(sys.argv[sys.argv.index("--settings") + 1]).read_text(encoding="utf-8"))
    tl, miss = resolve(proj, st)
    print(f"{len(tl['scenes'])} scenes, {tl['durationInFrames'] / tl['fps']:.1f} s, missing images: {miss or 'none'}")
