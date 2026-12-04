"""v3 edit plan for "Why Was Jesus Killed?" — same script, same 53 images, same David voice (cache, 0 credits).
What changed from v2 after the user's review (props vanished, too-fast switching, no layers, no motion/weather):
- HELD SHOTS: sentences are grouped into shots of ~4–8 s ("cont": true = same shot, see app/resolve.py). Props and
  texts stay and build up inside the shot; new things arrive every 1–3 s INSIDE the shot, like the reference.
- 3–4 LAYERS per painting shot: ambient/weather fx, mid figures, hero, support prop, blurred foreground.
- SCRIPT-DRIVEN MOTION: every verb that moves gets motion (nailed, overturned, shouted, arrested, washed, rolled away…).
- LABELS UNDER PROPS (V1 "MORE WEALTH" style) and list builds inside one shot.
usage: python build_plan.py -> plan.json"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = json.loads((HERE.parent / "why-jesus-killed" / "plan.json").read_text(encoding="utf-8"))
SPLITS = {"s012": "Good question, Richard.", "s015": "He had claimed to forgive sins,", "s016": "To them, that was blasphemy,",
          "s017": "He had also healed on the Sabbath,", "s018": "Every miracle made him more popular,",
          "s029": "So at night, they arrested him in a garden called Gethsemane,", "s032": "The charge they brought to Pilate was treason,",
          "s038": "So Pilate washed his hands,", "s041": "Jesus was beaten, mocked with a crown of thorns,", "s059": "His followers saw him alive,"}
lines = []
for s in SRC["scenes"]:
    t = s["text"]
    if s["id"] in SPLITS:
        a = SPLITS[s["id"]]; assert t.startswith(a + " ")
        lines += [(a, s["chapter"], s["speaker"]), (t[len(a) + 1:], s["chapter"], s["speaker"])]
    else:
        lines.append((t, s["chapter"], s["speaker"]))

scenes = []
def cam(move="push_in", z=1.0, x=0.5, y=0.5, amount=1.07):
    c = {"move": move, "amount": amount}
    if z != 1.0: c["frame"] = {"x": x, "y": y, "zoom": z}
    return c
def bg(a, **k): d = {"asset": a, "role": "bg"}; d.update(k); return d
def fx(kind, x=0.5, y=0.5, h=1.0, at=None, **k):
    d = {"asset": f"fx-builtin-{kind}", "role": "fx", "x": x, "feet_y": y, "height": h,
         "enter": {"type": "cut"} if at is None else {"type": "fade", "at_word": at}}
    d.update(k); return d
def L(a, role="hero", x=0.5, fy=0.95, h=None, enter="rise", at=None, motion="idle_bob", **k):
    d = {"asset": a, "role": role, "x": x, "feet_y": fy, "motion": motion}
    if h: d["height"] = h
    d["enter"] = {"type": "cut"} if enter == "cut" else {"type": enter, "at_word": at if at is not None else 0}
    d.update(k); return d
def FG(a, x=0.88, fy=1.35, h=1.0, blur=9): return {"asset": a, "role": "fg", "x": x, "feet_y": fy, "height": h, "blur": blur, "motion": "drift", "enter": {"type": "cut"}}
def T(style, text="", at=0, **k): d = {"style": style, "text": text, "at_word": at}; d.update(k); return d
def UNDER(text, x, y, at, **k): return T("label", text, at, x=x, y=y, anim="pop", **k)  # label under a prop
def _scene(cont, layers, texts, sfx, camera, world, vt, shot, intent, arousal, kw):
    i = len(scenes); text, ch, spk = lines[i]
    sc = {"id": f"s{i + 1:03d}", "speaker": spk, "text": text, "chapter": ch, "intent": intent, "arousal": arousal, "world": world,
          "visual_type": vt, "shot": shot, "camera": camera or cam(), "layers": list(layers), "text_blocks": list(texts),
          "sfx": [{"id": a, "at_word": b} for a, b in sfx], "transition_in": "cut"}
    if cont: sc["cont"] = True
    sc.update(kw); scenes.append(sc)
def SHOT(layers, texts=(), sfx=(), camera=None, world="DESERT", vt="VT-05", shot="medium", intent="explain", arousal=6, **kw):
    _scene(False, layers, texts, sfx, camera, world, vt, shot, intent, arousal, kw)
def ADD(layers=(), texts=(), sfx=(), intent="explain", arousal=6, **kw):  # next sentence, same shot
    prev = scenes[-1]
    _scene(True, layers, texts, sfx, prev["camera"], prev["world"], prev["visual_type"], prev["shot"], intent, arousal, kw)

P = "ch-presenter-"
# ============================== c00 THE QUESTION ==============================
SHOT([bg("bg-golgotha-dusk-01"), fx("clouds"), L("pr-roman-cross-01", x=0.5, fy=0.86, h=0.5, enter="cut", motion="none"),
      L("pr-hammer-nails-01", "support", x=0.78, fy=0.9, h=0.13, enter="drop", at="nailed", motion="shake"), FG("ch-crowd-followers-01", 0.1, 1.4, 0.9)],
     [T("date_stamp", "AD 33 · JERUSALEM", 0, x=0.2, y=0.1), T("caption_bar", "a teacher from a tiny village", "teacher", case="mixed", tone="white", size="small")],
     [("boom_low", 0), ("wind_gust", "teacher"), ("hammer_clang", "nailed")], cam("push_in", 1.12, 0.5, 0.6), "DESERT", "VT-02", "wide", "hook", 9,
     grade="dark", hud=False, notes="Cold open: title slam on frame 1, drifting clouds, blurred crowd in front (3 depth layers).")
ADD([L("ch-jesus-teaching-01", "mid", x=0.25, fy=0.97, h=0.5, enter="fade", at="He", motion="sway")],
    [T("keyword", "NOTHING [TO PROVE]", "nothing", y=0.14), UNDER("ROME'S EVIDENCE: NONE", 0.25, 0.9, "prove", size=None)],
    [("pop", "prove")], "contrast", 7)
SHOT([bg("bg-pilate-court-01"), fx("rays", 0.5), L("pr-roman-sword-01", "support", x=0.22, fy=0.7, h=0.36, enter="drop", at="army", motion="none", cross={"at_word": "army"})],
     [UNDER("NO ARMY", 0.22, 0.77, "army")], [("sword_ring", "army"), ("stamp", "army")], cam("pan_lr", 1.0), "DESERT", "VT-09", "medium", "list", 8,
     notes="List build in ONE held shot: each prop drops in with its label under it and a red slash (V1 'MORE WEALTH').")
ADD([L("pr-coin-pouch-01", "support", x=0.5, fy=0.7, h=0.24, enter="drop", at="money", motion="none", cross={"at_word": "money"})],
    [UNDER("NO MONEY", 0.5, 0.77, "money")], [("coin", "money"), ("stamp", "money")], "list", 8)
ADD([L("pr-gold-crown-01", "support", x=0.78, fy=0.7, h=0.22, enter="drop", at="throne", motion="none", cross={"at_word": "throne"})],
    [UNDER("NO THRONE", 0.78, 0.77, "throne")], [("glass", "throne"), ("stamp", "throne")], "list", 8)
SHOT([bg("bg-galilee-hill-01"), fx("clouds"), L("ch-crowd-followers-01", "hero", x=0.5, fy=0.99, h=0.55, enter="rise", at="And", motion="sway"),
      L("ch-disciples-01", "mid", x=0.15, fy=0.92, h=0.36, enter="slide_l", at="death", motion="sway")],
     [T("keyword", "CHANGED [THE WORLD]", "changed", build=True, y=0.14), T("hidden_lamp", "", 0, x=0.93, y=0.62, r=0.04)], [("choir_swell", "changed")],
     cam("pull_out", 1.2, 0.5, 0.6), "EDEN", "VT-02", "wide", "reveal", 8, transition_in="defocus")
SHOT([bg("bg-builtin-night"), fx("stars"), L(P + "think-01", x=0.27, fy=1.02, h=0.82, enter="peek", at="So")],
     [T("big_word", "WHY?", "why", tone="red", anim="slam", x=0.62, y=0.42, behind=False), T("caption_bar", "Why was Jesus killed?", "killed", edge="top", case="mixed", size="small")],
     [("hit", "why"), ("riser", 0)], cam("push_in", 1.0), "COSMOS", "VT-12", "medium", "question", 9)
SHOT([bg("bg-builtin-grid"), L(P + "count-01", x=0.2, fy=1.0, h=0.78, enter="slide_l", at="Was")],
     [T("sticky", "", 0, items=["Murder?", "Politics?", "The plan?"], item_words=["murder"], x=0.6, y=0.52)], [("paper_snap", "murder")],
     cam("push_in", 1.0), "PAPER", "VT-10", "medium", "list", 7, notes="Sticky framework built in one held shot (no flicker).")
ADD(texts=[], sfx=[("paper_snap", "politics")], intent="list", arousal=7)
ADD([L(P + "count-01", x=0.2, fy=1.0, h=0.78, enter="cut", poses=[{"asset": P + "wow-01", "at_word": "plan"}]),
     L("pr-god-crown-symbol-01", "support", x=0.88, fy=0.4, h=0.2, enter="pop", at="plan", motion="pulse")], [],
    [("magic", "plan"), ("paper_snap", "plan")], "question", 8)
SHOT([bg("bg-modern-office-01"), fx("rays", 0.8), L("ch-richard-pointing-01", x=0.3, fy=0.98, h=0.72, enter="slide_r", at="If", motion="shake")],
     [T("label", "RICHARD", 0, trait="the sceptic", x=0.3, y=0.9, anim="cut"), T("quote_badge", "If he was innocent, why didn't anyone stop it?", "innocent", x=0.68, y=0.32)],
     [("pop", "innocent")], cam("pan_lr", 1.0), "EDEN", "VT-06", "medium", "question", 7)
ADD([L(P + "point-01", "hero", x=0.72, fy=0.98, h=0.72, enter="slide_r", at="Good")], [T("mascot", "Good question!", "question", emote="think", x=0.5, y=0.3)],
    [("ding", "question")], "explain", 6)
ADD([], [T("progress", "", "charges", items=["The charges", "The trial", "The deeper why"], number=1, y=0.82)],
    [("click", "charges"), ("click", "trial"), ("click", "why")], "list", 6)

# ============================== c01 THE CHARGES ==============================
SHOT([bg("bg-temple-court-01"), fx("rays", 0.4), L("ch-religious-leaders-01", "hero", x=0.66, fy=0.97, h=0.58, enter="rise", at="religious", motion="sway"),
      FG("ch-crowd-angry-01", 0.06, 1.4, 0.95)],
     [T("chapter_title", "The Charges", 0, ref="WHY 1", y=0.16, anim="slam_big", exit={"type": "fade", "at_word": "dead"})], [("boom_low", 0), ("crowd_shout", "dead")],
     cam("push_in", 1.0), "CURSE", "VT-03", "wide", "hook", 7, transition_in="dip_black", grade="dark")
ADD([L("ch-jesus-teaching-01", "mid", x=0.24, fy=0.97, h=0.56, enter="slide_l", at="He"),
     L("pr-god-crown-symbol-01", "support", x=0.24, fy=0.38, h=0.16, enter="pop", at="God", motion="pulse")],
    [T("keyword", "SON [OF GOD]", "Son", y=0.14, x=0.62)], [("magic", "God")], "explain", 7)
SHOT([bg("bg-builtin-grid"), L(P + "book-01", x=0.18, fy=1.0, h=0.72, enter="slide_l", at="He")],
     [T("keyword", "FORGIVE [SINS]", "forgive", y=0.2, x=0.6)], [("sparkle", "forgive")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "definition", 7)
ADD([], [T("equation", "Forgive sins", "only", shape="=", items=["only God"], x=0.6, y=0.5)], [("click", "only"), ("ding", "God")], "definition", 7)
SHOT([bg("bg-temple-court-01"), fx("rays", 0.3), L("ch-religious-leaders-01", "hero", x=0.3, fy=0.98, h=0.62, enter="cut", motion="shake"),
      FG("ch-crowd-angry-01", 0.94, 1.4, 0.95)],
     [T("word_study", "Blasphemy", "blasphemy", sub="Claiming what belongs to God alone.", trait="a capital crime", item_words=["blasphemy"], x=0.68, y=0.36)],
     [("page_turn", "blasphemy")], cam("push_in", 1.15, 0.4, 0.55), "CURSE", "VT-11", "medium", "definition", 8)
ADD([L("pr-prisoner-chains-01", "support", x=0.68, fy=0.82, h=0.16, enter="drop", at="death", motion="shake")],
    [UNDER("DEATH PENALTY", 0.68, 0.88, "death", tone="orange")], [("thud", "death")], "consequence", 8)
SHOT([bg("bg-galilee-hill-01"), fx("clouds"), L("ch-jesus-teaching-01", x=0.5, fy=0.97, h=0.6, enter="cut", motion="sway")],
     [T("orbit", "", "Sabbath", items=["Sabbath", "Outcasts", "Tax collectors"], item_words=["Sabbath", "outcasts", "tax"], x=0.5, y=0.55, r=0.3)],
     [("whoosh_soft", "Sabbath")], cam("push_in", 1.08, 0.5, 0.6), "EDEN", "VT-04", "medium", "list", 6)
ADD([L("ch-crowd-followers-01", "mid", x=0.86, fy=1.0, h=0.42, enter="slide_r", at="outcasts", motion="walk_l")], [], [("crowd_shout", "outcasts")], "explain", 6)
SHOT([bg("bg-builtin-grid"), L(P + "explain-01", x=0.16, fy=1.0, h=0.66, enter="slide_l", at="Every")],
     [T("bars", "", "popular", items=["Popularity", "Leaders' fear"], values=[0.92, 0.2], item_words=["popular"], x=0.6, y=0.56)],
     [("riser", "popular")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "contrast", 7)
ADD([], [T("bars", "", "afraid", items=["Popularity", "Leaders' fear"], values=[0.92, 0.95], item_words=["afraid", "afraid"], x=0.6, y=0.56)],
    [("heartbeat", "afraid")], "contrast", 7)
SHOT([bg("bg-temple-court-01"), fx("rays", 0.6), L("ch-jesus-teaching-01", x=0.32, fy=0.98, h=0.62, enter="slide_l", at="came", motion="idle_bob")],
     [T("keyword", "LAST [STRAW]", "straw", tone="red", anim="slam", y=0.14)], [("hit", "straw")], cam("push_in", 1.1, 0.45, 0.6), "CURSE", "VT-05", "medium", "reveal", 9,
     transition_in="slide_down")
ADD([L("pr-money-table-01", "support", x=0.72, fy=0.93, h=0.28, enter="drop", at="overturned", motion="shake"),
     L("pr-coin-pouch-01", "support", x=0.86, fy=0.72, h=0.12, enter="drop", at="tables", motion="spin")],
    [T("big_word", "OVERTURNED", "overturned", anim="slam", x=0.62, y=0.3, behind=False)], [("thud", "overturned"), ("coin", "tables")], "emotion_peak", 9)
ADD([L("ch-religious-leaders-01", "mid", x=0.86, fy=0.97, h=0.46, enter="slide_r", at="threat", motion="shake")],
    [T("stack", "POWER", "power", anim="fly_r", x=0.6, y=0.3), T("stack", "TEMPLE", "temple", anim="fly_r", x=0.6, y=0.38), T("stack", "MONEY", "money", anim="fly_r", x=0.6, y=0.46)],
    [("click", "power"), ("click", "temple"), ("coin", "money")], "list", 8)
SHOT([bg("bg-temple-court-01"), fx("spotlight", 0.38, 0.95, 0.9), L("ch-caiaphas-01", x=0.38, fy=0.98, h=0.66, enter="slide_l", at="So"),
      L("pr-torch-01", "support", x=0.84, fy=0.82, h=0.3, enter="pop", at="high", motion="sway"), FG("ch-religious-leaders-01", 0.04, 1.42, 0.95)],
     [T("label", "CAIAPHAS", "Caiaphas", trait="the high priest", x=0.72, y=0.28, point=[0.44, 0.55], anim="fly_r", rot=4, exit={"type": "fade", "at_word": "loud"})],
     [("pop", "Caiaphas"), ("flame_whoosh", "high")], cam("push_in", 1.12, 0.45, 0.55), "CURSE", "VT-05", "medium", "explain", 7, grade="dark")
ADD([], [T("myth_bible", "", 0, items=["A tragic mistake", "A planned decision"], ref="John 11:50", item_words=["die"])], [("boom_low", "die"), ("stamp", "die")],
    "reveal", 8, notes="Myth vs Bible (N2) on the held Caiaphas painting.")
SHOT([bg("bg-builtin-grid")], [T("chapter_card", "Why", 0, number=1, tone="yellow")], [("page_turn", 0)], cam("push_in", 1.0), "PAPER", "VT-13", "card", "callback", 7)
SHOT([bg("bg-builtin-grid"), L(P + "shrug-01", x=0.22, fy=1.0, h=0.76, enter="slide_l", at="Not")],
     [T("keyword", "A MISTAKE", "mistake", x=0.62, y=0.4)], [("stamp", "mistake")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "contrast", 7)
ADD([L(P + "shrug-01", x=0.22, fy=1.0, h=0.76, enter="cut", poses=[{"asset": P + "point-01", "at_word": "decision"}])],
    [T("keyword", "A [DECISION]", "decision", anim="slam", x=0.62, y=0.4)], [("hit", "decision")], "reveal", 8)

# ============================== c02 THE TRIAL ==============================
SHOT([bg("bg-pilate-court-01"), fx("rays", 0.5), L("ch-religious-leaders-01", "mid", x=0.2, fy=0.97, h=0.5, enter="cut", motion="sway")],
     [T("chapter_title", "The Trial", 0, ref="WHY 2", y=0.16, anim="slam_big", exit={"type": "fade", "at_word": "themselves"})],
     [("boom_low", 0)], cam("pull_out", 1.15, 0.5, 0.6), "CURSE", "VT-03", "wide", "hook", 7, transition_in="dip_black", grade="dark")
ADD([L("pr-roman-cross-01", "hero", x=0.55, fy=0.95, h=0.56, enter="rise", at="Rome", motion="none"),
     L("pr-roman-sword-01", "support", x=0.84, fy=0.78, h=0.3, enter="drop", at="crucifixion", motion="none")],
    [T("keyword", "ONLY [ROME]", "Rome", y=0.14, x=0.6), UNDER("ROMAN EXECUTION", 0.84, 0.85, "crucifixion")], [("sword_ring", "Rome"), ("thud", "crucifixion")], "explain", 7)
SHOT([bg("bg-gethsemane-night-01"), fx("rain"), fx("lightning", at="arrested"), L("ch-jesus-praying-01", x=0.42, fy=0.96, h=0.52, enter="fade", at="night"),
      L("pr-torch-01", "support", x=0.84, fy=0.82, h=0.3, enter="slide_r", at="arrested", motion="sway"),
      L("pr-torch-01", "mid", x=0.68, fy=0.78, h=0.22, enter="slide_r", at="garden", motion="sway"),
      L("pr-prisoner-chains-01", "support", x=0.42, fy=0.98, h=0.12, enter="drop", at="Gethsemane", motion="shake")],
     [T("label", "GETHSEMANE", "Gethsemane", x=0.2, y=0.2, point=[0.4, 0.6], anim="fly_l", rot=-4)],
     [("thunder", "arrested"), ("flame_whoosh", "arrested"), ("crickets_night", 0)], cam("pan_rl", 1.12, 0.5, 0.6), "COSMOS", "VT-04", "wide", "explain", 8,
     transition_in="defocus", grade="night", notes="Thunderstorm arrest: rain + lightning, torches arriving, chains.")
ADD([], [T("map_inset", "", "brought", ref="Jerusalem", points=[["Gethsemane", 0.78, 0.35], ["Pilate", 0.3, 0.62]], item_words=["brought", "Pilate"], x=0.8, y=0.26)],
    [("whip", "brought")], "explain", 7)
SHOT([bg("bg-pilate-court-01"), fx("rays", 0.6), L("ch-pilate-01", x=0.64, fy=0.98, h=0.66, enter="slide_r", at="Pilate"), FG("ch-crowd-angry-01", 0.06, 1.4, 0.9)],
     [T("label", "PILATE", "Pilate", trait="Roman governor of Judea", x=0.3, y=0.3, point=[0.6, 0.58], anim="fly_l", rot=-4)],
     [("pop", "Pilate")], cam("push_in", 1.1, 0.55, 0.55), "DESERT", "VT-05", "medium", "definition", 6)
ADD([L("ch-jesus-teaching-01", "mid", x=0.3, fy=0.98, h=0.6, enter="slide_l", at="questioned", motion="walk_r")],
    [T("clock", "Friday · early morning", "questioned", to=7, r=0.1, x=0.86, y=0.2, **{"from": 5})], [("tick", "questioned"), ("stamp", "crime")], "reveal", 7)
SHOT([bg("bg-pilate-court-01"), fx("spotlight", 0.62, 0.95, 0.9), L("ch-pilate-01", x=0.62, fy=0.98, h=0.66, enter="cut")],
     [T("keyword", "TREASON", "treason", tone="red", anim="slam", y=0.14, x=0.3)], [("hit", "treason")], cam("push_in", 1.3, 0.55, 0.5), "CURSE", "VT-05", "close", "reveal", 8)
ADD([L("pr-gold-crown-01", "support", x=0.26, fy=0.66, h=0.2, enter="drop", at="king", motion="pulse")],
    [UNDER("'KING'", 0.26, 0.72, "king")], [("glass", "king")], "explain", 7)
SHOT([bg("bg-crowd-square-01"), fx("rays", 0.5), L("ch-religious-leaders-01", "mid", x=0.2, fy=0.97, h=0.5, enter="slide_l", at="leaders", motion="shake")],
     [T("keyword", "PRESSED [HARDER]", "pressed", y=0.14)], [("thud", "pressed")], cam("push_in", 1.08, 0.5, 0.6, amount=1.09), "CURSE", "VT-08", "wide", "emotion_peak", 8, grade="red")
ADD([L("ch-crowd-angry-01", "hero", x=0.6, fy=1.0, h=0.62, enter="rise", at="crowd", motion="shake"), FG("pr-torch-01", 0.92, 1.1, 0.7, 4)],
    [T("quote_badge", "Crucify him!", "Crucify", x=0.6, y=0.22, rot=-4), T("pov", "JERUSALEM · AD 33", 0, sub="You are in the crowd", y=0.88)], [("crowd_shout", "Crucify"), ("hit", "Crucify")], "emotion_peak", 10)
SHOT([bg("bg-pilate-court-01", clip=[0, 0.5], skew=0.05), bg("bg-crowd-square-01", clip=[0.5, 1.0], skew=0.05),
      L("pr-scales-01", "support", x=0.5, fy=0.42, h=0.24, enter="pop", at="choice", motion="sway"), fx("rays", 0.5), FG("ch-crowd-angry-01", 0.05, 1.4, 0.9)],
     [T("choice", "Who would YOU set free?", "choice", items=[{"asset": "ch-jesus-teaching-01", "label": "JESUS"}, {"asset": "ch-barabbas-01", "label": "BARABBAS"}])],
     [("ding", "choice")], cam("push_in", 1.0), "DESERT", "VT-14", "medium", "contrast", 7)
ADD([L("pr-prisoner-chains-01", "support", x=0.92, fy=0.99, h=0.1, enter="drop", at="prisoner", motion="shake")], [], [("whip", "Jesus"), ("whip", "Barabbas")], "contrast", 8)
SHOT([bg("bg-crowd-square-01"), fx("rays", 0.5), L("ch-crowd-angry-01", x=0.5, fy=1.0, h=0.6, enter="cut", motion="shake"),
      L("ch-barabbas-01", "mid", x=0.85, fy=0.96, h=0.46, enter="rise", at="Barabbas", motion="float")],
     [T("keyword", "BARABBAS", "Barabbas", tone="red", y=0.14, anim="slam")], [("crowd_shout", "chose")], cam("pan_lr", 1.12, 0.5, 0.6), "CURSE", "VT-08", "wide", "reveal", 9,
     lens={"at_word": "crowd", "dur_s": 1.8, "from": [0.25, 0.65], "to": [0.62, 0.6], "r": 0.16, "zoom": 1.9})
SHOT([bg("bg-pilate-court-01"), fx("ripples", 0.72, 0.86, 0.25, at="washed"), L("ch-pilate-01", x=0.36, fy=0.98, h=0.66, enter="cut"),
      L("pr-water-bowl-01", "support", x=0.72, fy=0.88, h=0.16, enter="pop", at="So", motion="idle_bob"), FG("ch-crowd-angry-01", 0.95, 1.4, 0.9)],
     [T("keyword", "WASHED [HIS HANDS]", "washed", y=0.14), UNDER("NOT MY PROBLEM?", 0.72, 0.93, "hands", size=None)], [("pop", "washed")],
     cam("push_in", 1.15, 0.45, 0.6), "DESERT", "VT-05", "medium", "explain", 7)
ADD([], [T("keyword", "INNOCENT", "innocent", y=0.14, sub="handed over to die")],
    [("boom_low", "die")], "consequence", 8, grade="dark")
SHOT([bg("bg-builtin-grid")], [T("chapter_card", "Why", 0, number=2, tone="blue")], [("page_turn", 0)], cam("push_in", 1.0), "PAPER", "VT-13", "card", "callback", 7)
SHOT([bg("bg-builtin-desk"), L(P + "count-01", x=0.2, fy=1.0, h=0.72, enter="slide_l", at="Fear")],
     [T("stack", "FEAR", "Fear", anim="fly_r", x=0.66, y=0.34), T("stack", "POLITICS", "politics", anim="fly_r", x=0.66, y=0.44), T("stack", "A CROWD", "crowd", anim="fly_r", x=0.66, y=0.54)],
     [("click", "Fear"), ("click", "politics"), ("crowd_shout", "crowd")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "list", 7)
SHOT([bg("bg-golgotha-dusk-01"), fx("clouds"), L("pr-crown-of-thorns-01", "support", x=0.2, fy=0.62, h=0.18, enter="drop", at="crown", motion="none"),
      L("pr-purple-robe-01", "support", x=0.82, fy=0.9, h=0.32, enter="slide_r", at="mocked", motion="sway")],
     [T("stack", "BEATEN", "beaten", anim="fly_l", x=0.2, y=0.74), T("stack", "MOCKED", "mocked", anim="fly_r", x=0.82, y=0.3)], [("thud", "beaten"), ("hit", "crown")],
     cam("push_in", 1.1, 0.5, 0.55), "CURSE", "VT-09", "medium", "emotion_peak", 9, grade="dark")
ADD([L("ch-jesus-cross-01", "hero", x=0.5, fy=0.99, h=0.82, enter="rise", at="nailed", motion="none"),
     L("pr-hammer-nails-01", "support", x=0.66, fy=0.6, h=0.12, enter="drop", at="nailed", motion="shake")],
    [T("keyword", "NAILED", "nailed", tone="red", y=0.12, x=0.5, anim="slam")], [("hammer_clang", "nailed"), ("boom_low", "Jerusalem")], "emotion_peak", 10)
SHOT([bg("bg-golgotha-dusk-01"), fx("clouds"), fx("lightning", at="darkness"), L("pr-dark-sun-01", "hero", x=0.5, fy=0.42, h=0.3, enter="fade", at="noon", motion="pulse"),
      L("pr-roman-cross-01", "mid", x=0.5, fy=0.92, h=0.4, enter="cut", motion="none")],
     [T("counter", "HOURS", "three", to=3, y=0.72)], [("thunder", "darkness"), ("tick", "three")],
     cam("pull_out", 1.15, 0.5, 0.45), "COSMOS", "VT-02", "wide", "reveal", 9, grade="night", transition_in="dip_black")

# ============================== c03 THE DEEPER WHY ==============================
SHOT([bg("bg-builtin-glory"), fx("rays", 0.5), L("pr-god-crown-symbol-01", x=0.5, fy=0.6, h=0.34, enter="rise", at="But", motion="pulse")],
     [T("chapter_title", "The Deeper Why", "deeper", ref="WHY 3", y=0.82, anim="slam_big")], [("choir_swell", "deeper")],
     cam("push_in", 1.0), "GLORY", "VT-03", "wide", "reveal", 8, transition_in="flash")
SHOT([bg("bg-golgotha-dusk-01"), fx("clouds"), fx("rays", 0.5), L("pr-old-scroll-01", "support", x=0.5, fy=0.5, h=0.2, enter="pop", at="Isaiah", motion="float")],
     [T("golden_thread", "About 700 years apart", "seven", ref="Isaiah 53:5", sub="He was pierced for our transgressions",
        items=["1 Peter 2:24"], trait="who his own self bore our sins in his body on the tree")],
     [("tick", "seven"), ("page_turn", "Isaiah")], cam("pan_rl", 1.08, 0.5, 0.5), "PAPER", "VT-15", "wide", "explain", 7, grade="sepia",
     notes="Golden thread (N1) held over two sentences: Isaiah's prophecy -> fulfilled at the cross.")
ADD([L("pr-old-scroll-01", "support", x=0.9, fy=0.95, h=0.12, enter="pop", at="pierced", motion="pulse")], [], [("boom_low", "pierced"), ("choir_swell", "crushed")], "scripture", 7)
SHOT([bg("bg-golgotha-dusk-01"), fx("rays", 0.5), L("ch-jesus-cross-01", x=0.5, fy=0.99, h=0.8, enter="cut", motion="none")],
     [T("equation", "His sins", "sins", shape="=", items=["0"], x=0.5, y=0.14)], [("click", "sins")], cam("push_in", 1.15, 0.5, 0.4), "GLORY", "VT-02", "medium", "definition", 7,
     grade="glow")
ADD([L("pr-heart-01", "support", x=0.92, fy=0.99, h=0.12, enter="pop", at="ours", motion="pulse")], [], [("heartbeat", "ours")], "reveal", 9)
SHOT([bg("bg-builtin-bible_page"), L("pr-gift-box-01", "support", x=0.88, fy=0.9, h=0.15, enter="pop", at="For", motion="pulse")],
     [T("verse_card", lines[len(scenes)][0], 0, plain=True, ref="Romans 6:23", highlight=["wages of sin is death", "free gift of God is eternal life"], anim="cut")],
     [("page_turn", 0), ("sparkle", "gift")], cam("push_in", 1.0), "PAPER", "VT-07", "card", "scripture", 7)
SHOT([bg("bg-builtin-night"), fx("stars"), L("pr-scales-01", "hero", x=0.5, fy=0.88, h=0.36, enter="drop", at="Every", motion="sway")],
     [T("keyword", "EVERY WRONG [HAS A COST]", "cost", size="small", y=0.14)], [("thud", "wrong"), ("coin", "cost")],
     cam("push_in", 1.0), "COSMOS", "VT-10", "medium", "consequence", 7)
ADD([], [T("big_word", "DEATH", "death", tone="red", anim="slam_big", y=0.42, behind=False)], [("boom_low", "death")], "consequence", 10)
SHOT([bg("bg-golgotha-dusk-01"), fx("clouds"), fx("rays", 0.5), L("pr-roman-cross-01", x=0.5, fy=0.88, h=0.55, enter="cut", motion="none"), FG("ch-crowd-followers-01", 0.06, 1.4, 0.9)],
     [T("keyword", "AN ACCIDENT", "accident", exit={"type": "strike", "at_word": "accident"}, strike_to="A RESCUE", y=0.2)], [("stamp", "accident")],
     cam("push_in", 1.15, 0.5, 0.5), "GLORY", "VT-02", "wide", "reveal", 8, grade="glow")
SHOT([bg("bg-builtin-bible_page"), L("pr-prisoner-chains-01", "support", x=0.88, fy=0.9, h=0.15, enter="pop", at="He", motion="shake")],
     [T("verse_card", lines[len(scenes)][0], 0, plain=True, ref="Mark 10:45", highlight=["ransom for many"], anim="cut")],
     [("page_turn", 0), ("ding", "ransom")], cam("push_in", 1.0), "PAPER", "VT-07", "card", "scripture", 7)
SHOT([bg("bg-builtin-grid"), L(P + "book-01", x=0.18, fy=1.0, h=0.72, enter="slide_l", at="A"),
      L("pr-prisoner-chains-01", "support", x=0.82, fy=0.82, h=0.16, enter="drop", at="free", motion="shake")],
     [T("word_study", "Ransom", "ransom", sub="A price paid to set someone free.", trait="freedom", item_words=["paid"], x=0.55, y=0.42),
      UNDER("SET FREE", 0.82, 0.88, "free")], [("page_turn", "ransom"), ("sparkle", "free")], cam("push_in", 1.0), "PAPER", "VT-11", "medium", "definition", 7)
SHOT([bg("bg-golgotha-dusk-01"), fx("clouds"), fx("lightning"), L("ch-jesus-cross-01", x=0.34, fy=0.99, h=0.8, enter="cut", motion="none"), FG("ch-crowd-followers-01", 0.95, 1.4, 0.9)],
     [T("morph", "FINISHED", "Greek", original="Τετέλεσται", sub="tetelestai", item_words=["word"], x=0.7, y=0.4)], [("wind_gust", "cry"), ("sparkle", "word")],
     cam("push_in", 1.1, 0.4, 0.45), "COSMOS", "VT-02", "medium", "reveal", 8, grade="dark")
ADD([], [T("caption_bar", "Tetelestai = paid in full", 0, case="mixed", tone="white", size="small")], [("typing", 0)], "definition", 8)
SHOT([bg("bg-builtin-glory"), fx("rays", 0.5), L("pr-god-crown-symbol-01", "mid", x=0.5, fy=0.4, h=0.18, enter="cut", motion="pulse")],
     [T("keyword", "IT IS [FINISHED]", "finished", anim="slam_big", y=0.55)], [("choir_swell", "finished")], cam("push_in", 1.0), "GLORY", "VT-12", "medium", "emotion_peak", 10)
ADD([L("pr-debt-paper-01", "support", x=0.8, fy=0.9, h=0.32, enter="drop", at="debt", motion="none", cross={"at_word": "paid"})],
    [UNDER("PAID", 0.8, 0.95, "paid", size="big", rot=-8)], [("stamp", "paid")], "reveal", 9)
SHOT([bg("bg-tomb-garden-01"), fx("clouds"), fx("dawn", at="Three"), L("pr-tomb-stone-01", "support", x=0.66, fy=0.94, h=0.36, enter="cut", motion="spin_away", at="tomb")],
     [T("date_stamp", "SUNDAY · DAWN", "Three", x=0.2, y=0.1)], [("stone_roll", "tomb")], cam("pan_lr", 1.12, 0.5, 0.55), "EDEN", "VT-02", "wide", "reveal", 8, transition_in="dip_black")
ADD([fx("rays", 0.5, at="alive"), L("ch-jesus-risen-01", "hero", x=0.42, fy=0.97, h=0.62, enter="ghost", at="alive", aura=True, motion="float")],
    [T("keyword", "ALIVE", "alive", y=0.14, anim="slam")], [("choir_swell", "alive")], "emotion_peak", 9)
ADD([L("ch-disciples-01", "mid", x=0.14, fy=0.98, h=0.42, enter="rise", at="fishermen", motion="sway")],
    [T("keyword", "FRIGHTENED", "frightened", y=0.14, exit={"type": "strike", "at_word": "fearless"}, strike_to="FEARLESS")], [("swoosh_up", "fearless")], "reveal", 8)
SHOT([bg("bg-modern-office-01"), fx("rays", 0.8), L(P + "point-01", x=0.72, fy=0.98, h=0.72, enter="slide_r", at="So"), L("ch-richard-arms-crossed-01", x=0.27, fy=0.98, h=0.7, enter="cut")],
     [T("caption_bar", "So, why was Jesus killed?", "why", edge="top", case="mixed", size="small")], [("whoosh_soft", 0)], cam("push_in", 1.0), "EDEN", "VT-06", "medium", "callback", 7,
     transition_in="defocus")
SHOT([bg("bg-builtin-grid")],
     [T("recap", "Three whys, one answer", 0, items=[{"asset": "ch-religious-leaders-01", "label": "POWER", "at_word": "Three"},
        {"asset": "ch-pilate-01", "label": "POLITICS", "at_word": "whys"}, {"asset": "pr-heart-01", "label": "LOVE", "at_word": "answer"}])],
     [("paper_snap", "whys"), ("ding", "answer")],
     cam("push_in", 1.0), "PAPER", "VT-10", "medium", "callback", 8)
SHOT([bg("bg-temple-court-01"), L("ch-religious-leaders-01", x=0.3, fy=0.98, h=0.62, enter="cut", motion="shake")],
     [T("keyword", "FOR [POWER]", "power", y=0.14, x=0.68)], [("coin", "power")], cam("push_in", 1.2, 0.4, 0.55), "CURSE", "VT-05", "medium", "callback", 7,
     notes="Callback montage (S9): quick on purpose.")
SHOT([bg("bg-pilate-court-01"), L("ch-pilate-01", x=0.66, fy=0.98, h=0.66, enter="cut")],
     [T("quote_badge", "For politics", "politics", x=0.32, y=0.2, rot=-3)], [("sword_ring", "politics")], cam("push_in", 1.2, 0.6, 0.55), "DESERT", "VT-05", "medium", "callback", 7)
SHOT([bg("bg-builtin-glory"), fx("burst", 0.5, 0.55, 0.8), L("pr-heart-01", "hero", x=0.5, fy=0.66, h=0.3, enter="pop", at=0, motion="pulse"),
      L("pr-god-crown-symbol-01", "support", x=0.5, fy=0.32, h=0.18, enter="fade", at="God", motion="pulse")],
     [T("keyword", "FOR [LOVE]", "love", y=0.84, anim="slam")], [("choir_swell", "love")], cam("push_in", 1.0), "GLORY", "VT-12", "card", "emotion_peak", 10)
SHOT([bg("bg-builtin-bible_page"), L("pr-heart-01", "support", x=0.88, fy=0.9, h=0.14, enter="pop", at="For", motion="pulse")],
     [T("verse_card", lines[len(scenes)][0], 0, plain=True, ref="John 3:16", highlight=["God so loved the world", "eternal life"], anim="cut")],
     [("page_turn", 0), ("sparkle", "loved")], cam("push_in", 1.0), "PAPER", "VT-07", "card", "scripture", 8)
SHOT([bg("bg-builtin-speedlines"), L(P + "point-01", x=0.5, fy=1.0, h=0.8, enter="rise", at="That")],
     [T("big_word", "YOU", "you", tone="orange", anim="slam_big", y=0.25, behind=False)], [("hit", "you")], cam("push_in", 1.0), "GLORY", "VT-12", "medium", "emotion_peak", 10)
ADD([L(P + "point-01", x=0.5, fy=1.0, h=0.8, enter="cut", poses=[{"asset": P + "think-01", "at_word": "Why"}])],
    [T("quote_badge", "Why was he killed?", "Why", x=0.5, y=0.22, rot=3)], [("hit", "Why")], "callback", 9)
ADD([fx("rays", 0.5, at="live"), L(P + "point-01", x=0.5, fy=1.0, h=0.8, enter="cut", poses=[{"asset": P + "wave-01", "at_word": "live"}])], [T("big_word", "LIVE", "live", tone="orange", anim="slam_big", y=0.25, behind=False), T("caption_bar", "So you could live", "So", case="mixed", tone="white")],
    [("choir_swell", "live")], "emotion_peak", 10)
SHOT([bg("bg-galilee-hill-01"), fx("clouds"), L(P + "explain-01", x=0.5, fy=0.98, h=0.7, enter="cut", motion="idle_bob"), FG("ch-crowd-followers-01", 0.08, 1.4, 0.9)],
     [T("caption_bar", "What will you do with him?", "question", case="mixed")], [("riser", "question")], cam("pull_out", 1.15, 0.5, 0.6), "EDEN", "VT-04", "medium",
     "question", 8)

assert len(scenes) == len(lines), (len(scenes), len(lines))
first = {}
for s in scenes: first.setdefault(s["chapter"], s["id"])
for c in SRC["chapters"]: assert not next(s for s in scenes if s["id"] == first[c["id"]]).get("cont")
seg = {c: [s["id"] for s in scenes if s["chapter"] == c] for c in first}
use = lambda a: [s["id"] for s in scenes if any(l["asset"] == a for l in s["layers"])]
plan = {"version": 1, "meta": dict(SRC["meta"]), "cast": SRC["cast"], "pronunciations": SRC["pronunciations"],
        "chapters": [dict(c, first_scene=first[c["id"]]) for c in SRC["chapters"]],
        "music_segments": [dict(m, first_scene=seg[ch][0], last_scene=seg[ch][-1]) for m, ch in zip(SRC["music_segments"], ["c00", "c01", "c02", "c03"])],
        "assets": SRC["assets"],
        "motifs": [{"id": "MOT-CROSS", "asset": "pr-roman-cross-01", "scenes": use("pr-roman-cross-01")},
                   {"id": "MOT-CROWN", "asset": "pr-god-crown-symbol-01", "scenes": use("pr-god-crown-symbol-01")},
                   {"id": "MOT-HEART", "asset": "pr-heart-01", "scenes": use("pr-heart-01")}],
        "scenes": scenes,
        "qc": {"warnings": [
            "v3: held shots (cont), 3–4 layers (fx/ambient + mid + hero + support + blurred fg), script-driven motion, labels under props.",
            "v3.1 (2026-12-04): keyword cut to <25 %; signature devices added: date_stamp x2, hidden_lamp, mascot, myth_bible, map_inset, clock, pov, choice, golden_thread, morph, storm->dawn, recap.",
            "Mix c00: clouds/stars/rays fx, slam_big, list build with labels under props + red slashes, word build, big word, sticky framework, quote badge, tracker.",
            "Mix c01: dip, slide-down, rays/spotlight, equation, word study, orbit, bars, stack, pointer tag, caption, card, strike.",
            "Mix c02: thunderstorm (rain + lightning) arrest, torches, chains, pointer tags, crowd shake, quote badge, slanted split, lens, ripples, counter, dark-sun storm.",
            "Mix c03: flash, ruler, verses, equation on the cross, storm-to-glory, word studies, PAID, stone rolls away, risen float, callback montage, YOU/WHY/LIVE slams."],
            "doubt_scenes": ["s064", "s047"], "cue_coverage": SRC["qc"].get("cue_coverage", {})}}
(HERE / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
print("sentences", len(scenes), "shots", sum(1 for s in scenes if not s.get("cont")))
