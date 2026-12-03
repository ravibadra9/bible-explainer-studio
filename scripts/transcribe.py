"""Transcribe a video's voice with word timestamps (local, free).
usage: python transcribe.py <video> <outdir>   -> outdir/audio16k.wav, transcript.json, transcript.txt"""
import sys, os, json, subprocess
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
wav = os.path.join(out, "audio16k.wav")
if not os.path.exists(wav):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "16000", wav], check=True)
try:
    model = WhisperModel("base.en", device="cuda", compute_type="int8")
    segs, _ = model.transcribe(wav, word_timestamps=True, vad_filter=False)
    segs = list(segs)
except Exception as e:  # no usable GPU -> CPU
    print("GPU failed, using CPU:", e)
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(wav, word_timestamps=True, vad_filter=False)
    segs = list(segs)
res = [{"t": round(s.start, 2), "end": round(s.end, 2), "text": s.text,
        "words": [[w.word, round(w.start, 2), round(w.end, 2)] for w in (s.words or [])]} for s in segs]
json.dump(res, open(os.path.join(out, "transcript.json"), "w", encoding="utf-8"))
with open(os.path.join(out, "transcript.txt"), "w", encoding="utf-8") as f:
    for s in res: f.write(f"[{int(s['t']//60)}:{int(s['t']%60):02d}] {s['text'].strip()}\n")
print("segments:", len(res), "words:", sum(len(s["words"]) for s in res))
