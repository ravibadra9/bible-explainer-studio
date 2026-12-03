"""Builds plan.json for the 3-minute pilot "Who Was Jesus? Why He Died?" — PLAN v2 (2026-12-03).
Run:  .venv/Scripts/python -I projects/who-was-jesus/build_plan.py
Rules: docs/EDITING_STYLE_BIBLE.md (mixed style of all refs) + skill planner_rules.md + docs/PLAN_FORMAT.md.
v1 is kept as build_plan_v1.py / plan_v1.json.

v2 changes (user verdict on v1): mix devices of ALL references, camera never still (no hold/drift), fast opening
montage (image + text at 0.0 s, a new shot every ~2 s for 20 s), sentences split into shorter shots (3-8 crops per
painting), nothing outside the frame, no text over faces, no painted-sky clouds, maximum props + varied SFX.
The spoken text per chapter is IDENTICAL to v1 (checked below), so the cached voice is reused (0 credits)."""
import json
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "plan.json"

# ---------------------------------------------------------------- assets
def bg(i, floor=0.86):
    return {"id": i, "kind": "bg", "floor_y": floor, "prompt": ""}


def cut(i, kind, facing="right", h=1.0, screen=None):
    a = {"id": i, "kind": kind, "cutout": True, "facing": facing, "real_height": h, "prompt": ""}
    if screen:
        a["screen"] = screen
    return a


REUSED = ["ch-presenter-explain-01", "ch-presenter-point-01", "ch-presenter-think-01", "ch-presenter-shrug-01",
          "ch-presenter-wow-01", "ch-presenter-book-01", "ch-richard-arms-crossed-01", "ch-richard-pointing-01",
          "bg-modern-office-01", "pr-god-crown-symbol-01"]

ASSETS = [
    *[cut(i, "ch") for i in REUSED if i.startswith("ch-")],
    bg("bg-modern-office-01"), cut("pr-god-crown-symbol-01", "pr", "front", 1.2),
    bg("bg-golgotha-dusk-01"), bg("bg-bethlehem-night-01"), bg("bg-nazareth-workshop-01", 0.88),
    bg("bg-galilee-hill-01"), bg("bg-jerusalem-street-01", 0.88), bg("bg-gethsemane-night-01"),
    bg("bg-pilate-court-01", 0.88), bg("bg-tomb-garden-01"),
    cut("ch-jesus-carving-01", "ch"), cut("ch-jesus-teaching-01", "ch"), cut("ch-jesus-healing-01", "ch"),
    cut("ch-jesus-praying-01", "ch", "left"), cut("ch-jesus-cross-01", "ch", "front", 1.7),
    cut("ch-jesus-risen-01", "ch", "front"),
    cut("ch-pilate-01", "ch", "left"), cut("ch-leper-01", "ch", "left"), cut("ch-mary-01", "ch", "right"),
    cut("ch-crowd-angry-01", "ch", "front", 1.0), cut("ch-crowd-followers-01", "ch", "left", 1.0),
    cut("ch-religious-leaders-01", "ch", "left"), cut("ch-disciples-01", "ch", "left"),
    cut("ch-paralysed-man-01", "ch", "front", 0.5),
    cut("pr-roman-cross-01", "pr", "front", 1.8), cut("pr-crown-of-thorns-01", "pr", "front", 0.12),
    cut("pr-hammer-nails-01", "pr", "front", 0.2), cut("pr-tomb-stone-01", "pr", "front", 0.9),
]
PROPS = {
    "pr-carpenter-tools-01": 0.25, "pr-stone-blocks-01": 0.3, "pr-star-bethlehem-01": 0.3, "pr-manger-01": 0.35,
    "pr-old-scroll-01": 0.3, "pr-fishing-boat-01": 1.8, "pr-coin-pouch-01": 0.1, "pr-bread-basket-01": 0.15,
    "pr-torch-01": 0.35, "pr-water-bowl-01": 0.15, "pr-purple-robe-01": 0.5, "pr-dark-sun-01": 0.5,
    "pr-gift-box-01": 0.2, "pr-scales-01": 0.45, "pr-debt-paper-01": 0.25, "pr-linen-cloths-01": 0.12,
    "pr-fishing-net-01": 0.3, "pr-heart-01": 0.3, "pr-roman-sword-01": 0.5, "pr-gold-crown-01": 0.15,
}
for _pid, _h in PROPS.items():
    ASSETS.append(cut(_pid, "pr", "front", _h))

# ---------------------------------------------------------------- scene helpers
SCENES = []


def S(text, chapter, vt, world, layers, texts=(), intent="explain", arousal=5, shot="medium", cam=None,
      frame=None, speaker="NARRATOR", sfx=(), **extra):
    s = {"id": f"s{len(SCENES) + 1:03d}", "speaker": speaker, "text": text, "chapter": chapter, "intent": intent,
         "arousal": arousal, "world": world, "visual_type": vt, "shot": shot,
         "camera": dict(cam or C("push_in")), "layers": list(layers), "text_blocks": list(texts),
         "sfx": [{"id": i, "at_word": w} for i, w in sfx], "transition_in": extra.pop("transition_in", "cut")}
    if frame:
        s["camera"]["frame"] = {"x": frame[0], "y": frame[1], "zoom": frame[2]}
    s.update(extra)
    SCENES.append(s)
    return s


def C(move, amount=1.07):
    """Camera is never still (bible §4.1): every shot pushes, pulls or pans."""
    return {"move": move, "amount": amount}


def L(asset, role="hero", x=0.5, feet=0.88, h=None, enter=None, at=None, motion=None, **kw):
    d = {"asset": asset, "role": role, "x": x, "feet_y": feet}
    if h:
        d["height"] = h
    if enter:
        d["enter"] = {"type": enter, "at_word": at if at is not None else 0}
    if motion:
        d["motion"] = motion
    d.update(kw)
    return d


def PR(asset, x, feet, h, at, enter="pop", motion="none", **kw):
    """A prop that pops in on its spoken word (bible §4.7: maximum props)."""
    return L(asset, "support", x, feet, h, enter, at, motion, **kw)


def B(asset, **kw):
    return {"asset": asset, "role": "bg", **kw}


def K(text, at, x=0.5, y=0.16, **kw):
    return {"style": "keyword", "text": text, "at_word": at, "anim": "fade_settle", "x": x, "y": y, **kw}


def T(style, text, at, x=0.5, y=0.3, **kw):
    return {"style": style, "text": text, "at_word": at, "x": x, "y": y, **kw}


def P(asset, at):
    return {"asset": "ch-presenter-" + asset + "-01", "at_word": at}


PRES = "ch-presenter-"
CROWN = "pr-god-crown-symbol-01"
CROSS = "pr-roman-cross-01"
GOLG, BETH, NAZ, GAL, JER, GETH, PIL, TOMB, OFF = ("bg-golgotha-dusk-01", "bg-bethlehem-night-01",
    "bg-nazareth-workshop-01", "bg-galilee-hill-01", "bg-jerusalem-street-01", "bg-gethsemane-night-01",
    "bg-pilate-court-01", "bg-tomb-garden-01", "bg-modern-office-01")
J_TEACH, J_HEAL, J_CROSS, J_RISEN = ("ch-jesus-teaching-01", "ch-jesus-healing-01", "ch-jesus-cross-01",
                                     "ch-jesus-risen-01")

