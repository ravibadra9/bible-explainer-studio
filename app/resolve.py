"""plan.json (word anchors, frame fractions) -> build/timeline.json (exact frames) for the Remotion engine.

Word times come from voice/words.json once the voice is made (M4). Until then they are estimated at the
reference pace (176 wpm, small pauses at punctuation) so a preview can render with no voice at all.
Images are read from assets/cut/ (cutouts) or assets/ (backgrounds); build/ becomes the engine's public folder.
usage: python resolve.py <project_dir> [--settings app_settings.json]"""
import json, re, shutil, sys
from pathlib import Path
from PIL import Image

# default heights of the batch-2 templates (frame study 2026-12-04)
NEW_Y = {"acronym": 0.45, "evidence": 0.5, "sticky": 0.5, "ruler": 0.76, "orbit": 0.5, "branch": 0.36, "equation": 0.5,
         "quote_badge": 0.4, "bars": 0.56, "pause": 0.5, "measure": 0.3, "progress": 0.9, "bible_map": 0.4, "distance": 0.6,
         "pyramid": 0.5, "chapter_card": 0.5, "word_study": 0.45, "count_tiles": 0.5,
         # signature devices (our own): date stamp top-left, map / clock in a corner, morph centre, mascot bottom-right
         "date_stamp": 0.1, "map_inset": 0.3, "clock": 0.24, "morph": 0.45, "choice": 0.5, "mascot": 0.82, "recap": 0.5,
         # signature batch 2: cards sit on the held painting behind a see-through scrim; pov / hidden_lamp are overlays
         "golden_thread": 0.56, "myth_bible": 0.55, "compare": 0.52, "artifact": 0.45, "guess": 0.5, "pov": 0.8, "hidden_lamp": 0.85,
         # Ref 10 (2026-12-06): category shelf, meaning shape, subscribe card, quiet thin line
         "shelf": 0.6, "shape": 0.5, "subscribe": 0.72, "quiet": 0.5}
NEW_X = {"date_stamp": 0.17, "map_inset": 0.8, "clock": 0.88, "mascot": 0.9, "hidden_lamp": 0.08}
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
    cands = [p for p in [project / "assets" / "cut" / f"{aid}.png", project / "assets" / f"{aid}.png",
                         project / "assets" / f"{aid}.jpg", project / "assets" / f"{aid}.webp"] if p.exists()]
    if not cands:
        return None, None
    # cutouts first; among backgrounds the NEWEST file wins (2026-12-05: an old stand-in .png beat the real .jpg and the
    # whole video rendered with placeholder backgrounds)
    cut = [p for p in cands if p.parent.name == "cut"]
    p = cut[0] if cut else max(cands, key=lambda q: q.stat().st_mtime)
    with Image.open(p) as im:
        return p, im.size


_CITY_CACHE = None


def _cities(min_pop, bbox=None):
    """[[lng, lat], ...] of Natural Earth populated places with population >= min_pop (optional bbox [w, s, e, n])."""
    global _CITY_CACHE
    if _CITY_CACHE is None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import geo_data
        src = geo_data.ensure_extra("ne_10m_populated_places_simple.geojson")
        _CITY_CACHE = []
        if src and src.exists():
            for ft in json.loads(src.read_text(encoding="utf-8"))["features"]:
                pr = ft["properties"]
                _CITY_CACHE.append((float(pr.get("pop_max") or 0), ft["geometry"]["coordinates"]))
    pts = [c for p_, c in _CITY_CACHE if p_ >= float(min_pop)]
    if bbox:
        w, s_, e, n = bbox
        pts = [c for c in pts if w <= c[0] <= e and s_ <= c[1] <= n]
    return [[round(c[0], 3), round(c[1], 3)] for c in pts]


