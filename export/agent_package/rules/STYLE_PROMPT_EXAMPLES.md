# Competitor-Grade Style Guide & Example Prompts (Characters, Props, Layers)

> **MANDATORY RULE FOR ALL AGENTS:** Read this file **before writing any image prompt** (`plan.json`, `prompts.csv`, `prompts_batch_*.pdf`). Every prompt you write must follow these exact style blocks, figure-ground contrast rules, and layer compositions so generated art matches the high-impact editorial quality of the reference channel.

---

## 1. Detailed Observation of Competitor Visual Style

Studied directly at **full 1080p frame resolution** across the actual competitor `.mp4` files (`reference/Ref 1.mp4`, `Ref 3.mp4`, `Ref 4.mp4`, `bible_animations.mp4`, `reference/New folder/1 (1).mp4`, `1 (6).mp4`, `1 (7).mp4`, `1 (9).mp4`) and compared against our earlier renders (`projects/why-jesus-killed-v3/assets/`).

### Why Our Old Style Felt Weaker
- Our previous prompts used `"children's Bible explainer animation"` with warm pastel skin/robes and faceless oval dot-eye heads on every character.
- **Problem 1 (Weak Figure-Ground Contrast):** Full warm-coloured characters blended into warm painted backgrounds instead of popping off the screen.
- **Problem 2 (Flat Emotion):** No mouths, no jawlines, and tiny dot eyes made dramatic scenes (trials, grief, warnings, debates) feel stiff and childish.
- **Problem 3 (Flat Single-Layer Scenes):** Everything was baked into one 16:9 background image with almost no midground set-piece cutouts or blurred foreground framing layers.

### What Makes the Competitor's Characters, Props & Layers Impressive
1. **High-Contrast Monochrome Inked Characters (Exact Colour & Line DNA):**
   - Story and modern characters are **NOT full rainbow-coloured**. They are **crisp pure white (`#FFFFFF`) with clean warm taupe-grey 2-tone cel shading (`#D6CECC` / `#CFC8C5`)** in cloth folds, hair recesses, and underside shadows — NOT sterile cold blue-grey, so they harmonize naturally with warm desert/wood/parchment backgrounds.
   - Outlines are **bold dark charcoal-sepia vector ink (`#231F20`)** with **varied line weight** (thick outer silhouette ~4–6 px, crisp thinner inner drapery lines ~1.5–2.5 px).
   - Because characters are crisp white + warm taupe-grey ink, they **pop instantly against every coloured painted background** (golden desert, stormy teal ocean, dark night, warm wood library, red curse tint).
