"""Visual grammar step 1: sentence list with word times for the 10 reference videos.

Reads existing faster-whisper transcripts (reference/analysis*/transcript.json,
reference/study_new/V*/transcript.json), splits them into sentences, keeps the
sample windows (first 3 min + 2 windows of 3 min at ~40 % and ~75 %), and adds the
cuts / transitions measured earlier (deep.json or events.csv).

Output: data/vg/sentences.json
Run: .venv/Scripts/python -I scripts/vg_sentences.py
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "reference"
OUT = ROOT / "data" / "vg"

VIDEOS = [
    # id, file, transcript dir, kind of cut source, short title
    ("R1", "Ref 1.mp4", "analysis_Ref1", "deep", "Entire Bible from a tree's perspective"),
    ("R2", "Ref 2.mp4", "analysis_Ref2", "deep", "Entire Bible from the ocean's perspective"),
    ("R3", "Ref 3.mp4", "analysis_Ref3", "deep", "Genocide in the Bible (argument)"),
    ("R4", "Ref 4.mp4", "analysis_Ref4", "deep", "Slavery & genocide - Dawkins (argument)"),
    ("RA", "bible_animations.mp4", "analysis", "deep", "Slavery in the Bible (argument)"),
    ("V1", "New folder/1 (1).mp4", "study_new/V1", "events", "King Solomon"),
    ("V5", "New folder/1 (5).mp4", "study_new/V5", "events", "Jonah"),
    ("V7", "New folder/1 (7).mp4", "study_new/V7", "events", "Jacob (map story)"),
    ("V8", "New folder/1 (8).mp4", "study_new/V8", "events", "Why does God allow suffering"),
    ("V9", "New folder/1 (9).mp4", "study_new/V9", "events", "Noah"),
]

WIN = 180.0  # seconds per window


def load_words(tdir):
    segs = json.loads((REF / tdir / "transcript.json").read_text(encoding="utf-8"))
    words = []
    for s in segs:
        for w in s.get("words") or []:
            txt, a, b = w[0], float(w[1]), float(w[2])
            if txt.strip():
                words.append((txt.strip(), a, b))
    return words


def split_sentences(words):
    out, cur = [], []
    for i, (w, a, b) in enumerate(words):
        cur.append((w, a, b))
        end = bool(re.search(r"[.?!]['\"”’)]*$", w))
        gap = (words[i + 1][1] - b) if i + 1 < len(words) else 9
        dur = cur[-1][2] - cur[0][1]
        # also break very long run-ons at a comma after 9 s, or at any word after 14 s
        if end or (dur > 9 and w.endswith(",")) or dur > 14 or gap > 1.2:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    # merge tiny fragments (< 1.0 s) into the previous sentence
    merged = []
    for s in out:
        if merged and (s[-1][2] - s[0][1]) < 1.0:
            merged[-1].extend(s)
        else:
            merged.append(s)
    return merged


def load_cuts(vid, tdir, kind):
    cuts = []
    if kind == "deep":
        d = json.loads((REF / tdir / "deep.json").read_text(encoding="utf-8"))
        for t in d.get("transitions", []):
            cuts.append((float(t["t"]), t.get("kind", "cut")))
        shots = d.get("shots", [])
        return cuts, shots
    with open(REF / tdir / "events.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ev = r["event"]
            if ev.startswith("CUT"):
                cuts.append((float(r["t"]), ev.split()[1] if len(ev.split()) > 1 else "cut"))
    return cuts, []


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for vid, fname, tdir, kind, title in VIDEOS:
        words = load_words(tdir)
        dur = words[-1][2]
        starts = [0.0, round(dur * 0.40), round(dur * 0.75)]
        wins = [(s, s + WIN) for s in starts]
        cuts, shots = load_cuts(vid, tdir, kind)
        n = 0
        for sent in split_sentences(words):
            a, b = sent[0][1], sent[-1][2]
            mid = (a + b) / 2
            w_i = next((i for i, (s, e) in enumerate(wins) if s <= mid < e), None)
            if w_i is None:
                continue
            inside = [(round(t, 2), k) for t, k in cuts if a - 0.15 <= t <= b + 0.15]
            n += 1
            rows.append({
                "id": f"{vid}-{n:03d}",
                "video": vid,
                "window": w_i,
                "t0": round(a, 2),
                "t1": round(b, 2),
                "text": " ".join(w for w, _, _ in sent),
                "words": [[w, round(x, 2), round(y, 2)] for w, x, y in sent],
                "cuts_inside": inside,
            })
        print(f"{vid}: {n} sentences in windows {[int(s) for s in starts]}")
    meta = {"videos": [{"id": v, "file": f, "title": t} for v, f, _, _, t in VIDEOS], "window_s": WIN}
    (OUT / "sentences.json").write_text(json.dumps({"meta": meta, "rows": rows}, ensure_ascii=False, indent=0), encoding="utf-8")
    print("total", len(rows))


if __name__ == "__main__":
    main()
