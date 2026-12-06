"""Images step: take a folder or a .zip of generated images, match them to the plan by file name, make the cutouts,
and report what is ready, what needs a look, and what is missing. Free and local.

Results: assets/<id>.jpg (backgrounds), assets/cut/<id>.png (cutouts), assets/index.json (status per asset),
assets/review/<id>.png (cutout on a checkerboard, for the app's thumbnails).
Re-running is cheap: an image whose source did not change is not processed again."""
import hashlib, json, re, shutil, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
import cutout

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}


def norm(name: str) -> str:
    """'BG_Eden Garden 01 (2).PNG' -> 'bg-eden-garden-01'"""
    s = Path(name).stem.lower()
    s = re.sub(r"\(\d+\)$|\bcopy\b|_final$|-final$", "", s).strip()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def file_hash(p: Path):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()[:16]


def gather(source: Path, inbox: Path):
    """Copy (or safely unzip) all images into the project's inbox folder. Returns the list of image paths."""
    inbox.mkdir(parents=True, exist_ok=True)
    found = []
    if source.is_file() and source.suffix.lower() == ".zip":
        with zipfile.ZipFile(source) as z:
            for m in z.infolist():
                if m.is_dir() or Path(m.filename).suffix.lower() not in IMG_EXT:
                    continue
                dst = inbox / Path(m.filename).name  # flatten: never write outside the inbox
                with z.open(m) as fi, open(dst, "wb") as fo:
                    shutil.copyfileobj(fi, fo)
                found.append(dst)
    elif source.is_dir():
        for p in source.rglob("*"):
            if p.suffix.lower() in IMG_EXT and p.is_file():
                dst = inbox / p.name
                if p.resolve() != dst.resolve():
                    shutil.copy2(p, dst)
                found.append(dst)
    return found


def checker(rgba, size=256):
    h, w = rgba.shape[:2]
    k = size / max(h, w)
    im = Image.fromarray(rgba).resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS)
    bg = Image.new("RGB", (size, size), (200, 200, 200))
    px = bg.load()
    for y in range(size):
        for x in range(size):
            if (x // 16 + y // 16) % 2:
                px[x, y] = (150, 150, 150)
    bg.paste(im, ((size - im.width) // 2, (size - im.height) // 2), im)
    return bg


def run(project: Path, source: Path | None = None, progress=None):
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    assets = {a["id"]: a for a in plan.get("assets", [])}
    A = project / "assets"
    inbox, cut, review = A / "inbox", A / "cut", A / "review"
    for d in (cut, review):
        d.mkdir(parents=True, exist_ok=True)
    if source:
        gather(Path(source), inbox)
    files = [p for p in inbox.glob("*") if p.suffix.lower() in IMG_EXT] if inbox.exists() else []
    by_id, unmatched = {}, []
    for p in sorted(files, key=lambda p: p.stat().st_mtime):  # newest wins when two files match
        n = norm(p.name)
        if n in assets:
            by_id[n] = p
        else:
            unmatched.append(p.name)
    idx_path = A / "index.json"
    old = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {}
    index = {}
    total = len(assets)
    for i, (aid, a) in enumerate(assets.items()):
        if progress:
            progress(i, total, aid)
        p = by_id.get(aid)
        if not p:
            index[aid] = {"status": "missing", "kind": a.get("kind"), "issues": ["no image with this name yet"]}
            continue
        h = file_hash(p)
        if old.get(aid, {}).get("hash") == h and old[aid]["status"] != "missing":
            index[aid] = old[aid]
            continue
        rec = {"kind": a.get("kind"), "source": p.name, "hash": h, "issues": []}
        if a.get("kind") == "bg":
            im = Image.open(p).convert("RGB")
            w, hh = im.size
            if w < 1280:
                rec["issues"].append(f"low resolution ({w}x{hh}); 1920 wide or more looks best")
            if abs(w / hh - 16 / 9) > 0.08:
                rec["issues"].append(f"not 16:9 ({w}x{hh}); it will be cropped to fill the frame")
            im.save(A / f"{aid}.jpg", quality=92)
            (A / f"{aid}.png").unlink(missing_ok=True)  # an old stand-in (placeholder_art) must never win over the real image
            im.thumbnail((256, 256))
            im.save(review / f"{aid}.png")
            rec.update(method="background", size=[w, hh])
        else:
            rgba, info = cutout.make_cutout(p)
            rec.update(method=info.get("method"), size=info.get("size"), coverage=info.get("coverage"))
            rec["issues"] += info["issues"]
            if rgba is None:
                rec["status"] = "failed"
                index[aid] = rec
                continue
            Image.fromarray(rgba).save(cut / f"{aid}.png")
            checker(rgba).save(review / f"{aid}.png")
        rec["status"] = "warn" if rec["issues"] else "ok"
        index[aid] = rec
    idx_path.write_text(json.dumps(index, indent=1), encoding="utf-8")
    counts = {k: sum(1 for r in index.values() if r["status"] == k) for k in ("ok", "warn", "failed", "missing")}
    return {"counts": counts, "total": total, "unmatched": unmatched, "index": index}


if __name__ == "__main__":
    import sys
    r = run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
    print(r["counts"], "of", r["total"], "| unmatched files:", r["unmatched"])
    for aid, rec in r["index"].items():
        print(f"  {rec['status']:7} {aid:28} {rec.get('method') or '':20} {'; '.join(rec['issues'])}")
