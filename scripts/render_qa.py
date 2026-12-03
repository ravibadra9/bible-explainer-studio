"""Post-render scan of the finished video (local, free): finds what still slipped through.
usage: python render_qa.py <video.mp4> [out_dir]
- blank:   an empty board / empty glow (nothing drawn on a plain background) for ≥ 0.5 s
- black:   a black screen for ≥ 0.5 s after the start
(text and props at the frame edge are checked exactly before rendering by app/layout.py)
Writes <out_dir>/qa.json and qa_sheet.jpg (a frame of every problem). Calibrated 2026-12-04: empty board ≤ 0.003
content, any drawn element ≥ 0.05."""
import sys, os, json, cv2, numpy as np
src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(src)
cap = cv2.VideoCapture(src); fps = cap.get(5) or 30; N = int(cap.get(7)); step = 3
rows, k = [], 0
while True:
    ok = cap.grab()
    if not ok: break
    if k % step == 0:
        ok, f = cap.retrieve()
        s = cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY); hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
        content = float((cv2.absdiff(g, cv2.medianBlur(g, 21)) > 30).mean())
        org = (hsv[..., 0] >= 6) & (hsv[..., 0] <= 24) & (hsv[..., 1] >= 170) & (hsv[..., 2] >= 190)
        edge = int(org[:, :3].sum() + org[:, -3:].sum() + org[:3, :].sum() + org[-3:, :].sum())
        rows.append((k, content, float(g.mean()), edge))
    k += 1

def runs(cond, min_s):
    res, st = [], None
    for i, (fr, *_ ) in enumerate(rows):
        c = cond(rows[i])
        if c and st is None: st = fr
        if (not c or i == len(rows) - 1) and st is not None:
            end = fr if not c else fr + step
            if (end - st) / fps >= min_s: res.append((st, end))
            st = None
    return res

issues = []
for a, b in runs(lambda r: r[1] < 0.01 and r[2] > 25, 0.5):
    issues.append({"kind": "blank", "t": round(a / fps, 1), "len_s": round((b - a) / fps, 1), "frame": a + (b - a) // 2})
for a, b in runs(lambda r: r[2] < 10, 0.5):
    if a / fps > 0.5:
        issues.append({"kind": "black", "t": round(a / fps, 1), "len_s": round((b - a) / fps, 1), "frame": a + (b - a) // 2})
issues.sort(key=lambda i: i["t"])
summary = {"video": os.path.basename(src), "minutes": round(N / fps / 60, 2), "issues": len(issues),
           "by_kind": {k: sum(1 for i in issues if i["kind"] == k) for k in ("blank", "black")},
           "blank_seconds": round(sum(i["len_s"] for i in issues if i["kind"] == "blank"), 1)}
json.dump({"summary": summary, "issues": issues}, open(os.path.join(out, "qa.json"), "w"), indent=1)
print(json.dumps(summary))
for i in issues: print(f"{i['t']:7.1f}s  {i['kind']:9} {i['len_s']} s")
if issues:
    ims = []
    for i in issues[:24]:
        cap.set(1, i["frame"]); ok, f = cap.read()
        im = cv2.resize(f, (320, 180)); cv2.putText(im, f"{i['t']}s {i['kind']} {i['len_s']}s", (4, 14), 0, 0.42, (0, 0, 255), 1); ims.append(im)
    while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(os.path.join(out, "qa_sheet.jpg"), np.vstack([np.hstack(ims[r:r + 4]) for r in range(0, len(ims), 4)]))
