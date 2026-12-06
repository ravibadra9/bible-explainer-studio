"""Assets + cast for "Why Did Jesus Pray to God If He Is God?" — prompts follow docs/STYLE_PROMPT_EXAMPLES.md and
references/image_prompt_rules.md (competitor-grade editorial ink style, 2026-12-06). Style blocks are copied word for
word; each character repeats one fixed description and only the pose / facing / expression changes.
`reused: True` = the image already exists in projects/why-didnt-people-help-jesus (same new style) and is copied into
assets/inbox, so it gets no prompt in the PDFs."""

CH_STYLE = ("Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick "
            "outer contour and finer inner line weight, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel "
            "shading (#D6CECC) in fabric folds and shadows, semi-realistic adult proportions, minimalist sculpted face with "
            "expressive brow ridge, horizontal slit eyelids, clean inked nose bridge and beard/jaw contour (no cartoon pupils or "
            "oversized eyeballs), crisp layered clothing drapery, high-contrast monochrome cut-out look.")
PRES_STYLE = ("Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick "
              "outer contour and finer inner line weight, clean two-tone cel shading in fabric folds, deep teal robe with "
              "mustard-yellow sash and brown leather satchel, semi-realistic friendly proportions, clean minimalist graphic-novel "
              "face with expressive eyebrows, gentle slit eyes and subtle expression, high-contrast clean cut-out look matching "
              "inked monochrome story characters.")
PROP_A = ("Editorial 2D graphic-novel explainer prop illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with "
          "thick outer contour and crisp inner detail lines, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel "
          "shading (#D6CECC), sharp angular shadow planes, high-contrast monochrome cut-out look.")
PROP_B = ("Editorial 2D graphic-novel explainer hero prop illustration, bold dark charcoal-sepia vector-ink outlines (#231F20), "
          "rich muted natural colour (aged tan wood, warm ochre parchment, brushed bronze/silver) with sharp two-tone cel shading "
          "and vertical plank or material linework, crisp specular highlights, high-contrast cut-out look.")
BG_STYLE = ("Atmospheric 2D painterly explainer background, soft gouache and watercolour brushwork, muted warm or moody cinematic "
            "palette, strong aerial depth haze in the distance, NO black ink outlines on background objects so foreground inked "
            "characters pop cleanly, eye-level camera, open uncluttered lower-third ground space. No people, no animals unless "
            "requested, no text, no letters, no watermark. 16:9 wide.")
FG_STYLE = ("Dark muted desaturated foreground framing cutout, soft charcoal-grey and deep shadow tones with subtle thick dark "
            "contour, clean silhouette separation, intended to sit blurred in front of a bright scene for 2.5D parallax depth.")
SCREEN = ("Isolated single subject, centred, full subject visible with a clean margin from left, top and right edges, on a "
          "perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, "
          "no floor, no gradient, no other objects, even lighting. No text.")
SCREEN_M = SCREEN.replace("pure green background (#00FF00, chroma-key green screen)", "pure magenta background (#FF00FF, chroma-key screen)")

# ---- character sheets (repeated word for word in every pose)
PRESENTER = ("our friendly storyteller presenter, young adult, lean approachable build, neat short dark hair, clean minimalist "
             "graphic-novel face with lifted expressive eyebrows, gentle slit eyes, clean nose bridge and subtle calm expression "
             "(no oversized cartoon eyeballs), wearing a crisp deep teal robe with clean folded sleeves, a mustard-yellow waist sash "
             "tied at the side, and a small brown leather satchel slung across the shoulder")
JESUS = ("Jesus, a lean man of about thirty with shoulder-length wavy hair and a neatly trimmed beard, minimalist graphic-novel "
         "face with a gentle brow ridge, horizontal slit eyelids and clean inked nose bridge, wearing a long plain tunic with a "
         "draped outer mantle over one shoulder, a simple rope belt and strapped sandals")
DANIEL = ("Daniel, a nineteen-year-old first-year university student, slim build, short curly black hair, youthful clean-shaven "
          "face with expressive brow ridge, horizontal slit eyelids and clean inked nose bridge, wearing an open hooded zip jacket "
          "over a plain crew-neck T-shirt, slim jeans and canvas sneakers, one backpack strap over his shoulder")
