"""Draw simple stand-in images for every asset in a plan (free, local), so the engine can be previewed before the
real images exist. Backgrounds go to assets/, cutouts to assets/cut/ (transparent, trimmed). Real images replace
them later with the same file names. usage: python placeholder_art.py <project_dir>"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

WORLD = {  # ground, sky (from the EDIT-DIRECTOR colour worlds)
    "EDEN": ("#5E9A55", "#C6E2E8"), "EXILE": ("#7D8C6A", "#B9BFA8"), "PAPER": ("#EFEFEC", "#EFEFEC"),
    "DESERT": ("#C79A52", "#E8D2A8"), "CURSE": ("#8E2F27", "#3A1512"), "COSMOS": ("#1A2440", "#0B1020"),
    "GLORY": ("#38A649", "#FFF4D6")}
INK = (26, 26, 26, 255)


def bg(path, world, grid=False):
    W, H = 2400, 1350
    g, s = WORLD.get(world, WORLD["PAPER"])
    im = Image.new("RGB", (W, H), s)
    d = ImageDraw.Draw(im)
    if grid:
        im = Image.new("RGB", (W, H), "#EDEDEA")
        d = ImageDraw.Draw(im)
        for x in range(0, W, 60):
            d.line([(x, 0), (x, H)], fill="#DCDCD8", width=2)
        for y in range(0, H, 60):
            d.line([(0, y), (W, y)], fill="#DCDCD8", width=2)
    else:
        top = Image.new("RGB", (W, H), s)
        for y in range(H):  # soft sky gradient
            k = y / H
            d.line([(0, y), (W, y)], fill=tuple(int(c * (1 - 0.25 * k) + 255 * 0.25 * k) for c in top.getpixel((0, 0))))
        d.ellipse([-400, 760, 1500, 1700], fill="#7FB36E")
        d.ellipse([900, 820, 3000, 1800], fill="#6AA35C")
        d.rectangle([0, int(H * 0.86), W, H], fill=g)
        for x, y, r in [(300, 600, 160), (2000, 560, 200), (1500, 650, 120)]:
            d.ellipse([x - r, y - r, x + r, y + r], fill="#4F8A47", outline=INK, width=8)
            d.rectangle([x - 18, y + r - 20, x + 18, int(H * 0.87)], fill="#7A5230", outline=INK, width=6)
        im = im.filter(ImageFilter.GaussianBlur(2))
    im.save(path)


def figure(path):
    """Our own placeholder character: round head, short hair line, robe, thick outline (not the channel's bowl head)."""
    W, H = 600, 1300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = [(170, 420), (430, 420), (520, 1260), (80, 1260)]
    d.polygon(body, fill=(250, 248, 244, 255), outline=INK, width=14)
    d.rounded_rectangle([120, 430, 480, 520], radius=40, fill=(216, 210, 205, 255), outline=INK, width=12)
    d.ellipse([170, 80, 430, 380], fill=(250, 248, 244, 255), outline=INK, width=14)
    d.arc([190, 70, 420, 260], 200, 340, fill=INK, width=18)
    d.rectangle([280, 360, 320, 430], fill=(250, 248, 244, 255))
    d.line([(150, 600), (60, 900)], fill=INK, width=14)
    d.line([(450, 600), (560, 860)], fill=INK, width=14)
    im.crop(im.getbbox()).save(path)


def tree(path):
    W, H = 1400, 1600
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(620, 1600), (780, 1600), (760, 700), (640, 700)], fill=(122, 82, 48, 255), outline=INK, width=14)
    for x, y, r in [(700, 450, 360), (430, 620, 260), (980, 620, 260), (700, 760, 280)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 244, 236, 255), outline=INK, width=14)
    im.crop(im.getbbox()).save(path)


def fruit(path):
    im = Image.new("RGBA", (500, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([40, 90, 460, 500], fill=(206, 48, 40, 255), outline=INK, width=14)
    d.line([(250, 100), (270, 20)], fill=INK, width=14)
    d.ellipse([270, 20, 400, 90], fill=(90, 160, 70, 255), outline=INK, width=10)
    im.crop(im.getbbox()).save(path)


def generic(path, kind):
    im = Image.new("RGBA", (700, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 680, 680], radius=80, fill=(245, 240, 230, 255), outline=INK, width=16)
    d.line([(120, 350), (580, 350)], fill=INK, width=12)
    im.save(path)


def make(project: Path):
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    worlds = {}
    for s in plan["scenes"]:
        for L in s.get("layers", []):
            worlds.setdefault(L["asset"], s.get("world", "PAPER"))
    (project / "assets" / "cut").mkdir(parents=True, exist_ok=True)
    made = []
    for a in plan.get("assets", []):
        aid, kind = a["id"], a.get("kind")
        if kind == "bg":
            p = project / "assets" / f"{aid}.png"
            if not p.exists() and not any((project / "assets" / f"{aid}{e}").exists() for e in (".jpg", ".webp")):  # never shadow a real image
                bg(p, worlds.get(aid, "PAPER"), grid=("grid" in aid or "board" in aid or worlds.get(aid) == "PAPER"))
                made.append(p.name)
        else:
            p = project / "assets" / "cut" / f"{aid}.png"
            if p.exists():
                continue
            if kind == "ch":
                figure(p)
            elif "tree" in aid:
                tree(p)
            elif any(k in aid for k in ("apple", "fruit", "fig")):
                fruit(p)
            else:
                generic(p, kind)
            made.append(p.name)
    return made


def make_missing(project: Path):
    """Stand-ins for assets that have no image in assets/inbox yet. They go into the inbox like real images,
    so a real image dropped later (newer file, same name) simply wins."""
    import re
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    inbox = project / "assets" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    have = {re.sub(r"[^a-z0-9]+", "-", p.stem.lower()).strip("-") for p in inbox.iterdir()}
    worlds = {}
    for s in plan["scenes"]:
        for L in s.get("layers", []):
            worlds.setdefault(L["asset"], s.get("world", "PAPER"))
    n = 0
    for a in plan.get("assets", []):
        aid = a["id"]
        if aid in have:
            continue
        p = inbox / f"{aid}.png"
        if a.get("kind") == "bg":
            bg(p, worlds.get(aid, "PAPER"), grid=("grid" in aid or "board" in aid or worlds.get(aid) == "PAPER"))
        elif a.get("kind") == "ch":
            figure(p)
        elif "tree" in aid:
            tree(p)
        elif any(k in aid for k in ("apple", "fruit", "fig")):
            fruit(p)
        else:
            generic(p, a.get("kind"))
        n += 1
    return n


if __name__ == "__main__":
    print("made:", make(Path(sys.argv[1])))