# ================================================================ c00 THE QUESTION — cold-open montage (Ref A + Ref 1)
# 8 shots in the first ~20 s, every one a new place or crop; first image + text at 0.0 s; no dark iris hold.
S("Two thousand years ago,", "c00", "VT-02", "DESERT",
  [B(GOLG), L(CROSS, "support", 0.5, 0.84, 0.5, motion="none")],
  [K("2,000 [YEARS AGO]", 0, y=0.16)],
  intent="hook", arousal=8, shot="wide", cam=C("push_in", 1.08), frame=(0.5, 0.5, 1.0), grade="dark", hud=False,
  sfx=[("wind_gust", 0), ("hit", "thousand")],
  notes="Ref A historical montage shot 1: the dusk hill with the empty cross, title on frame 0.")
S("a carpenter from a tiny village", "c00", "VT-05", "EXILE",
  [B(NAZ), L("ch-jesus-carving-01", x=0.38, feet=0.92, h=0.6, motion="idle_bob"),
   PR("pr-carpenter-tools-01", 0.74, 0.9, 0.16, "carpenter")],
  [T("label", "A CARPENTER", "carpenter", x=0.72, y=0.18), T("stack", "from a tiny village", "village", x=0.72, y=0.3)],
  intent="hook", arousal=7, cam=C("pan_lr"), frame=(0.45, 0.55, 1.4), hud=False, sfx=[("hammer_clang", "carpenter")],
  notes="Montage shot 2: workshop crop; Ref A tag beside the figure.")
S("was nailed to a Roman cross.", "c00", "VT-05", "CURSE",
  [B(GOLG, blur=3), L(CROSS, x=0.5, feet=0.95, h=0.85, enter="rise", at=0, motion="none"),
   PR("pr-hammer-nails-01", 0.78, 0.9, 0.16, "nailed", "drop")],
  [K("NAILED", "nailed", x=0.24, y=0.2, tone="red", sub="to a Roman cross")],
  intent="hook", arousal=9, cam=C("push_in", 1.08), frame=(0.5, 0.45, 1.8), grade="dark", hud=False,
  focus={"at_word": "cross", "bg_blur": 5, "bg_grey": 0.5}, sfx=[("hammer_clang", "nailed"), ("thud", "cross")],
  cues=["[[MOOD: nocturnal]]", "[[SFX: impact]]"], notes="Montage shot 3: punch-in on the cross (Ref 1 crop), focus pull (Ref 3).")
S("He had no army.", "c00", "VT-05", "CURSE",
  [B(PIL), PR("pr-roman-sword-01", 0.5, 0.78, 0.4, 0, cross={"at_word": "army"})],
  [K("NO [ARMY]", "army", y=0.16)],
  intent="contrast", arousal=7, cam=C("pull_out"), frame=(0.5, 0.5, 1.3), hud=False, sfx=[("sword_ring", 0)],
  notes="Montage shot 4: Roman court + sword with a red slash (Ref 4).")
S("No money. No palace.", "c00", "VT-05", "CURSE",
  [B("bg-builtin-desk"), PR("pr-coin-pouch-01", 0.32, 0.72, 0.26, 0, cross={"at_word": "money"}),
   PR("pr-gold-crown-01", 0.68, 0.72, 0.24, "palace", cross={"at_word": 3})],
  [K("NO [MONEY]", "money", y=0.16), K("NO [PALACE]", "palace", y=0.16)],
  intent="contrast", arousal=7, cam=C("pan_rl"), hud=False, sfx=[("coin", "money"), ("hit", "palace")],
  notes="Montage shot 5: props on the desk, slashed one by one; word swap in the same spot (Ref 1).")
S("And yet today, more than two billion people follow him.", "c00", "VT-10", "GLORY",
  [B(GAL), L("ch-crowd-followers-01", x=0.5, feet=0.9, h=0.42, enter="rise", at="people", motion="idle_bob"),
   L("ch-crowd-followers-01", "fg", 0.5, 1.12, 0.55, blur=6)],
  [{"style": "counter", "to": 2000000000, "text": "PEOPLE", "at_word": "two", "x": 0.5, "y": 0.16},
   T("stack", "follow him today", "follow", y=0.28)],
  intent="reveal", arousal=8, shot="wide", cam=C("pull_out", 1.08), frame=(0.5, 0.55, 1.2), hud=False,
  sfx=[("riser", "billion"), ("crowd_shout", "people")], cues=["[[BADGE: TWO BILLION]]"],
  notes="Montage shot 6: count-up (Ref 4) on the bright hill; crowd dirty frame at the bottom edge (Ref 1, intended crop).")
S("So who was Jesus?", "c00", "VT-06", "PAPER",
  [B("bg-builtin-bible_page", blur=3), L(PRES + "think-01", x=0.28, feet=1.04, h=0.8, enter="slide_up", at=0)],
  [K("WHO WAS [JESUS]?", "who", x=0.66, y=0.3)],
  intent="question", arousal=7, cam=C("push_in"), hud=False, sfx=[("whoosh_soft", 0)],
  notes="Ref 3 presenter peek: rises from the bottom edge in front of a Bible page (bottom crop intended).")
S("And why did he have to die?", "c00", "VT-15", "CURSE",
  [B(GOLG), L(CROSS, x=0.5, feet=0.9, h=0.7, motion="none")],
  [{"style": "big_word", "text": "DIE?", "at_word": "die", "x": 0.5, "y": 0.42, "behind": True, "tone": "red"}],
  intent="question", arousal=8, cam=C("push_in", 1.08), frame=(0.5, 0.5, 1.3), grade="spot", hud=False,
  pause_after=0.8, sfx=[("boom_low", "die")], cues=["[[PAUSE]]"],
  notes="Giant red word behind the cross (all refs, on peaks); 0.8 s beat.")
S("Why would anyone die for people he never even met?", "c00", "VT-03", "PAPER",
  [B(OFF, blur=3), L("ch-richard-pointing-01", x=0.32, feet=1.0, h=0.85, enter="slide_r", at=0, talking=True)],
  [T("label", "RICHARD", 0, x=0.72, y=0.14, size="big", traits=["the sceptic", "reads every argument"]),
   T("bubble", "Die for strangers?", "die", x=0.7, y=0.46), T("emote", "?", "met", x=0.32, y=0.06)],
  speaker="RICHARD", intent="question", arousal=6, cam=C("push_in"), hud=False,
  notes="Richard: big name + stacked traits (Ref 4), label and bubble beside him, never over his face.")
S("Fair question, Richard.", "c00", "VT-04", "PAPER",
  [L(PRES + "explain-01", x=0.5, feet=1.04, h=0.86, enter="slide_up", at=0, poses=[P("point", "Richard")])],
  [K("FAIR [QUESTION]", "question", x=0.5, y=0.08, size="small")],
  intent="explain", arousal=5, freeze_prev=True, cam=C("push_in", 1.05), hud=False, sfx=[("whoosh_soft", 0)],
  cues=["[[SFX: whoosh]]"], notes="Freeze-frame presenter interrupt #1 (Ref 1).")
S("Let's find out who he really was, and why that cross matters more than anything.", "c00", "VT-16", "GLORY",
  [B("bg-builtin-glory"), L(CROWN, "support", 0.5, 0.3, 0.16, "peek", 0, "float")],
  [{"style": "tiles", "shape": "circle", "items": [{"asset": J_TEACH, "label": "THE MAN", "at_word": "who"},
                                                    {"asset": J_CROSS, "label": "THE CROSS", "at_word": "cross"},
                                                    {"asset": J_RISEN, "label": "THE EMPTY TOMB", "at_word": "anything"}],
    "at_word": "find", "x": 0.5, "y": 0.62}],
  intent="list", arousal=7, cam=C("pull_out"), hud=False, sfx=[("pop", "who"), ("pop", "cross"), ("sparkle", "anything")],
  notes="Ref 4 topic medallions under the crown = the chapter menu.")

