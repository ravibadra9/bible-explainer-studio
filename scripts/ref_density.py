"""Density of a video: shot cuts + sound-effect hits, per shot / per 10 s / per minute (free, local).
usage: python scripts/ref_density.py <video> [--from S --to S] [--json out.json]
       python scripts/ref_density.py --calibrate <project_dir>   (tests the SFX detector on one of OUR videos, whose
                                                                  SFX times are known from build/timeline.json)
Shots: ffmpeg scene-change score on a small copy (5 fps, 320 px), threshold 0.3.
SFX: sharp onsets in the 2.5–7.5 kHz band (whoosh / pop / ding / click / stamp live there) that rise clearly above the
local level of the narration. It is an estimate: it cannot hear a soft pad, and a very sharp spoken 't'/'k' can pass.
The threshold K is chosen with --calibrate on our own mix, where the true SFX times are known."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

SR = 16000
HOP = 256
K = 3.0  # set by --calibrate (see the end of this file)


def audio(video, a=None, b=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(a)] if a else []) + (["-to", str(b)] if b else []) + \
          ["-i", str(video), "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    rms = np.sqrt(np.mean(x ** 2)) + 1e-9
    return x / rms * 0.1  # same loudness for every video


def onset_env(x):
    n = 1024
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::HOP] * np.hanning(n)
    spec = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    hi = 10 * np.log10(spec[:, (f >= 2500) & (f <= 7500)].sum(1) + 1e-10)
    lo = 10 * np.log10(spec[:, (f >= 60) & (f <= 2500)].sum(1) + 1e-10)
    flux = np.maximum(0, np.diff(hi, prepend=hi[0]))
    flux = flux + 0.5 * np.maximum(0, np.diff(lo, prepend=lo[0]))
    return flux, hi


def sfx_hits(x, k=None):
    k = K if k is None else k
    flux, hi = onset_env(x)
    fps = SR / HOP
    w = int(5 * fps)
    pad = np.pad(flux, w, mode="reflect")
    win = np.lib.stride_tricks.sliding_window_view(pad, 2 * w + 1)[:len(flux)]
    med = np.median(win, 1)
    mad = np.median(np.abs(win - med[:, None]), 1) + 1e-6
    lvl = np.pad(hi, w, mode="reflect")
    lvl_med = np.median(np.lib.stride_tricks.sliding_window_view(lvl, 2 * w + 1)[:len(hi)], 1)
    hits, last = [], -1e9
    r = int(0.12 * fps)
    for i in range(r, len(flux) - r):
        if flux[i] < med[i] + k * mad[i] or flux[i] != flux[i - r:i + r + 1].max():
            continue
        if hi[min(len(hi) - 1, i + 2)] < lvl_med[i] + 3:  # the band must stand out over the narration
            continue
        t = i / fps
        if t - last >= 0.25:
            hits.append(round(t, 3))
            last = t
    return hits


def shots(video, a=None, b=None, thr=0.3):
    cmd = ["ffmpeg", "-v", "info"] + (["-ss", str(a)] if a else []) + (["-to", str(b)] if b else []) + \
          ["-i", str(video), "-an", "-vf", f"fps=5,scale=320:-1,select='gt(scene,{thr})',showinfo", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    return [round(float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", err)]


def density(dur, cuts, hits):
    per10 = np.histogram(hits, bins=np.arange(0, dur + 10, 10))[0]
    sh10 = np.histogram(cuts, bins=np.arange(0, dur + 10, 10))[0]
    bounds = [0] + cuts + [dur]
    per_shot = [sum(1 for h in hits if a <= h < b) for a, b in zip(bounds[:-1], bounds[1:])]
    return {"seconds": round(dur, 1), "shots": len(cuts) + 1, "shots_per_min": round((len(cuts) + 1) / dur * 60, 1),
            "shot_len_median_s": round(float(np.median(np.diff(bounds))), 2),
            "cuts_per_10s": {"mean": round(float(sh10.mean()), 2), "max": int(sh10.max())},
            "sfx": len(hits), "sfx_per_min": round(len(hits) / dur * 60, 1),
            "sfx_per_10s": {"mean": round(float(per10.mean()), 2), "median": float(np.median(per10)), "max": int(per10.max()),
                            "zero_windows_pct": round(float((per10 == 0).mean() * 100), 1)},
            "sfx_per_shot": {"mean": round(float(np.mean(per_shot)), 2), "median": float(np.median(per_shot)),
                             "shots_with_none_pct": round(float(np.mean([p == 0 for p in per_shot]) * 100), 1)},
            "sfx_on_cut_pct": round(100 * float(np.mean([any(abs(h - c) <= 0.2 for h in hits) for c in cuts])) if cuts else 0, 1)}


def calibrate(project):
    tl = json.loads((project / "build" / "timeline.json").read_text(encoding="utf-8"))
    fps = tl["fps"]
    truth = sorted((s["from"] + x["frame"]) / fps for s in tl["scenes"] for x in s.get("sfx", []) if not x.get("pre_roll"))
    vid = next((project / "out").glob("*_1080p.mp4"))
    x = audio(vid)
    out = []
    for k in (2, 3, 4, 5, 6, 8, 10):
        h = sfx_hits(x, k)
        tp = sum(1 for t in truth if any(abs(t - y) <= 0.15 for y in h))
        prec = sum(1 for y in h if any(abs(t - y) <= 0.15 for t in truth)) / max(1, len(h))
        out.append((k, len(h), len(truth), round(tp / len(truth), 2), round(prec, 2)))
        print(f"K={k}: found {len(h)} hits, true {len(truth)}, recall {tp / len(truth):.2f}, precision {prec:.2f}", flush=True)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--calibrate":
        calibrate(Path(sys.argv[2]))
        sys.exit()
    v = Path(sys.argv[1])
    a = float(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else None
    b = float(sys.argv[sys.argv.index("--to") + 1]) if "--to" in sys.argv else None
    x = audio(v, a, b)
    dur = len(x) / SR
    rep = density(dur, shots(v, a, b), sfx_hits(x))
    rep["video"] = v.name
    print(json.dumps(rep))
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(rep, indent=1), encoding="utf-8")
