"""Measure a reference video: cuts, shot lengths, motion inside shots, brightness/saturation/colour, and save
one middle frame per shot plus a contact sheet. usage: python analyze_video.py <video> <outdir>"""
import sys, os, json, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
STEP = max(1, round(fps / 12))          # sample at ~12 fps
prev_h = prev_g = None; t_list = []; diffs = []; motion = []; luma = []; sat = []; hue = []; edges = []
frames_small = {}
i = 0
while True:
    ok = cap.grab()
    if not ok: break
    if i % STEP == 0:
        ok, f = cap.retrieve()
        if not ok: break
        s = cv2.resize(f, (320, 180))
        hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
        h = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256]); cv2.normalize(h, h)
        g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
        t = i / fps
        if prev_h is not None:
            diffs.append(cv2.compareHist(prev_h, h, cv2.HISTCMP_BHATTACHARYYA))
            motion.append(float(np.mean(np.abs(g.astype(int) - prev_g.astype(int)))))
        else:
            diffs.append(0); motion.append(0)
        t_list.append(t); luma.append(float(g.mean())); sat.append(float(hsv[..., 1].mean())); hue.append(float(np.median(hsv[..., 0])))
        edges.append(float((cv2.Canny(g, 80, 160) > 0).mean()))
        if len(t_list) % 6 == 0: frames_small[len(t_list) - 1] = s
        prev_h, prev_g = h, g
    i += 1
diffs = np.array(diffs); motion = np.array(motion); T = np.array(t_list)
# a cut: a histogram jump well above the local level
cuts = [0.0]
for k in range(1, len(diffs)):
    lo, hi = max(0, k - 12), min(len(diffs), k + 12)
    local = np.median(diffs[lo:hi])
    if diffs[k] > max(0.28, local * 3) and T[k] - cuts[-1] > 0.25: cuts.append(float(T[k]))
dur = T[-1]
shots = np.diff(cuts + [dur])
# motion inside shots: ignore samples right at cuts
inside = [m for k, m in enumerate(motion) if not any(abs(T[k] - c) < 0.2 for c in cuts)]
res = {
    "fps": fps, "duration_s": round(dur, 1), "cuts": len(cuts) - 1, "cuts_per_min": round((len(cuts) - 1) / dur * 60, 1),
    "shot_mean_s": round(float(shots.mean()), 2), "shot_median_s": round(float(np.median(shots)), 2),
    "shot_p10_p90_s": [round(float(np.percentile(shots, 10)), 2), round(float(np.percentile(shots, 90)), 2)],
    "shot_max_s": round(float(shots.max()), 1),
    "motion_inside_median": round(float(np.median(inside)), 2), "still_fraction": round(float(np.mean(np.array(inside) < 0.6)), 2),
    "luma_mean": round(float(np.mean(luma)), 1), "sat_mean": round(float(np.mean(sat)), 1), "edge_density": round(float(np.mean(edges)) * 100, 1),
}
# per 2-minute block: pacing over the video
blocks = []
for b0 in range(0, int(dur), 120):
    c = [x for x in cuts if b0 <= x < b0 + 120]
    blocks.append({"from_min": b0 // 60, "cuts_per_min": round(len(c) / min(120, dur - b0) * 60, 1),
                   "luma": round(float(np.mean([l for t, l in zip(T, luma) if b0 <= t < b0 + 120])), 1)})
res["by_2min"] = blocks
json.dump({"summary": res, "cuts": cuts}, open(os.path.join(out, "analysis.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
# one frame per shot (middle), for review sheets
cap = cv2.VideoCapture(src)
mids = [(a + b) / 2 for a, b in zip(cuts, cuts[1:] + [dur])]
ims = []
for k, m in enumerate(mids):
    cap.set(cv2.CAP_PROP_POS_MSEC, m * 1000); ok, f = cap.read()
    if not ok: continue
    im = cv2.resize(f, (320, 180)); cv2.putText(im, f"{k+1} {int(m//60)}:{int(m%60):02d}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1); ims.append(im)
    cv2.imwrite(os.path.join(out, f"shot_{k+1:04d}.jpg"), f)
for s in range(0, len(ims), 48):
    grid = ims[s:s + 48]
    while len(grid) % 6: grid.append(np.zeros_like(ims[0]))
    rows = [np.hstack(grid[r:r + 6]) for r in range(0, len(grid), 6)]
    cv2.imwrite(os.path.join(out, f"sheet_{s // 48 + 1:02d}.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
print("sheets:", (len(ims) + 47) // 48, "shot frames:", len(ims))
