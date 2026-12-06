# plan.json — the contract between the skill, the studio app and the render engine (version 1)

The skill writes `projects/<name>/plan.json`. The app checks it, fetches assets, makes voice/music/SFX, and the engine
renders it. Nothing in the plan is in seconds: every timing is anchored to **words**, so a new voice take still fits.
Positions and sizes are **fractions of the frame** (0–1), so resolution does not matter.
Example: `docs/plan_example.json`.

## Top level
| key | type | meaning |
|---|---|---|
| `version` | 1 | |
| `meta` | object | `title`, `format` (`journey` / `argument`), `duration_target_min`, `fps` (30), `resolution` ([1920,1080]), `language`, `translation` ("WEB") |
| `cast` | object | speaker id → `{role: narrator/verse/character, asset?, trait}`. Voice ids come from the app's Settings, not the plan |
| `pronunciations` | list | `{from, to}` rules sent to the ai33pro pronunciation dictionary |
| `chapters` | list | `{id, title, number?, first_scene}`; also YouTube chapters and roadmap stops |
| `music_segments` | list | `{id, first_scene, last_scene, mood, track?, gain_db}`; mood ∈ mystery, tension, reverent, somber, hopeful, epic, warm |
| `assets` | list | every image the plan uses (below) |
| `motifs` | list | `{id, asset, scenes[]}` (≥3 appearances, last strongest) |
| `scenes` | list | one per sentence or dialogue line (below) |
| `qc` | object | `warnings[]`, `doubt_scenes[]` (exactly 2), `cue_coverage` {script, planned} |

## Asset
| key | meaning |
|---|---|
| `id` | file stem, regex `^(bg|ch|pr|fx|card)-[a-z0-9]+(-[a-z0-9]+)*-\d{2}$` (e.g. `ch-henry-sitting-01`) |
| `kind` | `bg` (16:9 painted background), `ch` (character cutout), `pr` (prop cutout), `fx` (overlay), `card` |
| `prompt` | full image prompt (style block included), shown in the prompt PDFs |
| `cutout` | true for `ch`/`pr`: generated on solid green `#00FF00`; the app removes the green and trims |
| `facing` | `left` / `right` / `front`; the engine mirrors when a scene asks for the other side |
| `real_height` | height relative to an adult (adult 1.0, child 0.6, cup 0.08, sword 0.56, boat 1.8) |
| `floor_y` | `bg` only: where the ground is, fraction from the top (default 0.88) |
| `batch` | which prompt PDF it is in (1…N) |

## Scene
| key | meaning |
|---|---|
| `id` | `s001`… never renumbered |
| `speaker` | a `cast` id (`NARRATOR`, `VERSE`, `RICHARD`…). A speaker change is always a new scene |
| `text` | the spoken words, exactly, cues removed |
| `chapter`, `intent`, `arousal` | intent ∈ hook, question, explain, reveal, contrast, list, emotion_peak, consequence, scripture, definition, warning, callback; arousal 0–10 |
| `world` | EDEN, EXILE, PAPER, DESERT, CURSE, COSMOS, GLORY (sets grade + default music mood) |
| `visual_type` | VT-01…VT-16 (EDIT-DIRECTOR names), e.g. VT-02 wide_world, VT-07 verse_card, VT-10 diagram_board |
| `shot` | `wide` (adult = 0.25 of frame height), `medium` (0.68), `close` (1.2, cropped), `card` |
| `camera` | `{move: hold/push_in/pull_out/pan_lr/pan_rl/tilt_up/drift, amount}`; push ≈ 1 %/s, total 1.04–1.08 |
| `layers` | back to front, see below |
| `text_blocks` | see below |
| `connectors` | `{type: arrow/route/bubble/label_line, from, to, at_word}`; `from`/`to` = layer index, text index or `[x,y]` |
| `focus` | `{at_word, bg_blur: px, bg_grey: 0–1}`: background blurs and greys when the hero arrives |
| `sfx` | `{id, at_word, pre_roll?}`; ids from the SFX library (whoosh_soft, pop, thud, boom_low, riser, paper_snap, typing, …). `pre_roll` sounds end on that word |
| `grade` | null, `dark`, `bw`, `red`, `night`, `glow` |
| `transition_in` | `cut` (default, ≈90 %), `dissolve` (chapter changes), `flash` |
| `pause_after` | seconds of held silence after the line (the `[[PAUSE]]` cue → 0.8) |
| `cues` | the original `[[…]]` tags, verbatim (audit trail) |
| `notes` | one line of the director's reasoning |

