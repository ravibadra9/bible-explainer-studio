"""Watermark logo (position, size, opacity, time on screen) and background-music changes (local, free).
usage: python logo_music.py <video> <outdir>   needs outdir/audio16k.wav + transcript.json
writes outdir/logo_music.json and outdir/logo_crop.png"""
import sys, os, json, wave, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
res = {}
# ---------------- logo ----------------
cap = cv2.VideoCapture(src)
n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); FW = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); FH = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
idx = np.linspace(n * 0.02, n * 0.98, 360).astype(int)
frames = []
for k in idx:
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(k)); ok, f = cap.read()
    if ok: frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32))
F = np.array(frames)
hp = F - np.array([cv2.GaussianBlur(f, (0, 0), 6) for f in F])
mhp = hp.mean(0)
# look only near the four corners (25 % x 22 %)
cw, ch = int(FW * 0.25), int(FH * 0.22)
corners = {"top_left": (0, 0), "top_right": (FW - cw, 0), "bottom_left": (0, FH - ch), "bottom_right": (FW - cw, FH - ch)}
best = None
for name, (x0, y0) in corners.items():
    r = np.abs(mhp[y0:y0 + ch, x0:x0 + cw]); score = float(np.percentile(r, 99))
    if best is None or score > best[1]: best = (name, score, x0, y0)
