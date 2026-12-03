"""Builds plan.json for the 3-minute pilot "Who Was Jesus? Why He Died?".
Run:  .venv/Scripts/python -I projects/who-was-jesus/build_plan.py
Rules: .claude/skills/bible-explainer-studio/references/planner_rules.md + docs/PLAN_FORMAT.md.
Prompts are filled in step 3 (fill_prompts.py); this file only lays out scenes and assets."""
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
    # reused (prompts copied from projects/ref4-demo in step 3; images already in assets/inbox)
    *[cut(i, "ch") for i in REUSED if i.startswith("ch-")],
    bg("bg-modern-office-01"), cut("pr-god-crown-symbol-01", "pr", "front", 1.2),
    # new backgrounds
    bg("bg-golgotha-dusk-01"), bg("bg-bethlehem-night-01"), bg("bg-nazareth-workshop-01", 0.88),
    bg("bg-galilee-hill-01"), bg("bg-jerusalem-street-01", 0.88), bg("bg-gethsemane-night-01"),
    bg("bg-pilate-court-01", 0.88), bg("bg-tomb-garden-01"),
    # Jesus pose set (one fixed description)
    cut("ch-jesus-carving-01", "ch"), cut("ch-jesus-teaching-01", "ch"), cut("ch-jesus-healing-01", "ch"),
    cut("ch-jesus-praying-01", "ch", "left"), cut("ch-jesus-cross-01", "ch", "front", 1.7),
    cut("ch-jesus-risen-01", "ch", "front"),
    # other people
    cut("ch-pilate-01", "ch", "left"), cut("ch-leper-01", "ch", "left"), cut("ch-mary-01", "ch", "right"),
    cut("ch-crowd-angry-01", "ch", "front", 1.0), cut("ch-crowd-followers-01", "ch", "left", 1.0),
    cut("ch-religious-leaders-01", "ch", "left"), cut("ch-disciples-01", "ch", "left"),
    cut("ch-paralysed-man-01", "ch", "front", 0.5),
    # props
    cut("pr-roman-cross-01", "pr", "front", 1.8), cut("pr-crown-of-thorns-01", "pr", "front", 0.12),
    cut("pr-hammer-nails-01", "pr", "front", 0.2), cut("pr-tomb-stone-01", "pr", "front", 0.9),
]

# ---------------------------------------------------------------- scene helpers
SCENES = []


def S(text, chapter, vt, world, layers, texts=(), intent="explain", arousal=5, shot="medium", cam=None,
      frame=None, speaker="NARRATOR", sfx=(), **extra):
    s = {"id": f"s{len(SCENES) + 1:03d}", "speaker": speaker, "text": text, "chapter": chapter, "intent": intent,
         "arousal": arousal, "world": world, "visual_type": vt, "shot": shot,
         "camera": dict(cam or {"move": "hold"}), "layers": list(layers), "text_blocks": list(texts),
         "sfx": list(sfx), "transition_in": extra.pop("transition_in", "cut")}
    if frame:
        s["camera"]["frame"] = {"x": frame[0], "y": frame[1], "zoom": frame[2]}
    s.update(extra)
    SCENES.append(s)
    return s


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


def B(asset, **kw):
    return {"asset": asset, "role": "bg", **kw}


def K(text, at, x=0.5, y=0.22, **kw):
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

# ================================================================ c00 THE QUESTION (hook + promise)
S("Two thousand years ago, a carpenter from a tiny village was nailed to a Roman cross.", "c00", "VT-01", "DESERT",
  [B(GOLG), L(CROSS, x=0.5, feet=0.84, h=0.62, enter="rise", at="cross", motion="none")],
  [K("2,000 [YEARS AGO]", "thousand", y=0.2), T("stack", "a carpenter from a tiny village", "carpenter", y=0.34)],
  intent="hook", arousal=8, shot="wide", cam={"move": "push_in", "amount": 1.06}, frame=(0.5, 0.5, 1.0),
  sfx=[{"id": "thud", "at_word": "nailed"}], grade="dark", transition_in="iris", mask="circle", hud=False,
  focus={"at_word": "cross", "bg_blur": 5, "bg_grey": 0.5}, cues=["[[MOOD: nocturnal]]", "[[SFX: impact]]"],
  notes="Keyhole iris open on the empty cross at dusk; the cross is the curiosity object.")
S("He had no army. No money. No palace.", "c00", "VT-05", "DESERT",
  [B(GOLG), L(CROSS, "support", 0.5, 0.84, 0.62)],
  [K("NO [ARMY]", "army", y=0.24), K("NO [MONEY]", "money", y=0.24), K("NO [PALACE]", "palace", y=0.24)],
  intent="contrast", arousal=6, cam={"move": "drift", "amount": 1.04}, frame=(0.5, 0.45, 1.6), grade="dark",
  notes="Fragment list as a same-spot word swap (one scene instead of three tiny ones).")
S("And yet today, more than two billion people follow him.", "c00", "VT-10", "GLORY",
  [B("bg-builtin-grid"), L("ch-crowd-followers-01", "fg", 0.5, 1.12, 0.6, "rise", "people", "idle_bob", blur=3)],
  [{"style": "counter", "to": 2000000000, "text": "PEOPLE", "at_word": "two", "x": 0.5, "y": 0.3},
   T("stack", "follow him today", "follow", y=0.46)],
  intent="reveal", arousal=7, cam={"move": "push_in", "amount": 1.05},
  sfx=[{"id": "riser", "at_word": "billion", "pre_roll": True}], cues=["[[BADGE: TWO BILLION]]"],
  notes="Counter climbs to two billion; crowd rises from behind for depth.")
S("So who was Jesus? And why did he have to die?", "c00", "VT-06", "PAPER",
  [B("bg-builtin-grid"), L(PRES + "think-01", x=0.24, feet=0.98, h=0.72, enter="slide_l", at=0,
                           poses=[P("shrug", "why")])],
  [K("WHO WAS [JESUS]?", "who", x=0.64, y=0.3), K("WHY DID HE [DIE]?", "why", x=0.64, y=0.3, tone="red")],
  intent="question", arousal=7, cam={"move": "push_in", "amount": 1.05}, pause_after=0.8,
  cues=["[[PAUSE]]"], notes="The two title questions as a word swap; presenter think → shrug.")
