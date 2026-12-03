"""Our own edit plan for "Why Was Jesus Killed?" (same script, same 53 images as the other agent's package).
Locked style (docs/EDITING_STYLE_BIBLE.md) + frame-study devices (reference/NEW_REFS_FRAME_STUDY.md §5) + layout rules.
Scene texts are the agent's sentences; 10 long ones are split at the keyword comma (joined they are identical, so the
David voice-over in the cache is reused for free). usage: python build_plan.py  -> plan.json"""
import json, copy
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = json.loads((HERE.parent / "why-jesus-killed" / "plan.json").read_text(encoding="utf-8"))

SPLITS = {  # original id -> split after this text (the left part keeps its comma)
    "s012": "Good question, Richard.", "s015": "He had claimed to forgive sins,", "s016": "To them, that was blasphemy,",
    "s017": "He had also healed on the Sabbath,", "s018": "Every miracle made him more popular,",
    "s029": "So at night, they arrested him in a garden called Gethsemane,", "s032": "The charge they brought to Pilate was treason,",
    "s038": "So Pilate washed his hands,", "s041": "Jesus was beaten, mocked with a crown of thorns,", "s059": "His followers saw him alive,",
}
lines = []  # (text, chapter, speaker, original id)
for s in SRC["scenes"]:
    t = s["text"]
    if s["id"] in SPLITS:
        a = SPLITS[s["id"]]; assert t.startswith(a + " "), s["id"]
        lines += [(a, s["chapter"], s["speaker"], s["id"]), (t[len(a) + 1:], s["chapter"], s["speaker"], s["id"])]
    else:
        lines.append((t, s["chapter"], s["speaker"], s["id"]))

scenes = []
def cam(move="push_in", z=1.0, x=0.5, y=0.5, amount=1.06):
    c = {"move": move, "amount": amount}
    if z != 1.0:
        c["frame"] = {"x": x, "y": y, "zoom": z}
    return c
def bg(a): return {"asset": a, "role": "bg"}
def L(a, role="hero", x=0.5, fy=0.95, h=None, enter="rise", at=None, motion="idle_bob", **k):
    d = {"asset": a, "role": role, "x": x, "feet_y": fy, "motion": motion}
    if h: d["height"] = h
    d["enter"] = {"type": enter} if enter == "cut" else {"type": enter, "at_word": at if at is not None else 0}
    d.update(k); return d
def T(style, text="", at=0, **k):
    d = {"style": style, "text": text, "at_word": at}; d.update(k); return d
def S(layers, texts=(), sfx=(), camera=None, world="DESERT", vt="VT-05", shot="medium", intent="explain", arousal=6, **kw):
    i = len(scenes)
    text, ch, spk, orig = lines[i]
    sc = {"id": f"s{i + 1:03d}", "speaker": spk, "text": text, "chapter": ch, "intent": intent, "arousal": arousal,
          "world": world, "visual_type": vt, "shot": shot, "camera": camera or cam(), "layers": list(layers),
          "text_blocks": list(texts), "sfx": [{"id": a, "at_word": b} for a, b in sfx], "transition_in": "cut"}
    sc.update(kw); scenes.append(sc)

P = "ch-presenter-"
# ============================== c00 THE QUESTION (hook + promise) ==============================
S([bg("bg-golgotha-dusk-01"), L("pr-roman-cross-01", x=0.5, fy=0.86, h=0.5, enter="cut", motion="none"),
   L("pr-hammer-nails-01", "support", x=0.8, fy=0.9, h=0.13, enter="drop", at="nailed", motion="none")],
  [T("keyword", "2,000 [YEARS AGO]", 0, anim="slam_big", y=0.15), T("caption_bar", "a teacher from a tiny village", "teacher", case="mixed", tone="white", size="small")],
  [("boom_low", 0), ("wind_gust", "teacher"), ("hammer_clang", "nailed")], cam("push_in", 1.15, 0.5, 0.55), "DESERT", "VT-02", "wide", "hook", 9,
  grade="dark", hud=False, notes="E6/T6 cold open: painting + giant title slam on frame 1 (no iris hold); caption bar lower third.")
S([bg("bg-nazareth-workshop-01"), L("ch-jesus-teaching-01", x=0.32, fy=0.96, h=0.62, enter="slide_l", at="He"),
   L("pr-carpenter-tools-01", "support", x=0.75, fy=0.9, h=0.16, enter="pop", at="prove")],
  [T("keyword", "NOTHING [TO PROVE]", "nothing", y=0.14)], [("whoosh_soft", 0), ("pop", "prove")],
  cam("pan_rl", 1.1, 0.45, 0.6), "EDEN", "VT-04", "medium", "contrast", 7, transition_in="defocus", notes="E2 defocus in.")
S([bg("bg-pilate-court-01"), L("pr-roman-sword-01", "hero", x=0.5, fy=0.82, h=0.42, enter="drop", at="army", motion="none", cross={"at_word": "army"})],
  [T("label", "NO ARMY", "army", size="big", anim="fly_l", rot=-5, x=0.5, y=0.2)], [("sword_ring", "army"), ("stamp", "army")],
  cam("push_in", 1.25, 0.5, 0.5), "DESERT", "VT-09", "close", "list", 8, notes="Fast montage 1/3: prop + red slash + tilted tag (V1/V8).")
S([bg("bg-jerusalem-street-01"), L("pr-coin-pouch-01", "hero", x=0.5, fy=0.8, h=0.3, enter="drop", at="money", motion="none", cross={"at_word": "money"})],
  [T("label", "NO MONEY", "money", size="big", anim="fly_r", rot=4, x=0.5, y=0.2)], [("coin", "money"), ("stamp", "money")],
  cam("push_in", 1.3, 0.5, 0.55), "DESERT", "VT-09", "close", "list", 8)
