"""Every-shot contact sheets: each shot = 2 frames (25 % and 85 % into the shot), 5 shots per row, 10 rows per sheet.
usage: python shot_sheets.py <video> <outdir> [every_nth_shot]   (needs outdir/summary-derived cuts via events.csv)"""
import sys, os, csv, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
nth = int(sys.argv[3]) if len(sys.argv) > 3 else 1
cap = cv2.VideoCapture(src); fps = cap.get(5); N = int(cap.get(7))
cuts = [0]
for r in csv.DictReader(open(os.path.join(out, "events.csv"))):
    if r["event"].startswith("CUT"): cuts.append(int(r["frame"]))
cuts = sorted(set(cuts)) + [N]
shots = [(a, b) for a, b in zip(cuts, cuts[1:]) if b - a >= 4][::nth]
TW = 192; TH = int(TW * cap.get(4) / cap.get(3))
def grab(fr):
    cap.set(1, fr); ok, f = cap.read()
    return cv2.resize(f, (TW, TH)) if ok else np.zeros((TH, TW, 3), np.uint8)
cells = []
for k, (a, b) in enumerate(shots):
    L = b - a
    i1, i2 = grab(a + int(L * 0.25)), grab(a + int(L * 0.85))
    t = a / fps
    cv2.putText(i1, f"{int(t // 60)}:{int(t % 60):02d} {L / fps:.1f}s", (3, 12), 0, 0.38, (0, 255, 255), 1)
    pair = np.hstack([i1, i2]); pair[:, TW - 1:TW + 1] = (0, 200, 255)
    cells.append(pair)
os.makedirs(os.path.join(out, "shots"), exist_ok=True)
per = 50
for s in range(0, len(cells), per):
    g = cells[s:s + per]
    while len(g) % 5: g.append(np.zeros_like(cells[0]))
    rows = [np.hstack(g[r:r + 5]) for r in range(0, len(g), 5)]
    cv2.imwrite(os.path.join(out, "shots", f"shots_{s // per + 1:02d}.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 72])
print(len(shots), "shots ->", (len(cells) + per - 1) // per, "sheets")
