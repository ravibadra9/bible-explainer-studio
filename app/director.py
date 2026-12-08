"""Visual Director (Phase 2) — script.md -> plan.json + image prompts, driven by data, not by an agent's taste.

    .venv/Scripts/python -I app/director.py projects/<name> [--opening pov_drop] [--copy-assets] [--format argument]

Brain = data/visual_grammar.json (what the 10 references show for each kind of sentence + our "beat them" recipe,
zones, targets) + data/vg/lexicon.json (spoken word -> picture). Every agent gets the same plan from the same script.

Steps (docs/VISUAL_GRAMMAR.md §10):
 1. script -> scenes (one per script line, long lines split at ", and/but/…"; same split as the older builders, so a
    voice made before stays in the never-pay-twice cache);
 2. each scene -> sentence types (main + second) from regex hints, lexicon hits and the type priority;
 3. theme pass: people / places / objects / numbers of the whole script, chapter icons, motifs;
 4. shots: a held painting until the place, time or chapter changes (or the hold gets too long);
 5. per scene: hero, 1-4 NAMED props entering on their word (icons only when nothing is named), text device from the
    type's recipe (variety rules of app/planfile.py respected), SFX on every entrance, camera, grade;
 6. placement in fixed zones (hero left / text right / prop row / logo + top no-go) with a box solver;
 7. assets: reuse every cut-out that already exists in projects/*/assets (0 credits), prompts for the rest;
 8. outputs: plan.json, prompts.csv, director/theme.json, director/decisions.md; then run app/density.py.
Nothing here is paid and nothing renders."""
import argparse, copy, csv, json, re, shutil, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAMMAR = json.loads((ROOT / "data" / "visual_grammar.json").read_text(encoding="utf-8"))
LEX = json.loads((ROOT / "data" / "vg" / "lexicon.json").read_text(encoding="utf-8"))
WPS = 165 / 60  # words per second (narrator)
MAX_WORDS = 26

# ---------------------------------------------------------------- style blocks (docs/STYLE_PROMPT_EXAMPLES.md)
CH_STYLE = ("Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick "
            "outer contour and finer inner line weight, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel "
            "shading (#D6CECC) in fabric folds and shadows, semi-realistic adult proportions, minimalist sculpted face with "
            "expressive brow ridge, horizontal slit eyelids, clean inked nose bridge and beard/jaw contour (no cartoon pupils or "
            "oversized eyeballs), crisp layered clothing drapery, high-contrast monochrome cut-out look.")
PROP_STYLE = ("Editorial 2D graphic-novel explainer prop illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with "
              "thick outer contour and crisp inner detail lines, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone "
              "cel shading (#D6CECC), sharp angular shadow planes, high-contrast cut-out look")
BG_STYLE = ("Atmospheric 2D painterly explainer background, soft gouache and watercolour brushwork, muted warm or moody cinematic "
            "palette, strong aerial depth haze in the distance, NO black ink outlines on background objects so foreground inked "
            "characters pop cleanly, eye-level camera, open uncluttered lower-third ground space, calm left third and calm upper "
            "right area for titles. No people, no animals unless requested, no text, no letters, no watermark. 16:9 wide.")
SCREEN = ("Isolated single subject, centred, full subject visible with a clean margin from left, top and right edges, on a "
          "perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, "
          "no floor, no gradient, no other objects, even lighting. No text.")

STOP = set("""a an the and or but so of to in on at by for with from into onto over under as is are was were be been being it its
this that these those he she they we you i me him her them us his hers their our your my not no yes do does did done have has had
will would can could should may might must shall just only also very then than there here what who whom which when where why how
all any some every each one more most much many such own same other into about after before again because if while until up down
out off now even still yet ever never let lets let's s t don't didn't isn't wasn't that's it's he's she's here's there's what's
i'll i'm i've we'll we're you're you'll they're doesn't can't won't wouldn't""".split())
NUM_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12,
             "forty": 40, "fifty": 50, "hundred": 100, "thousand": 1000, "million": 1000000, "billion": 10 ** 9}
EMO_WORDS = {"afraid": "dark", "fear": "dark", "terrified": "dark", "troubled": "night", "angry": "red", "furious": "red",
             "rage": "red", "weep": "night", "wept": "night", "tears": "night", "sad": "night", "grief": "night", "alone": "night",
             "despair": "dark", "shame": "dark", "blood": "red", "death": "dark", "joy": "glow", "glory": "glow", "hope": "glow",
             "love": "glow", "peace": "glow", "agony": "red", "anguish": "red", "lonely": "night", "dark": "dark"}
ACT_WORDS = set("""walk walked walks run ran runs fled flee fight fought build built kill killed kills cross crossed eat ate throw threw
fell fall falls lying lie lay kneel knelt pray prayed prays praying rose rise rises climb climbed carry carried break broke broken
pour poured wash washed write wrote strike struck bow bowed open opened shut sail sailed swallow swallowed nail nailed hang hung
die died dies born send sent took take takes gave give gives held hold holds stood stand sat sit grabbed grab ask asked asks""".split())
VERBS_POSE = [("face down", "prostrate"), ("lying", "prostrate"), ("pray", "praying"), ("kneel", "kneeling"), ("teach", "teaching"), ("point", "pointing"), ("weep", "weeping"),
              ("wept", "weeping"), ("cry", "weeping"), ("run", "running"), ("fled", "running"), ("sit", "sitting"), ("sat", "sitting"),
              ("walk", "walking"), ("wrestl", "fighting"), ("fight", "fighting"), ("look", "looking-up"), ("cross", "cross"),
              ("risen", "risen"), ("rose", "risen"), ("arms", "arms-open")]
SFX_POP = ["pop", "click", "swoosh_up", "whoosh_soft", "tick", "ding", "sparkle", "boing"]
SFX_FOR = {"sword": "sword_ring", "coin": "coin", "stone": "stone_roll", "nail": "hammer_clang", "hammer": "hammer_clang",
           "torch": "flame_whoosh", "fire": "flame_whoosh", "storm": "thunder", "crowd": "crowd_shout", "scroll": "paper_snap",
           "papyrus": "paper_snap", "bible": "page_turn", "god": "magic", "dove": "magic", "heart": "heartbeat", "skull": "thud",
           "chain": "hammer_clang", "glass": "glass", "dice": "click", "cross": "thud", "tomb": "stone_roll", "tablets": "stone_roll"}
FG_FOR = {"EDEN": "pr-fg-reeds-01", "DESERT": "pr-fg-rock-mounds-01", "COSMOS": "pr-fg-olive-branch-01", "PAPER": "pr-fg-bookshelf-01",
          "CURSE": "pr-fg-crowd-heads-01", "EXILE": "pr-fg-reeds-01"}
FX_FOR = {"COSMOS": ("stars", 0.12, 0.5), "GLORY": ("rays", 0.45, 1.0), "EXILE": ("clouds", 0.1, 1.0), "CURSE": ("clouds", 0.1, 1.0)}
CAMERAS = ["push_in", "pan_lr", "pull_out", "push_in", "pan_rl", "tilt_up", "drift"]
DEVICE_REFS = {"label": "R4/V1", "verse_card": "RA/R3", "bubble": "R1/R4", "numbered": "V1/V8", "checklist": "R4", "stack": "R1/R4",
               "keyword": "R1", "quiet": "R10/V5", "caption_bar": "V8", "equation": "RA/V1", "branch": "V5", "quote_badge": "V8",
               "number": "R4/V9", "count_tiles": "V1", "date_stamp": "ours", "word_study": "V9", "emote": "R1/R3", "big_word": "R4",
               "subscribe": "R10", "recap": "V7", "pov": "ours", "compare": "ours", "ui": "V7", "orbit": "V8", "map_inset": "ours"}


# ================================================================ helpers
def words_of(t):
    return re.findall(r"[A-Za-z0-9']+", t)


def stem(w):
    w = w.lower().strip("'")
    for suf in ("ies", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:28] or "thing"


def library_index():
    """Every image that already exists in any project (id -> path). Reusing these costs 0 credits."""
    idx = {}
    for p in sorted((ROOT / "projects").glob("*/assets/cut/*.png")):
        idx.setdefault(p.stem, p)
    for p in sorted((ROOT / "projects").glob("*/assets/*.jpg")):
        idx.setdefault(p.stem, p)
    return idx


# ================================================================ 1. script -> scenes
def split_long(t):
    if len(words_of(t)) <= MAX_WORDS or t.lstrip().startswith(("“", '"')):
        return [t]
    cands = [m.start() for m in re.finditer(r", (and|but|because|so|which|though|then) ", t)]
    if not cands:
        return [t]
    mid = len(t) / 2
    c = min(cands, key=lambda i: abs(i - mid))
    return [t[:c + 1].strip(), t[c + 2:].strip()]