S("Why would anyone die for people he never even met?", "c00", "VT-03", "PAPER",
  [B(OFF, blur=3), L("ch-richard-pointing-01", x=0.34, feet=1.0, h=0.85, enter="slide_r", at=0, talking=True)],
  [T("label", "RICHARD", 0, x=0.34, y=0.1, size="big", trait="the sceptic"),
   T("bubble", "Die for strangers?", "die", x=0.68, y=0.26), T("emote", "?", "met", x=0.34, y=0.08)],
  speaker="RICHARD", intent="question", arousal=6, cam={"move": "push_in", "amount": 1.05},
  notes="Richard's first appearance: big label + trait, bubble, ? emote.")
S("Fair question, Richard.", "c00", "VT-04", "PAPER",
  [L(PRES + "explain-01", x=0.5, feet=1.02, h=0.85, enter="slide_up", at=0, poses=[P("point", "Richard")])],
  [K("FAIR [QUESTION]", "question", y=0.14, size="small")],
  intent="explain", arousal=5, freeze_prev=True, sfx=[{"id": "whoosh_soft", "at_word": 0}],
  cues=["[[SFX: whoosh]]"], notes="Presenter interrupt #1 over the frozen Richard shot.")
S("Let's find out who he really was, and why that cross matters more than anything.", "c00", "VT-10", "PAPER",
  [B("bg-builtin-grid"), L(PRES + "point-01", x=0.2, feet=0.98, h=0.72, poses=[P("explain", "cross")])],
  [{"style": "numbered", "items": ["Who was he?", "Why the cross?"], "item_words": ["who", "cross"],
    "at_word": "find", "x": 0.62, "y": 0.42},
   T("stack", "matters more than anything", "matters", x=0.62, y=0.72)],
  intent="list", arousal=6, cam={"move": "push_in", "amount": 1.04}, notes="Promise: two numbered questions.")

# ================================================================ c01 THE MAN
S("He was born in Bethlehem, a small town in Judea,", "c01", "VT-02", "EXILE",
  [B(BETH), L("fx-builtin-rays", "ambient", 0.7, 0.2, 0.5, "fade", "born")],
  [{"style": "chapter_title", "text": "THE MAN", "number": 1, "at_word": 0, "x": 0.5, "y": 0.4},
   K("BETHLEHEM", "Bethlehem", y=0.2, size="small", sub="a small town in Judea")],
  intent="explain", arousal=4, shot="wide", cam={"move": "pan_lr", "amount": 1.05}, frame=(0.5, 0.5, 1.0),
  grade="night", transition_in="dissolve", hud=True, cues=["[[MOOD: warm]]"],
  notes="Chapter 1 opens on the night town; star light rays.")
S("and grew up in Nazareth, working with wood and stone.", "c01", "VT-05", "EXILE",
  [B(NAZ), L("ch-jesus-carving-01", x=0.42, feet=0.9, h=0.55, enter="slide_r", at="grew", motion="idle_bob")],
  [K("NAZARETH", "Nazareth", x=0.5, y=0.16, size="small"), T("stack", "wood and stone", "wood", x=0.72, y=0.3)],
  intent="explain", arousal=4, cam={"move": "push_in", "amount": 1.05}, frame=(0.45, 0.55, 1.3),
  sfx=[{"id": "hit", "at_word": "stone"}], notes="Workshop; Jesus carving. First Jesus appearance, no label yet (label on the name).")
S("His name in Hebrew was Yeshua.", "c01", "VT-11", "PAPER",
  [B("bg-builtin-library")],
  [K("Yeshua", "Yeshua", y=0.36, case="mixed", sub="his Hebrew name", sub_tone="orange", above="JESUS =")],
  intent="definition", arousal=5, cam={"move": "push_in", "amount": 1.05}, cues=["[[BADGE: YESHUA]]"],
  sfx=[{"id": "page_turn", "at_word": "Hebrew"}], notes="Library word study.")
S("It means \"the Lord saves.\"", "c01", "VT-12", "PAPER",
  [B("bg-builtin-library"), L(CROWN, "support", 0.5, 0.42, 0.22, "peek", "Lord", "float")],
  [K("The Lord [Saves]", "Lord", y=0.62, case="mixed", tone="gold")],
  intent="definition", arousal=6, cam={"move": "push_in", "amount": 1.04}, pause_after=0.3,
  sfx=[{"id": "sparkle", "at_word": "saves"}], notes="Crown symbol peeks in above the meaning.")
S("Around the age of thirty, he began to teach.", "c01", "VT-02", "EDEN",
  [B(GAL), L("fx-builtin-clouds", "ambient", 0.5, 0.1), L("ch-jesus-teaching-01", x=0.36, feet=0.86, h=0.42,
                                                              enter="slide_r", at="he", motion="idle_bob")],
  [K("30 [YEARS OLD]", "thirty", y=0.2), T("label", "JESUS", "teach", x=0.36, y=0.36)],
  intent="explain", arousal=5, shot="wide", cam={"move": "drift", "amount": 1.04}, frame=(0.5, 0.5, 1.0),
  notes="Galilee hill painting #1 of 4 crops.")
S("Crowds followed him everywhere.", "c01", "VT-08", "EDEN",
  [B(GAL), L("ch-jesus-teaching-01", "support", 0.36, 0.86, 0.42, motion="idle_bob"),
   L("ch-crowd-followers-01", x=0.7, feet=0.9, h=0.4, enter="slide_r", at="Crowds", motion="idle_bob"),
   L("ch-crowd-followers-01", "fg", 0.85, 1.15, 0.75, blur=6)],
  [K("CROWDS", "Crowds", y=0.2), T("stack", "everywhere", "everywhere", y=0.32)],
  intent="explain", arousal=5, cam={"move": "pan_rl", "amount": 1.05}, frame=(0.55, 0.6, 1.5),
  notes="Crop 2; blurred crowd in front for depth.")
