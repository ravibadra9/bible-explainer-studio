"""Layout geometry, checks and safety fixes for a resolved timeline (frame fractions, like the engine).

Why: the pilot renders showed text and props leaving the frame, texts overlapping each other or faces, props that flash
by too fast, and empty boards before anything appears. Every box here mirrors how engine/src draws it, so the checker
sees what the viewer will see.
- check(tl)  -> list of issues {scene, t, kind, level, msg}
- fix(tl)    -> list of fixes applied in place (used by resolve.py for every project, so mistakes cannot reach a render)
usage: python layout.py <project_dir>   (reads build/timeline.json made by resolve.py --no-fix and prints the issues)"""
import json, math, re, sys
from pathlib import Path

W, H = 1920, 1080
CHAR = 0.70           # Montserrat 900 capitals: average glyph width per font size
CHAR_MIX = 0.58       # mixed case
M_X, M_Y = 0.025, 0.035  # safe margins (fraction of frame)
MIN_ON = 45           # a prop / character must stay on screen ≥ 1.5 s (user 2026-12-04: props vanished too fast at 0.8 s)
BUSY_WIN, BUSY_N = 15, 3  # ≥3 things entering within 0.5 s = too fast to read
BLANK = 8             # nothing visible on an empty board after 0.27 s = dead air (render scan: 21 blanks before this)
LAG = {"rise": 6, "slide_l": 6, "slide_r": 6, "slide_up": 6, "drop": 6, "pop": 3, "fade": 6, "ghost": 8, "peek": 6, "grow": 8, "draw": 6}


def first_visible(sc):
    """Frame at which something besides the background is clearly visible (entrance animations included)."""
    v = []
    for L in sc["layers"]:
        if L["role"] in ("bg", "fx"):
            continue
        v.append(0 if L["enter"] == "cut" else L["enterFrame"] + LAG.get(L["enter"], 4))
    for t in sc["texts"]:
        f = (t.get("itemFrames") or [t["frame"]])[0] if t["style"] in ("checklist", "numbered") else t["frame"]
        v.append(f + (0 if t.get("anim") == "cut" else 3))
    return min(v + [sc["dur"]])
PLAIN_BG = {"grid", "bible_page", "desk", "night", "glory", "speedlines", "library"}
FULLFRAME = {"choice", "recap", "stops", "roadmap", "chapter_card", "pause", "sticky", "ruler", "distance", "bible_map", "orbit",
             "pyramid", "measure", "bars", "golden_thread", "myth_bible", "compare", "artifact", "guess", "size_compare", "cross_section", "rank_list", "split", "document", "title_card", "science", "depth", "world_card"}
# signature batch 2 (2026-12-04): card devices dim the held painting and must stay up long enough to read (pace rule:
# a shot holds ≥ 4 s); overlays sit on the shot and need the normal 1.5 s
CARD_DEVICES = {"golden_thread": 150, "myth_bible": 120, "compare": 120, "artifact": 120, "guess": 150}
OVERLAY_DEVICES = {"pov": 60, "hidden_lamp": 45}


def _clean(t):
    s = re.sub(r"[\[\]]", "", t.get("text") or "")
    return s if t.get("case") == "mixed" else s.upper()


def _title_w(text, size, mixed=False):
    words = [w for w in text.split() if w]
    if not words:
        return 0
    return (sum(len(w) for w in words) * (CHAR_MIX if mixed else CHAR) + (len(words) - 1) * 0.22) * size