2. **Serious Graphic-Novel Proportions & Minimalist Sculpted Faces (Not Kids' Shapes or Cartoon Eyes):**
   - Proper adult human proportions (~7 heads tall), sculpted jawlines, detailed hair/beard linework, and layered biblical drapery folds.
   - **Critical face observation from 1080p frames (Samuel, Solomon, Noah, Esau, Zimri, Joe):** Most biblical and neutral characters have **NO big cartoon eyeballs, NO pupils, and NO open smiling mouth**! Instead they use **sculpted graphic-novel brow ridges, horizontal slit/closed eyelids, a clean inked nose bridge line, and strong beard/jaw contours** (only angry/shouting/comedic modern characters like Richard add glasses or a frown line). That minimalist face gravitas is why the art feels serious, respectful, and cinematic rather than childish.
   - **Our Brand Rules Still Apply (Never Copy Competitor Identity):**
     - **Never** copy their faceless bowl-head generic mascot, channel logo, or music.
     - **God** never has a human face — use the crisp inked **5-point crown emblem** or **giant inked hands** reaching from the edges.
     - **Our Presenter** keeps our unique **deep teal robe (`#0D5C63`) + mustard-yellow sash (`#E5A922`) + brown satchel** identity, upgraded to the **same bold charcoal-sepia ink linework (`#231F20`), crisp 2-tone cel shading, and clean graphic-novel face** so it sits naturally next to the monochrome cast.
3. **Three Clear Prop Tiers (Crisp Ink + Selective Tactile Colour):**
   - **Tier A — Inked Monochrome Story & Natural Props:** Even thorn bushes, tents, money bags, coin bowls, scrolls, scales, and crowns use pure white (`#FFFFFF`) + warm taupe-grey (`#D6CECC`) 2-tone cel shading + bold `#231F20` outlines (seen in `Ref 1.mp4` thorn bush and `1 (1).mp4` Solomon coins/bags).
   - **Tier B — Tactile Accent-Coloured Hero Props:** Rich muted colour with crisp `#231F20` ink outlines and plank/sail/paper detail (e.g., tan/ochre wooden sailing ships with vertical plank & sail rib lines, dark walnut scribe desks, glowing oil lamps, torn parchment maps, white-bordered Polaroid frames).
   - **Tier C — Graphic / Interactive Props:** Giant inked pointing/marker hands, solid crimson-red villain/sin silhouette (`#B91C1C`), glowing crown emblem, iron padlock.
4. **True 2.5D Multi-Layer Depth (`bg` → `mid` → `hero/support` → `fg`):**
   - **Lineless Painted Backgrounds (`role: bg`):** Soft painterly brushwork, atmospheric haze, **NO black ink outlines** on hills, trees, walls, or sky, often softly blurred (`focus.bg_blur`) behind the hero.
   - **Midground Cutout Set Pieces (`role: mid`):** Separate wooden Ark, stone gates, tents, rolling dark slate wave ridges with white seafoam strokes, moving at `0.85x` camera parallax.
   - **Foreground "Dirty Frame" Layers (`role: fg`):** Blurred dark olive-ochre rock mounds at bottom edges, blurred inked tent-opening flaps sweeping a corner, blurred dark wooden church pews, blurred library bookshelves on the left edge, over-the-shoulder character backs, or an artist hand holding a black marker (`1.45x` parallax).

---

## 2. Locked Reusable Style & Screen Blocks (Copy Word for Word)

### A. Character Style Block (Monochrome Editorial Ink Cutout — Default for All Story & Modern Cast)
> `Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and finer inner line weight, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel shading (#D6CECC) in fabric folds and shadows, semi-realistic adult proportions, minimalist sculpted face with expressive brow ridge, horizontal slit eyelids, clean inked nose bridge and beard/jaw contour (no cartoon pupils or oversized eyeballs), crisp layered clothing drapery, high-contrast monochrome cut-out look.`

### B. Presenter Style Block (Our Unique Teal + Mustard Brand Anchor — Upgraded Ink Quality)
> `Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and finer inner line weight, clean two-tone cel shading in fabric folds, deep teal robe with mustard-yellow sash and brown leather satchel, semi-realistic friendly proportions, clean minimalist graphic-novel face with expressive eyebrows, gentle slit eyes and subtle expression, high-contrast clean cut-out look matching inked monochrome story characters.`

### C. Prop Style Block — Tier A (Inked Monochrome Prop — Matches Characters)
> `Editorial 2D graphic-novel explainer prop illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and crisp inner detail lines, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel shading (#D6CECC), sharp angular shadow planes, high-contrast monochrome cut-out look.`

### D. Prop Style Block — Tier B (Tactile Accent-Coloured Hero Prop)
> `Editorial 2D graphic-novel explainer hero prop illustration, bold dark charcoal-sepia vector-ink outlines (#231F20), rich muted natural colour (aged tan wood, warm ochre parchment, brushed bronze/silver) with sharp two-tone cel shading and vertical plank or material linework, crisp specular highlights, high-contrast cut-out look.`

### E. Background Layer Style Block (`role: bg` — Lineless Atmospheric Separation)
> `Atmospheric 2D painterly explainer background, soft gouache and watercolour brushwork, muted warm or moody cinematic palette, strong aerial depth haze in the distance, NO black ink outlines on background objects so foreground inked characters pop cleanly, eye-level camera, open uncluttered lower-third ground space. No people, no animals unless requested, no text, no letters, no watermark. 16:9 wide.`

### F. Foreground "Dirty Frame" Layer Style Block (`role: fg`)
> `Dark muted desaturated foreground framing cutout, soft charcoal-grey and deep shadow tones with subtle thick dark contour, clean silhouette separation, intended to sit blurred in front of a bright scene for 2.5D parallax depth.`

### G. Chroma-Key Screen Block (All `ch-*` and `pr-*` Cutouts)
- **Default (`"screen": "green"`):**
  > `Isolated single subject, centred, full subject visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.`
- **When subject contains green (`"screen": "magenta"` — trees, olive/palm branches, grass, serpent):**
  > `Isolated single subject, centred, full subject visible with a clean margin from left, top and right edges, on a perfectly flat solid pure magenta background (#FF00FF, chroma-key screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.`

*(Technical note for `app/cutout.py`: Pure white `#FFFFFF` + cool grey `#CFD4DC` + black `#111111` key out razor-sharp on `#00FF00` with zero green spill. Always leave a margin on left, top, and right edges so `assets_intake.py` never flags edge clipping.)*

---

## 3. Detailed Example Character Prompts

### Example 1 — Biblical Hero (Multi-Pose Character Sheet Example)
*Repeat the exact physical & clothing description verbatim across all poses of the same character; change ONLY the pose, facing, and facial expression.*

- **`ch-david-standing-01`** (`kind: "ch"`, `facing: "right"`, `real_height: 1.0`, `screen: "green"`):
  > Full-body 2D character cutout: King David as a seasoned Israelite warrior-king in his thirties, lean athletic build, medium wavy hair under a simple notched headband, neatly trimmed beard, sculpted jawline, minimalist graphic-novel face with strong brow ridge, horizontal slit eyelids and clean inked nose bridge (no oversized cartoon eyes or pupils), wearing a belted knee-length tunic with crisp layered cloak folds over one shoulder, leather wrist bracers, strapped sandals, resting one hand on a wooden shepherd-king staff, standing upright, body turned three-quarters to the right, facing right. Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and finer inner line weight, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel shading (#D6CECC) in fabric folds and shadows, semi-realistic adult proportions, high-contrast monochrome cut-out look. Isolated single subject, centred, full body visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.

- **`ch-david-pointing-01`** (`kind: "ch"`, `facing: "right"`, `real_height: 1.0`, `screen: "green"` — pose 2 from same sheet):
  > Full-body 2D character cutout: King David as a seasoned Israelite warrior-king in his thirties, lean athletic build, medium wavy hair under a simple notched headband, neatly trimmed beard, sculpted jawline, minimalist graphic-novel face with furrowed brow ridge, intense narrowed slit eyelids, clean inked nose bridge and firm mouth line (no oversized cartoon eyes or pupils), wearing a belted knee-length tunic with crisp layered cloak folds over one shoulder, leather wrist bracers, strapped sandals, leaning forward slightly and extending one arm in an emphatic pointing gesture, body turned three-quarters to the right, facing right. Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and finer inner line weight, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel shading (#D6CECC) in fabric folds and shadows, semi-realistic adult proportions, high-contrast monochrome cut-out look. Isolated single subject, centred, full body visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.

### Example 2 — Ancient Ruler / Antagonist
- **`ch-pilate-stern-01`** (`kind: "ch"`, `facing: "left"`, `real_height: 1.02`, `screen: "green"`):
  > Full-body 2D character cutout: Pontius Pilate, a sharp-featured middle-aged Roman governor, short cropped hair, clean-shaven strong jaw, minimalist graphic-novel face with tense furrowed brow ridge, narrow horizontal slit eyelids and clean inked nose bridge (no cartoon pupils or oversized eyeballs), wearing a heavily draped Roman toga with crisp angled cloth folds, wide sash, brooch clasp on the shoulder, and laced Roman caligae sandals, standing tall with arms folded across his chest and weight shifted back, body turned three-quarters to the left, facing left. Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and finer inner line weight, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel shading (#D6CECC) in fabric folds and shadows, semi-realistic adult proportions, high-contrast monochrome cut-out look. Isolated single subject, centred, full body visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.

### Example 3 — Modern Cast / Sceptic (Argument Scenes)
- **`ch-richard-reading-01`** (`kind: "ch"`, `facing: "left"`, `real_height: 1.0`, `screen: "green"`):
  > Full-body 2D character cutout: Richard, a stocky sceptical modern commentator in his forties, round jowly face, rectangular eyeglasses, short fedora hat, heavy furrowed brow, squinting eyes and downturned sceptical frown, open short-sleeve collared jacket over a plain T-shirt, relaxed trousers and shoes, standing with one hand holding an open thick book and the other raised in a questioning gesture, body turned three-quarters to the left, facing left. Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and finer inner line weight, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel shading (#D6CECC) in fabric folds and shadows, semi-realistic adult proportions, high-contrast monochrome cut-out look. Isolated single subject, centred, full body visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.

### Example 4 — Crowd / Soldiers Group Cutout
- **`ch-roman-soldiers-01`** (`kind: "ch"`, `facing: "left"`, `real_height: 1.0`, `screen: "green"`):
  > Full-body 2D character group cutout: a tight rank of five ancient Roman soldiers standing shoulder-to-shoulder, wearing crested Roman helmets, segmented chest armour, belted tunics, holding tall curved shields in front and upright spears behind them, minimalist shadowed brow and slit eyes under helmet rims, serious jawlines, all facing three-quarters left in unified formation. Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and finer inner line weight, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel shading (#D6CECC) in armour plates and shadows, semi-realistic adult proportions, high-contrast monochrome cut-out look. Isolated group, centred, full bodies and spear tips visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.

### Example 5 — Our Presenter (Upgraded Brand Anchor — Teal + Mustard)
- **`ch-presenter-explain-01`** (`kind: "ch"`, `facing: "right"`, `real_height: 1.0`, `screen: "green"`):
  > Full-body 2D character cutout: our friendly storyteller presenter, young adult, lean approachable build, neat short dark hair, clean minimalist graphic-novel face with lifted expressive eyebrows, gentle slit eyes, clean nose bridge and subtle calm expression (no oversized cartoon eyeballs), wearing a crisp deep teal robe with clean folded sleeves, a mustard-yellow waist sash tied at the side, and a small brown leather satchel slung across the shoulder, standing facing three-quarters right with one open palm raised mid-explanation and the other hand resting near the satchel. Editorial 2D graphic-novel explainer illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and finer inner line weight, clean two-tone cel shading in fabric folds, deep teal robe with mustard-yellow sash and brown leather satchel, high-contrast clean cut-out look matching inked monochrome story characters. Isolated single subject, centred, full body visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.

### Example 6 — Symbolic Villain Accent (Crimson Red Silhouette)
- **`ch-adversary-red-01`** (`kind: "ch"`, `facing: "left"`, `real_height: 1.05`, `screen: "green"`):
  > Full-body 2D symbolic figure cutout: a tall menacing adversary silhouette figure with sharp angular shoulders, pointed crown-like horns, and long draped cloak, rendered entirely in deep solid crimson red (#B91C1C) with dark maroon ink shadow planes and crisp black vector-ink outlines, no facial details except two sharp narrow white-slit eyes, standing poised with one clawed hand extended, facing three-quarters left. Editorial 2D graphic-novel explainer illustration, high-contrast dramatic cut-out look. Isolated single subject, centred, full body visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.

---

## 4. Detailed Example Prop Prompts

### Tier A — Inked Monochrome Story & Architecture Props (Match Characters)

- **`pr-ancient-scroll-01`** (`kind: "pr"`, `real_height: 0.45`, `screen: "green"`):
  > Single 2D prop cutout: an ancient heavy parchment scroll partially unrolled between two carved wooden handles, curled paper edges, subtle horizontal ruling lines suggesting scripture columns with zero readable letters, crisp dark underside curl shadows. Editorial 2D graphic-novel explainer prop illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and crisp inner detail lines, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel shading (#D6CECC), sharp angular shadow planes, high-contrast monochrome cut-out look. Isolated single subject, centred, whole object visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.

- **`pr-thorn-bush-01`** (`kind: "pr"`, `real_height: 0.90`, `screen: "green"` — natural/botanical prop in monochrome ink so it pops off ochre valleys, observed in `Ref 1.mp4`):
  > Single 2D prop cutout: a gnarly wild desert thorn bush with twisted branching white limbs and sharp dark thorns spreading outward symmetrically, crisp warm taupe-grey underside shading along the branches. Editorial 2D graphic-novel explainer prop illustration, bold dark charcoal-sepia vector-ink outlines (#231F20) with thick outer contour and crisp inner detail lines, pure white base fill (#FFFFFF) with clean warm taupe-grey two-tone cel shading (#D6CECC), sharp angular shadow planes, high-contrast monochrome cut-out look. Isolated single subject, centred, whole bush visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no floor, no gradient, no other objects, even lighting. No text.

- **`pr-balance-scales-01`** (`kind: "pr"`, `real_height: 0.55`, `screen: "green"`):
  > Single 2D prop cutout: an ornate ancient bronze-style balance scale standing upright on a stepped pedestal, curved crossbar tilted sharply to the left with two heavy hanging pans suspended by taut chains, crisp geometric shading on the metal surfaces. Editorial 2D graphic-novel explainer prop illustration, crisp bold black vector-ink outlines, pure white base fill with clean cool-grey two-tone cel shading, sharp angular shadow planes, clean tactile line detail, high-contrast black-and-white cut-out look. Isolated single subject, centred, whole object visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no gradient, no other objects, even lighting. No text.

- **`pr-crown-thorns-01`** (`kind: "pr"`, `real_height: 0.30`, `screen: "green"`):
  > Single 2D prop cutout: a tightly woven crown of sharp twisted dry thorns seen at a dramatic three-quarter angle, interlocking woody vines and sharp pointed thorns casting crisp cel shadows, solemn and stark, no blood. Editorial 2D graphic-novel explainer prop illustration, crisp bold black vector-ink outlines, pure white base fill with clean cool-grey two-tone cel shading, sharp angular shadow planes, clean tactile line detail, high-contrast black-and-white cut-out look. Isolated single subject, centred, whole object visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no gradient, no other objects, even lighting. No text.

### Tier B — Tactile Accent-Coloured Hero Props (Pop Colour on Key Moments)

- **`pr-silver-coins-01`** (`kind: "pr"`, `real_height: 0.28`, `screen: "green"`):
  > Single 2D hero prop cutout: a tall gleaming stack of thirty ancient stamped silver and gold coins beside a small tied brown leather pouch spilling three coins forward, crisp metallic rim highlights and deep cast crevices between coins, no readable letters on coins. Editorial 2D graphic-novel explainer hero prop illustration, crisp bold black vector-ink outlines, rich selective muted colour with sharp two-tone cel shading and specular rim highlights, tactile surface linework, high-contrast cut-out look. Isolated single subject, centred, whole object visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no gradient, no other objects, even lighting. No text.

- **`pr-flaming-torch-01`** (`kind: "pr"`, `real_height: 0.55`, `screen: "green"`):
  > Single 2D hero prop cutout: a rough wrapped ancient wooden wall torch angled upright with charred dark iron bands and a vivid roaring bright orange-and-gold flame rising from the top, crisp ink flame tongues and warm amber cel highlights. Editorial 2D graphic-novel explainer hero prop illustration, crisp bold black vector-ink outlines, rich selective muted colour with sharp two-tone cel shading and specular rim highlights, tactile wood-grain linework, high-contrast cut-out look. Isolated single subject, centred, whole object visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no gradient, no other objects, even lighting. No text.

- **`pr-torn-map-card-01`** (`kind: "pr"`, `real_height: 0.50`, `screen: "green"`):
  > Single 2D hero prop cutout: a weathered rectangular antique parchment map card with slightly torn deckled edges and folded corner creases, faint painterly teal sea and warm ochre landmass shapes with zero readable labels or text, crisp dark outline. Editorial 2D graphic-novel explainer hero prop illustration, crisp bold black vector-ink outlines, rich selective muted colour with sharp two-tone cel shading, tactile paper fibre detail, high-contrast cut-out look. Isolated single subject, centred, whole object visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no gradient, no other objects, even lighting. No text.

### Tier C — Graphic Emblem & Interactive Hand Props

- **`pr-god-crown-emblem-01`** (`kind: "pr"`, `real_height: 0.50`, `screen: "green"`):
  > Single 2D symbolic emblem cutout: a bold minimalist five-pointed royal crown emblem representing God's authority, pure bright white fill with crisp cool-grey inner bevel shadow and bold clean black vector-ink outline, symmetrical front view, solemn and majestic. Editorial 2D graphic-novel explainer prop illustration, high-contrast black-and-white cut-out look. Isolated single subject, centred, whole object visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no gradient, no other objects, even lighting. No text.

- **`pr-god-hands-left-01`** (`kind: "pr"`, `real_height: 0.65`, `screen: "green"`):
  > Single 2D symbolic cutout: a giant expressive inked hand reaching inward from the left with palm slightly cupped and fingers open in protection, crisp anatomical knuckles and sleeve cuff at the wrist, pure white base with cool-grey two-tone cel shading and bold black vector-ink outlines. Editorial 2D graphic-novel explainer prop illustration, high-contrast black-and-white cut-out look. Isolated single subject, centred, full hand and cuff visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no ground, no gradient, no other objects, even lighting. No text.

---

## 5. Detailed Example Layer Prompts (2.5D Depth Architecture)

Remember how our engine (`engine/src/Scene.tsx`) moves each layer at a different parallax speed:
- `role: "bg"` → `0.55×` (distant painted world)
- `role: "mid"` → `0.85×` (midground set pieces, walls, boats, distant crowds)
- `role: "hero"` / `"support"` → `1.0×` (main inked monochrome characters & hero props)
- `role: "fg"` → `1.45×` (blurred foreground framing silhouettes, crowd heads, branches, artist hands)

### Layer Type 1 — Lineless Atmospheric Backgrounds (`role: bg`, 16:9)

- **`bg-desert-valley-01`** (`kind: "bg"`, `floor_y: 0.88`):
  > Wide painted landscape of an arid Judean desert valley at late afternoon: sweeping layered ochre and dusty terracotta hills receding into pale hazy distance under a warm pale-blue and amber sky, subtle scattered desert scrub and flat dusty ground across the lower third, dramatic soft sunlight from the upper left. Atmospheric 2D painterly explainer background, soft gouache and watercolour brushwork, muted warm cinematic palette, strong aerial depth haze in the distance, NO black ink outlines on background objects so foreground inked characters pop cleanly, eye-level camera, open uncluttered lower-third ground space. No people, no animals, no text, no letters, no watermark. 16:9 wide.

- **`bg-library-study-01`** (`kind: "bg"`, `floor_y: 0.88`):
  > Wide painted interior of a warm modern-classic scholar's study and library: tall dark oak bookshelves packed with soft-painted muted books wrapping around the back wall, warm geometric rug on a hardwood floor, soft warm lamp glow from the side, wide open floor space in the centre-front for characters to stand or sit. Atmospheric 2D painterly explainer background, soft gouache brushwork, warm muted mahogany and amber palette, slightly soft depth on distant shelves, NO harsh black ink outlines on background furniture so foreground inked characters pop cleanly, eye-level camera. No people, no text, no letters, no watermark. 16:9 wide.

- **`bg-wood-desk-01`** (`kind: "bg"`, `floor_y: 0.90` — for Polaroid / map / marker-hand recap beats):
  > Top-down three-quarter painted view of a rich dark walnut wooden table surface with warm subtle wood grain, soft warm overhead studio vignette lighting slightly brighter in the centre and darker at the corners, completely empty uncluttered tabletop ready for tilted maps, photo cards and hands to sit on top. Atmospheric 2D painterly explainer background, soft gouache texture, NO black ink outlines, no objects, no papers, no text, no watermark. 16:9 wide.

### Layer Type 2 — Midground Set-Piece & Crowd Cutouts (`role: mid`)

- **`pr-mid-stone-gate-01`** (`kind: "pr"`, `real_height: 1.45`, `screen: "green"`):
  > Midground 2D architectural set-piece cutout: an ancient Judean stone city gate and flanking weathered stone wall segment with a tall rounded archway, warm muted sand-stone tones with soft painted texture and light sketchy edge lines (lighter contour than hero characters so it sits naturally in the midground behind characters). Editorial 2D explainer midground layer, clean flat cutout. Isolated single structure, centred, full gate and wall ends visible with a clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no sky, no ground plane, no other objects, even lighting. No text.

- **`pr-mid-olive-grove-01`** (`kind: "pr"`, `real_height: 1.30`, `screen: "magenta"`):
  > Midground 2D landscape cutout: a small cluster of two gnarled ancient olive trees with silvery-green leafy canopies and twisted grey-brown trunks standing close together, soft painted gouache style without heavy black outlines so it sits cleanly behind crisp inked foreground characters. Isolated tree cluster, centred, full trunks and canopy visible with a clean margin from left, top and right edges, on a perfectly flat solid pure magenta background (#FF00FF, chroma-key screen), no shadow on the background, no ground plane, no sky, even lighting. No text.

### Layer Type 3 — Foreground "Dirty Frame" Cutouts (`role: fg`)

- **`ch-fg-shoulder-watcher-01`** (`kind: "ch"`, `real_height: 1.25`, `screen: "green"`):
  > Foreground framing silhouette cutout: back-of-head and shoulders view of an ancient robed observer seen from behind in extreme close-up from mid-chest up, angled three-quarters toward the right as if looking into the scene ahead, rendered in muted dark charcoal-grey and cool shadow tones with thick dark outer silhouette and minimal inner detail so it stays unobtrusive when blurred in the foreground. Dark muted desaturated foreground framing cutout, soft charcoal-grey and deep shadow tones, clean silhouette separation, intended to sit blurred in front of a bright scene for 2.5D parallax depth. Isolated single subject, centred, clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no other objects, even lighting. No text.

- **`ch-fg-crowd-heads-01`** (`kind: "ch"`, `real_height: 0.45`, `screen: "green"`):
  > Foreground framing cutout: a wide horizontal row of eight ancient onlookers seen strictly from behind (heads, head-cloths and upper shoulders only, cropped cleanly across the lower chest line), tightly packed side-by-side looking forward into a scene, rendered in dark muted charcoal-grey and soft shadow tones with minimal detail so it frames the bottom edge cleanly when blurred. Dark muted desaturated foreground framing cutout, intended to sit blurred along the bottom frame edge for 2.5D parallax depth. Isolated group row, centred, clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no other objects, even lighting. No text.

- **`pr-fg-olive-branch-01`** (`kind: "pr"`, `real_height: 0.85`, `screen: "magenta"`):
  > Foreground framing foliage cutout: a sweeping dark muted olive tree branch with layered silvery-green and deep forest-green leaves extending gracefully from the left side across the corner, soft painterly edges without sharp ink lines so it looks natural when blurred in the foreground. Isolated botanical branch, centred, clean margin from left, top and right edges, on a perfectly flat solid pure magenta background (#FF00FF, chroma-key screen), no shadow on the background, no other objects, even lighting. No text.

- **`pr-fg-rock-mounds-01`** (`kind: "pr"`, `real_height: 0.40`, `screen: "green"` — bottom-edge valley rocks observed in `Ref 1.mp4`):
  > Foreground framing landscape cutout: low dark olive-ochre rounded desert rock mounds and boulders arranged along the bottom edge with a slight dip in the middle, soft lineless painted gouache tones and muted shadows intended to sit heavily blurred at the bottom corners in front of a bright scene for 2.5D parallax depth. Isolated rocky foreground ridge, centred, clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no other objects, even lighting. No text.

- **`pr-fg-tent-flap-01`** (`kind: "pr"`, `real_height: 1.15`, `screen: "green"` — tent-opening peek framing observed in `1 (7).mp4`):
  > Foreground framing tent-flap cutout: a large sweeping white-and-taupe canvas tent entrance flap angled diagonally across the side of the frame as if the viewer is peeking inside a biblical tent, bold dark charcoal-sepia ink seam line and soft warm taupe-grey fold shadow, intended to sit blurred in the extreme foreground (`role: fg`, `blur: 6`). Isolated tent flap edge, centred, clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no other objects, even lighting. No text.

- **`pr-fg-hand-marker-01`** (`kind: "pr"`, `real_height: 0.70`, `screen: "green"`):
  > Foreground interactive cutout: a large expressive human right hand and forearm sleeve reaching upward and left, fingers gripping a thick black felt-tip marker angled as if sketching or circling something on a desk card, crisp bold black vector-ink outlines with warm natural-muted or white-and-cool-grey inked shading and clean cel shadow planes. Editorial 2D graphic-novel explainer illustration, high-contrast clean cut-out look. Isolated single hand and forearm, centred, clean margin from left, top and right edges, on a perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no other objects, even lighting. No text.

---

## 6. Complete 4-Layer Scene Recipe (How Layers Assemble in `plan.json`)

Use this exact layer stack when planning dramatic story shots so camera pans/pushes create genuine 2.5D parallax:

```json
"layers": [
  { "asset": "bg-desert-valley-01",       "role": "bg",   "x": 0.50, "feet_y": 1.00, "enter": {"type": "cut"}, "motion": "none" },
  { "asset": "pr-mid-stone-gate-01",      "role": "mid",  "x": 0.72, "feet_y": 0.86, "height": 0.56, "enter": {"type": "cut"}, "motion": "none" },
  { "asset": "ch-david-standing-01",      "role": "hero", "x": 0.54, "feet_y": 0.90, "height": 0.64, "enter": {"type": "rise", "at_word": "David"}, "motion": "idle_bob" },
  { "asset": "pr-ancient-scroll-01",      "role": "support", "x": 0.36, "feet_y": 0.76, "height": 0.24, "enter": {"type": "pop", "at_word": "law"}, "motion": "float" },
  { "asset": "ch-fg-shoulder-watcher-01", "role": "fg",   "x": 0.16, "feet_y": 1.04, "height": 0.82, "blur": 5, "enter": {"type": "slide_l", "at_word": "saw"}, "motion": "sway" }
]
```

**Why this stack works:**
1. **`bg-desert-valley-01`** (lineless, muted ochre) moves slowest (`0.55×`) and stays visually behind everything.
2. **`pr-mid-stone-gate-01`** moves at `0.85×`, creating depth separation behind David.
3. **`ch-david-standing-01`** + **`pr-ancient-scroll-01`** (crisp black-inked white + cool-grey monochrome) pop immediately as the unmistakable hero (`1.0×`).
4. **`ch-fg-shoulder-watcher-01`** (`blur: 5`, `feet_y: 1.04`, `1.45×`) frames the lower-left corner like a real film camera over-the-shoulder shot.