def parse_script(path: Path):
    src = path.read_text(encoding="utf-8")
    title = (re.search(r"^#\s*(.+?)\s*(\(|$)", src, re.M) or [None, path.parent.name])[1].strip()
    cast_line = re.search(r"Cast:\s*(.+)", src)
    cast_names = re.findall(r"\b([A-Z]{3,})\s*\(([^)]*)\)", cast_line.group(1)) if cast_line else []
    pron = []
    if "PRONUNCIATIONS:" in src:
        for ln in src.split("PRONUNCIATIONS:", 1)[1].splitlines():
            m = re.match(r"\s*-?\s*([^→=:]+?)\s*(?:→|->|=|:)\s*(.+)", ln)
            if m and len(m.group(1)) < 40:
                pron.append({"from": m.group(1).strip(), "to": m.group(2).strip()})
        src = src.split("PRONUNCIATIONS:", 1)[0]
    # two script formats: "=== ACT …" / "--- CLUE …" headings with plain lines, or "### Chapter n — Title" with
    # "- `s001` (SPEAKER): text" bullets (the skill's 1-minute format)
    if "===" in src:
        body = "===" + src.split("===", 1)[1]
    elif "###" in src:
        body = "###" + src.split("###", 1)[1]
    else:
        body = src
    out, chapters, ch = [], [], None
    for raw in body.splitlines():
        line = raw.strip().strip("`").strip()
        if not line or re.fullmatch(r"-{3,}|={3,}", line):
            continue
        if line.startswith(("===", "---", "###")):
            head = re.sub(r"\[[^\]]*\]|\([^)]*\)", "", line.strip("=-# ")).strip(" —-")
            head = re.sub(r"^(ACT \d+|Chapter \d+|UNIT \d+/\d+|CLUE \d+/\d+)\s*[—:-]*\s*", "", head, flags=re.I).strip() or f"Part {len(chapters) + 1}"
            if not chapters or line.startswith(("===", "###")) or re.search(r"CLUE|CHAPTER|UNIT", line.upper()):
                ch = f"c{len(chapters) + 1:02d}"
                chapters.append({"id": ch, "title": head.title()[:40]})
            continue
        bullet = re.match(r"^-\s*`?s\d+`?\s*\(([A-Z]+)\)\s*:\s*(.+)$", line)
        forced_spk = None
        if bullet:
            forced_spk, line = bullet.group(1), bullet.group(2).replace("`", "")
        elif line.startswith(("#", "- ", "AUTO-SETTINGS", "**")) or re.match(r"^\d+\.\s", line) or ch is None:
            continue
        cues = re.findall(r"\[\[([^\]]*)\]\]", line)
        text = re.sub(r"\s+", " ", re.sub(r"\[\[[^\]]*\]\]", "", line)).strip()
        if not words_of(text):
            continue
        m = re.match(r'^([A-Z][A-Z]+):\s*["“](.*)["”]$', text)
        if forced_spk:
            spk = forced_spk
        elif m:
            spk, text = m.group(1), m.group(2)
        elif text.startswith(('"', "“")):
            spk = "VERSE"
        else:
            spk = "NARRATOR"
        ref = next((re.sub(r"^(QUOTE|PILL|VERSE)\s*:\s*", "", c) for c in cues if re.match(r"(QUOTE|PILL|VERSE)\s*:", c)), "")
        parts = split_long(text) if spk == "NARRATOR" else [text]
        for j, p in enumerate(parts):
            out.append({"text": p, "speaker": spk, "chapter": ch, "cues": [f"[[{c}]]" for c in cues] if j == 0 else [],
                        "ref": ref if j == 0 else "", "pause": 0.8 if any(c.startswith("PAUSE") for c in cues) and j == len(parts) - 1 else 0,
                        "mood": next((c.split(":", 1)[1].strip() for c in cues if c.startswith("MOOD:")), "") if j == 0 else ""})
    return {"title": title, "cast": cast_names, "chapters": chapters, "scenes": out, "pron": pron}


# ================================================================ 2. types
HINTS = {k: [re.compile(p, re.I) for p in v if not p.startswith(("first ", "proper", "concrete", "fallback"))]
         for k, v in GRAMMAR["type_detector_hints"].items() if not k.startswith("_")}
PRIORITY = GRAMMAR["type_priority"]


def find_objects(text):
    """Lexicon objects named in the text, in spoken order: (obj, anchor_word)."""
    low = text.lower()
    ws = words_of(text)
    hits = []
    for ob in LEX["objects"]:
        for w in ob["words"]:
            if " " in w or "'" in w:
                i = low.find(w)
                if i >= 0:
                    anchor = next((x for x in ws if x.lower() in w.split()[-1] or w.split()[-1].startswith(stem(x))), None)
                    hits.append((i, ob, anchor or w.split()[0]))
                    break
            else:
                hit = next(((k, x) for k, x in enumerate(ws) if stem(x) == w or x.lower() in {w + e for e in ("s", "es", "ed", "d", "ing", "er", "ers")}
                            or (len(w) >= 6 and stem(x).startswith(w))), None)
                if hit:
                    hits.append((low.find(hit[1].lower()), ob, hit[1]))
                    break
    seen, out = set(), []
    for _, ob, a in sorted(hits, key=lambda h: h[0]):
        if ob["id"] not in seen:
            seen.add(ob["id"])
            out.append((ob, a))
    return out


def find_people(text, people):
    hits = []
    for p in people:
        m = re.search(r"\b" + re.escape(p["name"]) + r"\b(?!\s*\d)", text)
        if m:
            hits.append((m.start(), p, m.group(0)))
    return [(p, a) for _, p, a in sorted(hits, key=lambda h: h[0])]


def find_places(text):
    for pl in LEX["places"]:
        for w in pl["words"]:
            m = re.search(r"\b" + re.escape(w) + r"", text, re.I)
            if m:
                return pl, words_of(text[m.start():])[0]
    return None, None


def numbers_in(text):
    out = []
    text = re.sub(r"\b[A-Z][a-z]+\s+\d+(:\d+)?(-\d+)?", " ", text)  # Psalm 22, John 14:28 are references, not amounts
    for w in words_of(text):
        if re.fullmatch(r"\d[\d,]*", w):
            out.append((w, w))
        elif w.lower() in NUM_WORDS:
            out.append((w, w.upper()))
    return out


def detect_types(sc, idx, cum_words, people):
    t, found = sc["text"], set()
    if sc["speaker"] == "VERSE":
        found.add("VERSE")
    elif sc["speaker"] != "NARRATOR":
        found.add("DIAL")
    if cum_words < 90:
        found.add("HOOK")
    for k, regs in HINTS.items():
        if k in ("HOOK", "VERSE") or k in found:
            continue
        if any(r.search(t) for r in regs):
            found.add(k)
    if "NUM" in found and not numbers_in(t):
        found.discard("NUM")
    if find_people(t, people):
        found.add("PER")
    if find_places(t)[0]:
        found.add("PLACE")
    if find_objects(t):
        found.add("OBJ")
    lw = {w.lower() for w in words_of(t)}
    if lw & set(EMO_WORDS):
        found.add("EMO")
    if lw & ACT_WORDS:
        found.add("ACT")
    if not found:
        found.add("CLAIM")
    order = [p for p in PRIORITY if p in found]
    return order[:2] if order else ["CLAIM"]


