"""Count sound-effect hits in the music+effects track that Demucs separates from the voice (free, local).
usage: python scripts/sfx_count_demucs.py <sep_dir> <our_timeline.json>
<sep_dir>/<name>/no_vocals.wav per window; names look like R1_start_0 / OURS_mid_298 (last part = window start, s).
1) calibrate: on OUR windows (true SFX times known from build/timeline.json) pick the onset threshold with the best F1;
2) count: apply it to every reference window and print hits per minute / per 10 s.
Music beds here are soft pads; SFX (whoosh, pop, ding, click, stamp) are sharp onsets — that is what separates them."""
import json, sys, wave
from pathlib import Path
import numpy as np

HOP, N = 512, 2048


def load(f):
    with wave.open(str(f)) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), np.int16 if w.getsampwidth() == 2 else np.int32).astype(np.float32)
    x = x.reshape(-1, ch).mean(1)
    return x / (np.abs(x).max() + 1e-9), sr


def flux(x, sr):
    fr = np.lib.stride_tricks.sliding_window_view(x, N)[::HOP] * np.hanning(N)
    s = np.log1p(100 * np.abs(np.fft.rfft(fr, axis=1)))
    f = np.maximum(0, np.diff(s, axis=0)).mean(1)
    return np.concatenate([[0], f]), sr / HOP


def hits(x, sr, k, min_gap=0.2):
    f, fps = flux(x, sr)
    w = int(3 * fps)
    pad = np.pad(f, w, mode="reflect")
    win = np.lib.stride_tricks.sliding_window_view(pad, 2 * w + 1)[:len(f)]
    med = np.median(win, 1)
    mad = np.median(np.abs(win - med[:, None]), 1) + 1e-6
    r = int(0.08 * fps)
    out = []
    for i in range(r, len(f) - r):
        if f[i] >= med[i] + k * mad[i] and f[i] == f[i - r:i + r + 1].max():
            t = i / fps
            if not out or t - out[-1] >= min_gap:
                out.append(t)
    return np.array(out)


def score(h, truth, tol=0.15):
    if not len(truth):
        return 0, 0
    rec = np.mean([np.any(np.abs(h - t) <= tol) for t in truth])
    prec = np.mean([np.any(np.abs(truth - y) <= tol) for y in h]) if len(h) else 0
    return rec, prec


if __name__ == "__main__":
    sep, tlp = Path(sys.argv[1]), Path(sys.argv[2])
    tl = json.loads(tlp.read_text(encoding="utf-8"))
    fps_v = tl["fps"]
    true_all = np.array(sorted((s["from"] + x["frame"]) / fps_v - 0.1 for s in tl["scenes"] for x in s["sfx"]))
    wins = {d.name: load(d / "no_vocals.wav") for d in sorted(sep.iterdir()) if (d / "no_vocals.wav").exists()}
    ours = {k: v for k, v in wins.items() if k.startswith("OURS")}
    best = None
    for k in (3, 4, 5, 6, 8, 10, 12, 15, 20):
        R, P, n, m = [], [], 0, 0
        for name, (x, sr) in ours.items():
            a = float(name.rsplit("_", 1)[1])
            tr = true_all[(true_all >= a) & (true_all < a + len(x) / sr)] - a
            h = hits(x, sr, k)
            r_, p_ = score(h, tr)
            R.append(r_); P.append(p_); n += len(h); m += len(tr)
        r_, p_ = float(np.mean(R)), float(np.mean(P))
        f1 = 2 * r_ * p_ / max(1e-9, r_ + p_)
        print(f"K={k:>2}: found {n} vs true {m}  recall {r_:.2f}  precision {p_:.2f}  F1 {f1:.2f}")
        if best is None or f1 > best[0]:
            best = (f1, k, n / max(1, m))
    f1, K, ratio = best
    print(f"\nchosen K={K} (F1 {f1:.2f}); on our video it finds {ratio:.2f}x the true number of SFX\n")
    rows = {}
    for name, (x, sr) in wins.items():
        h = hits(x, sr, K)
        dur = len(x) / sr
        per10 = np.histogram(h, bins=np.arange(0, dur + 10, 10))[0]
        rows[name] = {"hits": len(h), "per_min": round(len(h) / dur * 60, 1), "per_10s": round(float(per10.mean()), 1),
                      "per_min_corrected": round(len(h) / dur * 60 / ratio, 1), "silent_10s_pct": round(100 * float((per10 == 0).mean()))}
        print(f"{name:16s} hits {len(h):4d}  /min {rows[name]['per_min']:5.1f}  corrected /min {rows[name]['per_min_corrected']:5.1f}"
              f"  /10s {rows[name]['per_10s']:4.1f}  10-s windows with none {rows[name]['silent_10s_pct']}%")
    (sep / "sfx_counts.json").write_text(json.dumps({"K": K, "f1": round(f1, 2), "ratio": round(ratio, 2), "windows": rows}, indent=1))