S("He healed the sick and gave sight to the blind.", "c01", "VT-05", "EDEN",
  [B(GAL), L("ch-jesus-teaching-01", x=0.42, feet=0.92, h=0.6, aura=True, poses=[{"asset": "ch-jesus-healing-01", "at_word": "healed"}]),
   L("fx-builtin-halo", "ambient", 0.42, 0.45, 0.4, "fade", "sight")],
  [K("HEALED", "healed", x=0.7, y=0.22), K("SIGHT", "sight", x=0.7, y=0.22, sub="to the blind")],
  intent="explain", arousal=6, cam={"move": "push_in", "amount": 1.06}, frame=(0.42, 0.55, 2.0),
  sfx=[{"id": "magic", "at_word": "healed"}], notes="Close crop; pose swap teaching → healing.")
S("He even touched a man covered in leprosy, a man no one else would come near.", "c01", "VT-09", "EDEN",
  [B(GAL, blur=2), L("ch-jesus-healing-01", x=0.34, feet=0.95, h=0.7, aura=True),
   L("ch-leper-01", x=0.68, feet=0.95, h=0.62, enter="slide_r", at="man", motion="idle_bob")],
  [K("LEPROSY", "leprosy", y=0.18, tone="red", sub="no one came near"), T("emote", "!", "touched", x=0.68, y=0.2)],
  intent="emotion_peak", arousal=7, cam={"move": "push_in", "amount": 1.05}, frame=(0.5, 0.6, 1.4),
  notes="Leper slides in on 'man'; ! on 'touched'.")
S("He ate with tax collectors and outcasts, and the religious leaders were furious.", "c01", "VT-03", "CURSE",
  [B(JER), L("ch-jesus-teaching-01", x=0.28, feet=0.9, h=0.5),
   L("ch-religious-leaders-01", x=0.72, feet=0.9, h=0.52, enter="slide_r", at="leaders", motion="shake")],
  [T("stack", "tax collectors & outcasts", "tax", x=0.3, y=0.2),
   K("FURIOUS", "furious", x=0.7, y=0.2, tone="red"), T("emote", "!", "furious", x=0.72, y=0.34)],
  intent="contrast", arousal=7, cam={"move": "pan_lr", "amount": 1.05}, frame=(0.5, 0.5, 1.0), grade="fire",
  notes="Street painting; leaders shake with anger; fire grade.")
S("Then one day, a paralysed man was lowered through a roof to reach him.", "c01", "VT-05", "EXILE",
  [B(JER), L("ch-jesus-teaching-01", "support", 0.3, 0.9, 0.5),
   L("ch-paralysed-man-01", x=0.62, feet=0.62, h=0.34, enter="drop", at="lowered", motion="sway")],
  [K("THROUGH [THE ROOF]", "roof", x=0.6, y=0.16)],
  intent="explain", arousal=6, cam={"move": "tilt_up", "amount": 1.05}, frame=(0.55, 0.4, 1.5),
  sfx=[{"id": "swoosh_up", "at_word": "lowered"}], notes="Man on a mat drops in on ropes.")
S("And Jesus said something no ordinary teacher would ever say.", "c01", "VT-04", "EXILE",
  [B(JER, blur=4), L("ch-jesus-teaching-01", x=0.4, feet=1.02, h=0.95, motion="idle_bob")],
  [K("NO ORDINARY [TEACHER]", "ordinary", x=0.68, y=0.22), T("emote", "!", "say", x=0.4, y=0.08)],
  intent="question", arousal=7, shot="close", cam={"move": "push_in", "amount": 1.06},
  sfx=[{"id": "riser", "at_word": "say", "pre_roll": True}], notes="Close on Jesus, riser into the line.")
S("Your sins are forgiven.", "c01", "VT-13", "GLORY",
  [B(JER, blur=6), L("ch-jesus-teaching-01", x=0.4, feet=1.02, h=0.95, aura=True),
   L("fx-builtin-rays", "ambient", 0.4, 0.3, 0.8, "fade", "forgiven")],
  [T("bubble", "Your sins are forgiven.", 0, x=0.7, y=0.24)],
  intent="reveal", arousal=8, shot="close", cam={"move": "hold"}, grade="glow",
  focus={"at_word": "forgiven", "bg_blur": 6, "bg_grey": 0.5},
  notes="Saying of Jesus as a bubble; light rays on 'forgiven'.")
S("And only God can forgive sins.", "c01", "VT-12", "GLORY",
  [B("bg-builtin-glory"), L(CROWN, x=0.5, feet=0.55, h=0.34, enter="rise", at="God", motion="float")],
  [K("ONLY [GOD]", "God", y=0.72, tone="gold")],
  intent="reveal", arousal=8, cam={"move": "push_in", "amount": 1.05}, pause_after=0.8,
  sfx=[{"id": "boom_low", "at_word": "God"}], cues=["[[PAUSE]]"], notes="Crown symbol rises; God never a face.")
S("The Word became flesh, and lived among us.", "c01", "VT-07", "PAPER",
  [B("bg-builtin-bible_page")],
  [{"style": "verse_card", "plain": True, "ref": "John 1:14", "text": "The Word became flesh, and lived among us.",
    "highlight": ["became flesh"], "at_word": 0, "anim": "type_on"}],
  speaker="VERSE", intent="scripture", arousal=6, shot="card", sfx=[{"id": "boom_low", "at_word": "flesh"}],
  cues=["[[QUOTE: John 1:14]]", "[[SFX: boom]]"], notes="WEB John 1:14a, word for word.")
S("So the Bible's answer is clear.", "c01", "VT-06", "PAPER",
  [B("bg-builtin-grid"), L(PRES + "book-01", x=0.26, feet=0.98, h=0.72, enter="slide_l", at=0)],
  [K("CLEAR [ANSWER]", "clear", x=0.64, y=0.3)],
  intent="explain", arousal=5, cam={"move": "push_in", "amount": 1.04}, notes="Presenter with the Bible.")