### Layer
`{asset, role: bg/mid/hero/support/ambient/fg, x, feet_y, height?, flip?, enter, motion, parent?, blur?, z?}`
- `x` = centre across (0 left … 1 right). `feet_y` = where the bottom of the trimmed image sits (0 top … 1 bottom).
- `height` (fraction of frame height) is optional: if missing it is `shot` adult height × asset `real_height`.
- `enter` = `{type: cut/rise/slide_l/slide_r/pop/drop/fade/draw, at_word}`; never at word 0 unless `cut`.
- `motion` = idle_bob, sway, pulse, drift, shake, none. `parent` = another layer index (a held prop moves with it).
- `fg` layers are big and blurred in front (depth).

### Text block
`{style, text, at_word, anim, x?, y?}`
- `style`: `keyword` (orange `#EF9D17`, heavy, dark outline + shadow, on a dark see-through box), `stack` (white on
  black box under the keyword), `label` (name above a person), `verse_card` (`ref` + `text`, WEB, word for word),
  `bubble` (speech bubble near `x`,`y`), `big_word` (huge red/orange 3D word), `number`, `chapter_title`.
- `anim`: `fade_settle` (opacity 0.3→1, scale 1.15→1.0, 0.25 s; default), `cut`, `wipe`, `pop`, `slide_up`, `type_on` (verses).
- Default place: centre x 0.5, y 0.30 (upper centre). The logo corner (top-right) stays clear.
- Never two text animations starting within 0.2 s.