# ================================================================ c01 THE MAN — Galilee painting carries 6 crops
S("He was born in Bethlehem, a small town in Judea,", "c01", "VT-02", "EXILE",
  [B(BETH), PR("pr-star-bethlehem-01", 0.74, 0.26, 0.14, "born", motion="pulse"),
   PR("pr-manger-01", 0.3, 0.9, 0.16, "small", "rise")],
  [{"style": "chapter_title", "text": "THE MAN", "number": 1, "at_word": 0, "x": 0.5, "y": 0.4},
   K("BETHLEHEM", "Bethlehem", y=0.14, size="small", sub="a small town in Judea")],
  intent="explain", arousal=5, shot="wide", cam=C("pan_lr"), frame=(0.5, 0.5, 1.0), grade="night",
  transition_in="dissolve", hud=True, sfx=[("crickets_night", 0), ("sparkle", "born")], cues=["[[MOOD: warm]]"],
  notes="Chapter card on the night town; star pulses.")
S("and grew up in Nazareth,", "c01", "VT-02", "EXILE",
  [B(NAZ), L("ch-jesus-carving-01", x=0.42, feet=0.9, h=0.5, enter="slide_r", at="grew", motion="idle_bob")],
  [K("NAZARETH", "Nazareth", y=0.14, size="small")],
  intent="explain", arousal=4, shot="wide", cam=C("pull_out"), frame=(0.5, 0.5, 1.0), sfx=[("whoosh_soft", "grew")],
  notes="Workshop wide (crop 1).")
S("working with wood and stone.", "c01", "VT-05", "EXILE",
  [B(NAZ), L("ch-jesus-carving-01", x=0.36, feet=0.94, h=0.66, motion="idle_bob"),
   PR("pr-carpenter-tools-01", 0.7, 0.84, 0.16, "wood"), PR("pr-stone-blocks-01", 0.84, 0.9, 0.16, "stone")],
  [T("stack", "WOOD", "wood", x=0.74, y=0.18), T("stack", "STONE", "stone", x=0.74, y=0.3)],
  intent="explain", arousal=5, cam=C("push_in", 1.08), frame=(0.42, 0.58, 1.7),
  sfx=[("hammer_clang", "wood"), ("hit", "stone")], notes="Punch-in (crop 2); Ref A tag stack beside the figure.")
S("His name in Hebrew was Yeshua.", "c01", "VT-11", "PAPER",
  [B("bg-builtin-library"), PR("pr-old-scroll-01", 0.5, 0.95, 0.26, "Hebrew", "rise")],
  [K("Yeshua", "Yeshua", y=0.34, case="mixed", sub="his Hebrew name", sub_tone="orange", above="JESUS =")],
  intent="definition", arousal=5, cam=C("push_in"), sfx=[("page_turn", "Hebrew"), ("pop", "Yeshua")],
  cues=["[[BADGE: YESHUA]]"], notes="Ref 2 library word study.")
S("It means \"the Lord saves.\"", "c01", "VT-12", "PAPER",
  [B("bg-builtin-library"), L(CROWN, "support", 0.5, 0.46, 0.22, "peek", "Lord", "float")],
  [K("Yeshua = [The Lord Saves]", "means", y=0.7, case="mixed", tone="gold", build=True)],
  intent="definition", arousal=6, cam=C("tilt_up"), pause_after=0.3, sfx=[("sparkle", "saves")],
  notes="Ref A word equation built word by word; crown peeks in (God never a face).")
S("Around the age of thirty,", "c01", "VT-02", "EDEN",
  [B(GAL), PR("pr-fishing-boat-01", 0.82, 0.62, 0.1, 0, None, motion="boat")],
  [{"style": "counter", "to": 30, "text": "YEARS OLD", "at_word": "thirty", "x": 0.5, "y": 0.16}],
  intent="explain", arousal=5, shot="wide", cam=C("pan_rl"), frame=(0.5, 0.5, 1.0),
  sfx=[("tick", "thirty")], notes="Galilee crop 1 (wide); counter (Ref 4); boat bobs on the lake (living still).")
S("he began to teach.", "c01", "VT-05", "EDEN",
  [B(GAL), L(J_TEACH, x=0.4, feet=0.88, h=0.48, enter="slide_r", at=0, motion="idle_bob",
             poses=[{"asset": J_HEAL, "at_word": "teach"}])],
  [T("label", "JESUS", "teach", x=0.4, y=0.3)],
  intent="explain", arousal=5, cam=C("push_in"), frame=(0.42, 0.55, 1.4), sfx=[("whoosh_soft", 0)],
  notes="Galilee crop 2; name label above the head (not over it).")
S("Crowds followed him everywhere.", "c01", "VT-08", "EDEN",
  [B(GAL), L(J_TEACH, "support", 0.32, 0.88, 0.44, motion="idle_bob"),
   L("ch-crowd-followers-01", x=0.7, feet=0.9, h=0.4, enter="slide_r", at="Crowds", motion="idle_bob"),
   L("ch-crowd-followers-01", "fg", 0.86, 1.14, 0.7, blur=6)],
  [K("CROWDS", "Crowds", y=0.14, sub="everywhere")],
  intent="explain", arousal=5, cam=C("pan_lr"), frame=(0.55, 0.6, 1.5), sfx=[("crowd_shout", "Crowds")],
  notes="Galilee crop 3; foreground framing (Ref 1).")
S("He healed the sick", "c01", "VT-05", "EDEN",
  [B(GAL, blur=2), L(J_HEAL, x=0.36, feet=0.98, h=0.78, aura=True, motion="idle_bob")],
  [K("HEALED", "healed", x=0.74, y=0.2)],
  intent="explain", arousal=6, shot="close", cam=C("push_in", 1.08), frame=(0.4, 0.55, 2.0),
  sfx=[("magic", "healed")], notes="Galilee crop 4 (close).")
S("and gave sight to the blind.", "c01", "VT-05", "EDEN",
  [B(GAL, blur=2), L(J_HEAL, x=0.6, feet=0.98, h=0.78, aura=True, motion="idle_bob"),
   L("fx-builtin-halo", "ambient", 0.6, 0.45, 0.4, "fade", "sight")],
  [K("SIGHT", "sight", x=0.26, y=0.2, sub="to the blind")],
  intent="explain", arousal=6, shot="close", cam=C("pull_out"), frame=(0.6, 0.5, 1.8),
  sfx=[("sparkle", "sight")], notes="Galilee crop 5; halo on 'sight'; word moves to the free side.")
S("He even touched a man covered in leprosy,", "c01", "VT-09", "EDEN",
  [B(GAL, blur=2), L(J_HEAL, x=0.32, feet=0.95, h=0.66, aura=True),
   L("ch-leper-01", x=0.7, feet=0.95, h=0.6, enter="slide_r", at="man", motion="idle_bob")],
  [K("LEPROSY", "leprosy", y=0.12, tone="red"), T("emote", "!", "touched", x=0.7, y=0.24)],
  intent="emotion_peak", arousal=7, cam=C("push_in"), frame=(0.5, 0.6, 1.4), sfx=[("hit", "touched")],
  notes="Galilee crop 6; two-shot.")
S("a man no one else would come near.", "c01", "VT-09", "EDEN",
  [B(GAL, blur=5), L("ch-leper-01", x=0.62, feet=1.0, h=0.82, motion="idle_bob")],
  [T("stack", "UNCLEAN", "man", x=0.24, y=0.2), T("stack", "ALONE", "one", x=0.24, y=0.32),
   T("stack", "no one came near", "near", x=0.24, y=0.44)],
  intent="emotion_peak", arousal=6, shot="close", cam=C("push_in", 1.06), frame=(0.62, 0.5, 2.0), grade="sepia",
  focus={"at_word": 0, "bg_blur": 6, "bg_grey": 0.6}, sfx=[("wind_gust", "near")],
  notes="Close on the leper; Ref A tag stack; Ref 3 focus pull + grey.")