# ================================================================ 3. theme pass
def theme_pass(script, people):
    sc = script["scenes"]
    objs, pers, places, nums = Counter(), Counter(), Counter(), []
    by_ch = defaultdict(Counter)
    for s in sc:
        for ob, _ in find_objects(s["text"]):
            objs[ob["id"]] += 1
            by_ch[s["chapter"]][ob["id"]] += 1
        for p, _ in find_people(s["text"], people):
            pers[p["name"]] += 1
        pl, _ = find_places(s["text"])
        if pl:
            places[pl["id"]] += 1
        nums += [n for n, _ in numbers_in(s["text"])]
    icons = {c: (cnt.most_common(1)[0][0] if cnt else "pr-god-crown-emblem-01") for c, cnt in by_ch.items()}
    ch_objs = {c: [o for o, _ in cnt.most_common(6)] for c, cnt in by_ch.items()}
    prot = defaultdict(Counter)
    cast = {n.upper() for n, _ in script["cast"]}
    bible = Counter()
    for s in sc:
        for p, _ in find_people(s["text"], people):
            if "(modern)" not in p["sheet"] and p["name"].upper() not in cast:
                prot[s["chapter"]][p["name"]] += 1
                bible[p["name"]] += 1
    pers = bible
    cast_prot = defaultdict(Counter)
    for s in sc:
        for p, _ in find_people(s["text"], people):
            if p["name"].upper() in cast:
                cast_prot[s["chapter"]][p["name"]] += 1
    known = {w for o in LEX["objects"] for w in o["words"]} | {w.lower() for p in LEX["places"] for w in p["words"]} | {p["name"].lower() for p in people}
    unmapped = Counter()
    for s in sc:
        for w in words_of(s["text"]):
            lw = stem(w)
            if len(lw) > 3 and lw not in STOP and lw not in known and not any(lw.startswith(k) for k in known if len(k) >= 5) and not w[0].isupper():
                unmapped[lw] += 1
    return {"unmapped_words": [w for w, c in unmapped.most_common(30) if c >= 2],
            "objects": dict(objs.most_common()), "people": dict(pers.most_common()), "places": dict(places.most_common()),
            "numbers": nums, "chapter_icons": icons, "video_protagonist": bible.most_common(1)[0][0] if bible else None, "cast_protagonist": {c: v.most_common(1)[0][0] for c, v in cast_prot.items()}, "chapter_objects": ch_objs, "protagonist": {c: (v.most_common(1)[0][0] if not pers or v.most_common(1)[0][1] >= 2 * v.get(pers.most_common(1)[0][0], 0)
                                      else pers.most_common(1)[0][0]) for c, v in prot.items()}, "motif": objs.most_common(1)[0][0] if objs else None}


# ================================================================ device picker (variety rules of app/planfile.py)
class Picker:
    def __init__(self, minutes):
        self.seq, self.kw, self.total = [], 0, 0
        self.sig_cap = max(3, int(2.5 * minutes * 0.8))
        self.sig_used = 0
        self.chapter_used = set()

    def ok(self, style):
        if style == "label":
            return True
        if len(self.seq) >= 2 and self.seq[-1] == style and self.seq[-2] == style:
            return False
        if style == "keyword" and self.kw + 1 > 0.2 * max(12, self.total + 1):
            return False
        return True

    def pick(self, options):
        fresh = [o for o in options if o not in self.chapter_used]  # a chapter needs >= 5 kinds of device
        for o in fresh + [o for o in options if o not in fresh]:
            if self.ok(o):
                return o
        return options[-1]

    def chapter(self, ch):
        if ch != getattr(self, "_ch", None):
            self._ch, self.chapter_used = ch, set()

    def note(self, style):
        self.chapter_used.add(style)
        self.total += 1
        self.kw += style == "keyword"
        if style != "label":
            self.seq.append(style)


SIGNATURE = {"date_stamp", "map_inset", "clock", "morph", "choice", "mascot", "recap", "golden_thread", "myth_bible", "compare",
             "artifact", "guess", "pov", "hidden_lamp"}
CARDS = {"golden_thread", "myth_bible", "compare", "artifact", "guess", "choice", "recap", "map_inset", "clock", "pov"}


def key_phrase(text, n=2):
    allw = words_of(text)
    ws = [w for i, w in enumerate(allw) if w.lower() not in STOP and len(w) > 2 and (i > 0 or len(allw) < 4)]
    caps = [w for w in ws if w[0].isupper()]
    ranked = sorted(ws, key=lambda w: (-(w in caps), -len(w)))[:n]
    order = [w for w in ws if w in ranked][:n]
    return " ".join(order).upper() or text.split()[0].upper(), (order[0] if order else words_of(text)[0])


def short(t, n=40):
    """The question part of a line (if any), cut at a word boundary."""
    qs = re.findall(r"[^.?!]*\?", t)
    t = (qs[-1] if qs else t).strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0] + "…"


def list_items(text):
    body = re.split(r":", text, 1)[-1]
    parts = [p.strip(" .!?") for p in re.split(r",|\band\b|\bor\b", body) if p.strip(" .!?")]
    items = [" ".join(w for w in words_of(p) if w.lower() not in STOP)[:22] for p in parts]
    items = [i for i in items if i][:5]
    return items if len(items) >= 2 else []