S([bg("bg-temple-court-01"), L("pr-gold-crown-01", "hero", x=0.5, fy=0.78, h=0.28, enter="drop", at="throne", motion="none", cross={"at_word": "throne"})],
  [T("label", "NO THRONE", "throne", size="big", anim="fly_l", rot=-5, x=0.5, y=0.2)], [("glass", "throne"), ("stamp", "throne")],
  cam("push_in", 1.3, 0.5, 0.5), "DESERT", "VT-09", "close", "list", 8)
S([bg("bg-galilee-hill-01"), L("ch-crowd-followers-01", x=0.5, fy=0.98, h=0.55, enter="rise", at="death")],
  [T("keyword", "CHANGED [THE WORLD]", "changed", build=True, y=0.14)], [("choir_swell", "changed")],
  cam("pull_out", 1.2, 0.5, 0.6), "EDEN", "VT-02", "wide", "reveal", 8, notes="T3 word-by-word build on the voice.")
S([bg("bg-builtin-night"), L(P + "think-01", x=0.27, fy=1.02, h=0.82, enter="peek", at="So")],
  [T("big_word", "WHY?", "why", tone="red", anim="slam", x=0.62, y=0.42, behind=False), T("caption_bar", "Why was Jesus killed?", "killed", edge="top", case="mixed", size="small")],
  [("hit", "why"), ("riser", 0)], cam("push_in", 1.0), "COSMOS", "VT-12", "medium", "question", 9,
  notes="T5 big word slam + T17 the running question pinned on top.")
S([bg("bg-builtin-grid"), L(P + "count-01", x=0.22, fy=1.0, h=0.78, enter="slide_l", at="Was")],
  [T("sticky", "", 0, items=["Murder?", "Politics?", "The plan?"], item_words=["murder"], x=0.62, y=0.52)], [("paper_snap", "murder")],
  cam("push_in", 1.0), "PAPER", "VT-10", "medium", "list", 7, notes="S4 framework: the 3 whys as sticky notes (V1), returns every chapter.")
S([bg("bg-builtin-grid"), L(P + "count-01", x=0.22, fy=1.0, h=0.78, enter="cut")],
  [T("sticky", "", 0, items=["Murder?", "Politics?", "The plan?"], item_words=[0, "politics"], x=0.62, y=0.52)], [("paper_snap", "politics")],
  cam("push_in", 1.08, 0.6, 0.5), "PAPER", "VT-10", "medium", "list", 7)
S([bg("bg-builtin-grid"), L(P + "wow-01", x=0.22, fy=1.0, h=0.78, enter="cut"),
   L("pr-god-crown-symbol-01", "support", x=0.86, fy=0.42, h=0.22, enter="pop", at="plan", motion="pulse")],
  [T("sticky", "", 0, items=["Murder?", "Politics?", "The plan?"], item_words=[0, 0, "plan"], number=3, x=0.6, y=0.52)], [("magic", "plan"), ("paper_snap", "plan")],
  cam("push_in", 1.14, 0.6, 0.5), "PAPER", "VT-10", "medium", "question", 8, notes="Third note lit; God = crown symbol, never a face.")
S([bg("bg-modern-office-01"), L("ch-richard-pointing-01", x=0.32, fy=0.98, h=0.72, enter="slide_r", at="If")],
  [T("label", "RICHARD", 0, trait="the sceptic", x=0.32, y=0.9, anim="cut"),
   T("quote_badge", "If he was innocent, why didn't anyone stop it?", "innocent", x=0.68, y=0.32)], [("pop", "innocent")],
  cam("pan_lr", 1.0), "EDEN", "VT-06", "medium", "question", 7, notes="Name tag on the chest (V6); T19 quote badge beside, not on the face.")
S([bg("bg-modern-office-01"), L(P + "point-01", x=0.7, fy=0.98, h=0.72, enter="slide_r", at="Good"), L("ch-richard-arms-crossed-01", x=0.27, fy=0.98, h=0.7, enter="cut")],
  [T("keyword", "GOOD [QUESTION]", "question", y=0.14)], [("ding", "question")], cam("push_in", 1.0), "EDEN", "VT-06", "medium", "explain", 6)
S([bg("bg-builtin-desk"), L(P + "explain-01", x=0.18, fy=1.0, h=0.72, enter="cut")],
  [T("progress", "", "charges", items=["The charges", "The trial", "The deeper why"], number=1, y=0.5),
   T("keyword", "3 [STOPS]", 0, size="small", y=0.25, anim="pop")], [("click", "charges"), ("click", "trial"), ("click", "why")],
  cam("push_in", 1.0), "PAPER", "VT-10", "medium", "list", 6, notes="T49 tracker = the video's map (S11).")

# ============================== c01 THE CHARGES (temple court painting, many crops) ==============================
S([bg("bg-temple-court-01"), L("ch-religious-leaders-01", x=0.5, fy=0.97, h=0.6, enter="rise", at="religious")],
  [T("chapter_title", "The Charges", 0, ref="WHY 1", y=0.16, anim="slam_big")], [("boom_low", 0), ("crowd_shout", "dead")],
  cam("push_in", 1.0), "CURSE", "VT-03", "wide", "hook", 7, transition_in="dip_black", grade="dark", notes="E7 dip to black into the chapter.")
S([bg("bg-temple-court-01"), L("ch-jesus-teaching-01", x=0.3, fy=0.98, h=0.66, enter="cut"),
   L("pr-god-crown-symbol-01", "support", x=0.78, fy=0.4, h=0.2, enter="pop", at="God", motion="pulse")],
  [T("keyword", "SON [OF GOD]", "Son", y=0.14)], [("magic", "God")], cam("pan_rl", 1.3, 0.35, 0.55), "DESERT", "VT-05", "medium", "explain", 7,
  notes="Crop 2 of the temple painting.")