S("Jesus was not just a good man. He was God, come close.", "c01", "VT-14", "GLORY",
  [B("bg-builtin-glory"), L("ch-jesus-teaching-01", x=0.3, feet=0.95, h=0.7, enter="slide_r", at=0, aura=True),
   L(CROWN, "support", 0.3, 0.22, 0.14, "peek", "God", "float")],
  [K("Good Man", "good", x=0.66, y=0.3, case="mixed", exit={"type": "strike", "at_word": "God"},
     strike_to="God, Come Close")],
  intent="reveal", arousal=8, cam={"move": "push_in", "amount": 1.06},
  notes="Strike correction: Good Man → God, Come Close.")

# ================================================================ c02 THE CROSS
S("But that claim got him killed.", "c02", "VT-15", "CURSE",
  [B(GOLG), L(CROSS, x=0.5, feet=0.84, h=0.62, enter="rise", at="claim")],
  [{"style": "chapter_title", "text": "THE CROSS", "number": 2, "at_word": 0, "x": 0.5, "y": 0.4},
   {"style": "big_word", "text": "KILLED", "at_word": "killed", "x": 0.5, "y": 0.42, "behind": True, "tone": "red"}],
  intent="consequence", arousal=8, shot="wide", cam={"move": "push_in", "amount": 1.05}, frame=(0.5, 0.5, 1.0),
  grade="dark", transition_in="dissolve", sfx=[{"id": "thud", "at_word": "killed"}],
  cues=["[[MOOD: judgment]]"], notes="Chapter 2; callback to the opening cross; KILLED behind the cross.")
S("On his last night, he prayed alone in a garden called Gethsemane, so troubled that his sweat fell like drops of blood.",
  "c02", "VT-05", "EXILE",
  [B(GETH), L("ch-jesus-praying-01", x=0.46, feet=0.86, h=0.42, enter="fade", at="prayed", motion="none")],
  [K("GETHSEMANE", "Gethsemane", y=0.18, size="small", above="his last night"),
   K("TROUBLED", "troubled", y=0.18, tone="red", sub="sweat like drops of blood")],
  intent="emotion_peak", arousal=7, cam={"move": "push_in", "amount": 1.06}, frame=(0.46, 0.6, 1.3),
  grade="night", sfx=[{"id": "heartbeat", "at_word": "troubled"}], notes="Night garden, slow; no blood drawn.")
S("The leaders arrested him at night and handed him to the Roman governor, Pontius Pilate.", "c02", "VT-03", "CURSE",
  [B(PIL), L("ch-religious-leaders-01", x=0.26, feet=0.9, h=0.5, enter="slide_l", at="leaders", flip=True),
   L("ch-pilate-01", x=0.72, feet=0.9, h=0.54, enter="slide_r", at="Pilate", motion="idle_bob")],
  [T("stack", "arrested at night", "arrested", x=0.3, y=0.18),
   T("label", "PONTIUS PILATE", "Pilate", x=0.72, y=0.22, size="big", trait="Roman governor")],
  intent="explain", arousal=6, shot="wide", cam={"move": "pan_lr", "amount": 1.05}, frame=(0.5, 0.5, 1.0),
  cues=["[[BADGE: PILATE]]"], notes="Pilate's first appearance: big label + trait.")
S("Pilate found no crime in him.", "c02", "VT-04", "PAPER",
  [B(PIL), L("ch-pilate-01", x=0.62, feet=0.95, h=0.72, poses=[])],
  [K("NO CRIME", "crime", x=0.34, y=0.24, tone="white"), T("emote", "…", "him", x=0.62, y=0.1)],
  intent="explain", arousal=5, cam={"move": "push_in", "amount": 1.05}, frame=(0.65, 0.5, 1.6),
  notes="Medium crop of the court on Pilate.")
S("But the crowd shouted, \"Crucify him!\"", "c02", "VT-08", "CURSE",
  [B(PIL), L("ch-crowd-angry-01", x=0.5, feet=1.0, h=0.62, enter="rise", at="crowd", motion="shake")],
  [T("bubble", "Crucify him!", "Crucify", x=0.24, y=0.22, size="small"),
   T("bubble", "Crucify him!", "him", x=0.52, y=0.14, size="small"),
   T("bubble", "Crucify!", "him", x=0.78, y=0.26, size="small")],
  intent="emotion_peak", arousal=9, cam={"move": "push_in", "amount": 1.07}, frame=(0.5, 0.6, 1.2), grade="fire",
  sfx=[{"id": "hit", "at_word": "Crucify"}], cues=["[[SFX: impact]]"], notes="Crowd chant: small bubbles.")
S("So he was beaten, mocked with a crown of thorns, and nailed to a cross outside Jerusalem.", "c02", "VT-05", "CURSE",
  [B(GOLG, blur=3), L("pr-crown-of-thorns-01", x=0.32, feet=0.62, h=0.22, enter="pop", at="thorns", motion="none"),
   L("pr-hammer-nails-01", x=0.7, feet=0.66, h=0.26, enter="drop", at="nailed", motion="none")],
  [K("BEATEN", "beaten", y=0.2, tone="red"), K("MOCKED", "mocked", y=0.2, tone="red"),
   K("NAILED", "nailed", y=0.2, tone="red", sub="outside Jerusalem")],
  intent="consequence", arousal=9, cam={"move": "hold"}, grade="dark",
  sfx=[{"id": "hit", "at_word": "nailed"}], notes="Red word swaps + objects only (no wounds shown).")
S("At noon, darkness covered the whole land for three hours.", "c02", "VT-02", "CURSE",
  [B(GOLG), L("ch-jesus-cross-01", x=0.5, feet=0.86, h=0.62, enter="fade", at="noon", motion="none")],
  [{"style": "counter", "to": 3, "text": "HOURS", "at_word": "three", "x": 0.5, "y": 0.2, "tone": "white"},
   T("stack", "darkness over the land", "darkness", y=0.34)],
  intent="emotion_peak", arousal=9, shot="wide", cam={"move": "push_in", "amount": 1.04}, frame=(0.5, 0.5, 1.0),
  grade="spot", pause_after=0.8, sfx=[{"id": "heartbeat", "at_word": "darkness"}, {"id": "boom_low", "at_word": "hours"}],
  notes="Darkest moment, slowest pace; spot grade; respectful distance.")