# ================================================================ main director
class Director:
    def __init__(self, proj: Path, opening=None, fmt=None):
        self.proj = proj
        self.script = parse_script(proj / "script.md")
        self.lib = library_index()
        self.people = list(LEX["people"])
        for name, desc in self.script["cast"]:
            if name not in ("NARRATOR", "VERSE") and not any(p["name"].upper() == name for p in self.people):
                self.people.append({"name": name.title(), "sheet": f"{name.title()}, {desc}", "poses": []})
        self.theme = theme_pass(self.script, self.people)
        self.words_total = sum(len(words_of(s["text"])) for s in self.script["scenes"])
        self.minutes = self.words_total / 165
        self.pick = Picker(self.minutes)
        self.assets = {}
        self.decisions = []
        self.fmt = fmt or ("argument" if re.search(r"\bargument\b", (proj / "script.md").read_text(encoding="utf-8")[:2000]) else "journey")
        self.opening = opening or self.choose_opening()
        self.sfx_turn = 0
        self.cam_turn = 0
        self.subscribed = False
        self.last_opener = None
        self.carry = []
        self.last_interrupt = 0
        self.recent, self.shot_i = {}, 0

    # ---------------------------------------------------------- assets
    def use_asset(self, aid, kind, draw="", accent="", real_height=None, person=None):
        if aid in self.assets or aid.startswith(("bg-builtin-", "fx-builtin-")):
            return aid
        a = {"kind": kind, "cutout": kind in ("ch", "pr")}
        if real_height:
            a["real_height"] = real_height
        if aid in self.lib:
            a["reused"] = True
            a["source"] = str(self.lib[aid].relative_to(ROOT)).replace("\\", "/")
            a["prompt"] = f"(reused image: {a['source']})"
        elif kind == "ch":
            a["prompt"] = f"{CH_STYLE} {person or draw}, {draw if person else ''} full body, facing three-quarter right. {SCREEN}".replace(" ,", ",")
        elif kind == "pr":
            acc = f", ONE accent colour: {accent}" if accent else ""
            a["prompt"] = f"{PROP_STYLE}{acc}. Single {draw}, simple readable silhouette, three-quarter view. {SCREEN}"
        elif kind == "bg":
            a["prompt"] = f"{draw}. {BG_STYLE}"
            a["floor_y"] = 0.88
        a["batch"] = 1
        self.assets[aid] = a
        return aid

    def person_asset(self, p, text):
        low = text.lower()
        pose = next((v for k, v in VERBS_POSE if k in low), None)
        for pid in p["poses"]:
            if pose and pose in pid:
                return self.use_asset(pid, "ch", person=p["sheet"], draw=pose)
        if p["poses"] and (not pose or pose in ("looking-up", "arms-open")):
            return self.use_asset(p["poses"][0], "ch", person=p["sheet"], draw="standing")
        aid = f"ch-{slug(p['name'])}-{pose or 'standing'}-01"
        if p["poses"] and aid not in self.lib:
            return self.use_asset(p["poses"][0], "ch", person=p["sheet"], draw="standing")
        return self.use_asset(aid, "ch", person=p["sheet"], draw=(pose or "standing").replace("-", " "))

    def presenter(self, pose="explain"):
        return self.use_asset(f"ch-presenter-{pose}-01", "ch", person="our friendly storyteller presenter in a deep teal robe with a mustard-yellow sash", draw=pose)

    def choose_opening(self):
        used = set()
        title = self.script["title"].strip().lower()
        for p in (ROOT / "projects").glob("*/plan.json"):
            if p.parent == self.proj:
                continue
            try:
                m = json.loads(p.read_text(encoding="utf-8")).get("meta", {})
            except Exception:  # noqa: BLE001
                continue
            if (m.get("title") or "").strip().lower() != title and m.get("opening"):
                used.add(m["opening"])
        first = self.script["scenes"][0]["text"]
        pref = []
        if numbers_in(first):
            pref.append("number_hook")
        if first.strip().endswith("?"):
            pref.append("question_slam")
        if find_places(first)[0]:
            pref.append("pov_drop")
        if find_objects(first):
            pref.append("object_reveal")
        pref += ["question_slam", "number_hook", "object_reveal", "quote_open", "myth_hook", "cold_open", "pov_drop"]
        return next((o for o in pref if o not in used), "cold_open")

    def fresh(self, aid, gap=4):
        """A filler symbol may come back only after `gap` shots (no recycled props)."""
        return self.shot_i - self.recent.get(aid, -99) > gap

    # ---------------------------------------------------------- shots
    def plan_shots(self):
        sc = self.script["scenes"]
        shots, cur, cum = [], None, 0
        place = None
        for k, s in enumerate(sc):
            n = len(words_of(s["text"]))
            s["types"] = detect_types(s, k, cum, self.people)
            pl, _ = find_places(s["text"])
            first3 = cum < 165 * 3
            hold_max = 18 if first3 else 30  # words: ~6.5 s in the first 3 min, ~11 s later
            new = (cur is None or s["chapter"] != cur["chapter"] or (pl and pl["id"] != place)
                   or cur["words"] + n > hold_max * (2 if s["types"][0] in ("VERSE", "LIST") else 1)
                   or (s["types"][0] in ("LINK", "CTA") and cur["words"] > 6)
                   or (s["types"][0] == "HOOK" and k > 0 and cur["words"] >= 8))
            interrupt = (cum - self.last_interrupt > 165 * 1.2 and s["types"][0] in ("CLAIM", "ARG", "CAUSE", "LINK", "Q", "CON")
                         and s["speaker"] == "NARRATOR" and cur is not None and s["chapter"] == cur["chapter"] and k > 3)
            new = new or interrupt
            if new:
                if pl:
                    place = pl["id"]
                cur = {"k0": k, "ks": [], "words": 0, "chapter": s["chapter"], "place": place, "interrupt": interrupt}
                if interrupt:
                    self.last_interrupt = cum
                shots.append(cur)
            cur["ks"].append(k)
            cur["words"] += n
            cum += n
            s["t0"] = (cum - n) / WPS
        return shots

    def shot_background(self, shot, prev_bg):
        sc = [self.script["scenes"][k] for k in shot["ks"]]
        main = sc[0]["types"][0]
        place = next((p for p in LEX["places"] if p["id"] == shot["place"]), None)
        if (main in ("LINK",) or shot.get("interrupt")) and prev_bg:
            return prev_bg, "PAPER", True
        if any("GOD" in s["types"] for s in sc) and not place:
            return "bg-builtin-glory", "GLORY", False
        if main in ("WORD", "NUM", "LIST", "ARG", "CAUSE", "CTA") and not place:
            return ("bg-builtin-grid" if main in ("NUM", "LIST", "WORD") else "bg-builtin-library"), "PAPER", False
        if place:
            aid = self.use_asset(place["id"], "bg", draw=place["draw"])
            return aid, place["world"], False
        return (prev_bg or "bg-builtin-desk"), "PAPER", False

    # ---------------------------------------------------------- sfx / camera helpers
    def sfx_for(self, name):
        for k, v in SFX_FOR.items():
            if k in name:
                return v
        self.sfx_turn += 1
        return SFX_POP[self.sfx_turn % len(SFX_POP)]

    def camera(self, same_bg):
        self.cam_turn += 1
        mv = CAMERAS[self.cam_turn % len(CAMERAS)]
        c = {"move": mv, "amount": 1.06}
        if same_bg:
            z = [1.3, 1.6, 1.2][self.cam_turn % 3]
            c["frame"] = {"x": [0.42, 0.58, 0.5][self.cam_turn % 3], "y": 0.55, "zoom": z}
        return c

    # ---------------------------------------------------------- text devices
    def text_for(self, s, types, k, hero_x, has_hero, opening_scene):
        t, main = s["text"], types[0]
        ws = words_of(t)
        tx, ty = ((0.32 if hero_x > 0.5 else 0.7), 0.22) if has_hero else (0.5, 0.2)
        out = []

        def add(style, **kw):
            self.pick.note(style)
            out.append(dict({"style": style}, **kw))

        if opening_scene:
            phrase, anchor = key_phrase(t, 3)
            op = self.opening
            if op == "number_hook" and numbers_in(t):
                add("number", text=numbers_in(t)[0][1], at_word=0, sub=phrase.title(), x=tx, y=0.3)
            elif op == "question_slam":
                add("big_word", text=phrase.split()[0][:6] + "?", at_word=0, tone="orange", anim="slam_big", x=0.5, y=0.6)
            elif op == "pov_drop":
                pl, _ = find_places(t)
                add("pov", text=(pl["draw"] if pl else phrase).upper()[:28], at_word=0, sub="You are here", y=0.5)
            elif op == "quote_open":
                add("quote_badge", text=t[:60], at_word=0, x=tx, y=0.3)
            else:
                add("keyword", text=phrase, at_word=0, x=tx, y=ty, anim="slam")
            return out
        if main == "VERSE":
            hl = sorted([w for w in ws if w.lower() not in STOP], key=len, reverse=True)[:2]
            add("verse_card", text=t.strip('"“”'), at_word=0, ref=s.get("ref") or "", x=(0.3 if hero_x > 0.5 else 0.72) if has_hero else 0.5, y=0.42, highlight=hl)
        elif main == "DIAL":
            st = self.pick.pick(["bubble", "quote_badge", "quiet"])
            if st == "bubble":
                add("bubble", text=t[:90], at_word=0, x=min(0.8, hero_x + 0.22), y=0.22, size="small")
            elif st == "quote_badge":
                add(st, text=short(t, 56), at_word=0, x=tx, y=0.3, rot=-3)
            else:
                add(st, text=short(t).upper(), at_word=0, tone="white", x=0.5 if len(short(t)) > 18 else tx, y=ty)
        elif main == "CTA" and re.search(r"subscri", t, re.I) and not self.subscribed:
            self.subscribed = True
            add("subscribe", text="Ask the hard questions with us.", at_word=next((w for w in ws if w.lower().startswith("subscri")), 0), y=0.86)
        elif main == "CTA" and re.search(r"comment|let me know|tell me", t, re.I):
            add("ui", text=key_phrase(t, 4)[0].title(), at_word=key_phrase(t)[1], shape="alert", sub="COMMENT BELOW", x=0.5, y=0.85)
        elif main == "NUM":
            n = numbers_in(t)
            after = ws[ws.index(n[0][0]) + 1] if n and n[0][0] in ws and ws.index(n[0][0]) + 1 < len(ws) else ""
            style = self.pick.pick(["number", "count_tiles"] if n and n[0][1].isdigit() and int(n[0][1].replace(",", "")) <= 12 else ["number"])
            if style == "count_tiles":
                add("count_tiles", text=after.upper(), to=int(n[0][1].replace(",", "")), at_word=n[0][0], x=tx, y=0.4)
            else:
                add("number", text=n[0][1], at_word=n[0][0], sub=after.lower(), x=tx, y=0.34)
        elif main == "LIST" and list_items(t):
            items = list_items(t)
            style = self.pick.pick(["numbered", "checklist", "stack"])
            iw = [words_of(i)[0] for i in items]
            if style == "stack":
                add("stack", text=" · ".join(items[:3]).upper(), at_word=iw[0], x=tx, y=0.42, build=True)
            else:
                add(style, text="", items=[i.upper() for i in items], item_words=iw, at_word=iw[0], x=tx, y=0.42)
        elif main == "TIME" and self.pick.sig_used < self.pick.sig_cap:
            phrase = " · ".join(w.upper() for w in ws if re.match(r"\d|year|day|night|morning|later|centur|AD|BC", w, re.I))[:30]
            self.pick.sig_used += 1
            add("date_stamp", text=phrase or key_phrase(t)[0], at_word=0, x=0.16, y=0.1)
        elif main == "Q":
            style = self.pick.pick(["quiet", "caption_bar", "keyword"])
            ph, an = key_phrase(t, 3)
            kw = {"quiet": dict(text=short(t).upper(), at_word=an, tone="white", y=0.18 if has_hero else 0.5, x=0.5 if len(short(t)) > 18 else tx),
                  "caption_bar": dict(text=short(t, 48).upper(), at_word=0, edge="top", tone="white"),
                  "keyword": dict(text=ph + "?", at_word=an, x=tx, y=ty)}[style]
            add(style, **kw)
            if has_hero:
                add("emote", text="?", at_word=an, x=hero_x + 0.1, y=0.14)
        elif main == "CON":
            m = re.search(r"\bnot\b(.+?)\bbut\b(.+)", t, re.I)
            if m:
                a, b = key_phrase(m.group(1), 1)[0], key_phrase(m.group(2), 1)[0]
                add("equation", text=a, shape="≠", items=[b], at_word=key_phrase(m.group(2), 1)[1], x=tx, y=ty)
            else:
                ph, an = key_phrase(t, 2)
                style = self.pick.pick(["stack", "keyword", "quiet"])
                add(style, text=ph, at_word=an, x=tx, y=ty, **({"tone": "red", "size": "small"} if style == "keyword" else {}))
        elif main == "WORD":
            q = re.search(r"[\"“']([^\"”']{2,20})[\"”']", t) or re.search(r"\b(Hebrew|Greek|Aramaic) (?:word )?(\w+)", t)
            mean = re.search(r"means? (?:\"|“)?([\w ]{2,24})", t)
            orig = (q.group(len(q.groups())) if q else key_phrase(t, 1)[0]).strip()
            st = self.pick.pick(["word_study", "equation", "stack"])
            if st == "equation" and mean:
                add(st, text=orig.upper(), shape="=", items=[mean.group(1).upper()], at_word=0, x=tx, y=ty)
            elif st != "word_study":
                add("stack", text=orig.upper(), at_word=0, x=tx, y=ty)
            else:
              add("word_study", text=orig, sub=(mean.group(1) if mean else "").strip(), trait=(mean.group(1) if mean else "").upper(),
                at_word=next((w for w in ws if w.lower() == orig.split()[0].lower()), 0), item_words=[ws[-1]], x=tx, y=0.42)
        elif main in ("ARG", "CAUSE", "CLAIM", "SUM", "GOD", "OBJ", "ACT", "EMO", "PLACE", "PER", "LINK", "HOOK", "CTA", "LIST", "TIME"):
            ph, an = key_phrase(t, 2)
            opts = {"ARG": ["quote_badge", "stack", "keyword", "caption_bar"], "CAUSE": ["branch", "stack", "equation"], "EMO": ["quiet", "stack", "caption_bar"],
                    "GOD": ["quiet", "stack", "caption_bar"], "LINK": [], "PER": [], "PLACE": [], "OBJ": [], "ACT": ["stack", "keyword", "quiet", "caption_bar"],
                    "SUM": ["stack", "caption_bar", "quiet"]}.get(main, ["stack", "keyword", "caption_bar", "quiet", "quote_badge"])
            if opts and (len(ws) >= 6 or main not in ("ACT",)):
                style = self.pick.pick(opts)
                if style == "quote_badge":
                    add(style, text=short(t, 56), at_word=0, x=tx, y=0.3, rot=-3)
                elif style == "branch":
                    parts = [key_phrase(p, 1)[0] for p in re.split(r"\b(?:because|so|therefore)\b", t, flags=re.I) if words_of(p)][:2]
                    add(style, text=parts[0] if parts else ph, items=parts[1:] or [ph], at_word=an, x=tx, y=0.5)
                elif style == "equation":
                    add(style, text=ph.split()[0], shape="=", items=[ph.split()[-1]], at_word=an, x=tx, y=ty)
                elif style == "big_word" and len(ph.split()[0]) <= 5:
                    add(style, text=ph.split()[0], tone="gold", anim="slam", at_word=an, y=0.6)
                elif style == "big_word":
                    add("stack", text=ph, at_word=an, x=tx, y=ty)
                elif style == "caption_bar":
                    add(style, text=short(t, 48).upper(), at_word=an, edge="top", tone="white")
                elif style == "quiet":
                    add(style, text=ph, at_word=an, tone="white", x=tx if len(ph) <= 16 else 0.62, y=ty)
                else:
                    add(style, text=ph, at_word=an, x=tx, y=ty, **({"build": True} if style == "stack" else {}))
        return out

    # ---------------------------------------------------------- build
    def build(self):
        sc = self.script["scenes"]
        shots = self.plan_shots()
        scenes, prev_bg = [], None
        first_of_ch = set()
        for shot in shots:
            self.shot_i += 1
            bg, world, freeze = self.shot_background(shot, prev_bg)
            same_bg = bg == prev_bg
            camera = self.camera(same_bg and not freeze)
            k0 = shot["k0"]
            first_s = sc[k0]
            main0 = first_s["types"][0]
            # hero of the shot: person named in its first sentence > the speaker > the chapter's protagonist (story shots)
            # > the presenter (argument / board shots)
            hero, hero_is_presenter = None, False
            per = find_people(first_s["text"], self.people)
            spk = next((p for p in self.people if p["name"].upper() == first_s["speaker"]), None)
            prot = self.theme["protagonist"].get(shot["chapter"]) or self.theme["video_protagonist"]
            me = first_s["speaker"] == "NARRATOR" and re.search(r"\b(I|I'm|I'll|I've|me|my|let me|let's|we'll|we're)\b", first_s["text"], re.I)
            if spk:  # the person speaking this line is the hero of its shot
                hero = self.person_asset(spk, first_s["text"])
            elif per and not me:
                hero = self.person_asset(per[0][0], first_s["text"])
            elif me or main0 in ("LINK", "CTA", "CLAIM", "ARG", "CAUSE", "SUM", "WORD", "Q", "LIST", "NUM") or freeze or not prot:
                hero = self.presenter(["explain", "point", "think", "shrug", "wow", "count"][len(scenes) % 6])
                hero_is_presenter = True
            else:
                modern = self.theme["cast_protagonist"].get(shot["chapter"])
                if world == "PAPER" and modern:
                    prot = modern
                hero = self.person_asset(next(p for p in self.people if p["name"] == prot), first_s["text"])
            texts_planned = True
            hero_x = 0.24 if texts_planned else 0.5
            slots = [0.56, 0.7, 0.84]
            occupied = {}  # slot x -> (layer dict, scene k)
            shot_adds = 0
            ch_objs = [o for o in self.theme["chapter_objects"].get(shot["chapter"], [])]
            on_screen = []
            for j, k in enumerate(shot["ks"]):
                s = sc[k]
                types = s["types"]
                self.pick.chapter(s["chapter"])
                ws = words_of(s["text"])
                layers, texts, sfx, notes = [], [], [], []
                if j == 0:
                    if not freeze:
                        layers.append({"asset": bg, "role": "bg", "x": 0.5, "feet_y": 0.95, "height": 1.0, "enter": {"type": "cut"}})
                        if world in FX_FOR:
                            fx, fy, fh = FX_FOR[world]
                            layers.append({"asset": f"fx-builtin-{fx}", "role": "fx", "x": 0.5, "feet_y": fy, "height": fh, "enter": {"type": "cut"}})
                    if hero:
                        enter = {"type": "slide_up" if freeze else ("cut" if k == 0 else "rise"), **({} if k == 0 and not freeze else {"at_word": 0 if freeze else 1})}
                        if k == 0:
                            enter = {"type": "cut"}
                        L = {"asset": hero, "role": "hero", "x": hero_x if not freeze else 0.82, "feet_y": 1.0 if hero_is_presenter else 0.98,
                             "height": 0.74 if hero_is_presenter else 0.66, "motion": "idle_bob", "enter": enter}
                        if hero_is_presenter and len(ws) > 6:
                            L["poses"] = [{"asset": self.presenter(p), "at_word": (i + 1) * len(ws) // 3}
                                          for i, p in enumerate(["point", "think"])]
                        layers.append(L)
                        on_screen.append(hero)
                        if enter.get("at_word") is not None:
                            sfx.append({"id": "whoosh_soft", "at_word": enter["at_word"]})
                    if not freeze and world in FG_FOR and not same_bg:
                        fg = self.use_asset(FG_FOR[world], "pr", draw="dark blurred foreground framing", real_height=0.9)
                        layers.append({"asset": fg, "role": "fg", "x": 0.92 if hero_x < 0.5 else 0.08, "feet_y": 1.25, "height": 0.6,
                                       "blur": 8, "motion": "drift", "enter": {"type": "cut"}})
                    if k > 0:
                        sfx.append({"id": "whip" if freeze else "whoosh_soft", "at_word": 0})
                if j == 0 and not freeze and same_bg and self.carry:
                    for L0 in self.carry[-2:]:
                        if L0["asset"] in on_screen:
                            continue
                        L = dict({kk: vv for kk, vv in L0.items() if kk not in ("enter", "exit")}, enter={"type": "cut"})
                        L["x"] = slots[len([x for x in occupied])] if len(occupied) < len(slots) else L["x"]
                        occupied[L["x"]] = (L, k - 1)
                        layers.append(L)
                        on_screen.append(L["asset"])
                        notes.append(f"carried {L['asset']}")
                if j == 0 and not freeze:
                    named_in_shot = any(find_objects(sc[kk]["text"]) for kk in shot["ks"])
                    op_icon = {"GOD": "god", "VERSE": "prayer", "Q": "question", "NUM": "number", "ARG": "wrong", "CON": "wrong",
                               "EMO": "tears", "PLACE": "map", "SUM": "check", "LIST": "number", "CAUSE": "arrow", "CTA": "heart"}.get(main0)
                    if "GOD" in first_s["types"]:
                        op_icon = "god"
                    oid = LEX["icons"].get(op_icon) if op_icon else self.theme["chapter_icons"].get(shot["chapter"])
                    if oid and (oid == self.last_opener or (named_in_shot and op_icon is None)):
                        oid = None
                    if oid and oid not in on_screen and self.fresh(oid):
                        self.recent[oid] = self.shot_i
                        ob = next((o for o in LEX["objects"] if o["id"] == oid), {"id": oid, "draw": op_icon or "symbol", "accent": "", "real_height": 0.16})
                        aid = self.use_asset(oid, "ch" if oid.startswith("ch-") else "pr", draw=ob.get("draw", ""), accent=ob.get("accent", ""), real_height=ob.get("real_height"))
                        x = slots[-1]
                        early = sc[k0]["t0"] < 180
                        L = {"asset": aid, "role": "support", "x": x, "feet_y": 0.84, "height": 0.22, "motion": "float",
                             "enter": {"type": "cut"} if early else {"type": "pop", "at_word": min(1, len(ws) - 1)}}
                        occupied[x] = (L, k - 1)
                        layers.append(L)
                        on_screen.append(aid)
                        sfx.append({"id": self.sfx_for(aid), "at_word": min(1, len(ws) - 1)})
                        notes.append(f"shot symbol {aid}")
                        self.last_opener = oid
                # second person named -> support figure next to the hero
                ppl = find_people(s["text"], self.people)
                for p, anchor in ppl[1:2] if hero else ppl[:1]:
                    pid = self.person_asset(p, s["text"])
                    if pid in on_screen:
                        continue
                    layers.append({"asset": pid, "role": "support", "x": 0.43 if hero else 0.5, "feet_y": 0.98, "height": 0.6,
                                   "motion": "idle_bob", "enter": {"type": "slide_r", "at_word": anchor}})
                    texts.append({"style": "label", "text": p["name"].upper(), "at_word": anchor, "x": 0.43 if hero else 0.5, "y": 0.3, "size": "small"})
                    self.pick.note("label")
                    sfx.append({"id": "pop", "at_word": anchor})
                    on_screen.append(pid)
                    notes.append(f"person {p['name']} on '{anchor}'")
                if ppl and hero and hero.startswith("ch-") and not hero_is_presenter and j == 0 and ppl[0][0]["name"].lower() in hero:
                    texts.append({"style": "label", "text": ppl[0][0]["name"].upper(), "at_word": ppl[0][1], "x": hero_x, "y": 0.26})
                    self.pick.note("label")
                # props: named objects first (on their word), then a type icon if the recipe wants more
                rule = GRAMMAR["director_rules"].get(types[0], {"props": [1, 2]})
                pmin, pmax = rule["props"]
                pmax = min(pmax, 3)
                want = max(1, pmin) if types[0] not in ("DIAL", "LINK", "EMO") else pmin
                new_props = []
                for ob, anchor in find_objects(s["text"]):
                    if len(new_props) >= pmax:
                        break
                    if ob["id"] in on_screen:
                        continue
                    new_props.append((ob, anchor, True))
                if len(new_props) < want and len(on_screen) < 3:
                    icon = {"Q": "question", "NUM": "number", "GOD": "god", "EMO": "tears", "CON": "wrong", "VERSE": None,
                            "CLAIM": None, "CAUSE": "arrow", "PLACE": "map", "SUM": "check", "CTA": "heart", "ARG": "question",
                            "WORD": None, "LIST": "number"}.get(types[0])
                    if types[0] == "GOD" or "GOD" in types:
                        icon = "god"
                    trig = {"question": r"\?|who|why|what|how", "god": r"God|Lord|Father", "tears": "|".join(EMO_WORDS), "number": r"\d|" + "|".join(NUM_WORDS),
                            "wrong": r"not|never|no|but", "arrow": r"because|so|therefore", "map": "|".join(w for p in LEX["places"] for w in p["words"]),
                            "check": r"so|that|this", "heart": r"you|your"}.get(icon or "", "")
                    tw = next((w for w in ws if trig and re.fullmatch(r"(?i)" + trig, w)), None) if icon else None
                    if icon and tw:
                        iid = LEX["icons"][icon]
                        ob = next((o for o in LEX["objects"] if o["id"] == iid), {"id": iid, "draw": icon, "accent": "", "real_height": 0.14})
                        if iid not in on_screen and self.fresh(iid):
                            new_props.append((ob, tw, False))
                new_props = new_props[:max(0, 4 - shot_adds)] if j > 0 else new_props  # 2-4 entrances inside a held shot
                shot_adds += len(new_props)
                for ob, anchor, named in new_props:
                    self.recent[ob["id"]] = self.shot_i
                    kind = "ch" if ob["id"].startswith("ch-") else "pr"
                    aid = self.use_asset(ob["id"], kind, draw=ob.get("draw", ""), accent=ob.get("accent", ""), real_height=ob.get("real_height"))
                    big = (ob.get("real_height") or 0.2) >= 0.9
                    if big and aid.startswith("ch-"):  # a crowd / group: heads in a low band, under the text zone
                        L = {"asset": aid, "role": "mid", "x": 0.5, "feet_y": 1.22, "height": 0.36, "motion": "none",
                             "enter": {"type": "rise", "at_word": anchor}}
                    elif big:
                        L = {"asset": aid, "role": "mid", "x": 0.78, "feet_y": 0.9, "height": 0.36, "motion": "none",
                             "enter": {"type": "rise", "at_word": anchor}}
                    else:
                        free = [x for x in slots if x not in occupied]
                        if not free:  # the oldest prop (from an earlier sentence) leaves on this word; its slot is reused
                            olds = [x for x in occupied if occupied[x][1] < k]
                            if not olds:
                                continue
                            oldx = min(olds, key=lambda x: occupied[x][1])
                            old_layer, _ = occupied.pop(oldx)
                            layers.append(dict({kk: vv for kk, vv in old_layer.items() if kk != "enter"}, enter={"type": "cut"},
                                               exit={"at_word": anchor}))
                            free = [oldx]
                        x = free[0]
                        h = max(0.16, min(0.3, 0.12 + (ob.get("real_height") or 0.2) * 0.4))
                        L = {"asset": aid, "role": "support", "x": x, "feet_y": 0.84, "height": round(h, 2), "motion": "float",
                             "enter": {"type": "pop", "at_word": anchor}}
                        occupied[x] = (L, k)
                        if named:
                            L["_named"] = True
                            lab = anchor.upper() if len(anchor) > 3 else ob["draw"].split()[-1].upper()
                            texts.append({"style": "label", "text": lab, "at_word": anchor, "x": x, "y": 0.885, "size": "small", "anim": "pop"})
                            self.pick.note("label")
                    layers.append(L)
                    on_screen.append(aid)
                    sfx.append({"id": self.sfx_for(aid), "at_word": anchor})
                    notes.append(f"{'named' if named else 'icon'} {aid} on '{anchor}'")
                # text device
                for tb in self.text_for(s, types, k, 0.82 if freeze else hero_x, bool(hero), k == 0):
                    if freeze and tb["style"] == "emote":
                        continue
                    if tb["style"] in SIGNATURE and tb["style"] in CARDS and any(t2["style"] in CARDS for t2 in texts):
                        continue
                    texts.append(tb)
                    sfx.append({"id": "tick" if tb["style"] in ("label", "emote") else ("paper_snap" if tb["style"] == "verse_card" else "click"),
                                "at_word": tb.get("at_word", 0)})
                if not texts and not any(L.get("enter", {}).get("type") not in (None, "cut") or k == shot["k0"] for L in layers):
                    ph, an = key_phrase(s["text"], 2)
                    st = self.pick.pick(["stack", "quiet", "caption_bar", "keyword"])
                    texts.append({"style": st, "text": ph if st != "caption_bar" else short(s["text"], 48).upper(), "at_word": an,
                                  **({"x": 0.7, "y": 0.22} if st != "caption_bar" else {"edge": "top", "tone": "white"})})
                    self.pick.note(st)
                    sfx.append({"id": "click", "at_word": an})
                # one SFX per word (prop sound wins over a text tick), at most one per ~1.7 s of speech
                seen_w, keep = set(), []
                for x in sfx:
                    wi = x["at_word"] if isinstance(x["at_word"], int) else next((i for i, w in enumerate(ws) if w.lower() == str(x["at_word"]).lower()), 0)
                    if any(abs(wi - o) < 3 for o in seen_w):
                        continue
                    seen_w.add(wi)
                    keep.append(x)
                sfx = keep[:max(1, int(len(ws) / WPS / 2.9) + 1)]
                grade = None
                emo = [EMO_WORDS[w.lower()] for w in ws if w.lower() in EMO_WORDS]
                if "EMO" in types and emo:
                    grade = Counter(emo).most_common(1)[0][0]
                    if grade == "glow":
                        grade = "glow"
                scene = {"id": f"s{k + 1:03d}", "speaker": s["speaker"], "text": s["text"], "chapter": s["chapter"],
                         "intent": {"HOOK": "hook", "Q": "question", "VERSE": "scripture", "CON": "contrast", "LIST": "list", "EMO": "emotion_peak",
                                    "WORD": "definition", "CAUSE": "consequence", "SUM": "callback", "GOD": "reveal"}.get(types[0], "explain"),
                         "arousal": 9 if types[0] in ("HOOK", "EMO") else (7 if types[0] in ("Q", "CON", "GOD") else 6),
                         "world": world, "visual_type": {"VERSE": "VT-07", "WORD": "VT-10", "NUM": "VT-10", "LIST": "VT-10", "PLACE": "VT-02",
                                                         "EMO": "VT-03", "DIAL": "VT-06", "GOD": "VT-04", "Q": "VT-06", "CON": "VT-08", "ARG": "VT-06", "ACT": "VT-05",
                                                         "CLAIM": "VT-04" if hero_is_presenter else ["VT-05", "VT-02", "VT-03"][k % 3]}.get(types[0], ["VT-05", "VT-03"][k % 2]),
                         "shot": "close" if types[0] == "EMO" else ("wide" if types[0] == "PLACE" else "medium"), "camera": camera, "layers": layers, "text_blocks": texts, "sfx": sfx,
                         "transition_in": "cut", "cues": s["cues"], "types": types,
                         "notes": f"{'+'.join(types)}: " + ("; ".join(notes) or "held shot")}
                if grade:
                    scene["grade"] = grade
                if j > 0:
                    scene["cont"] = True
                if j == 0 and freeze:
                    scene["freeze_prev"] = True
                if j == 0 and s["chapter"] not in first_of_ch:
                    first_of_ch.add(s["chapter"])
                    if k > 0:
                        scene["transition_in"] = "dissolve"
                        scene.pop("freeze_prev", None)
                if k == 0:
                    scene["hud"] = False
                if s["pause"]:
                    scene["pause_after"] = s["pause"]
                scenes.append(scene)
                self.decisions.append((scene["id"], "+".join(types), s["text"], hero if j == 0 else "(held)", notes,
                                       [t["style"] for t in texts]))
            prev_bg = bg if not freeze else prev_bg
            if not freeze:
                self.carry = [copy.deepcopy(L) for (L, _) in occupied.values() if L.get("_named")]
            fr = camera.get("frame")
            if fr:  # placements were made in screen zones; the painting is cropped, so map them into the painting
                fx, fy, z = fr["x"], fr["y"], fr["zoom"]
                for scn in scenes[-len(shot["ks"]):]:
                    for L in scn["layers"]:
                        if L["role"] in ("bg", "fx") or L.get("_mapped"):
                            continue
                        L["x"] = round(fx + (L["x"] - 0.5) / z, 3)
                        L["feet_y"] = round(fy + (L["feet_y"] - 0.5) / z, 3)
                        L["height"] = round(L["height"] / z, 3)
                        L["_mapped"] = True
        # a freeze shot must not be the first of a chapter / video
        for s in scenes:
            if s.get("freeze_prev") and s["id"] == "s001":
                s.pop("freeze_prev")
        scenes[-1]["pause_after"] = max(3.0, scenes[-1].get("pause_after", 0))
        self.signatures(scenes)
        for s in scenes:
            s.pop("types", None)
            for L in s["layers"]:
                L.pop("_mapped", None)
                L.pop("_named", None)
        return scenes

    # ---------------------------------------------------------- signature moments (ours; app/planfile.py wants >= 6 kinds)
    def signatures(self, scenes):
        cap = max(3, int(2.5 * self.minutes * 0.6))
        used = Counter(t["style"] for s in scenes for t in s["text_blocks"] if t["style"] in SIGNATURE)
        shots, cur = [], []
        for s in scenes:
            if not s.get("cont"):
                cur = []
                shots.append(cur)
            cur.append(s)
        shot_of = {s["id"]: i for i, sh in enumerate(shots) for s in sh}

        def free_card(s):
            return not any(t["style"] in CARDS for x in shots[shot_of[s["id"]]] for t in x["text_blocks"])

        def room(s, block):  # words left in the shot after the block's word
            sh = shots[shot_of[s["id"]]]
            i = sh.index(s)
            w = words_of(s["text"])
            at = block.get("at_word", 0)
            wi = at if isinstance(at, int) else next((n for n, x in enumerate(w) if x.lower() == str(at).lower()), 0)
            return len(w) - wi + sum(len(words_of(x["text"])) for x in sh[i + 1:])

        def put(s, block, card=False):
            if sum(used.values()) >= cap or (card and not free_card(s)):
                return False
            if card and room(s, block) < 15:
                return False
            if card:
                if shots[shot_of[s["id"]]][0].get("freeze_prev"):  # never over a presenter interrupt
                    return False
                s["text_blocks"] = []  # a card is the only text that arrives in its sentence
            s["text_blocks"].append(block)
            s.setdefault("sfx", []).append({"id": "sparkle", "at_word": block.get("at_word", 0)})
            used[block["style"]] += 1
            return True

        def first(cond, start=0.0, limit=1):
            out = [s for s in scenes if s.get("_t0", 0) >= start and cond(s)]
            return out[:limit]

        for s, k in zip(scenes, range(len(scenes))):
            s["_t0"] = self.script["scenes"][k]["t0"]
        ws = lambda s: words_of(s["text"])
        # mascot: one per chapter, on the chapter's first question or emotion line
        for ch in {s["chapter"] for s in scenes}:
            for s in first(lambda s: s["chapter"] == ch and s["types"][0] in ("Q", "EMO") and s["_t0"] > 20):
                put(s, {"style": "mascot", "text": "Hmm…" if s["types"][0] == "Q" else "Oh no…", "at_word": ws(s)[-1],
                        "emote": "think" if s["types"][0] == "Q" else "sad", "x": 0.12, "y": 0.78})
        # guess: the first question after 3 min whose next scene answers it
        for i, s in enumerate(scenes[:-1]):
            opts = re.search(r"\b(\w+)\s+or\s+(\w+)\b", s["text"])
            if s["_t0"] > 180 and s["types"][0] == "Q" and not used["guess"] and opts:
                nxt = scenes[i + 1]["text"].lower()
                ans = next((o for o in opts.groups() if o.lower() in nxt), None)
                if not ans:
                    continue
                ans = ans.upper()
                if put(s, {"style": "guess", "text": short(s["text"]).upper(), "trait": ans, "at_word": 0, "item_words": [ws(s)[-1]]}, card=True):
                    s["pause_after"] = max(s.get("pause_after", 0), 1.0)
                break
        # myth vs Bible: a "not X but Y" contrast
        for s in scenes:
            m = re.search(r"\bnot\b(.+?)\bbut\b(.+)", s["text"], re.I)
            if m and s["types"][0] in ("CON", "CLAIM", "ARG") and not used["myth_bible"]:
                put(s, {"style": "myth_bible", "items": [key_phrase(m.group(1), 3)[0], key_phrase(m.group(2), 3)[0]], "sub": "People say",
                        "at_word": key_phrase(m.group(2), 1)[1], "item_words": [key_phrase(m.group(2), 1)[1]], "ref": ""}, card=True)
        # compare: a sentence with two numbers
        for s in scenes:
            n = numbers_in(s["text"])
            if len(n) >= 2 and not used["compare"] and s["_t0"] > 40:
                vals = [float(re.sub(r"[^0-9.]", "", x[1]) or NUM_WORDS.get(x[0].lower(), 1)) for x in n[:2]]
                put(s, {"style": "compare", "items": [x[1] for x in n[:2]], "values": vals, "text": "", "at_word": n[0][0],
                        "item_words": [x[0] for x in n[:2]]}, card=True)
        # morph: a Hebrew / Greek / Aramaic word in quotes or italics
        for s in scenes:
            m = re.search(r"(Hebrew|Greek|Aramaic)[^\"“]*[\"“]([^\"”]{2,24})[\"”]", s["text"]) or re.search(r"\b(Abba|Yahweh|ekenosen|theon)\b", s["text"])
            if m and used["morph"] < 2:
                orig = m.group(m.lastindex)
                mean = re.search(r"means? (?:\"|“)?([\w ]{2,20})", s["text"])
                put(s, {"style": "morph", "original": orig, "text": (mean.group(1) if mean else orig).upper(), "sub": orig.lower(),
                        "at_word": orig.split()[0], "item_words": [orig.split()[0]]})
        # clock: midnight / hour lines
        for s in scenes:
            if re.search(r"\b(midnight|hour|o'clock|dawn)\b", s["text"], re.I) and not used["clock"]:
                put(s, {"style": "clock", "from": 21, "to": 24, "text": "NIGHT", "at_word": next(w for w in ws(s) if re.match(r"midnight|hour|o'clock|dawn", w, re.I)),
                        "r": 0.12, "x": 0.84, "y": 0.3}, card=True)
        # hidden lamp: once, in a wide story shot in the middle of the video
        for s in scenes:
            if self.minutes * 60 * 0.4 < s["_t0"] and s["layers"] and s["layers"][0]["role"] == "bg" and not used["hidden_lamp"]:
                put(s, {"style": "hidden_lamp", "at_word": 0, "x": 0.08, "y": 0.72, "r": 0.035})
        # recap: three earlier heroes / props on the last chapter's first summary or claim line
        last_ch = scenes[-1]["chapter"]
        pics = []
        for s in scenes:
            for L in s["layers"]:
                if L["role"] in ("hero", "support") and not L["asset"].startswith(("ch-presenter", "pr-question", "pr-number", "pr-red-x")) and L["asset"] not in pics:
                    pics.append(L["asset"])
        for s in first(lambda s: s["chapter"] == last_ch and s["types"][0] in ("SUM", "CLAIM", "CAUSE")):
            sel = [pics[int(i * (len(pics) - 1) / 2)] for i in range(3)] if len(pics) >= 3 else pics
            put(s, {"style": "recap", "text": "WHAT WE FOUND", "at_word": 0,
                    "items": [{"asset": a, "label": a.split("-")[1].upper(), "at_word": ws(s)[min(len(ws(s)) - 1, 2 + 2 * i)]} for i, a in enumerate(sel)]}, card=True)
        # choice: the last question of the video becomes a viewer vote
        qs = [s for s in scenes if "?" in s["text"] and s["_t0"] > self.minutes * 60 * 0.5]
        a = [x for x in pics if x.startswith("ch-")][:2]
        for s in reversed(qs):
            if len(a) == 2 and put(s, {"style": "choice", "text": short(s["text"]).upper(), "at_word": 0,
                                       "items": [{"asset": a[0], "label": "A"}, {"asset": a[1], "label": "B"}]}, card=True):
                break
        # date stamp on the first time line if none yet
        if not used["date_stamp"]:
            for s in first(lambda s: "TIME" in s["types"]):
                put(s, {"style": "date_stamp", "text": key_phrase(s["text"], 3)[0], "at_word": 0, "x": 0.16, "y": 0.1})
        for s in scenes:
            s.pop("_t0", None)

    # ---------------------------------------------------------- plan
    def plan(self):
        scenes = self.build()
        sc = self.script
        first = {}
        for s in scenes:
            first.setdefault(s["chapter"], s["id"])
        chapters = []
        for i, c in enumerate(sc["chapters"]):
            if c["id"] not in first:
                continue
            icon = self.theme["chapter_icons"].get(c["id"])
            ch = {"id": c["id"], "title": c["title"], "number": len(chapters) + 1, "first_scene": first[c["id"]]}
            if icon and icon in self.assets:
                ch["icon"] = icon
            chapters.append(ch)
        moods = ["mystery", "tension", "warm", "reverent", "somber", "hopeful", "epic"]
        music, ids = [], [s["id"] for s in scenes]
        for i, ch in enumerate(chapters):
            last = chapters[i + 1]["first_scene"] if i + 1 < len(chapters) else None
            last_id = ids[ids.index(last) - 1] if last else ids[-1]
            mood = "mystery" if i == 0 else ("hopeful" if i == len(chapters) - 1 else moods[1 + (i % 5)])
            music.append({"id": f"m{i + 1:02d}", "first_scene": ch["first_scene"], "last_scene": last_id, "mood": mood, "gain_db": -21})
        cast = {"NARRATOR": {"role": "narrator", "asset": "ch-presenter-explain-01"}, "VERSE": {"role": "verse"}}
        for name, desc in sc["cast"]:
            if name not in cast:
                p = next((p for p in self.people if p["name"].upper() == name), None)
                cast[name] = {"role": "character", "trait": desc[:80]}
                if p and p["poses"]:
                    cast[name]["asset"] = p["poses"][0]
        for s in scenes:
            if s["speaker"] not in cast:
                cast[s["speaker"]] = {"role": "character"}
        use = Counter(L["asset"] for s in scenes for L in s["layers"] if L["role"] in ("support", "mid", "hero"))
        motifs = [{"id": f"MOT-{a.upper()[3:20]}", "asset": a, "scenes": [s["id"] for s in scenes if any(L["asset"] == a for L in s["layers"])]}
                  for a, c in use.most_common(6) if c >= 3 and not a.startswith("ch-presenter")][:3]
        mix = []
        for ch in chapters:
            sts = sorted({t["style"] for s in scenes if s["chapter"] == ch["id"] for t in s["text_blocks"]})
            refs = sorted({r for st in sts for r in DEVICE_REFS.get(st, "").split("/") if r})
            mix.append(f"Mix {ch['id']}: {', '.join(sts)} — refs {', '.join(refs)} (director.py, visual_grammar rules)")
        weak = sorted(scenes, key=lambda s: (sum(1 for L in s["layers"] if L["role"] in ("support", "mid")), len(s["text_blocks"])))
        assets = []
        order = {"ch": 0, "pr": 1, "bg": 2}
        for aid in sorted(self.assets, key=lambda a: (self.assets[a].get("reused", False), order.get(self.assets[a]["kind"], 3), a)):
            assets.append(dict({"id": aid}, **self.assets[aid]))
        return {
            "version": 1,
            "meta": {"title": sc["title"], "format": self.fmt, "duration_target_min": round(self.minutes), "fps": 30,
                     "resolution": [1920, 1080], "language": "en", "translation": "WEB", "opening": self.opening,
                     "director": "app/director.py (visual_grammar v1)"},
            "cast": cast, "pronunciations": sc["pron"], "chapters": chapters, "music_segments": music,
            "assets": assets, "motifs": motifs, "scenes": scenes,
            "qc": {"warnings": mix + ["Planned by app/director.py from data/visual_grammar.json — review the decisions in director/decisions.md."],
                   "doubt_scenes": [weak[0]["id"], weak[1]["id"]],
                   "cue_coverage": {"script": sum(len(s["cues"]) for s in scenes), "planned": sum(len(s["sfx"]) + len(s["text_blocks"]) for s in scenes)}},
        }


def write_outputs(proj: Path, d: Director, plan, copy_assets=False):
    out = proj / "director"
    out.mkdir(exist_ok=True)
    (proj / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "theme.json").write_text(json.dumps(d.theme, indent=1, ensure_ascii=False), encoding="utf-8")
    with open(proj / "prompts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "kind", "batch", "reused", "prompt"])
        for a in plan["assets"]:
            w.writerow([a["id"], a["kind"], a.get("batch", 1), "yes" if a.get("reused") else "", a["prompt"]])
    lines = ["# Director decisions", "", f"Opening: {d.opening} · format: {d.fmt} · ~{d.minutes:.1f} min", "",
             "| scene | types | text | hero | added (on word) | text devices |", "|---|---|---|---|---|---|"]
    for sid, ty, txt, hero, notes, sts in d.decisions:
        lines.append(f"| {sid} | {ty} | {txt[:70].replace('|', '/')} | {hero or '-'} | {'; '.join(notes) or '-'} | {', '.join(sts) or '-'} |")
    (out / "decisions.md").write_text("\n".join(lines), encoding="utf-8")
    copied = 0
    if copy_assets:
        for a in plan["assets"]:
            if a.get("reused"):
                src = ROOT / a["source"]
                dst = proj / "assets" / ("cut" if a["kind"] in ("ch", "pr") else "") / src.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                if not dst.exists():
                    shutil.copy2(src, dst)
                    copied += 1
    return copied


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project")
    ap.add_argument("--opening")
    ap.add_argument("--format")
    ap.add_argument("--copy-assets", action="store_true", help="copy reused images from other projects into this one (free)")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    d = Director(proj, a.opening, a.format)
    plan = d.plan()
    copied = write_outputs(proj, d, plan, a.copy_assets)
    new = [x for x in plan["assets"] if not x.get("reused")]
    print(f"scenes {len(plan['scenes'])} · assets {len(plan['assets'])} (reused {len(plan['assets']) - len(new)}, new {len(new)}) · "
          f"opening {d.opening} · copied {copied}")
    sys.path.insert(0, str(ROOT / "app"))
    import density
    rep = density.run(proj / "plan.json")
    print(density.text(rep))
    if not rep["pass"]:
        print("hint: words of this script with no picture yet (add drawable ones to data/vg/make_lexicon.py OBJECTS, then re-run):")
        print("  " + ", ".join(d.theme["unmapped_words"][:25]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
