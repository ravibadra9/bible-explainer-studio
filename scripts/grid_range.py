"""usage: python grid_range.py <video> <start_s> <end_s> <every_n_frames> <out.jpg> [cols]"""
import sys, cv2, numpy as np
v, a, b, n, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 10
cap = cv2.VideoCapture(v); fps = cap.get(5); cap.set(1, int(a * fps)); ims = []; k = int(a * fps)
while k < b * fps:
    ok, f = cap.read()
    if not ok: break
    if (k - int(a * fps)) % n == 0:
        im = cv2.resize(f, (192, int(192 * f.shape[0] / f.shape[1]))); t = k / fps
        cv2.putText(im, f"{int(t//60)}:{t%60:05.2f}", (3, 12), 0, 0.38, (0, 255, 255), 1); ims.append(im)
    k += 1
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[r:r + cols]) for r in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 75])