S("He ate with tax collectors and outcasts,", "c01", "VT-05", "EXILE",
  [B(JER), L(J_TEACH, x=0.3, feet=0.9, h=0.5, motion="idle_bob"),
   PR("pr-bread-basket-01", 0.46, 0.9, 0.1, "ate"), PR("pr-coin-pouch-01", 0.54, 0.88, 0.07, "tax")],
  [T("stack", "TAX COLLECTORS", "tax", x=0.72, y=0.18), T("stack", "OUTCASTS", "outcasts", x=0.72, y=0.3)],
  intent="explain", arousal=5, shot="wide", cam=C("pan_lr"), frame=(0.5, 0.5, 1.0),
  sfx=[("pop", "ate"), ("coin", "tax")], notes="Jerusalem street crop 1 (wide); props on the nouns.")
S("and the religious leaders were furious.", "c01", "VT-03", "CURSE",
  [B(JER), L("ch-religious-leaders-01", x=0.64, feet=0.95, h=0.66, enter="slide_r", at="leaders", motion="shake")],
  [K("FURIOUS", "furious", x=0.26, y=0.2, tone="red"), T("emote", "!", "furious", x=0.64, y=0.22)],
  intent="contrast", arousal=7, cam=C("push_in", 1.08), frame=(0.62, 0.55, 1.6), grade="fire",
  sfx=[("crowd_shout", "furious")], notes="Street crop 2; fire grade.")
S("Then one day, a paralysed man was lowered through a roof to reach him.", "c01", "VT-05", "EXILE",
  [B(JER), L(J_TEACH, "support", 0.3, 0.9, 0.5),
   L("ch-paralysed-man-01", x=0.62, feet=0.62, h=0.34, enter="drop", at="lowered", motion="sway")],
  [K("THROUGH [THE ROOF]", "roof", x=0.5, y=0.12)],
  intent="explain", arousal=6, cam=C("tilt_up"), frame=(0.55, 0.45, 1.4), sfx=[("swoosh_up", "lowered")],
  notes="Street crop 3; the man drops in on ropes.")
S("And Jesus said something no ordinary teacher would ever say.", "c01", "VT-04", "EXILE",
  [B(JER, blur=4), L(J_TEACH, x=0.36, feet=1.04, h=0.95, motion="idle_bob")],
  [K("NO ORDINARY [TEACHER]", "ordinary", x=0.72, y=0.22), T("emote", "!", "say", x=0.36, y=0.06)],
  intent="question", arousal=7, shot="close", cam=C("push_in", 1.08), sfx=[("riser", "say")],
  notes="Close-up on Jesus (bottom crop intended); riser into the line.")
S("Your sins are forgiven.", "c01", "VT-13", "GLORY",
  [B(JER, blur=6), L(J_TEACH, x=0.36, feet=1.04, h=0.95, aura=True),
   L("fx-builtin-rays", "ambient", 0.36, 0.3, 0.8, "fade", "forgiven")],
  [T("bubble", "Your sins are forgiven.", 0, x=0.72, y=0.26)],
  intent="reveal", arousal=8, shot="close", cam=C("push_in", 1.06), grade="glow",
  focus={"at_word": "forgiven", "bg_blur": 6, "bg_grey": 0.5}, sfx=[("choir_swell", "forgiven")],
  notes="Bubble beside the face; rays on 'forgiven'.")
S("And only God can forgive sins.", "c01", "VT-12", "GLORY",
  [B("bg-builtin-glory"), L(CROWN, x=0.5, feet=0.6, h=0.36, enter="rise", at="God", motion="float")],
  [K("ONLY [GOD]", "God", y=0.76, tone="gold")],
  intent="reveal", arousal=8, cam=C("push_in"), pause_after=0.8, sfx=[("boom_low", "God")], cues=["[[PAUSE]]"],
  notes="Crown symbol rises; text below it, no overlap.")
S("The Word became flesh, and lived among us.", "c01", "VT-07", "PAPER",
  [B("bg-builtin-bible_page")],
  [{"style": "verse_card", "plain": True, "ref": "John 1:14", "text": "The Word became flesh, and lived among us.",
    "highlight": ["became flesh"], "at_word": 0, "anim": "type_on"}],
  speaker="VERSE", intent="scripture", arousal=6, shot="card", cam=C("push_in", 1.06),
  sfx=[("page_turn", 0), ("boom_low", "flesh")], cues=["[[QUOTE: John 1:14]]", "[[SFX: boom]]"],
  notes="Full-page scripture (Ref 2/3). WEB John 1:14a.")
S("So the Bible's answer is clear.", "c01", "VT-06", "PAPER",
  [B("bg-builtin-bible_page", blur=4), L(PRES + "book-01", x=0.3, feet=1.04, h=0.8, enter="slide_up", at=0)],
  [K("CLEAR [ANSWER]", "clear", x=0.68, y=0.3)],
  intent="explain", arousal=5, cam=C("pull_out"), sfx=[("whoosh_soft", 0)],
  notes="Ref 3 presenter peek over the same page (replaces v1's empty grid moment).")
S("Jesus was not just a good man. He was God, come close.", "c01", "VT-14", "GLORY",
  [B("bg-builtin-glory"), L(J_TEACH, x=0.3, feet=0.95, h=0.7, enter="slide_r", at=0, aura=True),
   L(CROWN, "support", 0.3, 0.2, 0.12, "peek", "God", "float")],
  [K("Good Man", "good", x=0.68, y=0.3, case="mixed", exit={"type": "shatter", "at_word": "God"}),
   K("God, [Come Close]", "God", x=0.68, y=0.3, case="mixed", tone="gold")],
  intent="reveal", arousal=8, cam=C("push_in", 1.08), sfx=[("glass", "God"), ("choir_swell", "close")],
  notes="Ref 1 text shatter: Good Man breaks, God, Come Close replaces it.")

# ================================================================ c02 THE CROSS — Golgotha painting carries 7 crops
S("But that claim got him killed.", "c02", "VT-15", "CURSE",
  [B(GOLG), L(CROSS, x=0.5, feet=0.84, h=0.62, motion="none")],
  [{"style": "chapter_title", "text": "THE CROSS", "number": 2, "at_word": 0, "x": 0.5, "y": 0.4},
   {"style": "big_word", "text": "KILLED", "at_word": "killed", "x": 0.5, "y": 0.42, "behind": True, "tone": "red"}],
  intent="consequence", arousal=8, shot="wide", cam=C("push_in"), frame=(0.5, 0.5, 1.0), grade="dark",
  transition_in="dissolve", sfx=[("wind_gust", "claim"), ("thud", "killed")], cues=["[[MOOD: judgment]]"],
  notes="Golgotha crop 1; same painting as the opening (Ref 3 bookend).")
S("On his last night, he prayed alone in a garden called Gethsemane,", "c02", "VT-02", "EXILE",
  [B(GETH), L("ch-jesus-praying-01", x=0.46, feet=0.86, h=0.42, enter="fade", at="prayed", motion="idle_bob")],
  [K("GETHSEMANE", "Gethsemane", y=0.14, size="small", above="his last night")],
  intent="explain", arousal=6, shot="wide", cam=C("pan_rl"), frame=(0.5, 0.5, 1.0), grade="night",
  sfx=[("crickets_night", "prayed")], notes="Garden wide.")