CLASSMATE = ("a university classmate of about nineteen, medium build, short straight hair, minimalist graphic-novel face with "
             "expressive brow ridge and horizontal slit eyelids, wearing a plain sweatshirt with pushed-up sleeves and jeans, "
             "sitting on a simple plastic canteen chair")
RICHARD = ("Richard, a stocky sceptical modern commentator in his forties, round jowly face, rectangular eyeglasses, short fedora "
           "hat, heavy furrowed brow, open short-sleeve collared jacket over a plain T-shirt, relaxed trousers and shoes")


def ch(desc, pose, facing="right", rh=1.0, style=CH_STYLE, screen="green", what="Full-body 2D character cutout"):
    d = {"kind": "ch", "cutout": True, "facing": facing, "real_height": rh,
         "prompt": f"{what}: {desc}, {pose}, facing {facing}. {style} {SCREEN if screen == 'green' else SCREEN_M}"}
    if screen != "green":
        d["screen"] = screen
    return d


def pres(pose):
    return ch(PRESENTER, pose + ", body turned three-quarters to the right", "right", 1.0, PRES_STYLE)


def pr(desc, rh=0.3, tier="A", screen="green", what="Single 2D prop cutout"):
    style = {"A": PROP_A, "B": PROP_B}.get(tier, tier)
    d = {"kind": "pr", "cutout": True, "facing": "front", "real_height": rh,
         "prompt": f"{what}: {desc}. {style} {SCREEN if screen == 'green' else SCREEN_M}"}
    if screen != "green":
        d["screen"] = screen
    return d


def bgp(desc, floor=0.88):
    return {"kind": "bg", "floor_y": floor, "prompt": f"Wide painted {desc}. {BG_STYLE}"}


def reused(kind, rh=1.0, facing="right", screen=None):
    d = {"kind": kind, "reused": True, "facing": facing, "real_height": rh,
         "prompt": "(already made for an earlier video in the same style — the same file is reused)"}
    if kind in ("ch", "pr"):
        d["cutout"] = True
    if screen:
        d["screen"] = screen
    return d


