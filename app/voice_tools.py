"""Local (free) voice clean-up so the TTS voice matches the reference delivery.
- tighten_pauses: shorten silences so the pause median hits the reference (0.45 s) without touching speech
- loudness: final mix targets the reference level (-22 LUFS integrated, ~3 LU range, peaks <= -3 dBFS); see mix step."""
import subprocess, tempfile, wave
from pathlib import Path
import numpy as np

SR = 44100


def decode(src) -> np.ndarray:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768


def write_wav(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def find_pauses(x, min_len=0.15):
    hop = int(0.01 * SR)
    n = len(x) // hop
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    thr = max(-50.0, float(np.percentile(db, 95)) - 32)  # 32 dB under the speech level
    quiet = db < thr
    pauses, k = [], 0
    while k < n:
        if quiet[k]:
            j = k
            while j < n and quiet[j]:
                j += 1
            if (j - k) * 0.01 >= min_len and k > 0 and j < n:  # inner pauses only (not lead-in/tail)
                pauses.append((k * hop, j * hop))
            k = j
        else:
            k += 1
    return pauses


def tighten_pauses(src, dst, target_median=0.45, keep_short=0.30, max_pause=0.9):
    """Pauses up to keep_short stay; longer ones are squeezed: new = keep_short + (L - keep_short) * k,
    with k chosen so the median pause equals target_median. Cuts happen in the middle of the silence with a
    10 ms crossfade, so no word is clipped. Returns stats."""
    x = decode(src)
    P = find_pauses(x)
    L = np.array([(b - a) / SR for a, b in P])
    if len(L) == 0:
        write_wav(dst, x)
        return {"pauses": 0}

    def newlen(k):
        return np.minimum(np.where(L <= keep_short, L, keep_short + (L - keep_short) * k), max_pause)
    lo, hi = 0.0, 1.0
    if np.median(newlen(1.0)) <= target_median:
        k = 1.0
    else:
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if np.median(newlen(mid)) < target_median else (lo, mid)
        k = (lo + hi) / 2
    NL = newlen(k)
    out, pos, fade = [], 0, int(0.01 * SR)
    for (a, b), nl in zip(P, NL):
        cut = int(((b - a) / SR - nl) * SR)
        if cut <= fade * 2:
            continue
        m = (a + b) // 2
        c0, c1 = m - cut // 2, m - cut // 2 + cut
        seg = x[pos:c0].copy()
        tail = x[c1:c1 + fade]
        if len(seg) >= fade and len(tail) == fade:
            r = np.linspace(0, 1, fade)
            seg[-fade:] = seg[-fade:] * (1 - r) + tail * r
            out.append(seg)
            pos = c1 + fade
        else:
            out.append(seg)
            pos = c1
    out.append(x[pos:])
    y = np.concatenate(out)
    write_wav(dst, y)
    return {"pauses": int(len(L)), "median_before": round(float(np.median(L)), 2),
            "median_after": round(float(np.median(NL)), 2), "k": round(float(k), 2),
            "seconds_before": round(len(x) / SR, 2), "seconds_after": round(len(y) / SR, 2)}


if __name__ == "__main__":
    import sys, json
    print(json.dumps(tighten_pauses(sys.argv[1], sys.argv[2])))