name, score, x0, y0 = best
reg = mhp[y0:y0 + ch, x0:x0 + cw]
thr = max(2.0, np.percentile(np.abs(reg), 97) * 0.35)
mask = (np.abs(reg) > thr).astype(np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
nlab, lab, st, _ = cv2.connectedComponentsWithStats(mask)
if nlab > 1 and score > 3:
    big = 1 + np.argmax(st[1:, 4]); keep = np.zeros_like(mask)
    # keep components close to the biggest one (logo = icon + words)
    bx, by, bw, bh = st[big, :4]
    for k in range(1, nlab):
        x, y, w, h, a = st[k]
        if a >= 15 and x < bx + bw + 120 and x + w > bx - 120 and y < by + bh + 60 and y + h > by - 60: keep[lab == k] = 1
    ys, xs = np.nonzero(keep)
    lx0, lx1, ly0, ly1 = xs.min() + x0, xs.max() + x0, ys.min() + y0, ys.max() + y0
    # presence per frame: correlation of the frame's high-pass with the mean template
    tmpl = mhp[ly0:ly1 + 1, lx0:lx1 + 1]; tm = tmpl - tmpl.mean()
    cors = []
    for h_ in hp:
        p = h_[ly0:ly1 + 1, lx0:lx1 + 1]; p = p - p.mean()
        cors.append(float((p * tm).sum() / (np.sqrt((p * p).sum() * (tm * tm).sum()) + 1e-6)))
    cors = np.array(cors); present = cors > 0.35
    # opacity: bright logo pixels vs the frame with the logo painted out
    core = (keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1] > 0)
    core_bright = core & (tmpl > 0)
    m8 = np.zeros((FH, FW), np.uint8); m8[ly0:ly1 + 1, lx0:lx1 + 1][core] = 255
    m8 = cv2.dilate(m8, np.ones((5, 5), np.uint8))
    alphas = []
    for f, pr in zip(F, present):
        if not pr: continue
        x_0, y_0, x_1, y_1 = max(0, lx0 - 30), max(0, ly0 - 30), min(FW, lx1 + 31), min(FH, ly1 + 31)
        sub = np.clip(f[y_0:y_1, x_0:x_1], 0, 255).astype(np.uint8); sm = m8[y_0:y_1, x_0:x_1]
        bg = cv2.inpaint(sub, sm, 5, cv2.INPAINT_TELEA).astype(np.float32)
        pp = sub.astype(np.float32)[ly0 - y_0:ly1 - y_0 + 1, lx0 - x_0:lx1 - x_0 + 1]; bb = bg[ly0 - y_0:ly1 - y_0 + 1, lx0 - x_0:lx1 - x_0 + 1]
        sel = core_bright & (255 - bb > 50)
        if sel.sum() > 20: alphas.append(float(np.median((pp[sel] - bb[sel]) / (255 - bb[sel]))))
    res["logo"] = {"corner": name, "x_frac": [round(lx0 / FW, 3), round(lx1 / FW, 3)], "y_frac": [round(ly0 / FH, 3), round(ly1 / FH, 3)],
                   "width_frac": round((lx1 - lx0) / FW, 3), "height_frac": round((ly1 - ly0) / FH, 3),
                   "margin_right_frac": round((FW - lx1) / FW, 3), "margin_top_frac": round(ly0 / FH, 3),
                   "opacity_est": round(float(np.median(alphas)), 2) if alphas else None, "opacity_p10_p90": [round(float(np.percentile(alphas, 10)), 2), round(float(np.percentile(alphas, 90)), 2)] if alphas else None,
                   "on_screen_pct": round(float(present.mean() * 100)),
                   "first_seen_pct_of_video": round(float(np.argmax(present) / len(present) * 100)) if present.any() else None}
    crop = F[present].mean(0)[max(0, ly0 - 20):ly1 + 21, max(0, lx0 - 20):lx1 + 21] if present.any() else reg
    cv2.imwrite(os.path.join(out, "logo_crop.png"), cv2.resize(np.clip(crop, 0, 255).astype(np.uint8), None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
else:
    res["logo"] = None

# ---------------- music changes ----------------
T = json.load(open(os.path.join(out, "transcript.json"), encoding="utf-8"))
Wd = [(w.strip(), a, b) for s in T for w, a, b in s["words"] if w.strip()]
with wave.open(os.path.join(out, "audio16k.wav")) as f:
    x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; sr = f.getframerate()
edges = np.geomspace(60, 7000, 25)
def feat(a, b):
    seg = x[int(a * sr):int(b * sr)]
    if len(seg) < 1024: return None
    fr = np.lib.stride_tricks.sliding_window_view(seg, 1024)[::256] * np.hanning(1024)
    S = (np.abs(np.fft.rfft(fr, axis=1)) ** 2).mean(0); fq = np.fft.rfftfreq(1024, 1 / sr)
    bands = np.array([S[(fq >= lo) & (fq < hi)].sum() for lo, hi in zip(edges[:-1], edges[1:])])
    db = 10 * np.log10(bands + 1e-10); return db
P = []  # (time, loudness, shape)
for k in range(len(Wd) - 1):
    g0, g1 = Wd[k][2], Wd[k + 1][1]
    if g1 - g0 > 0.32:
        a, b = g0 + 0.08, g1 - 0.08; fdb = feat(a, b)
        if fdb is not None: P.append(((a + b) / 2, float(10 * np.log10(np.mean(x[int(a * sr):int(b * sr)] ** 2) + 1e-10)), fdb - fdb.mean()))
times = np.array([p[0] for p in P]); loud = np.array([p[1] for p in P]); shp = np.array([p[2] for p in P])
nov = np.zeros(len(P)); Wn = 25.0
for k, t in enumerate(times):
    L = (times >= t - Wn) & (times < t); R = (times >= t) & (times < t + Wn)
    if L.sum() >= 4 and R.sum() >= 4:
        nov[k] = np.linalg.norm(shp[L].mean(0) - shp[R].mean(0)) / np.sqrt(shp.shape[1]) + abs(np.median(loud[L]) - np.median(loud[R])) / 6
base = np.median(nov[nov > 0]); mad = np.median(np.abs(nov[nov > 0] - base)) + 1e-6
thr = base + 4 * mad
chg = []
for k in np.argsort(-nov):
    if nov[k] < thr: break
    if all(abs(times[k] - c) > 40 for c in chg): chg.append(float(times[k]))
chg.sort()
soft = []
for k in np.argsort(-nov):
    if nov[k] < base + 2.5 * mad: break
    if all(abs(times[k] - c) > 40 for c in soft): soft.append(float(times[k]))
res["music_soft_changes"] = {"count": len(soft), "per_10min": round(len(soft) / (len(x) / sr) * 600, 1),
                             "times": [f"{int(c // 60)}:{int(c % 60):02d}" for c in sorted(soft)]}
def words_near(t):
    return " ".join(w for w, a, b in Wd if t - 4 < a < t + 6)
dur = len(x) / sr
quiet = loud < -52
res["music"] = {"pauses_used": len(P), "change_points": len(chg), "changes_per_10min": round(len(chg) / dur * 600, 1),
                "segment_len_s": {"median": round(float(np.median(np.diff([0] + chg + [dur]))), 1), "min": round(float(np.min(np.diff([0] + chg + [dur]))), 1), "max": round(float(np.max(np.diff([0] + chg + [dur]))), 1)},
                "pauses_with_no_music_pct": round(float(quiet.mean() * 100)),
                "changes": [{"t": f"{int(c // 60)}:{int(c % 60):02d}", "words": words_near(c)[:140]} for c in chg]}
json.dump(res, open(os.path.join(out, "logo_music.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