S("That's the human reason he died.", "c02", "VT-04", "PAPER",
  [L(PRES + "think-01", x=0.5, feet=1.02, h=0.85, enter="slide_up", at=0)],
  [K("HUMAN [REASON]", "human", y=0.14, size="small")],
  intent="explain", arousal=5, freeze_prev=True, sfx=[{"id": "whoosh_soft", "at_word": 0}],
  notes="Presenter interrupt #2 over the frozen cross.")
S("But the Bible gives a deeper reason.", "c02", "VT-06", "PAPER",
  [B("bg-builtin-grid"), L(PRES + "book-01", x=0.26, feet=0.98, h=0.72, poses=[P("point", "deeper")])],
  [K("DEEPER [REASON]", "deeper", x=0.64, y=0.3, tone="gold")],
  intent="reveal", arousal=6, cam={"move": "push_in", "amount": 1.05},
  sfx=[{"id": "riser", "at_word": "reason", "pre_roll": True}], cues=["[[SFX: riser]]"])
S("For the wages of sin is death, but the free gift of God is eternal life in Christ Jesus our Lord.", "c02", "VT-07",
  "PAPER", [B("bg-builtin-bible_page"), L("fx-builtin-rays", "ambient", 0.5, 0.75, 0.5, "fade", "gift")],
  [{"style": "verse_card", "plain": True, "ref": "Romans 6:23",
    "text": "For the wages of sin is death, but the free gift of God is eternal life in Christ Jesus our Lord.",
    "highlight": ["wages of sin is death", "free gift of God"], "at_word": 0, "anim": "type_on"}],
  speaker="VERSE", intent="scripture", arousal=6, shot="card", cues=["[[QUOTE: Romans 6:23]]"],
  notes="WEB Romans 6:23, word for word.")
S("Every wrong we do has a cost. And the cost is death.", "c02", "VT-10", "CURSE",
  [B("bg-builtin-desk")],
  [K("EVERY [WRONG]", "wrong", y=0.26), K("HAS A [COST]", "cost", y=0.26),
   {"style": "big_word", "text": "DEATH", "at_word": "death", "x": 0.5, "y": 0.5, "tone": "red"}],
  intent="consequence", arousal=7, cam={"move": "push_in", "amount": 1.05}, grade="dark", pause_after=0.5,
  sfx=[{"id": "coin", "at_word": "cost"}, {"id": "thud", "at_word": "death"}], notes="Cost → DEATH big word.")
S("About seven hundred years earlier, the prophet Isaiah wrote this.", "c02", "VT-11", "PAPER",
  [B("bg-builtin-library")],
  [{"style": "counter", "to": 700, "text": "YEARS EARLIER", "at_word": "seven", "x": 0.5, "y": 0.3},
   K("ISAIAH", "Isaiah", y=0.56, size="small", above="the prophet")],
  intent="explain", arousal=5, cam={"move": "push_in", "amount": 1.05}, sfx=[{"id": "page_turn", "at_word": "wrote"}],
  notes="700-year counter, then Isaiah.")
S("He was pierced for our transgressions. He was crushed for our iniquities.", "c02", "VT-07", "CURSE",
  [B(GOLG, blur=4), L("ch-jesus-cross-01", x=0.28, feet=0.92, h=0.72, enter="fade", at="pierced", motion="none")],
  [{"style": "verse_card", "ref": "Isaiah 53:5", "text": "He was pierced for our transgressions. He was crushed for our iniquities.",
    "highlight": ["for our transgressions", "for our iniquities"], "at_word": 0, "x": 0.7, "y": 0.42, "anim": "pop"}],
  speaker="VERSE", intent="scripture", arousal=7, shot="card", grade="dark", cues=["[[QUOTE: Isaiah 53:5]]"],
  notes="Verse card beside the cross (x 0.7). WEB Isaiah 53:5a ('But' dropped as in the script).")
S("Jesus didn't die for his own sins. He had none. He died for ours.", "c02", "VT-14", "CURSE",
  [B(GOLG), L("ch-jesus-cross-01", x=0.32, feet=0.95, h=0.8, motion="none")],
  [K("His Sins", "sins", x=0.68, y=0.28, case="mixed", exit={"type": "strike", "at_word": "ours"}, strike_to="Ours"),
   T("stack", "He had none", "none", x=0.68, y=0.6)],
  intent="reveal", arousal=8, cam={"move": "push_in", "amount": 1.05}, frame=(0.4, 0.5, 1.4), grade="dark",
  pause_after=0.8, cues=["[[PAUSE]]"], notes="Strike: His Sins → Ours.")
S("John's Gospel records his last cry as one Greek word.", "c02", "VT-13", "CURSE",
  [B(GOLG), L("ch-jesus-cross-01", x=0.5, feet=0.95, h=0.85, motion="none")],
  [K("HIS LAST [CRY]", "cry", y=0.18, size="small"), T("stack", "one Greek word", "Greek", y=0.3)],
  intent="explain", arousal=7, shot="close", cam={"move": "push_in", "amount": 1.06}, frame=(0.5, 0.35, 2.2),
  grade="spot", notes="Close crop on the cross before the word study.")
S("Tetelestai. \"It is finished.\"", "c02", "VT-11", "PAPER",
  [B("bg-builtin-library")],
  [K("Tetelestai", "Tetelestai", y=0.36, case="mixed", sub="\"It is finished.\"", sub_tone="orange")],
  intent="definition", arousal=8, cam={"move": "push_in", "amount": 1.05},
  sfx=[{"id": "page_turn", "at_word": "finished"}], cues=["[[BADGE: TETELESTAI]]"], notes="Greek word study.")
