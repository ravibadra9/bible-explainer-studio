"""Voice fingerprint (local, free): pitch (F0) median / range / movement, brightness, breathiness, pace.
usage: python voice_print.py <audio> [start_s] [len_s]   -> prints JSON
Works on voice with soft music under it (only clearly voiced frames are used)."""
import sys, json, subprocess, numpy as np
src = sys.argv[1]; st = float(sys.argv[2]) if len(sys.argv) > 2 else 0; ln = float(sys.argv[3]) if len(sys.argv) > 3 else 120
sr = 16000
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(st), "-t", str(ln), "-i", src, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
fl, hop = 1024, 320  # 64 ms window, 20 ms hop
n = (len(x) - fl) // hop
win = np.hanning(fl)
f0s, cent, tilt, hnr, rms = [], [], [], [], []
fq = np.fft.rfftfreq(fl, 1 / sr)
for i in range(n):
    fr = x[i * hop:i * hop + fl]
    e = np.sqrt(np.mean(fr ** 2)); rms.append(e)
    if e < 0.01: continue
    w = fr * win
    sp = np.abs(np.fft.rfft(w))
    # autocorrelation pitch 70–300 Hz
    ac = np.fft.irfft(np.abs(np.fft.rfft(w, 2 * fl)) ** 2)[:fl]
    ac /= ac[0] + 1e-9
    lo, hi = int(sr / 300), int(sr / 70)
    k = lo + int(np.argmax(ac[lo:hi]))
    if ac[k] < 0.45: continue  # not clearly voiced
    f0s.append(sr / k); hnr.append(ac[k])
    cent.append(float((sp * fq).sum() / (sp.sum() + 1e-9)))
    lo_e = sp[(fq > 80) & (fq < 1000)].sum(); hi_e = sp[(fq > 2500) & (fq < 7000)].sum()
    tilt.append(20 * np.log10((hi_e + 1e-9) / (lo_e + 1e-9)))
f0 = np.array(f0s)
semi = 12 * np.log2(f0 / np.median(f0))
d = np.abs(np.diff(semi))
res = {"voiced_frames": len(f0), "f0_median_hz": round(float(np.median(f0)), 1),
       "f0_p10_p90_hz": [round(float(np.percentile(f0, 10)), 1), round(float(np.percentile(f0, 90)), 1)],
       "pitch_range_semitones": round(float(np.percentile(semi, 90) - np.percentile(semi, 10)), 1),
       "pitch_movement": round(float(np.median(d[d < 4])), 3),
       "brightness_hz": round(float(np.median(cent)), 0), "tilt_db": round(float(np.median(tilt)), 1),
       "clarity": round(float(np.median(hnr)), 2),
       "loudness_variation_db": round(float(np.std(20 * np.log10(np.array(rms)[np.array(rms) > 0.01]))), 1)}
print(json.dumps(res))
