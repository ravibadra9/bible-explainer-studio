"""Grab frames at given times from a video into one grid image (for a quick visual check).
usage: python frame_strip.py <video> <out.jpg> <t1> <t2> ... (seconds)   or   --every <sec>"""
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src)
dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
if sys.argv[3] == "--every":
    ts = list(np.arange(0.2, dur, float(sys.argv[4])))
else:
    ts = [float(x) for x in sys.argv[3:]]
ims = []
for t in ts:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, f = cap.read()
    if not ok:
        continue
    im = cv2.resize(f, (480, 270))
    cv2.putText(im, f"{t:.1f}s", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    ims.append(im)
if not ims:
    sys.exit("no frames could be read (is the video there?)")
cols = 4
while len(ims) % cols:
    ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[r:r + cols]) for r in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 80])
print(len(ts), "frames")