S("so troubled that his sweat fell like drops of blood.", "c02", "VT-05", "EXILE",
  [B(GETH), L("ch-jesus-praying-01", x=0.46, feet=0.9, h=0.62, motion="idle_bob"),
   L("fx-builtin-spotlight", "ambient", 0.46, 0.5, 0.9, "fade", "sweat")],
  [K("TROUBLED", "troubled", x=0.5, y=0.12, tone="red", sub="sweat like drops of blood")],
  intent="emotion_peak", arousal=8, shot="close", cam=C("push_in", 1.06), frame=(0.46, 0.6, 1.8), grade="spot",
  sfx=[("heartbeat", "troubled")], notes="Ref 3 slow, spot grade, heartbeat; no blood drawn.")
S("The leaders arrested him at night", "c02", "VT-03", "CURSE",
  [B(PIL), L("ch-religious-leaders-01", x=0.34, feet=0.92, h=0.56, enter="slide_l", at="leaders", flip=True),
   PR("pr-torch-01", 0.56, 0.6, 0.2, "night", motion="sway")],
  [K("ARRESTED", "arrested", x=0.74, y=0.18, tone="red", sub="at night")],
  intent="explain", arousal=7, cam=C("pan_lr"), frame=(0.4, 0.55, 1.4), grade="night",
  sfx=[("flame_whoosh", "night"), ("hit", "arrested")], notes="Court crop 1 (left side); torch prop.")
S("and handed him to the Roman governor, Pontius Pilate.", "c02", "VT-03", "CURSE",
  [B(PIL), L("ch-pilate-01", x=0.66, feet=0.92, h=0.58, enter="slide_r", at="Pilate", motion="idle_bob")],
  [T("label", "PONTIUS PILATE", "Pilate", x=0.3, y=0.2, size="big", traits=["Roman governor", "judge of Judea"])],
  intent="explain", arousal=6, cam=C("pan_rl"), frame=(0.6, 0.55, 1.3), cues=["[[BADGE: PILATE]]"],
  sfx=[("whoosh_soft", "Pilate")], notes="Court crop 2; big name + stacked traits (Ref 4) on the free side.")
S("Pilate found no crime in him.", "c02", "VT-04", "PAPER",
  [B(PIL), L("ch-pilate-01", x=0.64, feet=0.98, h=0.78), PR("pr-water-bowl-01", 0.4, 0.92, 0.1, "crime", "rise")],
  [{"style": "checklist", "items": ["Guilty?", "No crime"], "item_words": ["found", "crime"], "at_word": "found",
    "x": 0.26, "y": 0.3}, T("emote", "…", "him", x=0.64, y=0.12)],
  intent="explain", arousal=5, cam=C("push_in"), frame=(0.62, 0.5, 1.7), sfx=[("tick", "crime")],
  notes="Court crop 3; Ref 4 checklist ticks.")
S("But the crowd shouted, \"Crucify him!\"", "c02", "VT-08", "CURSE",
  [B(PIL), L("ch-crowd-angry-01", x=0.5, feet=0.9, h=0.5, enter="rise", at="crowd", motion="shake"),
   L("ch-crowd-angry-01", "fg", 0.5, 1.12, 0.6, blur=6)],
  [T("bubble", "Crucify him!", "Crucify", x=0.22, y=0.18, size="small"),
   T("bubble", "Crucify him!", "him", x=0.5, y=0.1, size="small"),
   T("bubble", "Crucify!", "him", x=0.78, y=0.2, size="small")],
  intent="emotion_peak", arousal=9, cam=C("push_in", 1.08), frame=(0.5, 0.6, 1.2), grade="fire",
  sfx=[("crowd_shout", "crowd"), ("hit", "Crucify")], cues=["[[SFX: impact]]"],
  notes="Crowd chant bubbles; crowd from behind in the foreground (Ref 4/Ref A).")
S("So he was beaten,", "c02", "VT-05", "CURSE",
  [B(GOLG, blur=4), PR("pr-roman-sword-01", 0.5, 0.82, 0.34, 0)],
  [K("BEATEN", "beaten", y=0.16, tone="red")],
  intent="consequence", arousal=9, cam=C("push_in", 1.08), frame=(0.3, 0.5, 1.6), grade="dark",
  sfx=[("hit", "beaten")], notes="Golgotha crop 2; Ref 4 prop swap on one painting (sword → thorns → hammer).")
S("mocked with a crown of thorns,", "c02", "VT-05", "CURSE",
  [B(GOLG, blur=4), PR("pr-purple-robe-01", 0.4, 0.86, 0.3, "mocked"),
   PR("pr-crown-of-thorns-01", 0.62, 0.64, 0.2, "thorns")],
  [K("MOCKED", "mocked", y=0.16, tone="red")],
  intent="consequence", arousal=9, cam=C("pan_lr"), frame=(0.5, 0.5, 1.6), grade="dark",
  sfx=[("whoosh_soft", "mocked"), ("hit", "thorns")], notes="Golgotha crop 3; prop swap continues.")
S("and nailed to a cross outside Jerusalem.", "c02", "VT-05", "CURSE",
  [B(GOLG, blur=2), L(CROSS, x=0.6, feet=0.9, h=0.7, motion="none"),
   PR("pr-hammer-nails-01", 0.3, 0.8, 0.2, "nailed", "drop")],
  [K("NAILED", "nailed", x=0.3, y=0.16, tone="red", sub="outside Jerusalem")],
  intent="consequence", arousal=9, cam=C("pull_out"), frame=(0.55, 0.5, 1.4), grade="dark",
  sfx=[("hammer_clang", "nailed"), ("thud", "cross")], notes="Golgotha crop 4.")
S("At noon, darkness covered the whole land for three hours.", "c02", "VT-02", "CURSE",
  [B(GOLG), L(J_CROSS, x=0.5, feet=0.86, h=0.62, enter="fade", at="noon", motion="none"),
   PR("pr-dark-sun-01", 0.82, 0.26, 0.16, "darkness", "fade")],
  [{"style": "counter", "to": 3, "text": "HOURS", "at_word": "three", "x": 0.24, "y": 0.16, "tone": "white"},
   T("stack", "darkness over the land", "darkness", x=0.24, y=0.28)],
  intent="emotion_peak", arousal=9, shot="wide", cam=C("pull_out", 1.05), frame=(0.5, 0.5, 1.0), grade="spot",
  pause_after=0.8, sfx=[("thunder", "darkness"), ("heartbeat", "covered"), ("boom_low", "hours")],
  notes="Darkest moment; Ref 3 slow pace (one long shot, slow pull); respectful distance.")
S("That's the human reason he died.", "c02", "VT-04", "PAPER",
  [L(PRES + "think-01", x=0.5, feet=1.04, h=0.86, enter="slide_up", at=0)],
  [K("HUMAN [REASON]", "human", y=0.08, size="small")],
  intent="explain", arousal=5, freeze_prev=True, cam=C("push_in", 1.05), sfx=[("whoosh_soft", 0)],
  notes="Freeze-frame presenter interrupt #2 over the frozen cross.")
S("But the Bible gives a deeper reason.", "c02", "VT-06", "PAPER",
  [B("bg-builtin-bible_page", blur=4), L(PRES + "book-01", x=0.28, feet=1.04, h=0.8, poses=[P("point", "deeper")])],
  [K("DEEPER [REASON]", "deeper", x=0.68, y=0.3, tone="gold")],
  intent="reveal", arousal=6, cam=C("push_in"), sfx=[("riser", "reason")], cues=["[[SFX: riser]]"],
  notes="Presenter peek over the page (Ref 3) leads into the verse.")