S("The debt was paid.", "c02", "VT-12", "GLORY",
  [B("bg-builtin-grid")],
  [K("DEBT", "debt", y=0.36, tone="red"), K("PAID", "paid", y=0.36, tone="gold")],
  intent="reveal", arousal=8, cam={"move": "push_in", "amount": 1.05}, grade="glow", pause_after=0.8,
  sfx=[{"id": "stamp", "at_word": "paid"}], notes="DEBT → PAID swap with a stamp.")

# ================================================================ c03 THE EMPTY TOMB
S("And that wasn't the end of the story.", "c03", "VT-02", "EXILE",
  [B(TOMB), L("pr-tomb-stone-01", "support", 0.6, 0.88, 0.4)],
  [{"style": "chapter_title", "text": "THE EMPTY TOMB", "number": 3, "at_word": 0, "x": 0.5, "y": 0.4},
   K("NOT [THE END]", "end", y=0.2)],
  intent="hook", arousal=6, shot="wide", cam={"move": "drift", "amount": 1.04}, frame=(0.5, 0.5, 1.0),
  grade="night", transition_in="flash", cues=["[[MOOD: divine]]"], notes="Flash into chapter 3.")
S("His body was laid in a stone tomb, and a heavy stone was rolled across the door.", "c03", "VT-05", "EXILE",
  [B(TOMB), L("pr-tomb-stone-01", x=0.6, feet=0.88, h=0.4, enter="slide_l", at="rolled", motion="none")],
  [K("STONE [TOMB]", "tomb", y=0.18, size="small"), T("stack", "a heavy stone", "heavy", y=0.3)],
  intent="explain", arousal=6, cam={"move": "push_in", "amount": 1.05}, frame=(0.6, 0.6, 1.5), grade="night",
  sfx=[{"id": "thud", "at_word": "door"}], notes="Stone rolls in and seals the door.")
S("Three days later, a woman named Mary came to the tomb at sunrise.", "c03", "VT-02", "EDEN",
  [B(TOMB), L("fx-builtin-clouds", "ambient", 0.5, 0.1), L("pr-tomb-stone-01", "support", 0.6, 0.88, 0.32),
   L("ch-mary-01", x=0.26, feet=0.88, h=0.36, enter="slide_l", at="Mary", motion="walk_r")],
  [K("3 [DAYS LATER]", "Three", y=0.18), T("label", "MARY", "Mary", x=0.26, y=0.44)],
  intent="explain", arousal=6, shot="wide", cam={"move": "pan_lr", "amount": 1.04}, frame=(0.5, 0.5, 1.0),
  grade="glow", notes="Same tomb painting at sunrise (glow grade).")
S("The stone was rolled away. The tomb was empty.", "c03", "VT-09", "GLORY",
  [B(TOMB), L("pr-tomb-stone-01", "support", 0.86, 0.9, 0.32, "slide_r", "rolled"),
   L("ch-mary-01", x=0.3, feet=0.92, h=0.5), L("fx-builtin-rays", "ambient", 0.6, 0.5, 0.7, "fade", "empty")],
  [K("ROLLED AWAY", "away", x=0.6, y=0.2), K("EMPTY", "empty", x=0.6, y=0.2, tone="gold"),
   T("emote", "!", "empty", x=0.3, y=0.3)],
  intent="reveal", arousal=9, cam={"move": "push_in", "amount": 1.06}, frame=(0.55, 0.6, 1.4), grade="glow",
  focus={"at_word": "empty", "bg_blur": 5, "bg_grey": 0.4}, sfx=[{"id": "boom_low", "at_word": "empty"}],
  pause_after=0.5, cues=["[[SFX: boom]]"], notes="Stone gone, rays out of the tomb, EMPTY in gold.")
S("His followers saw him alive.", "c03", "VT-13", "GLORY",
  [B(GAL), L("ch-jesus-risen-01", x=0.36, feet=0.88, h=0.5, enter="fade", at="saw", aura=True, motion="float"),
   L("ch-disciples-01", x=0.72, feet=0.9, h=0.44, enter="slide_r", at="followers", motion="idle_bob")],
  [K("ALIVE", "alive", y=0.18, tone="gold")],
  intent="reveal", arousal=9, shot="wide", cam={"move": "push_in", "amount": 1.05}, frame=(0.5, 0.55, 1.1),
  grade="glow", sfx=[{"id": "sparkle", "at_word": "alive"}], notes="Galilee painting returns, now bright.")
S("Frightened fishermen became fearless, and the message spread across the world.", "c03", "VT-05", "GLORY",
  [B(GAL), L("ch-disciples-01", x=0.6, feet=0.95, h=0.62, motion="idle_bob")],
  [K("FRIGHTENED", "Frightened", x=0.34, y=0.22, tone="white"), K("FEARLESS", "fearless", x=0.34, y=0.22),
   T("stack", "spread across the world", "spread", x=0.34, y=0.36)],
  intent="contrast", arousal=7, cam={"move": "pan_rl", "amount": 1.05}, frame=(0.6, 0.6, 1.6),
  notes="Word swap frightened → fearless.")
S("So, Richard, why would anyone die for people he never met?", "c03", "VT-03", "PAPER",
  [B(OFF, blur=3), L(PRES + "point-01", x=0.24, feet=0.98, h=0.76, enter="slide_l", at=0),
   L("ch-richard-arms-crossed-01", x=0.72, feet=0.98, h=0.8, enter="slide_r", at="Richard", flip=True)],
  [T("emote", "?", "why", x=0.72, y=0.1), K("WHY?", "why", x=0.48, y=0.2, size="small")],
  intent="callback", arousal=6, cam={"move": "push_in", "amount": 1.04}, notes="Callback to Richard's question.")
S("Because he loved them.", "c03", "VT-12", "GLORY",
  [B("bg-builtin-glory"), L("ch-jesus-risen-01", x=0.5, feet=0.95, h=0.7, enter="rise", at="loved", aura=True, motion="float")],
  [K("HE LOVED [THEM]", "loved", y=0.16, tone="gold")],
  intent="emotion_peak", arousal=9, cam={"move": "push_in", "amount": 1.05}, pause_after=0.8,
  sfx=[{"id": "sparkle", "at_word": "loved"}], cues=["[[PAUSE]]"], notes="LOVE answer.")
