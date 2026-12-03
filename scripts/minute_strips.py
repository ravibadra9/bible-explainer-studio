"""One review image per minute: 60 frames (1 per second) in a 10 x 6 grid, each labelled with its time.
usage: python minute_strips.py <video> <outdir> [first_min] [last_min]"""
import sys, os, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
cap = cv2.VideoCapture(src)
dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
m0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0
m1 = int(sys.argv[4]) if len(sys.argv) > 4 else int(dur // 60)
for m in range(m0, m1 + 1):
    ims = []
    for s in range(60):
        t = m * 60 + s + 0.5
        if t >= dur:
            break
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, f = cap.read()
        if not ok:
            break
        im = cv2.resize(f, (256, 144), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f"{m}:{s:02d}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
        ims.append(im)
    if not ims:
        break
    while len(ims) % 10:
        ims.append(np.zeros_like(ims[0]))
    grid = np.vstack([np.hstack(ims[r:r + 10]) for r in range(0, len(ims), 10)])
    cv2.imwrite(os.path.join(out, f"min_{m:02d}.jpg"), grid, [cv2.IMWRITE_JPEG_QUALITY, 72])
print("done", m0, "to", m)
