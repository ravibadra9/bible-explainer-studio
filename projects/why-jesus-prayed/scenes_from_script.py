"""script.md -> list of scenes (one per script line; dialogue = its own scene; long lines split at a comma + and/but).
Used by build_plan.py. usage: python scenes_from_script.py  -> prints the numbered scene list."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHAPTER_OF = [("=== ACT 1", "c01"), ("=== ACT 2", "c01"), ("=== ACT 3", "c02"), ("CLUE 1/4", "c02"), ("CLUE 2/4", "c03"),
              ("CLUE 3/4", "c04"), ("CLUE 4/4", "c05"), ("=== ACT 5", "c06")]
MAX_WORDS = 26


def words_of(t):
    return re.findall(r"[A-Za-z0-9']+", t)


def split_long(t):
    if len(words_of(t)) <= MAX_WORDS or t.lstrip().startswith(("“", '"')):
        return [t]
    cands = [m.start() for m in re.finditer(r", (and|but|because|so|which|though) ", t)]
    if not cands:
        return [t]
    mid = len(t) / 2
    c = min(cands, key=lambda i: abs(i - mid))
    return [t[:c + 1].strip(), t[c + 2:].strip()]


def scenes():
    src = (HERE / "script.md").read_text(encoding="utf-8")
    body = "=== ACT 1" + src.split("=== ACT 1", 1)[1].split("PRONUNCIATIONS:")[0]
    out, ch = [], None
    for raw in body.splitlines():
        line = raw.strip()
        if not line:
            continue
        for key, c in CHAPTER_OF:
            if line.startswith(("===", "---")) and key in line:
                ch = c
        if line.startswith(("===", "---")):
            continue
        cues = re.findall(r"\[\[([^\]]*)\]\]", line)
        text = re.sub(r"\s+", " ", re.sub(r"\[\[[^\]]*\]\]", "", line)).strip()
        m = re.match(r'^(RICHARD|DANIEL):\s*"(.*)"$', text)
        if m:
            spk, text = m.group(1), m.group(2)
        elif text.startswith('"'):
            spk = "VERSE"
        else:
            spk = "NARRATOR"
        parts = split_long(text) if spk == "NARRATOR" else [text]
        for j, p in enumerate(parts):
            out.append({"text": p, "speaker": spk, "chapter": ch, "cues": [f"[[{c}]]" for c in cues] if j == 0 else [],
                        "pause": 0.8 if any(c == "PAUSE" for c in cues) and j == len(parts) - 1 else 0})
    return out


if __name__ == "__main__":
    for i, s in enumerate(scenes()):
        print(f"{i:3d} {s['chapter']} {s['speaker'][:3]} {len(words_of(s['text'])):2d}w | {s['text'][:95]}")