S([bg("bg-temple-court-01"), L("ch-jesus-teaching-01", x=0.3, fy=0.98, h=0.66, enter="cut")],
  [T("keyword", "FORGIVE [SINS]", "forgive", y=0.14)], [("sparkle", "forgive")], cam("push_in", 1.45, 0.3, 0.45), "DESERT", "VT-05", "close", "explain", 7)
S([bg("bg-builtin-grid"), L(P + "book-01", x=0.2, fy=1.0, h=0.72, enter="cut")],
  [T("equation", "Forgive sins", 0, shape="=", items=["only God"], x=0.6, y=0.45, at_word="only")], [("click", "only"), ("ding", "God")],
  cam("push_in", 1.0), "PAPER", "VT-10", "medium", "definition", 7, notes="T24 word equation on the board.")
S([bg("bg-temple-court-01"), L("ch-religious-leaders-01", x=0.32, fy=0.98, h=0.62, enter="cut")],
  [T("word_study", "Blasphemy", "blasphemy", sub="Claiming what belongs to God alone.", trait="a capital crime", item_words=["blasphemy"], x=0.7, y=0.42)],
  [("page_turn", "blasphemy")], cam("push_in", 1.2, 0.35, 0.55), "CURSE", "VT-11", "medium", "definition", 8, notes="T22 word study beside the leaders.")
S([bg("bg-temple-court-01"), L("ch-religious-leaders-01", x=0.32, fy=0.98, h=0.62, enter="cut"), L("pr-prisoner-chains-01", "support", x=0.78, fy=0.72, h=0.2, enter="drop", at="death", motion="none")],
  [T("keyword", "[A] DEATH [CRIME]", "death", tone="red", y=0.14)], [("thud", "death")], cam("push_in", 1.35, 0.5, 0.55), "CURSE", "VT-05", "medium", "consequence", 8)
S([bg("bg-galilee-hill-01"), L("ch-jesus-teaching-01", x=0.5, fy=0.97, h=0.62, enter="cut")],
  [T("orbit", "", "Sabbath", items=["Sabbath", "Outcasts", "Tax collectors"], item_words=["Sabbath", "Sabbath", "Sabbath"], x=0.5, y=0.6, r=0.27)],
  [("whoosh_soft", "Sabbath")], cam("push_in", 1.1, 0.5, 0.6), "EDEN", "VT-04", "medium", "list", 6, notes="T14 word orbit around Jesus (V7).")
S([bg("bg-galilee-hill-01"), L("ch-jesus-teaching-01", x=0.28, fy=0.97, h=0.62, enter="cut"), L("ch-crowd-followers-01", "support", x=0.72, fy=0.99, h=0.45, enter="slide_r", at="outcasts")],
  [T("keyword", "OUTCASTS [& TAX COLLECTORS]", "outcasts", size="small", y=0.14)], [("crowd_shout", "outcasts")],
  cam("pan_lr", 1.15, 0.5, 0.6), "EDEN", "VT-04", "medium", "explain", 6)