S("For the wages of sin is death, but the free gift of God is eternal life in Christ Jesus our Lord.", "c02", "VT-07",
  "PAPER", [B("bg-builtin-bible_page"), PR("pr-gift-box-01", 0.86, 0.92, 0.14, "gift", motion="pulse")],
  [{"style": "verse_card", "plain": True, "ref": "Romans 6:23",
    "text": "For the wages of sin is death, but the free gift of God is eternal life in Christ Jesus our Lord.",
    "highlight": ["wages of sin is death", "free gift of God"], "at_word": 0, "anim": "type_on"}],
  speaker="VERSE", intent="scripture", arousal=6, shot="card", cam=C("pan_lr", 1.05),
  sfx=[("page_turn", 0), ("sparkle", "gift")], cues=["[[QUOTE: Romans 6:23]]"],
  notes="Full page; highlight sweeps on the two halves; gift box pops in the free corner.")
S("Every wrong we do has a cost.", "c02", "VT-10", "CURSE",
  [B("bg-builtin-desk"), PR("pr-scales-01", 0.34, 0.86, 0.36, "wrong", "drop", "sway"),
   PR("pr-coin-pouch-01", 0.56, 0.84, 0.12, "cost")],
  [K("WRONG = [COST]", "cost", x=0.7, y=0.2, build=True)],
  intent="consequence", arousal=7, cam=C("push_in"), sfx=[("thud", "wrong"), ("coin", "cost")],
  notes="Ref A word equation; scales + coins on the desk.")
S("And the cost is death.", "c02", "VT-15", "CURSE",
  [B("bg-builtin-desk", blur=4), PR("pr-scales-01", 0.5, 0.9, 0.4, 0, None, "sway")],
  [{"style": "big_word", "text": "DEATH", "at_word": "death", "x": 0.5, "y": 0.42, "behind": True, "tone": "red"}],
  intent="consequence", arousal=8, cam=C("push_in", 1.08), frame=(0.5, 0.55, 1.4), grade="dark", pause_after=0.5,
  sfx=[("boom_low", "death")], notes="Punch-in on the scales; DEATH behind them.")
S("About seven hundred years earlier,", "c02", "VT-11", "PAPER",
  [B("bg-builtin-speedlines")],
  [{"style": "counter", "to": 700, "text": "YEARS EARLIER", "at_word": "seven", "x": 0.5, "y": 0.4}],
  intent="explain", arousal=6, cam=C("push_in", 1.08), transition_in="flash", sfx=[("whip", 0), ("riser", "years")],
  notes="Ref 1 speed-lines time jump + count (Ref 4).")
S("the prophet Isaiah wrote this.", "c02", "VT-11", "PAPER",
  [B("bg-builtin-library"), PR("pr-old-scroll-01", 0.5, 0.9, 0.3, "wrote", "rise")],
  [K("ISAIAH", "Isaiah", y=0.2, above="the prophet")],
  intent="explain", arousal=5, cam=C("pull_out"), sfx=[("page_turn", "wrote")], notes="Library + scroll.")
S("He was pierced for our transgressions. He was crushed for our iniquities.", "c02", "VT-07", "CURSE",
  [B(GOLG, blur=4), L(J_CROSS, x=0.28, feet=0.92, h=0.72, enter="fade", at="pierced", motion="none")],
  [{"style": "verse_card", "ref": "Isaiah 53:5", "text": "He was pierced for our transgressions. He was crushed for our iniquities.",
    "highlight": ["for our transgressions", "for our iniquities"], "at_word": 0, "x": 0.7, "y": 0.42, "anim": "pop"}],
  speaker="VERSE", intent="scripture", arousal=7, shot="card", cam=C("pan_rl", 1.05), grade="dark",
  sfx=[("heartbeat", "pierced"), ("thud", "crushed")], cues=["[[QUOTE: Isaiah 53:5]]"],
  notes="Golgotha crop 5; quote card beside the subject (Ref A/D). WEB Isaiah 53:5a.")
S("Jesus didn't die for his own sins. He had none. He died for ours.", "c02", "VT-14", "CURSE",
  [B(GOLG), L(J_CROSS, x=0.32, feet=0.95, h=0.8, motion="none")],
  [K("His Sins", "sins", x=0.7, y=0.28, case="mixed", exit={"type": "strike", "at_word": "ours"}, strike_to="Ours"),
   T("stack", "He had none", "none", x=0.7, y=0.56)],
  intent="reveal", arousal=8, cam=C("push_in"), frame=(0.4, 0.5, 1.4), grade="dark", pause_after=0.8,
  sfx=[("pop", "none"), ("stamp", "ours")], cues=["[[PAUSE]]"], notes="Golgotha crop 6; Ref 2 strike correction.")
S("John's Gospel records his last cry as one Greek word.", "c02", "VT-13", "CURSE",
  [B(GOLG), L(J_CROSS, x=0.5, feet=0.95, h=0.85, motion="none"),
   L("fx-builtin-rays", "ambient", 0.5, 0.3, 0.8, "fade", "Greek")],
  [K("HIS LAST [CRY]", "cry", x=0.5, y=0.86, size="small", sub="one Greek word")],
  intent="explain", arousal=7, shot="close", cam=C("tilt_up", 1.05), frame=(0.5, 0.4, 2.2), grade="spot",
  sfx=[("wind_gust", "cry")], notes="Golgotha crop 7 (extreme close); text at the bottom, away from the face.")
S("Tetelestai. \"It is finished.\"", "c02", "VT-11", "PAPER",
  [B("bg-builtin-library")],
  [{"style": "dict", "text": "Tetelestai", "original": "τετέλεσται", "translit": "teh-teh-LESS-tie",
    "defs": ["It is finished", "Paid in full"], "at_word": 0, "x": 0.5, "y": 0.45}],
  intent="definition", arousal=8, cam=C("push_in"), sfx=[("page_turn", 0), ("boom_low", "finished")],
  cues=["[[BADGE: TETELESTAI]]"], notes="Dictionary card (Ref A/1): original + sounds-like + meanings.")
S("The debt was paid.", "c02", "VT-12", "GLORY",
  [B("bg-builtin-desk"), PR("pr-debt-paper-01", 0.5, 0.86, 0.34, "debt", cross={"at_word": "paid"})],
  [K("DEBT", "debt", y=0.14, tone="red"), K("PAID", "paid", y=0.14, tone="gold")],
  intent="reveal", arousal=8, cam=C("push_in", 1.08), grade="glow", pause_after=0.8, sfx=[("stamp", "paid")],
  notes="DEBT → PAID swap; the debt paper gets slashed.")

# ================================================================ c03 THE EMPTY TOMB — tomb painting carries 5 crops
S("And that wasn't the end of the story.", "c03", "VT-02", "EXILE",
  [B(TOMB), PR("pr-tomb-stone-01", 0.6, 0.88, 0.4, 0, None)],
  [{"style": "chapter_title", "text": "THE EMPTY TOMB", "number": 3, "at_word": 0, "x": 0.5, "y": 0.4},
   K("NOT [THE END]", "end", y=0.14)],
  intent="hook", arousal=6, shot="wide", cam=C("pan_lr"), frame=(0.5, 0.5, 1.0), grade="night",
  transition_in="flash", sfx=[("crickets_night", 0)], cues=["[[MOOD: divine]]"], notes="Tomb crop 1 (night wide).")
S("His body was laid in a stone tomb,", "c03", "VT-05", "EXILE",
  [B(TOMB), PR("pr-linen-cloths-01", 0.4, 0.9, 0.08, "laid")],
  [K("STONE [TOMB]", "tomb", y=0.14, size="small")],
  intent="explain", arousal=6, cam=C("push_in"), frame=(0.55, 0.6, 1.5), grade="night", sfx=[("pop", "laid")],
  notes="Tomb crop 2.")