def resolve(project: Path, settings: dict | None = None, fix: bool = True):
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
                "src": info["src"] if info else None, "aspect": info["aspect"] if info else (a.get("aspect") or {"ch": 0.5, "pr": 1.0}.get(a.get("kind"), 1.0)),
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
                          for p in L.get("poses", []) for pi in [img(p["asset"])] if pi] or None, "silhouette": bool(L.get("silhouette")), "clip": L.get("clip"),
                # colour state change at a word: {"color": "#D9261C", "at_word": "anger"}
                "tintColor": L["tint"].get("color", "#D9261C") if isinstance(L.get("tint"), dict) else None,
                "tintFrame": fr(L["tint"].get("at_word", 0)) if isinstance(L.get("tint"), dict) else None,
                # silhouette fills in with the real drawing at a word (flash -> silhouette -> colour)
                "fillFrame": fr(L["fill_at"]) if L.get("fill_at") is not None else None,
                "pixelate": L.get("pixelate"), "skew": L.get("skew"),
                # Ref 10 (2026-12-06): J9 3D tilt [rotY, rotX] · J25 flip to another asset at a word · J30 echo trail
                "tilt3d": L.get("tilt3d"), "echo": bool(L.get("echo")),
                "flipTo": (lambda fi: {"src": fi["src"], "aspect": fi["aspect"], "frame": fr(L["flip_to"].get("at_word", 0))} if fi else None)(
                    img(L["flip_to"]["asset"])) if isinstance(L.get("flip_to"), dict) and L["flip_to"].get("asset") else None})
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
                elif st in NEW_Y:
                    y = NEW_Y[st]
                elif st == "caption_bar":  # inside the cinematic bars when the video is letterboxed
                    lb = bool(meta.get("letterbox"))
                    y = (0.165 if lb else 0.035) if tb.get("edge") == "top" else (0.80 if lb else 0.9)
                else:
                    y = 0.30
            x = tb.get("x")
            if x is None and st in NEW_X:
                x = NEW_X[st]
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
            if meta.get("letterbox") and st != "caption_bar":
                y = min(max(y, 0.19), 0.81)  # nothing under the black bars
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
            if st in ("artifact", "compare"):  # pictures come from `pics` (asset ids); `items` stay plain labels
                tiles = []
                for aid in tb.get("pics", []):
                    inf = img(aid) if aid else None
                    tiles.append({"src": inf["src"] if inf else None, "label": "", "frame": t0})
            elif st in ("tiles", "stops", "roadmap", "recap", "choice", "shelf"):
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
                          "letters": tb.get("letters"), "focus": tb.get("focus"), "values": tb.get("values"), "y2": tb.get("y2"),
                          "fromN": tb.get("from"), "r": tb.get("r"), "point": tb.get("point"), "points": tb.get("points"), "emote": tb.get("emote"),
                          "codes": tb.get("codes"), "icons": tb.get("icons"),
                          **({"focus": fr(tb["highlight_word"])} if st == "document" and tb.get("highlight_word") is not None else {}),
                          "crossAllFrame": fr(tb["cross_all_word"]) if tb.get("cross_all_word") is not None else None,
                          "eqText": tb.get("eq_text"),
                          **({"codes": tb["colors"]} if st == "shelf" and tb.get("colors") else {}),
                          "swap": tb.get("swap"), "holdScenes": int(tb.get("hold_scenes", 0) or 0),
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
                    o["exitFrame"], o["exit"] = t["frame"], o.get("exit") or ("fade" if card else "dissolve" if t.get("swap") == "dissolve" else "cut")
                    if t.get("swap") == "dissolve" and not card:
                        t["anim"] = "dissolve"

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
                   "checklist": "stamp", "numbered": "ding", "acronym": "stamp", "evidence": "ding", "sticky": "paper_snap",
                   "ruler": "tick", "orbit": "whoosh_soft", "branch": "whoosh_soft", "equation": "click", "quote_badge": "pop",
                   "bars": "riser", "pause": "stamp", "measure": "swoosh_up", "progress": "click", "bible_map": "page_turn",
                   "distance": "whip", "pyramid": "stamp", "chapter_card": "page_turn", "word_study": "page_turn",
                   "count_tiles": "click", "caption_bar": "whoosh_soft", "date_stamp": "typing", "map_inset": "paper_snap",
                   "clock": "tick", "morph": "magic", "choice": "ding", "mascot": "boing", "recap": "paper_snap",
                   "golden_thread": "magic", "myth_bible": "paper_snap", "compare": "riser", "artifact": "sparkle",
                   "guess": "tick", "pov": "heartbeat"}.get(t["style"])
            if t["style"] == "keyword" and t.get("tone") == "red":
                snd = "hit"
            if not snd and lvl != "less":
                snd = small.get(t["style"])
            if snd and (t.get("anim") != "cut" or lvl == "max"):
                add(snd, t["frame"], gain=-3 if t["style"] in small else 0)
            if t.get("exit") == "shatter" and t.get("exitFrame") is not None:
                add("thud", t["exitFrame"])
            itf0 = (t.get("itemFrames") or [None])[0]
            if t["style"] == "myth_bible":  # the red X stamps on the myth
                add("stamp", itf0 if itf0 is not None else t["frame"] + 36)
            if t["style"] == "guess":  # the answer lands
                add("ding", itf0 if itf0 is not None else t["frame"] + round(3.5 * fps))
            if t["style"] == "golden_thread":  # the thread lands on the fulfilment
                add("choir_swell", (itf0 if itf0 is not None else t["frame"] + 30) + 30, gain=-4)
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
        # S3+ (2026-12-04): a morph can play the original word's pronunciation (`say`: clip under the project folder,
        # made with app/say_word.py) at the morph moment. Plays even when another sound is near (it is speech, not an SFX).
        for tb, t in zip([b for b in s.get("text_blocks", [])], texts):
            if t["style"] == "morph" and tb.get("say"):
                clip = (project / tb["say"]).resolve()
                if clip.exists():
                    sfx.append({"id": "say", "file": str(clip), "frame": (t.get("itemFrames") or [t["frame"] + 30])[0] - 6,
                                "pre_roll": False, "gain_db": tb.get("say_gain_db", 0)})
                else:
                    print(f"  ! {s['id']}: pronunciation clip not found: {tb['say']}")
        # audio logo: OFF by default (user removed the shofar 2026-12-04: "bekar hai"); Settings "audio_logo": true brings it back
        if (settings or {}).get("audio_logo", False) and any(c.get("first_scene") == s["id"] for c in plan.get("chapters", [])):
            sfx.append({"id": "shofar", "frame": 0, "pre_roll": False, "gain_db": 0, "auto": True})
        prev = out_scenes[-1] if out_scenes else None
        if s.get("transition_in") in ("defocus", "slide_down"):
            add("whoosh_soft", 0, pre=True)
        if s.get("transition_in") in ("iris", "flash"):
            add("whoosh_soft" if s["transition_in"] == "iris" else "boom_low", 0, pre=s["transition_in"] == "iris")
        if prev and (s.get("transition_in") == "dissolve" or any(c.get("first_scene") == s["id"] for c in plan.get("chapters", []))
                     or (lvl != "less" and prev["world"] != s.get("world"))):
            add("whoosh_soft", 0, pre=True)
        ln = s.get("lens")  # E15 magnifier: {at_word, dur_s, from: [x,y], to: [x,y], r, zoom}
        lens = {"frame": fr(ln.get("at_word", 0)), "dur": round(float(ln.get("dur_s", 2.5)) * fps), "from": ln.get("from", [0.3, 0.5]),
                "to": ln.get("to", [0.7, 0.5]), "r": ln.get("r", 0.17), "zoom": ln.get("zoom", 1.8)} if isinstance(ln, dict) else None
        if lens:
            add("whoosh_soft", lens["frame"], gain=-4)
        cam = s.get("camera") or {"move": "hold"}
        mp = s.get("map")
        map_out = None
        if isinstance(mp, dict):
            wps = []
            for wp in mp.get("waypoints", []):
                wpc = dict(wp)
                if "at_word" in wpc:
                    wpc["frame"] = fr(wpc.pop("at_word"))
                wps.append(wpc)
            hls = []
            for h_ in mp.get("highlights", []):
                ho = dict(h_)
                if "at_word" in ho:
                    ho["frame"] = fr(ho.pop("at_word"))
                if isinstance(ho.get("exit"), dict) and "at_word" in ho["exit"]:
                    ho["exitFrame"] = fr(ho["exit"]["at_word"])
                if isinstance(ho.get("face"), dict):
                    fc = dict(ho["face"])
                    if "at_word" in fc:
                        fc["frame"] = fr(fc.pop("at_word"))
                    if "bubble_word" in fc:
                        fc["bubbleFrame"] = fr(fc.pop("bubble_word"))
                    ho["face"] = fc
                hls.append(ho)
            rts = []
            for r_ in mp.get("routes", []):
                ro = dict(r_)
                if "at_word" in ro:
                    ro["frame"] = fr(ro.pop("at_word"))
                if "dur_s" in ro:
                    ro["dur"] = round(float(ro.pop("dur_s")) * fps)
                rts.append(ro)
            pns = []
            for p_ in mp.get("pins", []):
                po = dict(p_)
                if "at_word" in po:
                    po["frame"] = fr(po.pop("at_word"))
                if isinstance(po.get("exit"), dict) and "at_word" in po["exit"]:
                    po["exitFrame"] = fr(po.pop("exit")["at_word"])
                if "move_at_word" in po:
                    po["moveFrame"] = fr(po.pop("move_at_word"))
                if "move_dur_s" in po:
                    po["moveDur"] = round(float(po.pop("move_dur_s")) * fps)
                if "move_to" in po:
                    po["moveTo"] = po.pop("move_to")
                if po.get("asset"):
                    pinf = img(po.pop("asset"))
                    po["src"] = pinf["src"] if pinf else None
                pns.append(po)
            bks = []
            for b_ in mp.get("brackets", []):
                bo = dict(b_)
                if "at_word" in bo:
                    bo["frame"] = fr(bo.pop("at_word"))
                bks.append(bo)
            def _timed(lst):
                out_ = []
                for it in lst or []:
                    o_ = dict(it)
                    if "at_word" in o_:
                        o_["frame"] = fr(o_.pop("at_word"))
                    if isinstance(o_.get("exit"), dict) and "at_word" in o_["exit"]:
                        o_["exitFrame"] = fr(o_.pop("exit")["at_word"])
                    if "stagger_s" in o_:
                        o_["stagger"] = round(float(o_.pop("stagger_s")) * fps)
                    if o_.get("cities_min_pop"):  # D10: fill dots from Natural Earth populated places
                        o_["points"] = list(o_.get("points") or []) + _cities(o_.pop("cities_min_pop"), o_.pop("bbox", None))
                    out_.append(o_)
                return out_
            for h_ in hls:
                if isinstance(h_.get("spread"), dict) and "dur_s" in h_["spread"]:
                    h_["spread"] = dict(h_["spread"]); h_["spread"]["dur"] = round(float(h_["spread"].pop("dur_s")) * fps)
            map_out = {
                "circles": _timed(mp.get("circles")), "lines": _timed(mp.get("lines")), "dots": _timed(mp.get("dots")),
                "layers": _timed(mp.get("layers")),
                "shapes": _timed(mp.get("shapes")), "forces": _timed(mp.get("forces")),
                "grid": (lambda c: (dict({k_: v_ for k_, v_ in c.items() if k_ not in ("at_word", "dur_s")}, frame=fr(c["at_word"]) if "at_word" in c else 0,
                                         **({"dur": round(float(c["dur_s"]) * fps)} if "dur_s" in c else {}))) if c else None)(mp.get("grid")),
                "triangulate": (lambda c: (dict({k_: v_ for k_, v_ in c.items() if k_ != "at_word"}, frame=fr(c["at_word"]) if "at_word" in c else 0)) if c else None)(mp.get("triangulate")),
                "choropleth": (lambda c: (dict(c, frame=fr(c["at_word"])) if "at_word" in c else c) if c else None)(mp.get("choropleth")),
                "timezones": (lambda c: (dict(c, frame=fr(c["at_word"])) if "at_word" in c else c) if c else None)(mp.get("timezones")),
                "projection": mp.get("projection", "mercator"),
                "basemap": mp.get("basemap", "satellite"),
                "darkMode": bool(mp.get("dark_mode", mp.get("darkMode"))),
                "darkFrame": fr(mp["dark_at_word"]) if mp.get("dark_at_word") is not None else 0,
                "from": mp.get("from", {"lng": 0, "lat": 20, "zoom": 1.5}),
                "to": mp.get("to"),
                "waypoints": wps or None,
                "ease": mp.get("ease", "inOut"),
                "highlights": hls,
                "routes": rts,
                "pins": pns,
                "brackets": bks,
            }
        caps = s.get("captions") if "captions" in s else meta.get("captions")
        out_scenes.append({
            "id": s["id"], "from": frame, "dur": dur, "world": s.get("world", "PAPER"), "grade": s.get("grade"),
            "camera": {"move": cam.get("move", "hold"), "amount": cam.get("amount", 1.05), "frame": cam.get("frame")},
            "transitionIn": s.get("transition_in", "cut"), "exitTransition": s.get("exit_transition"),
            "mask": s.get("mask"), "freezePrev": bool(s.get("freeze_prev")), "hud": s.get("hud", True),
            "layers": layers, "texts": texts, "connectors": conns,
            "focus": {"frame": fr(fo.get("at_word", 0)), "blur": fo.get("bg_blur", 5), "grey": fo.get("bg_grey", 0.5)} if fo else None,
            "words": [[w, round(a * fps), round(b * fps)] for w, a, b in ws], "speaker": s.get("speaker"), "lens": lens,
            "map": map_out, "captions": caps,
            "sfx": sorted(sfx, key=lambda y: y["frame"])})
        frame += dur

    # ---- shot continuity (v3, 2026-12-04): a plan scene with "cont": true continues the previous shot. Its sentence
    # plays over the same painting; layers already on screen STAY (no re-entry, no flicker), new layers and texts are
    # added at their words, the camera keeps moving through the whole shot. The reference holds a shot 5–11 s and
    # adds elements inside it; this is how a plan says so while keeping one scene per sentence for the voice.
    by_id = {s_["id"]: s_ for s_ in scenes}
    merged = []
    for sc in out_scenes:
        if not (by_id[sc["id"]].get("cont") and merged):
            merged.append(sc)
            continue
        P = merged[-1]
        off = sc["from"] - P["from"]
        have = {L_["label"]: L_ for L_ in P["layers"]}
        for L_ in sc["layers"]:
            if L_["role"] == "bg":
                continue
            if L_["label"] in have:  # already on screen: it stays; a talking presenter keeps talking
                tgt = have[L_["label"]]
                if L_.get("talk"):
                    tgt["talk"] = (tgt.get("talk") or []) + [x + off for x in L_["talk"]]
                for p_ in (L_.get("poses") or []):
                    tgt["poses"] = (tgt.get("poses") or []) + [dict(p_, frame=p_["frame"] + off)]
                if L_.get("exitFrame") is not None:
                    tgt["exitFrame"] = L_["exitFrame"] + off
                continue
            L_ = dict(L_)
            if L_["enter"] == "cut":
                L_["enter"], L_["enterFrame"] = "pop", 0
            L_["enterFrame"] += off
            for k_ in ("exitFrame", "cross", "tintFrame", "fillFrame"):
                if L_.get(k_) is not None:
                    L_[k_] += off
            if L_.get("poses"):
                L_["poses"] = [dict(p_, frame=p_["frame"] + off) for p_ in L_["poses"]]
            if L_.get("talk"):
                L_["talk"] = [x + off for x in L_["talk"]]
            P["layers"].append(L_)
            have[L_["label"]] = L_
        for t in sc["texts"]:
            t["frame"] += off
            if t.get("exitFrame") is not None:
                t["exitFrame"] += off
            if t.get("crossAllFrame") is not None:
                t["crossAllFrame"] += off
            for k_ in ("build", "itemFrames"):
                if t.get(k_):
                    t[k_] = [x + off for x in t[k_]]
            for tl_ in (t.get("tiles") or []):
                tl_["frame"] += off
            P["texts"].append(t)
        for c in sc["connectors"]:
            c["frame"] += off
            P["connectors"].append(c)
        P["sfx"] = sorted(P["sfx"] + [dict(x, frame=x["frame"] + off) for x in sc["sfx"]], key=lambda y: y["frame"])
        P["words"] += [[w, a + off, b + off] for w, a, b in sc["words"]]
        if not P.get("focus") and sc.get("focus"):
            P["focus"] = dict(sc["focus"], frame=sc["focus"]["frame"] + off)
        if not P.get("lens") and sc.get("lens"):
            P["lens"] = dict(sc["lens"], frame=sc["lens"]["frame"] + off)
        if P.get("map") and sc.get("map"):
            pm, sm = P["map"], sc["map"]
            for k_ in ("highlights", "routes", "pins", "brackets"):
                for item in sm.get(k_, []):
                    it = dict(item)
                    if it.get("frame") is not None:
                        it["frame"] += off
                    if it.get("exitFrame") is not None:
                        it["exitFrame"] += off
                    if it.get("moveFrame") is not None:
                        it["moveFrame"] += off
                    pm.setdefault(k_, []).append(it)
            if sm.get("to"):
                pm["to"] = sm["to"]
        P["dur"] = sc["from"] + sc["dur"] - P["from"]
        P["sentences"] = P.get("sentences", [P["id"]]) + [sc["id"]]
    for P in merged:  # word swaps across the whole shot: a new text in the same spot replaces the old one
        tx = sorted(P["texts"], key=lambda t: t["frame"])
        for j, t in enumerate(tx):
            for o in tx[:j]:
                if o.get("exitFrame") is not None and o["exitFrame"] <= t["frame"]:
                    continue
                if o["frame"] >= t["frame"]:
                    continue
                same = o["style"] == t["style"] and abs(o["x"] - t["x"]) < 0.08 and abs(o["y"] - t["y"]) < 0.05
                card = t["style"] == "verse_card" and o["style"] in ("keyword", "stack", "number", "big_word")
                if (same and t["style"] in ("keyword", "number", "big_word", "caption_bar", "label")) or card:
                    o["exitFrame"], o["exit"] = t["frame"], o.get("exit") or ("fade" if card else "dissolve" if t.get("swap") == "dissolve" else "cut")
                    if t.get("swap") == "dissolve" and not card:
                        t["anim"] = "dissolve"
        P["texts"] = tx
    out_scenes = merged

    # J23 (Ref 10): a text block with "hold_scenes": N stays on screen, fixed, over the next N shots (emblems held while
    # the dimmed pictures behind them cut every ~1 s). Copies show from frame 0 with no entrance.
    for i_, P in enumerate(out_scenes):
        for t in [t for t in P["texts"] if t.get("holdScenes")]:
            for Q in out_scenes[i_ + 1:i_ + 1 + t["holdScenes"]]:
                c = json.loads(json.dumps(t))
                c.update(frame=0, anim="cut", exitFrame=None, exit=None, build=None, holdScenes=0)
                if c.get("itemFrames"):
                    c["itemFrames"] = [0 for _ in c["itemFrames"]]
                for tl_ in (c.get("tiles") or []):
                    tl_["frame"] = 0
                Q["texts"].append(c)

    # the scene before a defocus / dip-to-black scene blurs out / fades to black at its end
    for a_, b_ in zip(out_scenes, out_scenes[1:]):
        if not a_.get("exitTransition"):
            if b_["transitionIn"] == "defocus":
                a_["exitTransition"] = "defocus_out"
            elif b_["transitionIn"] == "dip_black":
                a_["exitTransition"] = "dip_out"
    logo = None
    if settings and settings.get("logo_file") and (project.parent.parent / settings["logo_file"]).exists():
        shutil.copy(project.parent.parent / settings["logo_file"], build / "logo.png")
        logo = {"src": "logo.png", "corner": settings.get("logo_corner", "top_right"),
                "widthPct": settings.get("logo_width_pct", 14), "opacity": settings.get("logo_opacity_pct", 18) / 100,
                "marginPct": settings.get("logo_margin_pct", 1.5),
                "x": settings.get("logo_x"), "y": settings.get("logo_y")}  # free position from the Render Tool (top-left, 0–1)
        try:  # height/width of the logo picture, so layout.py can keep props and texts out of the logo's corner
            from PIL import Image
            with Image.open(build / "logo.png") as im_:
                logo["aspect"] = im_.height / im_.width
        except Exception:
            logo["aspect"] = 1.0
    chapters, sid_from = [], {x["id"]: x["from"] for x in out_scenes}
    chs = [c for c in plan.get("chapters", []) if c.get("first_scene") in sid_from]
    for i_, c in enumerate(chs):
        ic = img(c["icon"]) if c.get("icon") else None
        chapters.append({"title": c.get("title", ""), "number": c.get("number"), "from": sid_from[c["first_scene"]],
                         "to": sid_from[chs[i_ + 1]["first_scene"]] if i_ + 1 < len(chs) else frame, "icon": ic["src"] if ic else None})
    tl = {"fps": fps, "width": W, "height": H, "durationInFrames": frame, "title": meta.get("title", ""), "format": meta.get("format"), "chapters": chapters,
          "scenes": out_scenes, "logo": logo, "audio": "voice/mix.wav" if (build / "voice" / "mix.wav").exists() else None,
          "estimatedTiming": real is None, "letterbox": bool(meta.get("letterbox"))}
    # layout safety net (app/layout.py): nothing outside the frame, no overlaps, nothing on faces, props stay ≥0.8 s,
    # no empty boards. What could not be fixed stays in "layout_issues" for the app / the checker to show.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    uses_geo = any(sc.get("map") or any(t.get("style") in ("size_compare", "rank_list", "split", "badge", "flag_char", "world_card") for t in sc["texts"]) for sc in out_scenes)
    if uses_geo:
        import geo_data
        codes = set()
        for sc in out_scenes:
            mp = sc.get("map") or {}
            for h_ in mp.get("highlights", []):
                if h_.get("flag"):
                    codes.add(h_["flag"])
            for p_ in mp.get("pins", []):
                if p_.get("flag"):
                    codes.add(p_["flag"])
            for t_ in sc["texts"]:
                if t_.get("style") in ("rank_list", "split", "badge", "flag_char"):
                    codes.update(c for c in (t_.get("codes") or []) if c)
        geo_data.prepare_build_geo(build, codes or None)
        # extra Natural Earth layers asked for by map.layers (graticule | plates | rivers | lakes)
        LAYER_SRC = {"graticule": "ne_50m_graticules_10.geojson", "plates": "tectonic_boundaries.geojson",
                     "rivers": "ne_10m_rivers_lake_centerlines.geojson", "lakes": "ne_10m_lakes.geojson"}
        want = {l_.get("name") for sc in out_scenes for l_ in ((sc.get("map") or {}).get("layers") or [])}
        for nm in want:
            src_ = geo_data.ensure_extra(LAYER_SRC[nm]) if nm in LAYER_SRC else None
            if src_ and not (build / "geo" / f"{nm}.geojson").exists():
                shutil.copy(src_, build / "geo" / f"{nm}.geojson")
    # GeoGlobe stickers (D66/D68): copy emoji / icon SVGs named in sticker texts into build/stickers/
    EMOJI = {"shocked": "1f631", "mindblown": "1f92f", "sad": "1f61e", "cry": "1f622", "angry": "1f620", "laugh": "1f602", "thinking": "1f914",
             "skull": "1f480", "fire": "1f525", "money": "1f4b0", "crown": "1f451", "check": "2705", "cross": "274c", "warning": "26a0",
             "globe": "1f30d", "ship": "1f6a2", "plane": "2708", "house": "1f3e0", "people": "1f465", "cold": "1f976", "hot": "1f975",
             "eyes": "1f440", "party": "1f389", "medal": "1f947", "bomb": "1f4a3", "cool": "1f60e", "melting": "1fae0", "scream": "1f631",
             "wink": "1f609", "car": "1f697", "train": "1f686", "oil": "1f6e2", "gold": "1fa99", "bridge": "1f309", "volcano": "1f30b",
             "tornado": "1f32a", "snow": "2744", "sun": "2600", "rain": "1f327", "fish": "1f41f", "horse": "1f40e", "cow": "1f404"}
    lib = Path(__file__).resolve().parent.parent / "library"
    for sc in out_scenes:
        for t_ in sc["texts"]:
            if t_.get("style") != "sticker":
                continue
            for nm in t_.get("icons") or []:
                kind, _, key = nm.partition(":")
                dst = build / "stickers" / f"{kind}_{key}.svg"
                if dst.exists():
                    continue
                dst.parent.mkdir(parents=True, exist_ok=True)
                if kind == "emoji":
                    src = lib / "emoji" / f"{EMOJI.get(key, key)}.svg"
                    if src.exists():
                        shutil.copy(src, dst)
                    else:
                        missing.append(f"emoji:{key}")
                elif kind == "icon":
                    src = lib / "icons" / f"{key}.svg"
                    if src.exists():
                        dst.write_text(src.read_text(encoding="utf-8").replace("currentColor", "#FFFFFF").replace('stroke-width="2"', 'stroke-width="2.4"'), encoding="utf-8")
                    else:
                        missing.append(f"icon:{key}")
    import layout
    tl["layout_fixes"] = layout.fix(tl) if fix else []
    tl["layout_issues"] = layout.check(tl)
    (build / "timeline.json").write_text(json.dumps(tl, indent=1), encoding="utf-8")
    return tl, sorted(set(missing))


if __name__ == "__main__":
    proj = Path(sys.argv[1])
    st = None
    if "--settings" in sys.argv:
        st = json.loads(Path(sys.argv[sys.argv.index("--settings") + 1]).read_text(encoding="utf-8"))
    tl, miss = resolve(proj, st, fix="--no-fix" not in sys.argv)
    print(f"{len(tl['scenes'])} scenes, {tl['durationInFrames'] / tl['fps']:.1f} s, missing images: {miss or 'none'}")
    errs = [i for i in tl["layout_issues"] if i["level"] == "error"]
    print(f"layout: {len(tl['layout_fixes'])} fixed automatically, {len(errs)} errors and "
          f"{len(tl['layout_issues']) - len(errs)} warnings left (python app/layout.py {proj} for the list)")
