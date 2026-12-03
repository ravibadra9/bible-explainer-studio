"""Measure a voice file like the references: words/min, pauses, loudness. usage: python voice_measure.py <audio>"""
import sys, json, subprocess, re, numpy as np
from faster_whisper import WhisperModel
src = sys.argv[1]
m = WhisperModel("base.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe(src, word_timestamps=True)
W = [(w.word.strip(), w.start, w.end) for s in segs for w in (s.words or []) if w.word.strip()]
span = W[-1][2] - W[0][1]
gaps = np.array([W[k + 1][1] - W[k][2] for k in range(len(W) - 1)])
p = gaps[gaps > 0.15]
sent_gaps = [W[k + 1][1] - W[k][2] for k in range(len(W) - 1) if re.search(r"[.?!]$", W[k][0])]
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]; LRA = re.findall(r"LRA:\s+([\d.]+) LU", r)[-1]
pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1]
print(json.dumps({"words": len(W), "wpm": round(len(W) / span * 60), "pause_median": round(float(np.median(p)), 2) if len(p) else None,
                  "sentence_gap_median": round(float(np.median(sent_gaps)), 2) if sent_gaps else None,
                  "lufs": float(I), "lra": float(LRA), "peak": float(pk), "lead_silence": round(W[0][1], 2)}))
