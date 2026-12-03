"""Fills the image prompts of the new assets in plan.json (rules: references/image_prompt_rules.md).
Run:  .venv/Scripts/python -I projects/who-was-jesus/fill_prompts.py
Reused assets (presenter, Richard, office, crown) keep the prompts copied from projects/ref4-demo."""
import json
from pathlib import Path

PLAN = Path(__file__).parent / "plan.json"

CH_STYLE = ("Flat 2D cartoon cut-out illustration, clean thick black outlines, flat colours with soft cel shading, "
            "warm muted storybook palette, simple shapes, same style as a children's Bible explainer animation.")
BG_STYLE = ("Simple flat painted 2D storybook background, soft details, gentle painterly texture, warm muted palette, "
            "slightly soft depth, eye-level camera, empty open ground in the lower third where characters can stand. "
            "No people, no animals unless asked, no text, no letters, no watermark. 16:9 wide.")
SCREEN = ("Isolated single subject, centred, {what} visible with a small margin, on a perfectly flat solid pure green "
          "background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, "
          "no gradient, no other objects, even lighting. No text.")
FACE = "simple oval heads with two small dot eyes and short eyebrows, no mouths, warm light skin"

# one fixed description, pasted word for word into every Jesus prompt
JESUS = ("Jesus, a man of about thirty, slim build, shoulder-length wavy dark brown hair, short neat dark brown beard, "
         "simple oval head with two small dot eyes and kind gentle eyebrows, no mouth, warm olive-light skin, "
         "wearing a long cream-white tunic with a soft brick-red cloak over one shoulder, a brown rope belt and "
         "simple brown sandals")


def bgp(place):
    return f"Wide painted 2D storybook background of {place}. {BG_STYLE}"


def chp(desc, pose, facing, group=False):
    head = "Full-body 2D cartoon group" if group else "Full-body 2D cartoon character"
    what = "the whole group" if group else "full body"
    return f"{head}: {desc}, {pose}, body turned three-quarters, facing {facing}. {CH_STYLE} {SCREEN.format(what=what)}"


def prp(desc):
    return f"A single 2D cartoon prop: {desc}. {CH_STYLE} {SCREEN.format(what='whole object')}"