S("and a heavy stone was rolled across the door.", "c03", "VT-05", "EXILE",
  [B(TOMB), PR("pr-tomb-stone-01", 0.62, 0.9, 0.46, "rolled", "slide_l")],
  [K("HEAVY [STONE]", "heavy", x=0.26, y=0.18)],
  intent="explain", arousal=6, cam=C("pull_out"), frame=(0.6, 0.6, 1.8), grade="night",
  sfx=[("stone_roll", "rolled"), ("thud", "door")], notes="Tomb crop 3; stone seals the door.")
S("Three days later,", "c03", "VT-02", "GLORY",
  [B("bg-builtin-speedlines")],
  [{"style": "counter", "to": 3, "text": "DAYS LATER", "at_word": "Three", "x": 0.5, "y": 0.4}],
  intent="explain", arousal=7, cam=C("push_in", 1.08), transition_in="flash", sfx=[("whip", 0)],
  notes="Ref 1 speed-lines time jump.")
S("a woman named Mary came to the tomb at sunrise.", "c03", "VT-02", "EDEN",
  [B(TOMB), PR("pr-tomb-stone-01", 0.62, 0.88, 0.32, 0, None),
   L("ch-mary-01", x=0.24, feet=0.88, h=0.36, enter="slide_l", at="Mary", motion="walk_r")],
  [T("label", "MARY", "Mary", x=0.24, y=0.42), K("SUNRISE", "sunrise", x=0.62, y=0.14, size="small")],
  intent="explain", arousal=6, shot="wide", cam=C("pan_lr"), frame=(0.5, 0.5, 1.0), grade="glow",
  sfx=[("whoosh_soft", "Mary")], notes="Tomb crop 4: same painting at sunrise; Mary walks.")
S("The stone was rolled away.", "c03", "VT-09", "GLORY",
  [B(TOMB), PR("pr-tomb-stone-01", 0.86, 0.9, 0.32, "rolled", "slide_r"), L("ch-mary-01", x=0.3, feet=0.92, h=0.5)],
  [K("ROLLED [AWAY]", "away", x=0.6, y=0.14), T("emote", "!", "away", x=0.3, y=0.34)],
  intent="reveal", arousal=8, cam=C("push_in"), frame=(0.55, 0.6, 1.4), grade="glow",
  sfx=[("stone_roll", "rolled")], notes="Tomb crop 5.")
S("The tomb was empty.", "c03", "VT-09", "GLORY",
  [B(TOMB), L("fx-builtin-rays", "ambient", 0.62, 0.5, 0.7, "fade", "empty")],
  [{"style": "big_word", "text": "EMPTY", "at_word": "empty", "x": 0.5, "y": 0.4, "behind": True, "tone": "gold"}],
  intent="reveal", arousal=9, shot="close", cam=C("push_in", 1.08), frame=(0.62, 0.6, 2.2), grade="glow",
  focus={"at_word": "empty", "bg_blur": 3, "bg_grey": 0.2}, pause_after=0.5,
  sfx=[("boom_low", "empty"), ("choir_swell", "empty")], cues=["[[SFX: boom]]"],
  notes="Extreme close on the open door; light pours out.")
S("His followers saw him alive.", "c03", "VT-13", "GLORY",
  [B(GAL), L(J_RISEN, x=0.36, feet=0.88, h=0.5, enter="fade", at="saw", aura=True, motion="float"),
   L("ch-disciples-01", x=0.72, feet=0.9, h=0.44, enter="slide_r", at="followers", motion="idle_bob")],
  [K("ALIVE", "alive", y=0.14, tone="gold")],
  intent="reveal", arousal=9, shot="wide", cam=C("pull_out"), frame=(0.5, 0.55, 1.1), grade="glow",
  sfx=[("choir_swell", "saw"), ("sparkle", "alive")], notes="Galilee painting returns, bright (ring).")
S("Frightened fishermen became fearless,", "c03", "VT-05", "GLORY",
  [B(GAL), L("ch-disciples-01", x=0.62, feet=0.95, h=0.62, motion="idle_bob"),
   PR("pr-fishing-net-01", 0.88, 0.94, 0.16, "fishermen")],
  [K("FRIGHTENED", "Frightened", x=0.28, y=0.22, tone="white", exit={"type": "shatter", "at_word": "fearless"}),
   K("FEARLESS", "fearless", x=0.28, y=0.22)],
  intent="contrast", arousal=7, cam=C("push_in"), frame=(0.6, 0.6, 1.6), sfx=[("glass", "fearless")],
  notes="Ref 1 shatter: FRIGHTENED breaks into FEARLESS.")
S("and the message spread across the world.", "c03", "VT-02", "GLORY",
  [B(GAL)],
  [K("ACROSS [THE WORLD]", "world", y=0.14)],
  intent="explain", arousal=7, shot="wide", cam=C("pull_out", 1.08), frame=(0.5, 0.5, 1.0),
  connectors=[{"type": "route", "from": [0.15, 0.75], "to": [0.85, 0.45], "at_word": "message",
               "icon": "pr-old-scroll-01", "travel_s": 2.0}],
  sfx=[("whip", "spread")], notes="Route animation (Ref 2/4): the scroll travels out over the hills.")
S("So, Richard, why would anyone die for people he never met?", "c03", "VT-03", "PAPER",
  [B(OFF, blur=3), L(PRES + "point-01", x=0.24, feet=0.98, h=0.76, enter="slide_l", at=0),
   L("ch-richard-arms-crossed-01", x=0.74, feet=0.98, h=0.8, enter="slide_r", at="Richard", flip=True)],
  [T("emote", "?", "why", x=0.74, y=0.12), K("WHY?", "why", x=0.49, y=0.14, size="small")],
  intent="callback", arousal=6, cam=C("push_in"), sfx=[("whoosh_soft", "Richard")], notes="Callback to Richard.")
S("Because he loved them.", "c03", "VT-12", "GLORY",
  [B("bg-builtin-glory"), L(J_RISEN, x=0.4, feet=0.95, h=0.7, enter="rise", at="loved", aura=True, motion="float"),
   PR("pr-heart-01", 0.76, 0.46, 0.16, "loved", motion="pulse")],
  [K("HE LOVED [THEM]", "loved", y=0.12, tone="gold")],
  intent="emotion_peak", arousal=9, cam=C("push_in", 1.06), pause_after=0.8,
  sfx=[("sparkle", "loved"), ("choir_swell", "Because")], cues=["[[PAUSE]]"], notes="LOVE answer.")
S("He came to give his life as a ransom for many.", "c03", "VT-07", "GLORY",
  [B("bg-builtin-glory"), L(J_RISEN, x=0.28, feet=0.95, h=0.7, enter="fade", at="life", aura=True, motion="float")],
  [{"style": "verse_card", "ref": "Mark 10:45", "text": "…to give his life as a ransom for many.",
    "highlight": ["ransom for many"], "at_word": 0, "x": 0.7, "y": 0.42, "anim": "pop"}],
  speaker="VERSE", intent="scripture", arousal=7, shot="card", cam=C("pan_lr", 1.05), sfx=[("page_turn", 0)],
  cues=["[[QUOTE: Mark 10:45]]"], notes="WEB Mark 10:45 end; quote card beside him.")
S("That includes you.", "c03", "VT-04", "PAPER",
  [L(PRES + "point-01", x=0.5, feet=1.04, h=0.86, enter="slide_up", at=0)],
  [T("label", "YOU", "you", x=0.5, y=0.08, size="big")],
  intent="callback", arousal=8, freeze_prev=True, cam=C("push_in", 1.05), sfx=[("whoosh_soft", 0), ("pop", "you")],
  notes="Freeze-frame presenter interrupt #3 + Ref 1 YOU tag (above the head).")