def text_box(t, W=W, H=H):
    """(x0, y0, x1, y1) in frame fractions, or None when the style fills the frame on purpose."""
    st, mixed = t["style"], t.get("case") == "mixed"
    u = min(W, H) / 1080
    txt = _clean(t)
    w = h = 0.0
    if st in ("keyword", "number"):
        S = 150 if st == "number" else 62 if t.get("size") == "small" else 100
        w = (_title_w(txt, S, mixed) + 48) * u
        h = (S * 1.05 + 20 + (40 if t.get("above") else 0) + 46 * len((t.get("sub") or "").split("\n") if t.get("sub") else [])) * u
        if t.get("sub"):
            w = max(w, (max(len(x) for x in t["sub"].split("\n")) * 42 * CHAR_MIX + 48) * u)
    elif st == "big_word":
        w, h = _title_w(txt, 230, mixed) * u, 245 * u
    elif st == "counter":
        num = f"{int(t.get('to') or 0):,}"
        w, h = _title_w(f"{num} {txt}", 130) * u, 140 * u
    elif st == "chapter_title":
        w = max(_title_w((t.get("ref") or "").upper(), 170), _title_w(txt, 76)) * u; h = (180 + 90) * u
    elif st == "stack":
        w, h = (len(txt) * 54 * CHAR_MIX + 36) * u, (54 * 1.25 + 12) * u
    elif st == "label":
        F = 88 if t.get("size") == "big" else 44
        w = (len(txt) * (F * CHAR + 2) + 48) * u
        h = (F * 1.3 + 18 + 50 * len(t.get("traits") or []) + (62 if t.get("trait") else 0)) * u
    elif st == "icon_bar":
        n = max(1, len(t.get("icons") or t.get("items") or ["car", "plane", "ship"]))
        sz = min(130 * u, (W * 0.72) / n)
        w, h = n * sz + (n - 1) * 20 * u + (120 * u if t.get("eqText") else 0), sz + 16 * u
    elif st == "bubble":
        if t.get("edge"):
            x0 = -0.04 if t["edge"] == "left" else 0.54
            return (max(0, x0), 0.16, min(1, x0 + 0.5), 0.84)
        small = t.get("size") == "small"
        fs, maxw, pad = (34, 0.2 * W, 20) if small else (50, 0.36 * W, 32)
        tw = len(t.get("text") or "") * fs * 0.52
        lines = max(1, math.ceil(tw / maxw))
        w = min(maxw, max(0.06 * W, tw)) + 2 * pad
        h = lines * fs * 1.3 + 2 * (10 if small else 18) + 34
    elif st == "verse_card":
        if t.get("plain"):  # printed Bible page: 0.56 wide around its x (engine Text.tsx)
            x = t.get("x", 0.5)
            return (x - 0.28, 0.2, x + 0.28, 0.8)
        side = t["x"] < 0.4 or t["x"] > 0.6
        cw, fs = (0.44 * W, 42) if side else (0.62 * W, 54)
        chars = len(t.get("text") or "")
        lines = max(1, math.ceil(chars * fs * 0.5 / (cw - 112)))
        w, h = cw, 122 + lines * fs * 1.42 + 40
        cy = t["y"] if side else 0.52
        return (t["x"] - w / W / 2, cy - h / H / 2, t["x"] + w / W / 2, cy + h / H / 2)
    elif st in ("checklist", "numbered"):
        its = t.get("items") or []
        w = 70 + 18 + max([len(i) for i in its] or [4]) * 44 * CHAR_MIX + 36 + (110 if t.get("shape") == "tag" else 0)
        h = len(its) * 94
    elif st == "dict":
        w = max(_title_w(txt, 96), 0.38 * W); h = 110 + 60 * len(t.get("defs") or []) + (60 if t.get("original") else 0)
    elif st == "note":
        w, h = 0.42 * W, len((t.get("text") or "").split("\n")) * 103 + 104
    elif st == "tiles":
        n = max(1, len(t.get("tiles") or []))
        tw = min(W * 0.26, (W * 0.84) / n - 30)
        w, h = n * tw + (n - 1) * 40, tw * 0.72 + 70
    elif st == "emote":
        w, h = 120, 150
    elif st == "caption_bar":
        top = t.get("edge") == "top"
        bh = 58 if t.get("size") == "small" else 78
        y0 = t["y"] if top else t["y"] - bh / H / 2
        return (0.0, y0, 1.0, y0 + bh / H)
    elif st == "progress":
        n = max(1, len(t.get("items") or []))
        w, h = n * min(380, (W * 0.84) / n - 16) + (n - 1) * 16, 90
    elif st == "date_stamp":
        w, h = len(txt) * 30 * CHAR + 2 * len(txt) + 40, 62
    elif st == "map_inset":
        w, h = 0.3 * W, 0.36 * H
    elif st == "clock":
        R = (t.get("r") or 0.13) * H; w, h = 2 * R, 2 * R + (60 if t.get("text") else 0)
        return (t["x"] - w / W / 2, t["y"] - R / H, t["x"] + w / W / 2, t["y"] - R / H + h / H)
    elif st == "morph":
        w, h = max(len(t.get("original") or "") * 70, _title_w(txt, 110)), 160 + (50 if t.get("sub") else 0)
    elif st == "mascot":
        w, h = 240, 300 if t.get("text") else 230
    elif st == "hidden_lamp":
        w = h = (t.get("r") or 0.05) * H
    elif st == "pov":  # the viewfinder corners sit at the edges on purpose; its caption is a real box
        y = t.get("y", 0.86)
        return (0.25, y - 0.06, 0.75, y + 0.06)
    elif st == "shelf":  # Ref 10 J1: blocks + icons standing on them; the row drifts ±2 % of the width
        sw, bh = (0.7 if t.get("size") == "small" else 0.9), (0.12 if t.get("size") == "small" else 0.17)
        return (t["x"] - sw / 2 - 0.02, t["y"] - bh / 2 - bh * 0.75, t["x"] + sw / 2 + 0.02, t["y"] + bh / 2)
    elif st == "shape":  # Ref 10 J26 polygon, radius r of the height
        R = float(t.get("r") or 0.22) * H * 1.1
        w = h = 2 * R
    elif st == "subscribe":  # Ref 10 J19
        w, h = 0.42 * W, (230 if t.get("text") else 160) * u
    elif st == "quiet":  # Ref 10 J18/J20 thin wide-spaced line
        S = 92 if t.get("size") == "big" else 34 if t.get("size") == "small" else 52
        w, h = (len(txt) * S * 0.72 + 40) * u, S * 1.4 * u
    elif st in ("acronym", "evidence", "equation", "quote_badge", "word_study", "count_tiles", "branch"):
        w, h = {"acronym": (0.8 * W, 330), "evidence": (0.62 * W, 520), "equation": (0.55 * W, 110), "quote_badge": (0.5 * W, 160),
                "word_study": (0.38 * W, 330), "count_tiles": (0.55 * W, 300), "branch": (0.45 * W, 0.34 * H)}[st]
    else:
        return None  # full-frame templates: checked as "exclusive" separately
    return (t["x"] - w / W / 2, t["y"] - h / H / 2, t["x"] + w / W / 2, t["y"] + h / H / 2)


def _zoom(scene):
    fr = scene["camera"].get("frame") or None
    mv = scene["camera"].get("move", "hold")
    s = 1.06 if mv in ("pan_lr", "pan_rl", "tilt_up") else max(1.0, float(scene["camera"].get("amount") or 1.0)) if mv == "push_in" else 1.0
    return (fr["x"], fr["y"], fr["zoom"]) if fr else (0.5, 0.5, 1.0), s