P = {
    # backgrounds
    "bg-golgotha-dusk-01": bgp("a bare rocky hill outside an ancient walled city at dusk, a dark orange and purple sky "
                               "with heavy low clouds, the city walls of ancient Jerusalem small in the distance, dry "
                               "grass and stones, a calm empty hilltop in the middle where a cross will stand, sombre mood"),
    "bg-bethlehem-night-01": bgp("a small ancient Judean town of flat-roofed stone houses on a hill at night, a deep "
                                 "blue starry sky with one bright star above, warm lamp light in a few windows, a dirt "
                                 "path in the foreground, quiet and peaceful mood"),
    "bg-nazareth-workshop-01": bgp("the inside of a simple ancient carpenter's workshop in Nazareth, stone walls, a "
                                   "wooden workbench with planks and wood shavings, a few old hand tools hanging on the "
                                   "wall, warm sunlight through an open doorway, clean floor in front, cosy warm mood"),
    "bg-galilee-hill-01": bgp("a gentle grassy hillside above the Sea of Galilee on a bright day, blue lake water and "
                              "soft hills behind, a few olive trees, wildflowers, open soft blue sky with a few clouds, "
                              "wide open grass in front, hopeful peaceful mood"),
    "bg-jerusalem-street-01": bgp("a narrow street in ancient Jerusalem in daylight, sand-coloured stone houses with flat "
                                  "roofs and small wooden doors, one house in the middle with an opening in its flat roof, "
                                  "clay pots and a cloth awning, stone-paved ground in front, busy warm mood"),
    "bg-gethsemane-night-01": bgp("an olive garden at night called Gethsemane, twisted old olive trees, a large flat rock "
                                  "in the middle, deep blue moonlit shadows, the faint lights of the city far behind, "
                                  "lonely quiet sorrowful mood"),
    "bg-pilate-court-01": bgp("the stone courtyard of a Roman governor's palace in ancient Jerusalem, tall pale columns, "
                              "a raised stone platform with steps and a simple seat, red Roman banners without any "
                              "letters or symbols, early morning light, open paved floor in front, tense mood"),
    "bg-tomb-garden-01": bgp("a quiet garden with a tomb cut into a rock hillside, a round dark doorway in the rock, "
                             "a groove in the ground in front of the door, palm and olive trees, flowers, soft early "
                             "sunrise sky, open path in front, calm hopeful mood"),
    # Jesus pose set
    "ch-jesus-carving-01": chp(JESUS, "working at carpentry, holding a wooden plank and a small hand tool, sleeves "
                               "rolled up, calm and focused", "right"),
    "ch-jesus-teaching-01": chp(JESUS, "standing and teaching, one hand raised and open as he speaks, kind and calm",
                                "right"),
    "ch-jesus-healing-01": chp(JESUS, "reaching one hand gently forward to touch and heal someone, leaning slightly "
                               "forward, compassionate", "right"),
    "ch-jesus-praying-01": chp(JESUS, "kneeling in prayer with both hands clasped and resting on a rock, head bowed, "
                               "sorrowful and troubled", "left"),
    "ch-jesus-cross-01": chp(JESUS.replace("wearing a long cream-white tunic with a soft brick-red cloak over one "
                                           "shoulder, a brown rope belt and simple brown sandals",
                                           "wearing only a cream-white cloth wrapped around the waist"),
                             "on a simple tall wooden Roman cross, arms stretched out along the beam, head bowed "
                             "peacefully, the whole cross visible from top to bottom, respectful and gentle, no blood, "
                             "no wounds", "front"),
    "ch-jesus-risen-01": chp(JESUS.replace("long cream-white tunic", "long shining bright white tunic"),
                             "standing risen and alive with both arms open in welcome, a soft golden glow around him, "
                             "joyful and peaceful", "front"),
    # other people (same face rules)
    "ch-pilate-01": chp(f"Pontius Pilate, a Roman governor, middle-aged man, short grey hair, clean-shaven, {FACE.replace('heads', 'head').replace('eyes', 'eyes').replace('mouths', 'mouth')}, "
                        "wearing a white Roman toga with a dark red stripe and a red cape, a gold ring", "standing "
                        "upright with one hand raised, unsure and uneasy", "left"),
    "ch-leper-01": chp(f"a sick poor man with leprosy, thin, messy hair, simple oval head with two small dot eyes and "
                       f"sad eyebrows, no mouth, warm light skin with a few pale patches, wearing torn grey-brown rags "
                       f"and a cloth over his head", "kneeling and reaching out hopefully with both hands", "left"),
    "ch-mary-01": chp("Mary Magdalene, a young woman, slim, long dark hair under a soft blue head scarf, simple oval "
                      "head with two small dot eyes and short eyebrows, no mouth, warm light skin, wearing a long "
                      "plain blue-grey dress, carrying a small clay jar of spices", "walking forward slowly at dawn",
                      "right"),
    "ch-crowd-angry-01": chp(f"an angry crowd of about eight ancient Jerusalem men and women in a tight group, "
                             f"{FACE}, angry slanted eyebrows, wearing brown, beige and dull red robes and head cloths",
                             "shaking fists in the air and shouting", "front", group=True),
    "ch-crowd-followers-01": chp(f"a crowd of about eight ancient Galilean villagers, men, women and children in a "
                                 f"loose group, {FACE}, happy eyebrows, wearing simple beige, brown, blue and "
                                 f"orange robes and head cloths", "walking eagerly and looking ahead with interest",
                                 "left", group=True),
    "ch-religious-leaders-01": chp(f"three ancient Jewish religious leaders standing together, older men with long "
                                   f"grey beards, {FACE}, frowning eyebrows, wearing long dark blue and purple robes "
                                   f"with tall head coverings and fringed shawls", "arms crossed and pointing, angry "
                                   "and offended", "left", group=True),
    "ch-disciples-01": chp(f"a group of five ancient Galilean fishermen disciples, young and middle-aged men with "
                           f"short beards, {FACE}, wearing simple brown, beige and blue work robes", "standing together "
                           "amazed and joyful, some with hands raised", "left", group=True),
    "ch-paralysed-man-01": chp("a paralysed man lying on a simple straw mat, simple oval head with two small dot eyes "
                               "and short eyebrows, no mouth, warm light skin, short brown beard, wearing a plain beige "
                               "robe, the mat hanging from four ropes at its corners, seen from the side",
                               "lying still and looking up hopefully", "front"),
    # props
    "pr-roman-cross-01": prp("a tall simple empty wooden Roman cross, rough brown wooden beams, plain and respectful, "
                             "standing upright, whole cross from top to bottom"),
    "pr-crown-of-thorns-01": prp("a crown of thorns, a ring of twisted dry brown thorny branches, no blood"),
    "pr-hammer-nails-01": prp("an old iron hammer with a wooden handle lying next to three large old iron nails"),
    "pr-tomb-stone-01": prp("a large heavy round flat stone disc used to close an ancient tomb, grey rough stone, "
                            "standing upright on its edge"),
    # extra props (user: "use maximum props")
    "pr-carpenter-tools-01": prp("a small set of ancient carpenter's hand tools lying together: a wooden mallet, an iron chisel and a small hand saw with a wooden handle"),
    "pr-stone-blocks-01": prp("a small pile of three rough cut sand-coloured building stone blocks"),
    "pr-star-bethlehem-01": prp("one bright glowing eight-pointed star, warm white and pale gold light with soft rays around it"),
    "pr-manger-01": prp("an old wooden feeding trough manger filled with golden straw"),
    "pr-old-scroll-01": prp("an ancient parchment scroll half unrolled between two wooden rods, cream paper with only faint blank lines, no letters, no writing"),
    "pr-fishing-boat-01": prp("a small ancient wooden fishing boat with one mast and a furled beige sail, seen from the side"),
    "pr-coin-pouch-01": prp("a small brown leather money pouch tied with string, a few old silver and bronze coins spilling out"),
    "pr-bread-basket-01": prp("a woven straw basket with round flat loaves of bread and a small clay cup"),
    "pr-torch-01": prp("an ancient wooden hand torch with a bright orange flame at the top"),
    "pr-water-bowl-01": prp("a shallow round bronze bowl full of clear water on a small stand, a white towel hanging over its edge"),
    "pr-purple-robe-01": prp("a folded royal purple robe with a thin reed stick lying across it"),
    "pr-dark-sun-01": prp("a round sun half hidden behind thick dark grey clouds, dim pale light, gloomy"),
    "pr-gift-box-01": prp("a simple gift box wrapped in cream paper with a mustard-yellow ribbon and bow, soft warm glow"),
    "pr-scales-01": prp("an old bronze balance scale with two hanging pans, one pan tipped low and heavy"),
    "pr-debt-paper-01": prp("an old torn parchment sheet like a certificate of debt, a wax seal on it, only faint blank lines, no letters, no writing"),
    "pr-linen-cloths-01": prp("neatly folded white linen burial cloths lying on a flat stone"),
    "pr-fishing-net-01": prp("a bundled brown rope fishing net with small cork floats"),
    "pr-heart-01": prp("a simple big rounded warm red heart shape with a soft golden glow"),
    "pr-roman-sword-01": prp("an ancient Roman short sword with a bronze handle, standing upright point down"),
    "pr-gold-crown-01": prp("a shiny golden royal king's crown with red jewels"),
}

plan = json.loads(PLAN.read_text(encoding="utf-8"))
missing = []
for a in plan["assets"]:
    if a["id"] in P:
        a["prompt"] = P[a["id"]]
    if not a.get("prompt"):
        missing.append(a["id"])
PLAN.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
print("filled", len(P), "prompts; missing:", missing or "none")
for k, v in P.items():
    print(f"{k}: {len(v.split())} words")
