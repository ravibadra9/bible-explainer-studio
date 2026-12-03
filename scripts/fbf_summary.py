"""Turn frames.npz (+ audio16k.wav, + transcript.json if present) into frame-exact editing findings.
usage: python fbf_summary.py <video> <outdir>
Writes outdir/summary.json, outdir/opening_timeline.txt, outdir/events.csv and review strips (strip_*.jpg)."""
import sys, os, json, wave, subprocess
import numpy as np, cv2
src, out = sys.argv[1], sys.argv[2]
Z = np.load(os.path.join(out, "frames.npz"))
D = Z["data"]; C = list(Z["cols"]); fps = float(Z["fps"]); W = int(Z["W"]); H = int(Z["H"])
col = lambda k: D[:, C.index(k)]
N = len(D); T = np.arange(N) / fps; dur = N / fps
hist, mad, scale, rot, tx, ty, inl, loc = (col(k) for k in ["hist", "mad", "scale", "rot", "tx", "ty", "inl", "loc"])
luma, sat, sharp, org, wbox = (col(k) for k in ["luma", "sat", "sharp", "org", "wht_box"])
def med(x, w):
    from numpy.lib.stride_tricks import sliding_window_view as sw
    p = np.pad(x, (w // 2, w - 1 - w // 2), mode="edge"); return np.median(sw(p, w), axis=1)
def dist(x, nd=2):
    x = np.asarray(x, float)
    if not len(x): return None
    return {"n": int(len(x)), "median": round(float(np.median(x)), nd), "mean": round(float(x.mean()), nd),
            "p10": round(float(np.percentile(x, 10)), nd), "p90": round(float(np.percentile(x, 90)), nd)}
def ts(t): return f"{int(t // 60)}:{t % 60:05.2f}"

# ---------------- cuts + transitions (frame exact) ----------------
base = med(hist, 31)
spike = (hist > np.maximum(0.25, base * 3)) & (inl < 0.6)
# group consecutive changed frames: a run of 1 frame = hard cut, longer = blended transition
soft = (hist > np.maximum(0.06, base * 2.5)) & (inl < 0.75)
cuts = []
i = 1
while i < N:
    if spike[i] or (soft[i] and soft[min(i + 1, N - 1)] and soft[min(i + 2, N - 1)]):
        j = i
        while j + 1 < N and soft[j + 1] and j - i < 45: j += 1
        if not cuts or i - cuts[-1]["end"] > 4:
            cuts.append({"start": i, "end": j})
        else:
            cuts[-1]["end"] = j
        i = j + 1
    else:
        i += 1
for c in cuts:
    a, b = c["start"], c["end"]; L = b - a + 1
    pre = luma[max(0, a - 3)]; post = luma[min(N - 1, b + 1)]; seg = luma[a:b + 1]
    txs = tx[a:b + 1]; scs = scale[a:b + 1]
    if L <= 1: kind = "hard"
    elif seg.min() < min(pre, post) - 25 and seg.min() < 40: kind = "dip_to_black"
    elif seg.max() > max(pre, post) + 25: kind = "flash_white"
    elif np.abs(txs).sum() > 0.5 and np.median(inl[a:b + 1]) > 0.3: kind = "slide_whip"
    elif abs(np.log(np.prod(np.clip(scs, 0.5, 2)))) > 0.3: kind = "zoom_transition"
    elif L <= 3: kind = "hard_2_3f"
    else: kind = "dissolve"
    ref = float(np.median(sharp[max(0, a - 30):max(1, a - 2)])) if a > 3 else float(sharp[a])
    c.update(frames=int(L), kind=kind, t=round(a / fps, 3), blur_ratio=round(float(sharp[a:b + 2].min()) / max(1e-3, ref), 2))
cut_starts = np.array([c["start"] for c in cuts] or [0])
bounds = [0] + [c["end"] + 1 for c in cuts] + [N]
shots = [(bounds[k], (cuts[k]["start"] if k < len(cuts) else N)) for k in range(len(bounds) - 1)]
shots = [(a, b) for a, b in shots if b - a >= 3]
shot_len = np.array([(b - a) / fps for a, b in shots])

# ---------------- camera move per shot ----------------
cam = []
for a, b in shots:
    s = slice(a + 1, b)
    good = inl[s] > 0.5
    if good.sum() < 3: cam.append(None); continue
    z = float(np.exp(np.log(np.clip(scale[s][good], 0.8, 1.25)).sum()))
    px = float(tx[s][good].sum()); py = float(ty[s][good].sum()); r = float(rot[s][good].sum())
    sp = np.abs(np.log(np.clip(scale[s], 0.8, 1.25))) + np.hypot(tx[s], ty[s])
    L = len(sp)
    if L >= 9:
        th = [sp[:L // 3].mean(), sp[L // 3:2 * L // 3].mean(), sp[2 * L // 3:].mean()]
        ease = "ease_in_out" if th[1] > 1.4 * max(th[0], th[2]) else "ease_in" if th[2] > 1.4 * th[0] else "ease_out" if th[0] > 1.4 * th[2] else "linear"
    else: ease = "short"
    # shake = fast sign flips of translation with visible size
    flips = int(((np.sign(tx[s][:-1]) != np.sign(tx[s][1:])) & (np.abs(tx[s][1:]) > 0.004)).sum())
    moves = []
    if z > 1.03: moves.append("push_in")
    if z < 0.97: moves.append("pull_out")
    if abs(px) > 0.03: moves.append("pan_lr" if px < 0 else "pan_rl")   # content moves left = camera pans right
    if abs(py) > 0.03: moves.append("tilt_down" if py < 0 else "tilt_up")
    if abs(r) > 4: moves.append("rotate")
    if flips >= 4 and flips / max(1, L) > 0.15: moves.append("shake")
    cam.append({"zoom": round(z, 3), "pan_x": round(px, 3), "pan_y": round(py, 3), "rot": round(r, 2),
                "moves": moves or ["still"], "ease": ease, "speed_zoom_pct_s": round(abs(np.log(z)) / max(1e-3, (b - a) / fps) * 100, 2)})
from collections import Counter
mc = Counter(m for c in cam if c for m in c["moves"])
combo = Counter("+".join(c["moves"]) for c in cam if c)

# ---------------- local pops (props / characters / text entering) ----------------
lb = med(loc, 15)
act = (loc > np.maximum(0.012, lb * 2)) & (inl > 0.4)
pops = []
i = 0
while i < N:
    if act[i]:
        j = i
        while j + 1 < N and act[j + 1]: j += 1
        if j - i >= 1:
            bb = D[i:j + 1, C.index("lx0"):C.index("ly1") + 1]; bb = bb[bb[:, 0] >= 0]
            box = bb.mean(0).tolist() if len(bb) else [-1] * 4
            o_rise = float(org[min(N - 1, j + 2)] - org[max(0, i - 2)]); w_rise = float(wbox[min(N - 1, j + 2)] - wbox[max(0, i - 2)])
            big = float(loc[i:j + 1].max()) > 0.35 and box[0] >= 0 and box[2] - box[0] > 0.85 and box[3] - box[1] > 0.6
            what = "full_frame_slide" if big else "orange_text" if o_rise > 0.002 else "white_label" if w_rise > 0.004 else "object"
            shot_sh = float(np.median(sharp[max(0, i - 45):max(1, i - 2)])) if i > 3 else float(sharp[i])
            blur = float(sharp[i:j + 1].min()) / max(1e-3, shot_sh)
            pops.append({"start": i, "frames": j - i + 1, "area": round(float(loc[i:j + 1].max()), 3), "box": [round(v, 2) for v in box], "what": what, "blur_ratio": round(blur, 2)})
        i = j + 1
    else:
        i += 1
pops = [p for p in pops if not np.any(np.abs(cut_starts - p["start"]) <= 3)]
pc = Counter(p["what"] for p in pops)

# ---------------- text on/off (orange keyword titles, white label boxes) ----------------
def onoff(x, on, off, min_f):
    ev = []; st = None
    for k in range(N):
        if st is None and x[k] > on: st = k
        elif st is not None and x[k] < off:
            if k - st >= min_f: ev.append((st, k))
            st = None
    return ev
def ramp(x, a):  # frames from first appearance to 90 % of its held level
    hold = np.median(x[a:a + int(fps)]) if a + 3 < N else x[a]
    k = a
    while k > 0 and x[k - 1] > 0.1 * hold and a - k < 30: k -= 1
    e = k
    while e < N - 1 and x[e] < 0.9 * hold and e - k < 45: e += 1
    return e - k + 1
otext = onoff(org, 0.004, 0.0015, int(fps * 0.4))
wtext = onoff(wbox, 0.03, 0.015, int(fps * 0.4))
def tstats(ev, x):
    return {"count": len(ev), "per_min": round(len(ev) / dur * 60, 2), "on_s": dist([(b - a) / fps for a, b in ev]),
            "entrance_frames": dist([ramp(x, a) for a, b in ev], 1)}
text = {"orange_keyword": tstats(otext, org), "white_label": tstats(wtext, wbox)}
obox = [D[a + int(fps * 0.3), C.index("ox0"):C.index("oy1") + 1] for a, b in otext if a + int(fps * 0.3) < N]
obox = [b for b in obox if b[0] >= 0]
if obox:
    ob = np.array(obox); text["orange_keyword"]["box_median"] = [round(float(v), 2) for v in np.median(ob, 0)]
    cy = (ob[:, 1] + ob[:, 3]) / 2; text["orange_keyword"]["vertical_place"] = dict(Counter(np.where(cy < .33, "top", np.where(cy < .66, "middle", "bottom"))))

# ---------------- rack focus (blur -> sharp or sharp -> blur inside a shot, no cut) ----------------
focus = []
lsh = np.log(sharp + 1)
for a, b in shots:
    k = a + 3
    while k < b - 12:
        d = lsh[k + 10] - lsh[k]
        if abs(d) > 0.55 and inl[k:k + 10].mean() > 0.5 and loc[k:k + 10].max() < 0.3:
            focus.append((k, "to_sharp" if d > 0 else "to_blur")); k += 30
        else: k += 2
# ---------------- flashes & shakes ----------------
dl = np.diff(luma, prepend=luma[0])
flash = [k for k in range(2, N - 6) if dl[k] > 22 and luma[k + 1:k + 7].min() < luma[k] - 15 and not np.any(np.abs(cut_starts - k) <= 1)]

# ---------------- audio, per video frame ----------------
aud = {}
wav = os.path.join(out, "audio16k.wav")
if os.path.exists(wav):
    w = wave.open(wav); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = sr / fps; nf = min(N, int(len(x) / hop) - 1)
    win = int(round(hop)); idx = (np.arange(nf) * hop).astype(int)
    fr = np.stack([x[i:i + 1024] if i + 1024 <= len(x) else np.pad(x[i:], (0, i + 1024 - len(x))) for i in idx])
    spec = np.abs(np.fft.rfft(fr * np.hanning(1024), axis=1)); fq = np.fft.rfftfreq(1024, 1 / sr)
    rms = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-6)
    hi = 10 * np.log10(spec[:, fq > 3000].sum(1) + 1e-9); lo = 10 * np.log10(spec[:, fq < 150].sum(1) + 1e-9)
    flux = np.maximum(0, np.diff(np.log(spec + 1e-6), axis=0, prepend=np.log(spec[:1] + 1e-6))).sum(1)
    fb = med(flux, 31); on = [k for k in range(1, nf - 1) if flux[k] > fb[k] * 2.2 and flux[k] >= flux[k - 1] and flux[k] >= flux[k + 1]]
    on = np.array(on)
    def lag(evs):
        if not len(on): return None
        L = []
        for e in evs:
            d = on - e; d = d[np.abs(d) <= 8]
            if len(d): L.append(int(d[np.argmin(np.abs(d))]))
        hit = len(L) / max(1, len(evs))
        return {"pct_with_sound_hit_within_8f": round(hit * 100, 1), "lag_frames": dict(sorted(Counter(L).items())),
                "median_lag_frames": float(np.median(L)) if L else None}
    # event-triggered sound energy around cuts and pops (high band = whoosh/ding, low band = boom)
    def eta(evs, s):
        evs = [e for e in evs if 10 <= e < nf - 10]
        if not evs: return None
        m = np.mean([s[e - 10:e + 11] - np.median(s[max(0, e - 60):e - 10]) for e in evs], 0)
        return [round(float(v), 1) for v in m]
    cutf = [c["start"] for c in cuts]; popf = [p["start"] for p in pops]; otf = [a for a, b in otext]
    aud = {"onsets_per_min": round(len(on) / dur * 60, 1),
           "cut_sync": lag(cutf), "pop_sync": lag(popf), "orange_text_sync": lag(otf),
           "hi_band_around_cut_-10..+10f": eta(cutf, hi), "lo_band_around_cut_-10..+10f": eta(cutf, lo),
           "hi_band_around_text_-10..+10f": eta(otf, hi),
           "rms_db_p10_p50_p90": [round(float(np.percentile(rms[rms > -60], q)), 1) for q in (10, 50, 90)]}
    tr = os.path.join(out, "transcript.json")
    if os.path.exists(tr):
        S = json.load(open(tr, encoding="utf-8")); words = [w_ for s_ in S for w_ in s_["words"]]
        sp = np.zeros(nf, bool)
        for _, a, b in words: sp[int(a * fps):int(b * fps) + 1] = True
        gaps = []  # music level in pauses >0.6 s vs under speech nearby = ducking depth
        k = 0
        while k < nf:
            if not sp[k]:
                j = k
                while j + 1 < nf and not sp[j + 1]: j += 1
                if (j - k) / fps > 0.6 and k > fps:
                    gaps.append(float(np.median(rms[k + 3:j - 2])) - float(np.median(rms[max(0, k - int(fps)):k])))
                k = j + 1
            else: k += 1
        wps = len(words) / (words[-1][2] - words[0][1]) * 60 if words else 0
        # text pop vs the spoken word: lag from nearest word start to orange text start
        wst = np.array([a for _, a, b in words]) * fps
        tl = [float((a - wst[np.argmin(np.abs(wst - a))]) / fps) for a, b in otext] if len(wst) else []
        sent_ends = [s_["end"] for s_ in S]
        cut_vs_sent = [float(min(sent_ends, key=lambda e: abs(e - c["t"])) - c["t"]) for c in cuts] if sent_ends else []
        aud.update(words_per_min=round(wps, 1), pause_vs_speech_db=dist(gaps, 1),
                   text_minus_word_start_s=dist(tl), cuts_within_0_3s_of_sentence_end_pct=round(float(np.mean(np.abs(cut_vs_sent) < 0.3)) * 100, 1) if cut_vs_sent else None,
                   cuts_per_sentence=round(len(cuts) / max(1, len(S)), 2))

# ---------------- "something new" rhythm ----------------
newf = sorted(set([c["start"] for c in cuts] + [p["start"] for p in pops] + [a for a, b in otext] + [a for a, b in wtext] + [k for k, _ in focus]))
gaps = np.diff(newf) / fps if len(newf) > 1 else np.array([])
rhythm = {"new_events_per_min": round(len(newf) / dur * 60, 1), "gap_s": dist(gaps),
          "pct_gaps_over_3s": round(float((gaps > 3).mean()) * 100, 1) if len(gaps) else None,
          "longest_gaps_s": [[round(float(g), 1), ts(newf[k] / fps)] for k, g in sorted(enumerate(gaps), key=lambda kv: -kv[1])[:5]]}
by_min = []
for m0 in range(0, int(dur), 60):
    a, b = int(m0 * fps), int(min(N, (m0 + 60) * fps))
    by_min.append({"min": m0 // 60, "cuts": int(sum(a <= c["start"] < b for c in cuts)), "pops": int(sum(a <= p["start"] < b for p in pops)),
                   "texts": int(sum(a <= s < b for s, e in otext + wtext)), "focus": int(sum(a <= k < b for k, _ in focus)), "luma": round(float(luma[a:b].mean()), 0)})

S = {"video": os.path.basename(src), "fps": round(fps, 3), "frames": N, "minutes": round(dur / 60, 2),
     "cuts": {"count": len(cuts), "per_min": round(len(cuts) / dur * 60, 1), "kinds": dict(Counter(c["kind"] for c in cuts)),
              "transition_frames": dist([c["frames"] for c in cuts if c["kind"] != "hard"], 1),
              "pct_nonhard_with_motion_blur": round(float(np.mean([c["blur_ratio"] < 0.6 for c in cuts if c["kind"] != "hard"] or [0])) * 100, 1)},
     "shot_s": dist(shot_len), "shot_frames_hist": dict(Counter(np.clip((shot_len * fps // 15 * 15).astype(int), 0, 300).tolist())),
     "camera": {"moves": dict(mc), "top_combos": combo.most_common(10),
                "pct_shots_still": round(mc.get("still", 0) / max(1, sum(1 for c in cam if c)) * 100, 1),
                "ease": dict(Counter(c["ease"] for c in cam if c)),
                "zoom_push_in": dist([c["zoom"] for c in cam if c and c["zoom"] > 1.03], 3),
                "zoom_speed_pct_per_s": dist([c["speed_zoom_pct_s"] for c in cam if c and "still" not in c["moves"]]),
                "pan_size_frac": dist([abs(c["pan_x"]) for c in cam if c and abs(c["pan_x"]) > 0.03], 3)},
     "pops": {"count": len(pops), "per_min": round(len(pops) / dur * 60, 1), "kinds": dict(pc),
              "entrance_frames": dist([p["frames"] for p in pops], 1),
              "entrance_frames_by_kind": {k: dist([p["frames"] for p in pops if p["what"] == k], 1) for k in pc},
              "pct_with_motion_blur": round(float(np.mean([p["blur_ratio"] < 0.6 for p in pops] or [0])) * 100, 1),
              "screen_place": dict(Counter(("left" if (p["box"][0] + p["box"][2]) / 2 < .38 else "right" if (p["box"][0] + p["box"][2]) / 2 > .62 else "center") + "-" + ("top" if (p["box"][1] + p["box"][3]) / 2 < .38 else "bottom" if (p["box"][1] + p["box"][3]) / 2 > .62 else "mid") for p in pops if p["box"][0] >= 0 and p["what"] == "object")),
              "pops_per_shot": dist([sum(a <= p["start"] < b for p in pops) for a, b in shots], 2),
              "first_pop_after_shot_start_s": dist([min([(p["start"] - a) / fps for p in pops if a <= p["start"] < b] or [np.nan]) for a, b in shots if any(a <= p["start"] < b for p in pops)])},
     "text": text, "flashes": {"count": len(flash), "per_min": round(len(flash) / dur * 60, 2)},
     "rack_focus": {"count": len(focus), "per_min": round(len(focus) / dur * 60, 2), "kinds": dict(Counter(k for _, k in focus))},
     "rhythm": rhythm, "audio": aud, "by_min": by_min,
     "look": {"luma": round(float(luma.mean()), 1), "sat": round(float(sat.mean()), 1)}}
json.dump(S, open(os.path.join(out, "summary.json"), "w"), indent=1)

# ---------------- opening timeline (first 60 s, every event, frame exact) ----------------
ev = [(c["start"], f"CUT {c['kind']} ({c['frames']}f)") for c in cuts] + [(p["start"], f"POP {p['what']} {p['frames']}f area {p['area']} box {p['box']}") for p in pops] + \
     [(a, f"ORANGE TEXT on {(b - a) / fps:.1f}s") for a, b in otext] + [(a, f"WHITE LABEL on {(b - a) / fps:.1f}s") for a, b in wtext] + [(k, "FLASH") for k in flash] + [(k, f"RACK FOCUS {d}") for k, d in focus]
ev.sort()
with open(os.path.join(out, "opening_timeline.txt"), "w") as f:
    for k, s in ev:
        if k / fps > 60: break
        sh = int(np.searchsorted([a for a, b in shots], k, side="right") - 1)
        cm = cam[sh] if 0 <= sh < len(cam) and cam[sh] else {}
        f.write(f"{ts(k / fps)}  f{k:<5} {s}   [shot cam: {'+'.join(cm.get('moves', []))} z{cm.get('zoom', '')}]\n")
with open(os.path.join(out, "events.csv"), "w") as f:
    f.write("frame,t,event\n")
    for k, s in ev: f.write(f"{k},{k / fps:.3f},{s.replace(',', ';')}\n")

# ---------------- review strips: every frame of sample transitions / pops / text entrances ----------------
cap = cv2.VideoCapture(src)
def strip(fr0, n, label):
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, fr0)); ims = []
    for k in range(n):
        ok, f = cap.read()
        if not ok: break
        im = cv2.resize(f, (192, int(192 * f.shape[0] / f.shape[1]))); cv2.putText(im, f"{k - 2:+d}", (3, 12), 0, 0.4, (0, 255, 255), 1); ims.append(im)
    row = np.hstack(ims + [np.zeros_like(ims[0])] * (n - len(ims))) if ims else None
    if row is not None: cv2.putText(row, label, (40, 12), 0, 0.4, (0, 255, 255), 1)
    return row
def sheet(items, name, n=10):
    rows = [r for r in (strip(a - 2, n, lab) for a, lab in items) if r is not None]
    if rows: cv2.imwrite(os.path.join(out, name), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 78])
rng = np.random.default_rng(1)
def pick(lst, k): return [lst[i] for i in sorted(rng.choice(len(lst), min(k, len(lst)), replace=False))] if lst else []
nh = [c for c in cuts if c["kind"] != "hard"]
sheet([(c["start"], f"{ts(c['t'])} {c['kind']} {c['frames']}f") for c in pick(nh, 10)], "strip_transitions.jpg", 12)
sheet([(p["start"], f"{ts(p['start'] / fps)} slide {p['frames']}f") for p in pick([p for p in pops if p["what"] == "full_frame_slide"], 6)], "strip_slides.jpg", 12)
sheet([(c["start"], f"{ts(c['t'])} hard") for c in pick([c for c in cuts if c["kind"] == "hard"], 6)], "strip_hardcuts.jpg", 8)
# opening: first 24 s, one frame every 6 (5 per second), 10 per row
cap.set(cv2.CAP_PROP_POS_FRAMES, 0); ims = []
for k in range(int(fps * 24)):
    ok, f = cap.read()
    if not ok: break
    if k % 6 == 0:
        im = cv2.resize(f, (192, int(192 * f.shape[0] / f.shape[1]))); cv2.putText(im, f"{k / fps:.1f}s", (3, 12), 0, 0.4, (0, 255, 255), 1); ims.append(im)
while len(ims) % 10: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(os.path.join(out, "strip_opening.jpg"), np.vstack([np.hstack(ims[r:r + 10]) for r in range(0, len(ims), 10)]), [cv2.IMWRITE_JPEG_QUALITY, 75])
sheet([(p["start"], f"{ts(p['start'] / fps)} {p['what']} {p['frames']}f") for p in pick([p for p in pops if p["what"] == "object"], 8)], "strip_pops.jpg", 12)
sheet([(a, f"{ts(a / fps)} orange text") for a, b in pick(otext, 6)] + [(a, f"{ts(a / fps)} white label") for a, b in pick(wtext, 4)], "strip_text.jpg", 12)
print(json.dumps({k: S[k] for k in ["minutes", "cuts", "shot_s", "pops", "rhythm"]}, indent=0)[:1500])
