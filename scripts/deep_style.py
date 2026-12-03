"""Deep editing-style measures for one reference video (local, free).
usage: python deep_style.py <video> <outdir>
needs outdir/analysis.json (analyze_video.py) and outdir/audio16k.wav (transcribe.py).
Writes outdir/deep.json plus review images: text_gallery.jpg, label_gallery.jpg, transitions.jpg

Measures
- camera motion per shot (zoom/pan from ORB + RANSAC at 4 fps) and leftover local animation
- orange keyword titles: count, on-screen time, in/out animation time and type (pop/scale, wipe, slide, fade),
  position and size, colour
- white-on-black label boxes: count, on-screen time, position
- transitions at every cut: hard / dissolve / slide / blur / other, and length
- sound hits lined up with cuts and text pops (event-triggered averages of high and low band energy)
- frame palette (k-means)"""
import sys, os, json, wave, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
A = json.load(open(os.path.join(out, "analysis.json")))
cuts = A["cuts"]; cut_arr = np.array(cuts)
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
TXT_STEP = max(1, round(fps / 24)); MOT_STEP = max(1, round(fps / 4)); PAL_STEP = int(fps * 5)
W, H = 320, 180
orb = cv2.ORB_create(600)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

def shot_of(t): return int(np.searchsorted(cut_arr, t, side="right") - 1)

def orange_text(hsv):
    """vivid orange pixels that sit close to dark outline pixels = keyword title letters"""
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    org = ((h >= 6) & (h <= 24) & (s >= 170) & (v >= 190)).astype(np.uint8)
    dark = (v < 70).astype(np.uint8)
    near = cv2.dilate(dark, np.ones((7, 7), np.uint8))
    m = org & near
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m)
    for k in range(1, n):
        if st[k, 4] >= 12: keep[lab == k] = 1
    return keep

