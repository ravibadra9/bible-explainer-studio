"""Narration numbers from transcript.json + audio16k.wav: pace, pauses, sentence lengths, music level in pauses,
questions, 'you' count, pace per 2-min block. usage: python voice_stats.py <outdir>  -> outdir/voice.json"""
import sys, os, json, re, wave, numpy as np
out = sys.argv[1]
T = json.load(open(os.path.join(out, "transcript.json"), encoding="utf-8"))
W = [(w.strip(), a, b) for s in T for w, a, b in s["words"] if w.strip()]
dur_speech = W[-1][2] - W[0][1]
gaps = np.array([W[k + 1][1] - W[k][2] for k in range(len(W) - 1)])
pauses = gaps[gaps > 0.15]
# sentences: split on . ? ! at word end
sents, cur = [], 0
for w, a, b in W:
    cur += 1
    if re.search(r"[.?!]$", w): sents.append(cur); cur = 0
sents = np.array(sents)
text = " ".join(w for w, _, _ in W)
# audio level: speech vs pauses (pause = gap > 0.35 s, take its middle 60 %)
with wave.open(os.path.join(out, "audio16k.wav")) as f:
    x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; sr = f.getframerate()
def db(a, b):
    seg = x[int(a * sr):int(b * sr)]
    return 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9) if len(seg) else None
p_db = [db(W[k][2] + 0.2 * g, W[k + 1][1] - 0.2 * g) for k, g in enumerate(gaps) if g > 0.35]
s_db = [db(a, b) for _, a, b in W[::5] if b - a > 0.15]
blocks = []
for b0 in range(0, int(W[-1][2]), 120):
    n = sum(1 for _, a, _ in W if b0 <= a < b0 + 120)
    blocks.append({"from_min": b0 // 60, "wpm": round(n / min(120, W[-1][2] - b0) * 60)})
res = {
    "words": len(W), "speech_span_min": round(dur_speech / 60, 1), "wpm": round(len(W) / dur_speech * 60),
    "pause_median_s": round(float(np.median(pauses)), 2), "pause_p90_s": round(float(np.percentile(pauses, 90)), 2),
    "pauses_over_1s": int((gaps > 1).sum()), "pauses_over_1s_per_min": round(float((gaps > 1).sum()) / dur_speech * 60, 2),
    "sentences": int(len(sents)), "sent_median": float(np.median(sents)), "sent_mean": round(float(sents.mean()), 1),
    "sent_p90": float(np.percentile(sents, 90)), "sent_max": int(sents.max()), "sent_le4_pct": round(float((sents <= 4).mean()) * 100),
    "questions": text.count("?"), "you_count": len(re.findall(r"\byou(r|rs|rself)?\b", text, re.I)),
    "we_count": len(re.findall(r"\b(we|us|our)\b", text, re.I)), "i_count": len(re.findall(r"\bI\b", text)),
    "speech_db_median": round(float(np.median(s_db)), 1), "pause_db_median": round(float(np.median(p_db)), 1) if p_db else None,
    "music_under_voice_db": round(float(np.median(s_db) - np.median(p_db)), 1) if p_db else None,
    "intro_silence_s": round(W[0][1], 1), "wpm_by_2min": blocks,
}
json.dump(res, open(os.path.join(out, "voice.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