S([bg("bg-builtin-grid"), L(P + "explain-01", x=0.16, fy=1.0, h=0.66, enter="cut")],
  [T("bars", "", "popular", items=["Popularity", "Leaders' fear"], values=[0.92, 0.2], item_words=["popular"], x=0.6, y=0.56)],
  [("riser", "popular")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "contrast", 7, notes="E23 bars: popularity rises…")
S([bg("bg-builtin-grid"), L(P + "explain-01", x=0.16, fy=1.0, h=0.66, enter="cut")],
  [T("bars", "", 0, items=["Popularity", "Leaders' fear"], values=[0.92, 0.95], item_words=[0, "afraid"], x=0.6, y=0.56)],
  [("heartbeat", "afraid")], cam("push_in", 1.08, 0.6, 0.55), "PAPER", "VT-10", "medium", "contrast", 7, notes="…and the fear bar fills on 'afraid'.")
S([bg("bg-temple-court-01")], [T("big_word", "LAST STRAW", "straw", tone="red", anim="slam_big", y=0.45, behind=False)],
  [("hit", "straw")], cam("push_in", 1.0), "CURSE", "VT-12", "wide", "reveal", 9, transition_in="slide_down", focus={"at_word": "straw", "bg_blur": 8, "bg_grey": 0.6},
  notes="E4 slide-down + T5 slam over a blurred, darkened painting (V8).")
S([bg("bg-temple-court-01"), L("ch-jesus-teaching-01", x=0.3, fy=0.98, h=0.64, enter="cut"),
   L("pr-money-table-01", "support", x=0.7, fy=0.92, h=0.26, enter="drop", at="overturned", motion="shake")],
  [T("keyword", "OVERTURNED", "overturned", y=0.14, anim="slam")], [("thud", "overturned"), ("coin", "tables")],
  cam("push_in", 1.25, 0.5, 0.6), "CURSE", "VT-05", "medium", "emotion_peak", 9)
S([bg("bg-builtin-desk"), L("ch-caiaphas-01", x=0.22, fy=1.0, h=0.7, enter="cut")],
  [T("stack", "POWER", "power", anim="fly_r", x=0.68), T("stack", "TEMPLE", "temple", anim="fly_r", x=0.68), T("stack", "MONEY", "money", anim="fly_r", x=0.68),
   T("keyword", "A [THREAT]", "threat", size="small", y=0.14)], [("click", "power"), ("click", "temple"), ("coin", "money")],
  cam("push_in", 1.0), "PAPER", "VT-10", "medium", "list", 7, notes="T12 tag stack building beside the figure.")
S([bg("bg-temple-court-01"), L("ch-caiaphas-01", x=0.36, fy=0.98, h=0.66, enter="slide_l", at="So")],
  [T("label", "CAIAPHAS", "Caiaphas", trait="the high priest", x=0.75, y=0.3, point=[0.42, 0.55], anim="fly_r", rot=4)],
  [("pop", "Caiaphas")], cam("push_in", 1.15, 0.45, 0.55), "CURSE", "VT-05", "medium", "explain", 7, notes="T11 tag with a pointer line, off the face.")
S([bg("bg-temple-court-01"), L("ch-caiaphas-01", x=0.36, fy=0.98, h=0.66, enter="cut")],
  [T("caption_bar", "One man must die — for the nation", "one", case="mixed"), T("keyword", "ONE [MAN]", "man", y=0.14, x=0.62)],
  [("boom_low", "die")], cam("push_in", 1.4, 0.4, 0.5), "CURSE", "VT-05", "close", "reveal", 8, focus={"at_word": "die", "bg_blur": 6, "bg_grey": 0.5})
S([bg("bg-builtin-grid")], [T("chapter_card", "Why", 0, number=1, tone="yellow")], [("page_turn", 0)], cam("push_in", 1.0),
  "PAPER", "VT-13", "card", "callback", 7, notes="T40 full-screen chapter card = S4 framework return.")
S([bg("bg-builtin-grid"), L(P + "shrug-01", x=0.22, fy=1.0, h=0.76, enter="cut")],
  [T("keyword", "A MISTAKE", "mistake", exit={"type": "strike", "at_word": "mistake"}, strike_to="", y=0.3, x=0.62)], [("stamp", "mistake")],
  cam("push_in", 1.0), "PAPER", "VT-10", "medium", "contrast", 7)
S([bg("bg-builtin-grid"), L(P + "point-01", x=0.22, fy=1.0, h=0.76, enter="cut")],
  [T("keyword", "A [DECISION]", "decision", anim="slam", y=0.45, x=0.62)], [("hit", "decision")], cam("push_in", 1.1, 0.6, 0.5), "PAPER", "VT-10",
  "medium", "reveal", 8)

# ============================== c02 THE TRIAL ==============================
S([bg("bg-temple-court-01"), L("ch-religious-leaders-01", x=0.5, fy=0.97, h=0.6, enter="cut")],
  [T("chapter_title", "The Trial", 0, ref="WHY 2", y=0.16, anim="slam_big"), T("caption_bar", "could not kill him themselves", "could", case="mixed", tone="white", size="small")],
  [("boom_low", 0)], cam("pull_out", 1.25, 0.5, 0.6), "CURSE", "VT-03", "wide", "hook", 7, transition_in="dip_black", grade="dark")
S([bg("bg-pilate-court-01"), L("pr-roman-cross-01", "hero", x=0.32, fy=0.95, h=0.6, enter="rise", at="Rome", motion="none"),
   L("pr-roman-sword-01", "support", x=0.72, fy=0.85, h=0.34, enter="drop", at="crucifixion", motion="none")],
  [T("keyword", "ONLY [ROME]", "Rome", y=0.14)], [("sword_ring", "Rome"), ("thud", "crucifixion")], cam("push_in", 1.1, 0.5, 0.6), "DESERT", "VT-09", "medium", "explain", 7)
S([bg("bg-gethsemane-night-01"), L("ch-jesus-praying-01", x=0.42, fy=0.96, h=0.55, enter="fade", at="night"),
   L("pr-torch-01", "support", x=0.8, fy=0.82, h=0.3, enter="slide_r", at="arrested", motion="sway")],
  [T("label", "GETHSEMANE", "Gethsemane", x=0.25, y=0.2, point=[0.4, 0.62], anim="fly_l", rot=-4)], [("crickets_night", 0), ("flame_whoosh", "arrested")],
  cam("pan_rl", 1.15, 0.5, 0.6), "COSMOS", "VT-04", "wide", "explain", 7, transition_in="defocus", grade="night")
S([bg("bg-pilate-court-01"), L("ch-pilate-01", x=0.64, fy=0.98, h=0.66, enter="slide_r", at="brought")],
  [T("keyword", "TO [PILATE]", "Pilate", y=0.14, x=0.35)], [("whip", "brought")], cam("push_in", 1.0), "DESERT", "VT-05", "medium", "explain", 6)
S([bg("bg-pilate-court-01"), L("ch-pilate-01", x=0.64, fy=0.98, h=0.66, enter="cut")],
  [T("label", "PILATE", "Pilate", trait="Roman governor of Judea", x=0.3, y=0.32, point=[0.6, 0.6], anim="fly_l", rot=-4)],
  [("pop", "Pilate")], cam("push_in", 1.2, 0.55, 0.55), "DESERT", "VT-05", "medium", "definition", 6, notes="Crop 2 of the court painting.")
S([bg("bg-pilate-court-01"), L("ch-pilate-01", x=0.64, fy=0.98, h=0.66, enter="cut"), L("ch-jesus-teaching-01", x=0.26, fy=0.98, h=0.62, enter="slide_l", at="questioned")],
  [T("keyword", "NO [CRIME]", "crime", y=0.14)], [("stamp", "crime")], cam("pan_lr", 1.1, 0.45, 0.55), "DESERT", "VT-06", "medium", "reveal", 7)
S([bg("bg-pilate-court-01"), L("ch-pilate-01", x=0.64, fy=0.98, h=0.66, enter="cut")],
  [T("keyword", "TREASON", "treason", tone="red", anim="slam", y=0.14, x=0.36)], [("hit", "treason")], cam("push_in", 1.35, 0.6, 0.5), "CURSE", "VT-05", "close", "reveal", 8)
S([bg("bg-pilate-court-01"), L("pr-gold-crown-01", "hero", x=0.5, fy=0.7, h=0.3, enter="drop", at="king", motion="pulse")],
  [T("caption_bar", "He called himself a king", "king", case="mixed")], [("glass", "king")], cam("push_in", 1.15, 0.5, 0.5), "DESERT", "VT-09", "close", "explain", 7)
S([bg("bg-temple-court-01"), L("ch-religious-leaders-01", x=0.5, fy=0.98, h=0.62, enter="cut", motion="shake")],
  [T("keyword", "PRESSED [HARDER]", "pressed", y=0.14)], [("thud", "pressed")], cam("push_in", 1.3, 0.5, 0.55, amount=1.08), "CURSE", "VT-05", "medium", "emotion_peak", 8)
S([bg("bg-crowd-square-01"), L("ch-crowd-angry-01", x=0.5, fy=1.0, h=0.62, enter="rise", at="crowd", motion="shake")],
  [T("quote_badge", "Crucify him!", "Crucify", x=0.5, y=0.2, rot=-4)], [("crowd_shout", "Crucify"), ("hit", "Crucify")],
  cam("push_in", 1.1, 0.5, 0.6, amount=1.08), "CURSE", "VT-08", "wide", "emotion_peak", 10, grade="red")
S([bg("bg-pilate-court-01"), L("ch-pilate-01", x=0.5, fy=0.98, h=0.66, enter="cut"), L("pr-scales-01", "support", x=0.82, fy=0.6, h=0.26, enter="pop", at="choice", motion="sway")],
  [T("keyword", "A [CHOICE]", "choice", y=0.14)], [("ding", "choice")], cam("pull_out", 1.15, 0.6, 0.55), "DESERT", "VT-05", "medium", "contrast", 7)
S([{"asset": "bg-pilate-court-01", "role": "bg", "clip": [0, 0.5], "skew": 0.05}, {"asset": "bg-crowd-square-01", "role": "bg", "clip": [0.5, 1.0], "skew": 0.05},
   L("ch-jesus-teaching-01", x=0.27, fy=0.98, h=0.6, enter="slide_l", at="Jesus"), L("ch-barabbas-01", x=0.74, fy=0.98, h=0.6, enter="slide_r", at="Barabbas")],
  [T("label", "JESUS", "Jesus", x=0.27, y=0.9, anim="cut"), T("label", "BARABBAS", "Barabbas", trait="a prisoner", x=0.74, y=0.88, anim="cut")],
  [("whip", "Jesus"), ("whip", "Barabbas")], cam("push_in", 1.0), "DESERT", "VT-14", "medium", "contrast", 8, notes="C6 slanted split panels (V9).")
S([bg("bg-crowd-square-01"), L("ch-crowd-angry-01", x=0.5, fy=1.0, h=0.6, enter="cut", motion="shake")],
  [T("keyword", "BARABBAS", "Barabbas", tone="red", y=0.14, anim="slam")], [("crowd_shout", "chose")], cam("pan_lr", 1.15, 0.5, 0.6), "CURSE", "VT-08", "wide", "reveal", 9,
  lens={"at_word": "crowd", "dur_s": 2.0, "from": [0.25, 0.65], "to": [0.72, 0.6], "r": 0.17, "zoom": 1.9}, notes="E15 magnifier sweeps the crowd.")
S([bg("bg-pilate-court-01"), L("ch-pilate-01", x=0.36, fy=0.98, h=0.66, enter="cut"), L("pr-water-bowl-01", "support", x=0.68, fy=0.86, h=0.16, enter="pop", at="washed", motion="none")],
  [T("keyword", "WASHED [HIS HANDS]", "washed", y=0.14)], [("pop", "washed")], cam("push_in", 1.25, 0.45, 0.6), "DESERT", "VT-05", "medium", "explain", 7)
S([bg("bg-pilate-court-01"), L("ch-pilate-01", x=0.36, fy=0.98, h=0.66, enter="cut")],
  [T("caption_bar", "an innocent man, handed over to die", "innocent", case="mixed"), T("keyword", "INNOCENT", "innocent", y=0.14, x=0.68)],
  [("boom_low", "die")], cam("push_in", 1.45, 0.4, 0.5), "CURSE", "VT-05", "close", "consequence", 8, grade="dark")
S([bg("bg-builtin-grid")], [T("chapter_card", "Why", 0, number=2, tone="blue")], [("page_turn", 0)], cam("push_in", 1.0), "PAPER", "VT-13", "card", "callback", 7)
S([bg("bg-builtin-desk"), L(P + "count-01", x=0.2, fy=1.0, h=0.72, enter="cut")],
  [T("stack", "FEAR", "Fear", anim="fly_r", x=0.66), T("stack", "POLITICS", "politics", anim="fly_r", x=0.66), T("stack", "A CROWD", "crowd", anim="fly_r", x=0.66)],
  [("click", "Fear"), ("click", "politics"), ("crowd_shout", "crowd")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "list", 7)
S([bg("bg-golgotha-dusk-01"), L("pr-crown-of-thorns-01", "hero", x=0.5, fy=0.7, h=0.26, enter="drop", at="crown", motion="none"),
   L("pr-purple-robe-01", "support", x=0.2, fy=0.92, h=0.34, enter="slide_l", at="mocked", motion="sway")],
  [T("stack", "BEATEN", "beaten", anim="fly_r", x=0.76), T("stack", "MOCKED", "mocked", anim="fly_r", x=0.76)], [("thud", "beaten"), ("hit", "crown")],
  cam("push_in", 1.2, 0.5, 0.55), "CURSE", "VT-09", "close", "emotion_peak", 9, grade="dark", notes="T13 tags around the object.")
S([bg("bg-golgotha-dusk-01"), L("ch-jesus-cross-01", x=0.5, fy=0.99, h=0.8, enter="rise", at="nailed", motion="none"),
   L("pr-hammer-nails-01", "support", x=0.8, fy=0.92, h=0.14, enter="drop", at="nailed", motion="none")],
  [T("keyword", "NAILED", "nailed", tone="red", y=0.12, x=0.24, anim="slam")], [("hammer_clang", "nailed"), ("boom_low", "Jerusalem")],
  cam("push_in", 1.0), "CURSE", "VT-02", "wide", "emotion_peak", 10, grade="dark")
S([bg("bg-golgotha-dusk-01"), L("pr-dark-sun-01", "hero", x=0.5, fy=0.42, h=0.3, enter="fade", at="darkness", motion="pulse")],
  [T("counter", "HOURS", "three", to=3, y=0.72)], [("thunder", "darkness"), ("tick", "three")],
  cam("pull_out", 1.2, 0.5, 0.4), "COSMOS", "VT-02", "wide", "reveal", 9, grade="night", transition_in="dip_black")

# ============================== c03 THE DEEPER WHY ==============================
S([bg("bg-builtin-glory"), L("pr-god-crown-symbol-01", "hero", x=0.5, fy=0.6, h=0.34, enter="rise", at="deeper", motion="pulse")],
  [T("chapter_title", "The Deeper Why", 0, ref="WHY 3", y=0.82, anim="slam_big")], [("choir_swell", "deeper")],
  cam("push_in", 1.0), "GLORY", "VT-03", "wide", "reveal", 8, transition_in="flash", notes="E6 white flash into the glory section.")
S([bg("bg-golgotha-dusk-01")], [T("ruler", "YEARS EARLIER", "seven", **{"from": 0, "to": 700}), T("label", "ISAIAH", "Isaiah", x=0.5, y=0.3, anim="fly_l", rot=-4)],
  [("tick", "seven"), ("page_turn", "Isaiah")], cam("pan_rl", 1.1, 0.5, 0.5), "PAPER", "VT-15", "wide", "explain", 7, grade="sepia",
  notes="T53 ruler timeline counting back 700 years.")
S([bg("bg-builtin-bible_page"), L("pr-old-scroll-01", "support", x=0.88, fy=0.9, h=0.14, enter="pop", at="pierced", motion="pulse")],
  [T("verse_card", lines[len(scenes)][0], 0, plain=True, ref="Isaiah 53:5", highlight=["pierced for our transgressions", "crushed for our iniquities"], anim="cut")],
  [("page_turn", 0), ("boom_low", "pierced")], cam("push_in", 1.0), "PAPER", "VT-07", "card", "scripture", 7)
S([bg("bg-builtin-grid"), L(P + "explain-01", x=0.2, fy=1.0, h=0.74, enter="cut")],
  [T("equation", "His sins", "sins", shape="=", items=["0"], x=0.62, y=0.45)], [("click", "sins")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "definition", 7)
S([bg("bg-golgotha-dusk-01"), L("ch-jesus-cross-01", x=0.5, fy=0.99, h=0.8, enter="cut", motion="none"), L("pr-heart-01", "support", x=0.84, fy=0.4, h=0.16, enter="pop", at="ours", motion="pulse")],
  [T("keyword", "FOR [OURS]", "ours", y=0.12, x=0.22, anim="slam")], [("heartbeat", "ours")], cam("push_in", 1.25, 0.5, 0.4), "GLORY", "VT-02", "medium", "reveal", 9, grade="glow")
S([bg("bg-builtin-bible_page"), L("pr-gift-box-01", "support", x=0.88, fy=0.9, h=0.15, enter="pop", at="gift", motion="pulse")],
  [T("verse_card", lines[len(scenes)][0], 0, plain=True, ref="Romans 6:23", highlight=["wages of sin is death", "free gift of God is eternal life"], anim="cut")],
  [("page_turn", 0), ("sparkle", "gift")], cam("push_in", 1.0), "PAPER", "VT-07", "card", "scripture", 7)
S([bg("bg-builtin-grid"), L("pr-scales-01", "hero", x=0.32, fy=0.85, h=0.4, enter="drop", at="wrong", motion="sway")],
  [T("keyword", "EVERY WRONG [HAS A COST]", "cost", size="small", y=0.14, x=0.62)], [("thud", "wrong"), ("coin", "cost")],
  cam("push_in", 1.0), "PAPER", "VT-10", "medium", "consequence", 7)
S([bg("bg-builtin-night")], [T("big_word", "DEATH", "death", tone="red", anim="slam_big", y=0.45, behind=False)], [("boom_low", "death")],
  cam("push_in", 1.0), "COSMOS", "VT-12", "card", "consequence", 10, transition_in="defocus")
S([bg("bg-golgotha-dusk-01"), L("pr-roman-cross-01", "hero", x=0.5, fy=0.88, h=0.55, enter="cut", motion="none")],
  [T("keyword", "AN ACCIDENT", "accident", exit={"type": "strike", "at_word": "accident"}, strike_to="A RESCUE", y=0.2)], [("stamp", "accident")],
  cam("push_in", 1.2, 0.5, 0.5), "GLORY", "VT-02", "wide", "reveal", 8, grade="glow", notes="T37 strike + correction.")
S([bg("bg-builtin-bible_page"), L("pr-prisoner-chains-01", "support", x=0.88, fy=0.9, h=0.15, enter="pop", at="ransom", motion="shake")],
  [T("verse_card", lines[len(scenes)][0], 0, plain=True, ref="Mark 10:45", highlight=["ransom for many"], anim="cut")],
  [("page_turn", 0), ("ding", "ransom")], cam("push_in", 1.0), "PAPER", "VT-07", "card", "scripture", 7)
S([bg("bg-builtin-grid"), L(P + "book-01", x=0.2, fy=1.0, h=0.72, enter="cut")],
  [T("word_study", "Ransom", "ransom", sub="A price paid to set someone free.", trait="freedom", item_words=["free"], x=0.62, y=0.45)],
  [("page_turn", "ransom"), ("sparkle", "free")], cam("push_in", 1.0), "PAPER", "VT-11", "medium", "definition", 7)
S([bg("bg-golgotha-dusk-01"), L("ch-jesus-cross-01", x=0.5, fy=0.99, h=0.8, enter="cut", motion="none")],
  [T("keyword", "ONE [GREEK WORD]", "Greek", y=0.12, x=0.24)], [("wind_gust", "cry")], cam("push_in", 1.35, 0.5, 0.35), "COSMOS", "VT-02", "close", "reveal", 8, grade="dark")
S([bg("bg-builtin-grid"), L(P + "book-01", x=0.2, fy=1.0, h=0.72, enter="cut")],
  [T("word_study", "Tetelestai", 0, sub="Written on paid bills in Jesus' day: 'paid in full'.", trait="finished", item_words=["Tetelestai"], x=0.62, y=0.45, anim="type")],
  [("typing", 0)], cam("push_in", 1.0), "PAPER", "VT-11", "medium", "definition", 8, notes="VERIFY: receipt usage is commonly cited; kept as a sub-line, not a verse.")
S([bg("bg-builtin-glory")], [T("keyword", "IT IS [FINISHED]", "finished", anim="slam_big", y=0.45)], [("choir_swell", "finished")],
  cam("push_in", 1.0), "GLORY", "VT-12", "card", "emotion_peak", 10)
S([bg("bg-builtin-desk"), L("pr-debt-paper-01", "hero", x=0.5, fy=0.8, h=0.4, enter="drop", at="debt", motion="none", cross={"at_word": "paid"})],
  [T("label", "PAID", "paid", size="big", anim="slam", rot=-8, x=0.5, y=0.5)], [("stamp", "paid")], cam("push_in", 1.2, 0.5, 0.55), "PAPER", "VT-09", "close", "reveal", 9)
S([bg("bg-tomb-garden-01"), L("pr-tomb-stone-01", "support", x=0.72, fy=0.94, h=0.36, enter="slide_r", at="tomb", motion="none")],
  [T("counter", "DAYS LATER", "Three", to=3, y=0.15)], [("stone_roll", "tomb"), ("tick", "Three")], cam("pan_lr", 1.15, 0.5, 0.55), "EDEN", "VT-02", "wide", "reveal", 8,
  transition_in="dip_black")
S([bg("bg-tomb-garden-01"), L("ch-jesus-risen-01", x=0.5, fy=0.97, h=0.62, enter="ghost", at="alive", aura=True, motion="float")],
  [T("keyword", "ALIVE", "alive", y=0.14, anim="slam")], [("choir_swell", "alive")], cam("push_in", 1.2, 0.5, 0.55), "GLORY", "VT-04", "medium", "emotion_peak", 9, grade="glow")
S([bg("bg-galilee-hill-01"), L("ch-disciples-01", x=0.5, fy=0.98, h=0.58, enter="rise", at="fishermen")],
  [T("keyword", "FRIGHTENED", "frightened", y=0.14, exit={"type": "strike", "at_word": "fearless"}, strike_to="FEARLESS")], [("swoosh_up", "fearless")],
  cam("push_in", 1.15, 0.5, 0.6), "EDEN", "VT-04", "medium", "reveal", 8)
S([bg("bg-modern-office-01"), L(P + "point-01", x=0.7, fy=0.98, h=0.72, enter="slide_r", at="Richard"), L("ch-richard-arms-crossed-01", x=0.26, fy=0.98, h=0.7, enter="cut")],
  [T("caption_bar", "So, why was Jesus killed?", "why", edge="top", case="mixed", size="small")], [("whoosh_soft", 0)], cam("push_in", 1.0), "EDEN", "VT-06", "medium", "callback", 7,
  transition_in="defocus")
S([bg("bg-builtin-grid"), L(P + "count-01", x=0.2, fy=1.0, h=0.76, enter="cut")],
  [T("sticky", "", 0, items=["Power", "Politics", "Love"], x=0.62, y=0.52)], [("paper_snap", "whys"), ("ding", "answer")],
  cam("push_in", 1.0), "PAPER", "VT-10", "medium", "callback", 8, notes="S4 framework returns with the answers.")
S([bg("bg-temple-court-01"), L("ch-religious-leaders-01", x=0.32, fy=0.98, h=0.62, enter="cut")],
  [T("keyword", "FOR [POWER]", "power", y=0.14, x=0.68)], [("coin", "power")], cam("push_in", 1.2, 0.4, 0.55), "CURSE", "VT-05", "medium", "callback", 7,
  notes="S9 callback montage 1/3 (earlier paintings).")
S([bg("bg-pilate-court-01"), L("ch-pilate-01", x=0.64, fy=0.98, h=0.66, enter="cut")],
  [T("keyword", "FOR [POLITICS]", "politics", y=0.14, x=0.32)], [("sword_ring", "politics")], cam("push_in", 1.2, 0.6, 0.55), "DESERT", "VT-05", "medium", "callback", 7)
S([bg("bg-builtin-glory"), L("pr-heart-01", "hero", x=0.5, fy=0.62, h=0.3, enter="pop", at="love", motion="pulse"),
   L("pr-god-crown-symbol-01", "support", x=0.5, fy=0.3, h=0.18, enter="fade", at="God", motion="pulse")],
  [T("keyword", "FOR [LOVE]", "love", y=0.82, anim="slam")], [("choir_swell", "love")], cam("push_in", 1.0), "GLORY", "VT-12", "card", "emotion_peak", 10)
S([bg("bg-builtin-bible_page"), L("pr-heart-01", "support", x=0.88, fy=0.9, h=0.14, enter="pop", at="loved", motion="pulse")],
  [T("verse_card", lines[len(scenes)][0], 0, plain=True, ref="John 3:16", highlight=["God so loved the world", "eternal life"], anim="cut")],
  [("page_turn", 0), ("sparkle", "loved")], cam("push_in", 1.0), "PAPER", "VT-07", "card", "scripture", 8)
S([bg("bg-builtin-speedlines"), L(P + "point-01", x=0.5, fy=1.0, h=0.82, enter="rise", at="includes")],
  [T("big_word", "YOU", "you", tone="orange", anim="slam_big", y=0.25, x=0.5, behind=False)], [("hit", "you")], cam("push_in", 1.0), "GLORY", "VT-12", "medium", "emotion_peak", 10,
  notes="S10 final call: pointing at the viewer.")
S([bg("bg-builtin-night"), L(P + "think-01", x=0.27, fy=1.02, h=0.82, enter="cut")],
  [T("big_word", "WHY?", "Why", tone="red", anim="slam", x=0.62, y=0.42, behind=False)], [("hit", "Why")], cam("push_in", 1.0), "COSMOS", "VT-12", "medium", "callback", 9,
  notes="Bookend: same shot as the opening question.")
S([bg("bg-builtin-glory"), L(P + "wave-01", x=0.5, fy=1.0, h=0.78, enter="rise", at="live")],
  [T("keyword", "SO YOU [COULD LIVE]", "live", build=True, y=0.14)], [("choir_swell", "live")], cam("push_in", 1.0), "GLORY", "VT-12", "medium", "emotion_peak", 10)
S([bg("bg-galilee-hill-01"), L(P + "explain-01", x=0.5, fy=0.98, h=0.7, enter="cut")],
  [T("caption_bar", "What will you do with him?", "question", case="mixed")], [("riser", "question")], cam("pull_out", 1.2, 0.5, 0.6), "EDEN", "VT-04", "medium",
  "question", 8, exit_transition=None, notes="Open question to end on.")

assert len(scenes) == len(lines), (len(scenes), len(lines))
# camera variety: plain push-ins on paintings rotate through the measured moves (never the same twice in a row)
CYCLE = ["push_in", "pan_lr", "pull_out", "pan_rl", "push_in", "tilt_up"]
for i, s in enumerate(scenes):
    if s["camera"]["move"] == "push_in" and s["shot"] != "card" and i % 3:
        s["camera"]["move"] = CYCLE[i % len(CYCLE)]
# presenter interrupts (Ref 1/3): the last shot freezes, blurs and greys; the presenter explains in front of it
for sid in ("s016", "s047"):
    s = next(x for x in scenes if x["id"] == sid)
    s["freeze_prev"] = True
    s["notes"] = (s.get("notes", "") + " Presenter interrupt over the frozen previous shot.").strip()
# chapters / music re-anchored to the new ids
first = {}
for s in scenes:
    first.setdefault(s["chapter"], s["id"])
chapters = [dict(c, first_scene=first[c["id"]]) for c in SRC["chapters"]]
seg = {c: [s["id"] for s in scenes if s["chapter"] == c] for c in first}
music = [dict(m, first_scene=seg[ch][0], last_scene=seg[ch][-1]) for m, ch in zip(SRC["music_segments"], ["c00", "c01", "c02", "c03"])]
use = lambda a: [s["id"] for s in scenes if any(l["asset"] == a for l in s["layers"])]
plan = {"version": 1, "meta": dict(SRC["meta"]), "cast": SRC["cast"], "pronunciations": SRC["pronunciations"], "chapters": chapters,
        "music_segments": music, "assets": SRC["assets"],
        "motifs": [{"id": "MOT-CROSS", "asset": "pr-roman-cross-01", "scenes": use("pr-roman-cross-01")},
                   {"id": "MOT-CROWN", "asset": "pr-god-crown-symbol-01", "scenes": use("pr-god-crown-symbol-01")},
                   {"id": "MOT-HEART", "asset": "pr-heart-01", "scenes": use("pr-heart-01")}],
        "scenes": scenes,
        "qc": {"warnings": [
            "Mix c00: E6 slam open, E2 defocus, E7-ready caption bars · T6 slam_big, T11/T13 tilted tags + red slashes, T3 build, T5 big word, T17 top question, T52 sticky framework, T19 quote badge, T49 tracker · C1 crops, C3 God = crown · S4 framework, S11 map.",
            "Mix c01: E7 dip, E4 slide-down, focus pulls · T24 equation, T22 word study, T14 orbit, E23 bars, T12 stack, T11 pointer tag, T16 caption, T40 chapter card, T37 strike · C1 temple painting 8 crops · S4 WHY 1.",
            "Mix c02: E2 defocus, E7 dip, E15 lens · T11 pointer tags, T19 quote badge, T16 caption, T8 counter, T40 card, T13 tags · C6 slanted split, C1 court painting 7 crops · S4 WHY 2.",
            "Mix c03: E6 flash, E2 defocus, E7 dip · T53 ruler, T20 verses, T24 equation, T22 word studies (type), T5/T6 slams, T37 strikes · C1 crops, C3 God = crown + light · S4 WHY 3, S9 callback, S10 YOU."],
            "doubt_scenes": ["s066", "s047"], "cue_coverage": SRC["qc"].get("cue_coverage", {})}}
(HERE / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
print("scenes", len(scenes))
