"""Turn a generated image into a clean cutout (free, local).

Order of methods:
  1. already transparent PNG          -> keep its alpha
  2. flat screen colour on the border -> chroma key (green or magenta, or whatever flat colour the border shows),
                                         soft edge, colour-spill cleanup, small specks removed
  3. anything else                     -> AI background remover (rembg), if installed
Then: trim to the visible pixels, and run checks (cut off at the edge, screen colour left inside, too small)."""
import numpy as np
import cv2
from PIL import Image

MIN_HEIGHT = 400  # px after trimming; smaller looks soft on a 1080p medium shot


def _border(a, k=0.03):
    h, w = a.shape[:2]
    b = max(2, int(min(h, w) * k))
    return np.concatenate([a[:b].reshape(-1, a.shape[2]), a[-b:].reshape(-1, a.shape[2]),
                           a[:, :b].reshape(-1, a.shape[2]), a[:, -b:].reshape(-1, a.shape[2])])


def screen_colour(rgb):
    """Median border colour and how flat the border is (0 = perfectly flat)."""
    bd = _border(rgb).astype(np.float32)
    med = np.median(bd, axis=0)
    spread = float(np.percentile(np.linalg.norm(bd - med, axis=1), 90))
    return med, spread


def kind_of(col):
    r, g, b = col
    if g > 120 and g - max(r, b) > 60:
        return "green"
    if r > 120 and b > 120 and min(r, b) - g > 60:
        return "magenta"
    return "flat"


def chroma_key(rgb, key):
    """Soft alpha from distance to the key colour in the CrCb (colour) plane, plus spill cleanup."""
    ycc = cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb).astype(np.float32)
    kycc = cv2.cvtColor(np.uint8([[key]]), cv2.COLOR_RGB2YCrCb).astype(np.float32)[0, 0]
    d = np.hypot(ycc[..., 1] - kycc[1], ycc[..., 2] - kycc[2])
    if kind_of(key) == "flat":  # white/grey/other flat screens: use full colour distance incl. brightness
        d = np.linalg.norm(rgb.astype(np.float32) - key, axis=2) * 0.6
    bd = _border(d[..., None])[:, 0]
    # subjects may touch the frame edge (figures cut at the bottom): judge the screen only by border pixels near the key
    near = bd[bd < 45]
    if len(near) > len(bd) * 0.3:
        bd = near
    t1 = max(6.0, float(np.percentile(bd, 98)) * 1.3)
    t2 = t1 + max(18.0, t1 * 1.6)
    alpha = np.clip((d - t1) / (t2 - t1), 0, 1)
    # remove specks: keep components bigger than 1 % of the largest
    m = (alpha > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 2:
        big = st[1:, 4].max()
        keep = np.zeros(n, bool)
        keep[1:] = st[1:, 4] >= big * 0.01
        alpha = alpha * keep[lab]
    # fill tiny holes inside the subject (e.g. key-coloured specks in shading)
    solid = (alpha > 0.5).astype(np.uint8)
    holes = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) - solid
    alpha = np.maximum(alpha, holes.astype(np.float32))
    # soft 1–2 px edge
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.8)
    out = rgb.astype(np.float32)
    kk = kind_of(key)
    # edge band = soft pixels plus a few px inside the outline (where screen light reflects)
    band = cv2.dilate((alpha < 0.98).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    if kk == "green":  # glows / soft shadows mixed with the screen: drop greenish pixels (nothing may be green here)
        gx = out[..., 1] - np.maximum(out[..., 0], out[..., 2])
        alpha = alpha * (1 - np.clip((gx - 10) / 35, 0, 1))
    if kk == "green":  # green screens: subjects contain no green, so clean the whole subject, strongest at the edge
        lim = np.maximum(out[..., 0], out[..., 2])
        out[..., 1] = np.where(band, np.minimum(out[..., 1], lim + 2), np.minimum(out[..., 1], lim + 6))
    elif kk == "magenta":  # magenta screens: subject may be green; only clean the edge band
        ex = np.clip(np.minimum(out[..., 0], out[..., 2]) - out[..., 1], 0, None)  # how much "magenta" a pixel has
        for c in (0, 2):
            out[..., c] = np.where(band, out[..., c] - ex, out[..., c])
    return np.clip(out, 0, 255).astype(np.uint8), alpha


def ai_remove(img: Image.Image):
    try:
        from rembg import remove
    except Exception:
        return None
    return np.array(remove(img.convert("RGB")).convert("RGBA"))


def make_cutout(src_path):
    """Returns (rgba numpy array trimmed, info dict)."""
    img = Image.open(src_path)
    info = {"method": None, "issues": []}
    rgba = None
    if img.mode in ("RGBA", "LA", "P") and "A" in img.convert("RGBA").getbands():
        a = np.array(img.convert("RGBA"))
        if (a[..., 3] < 10).mean() > 0.05:
            rgba, info["method"] = a, "already transparent"
    if rgba is None:
        rgb = np.array(img.convert("RGB"))
        key, spread = screen_colour(rgb)
        if spread < 40:
            col, alpha = chroma_key(rgb, key)
            rgba = np.dstack([col, (alpha * 255).astype(np.uint8)])
            info["method"] = f"{kind_of(key)} screen"
            # screen colour left inside the subject?
            if kind_of(key) in ("green", "magenta"):
                ycc = cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb).astype(np.float32)
                kycc = cv2.cvtColor(np.uint8([[key]]), cv2.COLOR_RGB2YCrCb).astype(np.float32)[0, 0]
                near = np.hypot(ycc[..., 1] - kycc[1], ycc[..., 2] - kycc[2]) < 25
                inside = near & (cv2.erode((alpha > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
                if inside.sum() > 0.002 * (alpha > 0.5).sum():
                    info["issues"].append(f"{kind_of(key)} colour left inside the subject")
        else:
            a = ai_remove(img)
            if a is None:
                info["issues"].append("busy background and no AI remover installed")
                return None, info
            rgba, info["method"] = a, "AI remover"
    alpha = rgba[..., 3]
    ys, xs = np.nonzero(alpha > 8)
    if len(xs) == 0:
        info["issues"].append("nothing left after removing the background")
        return None, info
    H, W = alpha.shape
    # a subject touching the edge of a screen-coloured image was probably cut off by the generator
    # (pre-trimmed transparent PNGs touch the edge by design, so they are not checked)
    if info["method"] != "already transparent" and (xs.min() <= 1 or ys.min() <= 1 or xs.max() >= W - 2):
        info["issues"].append("subject touches the image edge (may be cut off)")
    pad = 2
    x0, y0 = max(0, xs.min() - pad), max(0, ys.min() - pad)
    x1, y1 = min(W, xs.max() + pad + 1), min(H, ys.max() + pad + 1)
    out = rgba[y0:y1, x0:x1]
    info["size"] = [int(out.shape[1]), int(out.shape[0])]
    info["coverage"] = round(float((alpha > 128).mean()), 3)
    if out.shape[0] < MIN_HEIGHT:
        info["issues"].append(f"small: only {out.shape[0]} px tall after trimming")
    return out, info