S("He came to give his life as a ransom for many.", "c03", "VT-07", "GLORY",
  [B("bg-builtin-glory"), L("ch-jesus-risen-01", x=0.28, feet=0.95, h=0.7, enter="fade", at="life", aura=True, motion="float")],
  [{"style": "verse_card", "ref": "Mark 10:45", "text": "…to give his life as a ransom for many.",
    "highlight": ["ransom for many"], "at_word": 0, "x": 0.7, "y": 0.42, "anim": "pop"}],
  speaker="VERSE", intent="scripture", arousal=7, shot="card", cues=["[[QUOTE: Mark 10:45]]"],
  notes="WEB Mark 10:45 end, word for word; 'He came' is the narrator's lead-in.")
S("That includes you.", "c03", "VT-04", "PAPER",
  [L(PRES + "point-01", x=0.5, feet=1.02, h=0.85, enter="slide_up", at=0)],
  [{"style": "big_word", "text": "YOU", "at_word": "you", "x": 0.5, "y": 0.3, "tone": "orange"}],
  intent="callback", arousal=8, freeze_prev=True, sfx=[{"id": "whoosh_soft", "at_word": 0}],
  notes="Presenter interrupt #3 points at the viewer.")
S("Who was Jesus? The Son of God who took your place.", "c03", "VT-16", "GLORY",
  [B("bg-builtin-grid")],
  [{"style": "tiles", "items": [{"asset": "ch-jesus-teaching-01", "label": "THE MAN", "at_word": "Who"},
                                {"asset": "ch-jesus-cross-01", "label": "THE CROSS", "at_word": "took"},
                                {"asset": "ch-jesus-risen-01", "label": "ALIVE", "at_word": "place"}],
    "at_word": "Who", "x": 0.5, "y": 0.62},
   K("SON OF [GOD]", "Son", y=0.18, tone="gold")],
  intent="list", arousal=8, cam={"move": "push_in", "amount": 1.04}, notes="Recap tiles of the 3 chapters.")
S("Why did he die? So you could live.", "c03", "VT-14", "GLORY",
  [B(GOLG), L(CROSS, x=0.5, feet=0.84, h=0.62, motion="none"),
   L("fx-builtin-rays", "ambient", 0.5, 0.4, 0.8, "fade", "live")],
  [K("Die", "die", y=0.24, case="mixed", tone="red", exit={"type": "strike", "at_word": "live"},
     strike_to="So You Could Live")],
  intent="reveal", arousal=9, cam={"move": "pull_out", "amount": 1.05}, grade="glow",
  notes="Last and strongest cross motif: empty cross in light; strike Die → So You Could Live.")
S("The only question left is what you'll do with him.", "c03", "VT-15", "GLORY",
  [B("bg-builtin-glory"), L(PRES + "explain-01", x=0.3, feet=0.98, h=0.72, enter="slide_l", at=0,
                            poses=[P("shrug", "do")]),
   L("fx-builtin-endscreen", "ambient", 0.5, 0.5, 1.0, "fade", "him")],
  [K("YOUR [CHOICE]", "question", x=0.66, y=0.3)],
  intent="callback", arousal=6, cam={"move": "hold"}, pause_after=3.0, exit_transition="iris_out", hud=False,
  notes="End: your choice + end screen held 3 s, iris out.")

# ---------------------------------------------------------------- extra props ("use maximum props", user 2026-12-03)
# (asset, real_height, facing) and per scene: text start -> layers added just in front of the background.
PROPS = {
    "pr-carpenter-tools-01": 0.25, "pr-stone-blocks-01": 0.3, "pr-star-bethlehem-01": 0.3, "pr-manger-01": 0.35,
    "pr-old-scroll-01": 0.3, "pr-fishing-boat-01": 1.8, "pr-coin-pouch-01": 0.1, "pr-bread-basket-01": 0.15,
    "pr-torch-01": 0.35, "pr-water-bowl-01": 0.15, "pr-purple-robe-01": 0.5, "pr-dark-sun-01": 0.5,
    "pr-gift-box-01": 0.2, "pr-scales-01": 0.45, "pr-debt-paper-01": 0.25, "pr-linen-cloths-01": 0.12,
    "pr-fishing-net-01": 0.3, "pr-heart-01": 0.3, "pr-roman-sword-01": 0.5, "pr-gold-crown-01": 0.15,
}
for _pid, _h in PROPS.items():
    ASSETS.append(cut(_pid, "pr", "front", _h))
