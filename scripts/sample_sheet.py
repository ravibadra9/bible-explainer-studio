"""One overview contact sheet: 48 shot frames spread evenly over the whole video (8 x 6 grid).
usage: python sample_sheet.py <outdir>   (needs analysis.json + shot_*.jpg from analyze_video.py) -> overview.jpg"""
import sys, os, json, glob, cv2, numpy as np
out = sys.argv[1]
cuts = json.load(open(os.path.join(out, "analysis.json")))["cuts"]
shots = sorted(glob.glob(os.path.join(out, "shot_*.jpg")))
pick = np.linspace(0, len(shots) - 1, 48).round().astype(int)
ims = []
for k in pick:
    im = cv2.resize(cv2.imread(shots[k]), (320, 180)); t = cuts[k] if k < len(cuts) else 0
    cv2.putText(im, f"{k+1} {int(t//60)}:{int(t%60):02d}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1); ims.append(im)
rows = [np.hstack(ims[r:r + 6]) for r in range(0, 48, 6)]
cv2.imwrite(os.path.join(out, "overview.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
print("overview.jpg from", len(shots), "shots")