ASSETS = {
    # ---------------- presenter (8 poses, batch 1 first so the look is fixed early)
    "ch-presenter-explain-01": pres("standing with one open palm raised mid-explanation and the other hand resting near the satchel"),
    "ch-presenter-point-01": pres("standing and pointing firmly to the side with one arm extended, eyebrows lifted"),
    "ch-presenter-think-01": pres("standing with one hand on his chin, head slightly tilted, thoughtful narrowed eyes"),
    "ch-presenter-shrug-01": pres("standing with both palms turned up in a friendly shrug, eyebrows raised"),
    "ch-presenter-wow-01": pres("standing with both hands lifted beside his head in surprise, eyebrows high, mouth slightly open"),
    "ch-presenter-count-01": pres("standing and holding up three fingers of one raised hand as if counting points"),
    "ch-presenter-book-01": pres("standing and holding an open thick Bible in both hands, looking down at the page"),
    "ch-presenter-wave-01": pres("standing and waving warmly with one raised hand, gentle smile"),
    # ---------------- Jesus (one sheet, 7 poses)
    "ch-jesus-prostrate-01": ch(JESUS, "lying face down on the ground in deep anguished prayer, arms stretched forward on the earth, mantle spread over his back, whole body seen from the side", "right", 0.45),
    "ch-jesus-kneeling-prayer-01": ch(JESUS, "kneeling with hands clasped tightly against his chest, head bowed, brow furrowed in anguish, small beads of sweat on his forehead, body turned three-quarters to the right", "right", 0.72),
    "ch-jesus-mountain-prayer-01": ch(JESUS, "standing alone with both arms lifted toward the sky, head raised, calm devoted brow, mantle moving slightly in the wind, body turned three-quarters to the right", "right", 1.0),
    "ch-jesus-baptism-01": ch(JESUS, "standing with wet hair and a wet clinging tunic, arms slightly open at his sides, face lifted upward with a calm peaceful brow as water drips from his sleeves, body facing front", "front", 1.0),
    "ch-jesus-asleep-01": ch(JESUS, "lying asleep on his side with his head resting on a folded cloth pillow, knees slightly bent, peaceful closed eyelids, whole body seen from the side", "right", 0.35),
    "ch-jesus-looking-up-01": ch(JESUS, "standing with his face lifted to heaven and one hand raised, calm confident brow, body turned three-quarters to the right", "right", 1.0),
    "ch-jesus-upper-room-prayer-01": ch(JESUS, "standing with eyes lifted upward and both hands open palms-up in front of him in gentle prayer, tender brow, body facing front", "front", 1.0),
    # ---------------- Daniel (4 poses) + classmate (2 poses)
    "ch-daniel-standing-01": ch(DANIEL, "standing relaxed with both hands in his jacket pockets, friendly calm expression, body turned three-quarters to the right", "right", 0.98),
    "ch-daniel-frozen-01": ch(DANIEL, "standing frozen with his mouth slightly open and one hand half-raised uncertainly, worried lifted eyebrows, body turned three-quarters to the right", "right", 0.98),
    "ch-daniel-explaining-01": ch(DANIEL, "standing confidently with one open palm forward as he explains, calm steady brow and small smile, body turned three-quarters to the right", "right", 0.98),
    "ch-daniel-phone-01": ch(DANIEL, "standing and holding up his phone with the screen turned outward to show someone a passage, encouraging expression, body turned three-quarters to the right", "right", 0.98),
    "ch-classmate-asking-01": ch(CLASSMATE, "leaning forward with one hand raised palm-up in a challenging question, sceptical raised eyebrow, body turned three-quarters to the left", "left", 0.72),
    "ch-classmate-quiet-01": ch(CLASSMATE, "sitting back quietly with one hand on his chin, thoughtful softened brow, body turned three-quarters to the left", "left", 0.72),
    # ---------------- Richard (reused + 3 new poses)
    "ch-richard-reading-01": reused("ch", 1.0, "left"),
    "ch-richard-pointing-01": ch(RICHARD, "standing and jabbing one finger forward as if making a courtroom point, squinting eyes and downturned sceptical mouth, body turned three-quarters to the left", "left", 1.0),
    "ch-richard-arms-crossed-01": ch(RICHARD, "standing with arms folded tightly across his chest, one eyebrow raised, smug confident mouth, body turned three-quarters to the left", "left", 1.0),
    "ch-richard-conceding-01": ch(RICHARD, "standing with both palms open at waist height in a reluctant concession, eyebrows lifted, small surprised half-smile, body turned three-quarters to the left", "left", 1.0),
    # ---------------- other story characters
    "ch-disciples-sleeping-01": ch("three ancient Galilean fishermen disciples in simple tunics and head-cloths, minimalist graphic-novel faces with closed slit eyelids",
                                   "sitting asleep on the ground leaning against each other, heads drooping, whole group seen from the side", "right", 0.55,
                                   what="Full-body 2D character group cutout"),
    "ch-disciples-listening-01": ch("five ancient Galilean disciples in simple tunics and head-cloths, minimalist graphic-novel faces with attentive brows",
                                    "sitting close together on the floor around a low unseen table, listening quietly, whole group visible", "left", 0.6,
                                    what="Full-body 2D character group cutout"),
    "ch-mourners-crowd-01": ch("a small crowd of six ancient Jewish villagers and mourning women in head-cloths and long robes, minimalist graphic-novel faces with grieving brows",
                               "standing close together, some with hands over their mouths in shock, whole group visible", "left", 1.0,
                               what="Full-body 2D character group cutout"),
    "ch-lazarus-grave-clothes-01": ch("Lazarus, a man wrapped from head to feet in white linen grave cloths with a cloth over his face, strips of linen loosely trailing",
                                      "standing upright and stepping forward slowly out of a doorway, whole body visible", "left", 1.0),
    "ch-father-child-01": ch("an ancient Jewish father in a simple tunic and head-cloth with a short beard, minimalist graphic-novel face with a joyful brow, and his small child of about four in a plain tunic",
                             "the father lifting the laughing child high in both hands above his head, whole figures visible", "right", 1.05,
                             what="Full-body 2D character pair cutout"),
    "ch-king-throne-01": ch("an ancient king of about sixty with a long grey beard and a simple gold-rimmed crown, minimalist graphic-novel face with a dignified brow, heavy royal robe",
                            "seated upright on a carved wooden throne with one hand resting on the armrest, whole throne visible", "left", 1.05),
    "ch-prince-soldier-01": ch("a young ancient prince of about twenty-five with short hair and a trimmed beard, minimalist graphic-novel face with a disciplined brow, wearing plain soldier's leather armour, a belted tunic and a short cloak, a slim gold circlet hidden under a simple helmet held at his hip",
                               "standing at attention and saluting with his right fist over his heart, body turned three-quarters to the right", "right", 1.0),
    "ch-soldiers-dice-01": ch("three ancient Roman soldiers in crested helmets, belted tunics and segmented armour, minimalist shadowed brows and slit eyes",
                              "crouching in a small circle on the ground casting small dice with a folded robe between them, whole group visible", "left", 0.6,
                              what="Full-body 2D character group cutout"),
    "ch-adversary-red-01": {"kind": "ch", "cutout": True, "facing": "left", "real_height": 1.05,
                            "prompt": "Full-body 2D symbolic figure cutout: a tall menacing adversary silhouette figure with sharp angular shoulders, "
                                      "pointed crown-like horns, and long draped cloak, rendered entirely in deep solid crimson red (#B91C1C) with dark "
                                      "maroon ink shadow planes and crisp black vector-ink outlines, no facial details except two sharp narrow white-slit "
                                      "eyes, standing poised with one clawed hand extended, facing three-quarters left. Editorial 2D graphic-novel explainer "
                                      "illustration, high-contrast dramatic cut-out look. " + SCREEN},
    "ch-jesus-cross-01": reused("ch", 1.35, "front"),
    "ch-roman-soldiers-01": reused("ch", 1.0, "left"),
    # ---------------- foreground dirty frames
    "ch-fg-student-shoulder-01": ch("the back of a modern student's head and shoulders seen from behind in extreme close-up from mid-chest up, hood of a sweatshirt bunched at the neck",
                                    "angled three-quarters toward the right as if looking into the scene", "right", 1.25, FG_STYLE,
                                    what="Foreground framing silhouette cutout"),
    "pr-fg-reeds-01": pr("a cluster of tall riverbank reeds and grasses with long thin leaves sweeping in from the bottom left corner, soft painterly edges without sharp ink lines so it looks natural when blurred",
                         0.9, FG_STYLE, "magenta", "Foreground framing foliage cutout"),
    "pr-fg-olive-branch-01": reused("pr", 0.85, "front", "magenta"),
    "pr-fg-rock-mounds-01": reused("pr", 0.4, "front"),
    "pr-fg-crowd-heads-01": reused("pr", 0.45, "front"),
    "pr-fg-bookshelf-01": reused("pr", 1.2, "front"),
    # ---------------- midground set pieces
    "pr-mid-olive-grove-01": reused("pr", 1.3, "front", "magenta"),
    "pr-mid-fishing-boat-01": pr("a small ancient Galilean wooden fishing boat seen from the side with a low mast and a furled sail, dark tan planks with vertical plank lines, a few coiled ropes and a folded cloth at the stern",
                                 1.4, "B", what="Midground 2D set-piece cutout"),
    # ---------------- props
    "pr-cup-01": pr("a simple ancient bronze drinking cup with a short stem and wide bowl, a dark liquid surface catching a cold glint of light, solemn",
                    0.12, "B", what="Single 2D hero prop cutout"),
    "pr-phone-call-01": pr("a modern smartphone standing upright with a glowing incoming-call screen showing only a round blank avatar circle and a green and a red call button shape, no readable text, small motion lines around it as if ringing",
                           0.12, "B", what="Single 2D hero prop cutout"),
    "pr-trap-01": pr("an old iron spring trap with its jagged jaws wide open on a round base plate and a short chain, cold brushed-iron colour with rust edges",
                     0.25, "B", what="Single 2D hero prop cutout"),
    "pr-window-light-01": pr("an old wooden window frame with both shutters swung wide open and warm golden light pouring out through the opening, aged tan wood with plank lines",
                             0.5, "B", what="Single 2D hero prop cutout"),
    "pr-dove-01": pr("a white dove descending with wings spread wide and tail fanned, soft rays of light behind it, peaceful",
                     0.2, what="Single 2D symbolic prop cutout"),
    "pr-god-crown-emblem-01": reused("pr", 0.5, "front"),
    "pr-god-hands-01": pr("two giant expressive inked hands reaching down from above with palms open and cupped as if receiving someone gently, crisp anatomical knuckles and sleeve cuffs at the wrists, no face, no body",
                          0.7, "A", what="Single 2D symbolic cutout"),
    "pr-three-masks-01": pr("three ancient theatre masks held up on short wooden sticks side by side, one calm, one smiling, one sad, crisp carved features",
                            0.35, "A"),
    "pr-greek-scroll-01": pr("a weathered ancient papyrus scroll unrolled to show neat columns of tiny Greek-like handwriting strokes with zero readable letters, torn fibrous edges, warm ochre papyrus",
                             0.4, "B", what="Single 2D hero prop cutout"),
    "pr-ancient-scroll-01": pr("an ancient heavy parchment scroll partially unrolled between two carved wooden handles, curled paper edges, subtle horizontal ruling lines suggesting scripture columns with zero readable letters, crisp dark underside curl shadows",
                               0.45, "A"),
    "pr-gold-crown-01": pr("a royal gold crown with simple tall points and a few set gemstones, brushed gold with crisp specular highlights",
                           0.2, "B", what="Single 2D hero prop cutout"),
    "pr-towel-basin-01": pr("a plain clay wash basin with a little water inside and a long linen towel draped over its rim, humble and simple",
                            0.25, "A"),
    "pr-hourglass-01": pr("an antique wooden hourglass with sand running from the top bulb to the bottom, aged tan wood frame with turned posts",
                          0.3, "B", what="Single 2D hero prop cutout"),
    "pr-dice-01": pr("two small ancient bone dice with carved dots, one tumbling at an angle", 0.06, "A"),
    "pr-army-banner-01": pr("a tall ancient royal army banner standard on a wooden pole with a deep red cloth banner and a gold lion emblem shape, no letters",
                            1.1, "B", what="Single 2D hero prop cutout"),
    "pr-roman-cross-01": reused("pr", 1.3, "front"),
    # ---------------- backgrounds (lineless painted)
    "bg-gethsemane-night-01": reused("bg"),
    "bg-golgotha-dusk-01": reused("bg"),
    "bg-library-study-01": reused("bg"),
    "bg-canteen-01": bgp("interior of a bright modern university canteen in daytime: long simple tables and chairs fading into soft hazy depth, big windows with pale daylight along the back wall, a serving counter far in the distance, warm wood and soft cream tones, clear open floor in the lower third"),
    "bg-hills-predawn-01": bgp("landscape of quiet Galilean hills just before dawn: deep indigo sky with the first pale gold light along the far horizon, a few fading stars, a lonely rocky hilltop path with low scrub in the middle distance, cool blue shadows over the slopes"),
    "bg-jordan-river-01": bgp("landscape of the Jordan River at bright midday: a calm wide green-blue river winding between sandy banks and tall reeds, distant hazy hills, a soft sunny sky with a few clouds, shallow water at the front where someone could stand", 0.92),
    "bg-galilee-storm-01": bgp("seascape of the Sea of Galilee in a violent night storm: dark slate-green waves with white spray, heavy rolling storm clouds, slanting rain, a faint line of dark hills on the horizon, no boat", 0.95),
    "bg-bethany-tomb-01": bgp("landscape of a rocky limestone hillside near a small ancient village in warm afternoon light: a dark rock-cut tomb doorway on the right with a large round stone rolled to one side, dusty path in front, a few olive trees and pale hazy hills behind"),
    "bg-upper-room-01": bgp("interior of an ancient upper room at night: plain plastered walls and wooden beams, a low wooden table with simple cushions on the floor, several small clay oil lamps glowing warm amber, a small window showing a deep blue night sky"),
    "bg-army-camp-01": bgp("landscape of an ancient royal army camp at golden dusk: rows of canvas tents on a wide plain, tall banners on poles, distant campfire smoke, warm orange sky fading to violet"),
}

CAST = {
    "NARRATOR": {"role": "narrator", "asset": "ch-presenter-explain-01"},
    "VERSE": {"role": "verse"},
    "RICHARD": {"role": "character", "asset": "ch-richard-pointing-01", "trait": "the lawyer, sceptic, glasses, loves a clean trap"},
    "DANIEL": {"role": "character", "asset": "ch-daniel-standing-01", "trait": "19, first-year student, froze when a classmate asked him this"},
}