def label_boxes(hsv):
    """near-black rectangles (aspect > 1.8) holding white text"""
    v, s = hsv[..., 2], hsv[..., 1]
    blk = (v < 45).astype(np.uint8)
    blk = cv2.morphologyEx(blk, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    filled = cv2.morphologyEx(blk, cv2.MORPH_CLOSE, np.ones((5, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(filled, 8)
    boxes = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if not (6 <= h <= 40 and w >= 1.8 * h and w <= 300): continue
        if a / (w * h) < 0.8: continue
        roi_v, roi_s = v[y:y + h, x:x + w], s[y:y + h, x:x + w]
        white = ((roi_v > 215) & (roi_s < 50)).mean()
        if 0.08 <= white <= 0.55: boxes.append((x, y, w, h))
    return boxes

def bbox(m):
    ys, xs = np.nonzero(m)
    if len(xs) == 0: return None
    return [int(np.percentile(xs, 2)), int(np.percentile(ys, 2)), int(np.percentile(xs, 98)), int(np.percentile(ys, 98))]

# windows around cuts for transitions (full fps, small frames)
win = 0.6
trans_frames = {k: [] for k in range(1, len(cuts))}
txt_t, txt_n, txt_bb, txt_col, lab_t, lab_n, lab_bb, sharp = [], [], [], [], [], [], [], []
mot = []  # (t, shot, log_scale, tx, ty, residual)
prev_g = prev_kp = prev_des = None; prev_shot = -1
pal_px = []
small_keep = {}  # frame index -> bgr small, kept only for gallery candidates (filled later by re-seek)
ci = 1
i = 0
while True:
    if not cap.grab(): break
    t = i / fps
    while ci < len(cuts) and t > cuts[ci] + win: ci += 1
    need_tr = ci < len(cuts) and abs(t - cuts[ci]) <= win
    need_txt = i % TXT_STEP == 0; need_mot = i % MOT_STEP == 0; need_pal = i % PAL_STEP == 0
    if need_tr or need_txt or need_mot or need_pal:
        ok, f = cap.retrieve()
        if not ok: break
        s = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
        if need_tr: trans_frames[ci].append((t, cv2.resize(s, (160, 90), interpolation=cv2.INTER_AREA)))
        g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
        if need_txt:
            hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
            m = orange_text(hsv)
            txt_t.append(t); txt_n.append(int(m.sum())); txt_bb.append(bbox(m))
            txt_col.append(s[m > 0].mean(0).tolist() if m.sum() > 50 else None)
            if i % (TXT_STEP * 2) == 0:
                b = label_boxes(hsv); lab_t.append(t); lab_n.append(len(b)); lab_bb.append(b)
            sharp.append(float(cv2.Laplacian(g, cv2.CV_64F).var()))
        if need_mot:
            sh = shot_of(t)
            kp, des = orb.detectAndCompute(g, None)
            if prev_g is not None and sh == prev_shot and des is not None and prev_des is not None and len(kp) > 20:
                ms = bf.match(prev_des, des)
                if len(ms) >= 15:
                    p0 = np.float32([prev_kp[m.queryIdx].pt for m in ms]); p1 = np.float32([kp[m.trainIdx].pt for m in ms])
                    M, inl = cv2.estimateAffinePartial2D(p0, p1, method=cv2.RANSAC, ransacReprojThreshold=2.0)
                    if M is not None and inl.sum() >= 12:
                        sc = float(np.sqrt(M[0, 0] ** 2 + M[1, 0] ** 2))
                        warped = cv2.warpAffine(prev_g, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
                        res = float(np.mean(np.abs(warped.astype(int) - g.astype(int))[8:-8, 8:-8] > 18))
                        mot.append((t, sh, float(np.log(sc)), float(M[0, 2]), float(M[1, 2]), res))
            prev_g, prev_kp, prev_des, prev_shot = g, kp, des, sh
        if need_pal: pal_px.append(cv2.resize(s, (32, 18)).reshape(-1, 3))
    i += 1
dur = i / fps
res = {"duration_s": round(dur, 1)}

# ---------- camera motion per shot ----------
mot = np.array(mot) if mot else np.zeros((0, 6))
dt = MOT_STEP / fps
shots = []
for sh in range(len(cuts)):
    r = mot[mot[:, 1] == sh] if len(mot) else mot
    if len(r) < 3: continue
    d = len(r) * dt
    zoom = float(np.exp(r[:, 2].sum()))  # total scale change over shot
    pan = float(np.hypot(r[:, 3].sum(), r[:, 4].sum()) / W)  # fraction of frame width
    zr = np.log(zoom) / d; pr = pan / d
    kind = "push_in" if zr > 0.006 else "pull_out" if zr < -0.006 else ("pan" if pr > 0.008 else "static_cam")
    shots.append({"shot": sh, "dur": round(d, 1), "zoom_total": round(zoom, 3), "zoom_pct_per_s": round(zr * 100, 2),
                  "pan_pct_per_s": round(pr * 100, 2), "kind": kind, "local_anim": round(float(r[:, 5].mean()), 3)})
kinds = [s["kind"] for s in shots]
pi = [s for s in shots if s["kind"] == "push_in"]
res["camera"] = {
    "shots_measured": len(shots),
    "share": {k: round(kinds.count(k) / max(1, len(kinds)) * 100) for k in ["push_in", "pull_out", "pan", "static_cam"]},
    "push_in_rate_pct_per_s_median": round(float(np.median([s["zoom_pct_per_s"] for s in pi])), 2) if pi else None,
    "push_in_total_median": round(float(np.median([s["zoom_total"] for s in pi])), 3) if pi else None,
    "pan_rate_pct_width_per_s_median": round(float(np.median([s["pan_pct_per_s"] for s in shots if s["kind"] == "pan"] or [0])), 2),
    "local_anim_median": round(float(np.median([s["local_anim"] for s in shots])), 3),
    "local_anim_static_cam_shots": round(float(np.median([s["local_anim"] for s in shots if s["kind"] == "static_cam"] or [0])), 3),
}

# ---------- text events ----------
def events(ts, vals, lo, hi, min_hold=0.3):
    ts = np.array(ts); v = np.array(vals, float); ev = []; k = 0
    on = False; start = None
    for j in range(len(v)):
        if not on and v[j] >= hi:
            b = j
            while b > 0 and v[b - 1] > lo and ts[j] - ts[b - 1] < 1.5: b -= 1
            on, start = True, b
        elif on and v[j] < lo:
            if ts[j] - ts[start] >= min_hold: ev.append((start, j))
            on = False
    return ev

tt = np.array(txt_t); tn = np.array(txt_n, float)
tev = events(tt, tn, 40, 220)
T_events = []
for a, b in tev:
    seg = tn[a:b]; plateau = np.median(seg[len(seg) // 4: 3 * len(seg) // 4 + 1]) if len(seg) > 3 else seg.max()
    j90 = a + int(np.argmax(seg >= 0.9 * plateau)); j10 = a + int(np.argmax(seg >= 0.1 * plateau))
    rise = tt[j90] - tt[j10]
    k_end = b - 1; jf = k_end
    while jf > a and tn[jf] < 0.9 * plateau: jf -= 1
    fall = tt[b] - tt[jf] if b < len(tt) else 0
    bb_p = txt_bb[min(j90 + 2, b - 1)]; bb_0 = txt_bb[j10]
    kind = "fade"
    if bb_p and bb_0:
        hp, wp = bb_p[3] - bb_p[1] + 1, bb_p[2] - bb_p[0] + 1; h0, w0 = bb_0[3] - bb_0[1] + 1, bb_0[2] - bb_0[0] + 1
        cx0, cy0 = (bb_0[0] + bb_0[2]) / 2, (bb_0[1] + bb_0[3]) / 2; cxp, cyp = (bb_p[0] + bb_p[2]) / 2, (bb_p[1] + bb_p[3]) / 2
        if rise <= 0.05: kind = "instant"
        elif h0 < 0.7 * hp and w0 < 0.7 * wp: kind = "scale_pop"
        elif w0 < 0.6 * wp and h0 >= 0.75 * hp: kind = "wipe_or_type"
        elif abs(cx0 - cxp) > 0.08 * W or abs(cy0 - cyp) > 0.08 * H: kind = "slide_" + ("x" if abs(cx0 - cxp) > abs(cy0 - cyp) else "y")
    cols = [c for c in txt_col[a:b] if c]
    T_events.append({"t": round(float(tt[a]), 2), "hold_s": round(float(tt[b - 1] - tt[a]), 2), "in_s": round(float(rise), 2),
                     "out_s": round(float(fall), 2), "kind": kind, "bbox": bb_p,
                     "bgr": [round(x) for x in np.mean(cols, 0)] if cols else None})
def dist(x): x = np.array(x, float); return {"median": round(float(np.median(x)), 2), "p10": round(float(np.percentile(x, 10)), 2), "p90": round(float(np.percentile(x, 90)), 2)} if len(x) else None
kinds_t = [e["kind"] for e in T_events]
bbs = [e["bbox"] for e in T_events if e["bbox"]]
res["keyword_titles"] = {
    "count": len(T_events), "per_min": round(len(T_events) / dur * 60, 2),
    "hold_s": dist([e["hold_s"] for e in T_events]), "in_s": dist([e["in_s"] for e in T_events]), "out_s": dist([e["out_s"] for e in T_events]),
    "in_kind_share": {k: round(kinds_t.count(k) / max(1, len(kinds_t)) * 100) for k in sorted(set(kinds_t))},
    "centre_x_frac": dist([(b[0] + b[2]) / 2 / W for b in bbs]), "centre_y_frac": dist([(b[1] + b[3]) / 2 / H for b in bbs]),
    "block_height_frac": dist([(b[3] - b[1] + 1) / H for b in bbs]), "block_width_frac": dist([(b[2] - b[0] + 1) / W for b in bbs]),
    "screen_time_pct": round(float((tn >= 220).mean() * 100), 1),
    "colour_hex_median": "#%02x%02x%02x" % tuple(int(x) for x in np.median([e["bgr"] for e in T_events if e["bgr"]], 0)[::-1]) if T_events else None,
}
# offsets of text pops relative to the shot start
offs = []
for e in T_events:
    sh = shot_of(e["t"]); offs.append(e["t"] - cuts[sh])
res["keyword_titles"]["delay_after_cut_s"] = dist(offs)
res["keyword_titles"]["share_starting_within_0p3s_of_cut"] = round(float(np.mean(np.array(offs) < 0.3) * 100)) if offs else None

lt = np.array(lab_t); ln = np.array(lab_n, float)
lev = events(lt, ln, 0.5, 1, 0.4)
L_events = [{"t": round(float(lt[a]), 2), "hold_s": round(float(lt[b - 1] - lt[a]), 2), "boxes": lab_bb[min(a + 2, b - 1)]} for a, b in lev]
lb = [bx for e in L_events for bx in e["boxes"][:1]]
res["label_boxes"] = {"count": len(L_events), "per_min": round(len(L_events) / dur * 60, 2), "hold_s": dist([e["hold_s"] for e in L_events]),
                      "centre_y_frac": dist([(b[1] + b[3] / 2) / H for b in lb]), "height_frac": dist([b[3] / H for b in lb])}

# rack focus: sharpness drop inside a shot
sh_arr = np.array(sharp); focus = 0
for k in range(len(cuts)):
    a, b = cuts[k], cuts[k + 1] if k + 1 < len(cuts) else dur
    seg = sh_arr[(tt > a + 0.3) & (tt < b - 0.3)]
    if len(seg) > 12:
        base = np.median(seg[:6])
        if base > 0 and seg[6:].min() < 0.45 * base: focus += 1
res["rack_focus_or_blur_shots_pct"] = round(focus / max(1, len(cuts)) * 100, 1)

# ---------- transitions ----------
T = []
for k, fr in trans_frames.items():
    if len(fr) < 6: continue
    ims = np.array([f.astype(np.float32) for _, f in fr]); ts = np.array([t for t, _ in fr])
    d = np.abs(np.diff(ims, axis=0)).mean(axis=(1, 2, 3))
    if d.max() < 2: continue
    jmax = int(np.argmax(d)); conc = d.max() / d.sum()
    act = d > 0.25 * d.max(); a = b = jmax
    while a > 0 and act[a - 1]: a -= 1
    while b < len(d) - 1 and act[b + 1]: b += 1
    length = ts[b + 1] - ts[a]
    kind = "hard_cut"
    if conc < 0.5 and b - a >= 2:
        A0, B0 = ims[a], ims[b + 1]; mid = ims[(a + b + 1) // 2]
        diff = (B0 - A0).reshape(-1); den = float(diff @ diff) + 1e-6
        alpha = float(((mid - A0).reshape(-1) @ diff) / den)
        resid = np.abs(mid - (A0 + np.clip(alpha, 0, 1) * (B0 - A0))).mean() / (np.abs(B0 - A0).mean() + 1e-6)
        g = [cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) for x in ims[a:b + 2]]
        shifts = [cv2.phaseCorrelate(g[j], g[j + 1]) for j in range(len(g) - 1)]
        big = [s for (s, r) in shifts if r > 0.15 and np.hypot(*s) > 2.5]
        lv = [cv2.Laplacian(x, cv2.CV_32F).var() for x in g]
        if len(big) >= max(2, (len(shifts)) // 2):
            sx = np.mean([s[0] for s in big]); sy = np.mean([s[1] for s in big])
            kind = "slide_" + ({True: "left" if sx < 0 else "right", False: "up" if sy < 0 else "down"}[abs(sx) > abs(sy)])
        elif min(lv[1:-1] or [1e9]) < 0.5 * min(lv[0], lv[-1]): kind = "blur"
        elif resid < 0.45: kind = "dissolve"
        else: kind = "other"
    T.append({"cut": k, "t": round(cuts[k], 2), "kind": kind, "len_s": round(float(length), 2)})
tk = [x["kind"] for x in T]
res["transitions"] = {"measured": len(T), "share": {k: round(tk.count(k) / max(1, len(tk)) * 100) for k in sorted(set(tk))},
                      "soft_len_s": dist([x["len_s"] for x in T if x["kind"] != "hard_cut"])}

# ---------- sound hits around events ----------
with wave.open(os.path.join(out, "audio16k.wav")) as f:
    x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; sr = f.getframerate()
hop, nfft = 160, 512
nfr = (len(x) - nfft) // hop
idx = np.arange(nfft)[None, :] + hop * np.arange(nfr)[:, None]
win_ = np.hanning(nfft).astype(np.float32)
hi_e = np.zeros(nfr, np.float32); lo_e = np.zeros(nfr, np.float32)
fq = np.fft.rfftfreq(nfft, 1 / sr); hb = (fq >= 3000) & (fq <= 7500); lb_ = (fq >= 30) & (fq <= 160)
for s0 in range(0, nfr, 20000):
    S = np.abs(np.fft.rfft(x[idx[s0:s0 + 20000]] * win_, axis=1)) ** 2
    hi_e[s0:s0 + 20000] = 10 * np.log10(S[:, hb].sum(1) + 1e-10); lo_e[s0:s0 + 20000] = 10 * np.log10(S[:, lb_].sum(1) + 1e-10)
fr_t = 0.01
def eta(times, e):
    W_ = int(1.0 / fr_t); rows = []
    for t in times:
        c = int(t / fr_t)
        if c - W_ < 0 or c + W_ >= len(e): continue
        seg = e[c - W_:c + W_ + 1]; rows.append(seg - np.median(seg))
    if not rows: return None
    m = np.mean(rows, 0); tax = np.arange(-W_, W_ + 1) * fr_t
    jp = int(np.argmax(m[W_ - 30:W_ + 31])) + W_ - 30
    hits = np.mean([r[W_ - 12:W_ + 13].max() > 6 for r in rows])
    return {"n": len(rows), "peak_db": round(float(m[jp]), 1), "peak_at_s": round(float(tax[jp]), 2),
            "pre_ramp_db": round(float(m[W_ - 40:W_ - 5].mean() - m[:W_ - 60].mean()), 1),
            "hit_rate_pct": round(float(hits) * 100)}
rng = np.random.default_rng(0)
rand_t = rng.uniform(2, dur - 2, 400)
cut_t = cuts[1:]
res["sound"] = {
    "high_band_at_cuts": eta(cut_t, hi_e), "low_band_at_cuts": eta(cut_t, lo_e),
    "high_band_at_text_pops": eta([e["t"] for e in T_events], hi_e), "low_band_at_text_pops": eta([e["t"] for e in T_events], lo_e),
    "high_band_at_labels": eta([e["t"] for e in L_events], hi_e),
    "high_band_random_baseline": eta(rand_t, hi_e), "low_band_random_baseline": eta(rand_t, lo_e),
}

# ---------- palette ----------
P = np.concatenate(pal_px).astype(np.float32)
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
_, labk, cen = cv2.kmeans(P, 10, None, crit, 3, cv2.KMEANS_PP_CENTERS)
cnt = np.bincount(labk.ravel(), minlength=10) / len(labk)
order = np.argsort(-cnt)
res["palette"] = [{"hex": "#%02x%02x%02x" % tuple(int(c) for c in cen[o][::-1]), "pct": round(float(cnt[o]) * 100, 1)} for o in order]

json.dump({"summary": res, "text_events": T_events, "label_events": L_events, "shots": shots, "transitions": T},
          open(os.path.join(out, "deep.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))

# ---------- review images ----------
cap = cv2.VideoCapture(src)
def grab(t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read(); return f if ok else None
def label(im, s): cv2.putText(im, s, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1); return im
# text gallery: 24 keyword titles evenly picked, each as a 4-frame strip of its entrance (0, 1/3, 2/3, full) + hold frame
def strip_rows(evs, n_rows, cols_t, name, size=(240, 135)):
    if not evs: return
    pick = [evs[j] for j in np.linspace(0, len(evs) - 1, min(n_rows, len(evs))).round().astype(int)]
    rows = []
    for e in pick:
        ims = []
        for k, dtt in enumerate(cols_t(e)):
            f = grab(e["t"] + dtt)
            im = cv2.resize(f, size) if f is not None else np.zeros((size[1], size[0], 3), np.uint8)
            ims.append(label(im, f"{int((e['t']+dtt)//60)}:{(e['t']+dtt)%60:05.2f}"))
        rows.append(np.hstack(ims))
    cv2.imwrite(os.path.join(out, name), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 78])
strip_rows(T_events, 12, lambda e: [-0.08, e["in_s"] * 0.33, e["in_s"] * 0.66, e["in_s"] + 0.05, min(e["hold_s"] * 0.6, 2.0), e["hold_s"] + e["out_s"] * 0.5], "text_gallery.jpg")
strip_rows(L_events, 6, lambda e: [-0.1, 0.08, 0.17, 0.3, 1.0, e["hold_s"] + 0.1], "label_gallery.jpg")
soft = [x for x in T if x["kind"] != "hard_cut"]
strip_rows(soft, 8, lambda e: [-0.4, -e["len_s"] * 0.25, 0, e["len_s"] * 0.25, e["len_s"] * 0.5, e["len_s"] + 0.1], "transitions.jpg")
print("review images written")