def _apply(b, scene, behind=True):
    """Where a box inside the painting ends up on screen (camera.frame crop, then the camera's own scale)."""
    (fx, fy, z), s = _zoom(scene)
    if not behind:
        return b
    x0, y0, x1, y1 = (fx + (b[0] - fx) * z, fy + (b[1] - fy) * z, fx + (b[2] - fx) * z, fy + (b[3] - fy) * z)
    return (0.5 + (x0 - 0.5) * s, 0.5 + (y0 - 0.5) * s, 0.5 + (x1 - 0.5) * s, 0.5 + (y1 - 0.5) * s)


def layer_box(L):
    w = L["h"] * L["aspect"] * H / W
    x0, x1 = L["x"] - w / 2, L["x"] + w / 2
    if L.get("motion") in ("walk_r", "walk_l"):  # travels across: include where it ends up
        pass
    return (x0, L["feetY"] - L["h"], x1, L["feetY"])


def _inter(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def _area(a):
    return max(0, a[2] - a[0]) * max(0, a[3] - a[1])


def _span_t(t, dur):
    return t["frame"], (t["exitFrame"] if t.get("exitFrame") is not None else dur)


def _span_l(L, dur):
    a = 0 if L["enter"] == "cut" else L["enterFrame"]
    return a, (L["exitFrame"] if L.get("exitFrame") is not None else dur)


def _face(L):
    x0, y0, x1, y1 = layer_box(L)
    w, h = x1 - x0, y1 - y0
    return (x0 + 0.2 * w, y0, x1 - 0.2 * w, y0 + 0.28 * h)


def _limits(tl):
    return (M_X, 0.15 if tl.get("letterbox") else M_Y, 1 - M_X, 0.85 if tl.get("letterbox") else 1 - M_Y)


def check(tl):
    out, fps = [], tl["fps"]
    w_tl, h_tl = tl.get("width", W), tl.get("height", H)
    lim = _limits(tl)
    prev_bg = None
    for sc in tl["scenes"]:
        dur, sid = sc["dur"], sc["id"]
        def add(kind, level, msg, f=0):
            out.append({"scene": sid, "t": round((sc["from"] + f) / fps, 1), "kind": kind, "level": level, "msg": msg})
        texts = [(t, text_box(t, w_tl, h_tl)) for t in sc["texts"]]
        layers = [L for L in sc["layers"] if L["role"] not in ("bg", "fx")]
        # 1. out of frame -------------------------------------------------------------
        for t, b in texts:
            if not b:
                continue
            bb = _apply(b, sc, t.get("behind"))
            if t["style"] == "caption_bar":  # full-width bar on purpose: only its height must fit
                bb = (lim[0], bb[1], lim[2], bb[3])
            if bb[0] < lim[0] - 0.005 or bb[2] > lim[2] + 0.005 or bb[1] < lim[1] - 0.005 or bb[3] > lim[3] + 0.005:
                add("out_of_frame", "error", f"text '{t['text'][:24]}' leaves the frame", t["frame"])
        for t, b in texts:  # compare: same width estimate as engine Compare (it shortens the bars so the label fits)
            if t["style"] != "compare":
                continue
            vals = t.get("values") or [1, 1]
            def lab(v):
                n = f"{round(v):,}" if abs(v) >= 100 else (f"{v:.0f}" if float(v).is_integer() else f"{v:.1f}")
                s = f"{n} {t.get('text') or ''}".strip().upper()
                return ((len(s) - s.count(" ")) * CHAR + s.count(" ") * 0.22) * 54
            room = (0.95 - 0.12) * 1920 - 24
            longest = max(lab(v) for v in vals[:2])
            if room - longest < 0.35 * 1920:
                add("out_of_frame", "warn", f"compare label '{t.get('text') or ''}' is long: bars get short"
                    f"{' and the number shrinks' if room - longest < 0.25 * 1920 else ''} — use a shorter unit", t["frame"])
        for L in layers:
            if L["role"] == "fg":
                continue
            bb = _apply(layer_box(L), sc)
            bottom_ok = L["kind"] == "ch" or L["enter"] == "peek"
            if bb[0] < -0.01 or bb[2] > 1.01 or bb[1] < -0.01 or (bb[3] > 1.01 and not bottom_ok):
                add("out_of_frame", "error", f"{L['label']} leaves the frame ({'left' if bb[0] < -0.01 else 'right' if bb[2] > 1.01 else 'top' if bb[1] < -0.01 else 'bottom'})", L["enterFrame"])
        # 2. overlaps ------------------------------------------------------------------
        full = [t for t, b in texts if b is None and t["style"] in FULLFRAME]
        for i, (t1, b1) in enumerate(texts):
            for t2, b2 in texts[i + 1:]:
                a1, e1 = _span_t(t1, dur); a2, e2 = _span_t(t2, dur)
                if min(e1, e2) - max(a1, a2) <= 3:
                    continue
                if b1 and b2:
                    ov = _inter(b1, b2)
                    if ov > 0.08 * min(_area(b1), _area(b2)):
                        add("overlap", "error", f"texts overlap: '{t1['text'][:18]}' + '{t2['text'][:18]}'", max(a1, a2))
                elif (b1 is None and t1 in full) or (b2 is None and t2 in full):
                    add("overlap", "warn", f"text '{(t2 if b1 is None else t1)['text'][:18]}' on top of a full-frame graphic", max(a1, a2))
        for L in layers:
            if L["kind"] != "ch" or L.get("silhouette"):
                continue
            fb = _apply(_face(L), sc); la, le = _span_l(L, dur)
            for t, b in texts:
                if not b or t.get("behind"):
                    continue
                ta, te = _span_t(t, dur)
                if min(le, te) - max(la, ta) > 3 and _inter(b, fb) > 0.25 * _area(fb):
                    add("over_face", "error", f"text '{t['text'][:20]}' covers the face of {L['label']}", max(la, ta))
            for P in layers:
                if P["kind"] != "pr" or P.get("parent") is not None:
                    continue
                pa, pe = _span_l(P, dur)
                if min(le, pe) - max(la, pa) > 3 and _inter(_apply(layer_box(P), sc), fb) > 0.3 * _area(fb):
                    add("over_face", "warn", f"{P['label']} covers the face of {L['label']}", max(la, pa))
        # 3. too fast ------------------------------------------------------------------
        for L in layers:
            a, e = _span_l(L, dur)
            if 0 < e - a < MIN_ON and L["role"] != "fg":
                add("too_fast", "warn", f"{L['label']} is on screen only {(e - a) / fps:.2f} s", a)
            ps = [p["frame"] for p in (L.get("poses") or [])]
            for p1, p2 in zip(ps, ps[1:]):
                if p2 - p1 < 15:
                    add("too_fast", "warn", f"{L['label']} changes pose twice within {(p2 - p1) / fps:.2f} s", p2)
        ent = sorted([L["enterFrame"] for L in layers if L["enter"] != "cut"] + [t["frame"] for t in sc["texts"] if t.get("anim") != "cut"])
        for k in range(len(ent) - BUSY_N + 1):
            if ent[k + BUSY_N - 1] - ent[k] < BUSY_WIN:
                add("too_fast", "warn", f"{BUSY_N}+ things appear within 0.5 s", ent[k]); break
        bg = next((L for L in sc["layers"] if L["role"] == "bg"), None)
        bgk = (bg or {}).get("label")
        if dur < 21 and bgk != prev_bg:
            add("too_fast", "warn", f"whole shot lasts only {dur / fps:.2f} s", 0)
        prev_bg = bgk
        # 4. empty board --------------------------------------------------------------
        if bg and (bg.get("builtin") in PLAIN_BG):
            first = first_visible(sc)
            if first > BLANK:
                add("blank", "error", f"empty {bg['builtin']} board for {first / fps:.1f} s before anything appears", 0)
    out += check_more(tl)
    out += pace(tl)
    return out


def pace(tl):
    """Editor-level checks over the whole video (v3): held shots, depth layers, motion/weather, labels under props."""
    import statistics
    fps, out = tl["fps"], []
    def add(sid, f, kind, level, msg):
        out.append({"scene": sid, "t": round(f / fps, 1), "kind": kind, "level": level, "msg": msg})
    shots = [sc for sc in tl["scenes"] if not any(t["style"] in ("chapter_card", "verse_card") for t in sc["texts"])]
    if shots:
        med = statistics.median(sc["dur"] / fps for sc in shots)
        if med < 4.0:
            add(shots[0]["id"], 0, "pace", "error", f"shots too short: median {med:.1f} s (hold a shot 4–6 s and add elements inside it)")
    for sc in tl["scenes"]:
        bg = next((L for L in sc["layers"] if L["role"] == "bg"), None)
        if sc.get("map"):
            continue
        painting = bg is not None and not bg.get("builtin")
        if sc["dur"] < 45 and painting:
            add(sc["id"], sc["from"], "pace", "warn", f"shot only {sc['dur'] / fps:.1f} s on a painting")
        n = len({L["label"] for L in sc["layers"] if L["role"] != "bg"})
        if painting and sc["dur"] >= 90 and n < 3:
            add(sc["id"], sc["from"], "layers", "warn", f"only {n} layer(s) over the painting (aim 3–4: ambient/mid, hero, support, fg/fx)")
    for sc in tl["scenes"]:  # signature devices: long enough on screen, and on a painting (depth stays behind the scrim)
        bg = next((L for L in sc["layers"] if L["role"] == "bg"), None)
        for t in sc["texts"]:
            need = CARD_DEVICES.get(t["style"]) or OVERLAY_DEVICES.get(t["style"])
            if not need:
                continue
            a, e = _span_t(t, sc["dur"])
            if e - a < need:
                add(sc["id"], sc["from"] + a, "pace", "error", f"`{t['style']}` is on screen only {(e - a) / fps:.1f} s (needs ≥ {need / fps:.1f} s: hold the shot)")
            if t["style"] in CARD_DEVICES and (bg is None or bg.get("builtin")):
                add(sc["id"], sc["from"] + a, "layers", "warn", f"`{t['style']}` sits on a plain board; put it on a painting so the scrim keeps depth behind it")
    is_geo = tl.get("format") == "geoglobe"
    for ch in tl.get("chapters") or []:
        if is_geo:
            continue
        scs = [sc for sc in tl["scenes"] if ch["from"] <= sc["from"] < ch["to"]]
        moving = sum(1 for sc in scs for L in sc["layers"] if L["role"] == "fx" or L.get("motion") in
                     ("boat", "boat_storm", "walk_r", "walk_l", "cloud", "float", "sway", "shake", "spin_away", "drift"))
        moving += sum(1 for sc in scs if sc.get("map"))
        if scs and moving < 3:
            add(scs[0]["id"], scs[0]["from"], "motion", "error", f"chapter '{ch['title']}' has only {moving} moving/weather layers (aim ≥ 3)")
    under = sum(1 for sc in tl["scenes"] for t in sc["texts"] if t["style"] in ("label", "stack") and any(
        L["kind"] == "pr" and abs(L["x"] - t["x"]) < 0.1 and 0 <= t["y"] - L["feetY"] < 0.12 for L in sc["layers"]))
    if tl["scenes"] and not is_geo and under < 3:
        add(tl["scenes"][0]["id"], 0, "labels", "warn", f"only {under} labels under props (reference: icon + label under it, e.g. MORE WEALTH)")
    return out


def fix(tl):
    """Safety fixes in place. Returns a list of what was changed (each is also a check() issue that is now gone)."""
    done = pre_fix(tl) + move_fix(tl)
    fps = tl["fps"]
    lbox = logo_box(tl)
    w_tl, h_tl = tl.get("width", W), tl.get("height", H)
    lim = _limits(tl)
    for sc in tl["scenes"]:
        dur = sc["dur"]
        (fx, fy, z), s = _zoom(sc)
        k = z * s
        layers = [L for L in sc["layers"] if L["role"] not in ("bg", "fx", "fg")]
        # A. layers back inside the visible frame (inverse of the camera crop)
        for L in layers:
            x0, y0, x1, y1 = layer_box(L)
            vis0 = fx + (0.5 + (lim[0] - 0.5) / s - fx) / z; vis1 = fx + (0.5 + (lim[2] - 0.5) / s - fx) / z
            vtop = fy + (0.5 + (lim[1] - 0.5) / s - fy) / z; vbot = fy + (0.5 + (lim[3] - 0.5) / s - fy) / z
            w, h = x1 - x0, y1 - y0
            changed = False
            if w > (vis1 - vis0) or (L["kind"] != "ch" and h > vbot - vtop):
                sc_ = min((vis1 - vis0) / w if w > (vis1 - vis0) else 1, (vbot - vtop) / h if (L["kind"] != "ch" and h > vbot - vtop) else 1) * 0.98
                L["h"] *= sc_; w *= sc_; h *= sc_; changed = True
            if L["x"] - w / 2 < vis0:
                L["x"] = vis0 + w / 2; changed = True
            if L["x"] + w / 2 > vis1:
                L["x"] = vis1 - w / 2; changed = True
            if L["feetY"] - h < vtop:
                L["feetY"] = vtop + h; changed = True
            if L["kind"] != "ch" and L["enter"] != "peek" and L["feetY"] > vbot:
                L["feetY"] = vbot; changed = True
            if changed:
                done.append(f"{sc['id']}: moved {L['label']} inside the frame")
        # B. min time on screen for props / characters
        for L in layers:
            a, e = _span_l(L, dur)
            if 0 < e - a < MIN_ON:
                if L.get("exitFrame") is not None and L["exitFrame"] < dur:
                    L["exitFrame"] = min(dur, a + MIN_ON)
                elif L["enter"] != "cut":
                    L["enterFrame"] = max(4, dur - MIN_ON)
                done.append(f"{sc['id']}: {L['label']} now stays ≥0.8 s")
        # B2. entrances spread out: never 3 things within 0.5 s (each gets ~0.27 s to be seen)
        ents = sorted([(L["enterFrame"], 0, L) for L in layers if L["enter"] != "cut"] +
                      [(t["frame"], 1, t) for t in sc["texts"] if t.get("anim") != "cut"], key=lambda e: e[0])
        last2 = []
        moved = 0
        for f0, isT, it in ents:
            if len(last2) == 2 and f0 - last2[0] < BUSY_WIN:
                nf = last2[0] + BUSY_WIN
                if nf < dur - 12:
                    if isT:
                        it["frame"] = nf
                    else:
                        it["enterFrame"] = nf
                    f0 = nf; moved += 1
            last2 = (last2 + [f0])[-2:]
        if moved:
            done.append(f"{sc['id']}: spread {moved} entrance(s) so they can be read")
        # C. texts inside the frame, off faces, not on top of each other
        texts = [t for t in sc["texts"] if text_box(t, w_tl, h_tl)]
        for t in texts:
            b = text_box(t, w_tl, h_tl)
            if b[2] - b[0] > lim[2] - lim[0] and t["style"] in ("keyword",) and t.get("size") != "small":
                t["size"] = "small"; b = text_box(t, w_tl, h_tl); done.append(f"{sc['id']}: '{t['text'][:18]}' made smaller to fit")
            dx = max(0, lim[0] - b[0]) - max(0, b[2] - lim[2]); dy = max(0, lim[1] - b[1]) - max(0, b[3] - lim[3])
            if t["style"] != "caption_bar" and (abs(dx) > 1e-4 or abs(dy) > 1e-4):
                t["x"] += dx; t["y"] += dy; done.append(f"{sc['id']}: '{t['text'][:18]}' moved inside the frame")
        chars = [L for L in layers if L["kind"] == "ch" and not L.get("silhouette")]
        def faces_hit(t, b):
            ta, te = _span_t(t, dur)
            for L in chars:
                la, le = _span_l(L, dur)
                fb = _apply(_face(L), sc)
                if min(le, te) - max(la, ta) > 3 and _inter(b, fb) > 0.25 * _area(fb):
                    return True
            return False
        placed = []
        for t in sorted(texts, key=lambda x: x["frame"]):
            if t["style"] == "caption_bar":
                placed.append(t); continue
            b = text_box(t, w_tl, h_tl)
            def bad(bx):
                if t.get("behind") is not True and faces_hit(t, bx):
                    return True
                if lbox and _inter(bx, lbox) > 0.02 * _area(lbox):  # the channel logo's corner is a no-go zone
                    return True
                for o in placed:
                    oa, oe = _span_t(o, dur); ta, te = _span_t(t, dur)
                    ob = text_box(o, w_tl, h_tl)
                    if ob and min(oe, te) - max(oa, ta) > 3 and _inter(bx, ob) > 0.08 * min(_area(bx), _area(ob)):
                        return True
                return False
            if bad(b):
                hgt = b[3] - b[1]
                cands = sorted({round(y, 3) for y in [t["y"] + d * hgt * 1.1 for d in (1, -1, 2, -2, 3, -3)] + [0.15, 0.3, 0.7, 0.85]},
                               key=lambda y: abs(y - t["y"]))
                for y in cands:
                    nb = (b[0], y - hgt / 2, b[2], y + hgt / 2)
                    if nb[1] >= lim[1] and nb[3] <= lim[3] and not bad(nb):
                        done.append(f"{sc['id']}: '{t['text'][:18]}' moved to y={y:.2f} (was overlapping)"); t["y"] = y; break
                else:  # no free place: the earlier text leaves when this one arrives
                    for o in placed:
                        ob = text_box(o, w_tl, h_tl)
                        if ob and _inter(b, ob) > 0 and (o.get("exitFrame") is None or o["exitFrame"] > t["frame"]):
                            o["exitFrame"], o["exit"] = t["frame"], o.get("exit") or "fade"
                            done.append(f"{sc['id']}: '{o['text'][:18]}' leaves when '{t['text'][:18]}' arrives")
            placed.append(t)
        # D. no empty board: the first element arrives within 0.2 s
        bg = next((L for L in sc["layers"] if L["role"] == "bg"), None)
        if bg and bg.get("builtin") in PLAIN_BG and first_visible(sc) > BLANK:
            f0 = first_visible(sc)
            big = sorted([L for L in layers if L["enter"] != "cut"], key=lambda L: -L["h"] * L["aspect"])
            tx = [t for t in sc["texts"] if t["style"] not in ("checklist", "numbered")]
            if big:
                big[0]["enterFrame"] = 2
            elif tx:
                min(tx, key=lambda t: t["frame"])["frame"] = 2
            done.append(f"{sc['id']}: main element now arrives at once (board was empty {f0 / fps:.1f} s)")
    done += post_fix(tl)
    return done


# ---------------------------------------------------------------------------------------------------------------------
# 2026-12-05 review of an agent's video ("Why Jesus Didn't Ask for Help"): what slipped through the checks above
#  - up to 6 texts on screen at once (clock + POV + SILENT + map + 2 labels)       -> MAX_TEXTS groups at a time
#  - prophecy / choice cards drawn over the presenter's face for 9 s              -> characters under a card fade out
#  - a crown prop sitting on the channel logo                                       -> nothing inside the logo's box
#  - a verse faded out 2.5 s before the next text came: blank page               -> a text stays until the next arrives
#  - the Bible-page verse ran across the presenter's face                          -> it moves beside the presenter
#  - paintings with nothing on them for ~1 s at a cut                              -> the first element arrives at once
#  - soldiers walking over Jesus' face                                             -> the front figure steps aside
MAX_TEXTS = 3          # text groups visible at the same time (all labels = 1 group, a stack = 1 group)
GAP = 30               # a text that leaves ≥ 1 s before the next one arrives stays until then
CARDS = set(CARD_DEVICES) | {"choice", "recap"}
NOT_COUNTED = {"hidden_lamp", "pov", "caption_bar"}
BIG_TEXT = {"verse_card", "word_study", "evidence", "quote_badge", "acronym", "note", "dict", "equation"}


def _group(t):
    return t["style"] if t["style"] in ("label", "stack") else id(t)


def _visible_at(t, f, dur):
    a, e = _span_t(t, dur)
    return a <= f < e


def logo_box(tl):
    lg = tl.get("logo") or None
    if not lg:
        return None
    w = (lg.get("widthPct") or 14) / 100
    h = w * (lg.get("aspect") or 1.0) * 16 / 9
    if lg.get("x") is not None and lg.get("y") is not None:
        x0, y0 = lg["x"], lg["y"]
    else:
        m = (lg.get("marginPct") or 1.5) / 100
        x0 = 1 - m - w if "right" in (lg.get("corner") or "top_right") else m
        y0 = m if "top" in (lg.get("corner") or "top_right") else 1 - m - h
    return (x0 - 0.01, y0 - 0.01, x0 + w + 0.01, y0 + h + 0.01)


def _chars(sc):
    return [L for L in sc["layers"] if L["role"] not in ("bg", "fx", "fg") and L["kind"] == "ch" and not L.get("silhouette")]


def pre_fix(tl):
    """Before the overlap fixes: close text gaps, move the Bible-page verse off faces."""
    done = []
    for sc in tl["scenes"]:
        dur = sc["dur"]
        texts = [t for t in sc["texts"] if t["style"] not in NOT_COUNTED]
        for t in texts:  # a text that leaves long before the next one arrives stays until then (no dead air)
            e = t.get("exitFrame")
            if e is None or e >= dur - 3:
                continue
            others = [o for o in texts if o is not t and _visible_at(o, e + GAP // 2, dur)]
            nxt = [o["frame"] for o in texts if o is not t and o["frame"] >= e]
            if not others and (not nxt or min(nxt) - e > GAP):
                t["exitFrame"] = min(nxt) if nxt else None
                done.append(f"{sc['id']}: '{t['text'][:18]}' stays until the next text (no empty gap)")
        for t in sc["texts"]:  # Bible page beside the presenter, not across the face
            if t["style"] != "verse_card" or not t.get("plain"):
                continue
            ta, te = _span_t(t, dur)
            faces = [_apply(_face(L), sc) for L in _chars(sc) if min(_span_l(L, dur)[1], te) - max(_span_l(L, dur)[0], ta) > 3]
            if not faces:
                continue
            for x in (t.get("x", 0.5), 0.62, 0.38, 0.66, 0.34):
                b = (x - 0.28, 0.2, x + 0.28, 0.8)
                if b[0] >= M_X and b[2] <= 1 - M_X and not any(_inter(b, fb) > 0.1 * _area(fb) for fb in faces):
                    if x != t.get("x", 0.5):
                        t["x"] = x
                        done.append(f"{sc['id']}: Bible-page verse moved to x={x} (was over a face)")
                    break
    return done


def move_fix(tl):
    """Before the text fixes: figures step off each other's faces, and nothing sits in the logo's corner."""
    done = []
    lb = logo_box(tl)
    for sc in tl["scenes"]:
        dur, sid = sc["dur"], sc["id"]
        (fx, fy, z), s = _zoom(sc)
        layers = [L for L in sc["layers"] if L["role"] not in ("bg", "fx", "fg")]
        # 3. a figure in front never covers another figure's face: the smaller one steps aside
        chars = _chars(sc)
        for i, A in enumerate(chars):
            for B in chars[i + 1:]:
                fa, fb = _apply(_face(A), sc), _apply(_face(B), sc)
                ba, bb = _apply(layer_box(A), sc), _apply(layer_box(B), sc)
                (a0, a1), (b0, b1) = _span_l(A, dur), _span_l(B, dur)
                if min(a1, b1) - max(a0, b0) <= 3:
                    continue
                order = sc["layers"]
                front, back = (B, A) if order.index(B) > order.index(A) else (A, B)  # later in the list = drawn on top
                fbk, bfr = _apply(_face(back), sc), _apply(layer_box(front), sc)
                if _inter(bfr, fbk) <= 0.3 * _area(fbk):
                    continue
                k = max(0.01, z * s)
                w = (bfr[2] - bfr[0]) / k
                moved = False
                for dx in sorted(((fbk[2] - bfr[0] + 0.01), -(bfr[2] - fbk[0] + 0.01)), key=abs):  # the shorter step first
                    nx = front["x"] + dx / k
                    if M_X < nx - w / 2 and nx + w / 2 < 1 - M_X:
                        front["x"] = round(nx, 4)
                        done.append(f"{sid}: {front['label']} stepped aside (it covered the face of {back['label']})")
                        moved = True
                        break
                if not moved:  # no room to step aside: the covered figure is drawn in front instead
                    order.remove(back)
                    order.insert(order.index(front) + 1, back)
                    done.append(f"{sid}: {back['label']} now drawn in front of {front['label']} (its face was covered)")
        # 4. nothing inside the logo's box
        if lb:
            right = (lb[0] + lb[2]) / 2 > 0.5
            for L in layers:
                b = _apply(layer_box(L), sc)
                if _inter(b, lb) > 0.02 * _area(lb):
                    dx = (lb[0] - b[2]) if right else (lb[2] - b[0])
                    L["x"] = round(L["x"] + dx / max(0.01, z * s), 4)
                    done.append(f"{sid}: {L['label']} moved out of the logo's corner")
            for t in sc["texts"]:
                b = text_box(t)
                if not b or t["style"] in NOT_COUNTED:
                    continue
                if _inter(b, lb) > 0.02 * _area(lb):
                    dx = (lb[0] - b[2]) if right else (lb[2] - b[0])
                    if M_X <= b[0] + dx and b[2] + dx <= 1 - M_X:
                        t["x"] = round(t["x"] + dx, 4)
                    else:
                        t["y"] = round(t["y"] + (lb[3] - b[1]), 4)
                    done.append(f"{sid}: '{t['text'][:18]}' moved out of the logo's corner")
    return done


def post_fix(tl):
    done = []
    lb = logo_box(tl)
    for sc in tl["scenes"]:
        dur, sid = sc["dur"], sc["id"]
        (fx, fy, z), s = _zoom(sc)
        layers = [L for L in sc["layers"] if L["role"] not in ("bg", "fx", "fg")]
        # 1. not more than MAX_TEXTS groups at once: the oldest leaves when a new one arrives
        texts = sorted([t for t in sc["texts"] if t["style"] not in NOT_COUNTED], key=lambda t: t["frame"])
        for t in texts:
            vis = [o for o in texts if o is not t and o["frame"] <= t["frame"] and _visible_at(o, t["frame"], dur)]
            groups = {}
            for o in vis:
                groups.setdefault(_group(o), []).append(o)
            if _group(t) in groups:
                continue  # one more label / stack item joins its group
            while len(groups) >= MAX_TEXTS:
                old_k = min(groups, key=lambda k: min(o["frame"] for o in groups[k]))
                for o in groups.pop(old_k):
                    o["exitFrame"], o["exit"] = t["frame"], o.get("exit") or "fade"
                done.append(f"{sid}: an older text leaves when '{t['text'][:18] or t['style']}' arrives (max {MAX_TEXTS} at once)")
        # 2. a card device has the screen to itself: other texts leave and characters under it fade out
        for t in sc["texts"]:
            if t["style"] not in CARDS:
                continue
            ta, te = _span_t(t, dur)
            for o in sc["texts"]:
                if o is t or o["style"] in ("hidden_lamp",) or not _visible_at(o, ta, dur) or o["frame"] > ta:
                    continue
                o["exitFrame"], o["exit"] = ta, o.get("exit") or "fade"
                done.append(f"{sid}: '{(o['text'] or o['style'])[:18]}' leaves when the `{t['style']}` card arrives")
            for L in _chars(sc):
                la, le = _span_l(L, dur)
                fb = _apply(_face(L), sc)
                cx, cy = (fb[0] + fb[2]) / 2, (fb[1] + fb[3]) / 2
                if not (0.04 < cx < 0.96 and 0.1 < cy < 0.88) or le <= ta or la >= te:
                    continue
                if la <= ta:
                    L["exitFrame"] = ta
                else:
                    L["enterFrame"] = te if te < dur else L["enterFrame"]
                    if te >= dur:
                        L["exitFrame"] = L["enterFrame"]
                done.append(f"{sid}: {L['label']} fades out under the `{t['style']}` card (its face was covered)")
        # 4b. a big text card (verse, word study…) that still covers a background figure's face: that figure fades out
        for t in sc["texts"]:
            if t["style"] not in BIG_TEXT:
                continue
            bx = text_box(t)
            if not bx:
                continue
            ta, te = _span_t(t, dur)
            for L in _chars(sc):
                if L["role"] == "hero":
                    continue
                la, le = _span_l(L, dur)
                fb = _apply(_face(L), sc)
                if min(le, te) - max(la, ta) > 3 and _inter(bx, fb) > 0.25 * _area(fb):
                    L["exitFrame"] = ta if la <= ta else L["enterFrame"]
                    done.append(f"{sid}: {L['label']} fades out under '{t['text'][:18]}' (its face was covered)")
        # 5. no empty painting at a cut: something arrives within 0.6 s
        bg = next((L for L in sc["layers"] if L["role"] == "bg"), None)
        if bg and not bg.get("builtin") and first_visible(sc) > 18:
            f0 = first_visible(sc)
            big = sorted([L for L in layers if L["enter"] != "cut"], key=lambda L: -L["h"] * L["aspect"])
            tx = [t for t in sc["texts"] if t["style"] not in NOT_COUNTED]
            if big:
                big[0]["enterFrame"] = 2
            elif tx:
                min(tx, key=lambda t: t["frame"])["frame"] = 2
            done.append(f"{sid}: first element arrives at once (painting was empty {f0 / tl['fps']:.1f} s)")
    return done


def check_more(tl):
    out, fps = [], tl["fps"]
    lb = logo_box(tl)
    for sc in tl["scenes"]:
        dur, sid = sc["dur"], sc["id"]
        def add(kind, level, msg, f=0):
            out.append({"scene": sid, "t": round((sc["from"] + f) / fps, 1), "kind": kind, "level": level, "msg": msg})
        texts = [t for t in sc["texts"] if t["style"] not in NOT_COUNTED]
        for t in texts:
            g = {_group(o) for o in texts if _visible_at(o, t["frame"], dur)}
            if len(g) > MAX_TEXTS:
                add("clutter", "error", f"{len(g)} texts on screen at once (max {MAX_TEXTS})", t["frame"]); break
        for t in sc["texts"]:
            if t["style"] not in CARDS:
                continue
            ta, te = _span_t(t, dur)
            for L in _chars(sc):
                la, le = _span_l(L, dur)
                fb = _apply(_face(L), sc)
                cx, cy = (fb[0] + fb[2]) / 2, (fb[1] + fb[3]) / 2
                if 0.04 < cx < 0.96 and 0.1 < cy < 0.88 and min(le, te) - max(la, ta) > 6:
                    add("over_face", "error", f"`{t['style']}` card covers the face of {L['label']}", max(la, ta))
        if lb:
            for L in sc["layers"]:
                if L["role"] in ("bg", "fx", "fg"):
                    continue
                if _inter(_apply(layer_box(L), sc), lb) > 0.02 * _area(lb):
                    add("logo", "error", f"{L['label']} sits on the logo", _span_l(L, dur)[0])
            for t in texts:
                b = text_box(t)
                if b and _inter(b, lb) > 0.02 * _area(lb):
                    add("logo", "error", f"text '{t['text'][:18]}' sits on the logo", t["frame"])
        bg = next((L for L in sc["layers"] if L["role"] == "bg"), None)
        if bg and not bg.get("builtin") and first_visible(sc) > 18:
            add("blank", "warn", f"painting with nothing on it for {first_visible(sc) / fps:.1f} s at the cut", 0)
    if tl["scenes"]:  # the very first frame must show a picture (no black iris start, no keyhole)
        s0 = tl["scenes"][0]
        if s0.get("mask") == "circle":
            out.append({"scene": s0["id"], "t": 0.0, "kind": "opening", "level": "error",
                        "msg": "keyhole circle on the opening: most of the frame stays black — pick another opening (planner_rules 'Opening menu')"})
    return out


if __name__ == "__main__":
    tl = json.loads((Path(sys.argv[1]) / "build" / "timeline.json").read_text(encoding="utf-8"))
    iss = check(tl)
    from collections import Counter
    print(dict(Counter(f"{i['kind']}/{i['level']}" for i in iss)))
    for i in iss:
        print(f"{i['level']:5} {i['scene']} {i['t']:6.1f}s {i['kind']:13} {i['msg']}")
