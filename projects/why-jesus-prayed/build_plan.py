"""Edit plan for "Why Did Jesus Pray to God If He Is God?" (11 min, argument). usage: python build_plan.py -> plan.json
Built from script.md (scenes_from_script.py: one scene per script line). A SHOT starts at scene index `k0` and holds
until the next SHOT (its other sentences become "cont" scenes on the same painting). Every layer / text / sfx names the
scene `k` it arrives in, so the word anchors are always words of that sentence.
Own structure: opening = pov_drop in Gethsemane (frame 0 = painting + POV text), a 4-clue tracker, engagement moments
about every 1.5–2 min (cross question, city/country, quiz, myth check, number vote, Amen, lamp, next-video vote)."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenes_from_script import scenes as parse_scenes, words_of
from assets_prayed import ASSETS, CAST

HERE = Path(__file__).resolve().parent
LINES = parse_scenes()
LINES[11]["speaker"] = "NARRATOR"  # the classmate's question, read by the narrator (not a Bible verse)
LINES[39]["pause"] = 0.7  # "The answer is B." — keeps the guess card up >= 5 s (layout.py)
SHOTS = []


# ---------------------------------------------------------------- helpers
def cam(move="push_in", z=1.0, x=0.5, y=0.5, amount=1.06):
    c = {"move": move, "amount": amount}
    if z != 1.0:
        c["frame"] = {"x": x, "y": y, "zoom": z}
    return c


def bg(a, **kw):
    return dict({"asset": a, "role": "bg", "k": None}, **kw)


def fx(kind, x=0.5, y=0.1, h=1.0, k=None, at=None, **kw):
    d = {"asset": f"fx-builtin-{kind}", "role": "fx", "x": x, "feet_y": y, "height": h, "k": k,
         "enter": {"type": "cut"} if at is None else {"type": "fade", "at_word": at}}
    return dict(d, **kw)


def L(a, role="hero", x=0.5, fy=0.97, h=0.6, k=None, at=None, enter="rise", motion="idle_bob", **kw):
    d = {"asset": a, "role": role, "x": x, "feet_y": fy, "height": h, "motion": motion, "k": k,
         "enter": {"type": "cut"} if enter == "cut" else {"type": enter, "at_word": at if at is not None else 1}}
    return dict(d, **kw)


def FG(a, x=0.92, fy=1.35, h=0.95, blur=9, k=None):
    return {"asset": a, "role": "fg", "x": x, "feet_y": fy, "height": h, "blur": blur, "motion": "drift", "enter": {"type": "cut"}, "k": k}


def T(style, text="", k=None, at=0, **kw):
    return dict({"style": style, "text": text, "at_word": at, "k": k}, **kw)


def UNDER(text, x, y, k, at, **kw):  # label under a prop
    return T("label", text, k, at, x=x, y=y, anim="pop", **kw)


def S(sid, k, at, **kw):
    return dict({"id": sid, "at_word": at, "k": k}, **kw)


def SHOT(k0, layers, texts=(), sfx=(), camera=None, world="EDEN", vt="VT-05", shot="medium", intent="explain", arousal=6, **kw):
    SHOTS.append(dict(k0=k0, layers=list(layers), texts=list(texts), sfx=list(sfx), camera=camera or cam(), world=world,
                      vt=vt, shot=shot, intent=intent, arousal=arousal, kw=kw))


P = "ch-presenter-"
J = "ch-jesus-"


def quote(k):  # the quoted words of a narration line, or the whole verse line
    t = LINES[k]["text"]
    m = re.search(r'"(.+)"', t)
    return (m.group(1) if m and LINES[k]["speaker"] != "VERSE" else t.strip('"')).strip()


def again(asset, x, h, k, poses=(), fy=1.0, **kw):  # same layer, later sentence: pose swaps on that sentence's words
    return L(asset, "hero", x, fy, h, k=k, enter="cut", poses=[{"asset": a if a.startswith(("ch-", "pr-")) else P + a + "-01", "at_word": w} for a, w in poses], **kw)


def pres(k, pose="explain", x=0.2, at=None, enter="slide_l", poses=(), h=0.74):
    return L(P + pose + "-01", "hero", x, 1.0, h, k=k, at=at, enter=enter, poses=[{"asset": P + a + "-01", "at_word": w} for a, w in poses])


GETH = [bg("bg-gethsemane-night-01"), fx("stars", 0.5, 0.12, 0.5)]

# ================================================================ c01 THE QUESTION (0:00–2:55)
# opening = pov_drop: the garden on frame 0, POV viewfinder text on word 0, wind + crickets, slow push
SHOT(0, GETH + [L("pr-mid-olive-grove-01", "mid", 0.78, 0.86, 0.55, enter="cut", motion="sway"), FG("pr-fg-olive-branch-01", 0.08, 1.2, 0.9, 7)],
     [T("pov", "GETHSEMANE · AD 33", 0, 0, sub="You are in the garden", y=0.5), T("label", "JERUSALEM", 0, "Jerusalem", x=0.6, y=0.36, size="small")],
     [S("crickets_night", 0, 0), S("wind_gust", 0, "garden")], cam("push_in", 1.0, amount=1.08), "COSMOS", "VT-02", "wide", "hook", 9,
     hud=False, notes="pov_drop opening: painting + POV text on frame 0; night ambience.")
SHOT(1, GETH + [L(J + "prostrate-01", "hero", 0.48, 0.92, 0.3, k=1, at="man", enter="fade", motion="pulse"), FG("pr-fg-rock-mounds-01", 0.5, 1.12, 0.3, 6)],
     [T("quiet", "LIKE DROPS OF BLOOD", 1, "drops", tone="white", y=0.2, x=0.45), T("label", "LUKE 22:44", 1, "sweat", x=0.16, y=0.84, size="small")],
     [S("heartbeat", 1, "troubled")], cam("push_in", 1.7, 0.5, 0.72, 1.06), "COSMOS", "VT-03", "close", "hook", 9,
     notes="Same painting, close crop on the man face down.")
SHOT(2, GETH + [L(J + "kneeling-prayer-01", "hero", 0.32, 0.98, 0.62, k=2, enter="cut", motion="idle_bob"),
                L("pr-cup-01", "support", 0.56, 0.5, 0.14, k=2, at="cup", enter="pop", motion="float", aura=True)],
     [T("verse_card", quote(2), 2, 0, ref="Mark 14:36", x=0.72, y=0.42, highlight=["Abba, Father", "remove this cup"])],
     [S("paper_snap", 2, 0), S("magic", 2, "cup")], cam("pan_lr", 1.25, 0.45, 0.6, 1.05), "COSMOS", "VT-07", "medium", "scripture", 8)
SHOT(3, [bg("bg-golgotha-dusk-01"), fx("clouds", 0.5, 0.1, 1.0, color="storm"), L("ch-jesus-cross-01", "hero", 0.5, 1.02, 0.86, enter="cut", motion="none")],
     [T("keyword", "2 BILLION [PEOPLE]", 3, "billion", x=0.24, y=0.2, size="small", anim="fly_l", rot=-4),
      T("big_word", "GOD?", 3, "God", tone="orange", anim="slam_big", y=0.72, x=0.5)],
     [S("whip", 3, 0), S("hit", 3, "God")], cam("push_in", 1.0, amount=1.1), "CURSE", "VT-04", "wide", "hook", 10, grade="dark",
     transition_in="flash", notes="Flash-forward to the cross on the claim (cold-open beat).")
SHOT(4, GETH + [L(J + "kneeling-prayer-01", "hero", 0.62, 0.98, 0.66, enter="cut")],
     [T("keyword", "WHO IS HE [TALKING TO?]", 4, "who", x=0.3, y=0.2, anim="slam"),
      T("mascot", "Hmm…", 4, "talking", emote="think", x=0.12, y=0.78)],
     [S("thud", 4, "who")], cam("pull_out", 1.5, 0.6, 0.55, 1.06), "COSMOS", "VT-05", "medium", "question", 9)
SHOT(5, [bg("bg-builtin-desk"), pres(5, "shrug", 0.2, "Jesus", poses=[("point", "phone")]),
         L("pr-phone-call-01", "support", 0.66, 0.7, 0.3, k=5, at="phone", enter="pop", motion="shake")],
     [UNDER("CALLING HIMSELF?", 0.66, 0.78, 5, "number")],
     [S("tick", 5, "calling")], cam("pan_rl", 1.0), "PAPER", "VT-10", "medium", "question", 8,
     notes="Presenter's first appearance; the phone gag makes the trap concrete.")
SHOT(6, [L(P + "wow-01", "hero", 0.82, 1.0, 0.7, k=6, at="question", enter="slide_up")],
     [T("keyword", "SHAKEN [BELIEVERS]", 6, "shaken", x=0.4, y=0.24, tone="red", size="small"),
      T("number", "#1", 6, "almost", x=0.4, y=0.5, sub="hardest question")],
     [S("whip", 6, "question"), S("thud", 6, "shaken")], cam("drift", 1.0), "PAPER", "VT-04", "medium", "question", 8, freeze_prev=True)
SHOT(7, [bg("bg-upper-room-01"), fx("spotlight", 0.62, 0.95, 0.9), L(J + "upper-room-prayer-01", "hero", 0.62, 0.97, 0.66, k=7, enter="rise", at="prayer", silhouette=True, fill_at="name"),
         L("pr-ancient-scroll-01", "support", 0.24, 0.72, 0.26, k=8, at="verse", enter="pop", motion="float")],
     [T("caption_bar", "ONE PRAYER HAS YOUR NAME IN IT", 7, "name", edge="top", tone="white"),
      UNDER("THE EXACT VERSE", 0.24, 0.8, 8, "verse")],
     [S("riser", 7, "name", pre_roll=True), S("sparkle", 8, "verse")], cam("push_in", 1.0, amount=1.07), "COSMOS", "VT-04", "medium", "hook", 9,
     notes="Open loop: a silhouette in the upper room fills in on 'name' — paid off in c05.")
SHOT(9, [bg("bg-canteen-01"), L("ch-daniel-standing-01", "hero", 0.3, 0.98, 0.7, k=9, at="Daniel", enter="slide_l"),
         L("ch-classmate-asking-01", "hero", 0.76, 0.98, 0.54, k=10, at="classmate", enter="slide_r"),
         FG("ch-fg-student-shoulder-01", 0.95, 1.3, 0.9, 7, k=10),
         again("ch-daniel-standing-01", 0.3, 0.7, 12, [("ch-daniel-frozen-01", "mouth")], fy=0.98)],
     [T("label", "DANIEL", 9, "Daniel", x=0.3, y=0.2, size="big", trait="19 · first-year student", anim="fly_l", rot=-4),
      T("date_stamp", "LAST WEEK · THE CANTEEN", 10, "week", x=0.16, y=0.1),
      T("bubble", quote(11), 11, 0, x=0.62, y=0.22, size="small"),
      T("emote", "…", 12, "nothing", x=0.3, y=0.2), T("sticker", "", 12, "opened", icons=["emoji:shocked"], x=0.46, y=0.34)],
     [S("pop", 10, "classmate"), S("crickets_night", 12, "nothing")], cam("pan_lr", 1.12, 0.5, 0.55), "EDEN", "VT-05", "medium", "hook", 7,
     notes="Daniel freezes; awkward-silence crickets as a light gag.")
SHOT(13, [bg("bg-library-study-01"), fx("rays", 0.85, 0.5, 0.9), FG("pr-fg-bookshelf-01", 0.06, 1.2, 1.1, 7), L("ch-richard-pointing-01", "hero", 0.7, 0.98, 0.72, enter="cut")],
     [T("bubble", LINES[13]["text"], 13, 0, x=0.34, y=0.24, size="small"),
      T("branch", "JESUS PRAYED…", 13, "Either", items=["TO HIMSELF?", "OR NOT GOD?"], item_words=["himself", "wasn't"], x=0.34, y=0.66)],
     [S("whoosh_soft", 13, 0), S("click", 13, "Pick")], cam("push_in", 1.3, 0.62, 0.5, 1.05), "EDEN", "VT-06", "medium", "question", 8)
SHOT(14, [bg("bg-library-study-01"), FG("pr-fg-bookshelf-01", 0.06, 1.2, 1.1, 7), L("ch-richard-arms-crossed-01", "hero", 0.72, 0.98, 0.72, enter="cut"),
          L("pr-trap-01", "support", 0.34, 0.86, 0.2, k=14, at="trap", enter="drop", motion="shake")],
     [T("label", "RICHARD", 14, "Richard", x=0.72, y=0.18, size="big", trait="lawyer · loves a clean trap", anim="fly_r", rot=4),
      T("ui", "Is Richard right? Comment YES or NO.", 15, "right", shape="alert", sub="YOUR VERDICT", x=0.5, y=0.85),
      T("stamp", "QUESTION PINNED", 16, "pinned", x=0.3, y=0.48, rot=-6, size="s")],
     [S("stamp", 14, "trap"), S("ding", 15, "right"), S("stamp", 16, "pinned")], cam("pan_rl", 1.12, 0.52, 0.5), "EDEN", "VT-06", "medium", "question", 8,
     notes="Engagement 1: cross question + pinned comment.")
SHOT(17, [bg("bg-builtin-desk"), pres(17, "explain", 0.18, "fair"), again(P + "explain-01", 0.18, 0.74, 18, [("think", "argued")])],
     [T("keyword", "NOT A [SILLY QUESTION]", 17, "silly", x=0.6, y=0.22, size="small"),
      T("ruler", "YEARS OF DEBATE", 18, "thousand", **{"from": 0, "to": 2000}, y=0.56, x=0.6),
      T("keyword", "SOME [WALKED AWAY]", 18, "walked", x=0.6, y=0.22, size="small", tone="red")],
     [S("page_turn", 18, "thousand")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "explain", 6)
SHOT(19, [bg("bg-canteen-01"), L("ch-daniel-frozen-01", "hero", 0.4, 0.98, 0.72, enter="cut"), FG("ch-fg-student-shoulder-01", 0.92, 1.3, 0.9, 7)],
     [T("bubble", LINES[19]["text"], 19, 0, x=0.7, y=0.22, size="small")],
     [S("boing", 19, "say")], cam("push_in", 1.5, 0.42, 0.45, 1.05), "EDEN", "VT-03", "close", "question", 7)
SHOT(20, [bg("bg-builtin-library"), pres(20, "shrug", 0.2, "slogan"), again(P + "shrug-01", 0.2, 0.74, 21, [("point", "dodge")]),
          again(P + "shrug-01", 0.2, 0.74, 22, [("count", "four")]), again(P + "shrug-01", 0.2, 0.74, 23, [("wow", "name")])],
     [T("keyword", "A SLOGAN", 20, "slogan", x=0.6, y=0.22, exit={"type": "strike", "at_word": "believe"}, strike_to="REAL ANSWERS"),
      T("stack", "NO HARD VERSE SKIPPED", 21, "dodge", x=0.6, y=0.42, anim="fly_r"),
      T("progress", "", 22, "four", items=["One God", "Emptied", "Before the World", "Your Name"], number=1, y=0.86),
      T("keyword", "CLUE 4: [YOUR NAME]", 23, "fourth", x=0.6, y=0.22, tone="gold")],
     [S("stamp", 20, "believe"), S("click", 22, "four"), S("sparkle", 23, "name")], cam("pull_out", 1.0), "PAPER", "VT-10", "medium", "explain", 7)
SHOT(24, [bg("bg-builtin-grid")],
     [T("world_card", "WHERE ARE YOU WATCHING FROM?", 24, "watching", sub="City + country, in the comments", shape="paper"),
      T("subscribe", "New here? Ask the hard questions with us.", 25, "read", y=0.86)],
     [S("glass", 24, "watching"), S("coin", 25, "amazing")], cam("drift", 1.0), "PAPER", "VT-10", "card", "engage", 6,
     notes="Engagement 2: city + country on a world card.")

# ================================================================ c02 CLUE 1 · ONE GOD, NOT ONE PERSON (2:55–5:30)
SHOT(26, [bg("bg-hills-predawn-01"), fx("stars", 0.5, 0.12, 0.5), FG("pr-fg-rock-mounds-01", 0.5, 1.12, 0.32, 6),
          L(J + "mountain-prayer-01", "hero", 0.7, 0.96, 0.6, k=27, at="rose", enter="rise")],
     [T("keyword", "NOT A [ONE-OFF]", 26, "one", x=0.36, y=0.2, size="small"),
      T("hidden_lamp", "", 27, 0, x=0.1, y=0.72, r=0.035),
      T("verse_card", quote(27), 27, 1, ref="Mark 1:35", x=0.3, y=0.42, highlight=["while it was still dark", "prayed there"]),
      T("verse_card", quote(28), 28, "continued", ref="Luke 6:12", x=0.3, y=0.42, highlight=["all night"]),
      T("number", "12", 28, "twelve", x=0.7, y=0.2, sub="chosen after one night"),
      T("equation", "PRAYER", 29, "oxygen", shape="=", items=["OXYGEN"], y=0.2, x=0.36)],
     [S("wind_gust", 26, 0), S("paper_snap", 27, 1), S("paper_snap", 28, "continued"), S("glass", 29, "oxygen")],
     cam("tilt_up", 1.12, 0.5, 0.55), "COSMOS", "VT-02", "wide", "explain", 6, transition_in="dissolve",
     notes="Pre-dawn hill: the habit of prayer; hidden lamp sits by the rocks (paid off at the end).")
SHOT(30, [L(P + "think-01", "hero", 0.82, 1.0, 0.7, k=30, at="Richard's", enter="slide_up")],
     [T("keyword", "BIGGER THAN [ONE NIGHT]", 30, "bigger", x=0.4, y=0.24, size="small")],
     [S("whip", 30, 0)], cam("drift", 1.0), "COSMOS", "VT-04", "medium", "explain", 6, freeze_prev=True,
     notes="Presenter interrupt over the frozen hill shot.")
SHOT(31, [bg("bg-builtin-glory"), fx("rays", 0.5, 0.45, 1.0), L("pr-god-crown-emblem-01", "hero", 0.5, 0.62, 0.36, k=31, at="God", enter="pop", motion="float", aura=True)],
     [T("chapter_title", "CLUE 1 · ONE GOD", 31, 0),
      T("stack", "NOT ONE PERSON", 31, "person", x=0.5, y=0.86),
      T("big_word", "ONE", 32, "one", tone="gold", anim="slam", y=0.78)],
     [S("whoosh_soft", 31, 0), S("magic", 31, "God"), S("hit", 32, "one")], cam("push_in", 1.0, amount=1.08), "GLORY", "VT-04", "medium", "reveal", 8,
     transition_in="dissolve")
SHOT(33, [bg("bg-builtin-bible_page"), L("ch-father-child-01", "support", 0.17, 0.98, 0.46, k=34, at="child", enter="rise")],
     [T("verse_card", quote(33), 33, 0, ref="Deuteronomy 6:4", x=0.6, y=0.4, highlight=["Yahweh is one"]),
      T("label", "THE SHEMA", 34, "line", x=0.17, y=0.42, rot=-4, anim="fly_l")],
     [S("page_turn", 33, 0), S("pop", 34, "child")], cam("pan_lr", 1.0), "PAPER", "VT-07", "medium", "scripture", 6)
SHOT(35, [bg("bg-hills-predawn-01"), fx("stars", 0.5, 0.12, 0.5)],
     [T("pause", "", 35, "pause"),
      T("caption_bar", "FATHER + SON + SPIRIT · SAME MOMENT?", 36, "Father", edge="top", tone="white"),
      T("numbered", "", 37, 0, items=["A · CREATION", "B · BAPTISM", "C · BURNING BUSH"], item_words=["creation", "baptism", "burning"], y=0.5),
      T("guess", "WHICH SCENE?", 38, 0, trait="B · THE BAPTISM"), T("sticker", "", 39, "B", icons=["emoji:check"], x=0.82, y=0.3)],
     [S("tick", 35, "pause"), S("click", 37, "creation"), S("click", 37, "baptism"), S("click", 37, "burning"), S("ding", 39, "B")],
     cam("drift", 1.0), "COSMOS", "VT-10", "card", "engage", 7, grade="night",
     notes="Engagement 3: quiz pause. The guess countdown runs during 'lock in your answer'; the answer stamps as 'B' is spoken.")
SHOT(40, [bg("bg-jordan-river-01"), fx("ripples", 0.5, 0.86, 0.4), FG("pr-fg-reeds-01", 0.07, 1.15, 0.9, 6),
          L(J + "baptism-01", "hero", 0.5, 0.98, 0.62, k=40, at="comes", enter="rise", motion="float"),
          L("pr-dove-01", "support", 0.5, 0.3, 0.16, k=40, at="descends", enter="drop", motion="float", aura=True),
          fx("rays", 0.5, 0.0, 1.0, k=41, at="heaven")],
     [T("label", "MATTHEW 3:16", 40, "river", x=0.16, y=0.84, size="small"),
      T("bubble", quote(41), 41, "says", x=0.26, y=0.24),
      UNDER("SON", 0.5, 0.92, 42, "Son"), UNDER("SPIRIT", 0.66, 0.3, 42, "Spirit"), UNDER("FATHER", 0.3, 0.12, 42, "Father")],
     [S("swoosh_up", 40, "comes"), S("magic", 40, "dove"), S("choir_swell", 41, "voice"), S("pop", 42, "Son"), S("pop", 42, "Spirit"), S("pop", 42, "Father")],
     cam("tilt_up", 1.1, 0.5, 0.6), "EDEN", "VT-02", "wide", "reveal", 8, notes="The answer in one held painting: water, dove, voice.")
SHOT(43, [bg("bg-builtin-glory"), fx("rays", 0.5, 0.45, 1.0)],
     [T("shape", "ONE GOD", 43, "three", number=3, items=["FATHER", "SON", "SPIRIT"], r=0.22),
      T("quiet", "THE TRINITY", 44, "Trinity", y=0.88, tone="dark")],
     [S("sparkle", 43, "three"), S("glass", 44, "Trinity")], cam("pull_out", 1.0), "GLORY", "VT-10", "medium", "definition", 7)
SHOT(45, [bg("bg-canteen-01"), L("ch-classmate-quiet-01", "mid", 0.8, 0.98, 0.46, k=45, at="people", enter="fade")],
     [T("sticker", "", 45, "gods", icons=["emoji:thinking"], x=0.8, y=0.32),
      T("myth_bible", "", 46, 0, items=["Christians worship three gods", "Yahweh is one"], ref="Deuteronomy 6:4", sub="PEOPLE SAY", item_words=["below"]), T("label", "DEUTERONOMY 6:4", 47, "Bible", x=0.16, y=0.9, size="small")],
     [S("boing", 45, "gods"), S("stamp", 46, "below"), S("ding", 47, "no")], cam("push_in", 1.0, amount=1.04), "EDEN", "VT-10", "medium", "engage", 7,
     notes="Engagement 4: myth check — the red X lands on 'below', the truth on 'The Bible says no'.")
SHOT(48, [bg("bg-builtin-desk"), pres(48, "think", 0.18, "mistake"), again(P + "think-01", 0.18, 0.74, 50, [("shrug", "puppet")]),
          again(P + "think-01", 0.18, 0.74, 51, [("point", "never")]),
          L("pr-three-masks-01", "support", 0.62, 0.72, 0.32, k=49, at="masks", enter="pop", motion="sway")],
     [T("quote_badge", "One person, three masks?", 49, "masks", x=0.62, y=0.2),
      T("mascot", "A puppet show?", 50, "puppet", emote="scared", x=0.88, y=0.78),
      T("stamp", "NEVER", 51, "never", x=0.62, y=0.48, rot=-8)],
     [S("boing", 49, "masks"), S("whip", 50, "puppet"), S("stamp", 51, "never")], cam("pan_lr", 1.0), "PAPER", "VT-10", "medium", "warning", 7)
SHOT(52, [bg("bg-builtin-library"), L("pr-greek-scroll-01", "support", 0.2, 0.84, 0.36, k=52, at="beginning", enter="rise", motion="float")],
     [T("verse_card", quote(52), 52, 0, ref="John 1:1", x=0.64, y=0.4, highlight=["with God", "was God"]),
      T("stack", "WITH GOD · WAS GOD", 53, "With", x=0.64, y=0.82, build=True)],
     [S("page_turn", 52, 0), S("click", 53, "With")], cam("push_in", 1.0), "PAPER", "VT-07", "medium", "scripture", 7)
SHOT(54, [bg("bg-builtin-library"), pres(54, "explain", 0.18, "Greek"), again(P + "explain-01", 0.18, 0.74, 56, [("count", "Same")])],
     [T("morph", "FACE TO FACE", 54, "Greek", original="πρὸς τὸν θεόν", sub="pros ton theon", item_words=["face"], x=0.62),
      T("stack", "WAS GOD + WITH GOD", 55, "Word", x=0.62, y=0.86, build=True),
      T("split", "", 56, 0, items=["SAME GOD", "REAL RELATIONSHIP"], item_words=["Same", "Real"])],
     [S("magic", 54, "face"), S("whip", 56, "Same"), S("whip", 56, "Real")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "definition", 8)
SHOT(57, [bg("bg-library-study-01"), FG("pr-fg-bookshelf-01", 0.06, 1.2, 1.1, 7), L("ch-richard-arms-crossed-01", "hero", 0.74, 0.98, 0.72, enter="cut",
                                                                                        ),
          L("pr-trap-01", "support", 0.34, 0.86, 0.22, k=57, at="trap", enter="pop", motion="shake", cross={"at_word": "breaks"}),
          again("ch-richard-arms-crossed-01", 0.74, 0.72, 59, [("ch-richard-pointing-01", "harder")], fy=0.98)],
     [T("word_swap", "TALKING TO HIMSELF", 58, "himself", strike_to="TALKING TO THE FATHER", item_words=["Father"], y=0.2, x=0.38),
      T("emote", "?", 59, "question", x=0.74, y=0.16)],
     [S("hammer_clang", 57, "breaks"), S("stamp", 58, "Father"), S("riser", 59, "question", pre_roll=True)], cam("pan_rl", 1.12, 0.55, 0.5), "EDEN", "VT-06", "medium", "reveal", 8,
     notes="The trap gets its first red slash.")

# ================================================================ c03 CLUE 2 · HE EMPTIED HIMSELF (5:30–7:30)
SHOT(60, [bg("bg-library-study-01"), fx("rays", 0.85, 0.5, 0.9), FG("pr-fg-bookshelf-01", 0.06, 1.2, 1.1, 7), L("ch-richard-pointing-01", "hero", 0.7, 0.98, 0.72, enter="cut")],
     [T("chapter_title", "CLUE 2 · HE EMPTIED HIMSELF", 60, 0),
      T("bubble", LINES[60]["text"], 60, "God", x=0.34, y=0.3, size="small")],
     [S("whoosh_soft", 60, 0)], cam("push_in", 1.25, 0.62, 0.5, 1.05), "EDEN", "VT-06", "medium", "question", 8, transition_in="dissolve")
SHOT(61, [bg("bg-upper-room-01"), L("pr-gold-crown-01", "support", 0.22, 0.6, 0.18, k=62, at="form", enter="pop", motion="float", aura=True),
          L("pr-gold-crown-01", "support", 0.22, 0.6, 0.18, k=63, enter="cut", motion="float", aura=True, exit={"at_word": "emptied"}),
          L("pr-towel-basin-01", "support", 0.22, 0.86, 0.26, k=63, at="servant", enter="drop", motion="none"),
          L(P + "book-01", "hero", 0.2, 1.0, 0.7, k=61, at="Paul", enter="slide_l", exit={"at_word": "sentence"})],
     [T("progress", "", 61, "Paul", items=["One God", "Emptied", "Before the World", "Your Name"], number=2, y=0.88),
      T("verse_card", quote(62), 62, 0, ref="Philippians 2:6", x=0.64, y=0.4, highlight=["equality with God"]),
      T("verse_card", quote(63), 63, 0, ref="Philippians 2:7", x=0.64, y=0.4, highlight=["emptied himself", "form of a servant"]),
      T("morph", "EMPTIED", 64, 0, original="ἐκένωσεν", sub="ekenosen", item_words=["ekenosen"], x=0.62)],
     [S("paper_snap", 62, 0), S("sparkle", 62, "form"), S("whoosh_soft", 63, "emptied"), S("thud", 63, "servant"), S("magic", 64, "ekenosen")],
     cam("push_in", 1.0, amount=1.06), "COSMOS", "VT-07", "medium", "scripture", 7,
     notes="Crown leaves on 'emptied', basin + towel arrive on 'servant' (upper-room footwashing echo).")
SHOT(65, [bg("bg-builtin-grid"), pres(65, "shrug", 0.18, "many"), again(P + "shrug-01", 0.18, 0.74, 66, [("point", "look")]),
          L("pr-hourglass-01", "support", 0.88, 0.86, 0.22, k=65, at="thirty", enter="pop", motion="spin")],
     [T("quote_badge", "He stopped being God for 30 years", 65, "stopped", x=0.6, y=0.3),
      T("keyword", "WHILE [ON EARTH]", 66, "earth", x=0.6, y=0.3, size="small"),
      T("verse_card", quote(67), 67, 0, ref="John 8:58", x=0.6, y=0.4, highlight=["I AM"]),
      T("big_word", "I AM", 67, "AM", tone="gold", y=0.8, x=0.62, anim="slam")],
     [S("boing", 65, "stopped"), S("paper_snap", 67, 0), S("boom_low", 67, "AM")], cam("pan_lr", 1.0), "PAPER", "VT-07", "medium", "contrast", 8)
SHOT(68, [bg("bg-builtin-desk"), pres(68, "count", 0.18, "empty", poses=[("explain", "adding")]),
          L("pr-towel-basin-01", "support", 0.88, 0.88, 0.2, k=68, at="servant", enter="drop", motion="none")],
     [T("equation", "EMPTIED", 68, "losing", shape="≠", items=["LOST GOD"], y=0.24, x=0.6),
      T("stack", "BODY · MIND · WEAKNESS", 69, "body", x=0.6, y=0.6, build=True)],
     [S("stamp", 68, "losing"), S("click", 69, "body"), S("click", 69, "mind"), S("click", 69, "weakness")], cam("push_in", 1.0), "PAPER", "VT-10", "medium", "explain", 7)
SHOT(70, [bg("bg-galilee-storm-01"), fx("rain", 0.5, 0.5, 1.0), fx("lightning", 0.5, 0.2, 1.0),
          L("pr-mid-fishing-boat-01", "mid", 0.56, 0.9, 0.36, k=70, at="boat", enter="rise", motion="boat_storm"),
          L(J + "asleep-01", "hero", 0.64, 0.75, 0.09, k=70, at="boat", enter="fade", motion="boat_storm")],
     [T("checklist", "", 70, 0, items=["HUNGRY", "TIRED", "ASLEEP IN A STORM"], item_words=["hungry", "tired", "asleep"], x=0.2, y=0.32),
      T("label", "MARK 4:38", 70, "storm", x=0.84, y=0.86, size="small"),
      T("keyword", "SO HE [PRAYED]", 71, "prayed", y=0.18, x=0.56)],
     [S("thunder", 70, "storm"), S("stamp", 70, "hungry"), S("stamp", 70, "tired"), S("sparkle", 71, "prayed")], cam("pan_rl", 1.0), "COSMOS", "VT-02", "wide", "explain", 7,
     grade="night", notes="Living storm scene: boat bobbing, rain, lightning.")
SHOT(72, GETH + [L(J + "kneeling-prayer-01", "hero", 0.36, 0.98, 0.66, enter="cut"), FG("pr-fg-olive-branch-01", 0.95, 1.2, 0.9, 7)],
     [T("verse_card", "prayers and petitions with strong crying and tears", 72, "prayers", ref="Hebrews 5:7", x=0.7, y=0.4, highlight=["strong crying and tears"]),
     ],
     [S("heartbeat", 72, "crying")], cam("push_in", 1.45, 0.42, 0.6, 1.05), "COSMOS", "VT-03", "close", "emotion_peak", 8)
SHOT(73, [L(P + "think-01", "hero", 0.82, 1.0, 0.7, k=73, at="Strong", enter="slide_up")],
     [T("quiet", "THAT'S NOT ACTING", 73, "acting", tone="white", y=0.3, x=0.4)],
     [S("thud", 73, "acting")], cam("drift", 1.0), "COSMOS", "VT-04", "medium", "emotion_peak", 8, freeze_prev=True)
SHOT(74, [bg("bg-library-study-01"), fx("rays", 0.85, 0.5, 0.9), FG("pr-fg-bookshelf-01", 0.06, 1.2, 1.1, 7), L("ch-richard-reading-01", "hero", 0.72, 0.98, 0.72, enter="cut")],
     [T("bubble", LINES[74]["text"], 74, 0, x=0.34, y=0.24, size="small"),
      T("verse_card", quote(75), 75, "here's", ref="John 14:28", x=0.32, y=0.42, highlight=["greater"])],
     [S("whoosh_soft", 74, 0), S("paper_snap", 75, "here's")], cam("drift", 1.2, 0.55, 0.5, 1.05), "EDEN", "VT-06", "medium", "contrast", 8)
SHOT(76, [bg("bg-army-camp-01"), L("pr-army-banner-01", "mid", 0.1, 0.9, 0.5, enter="cut", motion="sway"),
          L("ch-king-throne-01", "mid", 0.8, 0.94, 0.5, k=76, at="king's", enter="fade"),
          L("ch-prince-soldier-01", "hero", 0.46, 0.98, 0.64, k=76, at="soldier", enter="slide_l"),
          L("pr-gold-crown-01", "support", 0.46, 0.28, 0.12, k=78, at="royal", enter="pop", motion="float", aura=True),
          FG("pr-fg-rock-mounds-01", 0.5, 1.12, 0.3, 6)],
     [T("numbered", "", 77, 0, items=["ORDERS", "SALUTES", "REPORTS"], item_words=["orders", "salutes", "reports"], x=0.66, y=0.4),
      T("label", "NO LESS ROYAL", 78, "royal", x=0.42, y=0.16, rot=-4, anim="fly_l"),
      T("bars", "", 79, "equal", items=["ROLE · FOR A SEASON", "WHO HE IS · FOREVER"], values=[0.55, 1.0], x=0.66, y=0.5)],
     [S("sword_ring", 76, "soldier"), S("click", 77, "orders"), S("click", 77, "salutes"), S("click", 77, "reports"), S("sparkle", 78, "royal")],
     cam("pan_lr", 1.1, 0.5, 0.55), "DESERT", "VT-05", "medium", "explain", 7, notes="The king's-son analogy in one held shot.")
SHOT(80, GETH + [FG("pr-fg-olive-branch-01", 0.95, 1.2, 0.9, 7)],
     [T("choice", "WHICH SIDE ARE YOU ON?", 80, "side",
        items=[{"asset": J + "kneeling-prayer-01", "label": "1 · WEAKER THAN GOD"}, {"asset": "pr-god-hands-01", "label": "2 · GOD CAME DOWN"}]),
      T("sticker", "", 81, "Type", icons=["emoji:thinking"], x=0.88, y=0.22),
      T("ui", "Type 1 or 2 in the comments. Keep your number!", 82, "number", shape="alert", sub="YOUR VOTE", x=0.5, y=0.86)],
     [S("ding", 80, "side"), S("tick", 81, "Type"), S("coin", 82, "number")], cam("push_in", 1.0, amount=1.04), "COSMOS", "VT-10", "card", "engage", 7,
     notes="Engagement 5: number vote.")

# ================================================================ c04 CLUE 3 · BEFORE THE WORLD EXISTED (7:30–9:00)
SHOT(83, [bg("bg-upper-room-01"), fx("spotlight", 0.62, 0.95, 0.9), L("ch-disciples-listening-01", "mid", 0.2, 0.97, 0.42, k=83, at="Listen", enter="fade"),
          L(J + "upper-room-prayer-01", "hero", 0.62, 0.97, 0.66, k=83, at="Jesus", enter="rise")],
     [T("date_stamp", "THURSDAY · NIGHT", 83, "night", x=0.16, y=0.1),
      T("progress", "", 83, "three", items=["One God", "Emptied", "Before the World", "Your Name"], number=3, y=0.88),
      T("verse_card", quote(84), 84, 0, ref="John 17:5", x=0.3, y=0.42, highlight=["before the world existed"])],
     [S("typing", 83, "night"), S("paper_snap", 84, 0)], cam("push_in", 1.12, 0.5, 0.55, 1.06), "COSMOS", "VT-07", "medium", "scripture", 8, transition_in="dissolve")
SHOT(85, [bg("bg-builtin-night"), fx("stars", 0.5, 0.3, 1.0), fx("portal", 0.5, 0.45, 0.7),
          L("pr-hourglass-01", "support", 0.72, 0.72, 0.28, k=86, at="clock", enter="pop", motion="spin")],
     [T("keyword", "BEFORE THE WORLD [EXISTED]", 85, "Before", y=0.24, tone="gold"),
      T("mascot", "Whoa.", 86, "already", emote="wow", x=0.12, y=0.78),
      T("quote_badge", "He's asking to go home.", 87, "home", x=0.42, y=0.62)],
     [S("riser", 85, "existed", pre_roll=True), S("tick", 86, "clock"), S("sparkle", 86, "already"), S("choir_swell", 87, "home")],
     cam("pull_out", 1.0, amount=1.08), "COSMOS", "VT-02", "wide", "reveal", 9)
SHOT(88, [bg("bg-hills-predawn-01"), L(J + "mountain-prayer-01", "hero", 0.66, 0.96, 0.6, k=88, at="prayer", enter="rise"), FG("pr-fg-rock-mounds-01", 0.5, 1.12, 0.3, 6)],
     [T("keyword", "NOT A [NEW HABIT]", 88, "habit", x=0.3, y=0.2, size="small"),
      T("caption_bar", "ETERNAL FRIENDSHIP · HUMAN SKIN", 89, "friendship", edge="top", tone="white", size="small")],
     [S("whoosh_soft", 88, "habit"), S("glass", 89, "skin")], cam("pan_rl", 1.1, 0.5, 0.55), "COSMOS", "VT-02", "wide", "explain", 6)
SHOT(90, [bg("bg-builtin-glory"), fx("rays", 0.5, 0.45, 1.0), L("ch-father-child-01", "hero", 0.24, 1.0, 0.66, k=90, at="family", enter="rise")],
     [T("keyword", "FAMILY [LANGUAGE]", 90, "family", x=0.62, y=0.2, size="small"),
      T("morph", "FATHER", 91, "Abba", original="אַבָּא", sub="Abba · Aramaic", item_words=["child"], x=0.64)],
     [S("pop", 90, "family"), S("magic", 91, "child")], cam("push_in", 1.0), "GLORY", "VT-10", "medium", "definition", 8)
SHOT(92, [bg("bg-bethany-tomb-01"), L("ch-mourners-crowd-01", "mid", 0.14, 0.97, 0.46, k=92, at="out", enter="fade"),
          L(J + "looking-up-01", "hero", 0.38, 0.98, 0.64, k=93, at="Lazarus", enter="slide_l"), FG("pr-fg-crowd-heads-01", 0.4, 1.1, 0.3, 6)],
     [T("keyword", "OUT LOUD, [ON PURPOSE]", 92, "loud", x=0.62, y=0.2, size="small"),
      T("label", "BETHANY", 93, "tomb", x=0.62, y=0.12, size="small"),
      T("verse_card", quote(94), 94, 0, ref="John 11:41", x=0.68, y=0.42, highlight=["you listened to me"]),
      T("verse_card", quote(95), 95, 0, ref="John 11:42", x=0.68, y=0.42, highlight=["that they may believe"])],
     [S("wind_gust", 93, "tomb"), S("paper_snap", 94, 0), S("paper_snap", 95, 0)], cam("pan_lr", 1.1, 0.48, 0.55), "DESERT", "VT-07", "medium", "scripture", 8)
SHOT(96, [bg("bg-bethany-tomb-01"), fx("rays", 0.82, 0.45, 0.8, k=96, at="walked"),
          L("ch-lazarus-grave-clothes-01", "hero", 0.8, 0.96, 0.56, k=96, at="walked", enter="fade", motion="walk_l"),
          L(J + "looking-up-01", "hero", 0.3, 0.98, 0.64, enter="cut")],
     [T("count_tiles", "DAYS IN THE TOMB", 96, "four", to=4, x=0.5, y=0.2),
     ],
     [S("stone_roll", 96, "shouted"), S("boom_low", 96, "walked")],
     cam("push_in", 1.4, 0.7, 0.55, 1.06), "DESERT", "VT-04", "medium", "reveal", 9, notes="Lazarus walks out; crop on the tomb door.")
SHOT(97, [L(P + "explain-01", "hero", 0.82, 1.0, 0.7, k=97, at="prayed", enter="slide_up")],
     [T("keyword", "PRAYER, THEN [POWER]", 97, "showed", y=0.3, x=0.4)],
     [S("whoosh_soft", 97, "showed")], cam("drift", 1.0), "DESERT", "VT-04", "medium", "explain", 8, freeze_prev=True)
SHOT(98, [bg("bg-canteen-01"), fx("rays", 0.2, 0.5, 0.9), L("ch-daniel-explaining-01", "hero", 0.34, 0.98, 0.72, enter="cut"), FG("ch-fg-student-shoulder-01", 0.94, 1.3, 0.9, 7)],
     [T("bubble", LINES[98]["text"], 98, 0, x=0.68, y=0.22, size="small")],
     [S("ding", 98, "proof")], cam("push_in", 1.3, 0.4, 0.5, 1.05), "EDEN", "VT-05", "medium", "callback", 7)
SHOT(99, [L(P + "point-01", "hero", 0.82, 1.0, 0.7, k=99, at="Exactly", enter="slide_up")],
     [T("keyword", "BACK TO [THE GARDEN]", 99, "garden", x=0.4, y=0.24, size="small")],
     [S("whip", 99, "garden")], cam("drift", 1.0), "EDEN", "VT-04", "medium", "callback", 7, freeze_prev=True)

# ================================================================ c05 CLUE 4 · THE PRAYER WITH YOUR NAME IN IT (9:00–10:15)
SHOT(100, GETH + [L("pr-mid-olive-grove-01", "mid", 0.86, 0.86, 0.55, enter="cut", motion="sway"),
                  L("ch-disciples-sleeping-01", "mid", 0.14, 0.97, 0.3, k=100, at="prays", enter="fade"),
                  L(J + "kneeling-prayer-01", "hero", 0.4, 0.98, 0.62, k=100, at="Jesus", enter="rise"),
                  L("pr-cup-01", "support", 0.58, 0.46, 0.12, k=101, at="cup", enter="pop", motion="float", aura=True),
                  FG("pr-fg-olive-branch-01", 0.95, 1.2, 0.9, 7)],
     [T("progress", "", 100, "Gethsemane", items=["One God", "Emptied", "Before the World", "Your Name"], number=4, y=0.88),
      T("label", "3 TIMES · MATTHEW 26:44", 100, "three", x=0.16, y=0.14, size="small"),
      T("verse_card", quote(101), 101, 0, ref="Matthew 26:39", x=0.74, y=0.42, highlight=["not what I desire, but what you desire"])],
     [S("crickets_night", 100, 0), S("paper_snap", 101, 0), S("magic", 101, "cup")], cam("push_in", 1.12, 0.48, 0.55, 1.06), "COSMOS", "VT-07", "medium", "scripture", 8,
     transition_in="dissolve")
SHOT(102, [bg("bg-gethsemane-night-01", clip=[0, 0.5], skew=0.05), bg("bg-golgotha-dusk-01", clip=[0.5, 1.0], skew=0.05),
           L(J + "kneeling-prayer-01", "hero", 0.25, 0.98, 0.6, enter="cut"),
           L("pr-roman-cross-01", "support", 0.76, 0.98, 0.7, k=103, at="cross", enter="rise", motion="none")],
     [T("label", "HUMAN WILL", 102, "wills", x=0.25, y=0.16, rot=-4, anim="fly_l"),
      T("label", "THE FATHER'S WILL", 104, "Father", x=0.76, y=0.16, rot=4, anim="fly_r"),
      T("keyword", "THE SON [CHOOSING US]", 105, "choosing", x=0.5, y=0.86, tone="gold")],
     [S("heartbeat", 102, "wills"), S("thud", 103, "cross"), S("swoosh_up", 104, "bends"), S("choir_swell", 105, "choosing")],
     cam("push_in", 1.0), "COSMOS", "VT-14", "medium", "contrast", 9,
     connectors=[], notes="Split: the garden | the cross; the human will greys on 'shrinks', bends to the Father.")
SHOT(106, [bg("bg-golgotha-dusk-01"), fx("clouds", 0.5, 0.1, 1.0, color="storm"), L("ch-jesus-cross-01", "hero", 0.5, 1.02, 0.86, enter="cut", motion="none"),
           L("ch-roman-soldiers-01", "mid", 0.86, 0.97, 0.44, k=107, at="men", enter="slide_r"), FG("pr-fg-crowd-heads-01", 0.3, 1.1, 0.3, 6)],
     [T("date_stamp", "FRIDAY · JERUSALEM", 106, "Hours", x=0.16, y=0.1),
      T("quote_badge", quote(107), 107, "Father", x=0.5, y=0.84),
      T("label", "LUKE 23:34", 107, "forgive", x=0.16, y=0.24, size="small")],
     [S("hammer_clang", 107, "nailed"), S("crowd_shout", 106, "cross")], cam("pull_out", 1.25, 0.5, 0.45, 1.05), "CURSE", "VT-04", "wide", "emotion_peak", 9)
SHOT(108, [bg("bg-golgotha-dusk-01"), fx("clouds", 0.5, 0.1, 1.0, color="storm"), fx("rain", 0.5, 0.5, 1.0), fx("lightning", 0.5, 0.2, 1.0),
           L("ch-jesus-cross-01", "hero", 0.62, 1.02, 0.86, enter="cut", motion="none")],
     [T("clock", "THE NINTH HOUR", 108, "ninth", **{"from": 12, "to": 15}, x=0.2, y=0.3),
      T("verse_card", quote(109), 109, 0, ref="Mark 15:34", x=0.26, y=0.42, highlight=["why have you forsaken me"])],
     [S("thunder", 108, "darkness"), S("heartbeat", 109, "forsaken")], cam("push_in", 1.3, 0.6, 0.4, 1.04), "CURSE", "VT-07", "close", "emotion_peak", 10,
     grade="dark", notes="Storm kit: rain + lightning + thunder at the darkest moment.")
SHOT(110, [bg("bg-golgotha-dusk-01"), fx("clouds", 0.5, 0.1, 1.0, color="storm")],
     [T("golden_thread", "1,000 YEARS EARLIER", 110, "Psalm", ref="PSALM 22:1", sub="My God, my God, why have you forsaken me?",
        items=["MARK 15:34"], trait="the cry from the cross", item_words=["thousand"])],
     [S("page_turn", 110, "Psalm"), S("magic", 110, "thousand")], cam("drift", 1.0), "CURSE", "VT-10", "card", "reveal", 9, grade="dark")
SHOT(111, [bg("bg-golgotha-dusk-01"), fx("clouds", 0.5, 0.1, 1.0, color="storm"),
           L("ch-soldiers-dice-01", "hero", 0.5, 0.98, 0.42, k=111, at="soldiers", enter="rise"),
           L("pr-dice-01", "support", 0.72, 0.66, 0.08, k=111, at="dice", enter="pop", motion="spin"),
           L("pr-ancient-scroll-01", "support", 0.18, 0.72, 0.26, k=111, at="psalm", enter="pop", motion="float")],
     [T("label", "PSALM 22:16-18", 111, "psalm", x=0.18, y=0.4, size="small"),
      T("keyword", "PIERCED [HANDS AND FEET]", 111, "pierced", x=0.55, y=0.2, tone="red", size="small"),
     ],
     [S("coin", 111, "dice")], cam("pan_lr", 1.3, 0.5, 0.62, 1.05), "CURSE", "VT-05", "medium", "explain", 8, grade="dark")
SHOT(112, [L(P + "book-01", "hero", 0.82, 1.0, 0.7, k=112, at="darkness", enter="slide_up")],
     [T("quiet", "HE PRAYS THE SCRIPTURES", 112, "Scriptures", tone="white", y=0.3, x=0.4)],
     [S("page_turn", 112, "Scriptures")], cam("drift", 1.0), "CURSE", "VT-04", "medium", "explain", 8, freeze_prev=True)
SHOT(113, [bg("bg-golgotha-dusk-01"), fx("dawn", 0.5, 0.5, 1.0), fx("rays", 0.5, 0.2, 1.0),
           L("ch-jesus-cross-01", "hero", 0.66, 1.02, 0.86, enter="cut", motion="none"),
           L("pr-god-hands-01", "support", 0.88, 0.62, 0.24, k=113, at="hands", enter="drop", motion="float", aura=True)],
     [T("verse_card", quote(113), 113, "Father", ref="Luke 23:46", x=0.27, y=0.42, highlight=["into your hands"]),
      T("keyword", "FATHER … [FATHER]", 114, "beginning", tone="gold", y=0.86, x=0.3)],
     [S("choir_swell", 113, "hands"), S("glass", 114, "end")], cam("pull_out", 1.2, 0.6, 0.5, 1.05), "GLORY", "VT-07", "medium", "emotion_peak", 9,
     transition_in="dip_black", notes="Dark beat (dip to black) → dawn: storm kit resolves.")
SHOT(115, [bg("bg-upper-room-01"), fx("spotlight", 0.6, 0.95, 0.9), L("ch-disciples-listening-01", "mid", 0.2, 0.97, 0.42, enter="cut"),
           L(J + "upper-room-prayer-01", "hero", 0.6, 0.97, 0.66, enter="cut", aura=True)],
     [T("keyword", "THE PRAYER [I PROMISED]", 115, "prayer", x=0.32, y=0.2, tone="gold"),
      T("ruler", "AD · TODAY", 116, "two", **{"from": 33, "to": 2026}, y=0.86, x=0.5),
      T("verse_card", quote(117), 117, 0, ref="John 17:20", x=0.3, y=0.42, highlight=["those also who will believe in me"]),
      T("big_word", "YOU", 118, "you", tone="gold", y=0.6, x=0.3, anim="slam_big")],
     [S("choir_swell", 115, "promised"), S("whoosh_soft", 116, "looks"), S("paper_snap", 117, 0), S("hit", 118, "you")],
     cam("push_in", 1.1, 0.5, 0.55, 1.07), "COSMOS", "VT-07", "medium", "reveal", 10, notes="Payoff of the open loop.")
SHOT(119, [L(P + "wow-01", "hero", 0.82, 1.0, 0.7, k=119, at="stopped", enter="slide_up")],
     [T("quiet", "HE HASN'T STOPPED", 119, "stopped", tone="white", y=0.3, x=0.4)],
     [S("sparkle", 119, "stopped")], cam("drift", 1.0), "COSMOS", "VT-04", "medium", "emotion_peak", 9, freeze_prev=True)
SHOT(120, [bg("bg-builtin-glory"), fx("rays", 0.5, 0.45, 1.0),
           L(J + "upper-room-prayer-01", "hero", 0.66, 0.98, 0.64, k=120, at="lives", enter="rise", aura=True),
           L("pr-god-crown-emblem-01", "support", 0.66, 0.22, 0.16, k=121, at="Father", enter="pop", motion="float", aura=True)],
     [T("verse_card", quote(120), 120, 0, ref="Hebrews 7:25", x=0.3, y=0.45, highlight=["make intercession"]),
      T("date_stamp", "RIGHT NOW", 121, "Right", x=0.16, y=0.1)],
     [S("paper_snap", 120, 0), S("typing", 121, "Right")], cam("pull_out", 1.0), "GLORY", "VT-07", "medium", "emotion_peak", 9)
SHOT(122, [bg("bg-hills-predawn-01"), fx("dawn", 0.5, 0.5, 1.0), fx("rays", 0.5, 0.3, 1.0), FG("pr-fg-rock-mounds-01", 0.5, 1.12, 0.3, 6)],
     [T("big_word", "AMEN", 122, "Amen", tone="gold", y=0.42, anim="slam"),
      T("ui", "If this hit you, type AMEN.", 122, "type", shape="alert", sub="AMEN MOMENT", x=0.5, y=0.84)],
     [S("choir_swell", 122, "hit"), S("ding", 122, "Amen")], cam("push_in", 1.0, amount=1.05), "GLORY", "VT-02", "wide", "engage", 9,
     pause_after=1.2, notes="Engagement 6: Amen moment at sunrise.")

# ================================================================ c06 NOT A TRAP, A WINDOW (10:15–11:00)
SHOT(123, [bg("bg-canteen-01"), fx("rays", 0.2, 0.5, 0.9), L("ch-classmate-asking-01", "hero", 0.78, 0.98, 0.54, enter="cut"),
           again("ch-classmate-asking-01", 0.78, 0.54, 125, [("ch-classmate-quiet-01", "quiet")], fy=0.98),
           L("ch-daniel-explaining-01", "hero", 0.3, 0.98, 0.72, k=123, at="Daniel", enter="slide_l"),
           again("ch-daniel-explaining-01", 0.3, 0.72, 126, [("ch-daniel-phone-01", "show")], fy=0.98)],
     [T("bubble", LINES[124]["text"], 124, 0, x=0.62, y=0.2, size="small"),
      T("emote", "…", 125, "quiet", x=0.78, y=0.3),
      T("bubble", LINES[126]["text"], 126, 0, x=0.62, y=0.2, size="small")],
     [S("whoosh_soft", 123, 0), S("ding", 124, "Father"), S("boing", 125, "quiet")], cam("pan_lr", 1.1, 0.5, 0.55), "EDEN", "VT-05", "medium", "callback", 7,
     transition_in="dissolve", notes="Ring close: the canteen again, roles reversed.")
SHOT(127, [bg("bg-library-study-01")],
     [T("recap", "WHAT WE FOUND", 127, "found", items=[{"asset": "pr-dove-01", "label": "FACE TO FACE"},
                                                      {"asset": "pr-towel-basin-01", "label": "TRULY HUMAN"},
                                                      {"asset": "pr-ancient-scroll-01", "label": "A PRAYER FOR YOU"}])]
     + [T("label", f"{i + 1} · {lab}", 128 + i, w, x=0.5, y=0.93, anim="pop") for i, (w, lab) in enumerate([("One", "FACE TO FACE"), ("Two", "TRULY HUMAN"), ("Three", "A PRAYER FOR YOU")])],
     [S("whoosh_soft", 127, "found"), S("click", 128, "One"), S("click", 129, "Two"), S("click", 130, "Three")],
     cam("drift", 1.0), "EDEN", "VT-10", "card", "callback", 7)
SHOT(131, [bg("bg-library-study-01"), FG("pr-fg-bookshelf-01", 0.06, 1.2, 1.1, 7), L("ch-richard-conceding-01", "hero", 0.74, 0.98, 0.72, enter="cut"),
           L("pr-trap-01", "support", 0.34, 0.84, 0.26, k=132, at=5, enter="pop", motion="shake", flip_to={"asset": "pr-window-light-01", "at_word": 14}),
           fx("rays", 0.34, 0.5, 0.8, k=133, at="see")],
     [T("bubble", LINES[131]["text"], 131, 0, x=0.42, y=0.24, size="small"),
      T("quiet", "BRING YOU HOME", 133, "home", tone="white", y=0.16, x=0.4)],
     [S("click", 131, "window"), S("magic", 132, 14), S("choir_swell", 133, "home")], cam("push_in", 1.12, 0.55, 0.5, 1.06), "EDEN", "VT-06", "medium", "resolution", 8,
     notes="The trap motif flips into an open window.")
SHOT(134, [bg("bg-upper-room-01"), pres(134, "wave", 0.2, "thing", poses=[("point", "spot")])],
     [T("mascot", "Here I am!", 134, "lamp", emote="happy", x=0.88, y=0.5),
      T("ui", "Where did you spot the lamp? Tell us the minute.", 134, "spot", shape="alert", sub="LAMP HUNT", x=0.5, y=0.85)],
     [S("sparkle", 134, "lamp"), S("ding", 134, "spot")], cam("pan_lr", 1.0), "COSMOS", "VT-05", "medium", "engage", 7,
     notes="Engagement 7: hidden lamp question.")
SHOT(135, [bg("bg-hills-predawn-01"), fx("dawn", 0.5, 0.5, 1.0)],
     [T("choice", "WHAT SHOULD WE ANSWER NEXT?", 135, "next",
        items=[{"asset": "ch-adversary-red-01", "label": "1 · WHY CREATE LUCIFER?"}, {"asset": "pr-god-crown-emblem-01", "label": "2 · WHY IS JESUS GOD?"}]),
      T("ui", "Comment 1 or 2 and pick the next video.", 136, "Comment", shape="alert", sub="NEXT VIDEO", x=0.5, y=0.86)],
     [S("ding", 135, "next"), S("coin", 136, "number")], cam("pull_out", 1.0, amount=1.04), "GLORY", "VT-10", "card", "engage", 7, hud=False,
     notes="Engagement 8: next-video vote; held 5 s at the end.")


# ================================================================ assemble
def _scene_items(items, k, k0):
    out = []
    for it in items:
        kk = it.get("k")
        if kk == k or (kk is None and k == k0):
            out.append({a: b for a, b in it.items() if a != "k"})
    return out


def build():
    starts = [sh["k0"] for sh in SHOTS]
    assert starts == sorted(starts) and starts[0] == 0, "shots must be in order"
    scenes = []
    for i, sh in enumerate(SHOTS):
        k1 = starts[i + 1] if i + 1 < len(SHOTS) else len(LINES)
        for it in sh["layers"] + sh["texts"] + sh["sfx"]:
            kk = it.get("k")
            assert kk is None or sh["k0"] <= kk < k1, f"shot {sh['k0']}: item for scene {kk} is outside this shot ({sh['k0']}-{k1 - 1})"
        for k in range(sh["k0"], k1):
            ln = LINES[k]
            sc = {"id": f"s{k + 1:03d}", "speaker": ln["speaker"], "text": ln["text"], "chapter": ln["chapter"],
                  "intent": sh["intent"], "arousal": sh["arousal"], "world": sh["world"], "visual_type": sh["vt"], "shot": sh["shot"],
                  "camera": sh["camera"], "layers": _scene_items(sh["layers"], k, sh["k0"]), "text_blocks": _scene_items(sh["texts"], k, sh["k0"]),
                  "sfx": _scene_items(sh["sfx"], k, sh["k0"]), "transition_in": "cut", "cues": ln["cues"]}
            if ln["pause"]:
                sc["pause_after"] = ln["pause"]
            if k != sh["k0"]:
                sc["cont"] = True
            kw = dict(sh["kw"])
            if "grade" in kw:
                sc["grade"] = kw.pop("grade")
            if k == sh["k0"]:
                sc.update(kw)
            elif "pause_after" in kw and k == k1 - 1:
                sc["pause_after"] = kw["pause_after"]
            scenes.append(sc)
    scenes[-1]["pause_after"] = 5.0
    return scenes


CHAPTERS = [("c01", "The Question", "pr-cup-01"), ("c02", "Clue 1 · One God", "pr-dove-01"),
            ("c03", "Clue 2 · He Emptied Himself", "pr-towel-basin-01"), ("c04", "Clue 3 · Before the World", "pr-hourglass-01"),
            ("c05", "Clue 4 · Your Name", "pr-ancient-scroll-01"), ("c06", "Not a Trap, a Window", "pr-window-light-01")]
MUSIC = [("s001", "s026", "mystery"), ("s027", "s060", "warm"), ("s061", "s083", "tension"), ("s084", "s100", "mystery"),
         ("s101", "s115", "somber"), ("s116", "s123", "hopeful"), ("s124", "s137", "warm")]
PRON = [("Gethsemane", "geth-SEM-uh-nee"), ("Abba", "AH-bah"), ("Yahweh", "YAH-weh"), ("pros ton theon", "PROSS ton theh-ON"),
        ("ekenosen", "eh-KEN-oh-sen")]

if __name__ == "__main__":
    scenes = build()
    used = set()
    for s in scenes:
        for L_ in s["layers"]:
            used.add(L_["asset"])
            for p in L_.get("poses", []):
                used.add(p["asset"])
            if L_.get("flip_to"):
                used.add(L_["flip_to"]["asset"])
        for t in s["text_blocks"]:
            used.update(t.get("pics", []))
            for it in t.get("items", []) if isinstance(t.get("items"), list) else []:
                if isinstance(it, dict) and it.get("asset"):
                    used.add(it["asset"])
    used = {a for a in used if not a.startswith(("bg-builtin-", "fx-builtin-"))}
    missing = sorted(a for a in used if a not in ASSETS)
    assert not missing, f"assets without a prompt: {missing}"
    unused = sorted(a for a in ASSETS if a not in used)
    if unused:
        print("note: assets never used:", unused)
    order = {"ch": 0, "pr": 1, "bg": 2}
    assets = [dict({"id": a}, **ASSETS[a]) for a in sorted(used, key=lambda a: (ASSETS[a].get("reused", False), order[ASSETS[a]["kind"]], a))]
    first, by_ch = {}, {}
    for s in scenes:
        first.setdefault(s["chapter"], s)
        by_ch.setdefault(s["chapter"], []).append(s["id"])
    use = lambda a: [s["id"] for s in scenes if any(L_["asset"] == a for L_ in s["layers"])]
    plan = {
        "version": 1,
        "meta": {"title": "Why Did Jesus Pray to God If He Is God?", "format": "argument", "duration_target_min": 11, "fps": 30,
                 "resolution": [1920, 1080], "language": "en", "translation": "WEB", "opening": "pov_drop",
                 "pinned_comment": "Was Jesus praying to Himself? Explain your view."},
        "cast": CAST,
        "pronunciations": [{"from": a, "to": b} for a, b in PRON],
        "chapters": [{"id": c, "title": t, "number": i + 1, "first_scene": first[c]["id"], "icon": ic} for i, (c, t, ic) in enumerate(CHAPTERS)],
        "music_segments": [{"id": f"m{i + 1:02d}", "first_scene": a, "last_scene": b, "mood": m, "gain_db": -21} for i, (a, b, m) in enumerate(MUSIC)],
        "assets": assets,
        "motifs": [{"id": "MOT-CUP", "asset": "pr-cup-01", "scenes": use("pr-cup-01")},
                   {"id": "MOT-TRAP", "asset": "pr-trap-01", "scenes": use("pr-trap-01")},
                   {"id": "MOT-UPPER-ROOM-PRAYER", "asset": J + "upper-room-prayer-01", "scenes": use(J + "upper-room-prayer-01")},
                   {"id": "MOT-KNEELING", "asset": J + "kneeling-prayer-01", "scenes": use(J + "kneeling-prayer-01")}],
        "scenes": scenes,
        "qc": {"warnings": [
            "Own structure: Gethsemane POV (pov_drop) -> Daniel's canteen question + Richard's trap -> 4 clues -> the John 17:20 payoff -> canteen ring close. No device order or lines copied.",
            "Engagement (all 9): open loop s008, cross question + pinned s015-s017, city/country world card s025, quiz pause s036-s040, myth check s046-s048, number vote s081-s083, Amen s123, hidden lamp s135, next-video vote s136-s137; pinned text in meta.pinned_comment.",
            "Signature (11 kinds): pov, date_stamp x4, mascot x4, hidden_lamp, guess, myth_bible, morph x3, choice x2, clock, golden_thread, recap.",
            "Mix c01: POV viewfinder, close crop + quiet line, verse card with cup, flash-forward big_word, phone gag with label under prop, silhouette fill, caption bar, canteen labels + date stamp, bubbles, UI alert + stamp, ruler, strike word swap, progress tracker, world card, subscribe.",
            "Mix c02: dissolve to pre-dawn hill, hidden lamp, equation, presenter freeze, chapter card, glory crown + big word, Shema label, pause sign + numbered quiz + guess, baptism tilt with labels under figures + edge bubble, meaning-shape triangle, myth vs Bible, three masks + stamp, John 1:1 stack build, morph, split panels, word swap + trap slash.",
            "Mix c03: chapter title, crown exits / basin enters on the words, morph, quote badge + I AM big word, equation ≠, stack build, living storm boat + checklist, Hebrews close crop, Richard's verse, king's-son analogy (numbered, label, bars), choice vote.",
            "Mix c04: date stamp, cosmos pull-out + hourglass + mascot, caption bar, Abba morph on glory, Lazarus tomb with crowd + verse cards, count tiles, presenter freeze.",
            "Mix c05: progress 4, split garden|cross with tint, cross + quote badge, storm kit + clock, golden thread Psalm 22 -> Mark 15:34, soldiers + dice, dip_black -> dawn with God's hands, timeline AD 33 -> today, John 17:20 + YOU, glory + RIGHT NOW stamp, Amen alert.",
            "Mix c06: canteen roles reversed, recap cards, trap card flips to a window, lamp question with the lamp mascot, next-video choice.",
            "Script facts marked [[VERIFY]] (modalism name, pros ton theon, ekenosen, Abba) stay off screen except the Greek/Aramaic words in the morphs (standard lexicon forms).",
            "Morph originals use Greek and Hebrew-script letters (אַבָּא is right-to-left): check them in the preview still."],
            "doubt_scenes": ["s036", "s103"],
            "cue_coverage": {"script": sum(len(s["cues"]) for s in scenes), "planned": sum(len(s["sfx"]) + len(s["text_blocks"]) for s in scenes)}},
    }
    (HERE / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    print("scenes", len(scenes), "shots", len(SHOTS), "assets", len(assets), "new", sum(1 for a in assets if not a.get("reused")))