## Word anchors
`at_word` is either a number (0-based index into the scene's words) or a word string (first match, case-insensitive).
After the voice is made, the app aligns every word and turns anchors into exact frames.

## Devices added after the minute-by-minute study (v1.1, 2026-12-03) — see reference/DEVICE_CATALOG.md
**Scene**
- `camera.frame: {x, y, zoom}` — a crop of the same painting (one painting, many shots: wide 1.0, medium 1.6, close 2.2–3).
- `freeze_prev: true` — presenter interrupt: the previous shot freezes, blurs and greys; this scene's non-background layers play in front.
- `meta.opening` (required): cold_open | question_slam | number_hook | myth_hook | pov_drop | quote_open | object_reveal | keyhole —
  never the same as another project's (planner_rules 'Opening menu'); scene 1 never `mask: circle`.
- `transition_in: iris | flash | dissolve | cut`, `exit_transition: iris_out`, `mask: circle` (keyhole / porthole), `hud: false` (hide chapter HUD).
- `grade` adds `fire` (orange-red wash), `sepia`, `spot` (dark circle around the centre).
- Chapters may carry `icon` (an asset id) → round medallion top-left; the chapter title shows faintly at the top centre.

**Layer**
- Built-in backgrounds `bg-builtin-grid | bible_page | desk | night | glory | speedlines`.
- Effect layers `fx-builtin-spotlight | rays | halo | portal | endscreen` (`x`, `feet_y` = centre, `height` = size).
- `alpha`, `ghost: true` (translucent glowing figure), `aura: true` (holy glow outline), `silhouette: true`, `clip: [x0, x1]` (split screen).
- `enter` adds `slide_up`, `peek`, `ghost`, `grow`; `motion` adds `float`, `spin`, `spin_away` (travel); `exit: {at_word}`.

**Text block**
- `keyword`: `above` (small line above), `sub` (small line below), `tone: orange|red|white|gold`, `size: small`,
  `build: true` (words appear as spoken), `[white words]` inside the text, `exit: {type: cut|fade|shatter, at_word}`.
- A new keyword / stack / label / big_word at the same spot **replaces** the old one (word swaps, label renames); a verse card replaces titles.
- `label`: `size: big`, `trait` (descriptor tag under the name).
- `bubble`: text types in; `size: small` (crowd chants, place several); `edge: left|right` (giant callout from the screen edge).
- `emote` (text `!`, `?`, `…`) above a head; `dict` (`text`, `original`, `translit`, `defs[]`); `tiles` (`items: [{asset, label, at_word}]`).
- `verse_card` at `x` < 0.4 or > 0.6 sits beside the subject; `highlight` words get a yellow sweep as they are reached.

**Connector**: `type: route` with `icon` (asset id) travelling along it over `travel_s` seconds; `label` on arrows.


## New devices (frame study 2026-12-04, engine batch 1)
- Scene `transition_in`: `defocus` (scene before blurs out ~12 f, this one blurs in ~10 f), `dip_black` (fade through
  black), `slide_down` (new scene slides over the old from the top in 7 f, blurred) — plus `cut | dissolve | flash | iris`.
- Layer `tint: {color, at_word}` — the drawing turns that colour at the word (white → red anger/sin, E17).
- Layer `silhouette: true, fill_at: <word>` — black silhouette that fills in with the drawing at the word (after `flash`, E6).
- Text `anim`: `slam_big` (giant title falls from 3× size in 3 f, T6), `type` (typewriter, 1 letter / 2 f, T4),
  `fly_l` / `fly_r` (tag flies in tilted and blurred, settles at its `rot`, use `rot: -5`, E11) — plus the old ones.
- Text style `caption_bar` (T16/T17): full-width black bar, orange text (`tone: "white"` for white); `edge: "top"` = the
  running question pinned at the top; `size: "small"`; `case: "mixed"` keeps lower case.
- `meta.letterbox: true` — cinematic bars (E21); texts are kept inside them automatically.
- Motion blur is now automatic and stronger on rise / slide / pop entrances (E1).


## Batch 2 templates (frame study 2026-12-04) — text_blocks styles; items appear on `item_words` (else a stagger)
| style | fields | what it is |
|---|---|---|
| `acronym` | `letters`, `items` (word per letter), `item_words`; `focus: n` = one giant letter tile + its word | S-A-F-E framework (T27) |
| `evidence` | `ref` (header), `number`, `text` (title bar), `sub` (explanation), `trait` (scripture ref) | numbered evidence slide (T33) |
| `sticky` | `items` (POWER, MONEY…), `number` = current phase (others faded) | sticky notes on a ladder, "Phase n" (T52) |
| `ruler` | `from`, `to`, `text` (unit) | wooden ruler timeline with a year counter (T53) |
| `orbit` | `items`, `x`, `y`, `r` (radius, fraction of height) | words on a dashed circle around a figure (T14) |
| `branch` | `text` (root), `items` (outcomes) | one word → dashed branches (T25) |
| `equation` | `text` (left), `shape` (`=` or `≠`), `items[0]` (right) | word equation (T24) |
| `quote_badge` | `text`, `rot` (default −3) | spoken line in big quotes on a black badge (T19) |
| `bars` | `items`, `values` (0–1) | glass bars filling like liquid (E23) |
| `pause` | — | darken + big pause sign ("wait…") (E22) |
| `measure` | `text`, `sub`, `x`, `y`, `y2` | measuring line with end ticks + label (T42) |
| `progress` | `items`, `number` = current | section tracker blocks at the bottom (T49) |
| `bible_map` | `number` = lit section (1 Law … 7 Letters), `items` = subset, `text` = caption | rainbow Bible sections (T50) |
| `distance` | `items` [west, east], `text` (distance) | red distance line with end labels (T54) |
| `pyramid` | `items` (top → bottom) | hierarchy triangle (T59) |
| `chapter_card` | `text`, `number`, `tone` (yellow/green/blue/pink) | full-screen chapter card "POWER 1" (T40) |
| `word_study` | `text` (original word), `sub` (definition), `trait` (English meaning, on `item_words[0]`) | "chamas" → VIOLENCE (T22) |
| `count_tiles` | `text` (header), `to` (how many) | numbered black tiles filling a grid (T28) |
- `label` + `point: [x, y]` — a curved pointer line from the tag to that spot (T11).
- `numbered` + `shape: "tag"`, `ref: "DAY"` — orange "DAY n" tags (T32).
- Layer `pixelate: 18` (block size px) — mosaic censor (E19). Layer `clip: [x0, x1]` + `skew: 0.05` — slanted panels with white
  dividers (C6).
- Scene `lens: {at_word, dur_s, from: [x,y], to: [x,y], r, zoom}` — magnifier travelling over the scene (E15).

## Held shots (v3)
- Scene `"cont": true` — this sentence continues the previous shot: same background and camera move, layers already on
  screen stay (no re-entry), new layers/texts arrive at their words; texts in the same spot replace each other.
  The first scene of a chapter can't be `cont`. Weather/light layers: `{"asset": "fx-builtin-<rain|lightning|clouds|rays|
  stars|spotlight|burst|ripples|waves_back|waves_front|halo>", "role": "fx", "x", "feet_y", "height"}`.

## Signature devices (ours — what the reference channel does not do, 2026-12-04)
| style / layer | fields | what it is |
|---|---|---|
| `date_stamp` | `text` ("AD 33 · Thursday · Night"), x/y (default top-left) | black stamp that types itself — grounds the story in time (S1) |
| `map_inset` | `ref` (city), `points: [[name, px, py], …]` (0–1 inside the card), `item_words` | parchment map card; places pop, red dashed route draws place to place (S1) |
| `clock` | `from`, `to` (hours, e.g. 21 → 24), `text` (day), `r` | Bible clock: hour hand sweeps; return it every chapter of a timeline story (S2) |
| `morph` | `original` (Hebrew/Greek), `text` (English), `sub` (transliteration), `item_words[0]` = morph moment | the original word glows gold, then morphs into the English word (S3) |
| `choice` | `text` (question), `items: [{asset, label}, {asset, label}]` | viewer choice: A / B picture cards + 3-second countdown ring (S4) |
| `mascot` | `emote` (wow / happy / sad / scared / think), `text` (short line) | our oil-lamp companion peeks in and reacts — once per chapter (S5) |
| layer `fx-builtin-dawn` | `x`, `feet_y`, `height` | storm kit: sky warms to sunrise over 3 s (S6: storm → dark beat → dawn) |
| `recap` | `text` (title), `items: [{asset, label, at_word}, …]` | 3 tilted picture cards summing up the video (S7) |
| `golden_thread` | `ref` + `sub` (OT ref + words), `items[0]` + `trait` (NT ref + words), `text` (caption), `item_words[0]` = thread starts | prophecy → fulfilment: gold thread draws OT card → NT card (N1) |
| `myth_bible` | `items: [myth, truth]`, `ref` (verse), `text` (optional header), `sub` (left label, default "MOVIES SAY" — e.g. "People say"), `item_words[0]` = red X | "Movies say / The Bible says" myth buster (N2) |
| `compare` | `items: [then, today]` labels, `values: [a, b]` (same unit), `text` (unit), `pics: [asset, asset]` (optional), `item_words` | then vs today: two bars to scale, numbers count up (N3) |
| `artifact` | `text` (name), `sub` ("Found 1961 · Caesarea"), `ref` (verse it confirms), `pics: [asset]` | evidence cabinet: museum case + spotlight + brass plaque (N4) |
| `guess` | `text` (question), `trait` (answer), `item_words[0]` = reveal (default 3.5 s) | pause-and-guess 3-2-1, then the answer stamps in (N5) |
| `pov` | `text` ("JERUSALEM · AD 33"), `sub` ("You are in the crowd"), y | viewfinder overlay "YOU ARE HERE"; the shot stays (N6) |
| `hidden_lamp` | x, y, `r` (size, default 0.05) | tiny oil lamp hidden in the painting — easter egg (N7) |
| morph `say` | `say: "audio/say-<name>.mp3"`, `say_gain_db` | plays the Hebrew/Greek pronunciation at the morph moment (N8; make with `app/say_word.py`, paid) |
| audio logo | REMOVED 2026-12-04 (user: not wanted). Off by default; do not use | — |

Card devices (golden_thread … guess) dim the held painting with a see-through scrim and must stay on screen ≥ 4–5 s;
`pov` ≥ 2 s, `hidden_lamp` ≥ 1.5 s (`app/layout.py`). Variety limits: see planner_rules "Our signature".

## GeoGlobe device pack V2 (2026-12-05) — see GeoGlobeTales/GEOGLOBETALES_DEVICE_LOCK_V2.md
Test plan: `projects/geo-device-pack-v2/plan.json`.
- `map.basemap: "parchment"` — vintage paper map (L04) for any history beat.
- highlight `flag` now waves like cloth (D04); `"wave": false` turns it off.
- highlight `face: {mood, bubble, at_word, bubble_word, size}` — eyes on the country + speech bubble (D80). Works with or without `flag`.
- text `year_slam` — `text` year, `sub`, `sub_tone`, `tone`, `size` s/m/l, `shape: "bold"` for sans instead of serif (D47).
- text `film_strip` — 0.66 s old-film overlay; put it on the first word of a history jump (D103).
- text `rank_list` — blueprint studio rank card: `text` title, `items`, `defs` (value lines), `codes` (ISO2 flags), `focus` (0-based highlight row), `item_words` (D73, L05).
- text `map_title` — 3D tilted title on the map: `text`, `tone`, `edge` (glow colour), `rot`, `r` (tilt deg, default 38), `size`, `case: "spaced"` for the letter-spaced variant (D41/D42).
- text `crowd` — people crowd + count-up: `number`, `from`, `values: [icons]`, `text` unit line, `tone`, `shape: "chip"` yellow chip, `trait: "compact"` for 1.2M style (D64/D46).

### Device pack V2, batch 2 (2026-12-05) — test plan `projects/geo-device-pack-v2b/plan.json`
- map route `"arrow": true` — arrowhead rides the drawing tip (D25 invasion / move arrows).
- text `timeline` — bottom year scrubber: `defs` years in order, `item_words` where each is reached, `y` (D95).
- text `scribble` — hand-drawn mark: `shape` circle (x, y, `r`, `y2` squash) | arrow (x, y → `point` [x2, y2]) | underline; `text` handwritten label, `tone` (D27/D28).
- text `stamp` — rubber stamp slam: `text`, `tone` (red default, black), `rot`, `size`, `plain` = no paper (D63).
- text `sticker` — `icons: ["emoji:shocked", "icon:plane"]` (emoji aliases in app/resolve.py, any twemoji codepoint, any lucide icon name), `shape: "badge"` round coloured badge, `item_words`, `cross_all_word` = red prohibition slash on all (D66/D68/D62).
- text `split` — 2–3 diagonal panels: `items` titles, `codes` flags, `defs` value lines, `traits` panel colours, `item_words` (D94).
- text `document` — newspaper (`shape` news) or treaty: `text` headline, `sub` kicker/date, `items` body lines, `highlight` phrases, `highlight_word` when the marker sweeps (D70).
- text `particles` — `shape` snow | rain | fog | dust | fireworks | embers, `values: [amount]`, `exit` word ends it (D100).

### Device pack V2, batches 3–5 (2026-12-05) — test plans `projects/geo-device-pack-v2c|d|e/plan.json`
**Map highlight options:** `isolate` (true or 0..1 darkness — L02 dark isolation, everything outside goes dark), `neon` (glow width, pulses — D02), `hatch: true` (D03 stripes), `lift: true` (D05 slab with shadow), `spread: {from: [lng, lat], dur_s}` (D07 colour spreads from a point).
**Map extras:**
- `circles: [{lng, lat, km, style: radius|zone|rings|crosshair, label, color, at_word, exit}]` — D17 radius, D18 exclusion zone, D30 pulse rings, D31 crosshair.
- `lines: [{lat | lng, label, color, dashed, glow, at_word}]` — D12 parallels / meridians / date lines.
- `dots: [{points: [[lng, lat]…], cities_min_pop, bbox: [w, s, e, n], color, size, stagger_s, labels, at_word}]` — D10 dot swarm; `cities_min_pop` fills points from Natural Earth cities.
- route `curve: 0.2–0.5` — D21 arc lines (works with `arrow`).
- `layers: [{name: graticule|plates|rivers|lakes, color, at_word}]` — D13 / D14; files copied into build/geo by the resolver.
- `choropleth: {values: {ISO: n}, lo, hi, legend, at_word}` — D09.
- `timezones: {at_word, highlight: [-8]}` — D11 stripes + hour labels.
**Basemaps:** `parchment`, `light` (L06 minimal vector), `political` (L07 every country its own colour), `relief` (L08 ESRI shaded relief), `satellite`, `satellite_dark`, `dark`; `projection: globe` now sits on a starfield (L03).
**Text styles:**
- `word_swap` (D48): `text`, `strike_to`, `item_words: [swap word]`, `tone`.
- `acronym_geo` (D49): `text` "United Arab Emirates" — first letters light up.
- `typewriter` (D50): `text`, `highlight` words, `r` chars/sec.
- `reasons` (D51): `number`, `text`, `sub`.
- `chart` (D72): `shape` pie|bars|line, `values`, `items` labels, `defs` value labels, `traits` colours, `text` title.
- `title_card` (D96): `sub` year, `text` long official name, on the blueprint studio.
- `badge` (D84): `items` names, `codes` flags or `icons` build-relative image paths, initials otherwise; `shape: "tree"` = first badge on top with dotted links; `traits` ring colours; `points` [[name, x, y]] manual positions.
- `flag_char` (D81): `codes: [iso2]`, `emote` happy|angry|sad|shocked|look_right, `sub` bubble text, `item_words: [bubble word]`.
- `ui` (D97): `shape` alert (`text`, `sub`) | comments (`items`, `traits` usernames, `values` likes) | search (`text` types out).
- `fx` (D104–D108): `shape` flash | wipe | zoom_blur | spotlight (`point` [x, y], `r`, `text`) | iris.
- `science` (D93, purple studio L11): `shape` tilt (`r` degrees) | angle.
- `depth` (D90): `number` depth in m, `points` [[landmark, height_m, 0]…], `text` title.

### Device pack V2, batch 6 (2026-12-05) — test plan `projects/geo-device-pack-v2f/plan.json`
**Map:**
- `shapes: [{points: [[lng, lat]…], color, edge, opacity, glow, fog, label, at_word, exit}]` — D16 custom zones; D06 nested = several shapes, inner ones on later words.
- `grid: {bbox: [w, s, e, n], step, angle, color, at_word, dur_s}` — D15 street grid drawn line by line.
- `triangulate: {from: [lng, lat], to: [[lng, lat, "label"]…], unit: km|mi|both, color, at_word}` — D24 (distances computed).
- `forces: [{at: [lng, lat], dirs: [deg from north…], colors, labels, out, at_word}]` — D26 arrows pushing in (`out: true` pushes out).
**Text styles:**
- `curved_text` (D43): `text`, `r` radius (frac of W), `y2` arc degrees, `rot` turn from the top, `shape: "serif"`, `tone`.
- `checklist_geo` (D74): `text` title, `items`, `values` 1 = ✓ / 0 = ✗, `item_words`.
- `signpost` (D75): `shape` wood | road | shield, `text`, `sub`; x, y = foot of the post.
- `world_card` (D98): world on an ellipse card, `text` title, `sub` era label, `shape: "paper"`. Uses today's coastlines; real paleo positions need paleo data.
- `explosion` (D101): x, y, `size`.
- `page_curl` (D107): paper page with `text` / `sub` peels from the bottom-right; `r` = frames to hold flat first.
**Asset folders** for the asset-based devices: `library/geo_assets/*`; prompts are in GeoGlobeTales/ASSET_PROMPTS.md.

## Ref 10 devices (2026-12-06) — "The Entire Bible Drawn and Explained", J1–J31 in reference/DEVICE_CATALOG.md
Test plan: `projects/ref10-device-test/make_plan.py` (stills checked). Text styles:
- `shelf` (J1): `items: [{label, asset (icon on top), at_word}]`, optional `colors: ["#E53935", …]` (default rainbow), `size: "small"`; row drifts sideways. Default y 0.6.
- `shape` (J26): `number` = corners (3–12, default 5), `items` = corner labels (default 1…n), `text` = word in the middle, `r` = radius (0.22). Outline draws, numbers tick in.
- `subscribe` (J19): `text` = one line above our red SUBSCRIBE pill + bell; a cursor clicks it at +0.8 s and it turns grey. Default y 0.72. Our design only.
- `quiet` (J18 / J20): thin wide-spaced line; `tone: "dark"` on light backgrounds; `size: "small" | "big"`; `case: "mixed"` keeps case.
Text fields:
- `swap: "dissolve"` (J7 number ladder): when this text replaces one in the same spot, the old one fades out and this one fades in (instead of a cut).
- `hold_scenes: N` (J23): the block stays fixed, with no entrance, over the next N shots (emblems held while dimmed pictures cut behind; give those shots `focus` grey).
- `build: true` now also works on `stack` (J2): the black box grows word by word with the voice.
Layer fields:
- `tilt3d: [rotY, rotX]` (J9): 3D tilted picture card, e.g. `[22, 6]` left card, `[-22, 6]` right card; use with `style: "photo"`.
- `flip_to: {asset, at_word}` (J25): the card turns over and shows another picture.
- `echo: true` (J30): two dark lagging copies behind a moving prop (use with `motion: "shake" | "float"`).
- `poses` now also work on `role: "bg"` layers (J10 / J24): the picture swaps at words — inside a `clip` split half or a fixed card.
