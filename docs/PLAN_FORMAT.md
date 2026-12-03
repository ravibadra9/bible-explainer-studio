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