ADD = {
    "Two thousand years ago": [L("pr-carpenter-tools-01", "support", 0.2, 0.86, 0.16, "pop", "carpenter", "none"),
                               L("pr-hammer-nails-01", "support", 0.78, 0.86, 0.14, "drop", "nailed", "none")],
    "He had no army": [L("pr-roman-sword-01", "support", 0.25, 0.8, 0.26, "pop", "army", "none", cross={"at_word": "money"}),
                       L("pr-coin-pouch-01", "support", 0.5, 0.8, 0.18, "pop", "money", "none", cross={"at_word": "palace"}),
                       L("pr-gold-crown-01", "support", 0.75, 0.8, 0.16, "pop", "palace", "none", cross={"at_word": -1})],
    "He was born in Bethlehem": [L("pr-star-bethlehem-01", "support", 0.72, 0.26, 0.14, "pop", "born", "pulse"),
                                 L("pr-manger-01", "support", 0.34, 0.88, 0.16, "rise", "small", "none")],
    "and grew up in Nazareth": [L("pr-carpenter-tools-01", "support", 0.7, 0.82, 0.16, "pop", "wood", "none"),
                                L("pr-stone-blocks-01", "support", 0.84, 0.88, 0.16, "pop", "stone", "none")],
    "His name in Hebrew": [L("pr-old-scroll-01", "support", 0.5, 0.92, 0.3, "rise", "Hebrew", "none")],
    "Around the age of thirty": [L("pr-fishing-boat-01", "ambient", 0.8, 0.62, 0.12, motion="boat")],
    "He ate with tax collectors": [L("pr-bread-basket-01", "support", 0.4, 0.88, 0.12, "pop", "ate", "none"),
                                   L("pr-coin-pouch-01", "support", 0.48, 0.86, 0.08, "pop", "tax", "none")],
    "The leaders arrested him": [L("pr-torch-01", "support", 0.34, 0.6, 0.2, "pop", "night", "sway")],
    "Pilate found no crime": [L("pr-water-bowl-01", "support", 0.4, 0.9, 0.12, "rise", "crime", "none")],
    "So he was beaten": [L("pr-purple-robe-01", "support", 0.5, 0.86, 0.3, "pop", "mocked", "none")],
    "At noon, darkness": [L("pr-dark-sun-01", "ambient", 0.82, 0.3, 0.2, "fade", "darkness", "none")],
    "For the wages of sin": [L("pr-gift-box-01", "support", 0.5, 0.92, 0.18, "pop", "gift", "pulse")],
    "Every wrong we do": [L("pr-scales-01", "support", 0.5, 0.92, 0.36, "drop", "wrong", "sway"),
                          L("pr-coin-pouch-01", "support", 0.72, 0.9, 0.12, "pop", "cost", "none")],
    "About seven hundred years": [L("pr-old-scroll-01", "support", 0.5, 0.95, 0.28, "rise", "wrote", "none")],
    "The debt was paid": [L("pr-debt-paper-01", "support", 0.5, 0.88, 0.3, "pop", "debt", "none", cross={"at_word": "paid"})],
    "The stone was rolled away": [L("pr-linen-cloths-01", "support", 0.6, 0.86, 0.08, "pop", "empty", "none")],
    "Frightened fishermen": [L("pr-fishing-net-01", "support", 0.86, 0.94, 0.18, "pop", "fishermen", "none")],
    "Because he loved them": [L("pr-heart-01", "support", 0.76, 0.42, 0.16, "pop", "loved", "pulse")],
}
for s_ in SCENES:
    for k_, extra_ in ADD.items():
        if s_["text"].startswith(k_):
            s_["layers"][1:1] = extra_
            break
    for L_ in s_["layers"]:
        if isinstance(L_.get("cross"), dict) and L_["cross"]["at_word"] == -1:
            L_["cross"]["at_word"] = len(s_["text"].split()) - 1

# ---------------------------------------------------------------- extra story sounds (user: "if needed more sfx please generate")
SFX_ADD = {
    "Two thousand years ago": [("wind_gust", "years"), ("hammer_clang", "nailed")],
    "He had no army": [("sword_ring", "army"), ("coin", "money")],
    "He was born in Bethlehem": [("crickets_night", "born")],
    "Your sins are forgiven": [("choir_swell", "forgiven")],
    "But that claim got him killed": [("wind_gust", "claim")],
    "On his last night": [("crickets_night", "prayed")],
    "The leaders arrested him": [("flame_whoosh", "night")],
    "But the crowd shouted": [("crowd_shout", "crowd")],
    "So he was beaten": [("hammer_clang", "nailed")],
    "At noon, darkness": [("thunder", "darkness")],
    "His body was laid": [("stone_roll", "rolled")],
    "The stone was rolled away": [("stone_roll", "rolled")],
    "His followers saw him alive": [("choir_swell", "saw")],
    "Why did he die? So you could live": [("choir_swell", "live")],
}
for s_ in SCENES:
    for k_, ss_ in SFX_ADD.items():
        if s_["text"].startswith(k_):
            s_["sfx"] += [{"id": i_, "at_word": w_} for i_, w_ in ss_]

# ---------------------------------------------------------------- camera balance
# target mix (planner rules 2): push_in ~28 %, hold/drift ~44 %, pull_out ~15 %, pan ~13 %.
# Keep push_in on reveals / emotion peaks; spread the rest over hold, drift and pull_out.
_cycle = ["hold", "drift", "pull_out", "hold", "drift"]
_k = 0
for s_ in SCENES:
    if s_["camera"]["move"] == "push_in" and s_["intent"] not in ("reveal", "emotion_peak", "hook", "consequence"):
        mv = _cycle[_k % len(_cycle)]
        _k += 1
        s_["camera"]["move"] = mv
        if mv == "hold":
            s_["camera"].pop("amount", None)
        else:
            s_["camera"]["amount"] = 1.05

# ---------------------------------------------------------------- top level
def first(ch):
    return next(s["id"] for s in SCENES if s["chapter"] == ch)


def last(ch):
    return [s["id"] for s in SCENES if s["chapter"] == ch][-1]


def used_in(asset):
    return [s["id"] for s in SCENES if any(L_["asset"] == asset for L_ in s["layers"])]


plan = {
    "version": 1,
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
        {"id": "c01", "title": "The Man", "number": 1, "first_scene": first("c01"), "icon": "ch-jesus-teaching-01"},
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
            "s002 and s036 join short fragments into one scene with same-spot word swaps (one scene per sentence bent).",
            "Music moods warm, somber, hopeful are not made yet (3,600 credits each) — ask the user first.",
            "Jesus' quoted words in s020 are read by the narrator voice (no separate Jesus voice).",
        ],
        "doubt_scenes": ["s017", "s029"],
        "cue_coverage": {"script": {"MOOD": 4, "SFX": 5, "BADGE": 4, "QUOTE": 4, "PAUSE": 5}, "planned": {}},
    },
}

# reuse prompts from ref4-demo for the copied images; keep any prompt already filled in plan.json
src = json.loads((HERE.parent / "ref4-demo" / "plan.json").read_text(encoding="utf-8"))
old = {a["id"]: a for a in src["assets"]}
prev = {}
if OUT.exists():
    prev = {a["id"]: a for a in json.loads(OUT.read_text(encoding="utf-8")).get("assets", [])}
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
