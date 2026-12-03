"""Frame-by-frame pass over a whole video (every frame, local, free).
usage: python fbf_pass.py <video> <outdir>
Writes outdir/frames.npz: one row per frame with
  hist   colour-histogram distance to previous frame (cuts, dissolves)
  mad    mean abs grey diff to previous frame
  scale, rot, tx, ty   global camera move prev->this (similarity fit on tracked corners, tx/ty in frame widths)
  inl    inlier fraction of that fit (low = whole image changed / no camera fit)
  loc    fraction of pixels that changed AFTER removing the camera move (props/text/characters popping, moving)
  lx0,ly0,lx1,ly1  bbox of that local change (fractions), -1 if none
  luma, sat, sharp (Laplacian var)
  org, wht_box, ylw, red   fraction of pixels: orange keyword text, white label box, yellow, red
  ox0,oy0,ox1,oy1  bbox of orange text
And outdir/audio16k.wav (mono 16 kHz) for the sound pass."""
import sys, os, subprocess, json, time
import numpy as np, cv2
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
cv2.setNumThreads(1)
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", src], capture_output=True, text=True).stdout)
st = info["streams"][0]; a, b = st["r_frame_rate"].split("/"); fps = float(a) / float(b)
W = 320; H = int(round(st["height"] * W / st["width"] / 2) * 2)
wav = os.path.join(out, "audio16k.wav")
if not os.path.exists(wav):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "16000", wav], check=True)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "4", "-i", src, "-vf", f"scale={W}:{H}:flags=area",
                      "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=W * H * 3 * 8)
cols = ["hist", "mad", "scale", "rot", "tx", "ty", "inl", "loc", "lx0", "ly0", "lx1", "ly1", "luma", "sat", "sharp",
        "org", "wht_box", "ylw", "red", "ox0", "oy0", "ox1", "oy1"]
rows = []
prev = prev_g = prev_h = None
k3 = np.ones((3, 3), np.uint8)
t0 = time.time(); n = 0

def bbox(m):
    ys, xs = np.nonzero(m)
    if len(xs) < 6: return [-1, -1, -1, -1]
    return [xs.min() / W, ys.min() / H, (xs.max() + 1) / W, (ys.max() + 1) / H]

while True:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    hh = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256]); cv2.normalize(hh, hh)
    h_, s_, v_ = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    org = (h_ >= 6) & (h_ <= 24) & (s_ >= 170) & (v_ >= 190)
    ylw = (h_ > 24) & (h_ <= 34) & (s_ >= 150) & (v_ >= 180)
    red = ((h_ < 6) | (h_ > 170)) & (s_ >= 160) & (v_ >= 120)
    # white label box: bright low-sat pixels whose 5x5 neighbourhood also holds dark pixels (text on white card)
    wb = (v_ > 225) & (s_ < 35)
    row = [0, 0, 1, 0, 0, 0, 1, 0, -1, -1, -1, -1]
    if prev is not None:
        row[0] = cv2.compareHist(prev_h, hh, cv2.HISTCMP_BHATTACHARYYA)
        row[1] = float(cv2.absdiff(g, prev_g).mean())
        pts = cv2.goodFeaturesToTrack(prev_g, 160, 0.01, 8)
        M = None
        if pts is not None and len(pts) >= 8:
            nxt, ok, _ = cv2.calcOpticalFlowPyrLK(prev_g, g, pts, None, winSize=(15, 15), maxLevel=2)
            ok = ok.ravel() == 1
            if ok.sum() >= 8:
                M, inl = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=1.0)
                if M is not None:
                    sc = float(np.hypot(M[0, 0], M[1, 0])); rt = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                    row[2:7] = [sc, rt, M[0, 2] / W, M[1, 2] / H, float(inl.mean()) * ok.mean()]
        if M is not None:
            warped = cv2.warpAffine(prev_g, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        else:
            warped = prev_g
        d = cv2.absdiff(g, warped)
        ch = cv2.morphologyEx((d > 28).astype(np.uint8), cv2.MORPH_OPEN, k3)
        ch[:4] = 0; ch[-4:] = 0; ch[:, :4] = 0; ch[:, -4:] = 0
        row[7] = float(ch.mean()); row[8:12] = bbox(ch)
    sharp = float(cv2.Laplacian(g, cv2.CV_32F).var())
    row += [float(g.mean()), float(s_.mean()), sharp, float(org.mean()), float(wb.mean()), float(ylw.mean()), float(red.mean())]
    row += bbox(org) if org.mean() > 0.002 else [-1, -1, -1, -1]
    rows.append(row)
    prev, prev_g, prev_h = f, g, hh
    n += 1
    if n % 18000 == 0:
        print(f"{n} frames  {n / (time.time() - t0):.0f} fps", flush=True)
p.wait()
arr = np.array(rows, np.float32)
np.savez_compressed(os.path.join(out, "frames.npz"), data=arr, cols=np.array(cols), fps=fps, W=W, H=H)
print(f"done {n} frames in {time.time() - t0:.0f}s -> {out}")
