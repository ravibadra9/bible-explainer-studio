"""Visual grammar step 2: 3 frames per sentence -> contact sheets for labelling.

Frames: if the sentence has no cut inside -> start(+0.3 s) / middle / end(-0.3 s);
with cuts -> the middle of the first, a middle and the last sub-shot (so every shot is seen).
Sheets: 12 sentences per sheet, each row = 3 frames (256x144) + id + sentence text.

Output: data/vg/frames/<id>_<k>.jpg, data/vg/sheets/sheet_###.jpg, data/vg/frames.json
Run: .venv/Scripts/python -I scripts/vg_sheets.py
"""
import json
import textwrap
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
VG = ROOT / "data" / "vg"
FR = VG / "frames"
SH = VG / "sheets"
W, H = 256, 144
TXT_H = 30
PER_SHEET = 12


def pick_times(r):
    a, b = r["t0"], r["t1"]
    cuts = sorted(t for t, _ in r["cuts_inside"] if a + 0.2 < t < b - 0.2)
    if not cuts:
        return [a + 0.3, (a + b) / 2, max(a + 0.4, b - 0.3)]
    bounds = [a] + cuts + [b]
    mids = [(bounds[i] + bounds[i + 1]) / 2 for i in range(len(bounds) - 1)]
    if len(mids) == 2:
        return [mids[0], min(cuts[0] + 0.4, mids[1]), max(cuts[0] + 0.5, b - 0.3)]
    return [mids[0], mids[len(mids) // 2], mids[-1]]


def make_sheets(rows, only=None):
    font = ImageFont.truetype("arial.ttf", 12)
    bold = ImageFont.truetype("arialbd.ttf", 12)
    for s in range(0, len(rows), PER_SHEET):
        chunk = rows[s:s + PER_SHEET]
        sheet = Image.new("RGB", (W * 3, (H + TXT_H) * len(chunk)), "white")
        d = ImageDraw.Draw(sheet)
        for i, r in enumerate(chunk):
            y = i * (H + TXT_H)
            for k in range(3):
                p = FR / f"{r['id']}_{k}.jpg"
                if p.exists():
                    sheet.paste(Image.open(p).resize((W, H)), (k * W, y))
                d.line([(k * W, y), (k * W, y + H)], fill="white", width=2)
            cut_n = len(r["cuts_inside"])
            head = f"{r['id']} {r['t0']:.0f}-{r['t1']:.0f}s c{cut_n} "
            d.text((3, y + H + 1), head, fill="red", font=bold)
            hw = d.textlength(head, font=bold)
            lines = textwrap.wrap(r["text"], 118)
            d.text((3 + hw, y + H + 1), lines[0][:110] if lines else "", fill="black", font=font)
            if len(lines) > 1:
                d.text((3, y + H + 15), " ".join(lines[1:])[:125], fill="black", font=font)
        if only and not chunk[0]["id"].startswith(only):
            continue
        sheet.save(SH / f"sheet_{s // PER_SHEET + 1:03d}.jpg", quality=82)


def main():
    data = json.loads((VG / "sentences.json").read_text(encoding="utf-8"))
    vids = {v["id"]: v["file"] for v in data["meta"]["videos"]}
    rows = data["rows"]
    FR.mkdir(parents=True, exist_ok=True)
    SH.mkdir(parents=True, exist_ok=True)
    plan = {}
    for r in rows:
        plan[r["id"]] = [round(t, 2) for t in pick_times(r)]
    # extract per video, in time order
    for vid, f in vids.items():
        cap = cv2.VideoCapture(str(ROOT / "reference" / f))
        jobs = sorted((t, rid, k) for rid, ts in plan.items() if rid.startswith(vid + "-") for k, t in enumerate(ts))
        for t, rid, k in jobs:
            p = FR / f"{rid}_{k}.jpg"
            if p.exists():
                continue
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, img = cap.read()
            if not ok:
                continue
            img = cv2.resize(img, (W * 2, H * 2), interpolation=cv2.INTER_AREA)
            cv2.imwrite(str(p), img, [cv2.IMWRITE_JPEG_QUALITY, 85])
        cap.release()
        print("frames done", vid, flush=True)
    (VG / "frames.json").write_text(json.dumps(plan), encoding="utf-8")
    make_sheets(rows)
    print("sheets", (len(rows) + PER_SHEET - 1) // PER_SHEET)


if __name__ == "__main__":
    main()