S("Who was Jesus? The Son of God who took your place.", "c03", "VT-16", "GLORY",
  [B("bg-builtin-grid")],
  [{"style": "tiles", "shape": "circle", "items": [{"asset": J_TEACH, "label": "THE MAN", "at_word": "Who"},
                                                    {"asset": J_CROSS, "label": "THE CROSS", "at_word": "took"},
                                                    {"asset": J_RISEN, "label": "ALIVE", "at_word": "place"}],
    "at_word": "Who", "x": 0.5, "y": 0.62},
   K("SON OF [GOD]", "Son", y=0.16, tone="gold")],
  intent="list", arousal=8, cam=C("pull_out"), sfx=[("pop", "Who"), ("pop", "took"), ("pop", "place")],
  notes="Recap: the same three medallions as the menu (Ref 1/2 circle tiles).")
S("Why did he die? So you could live.", "c03", "VT-14", "GLORY",
  [B(GOLG), L(CROSS, x=0.5, feet=0.84, h=0.62, motion="none"),
   L("fx-builtin-rays", "ambient", 0.5, 0.4, 0.8, "fade", "live")],
  [K("Die", "die", y=0.16, case="mixed", tone="red", exit={"type": "strike", "at_word": "live"},
     strike_to="So You Could Live")],
  intent="reveal", arousal=9, cam=C("pull_out"), frame=(0.5, 0.5, 1.3), grade="glow",
  sfx=[("choir_swell", "live")], notes="Bookend (Ref 3): the opening cross, now in light; strike Die → Live.")
S("The only question left is what you'll do with him.", "c03", "VT-15", "GLORY",
  [B("bg-builtin-glory"), L(CROSS, "support", 0.5, 0.62, 0.3, motion="none"),
   L("fx-builtin-endscreen", "ambient", 0.5, 0.5, 1.0, "fade", "him")],
  [K("YOUR [CHOICE]", "question", y=0.14)],
  intent="callback", arousal=6, cam=C("push_in", 1.04), pause_after=3.0, exit_transition="iris_out", hud=False,
  sfx=[("sparkle", "question")],
  notes="End: YOUR CHOICE over a small cross; no presenter behind the end-screen boxes (v1 fix).")

# ---------------------------------------------------------------- safety: same words as v1 -> cached voice, 0 credits
_v1 = json.loads((HERE / "plan_v1.json").read_text(encoding="utf-8"))
for _ch in ("c00", "c01", "c02", "c03"):
    _a = " ".join(s["text"] for s in _v1["scenes"] if s["chapter"] == _ch)
    _b = " ".join(s["text"] for s in SCENES if s["chapter"] == _ch)
    assert _a == _b, f"chapter {_ch}: spoken text differs from v1 (would cost new voice credits)"
_spk = [(s["speaker"], s["chapter"]) for s in _v1["scenes"]]
assert all(s["camera"]["move"] != "hold" for s in SCENES)


# ---------------------------------------------------------------- top level
def first(ch):
    return next(s["id"] for s in SCENES if s["chapter"] == ch)


def last(ch):
    return [s["id"] for s in SCENES if s["chapter"] == ch][-1]


def used_in(asset):
    return [s["id"] for s in SCENES if any(L_["asset"] == asset for L_ in s["layers"])]


plan = {
    "version": 2,
    "meta": {"title": "Who Was Jesus? Why He Died?", "format": "argument", "duration_target_min": 3, "fps": 30,
             "resolution": [1920, 1080], "language": "en", "translation": "WEB"},
    "cast": {
        "NARRATOR": {"role": "narrator", "asset": "ch-presenter-explain-01"},
        "VERSE": {"role": "verse"},
        "RICHARD": {"role": "character", "asset": "ch-richard-pointing-01", "trait": "sceptic, stocky, glasses"},
    },
    "pronunciations": [{"from": "Yeshua", "to": "yeh-SHOO-ah"}, {"from": "Tetelestai", "to": "teh-teh-LESS-tie"},
                       {"from": "Pontius Pilate", "to": "PON-chus PIE-lut"}],
    "chapters": [
        {"id": "c00", "title": "The Question", "first_scene": first("c00"), "icon": CROSS},
        {"id": "c01", "title": "The Man", "number": 1, "first_scene": first("c01"), "icon": J_TEACH},
        {"id": "c02", "title": "The Cross", "number": 2, "first_scene": first("c02"), "icon": CROSS},
        {"id": "c03", "title": "The Empty Tomb", "number": 3, "first_scene": first("c03"), "icon": "pr-tomb-stone-01"},
    ],
    "music_segments": [
        {"id": "m01", "first_scene": first("c00"), "last_scene": last("c00"), "mood": "mystery", "gain_db": -21},
        {"id": "m02", "first_scene": first("c01"), "last_scene": last("c01"), "mood": "warm", "gain_db": -21},
        {"id": "m03", "first_scene": first("c02"), "last_scene": last("c02"), "mood": "somber", "gain_db": -21},
        {"id": "m04", "first_scene": first("c03"), "last_scene": last("c03"), "mood": "hopeful", "gain_db": -21},
    ],
    "assets": ASSETS,
    "motifs": [
        {"id": "MOT-CROSS", "asset": CROSS, "scenes": used_in(CROSS)},
        {"id": "MOT-CROWN", "asset": CROWN, "scenes": used_in(CROWN)},
        {"id": "MOT-STONE", "asset": "pr-tomb-stone-01", "scenes": used_in("pr-tomb-stone-01")},
    ],
    "scenes": SCENES,
    "qc": {
        "warnings": [
            "Mix line — Ref A: history montage cold open, tag stacks, word equations (WRONG = COST, Yeshua = The Lord "
            "Saves), dictionary card · Ref 1: punch-in crops (Galilee 6, Golgotha 7, tomb 5), foreground framing, text "
            "shatter ×2, speed-line time jumps ×2, freeze-frame presenter ×3, YOU tag · Ref 2: library word study, "
            "full-page verses, strike corrections ×2, circle tiles, route · Ref 3: presenter peek over the page ×3, "
            "contrast/bookend cross, focus pulls, slow spot-graded darkness, big words behind · Ref 4/5: topic "
            "medallions menu, counters ×4, Richard/Pilate stacked traits, red slashes on props, checklist, prop swap "
            "on one painting, crowd from behind, living water (boat).",
            "Same spoken text per chapter as v1 (asserted in build_plan.py) → cached voice, 0 credits. Scenes were "
            "split at sentence parts only; re-timing comes from the cached word timings.",
            "Bottom-edge crops are intended only for the presenter peek/interrupts, close-ups and blurred foreground crowds.",
            "No painted-sky clouds (v1 fix); no presenter behind the end-screen boxes (v1 fix).",
        ],
        "doubt_scenes": [],
        "cue_coverage": {"script": {"MOOD": 4, "SFX": 5, "BADGE": 4, "QUOTE": 4, "PAUSE": 5}, "planned": {}},
    },
}

# reuse prompts from ref4-demo for the copied images; keep any prompt already filled in plan_v1.json
src = json.loads((HERE.parent / "ref4-demo" / "plan.json").read_text(encoding="utf-8"))
old = {a["id"]: a for a in src["assets"]}
prev = {a["id"]: a for a in _v1.get("assets", [])}
for a in ASSETS:
    if a["id"] in REUSED and a["id"] in old:
        a["prompt"] = old[a["id"]]["prompt"]
        a["reused"] = True
    elif prev.get(a["id"], {}).get("prompt"):
        a["prompt"] = prev[a["id"]]["prompt"]
    if prev.get(a["id"], {}).get("batch"):
        a["batch"] = prev[a["id"]]["batch"]

OUT.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"wrote {OUT} — {len(SCENES)} scenes, {len(ASSETS)} assets")
