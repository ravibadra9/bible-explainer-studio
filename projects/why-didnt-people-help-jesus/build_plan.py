"""1-minute explainer plan: Why Didn't People Help Jesus During the Crucifixion?
Follows docs/STYLE_PROMPT_EXAMPLES.md (editorial monochrome ink characters/props,
lineless atmospheric BGs, 2.5D mid & blurred fg dirty-frame layers) and all Gate A/B rules.
usage: python build_plan.py -> plan.json"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Locked style blocks (from docs/STYLE_PROMPT_EXAMPLES.md)
ST_CH = (
    "Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) "
    "with thick outer contour and finer inner line weight, pure white base fill (#FFFFFF) with clean warm taupe-grey "
    "two-tone cel shading (#D6CECC) in fabric folds and shadows, semi-realistic adult proportions, minimalist sculpted "
    "face with expressive brow ridge, horizontal slit eyelids, clean inked nose bridge and beard/jaw contour "
    "(no cartoon pupils or oversized eyeballs), crisp layered clothing drapery, high-contrast monochrome cut-out look."
)
ST_PR_A = (
    "Editorial 2D graphic-novel explainer prop illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) "
    "with thick outer contour and crisp inner detail lines, pure white base fill (#FFFFFF) with clean warm taupe-grey "
    "two-tone cel shading (#D6CECC), sharp angular shadow planes, high-contrast monochrome cut-out look."
)
ST_PR_B = (
    "Editorial 2D graphic-novel explainer hero prop illustration, bold dark charcoal-sepia vector-ink outlines (#231F20), "
    "rich muted natural colour (aged tan wood, warm ochre parchment, brushed bronze/silver) with sharp two-tone cel "
    "shading and vertical plank or material linework, crisp specular highlights, high-contrast cut-out look."
)
ST_BG = (
    "Atmospheric 2D painterly explainer background, soft gouache and watercolour brushwork, muted warm or moody "
    "cinematic palette, strong aerial depth haze in the distance, NO black ink outlines on background objects so "
    "foreground inked characters pop cleanly, eye-level camera, open uncluttered lower-third ground space. "
    "No people, no animals, no text, no letters, no watermark. 16:9 wide."
)
ST_FG = (
    "Dark muted desaturated foreground framing cutout, soft charcoal-grey and deep shadow tones with subtle thick dark "
    "contour, clean silhouette separation, intended to sit blurred in front of a bright scene for 2.5D parallax depth."
)
SCR_GREEN = (
    "Isolated single subject, centred, full subject visible with a clean margin from left, top and right edges, on a "
    "perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no "
    "ground, no floor, no gradient, no other objects, even lighting. No text."
)
SCR_MAG = (
    "Isolated single subject, centred, full subject visible with a clean margin from left, top and right edges, on a "
    "perfectly flat solid pure magenta background (#FF00FF, chroma-key screen), no shadow on the background, no ground, "
    "no floor, no gradient, no other objects, even lighting. No text."
)

def asset_bg(aid, desc, floor_y=0.88):
    return {"id": aid, "kind": "bg", "cutout": False, "floor_y": floor_y, "batch": 1, "prompt": f"{desc} {ST_BG}"}

def asset_ch(aid, desc, facing="right", rh=1.0, screen="green"):
    scr = SCR_MAG if screen == "magenta" else SCR_GREEN
    return {"id": aid, "kind": "ch", "cutout": True, "screen": screen, "facing": facing, "real_height": rh, "batch": 1,
            "prompt": f"{desc} {ST_CH} {scr}"}

def asset_pr(aid, desc, rh=0.5, tier="A", screen="green"):
    st = ST_PR_B if tier == "B" else ST_FG if tier == "FG" else ST_PR_A
    scr = SCR_MAG if screen == "magenta" else SCR_GREEN
    return {"id": aid, "kind": "pr", "cutout": True, "screen": screen, "facing": "front", "real_height": rh, "batch": 1,
            "prompt": f"{desc} {st} {scr}"}

assets = [
    # Characters (monochrome editorial ink)
    asset_ch("ch-roman-soldiers-01",
             "Full-body 2D character group cutout: a tight rank of five ancient Roman soldiers standing shoulder-to-shoulder, "
             "wearing crested Roman helmets, segmented chest armour, belted tunics, holding tall curved shields in front and "
             "upright spears behind them, minimalist shadowed brow and slit eyes under helmet rims, serious jawlines, all "
             "facing three-quarters left in unified formation.", facing="left", rh=1.0),
    asset_ch("ch-disciples-fleeing-01",
             "Full-body 2D character group cutout: four ancient Galilean disciples in simple knee-length wool tunics and "
             "head cloths rushing away in panic toward the left, glancing nervously back over their shoulders, sculpted "
             "worried brows, slit eyes and windswept cloak folds, body turned three-quarters left in running motion.",
             facing="left", rh=0.98),
    asset_ch("ch-richard-reading-01",
             "Full-body 2D character cutout: Richard, a stocky sceptical modern commentator in his forties, round jowly face, "
             "rectangular eyeglasses, short fedora hat, heavy furrowed brow, squinting eyes and downturned sceptical mouth, "
             "open short-sleeve collared jacket over a plain T-shirt, relaxed trousers and shoes, standing with one hand "
             "holding an open thick book and the other raised in a questioning gesture, body turned three-quarters left.",
             facing="left", rh=1.0),
    asset_ch("ch-jesus-cross-01",
             "Full-body 2D character cutout: Jesus, a lean man of about thirty with shoulder-length wavy hair and neatly "
             "trimmed beard, wearing only a plain draped cloth wrapped around the waist, hanging with arms outstretched on a "
             "tall rough wooden Roman cross, head bowed calmly with minimalist closed eyes and peaceful brow, whole cross "
             "from top to bottom visible, respectful, no blood, no wounds, facing front.", facing="front", rh=1.35),
    # Foreground framing cutout (dirty frame)
    asset_pr("pr-fg-crowd-heads-01",
             "Foreground framing cutout: a wide horizontal row of eight ancient onlookers seen strictly from behind "
             "(heads, head-cloths and upper shoulders only, cropped cleanly across the lower chest line), tightly packed "
             "side-by-side looking forward into a scene, rendered in dark muted charcoal-grey and soft shadow tones with "
             "minimal inner detail so it frames the bottom edge cleanly when blurred.", rh=0.45, tier="FG"),
    # Props (Tier A monochrome + Tier B tactile + Midground + Foreground dirty frame)
    asset_pr("pr-roman-cross-01",
             "Single 2D prop cutout: a tall heavy wooden Roman cross standing upright, rough hewn timber beams with subtle "
             "wood-grain plank lines and iron spike heads at the crossbar ends, solemn and stark.", rh=1.35, tier="B"),
    asset_pr("pr-pilate-scroll-01",
             "Single 2D prop cutout: a heavy official Roman parchment decree scroll half-unrolled between carved handles "
             "with a cracked wax seal dangling from a cord, faint ruling lines only with zero readable letters.", rh=0.45, tier="A"),
    asset_pr("pr-wooden-beam-01",
             "Single 2D prop cutout: a long heavy rough-hewn wooden crossbeam (patibulum) angled diagonally with wood-grain "
             "lines and carved mortise notch in the centre.", rh=0.65, tier="B"),
    asset_pr("pr-crown-thorns-01",
             "Single 2D prop cutout: a tightly woven crown of sharp twisted dry thorns seen at a dramatic three-quarter angle, "
             "interlocking woody branches and sharp pointed thorns casting crisp taupe-grey cel shadows, no blood.", rh=0.30, tier="A"),
    asset_pr("pr-god-crown-emblem-01",
             "Single 2D symbolic emblem cutout: a bold minimalist five-pointed royal crown emblem representing God's grace "
             "and authority, symmetrical front view, solemn and luminous.", rh=0.48, tier="A"),
    asset_pr("pr-mid-city-wall-01",
             "Midground 2D architectural set-piece cutout: an ancient Judean stone city wall and arched gate segment in warm "
             "muted sand-stone tones with soft painted texture and light sketchy edge lines (lighter contour than foreground "
             "inked characters so it sits naturally behind).", rh=1.45, tier="B"),
    asset_pr("pr-mid-olive-grove-01",
             "Midground 2D landscape cutout: two gnarled ancient olive trees with silvery-green leafy canopies and twisted "
             "grey-brown trunks standing close together, soft painted gouache style without heavy black outlines so inked "
             "characters pop in front.", rh=1.30, tier="B", screen="magenta"),
    asset_pr("pr-fg-rock-mounds-01",
             "Foreground framing landscape cutout: low dark olive-ochre rounded desert rock mounds and boulders arranged "
             "along the bottom edge with a slight dip in the middle, soft lineless painted gouache tones and muted shadows.",
             rh=0.40, tier="FG"),
    asset_pr("pr-fg-olive-branch-01",
             "Foreground framing foliage cutout: a sweeping dark muted olive tree branch with layered silvery-green and deep "
             "forest-green leaves extending from the left side across the corner, soft painterly edges without sharp ink lines.",
             rh=0.85, tier="FG", screen="magenta"),
    asset_pr("pr-fg-bookshelf-01",
             "Foreground framing interior cutout: the vertical edge of a tall scholar's wooden bookshelf stacked with books "
             "seen close-up along the side, soft muted charcoal-taupe tones with subtle contour intended to sit blurred on "
             "the far left edge for depth.", rh=1.20, tier="FG"),
    # Backgrounds (lineless atmospheric)
    asset_bg("bg-golgotha-dusk-01",
             "Wide painted landscape of a bare rocky hill outside ancient Jerusalem at late afternoon: muted dusty ochre "
             "and slate-purple storm clouds gathering over hazy distant hills, flat rocky ground across the lower third."),
    asset_bg("bg-gethsemane-night-01",
             "Wide painted landscape of an ancient olive garden hillside at deep blue moonlit night: dark hazy terraces "
             "and soft glowing city lights far in the distance, uncluttered dark earth floor across the lower third."),
    asset_bg("bg-pilate-court-01",
             "Wide painted courtyard of a Roman stone governor's palace in morning light: soft hazy sandstone columns and "
             "stepped dais in the background, open paved stone floor across the lower third."),
    asset_bg("bg-library-study-01",
             "Wide painted interior of a warm scholar's study and library: soft-painted oak bookshelves along the back wall, "
             "warm geometric rug on hardwood floor, warm side lamp glow, open floor space in front."),
]

def bg(a): return {"asset": a, "role": "bg"}
def fx(k, x=0.5, y=0.5, h=1.0, at=None):
    return {"asset": f"fx-builtin-{k}", "role": "fx", "x": x, "feet_y": y, "height": h,
            "enter": {"type": "cut"} if at is None else {"type": "fade", "at_word": at}}
def L(a, role="hero", x=0.5, fy=0.90, h=0.60, enter="rise", at=0, motion="idle_bob", **k):
    d = {"asset": a, "role": role, "x": x, "feet_y": fy, "height": h, "motion": motion,
         "enter": {"type": "cut"} if enter == "cut" else {"type": enter, "at_word": at}}
    d.update(k); return d
def FG(a, x=0.5, fy=1.03, h=0.45, blur=6, enter="cut", at=0, motion="drift"):
    return {"asset": a, "role": "fg", "x": x, "feet_y": fy, "height": h, "blur": blur, "motion": motion,
            "enter": {"type": "cut"} if enter == "cut" else {"type": enter, "at_word": at}}
def T(style, text="", at=0, **k):
    d = {"style": style, "text": text, "at_word": at}; d.update(k); return d
def cam(move, z=1.0, x=0.5, y=0.5, amount=1.06):
    c = {"move": move, "amount": amount}
    if z != 1.0: c["frame"] = {"x": x, "y": y, "zoom": z}
    return c

scenes = [
    # SHOT 1 (s001 + s002) — Opening: question_slam
    {"id": "s001", "speaker": "NARRATOR", "chapter": "c00", "intent": "hook", "arousal": 9, "world": "DESERT",
     "visual_type": "VT-01", "shot": "wide", "camera": cam("pull_out", 1.12, 0.5, 0.55, 1.07), "transition_in": "cut",
     "grade": "dark", "hud": False,
     "text": "Thousands cheered Jesus into Jerusalem, so why did nobody step forward to help him on the cross?",
     "layers": [bg("bg-golgotha-dusk-01"), fx("clouds", 0.5, 0.1, 0.35),
                L("pr-mid-city-wall-01", "mid", 0.24, 0.86, 0.52, "cut", 0, "none"),
                L("pr-roman-cross-01", "hero", 0.52, 0.88, 0.62, "cut", 0, "none"),
                FG("pr-fg-crowd-heads-01", 0.5, 1.03, 0.30, 6, "cut", 0, "drift")],
     "text_blocks": [T("big_word", "NO HELP?", 0, tone="red", anim="slam", x=0.46, y=0.24),
                     T("caption_bar", "Why did nobody step forward?", "nobody", case="mixed", tone="white", size="small")],
     "sfx": [{"id": "boom_low", "at_word": 0}, {"id": "wind_gust", "at_word": "cross"}],
     "notes": "Question-slam opening: immediate title + 4-layer depth (blurred crowd heads FG, cross hero, wall mid, lineless Golgotha BG)."},
    {"id": "s002", "cont": True, "speaker": "NARRATOR", "chapter": "c00", "intent": "contrast", "arousal": 8, "world": "DESERT",
     "visual_type": "VT-02", "shot": "wide", "camera": cam("pull_out", 1.12, 0.5, 0.55, 1.07), "transition_in": "cut", "hud": False,
     "text": "He had healed the sick and fed crowds, yet on Friday he hung almost completely alone.",
     "layers": [L("pr-crown-thorns-01", "support", 0.78, 0.82, 0.22, "pop", "Friday", "float")],
     "text_blocks": [T("keyword", "[COMPLETELY] ALONE", "alone", x=0.26, y=0.34, size="small"),
                     T("label", "CROWN OF THORNS", "Friday", x=0.78, y=0.87, anim="pop")],
     "sfx": [{"id": "pop", "at_word": "Friday"}],
     "notes": "Hold Shot 1 across s002; crown of thorns + label under prop + keyword inside the held shot."},

    # SHOT 2 (s003 + s004) — Reason 1: Rome's Death Sentence + POV
    {"id": "s003", "speaker": "NARRATOR", "chapter": "c00", "intent": "explain", "arousal": 8, "world": "CURSE",
     "visual_type": "VT-03", "shot": "medium", "camera": cam("pan_lr", 1.04, 0.5, 0.55, 1.05), "transition_in": "defocus",
     "text": "First, Rome turned every public crucifixion into a brutal warning.",
     "layers": [bg("bg-golgotha-dusk-01"), fx("rain", 0.5, 0.5, 1.0),
                L("pr-mid-city-wall-01", "mid", 0.18, 0.88, 0.50, "cut", 0, "none"),
                L("ch-roman-soldiers-01", "hero", 0.60, 0.93, 0.68, "slide_r", "Rome", "idle_bob"),
                FG("pr-fg-rock-mounds-01", 0.5, 1.03, 0.28, 7, "cut", 0, "drift")],
     "text_blocks": [T("pov", "GOLGOTHA · AD 33", 0, sub="Roman execution perimeter", y=0.16),
                     T("label", "DEATH PENALTY", "warning", x=0.60, y=0.26, anim="fly_r", rot=-4)],
     "sfx": [{"id": "sword_ring", "at_word": "Rome"}],
     "notes": "4-layer Roman warning shot with rain weather FX + blurred FG rock mounds + POV signature overlay."},
    {"id": "s004", "cont": True, "speaker": "NARRATOR", "chapter": "c00", "intent": "consequence", "arousal": 8, "world": "CURSE",
     "visual_type": "VT-04", "shot": "medium", "camera": cam("pan_lr", 1.04, 0.5, 0.55, 1.05), "transition_in": "cut",
     "text": "Armed Roman soldiers ringed Golgotha, and helping a condemned rebel meant dying right beside him.",
     "layers": [fx("lightning", 0.5, 0.25, 0.8, at="dying")],
     "text_blocks": [T("number", "1", "helping", x=0.24, y=0.38, sub="DEADLY RULE"),
                     T("label", "TREASON TO INTERVENE", "rebel", x=0.24, y=0.72, anim="pop")],
     "sfx": [{"id": "thunder", "at_word": "dying"}],
     "notes": "Hold Shot 2; lightning flash + number + treason warning tag."},

    # SHOT 3 (s005 + s006) — Reason 2: Scattered Friends + WEB Matthew 26:56
    {"id": "s005", "speaker": "NARRATOR", "chapter": "c01", "intent": "explain", "arousal": 7, "world": "COSMOS",
     "visual_type": "VT-05", "shot": "medium", "camera": cam("pan_rl", 1.0, 0.5, 0.5, 1.05), "transition_in": "dissolve",
     "text": "Second, his closest friends scattered into the dark.",
     "layers": [bg("bg-gethsemane-night-01"), fx("stars", 0.5, 0.25, 0.6),
                L("pr-mid-olive-grove-01", "mid", 0.78, 0.88, 0.62, "cut", 0, "sway"),
                L("ch-disciples-fleeing-01", "hero", 0.40, 0.92, 0.56, "slide_l", "friends", "walk_l"),
                FG("pr-fg-olive-branch-01", 0.08, 1.05, 0.36, 6, "cut", 0, "sway")],
     "text_blocks": [T("label", "DISCIPLES", "friends", x=0.40, y=0.26, anim="cut")],
     "sfx": [{"id": "wind_gust", "at_word": 0}],
     "notes": "Gethsemane night with olive grove midground + blurred olive branch FG + walking disciples."},
    {"id": "s006", "cont": True, "speaker": "NARRATOR", "chapter": "c01", "intent": "scripture", "arousal": 8, "world": "COSMOS",
     "visual_type": "VT-06", "shot": "medium", "camera": cam("pan_rl", 1.0, 0.5, 0.5, 1.05), "transition_in": "cut",
     "text": "Matthew records it honestly: Then all the disciples left him and fled.",
     "layers": [L("pr-pilate-scroll-01", "support", 0.22, 0.84, 0.22, "pop", "fled", "float")],
     "text_blocks": [T("verse_card", "Then all the disciples left him and fled.", "Matthew", ref="Matthew 26:56",
                       highlight=["left him and fled"], x=0.70, y=0.48)],
     "sfx": [{"id": "paper_snap", "at_word": "Matthew"}],
     "notes": "WEB Matthew 26:56 verse card + scroll prop beside fleeing disciples."},

    # SHOT 4 (s007) — Reason 3: Myth vs Bible (Pilate & Simon)
    {"id": "s007", "speaker": "NARRATOR", "chapter": "c01", "intent": "contrast", "arousal": 7, "world": "PAPER",
     "visual_type": "VT-09", "shot": "card", "camera": cam("tilt_up", 1.0, 0.5, 0.5, 1.05), "transition_in": "slide_down",
     "text": "Even Pilate tried to release him, while soldiers forced Simon to carry the heavy wooden beam.",
     "layers": [bg("bg-pilate-court-01"), fx("rays", 0.5, 0.2, 0.9),
                L("pr-mid-city-wall-01", "mid", 0.82, 0.88, 0.48, "cut", 0, "none"),
                L("pr-pilate-scroll-01", "support", 0.24, 0.82, 0.28, "rise", "Pilate", "float"),
                L("pr-wooden-beam-01", "support", 0.76, 0.86, 0.34, "drop", "beam", "shake"),
                FG("pr-fg-crowd-heads-01", 0.5, 1.03, 0.28, 6, "cut", 0, "drift")],
     "text_blocks": [T("myth_bible", "", "Pilate", sub="PEOPLE ASSUME", ref="John 19:12 · Luke 23:26",
                       items=["Everyone wanted him dead", "Pilate tried to free him; Simon carried the beam"],
                       item_words=["Pilate"])],
     "sfx": [{"id": "thud", "at_word": "beam"}],
     "notes": "Myth vs Bible signature card on Pilate court painting + tactile props (no character face under card)."},
    # SHOT 4b (s008) — Crowd Pressure (punch-in crop on Pilate court)
    {"id": "s008", "speaker": "NARRATOR", "chapter": "c01", "intent": "consequence", "arousal": 8, "world": "PAPER",
     "visual_type": "VT-10", "shot": "medium", "camera": cam("push_in", 1.45, 0.5, 0.55, 1.05), "transition_in": "cut",
     "text": "Yet religious leaders pressured the crowd until loud shouting drowned out every quiet defender.",
     "layers": [bg("bg-pilate-court-01"), fx("clouds", 0.5, 0.12, 0.3),
                L("pr-mid-city-wall-01", "mid", 0.5, 0.88, 0.54, "cut", 0, "none"),
                L("pr-wooden-beam-01", "hero", 0.5, 0.86, 0.36, "cut", 0, "shake"),
                FG("pr-fg-crowd-heads-01", 0.5, 1.03, 0.36, 5, "cut", 0, "shake")],
     "text_blocks": [T("bubble", "Condemn him now!", "shouting", x=0.25, y=0.30, size="small"),
                     T("bubble", "Free Barabbas!", "crowd", x=0.75, y=0.30, size="small")],
     "sfx": [{"id": "crowd_shout", "at_word": "shouting"}],
     "notes": "Punch-in crop on Pilate court with shaking crowd foreground and chant bubbles."},

    # SHOT 5 (s009) — Richard Sceptic Question
    {"id": "s009", "speaker": "RICHARD", "chapter": "c02", "intent": "question", "arousal": 8, "world": "EDEN",
     "visual_type": "VT-08", "shot": "medium", "camera": cam("push_in", 1.0, 0.5, 0.5, 1.06), "transition_in": "cut",
     "text": "Hold on — if nobody rescued him, did that mean Jesus was helpless?",
     "layers": [bg("bg-library-study-01"), fx("spotlight", 0.42, 0.55, 0.9),
                L("ch-richard-reading-01", "hero", 0.44, 0.95, 0.72, "slide_r", 0, "idle_bob"),
                FG("pr-fg-bookshelf-01", 0.08, 1.0, 0.95, 7, "cut", 0, "none")],
     "text_blocks": [T("label", "RICHARD", 0, trait="sceptic", x=0.44, y=0.14, anim="cut"),
                     T("bubble", "Wasn't Jesus helpless?", "helpless", x=0.76, y=0.38)],
     "sfx": [{"id": "pop", "at_word": "helpless"}],
     "notes": "Modern study cutaway: blurred bookshelf FG far left + spotlight + monochrome inked Richard."},

    # SHOT 6 (s010 + s011) — Mockers (Mark 15:31) + Strike-through Correction
    {"id": "s010", "speaker": "NARRATOR", "chapter": "c02", "intent": "scripture", "arousal": 9, "world": "CURSE",
     "visual_type": "VT-07", "shot": "medium", "camera": cam("push_in", 1.05, 0.5, 0.45, 1.06), "transition_in": "defocus",
     "grade": "dark",
     "text": "Mockers yelled: He saved others. He can't save himself.",
     "layers": [bg("bg-golgotha-dusk-01"), fx("spotlight", 0.5, 0.45, 0.95),
                L("ch-jesus-cross-01", "hero", 0.32, 0.92, 0.76, "fade", 0, "none"),
                L("pr-crown-thorns-01", "support", 0.76, 0.80, 0.24, "pop", "Mockers", "float"),
                FG("pr-fg-rock-mounds-01", 0.5, 1.03, 0.28, 6, "cut", 0, "drift")],
     "text_blocks": [T("quote_badge", "He saved others. He can't save himself. — Mark 15:31", "saved", x=0.68, y=0.32)],
     "sfx": [{"id": "hit", "at_word": "Mockers"}],
     "notes": "Golgotha dark grade + spotlight + Jesus cross + crown of thorns + quote badge."},
    {"id": "s011", "cont": True, "speaker": "NARRATOR", "chapter": "c02", "intent": "reveal", "arousal": 9, "world": "CURSE",
     "visual_type": "VT-11", "shot": "medium", "camera": cam("push_in", 1.05, 0.5, 0.45, 1.06), "transition_in": "cut",
     "text": "Actually, the truth was the exact opposite: Jesus could have walked away at any moment.",
     "layers": [fx("rays", 0.32, 0.25, 0.8, at="opposite")],
     "text_blocks": [T("keyword", "POWERLESS", "opposite", x=0.68, y=0.58, tone="red", exit={"type": "strike", "at_word": "walked"},
                       strike_to="COULD WALK AWAY")],
     "sfx": [{"id": "stamp", "at_word": "walked"}],
     "notes": "Strike-through correction + rays on 'opposite' inside Shot 6."},

    # SHOT 7 (s012 + s013) — Dawn Resolution + Viewer Choice
    {"id": "s012", "speaker": "NARRATOR", "chapter": "c02", "intent": "reveal", "arousal": 9, "world": "GLORY",
     "visual_type": "VT-13", "shot": "card", "camera": cam("drift", 1.0, 0.5, 0.5, 1.04), "transition_in": "dissolve",
     "grade": "glow",
     "text": "He stayed on that cross because saving himself meant leaving the rest of us lost.",
     "layers": [bg("bg-golgotha-dusk-01"), fx("dawn", 0.5, 0.5, 1.0), fx("rays", 0.5, 0.25, 1.0),
                fx("spotlight", 0.5, 0.5, 1.0, at="saving"),
                FG("pr-fg-rock-mounds-01", 0.5, 1.03, 0.26, 6, "cut", 0, "drift")],
     "text_blocks": [T("choice", "Why did he stay?", "stayed",
                       items=[{"asset": "pr-roman-cross-01", "label": "Save Himself"},
                              {"asset": "pr-god-crown-emblem-01", "label": "Rescue You"}])],
     "sfx": [{"id": "choir_swell", "at_word": "stayed"}],
     "notes": "Storm-to-dawn + god rays + Choice signature card (no character face under card)."},
    {"id": "s013", "cont": True, "speaker": "NARRATOR", "chapter": "c02", "intent": "callback", "arousal": 9, "world": "GLORY",
     "visual_type": "VT-14", "shot": "card", "camera": cam("drift", 1.0, 0.5, 0.5, 1.04), "transition_in": "cut",
     "grade": "glow", "pause_after": 3.0,
     "text": "No one rescued him so that he could rescue you.",
     "layers": [fx("halo", 0.84, 0.65, 0.35, at="rescue"), fx("burst", 0.5, 0.5, 0.9, at="you")],
     "text_blocks": [],
     "sfx": [{"id": "sparkle", "at_word": "you"}],
     "notes": "Hold 3.0 s at end so viewer can read the choice card."},
]

plan = {
    "version": 1,
    "meta": {
        "title": "Why Didn't People Help Jesus During the Crucifixion?",
        "format": "argument",
        "opening": "question_slam",
        "duration_target_min": 1,
        "fps": 30,
        "resolution": [1920, 1080],
        "language": "en",
        "translation": "WEB",
    },
    "cast": {
        "NARRATOR": {"role": "narrator", "trait": "clear documentary storyteller"},
        "RICHARD": {"role": "character", "asset": "ch-richard-reading-01", "trait": "thoughtful sceptic"},
    },
    "pronunciations": [
        {"from": "Golgotha", "to": "GOL-guh-thuh"},
        {"from": "Pilate", "to": "PY-lut"},
    ],
    "chapters": [
        {"id": "c00", "title": "Fear of Rome", "number": 1, "first_scene": "s001"},
        {"id": "c01", "title": "Scattered Friends", "number": 2, "first_scene": "s005"},
        {"id": "c02", "title": "Why He Stayed", "number": 3, "first_scene": "s009"},
    ],
    "music_segments": [
        {"id": "m01", "first_scene": "s001", "last_scene": "s004", "mood": "tension", "gain_db": -21},
        {"id": "m02", "first_scene": "s005", "last_scene": "s008", "mood": "somber", "gain_db": -21},
        {"id": "m03", "first_scene": "s009", "last_scene": "s013", "mood": "hopeful", "gain_db": -20},
    ],
    "assets": assets,
    "motifs": [
        {"id": "cross", "asset": "pr-roman-cross-01", "scenes": ["s001", "s010", "s012"]},
    ],
    "scenes": scenes,
    "qc": {
        "warnings": [
            "Ref A: quote card/sceptic library · Ref 1: fast opening + fg framing · Ref 2: strike correction · Ref 3: slow dark cross beat · Ref 4/5: bubbles + weather",
            "Art style follows docs/STYLE_PROMPT_EXAMPLES.md (charcoal-sepia #231F20 ink monochrome + lineless BGs + mid/fg depth layers).",
        ],
        "doubt_scenes": ["s007", "s012"],
        "cue_coverage": {"script": 10, "planned": 10},
    },
}

out = HERE / "plan.json"
out.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
print("Wrote", out, "scenes:", len(scenes), "assets:", len(assets))
