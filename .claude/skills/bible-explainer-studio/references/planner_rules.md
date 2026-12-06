# Planner rules — sentence → scene (measured on the reference channel)

Exact JSON fields: `docs/PLAN_FORMAT.md`. Device list with examples: `reference/DEVICE_CATALOG.md`.
Targets: `reference/STYLE_PROFILE.md`. Their style is the base; ours adds depth, life and polish on top.

## 1. Segmenting
- One scene per sentence. A dialogue line is its own scene; a speaker change is always a new scene.
- Fragments (≤ 4 words) keep their own scene, a hold, `pause_after: 0.8` after a punch.
- Split sentences over ~22 words at ; : — "and / but / because / so". A list: one item per scene or a word stack.
- Every quoted verse: its own scene (verse card or plain page).
- Scene ids `s001…`, never renumbered.

## 2. The rhythm (the most important rule)
- **Hold one painting 10–40 s across 3–8 scenes**, changing the crop: `camera.frame` wide `{x,y,zoom:1}` →
  medium (zoom 1.5–1.8 on the subject) → close (2.2–3 on a face, hand, object) → back wide. Same `bg` asset,
  different crops = the reference's "one painting, many shots". New painting at a new place/time/idea.
- **Something new every 1–3 s.** Scenes of 6+ words need 2–3 timed events (text in, word swap, label, layer entrance,
  arrow, focus pull). Never a scene with only a background.
- Camera: push_in ≈ 28 %, hold/drift ≈ 44 %, pull_out ≈ 15 %, pan ≈ 13 %; `amount` 1.04–1.08. Cards hold.
- About **9–10 scene changes per minute** overall (journey 10–13, argument 7–9); the first 60 s faster.

## 3. Text (3.5–4.5 keyword titles per minute, each held 4–5 s, on the spoken word)
| Sentence has | Device |
|---|---|
| The key noun / idea | `keyword` (orange) on that word; add `sub` (1–3 lines) as the next phrases are spoken; `above` for a small lead-in |
| A sequence of near-synonyms (warped, mangled, cursed) | consecutive `keyword` at the same spot → automatic **word swap** |
| A negative / violent word (cursed, blood, death, withered) | `tone: red`; the climactic one `big_word` behind the character |
| A number | `number` or keyword with the number first ("**3,000** [YEARS AGO]") |
| A person's first appearance | `label` above them; main characters: `size: big` + `trait` |
| A place | small `keyword` (`size: small`) or `label` |
| A renamed place / person (Luz → Bethel) | two `label`s at the same spot |
| A question | `keyword` "WHY?" or `emote "?"`; or the presenter asks it |
| Shock / surprise | `emote "!"` over the head |
| Dialogue / a saying of Jesus | `bubble` near the speaker (types in); a crowd → several `size: small` bubbles; God speaking → `edge` bubble |
| A Hebrew/Greek word | library word study (`bg-builtin-library` + keyword `case: mixed` with `sub_tone: orange`), or a `dict` card on the grid with `original`, `translit`, `defs` |
| A quoted verse | `verse_card` beside the subject (x 0.3 / 0.7), or `plain` on `bg-builtin-bible_page`; `highlight` the key phrase; the old title fades |
| A correction ("not a sea — a river") | keyword with `exit: {type: strike}` + `strike_to` |
| A contrast | split screen (`clip`) + arrow, or two `stack`s, or `tiles` `shape: circle` |
| A recap of 2–4 things | `tiles` with labels popping on each word |
| A list / notes | torn `note` (handwritten lines) |
| Mixed-case phrases ("He Has Been / Sailing") | keyword `case: mixed` |
Never two text animations starting within 0.2 s. Keep titles out of the top-right (logo) corner.

## 4. Pictures and layers
- Characters slide in from the edge (`slide_l/slide_r`), props `rise` or `pop`, big objects `drop`, plants `grow`.
  Entrances land on the word that names them, never on frame 0 (except `cut`).
- When a hero prop arrives: `focus` (background blur 5–6, grey 0.5).
- Depth: a big blurred `fg` object or crowd from behind in ~1 of 6 scenes.
- Holy figures `aura`; God = crown symbol / light / hands, never a face; angels `ghost` or `aura`; the Spirit a dove + `fx-builtin-rays`.
- Grades: `dark` (grim), `night`, `fire` (temptation, anger, hell), `red` (bloodshed), `sepia` (despair), `spot`
  (alone), `glow`/GLORY (resolution). The cross and the darkest moment get the slowest pace.
- The talking character (`cast[speaker].asset`) bounces on its words automatically.
- **Stop-motion poses**: presenter and main characters carry `poses` (3–8 drawings of the same character); swap a pose
  every 1.5–3 s on meaning words (point on "this", think on "why", arms up on "suddenly"). This is the reference's
  puppet feel without a rig.
- **Argument devices**: `checklist` (accusations ticking), `numbered` (1 · 2 · 3 questions, `item_words`), `counter`
  (`to: 24000`, a big number counting up), label `traits[]` (stacked character tags), layer `cross: {at_word}` (red slash).

## 4b. Living scenes (Ref 5 motion study, 60 fps)
In the reference the picture is never a still painting: 70–80 % of the sea area moves, clouds drift ~1 % of the width
per second, boats bob and rock, walkers travel ~3.4 % of the width per second with a step bounce. So:
- **Water scenes**: put `fx-builtin-waves_back` behind the boat and `fx-builtin-waves_front` in front of it
  (`feet_y` = where the sea starts, ~0.6; `color: storm` for storms), boat layer `motion: boat` (or `boat_storm`),
  `fx-builtin-ripples` at the boat on calm water / rivers.
- **Sky**: `fx-builtin-clouds` (`feet_y` ≈ 0.1 = cloud height) on any open-sky scene; `color: storm` for dark clouds.
- **Storms**: `fx-builtin-rain` + `fx-builtin-lightning`, waves `color: storm`, grade `dark`.
- **Walking**: `motion: walk_r` / `walk_l` while a character travels; keep crowds and listeners on `idle_bob`.
- Code-drawn water is a stylised stand-in; for a painted look ask for a separate sea-band image and let it scroll.

## 5. Structure devices
- **Opening menu** (2026-12-05: every video opened with the same keyhole iris — the owner called it boring and bad).
  Pick ONE per video, set `meta.opening`, and never repeat the opening type of another project (`planfile.py` checks):
  `cold_open` (4 quick 1–1.5 s shots of the video's strongest later moments, then the title slam) ·
  `question_slam` (the key painting + the question as a `big_word` on word 1, hard camera push) ·
  `number_hook` (a `counter` or `compare` on frame 1: "12 LEGIONS", "700 YEARS") ·
  `myth_hook` (`myth_bible` on frame 1: what people think vs. what the text says) ·
  `pov_drop` (`pov` "YOU ARE HERE" on a wide painting with sound + weather) ·
  `quote_open` (the spoken line as a `quote_badge` over the speaker) ·
  `object_reveal` (one prop fills the frame — nail, coin, scroll — and the camera pulls out to the scene) ·
  `keyhole` (iris only, never `mask: circle` on scene 1; at most 1 video in 5).
  Frame 0 always shows a picture and a text arrives on the first word. `hud: false` on the opening.
- **Chapters** (each stop / case): `chapters[]` with `icon`; first scene of a chapter = journey `stops` header
  (last + next stop pictures, `number`) or a `chapter_title`; `transition_in: dissolve`; a new `music_segment`.
- **Presenter interrupt** every 1–2 min: a scene with `freeze_prev: true` and the presenter `slide_up`.
- **Frame character** (Henry etc.) returns every 3–5 min in the same room background.
- **Travel / time jump** between eras: `bg-builtin-speedlines` + character `motion: spin_away`, `hud: false`.
- **End**: last 15–20 s `fx-builtin-endscreen`, `exit_transition: iris_out`, `hud: false`.
- Transitions: ~90 % `cut`; `dissolve` at chapters; `flash` for a sudden break; `iris` for a flashback (opening only when meta.opening = keyhole).

## 6. Sound and music
- SFX are added automatically (pop on text, swoosh on rises, paper snap on verse cards, whoosh on world / chapter
  changes). Add plan SFX only for story moments: `thud` / `boom_low` on a reveal, `riser` (pre-roll) into a big
  reveal, `heartbeat`, `page_turn`, `typing`, `sparkle`.
- `music_segments`: one per chapter or mood change, about every 2.5 min; clear changes every 3–7 min. Moods:
  mystery, tension, reverent, somber, hopeful, epic, warm. Map: hook mystery · conflict tension · the cross somber ·
  heaven / resolution hopeful or reverent · climax epic · frame-character scenes warm.

## 7. Variety and honesty
- No `visual_type` twice in a row, max 2 of one type in any 5 scenes, none above 22 % of scenes.
- A world (colour mood) holds at least 3 scenes.
- 3–5 motifs (`motifs[]`) — the same object returning, the last time strongest.
- `qc.doubt_scenes`: name exactly the 2 scenes you are least sure about; `qc.warnings` for anything you bent.

## 8. Asset budget
25 min → about **200–230 images**: ~45–60 backgrounds (each reused for 3–8 crops), ~60–80 character poses,
~70–90 props. Reuse before making a new one; same character = same description (see image rules).
Code-drawn, no image needed: `bg-builtin-grid | bible_page | library | desk | night | glory | speedlines`,
`fx-builtin-spotlight | rays | halo | portal | endscreen`.


## Frame-study rules (8 new references, every frame, 2026-12-03) — read `docs/EDITING_STYLE_BIBLE.md` §6
- Keyword text `at_word` = the keyword itself. SFX on the cut. Cut mid-sentence at keywords.
- First 20 s: ≥4 different devices; text by 0.5 s; new element every 0.2–2 s.
- Full inventory = `reference/NEW_REFS_FRAME_STUDY.md` §5 (E1–E25, T1–T59, C1–C38, S1–S14). Per chapter use ≥2 E, ≥4 T,
  ≥3 C and ≥1 S device that is ✅ or 🎨; write them in the chapter's `qc.warnings` mix line.
- Entrances: mostly `rise`; tags tilted; pose swaps `ghost`. Split-screen holds ≤15 s with `focus` + label build.

## Layout safety rules (2026-12-04, from the user's review of the pilot: text/props out of frame, props switching too fast, overlaps)
Checked by `app/layout.py` (runs inside `app/resolve.py`; `python app/layout.py <project>` lists issues) and, after the
render, `scripts/render_qa.py <video>` (blank / black screens). Plans must already respect these, the fixer is a safety net:
1. **Nothing outside the frame**: every text box and prop fully inside a 2.5 % / 3.5 % margin AFTER the camera crop
   (`camera.frame.zoom` magnifies everything inside the painting). Only a character's bottom edge may be cut.
2. **No overlaps**: two texts on screen at the same time never share space; give each its own zone (top title zone
   y 0.12–0.22, side zones x 0.2 / 0.8, bottom zone y 0.78–0.88). A new text in the same zone replaces the old one.
3. **Nothing on faces**: no text, bubble, checklist or prop over a character's face (top 28 % of the figure). Put the
   title above the head or on the other side; bubbles beside the head with the tail pointing at the mouth.
4. **Readable speed**: a prop/character stays ≥ 0.8 s; never 3 things entering within 0.5 s (stagger ≥ 0.27 s);
   no pose swaps < 0.5 s apart; a whole shot ≥ 0.7 s.
5. **No empty boards**: on grid / page / glow / desk backgrounds the main element is visible within 0.27 s.

## Held shots, depth and motion (v3, 2026-12-04 — the user's review: "props show and vanish, too fast")
1. **Hold the shot, change inside it.** "Something new every 1–3 s" = a new element INSIDE a held shot, not a new shot.
   Group sentences: a scene with `"cont": true` continues the previous shot (same painting, layers stay, camera keeps
   moving). Target: painting held 4–6 s median (reference 5–11 s); only callback montages and fast lists are quicker.
2. **Props stay ≥ 1.5 s**; never re-enter an element that is already on screen (repeat it in the next sentence only to
   give it a pose change at that sentence's word).
3. **3–4 layers on every painting shot:** fx/ambient (clouds, rays, rain, stars, spotlight) · mid figures · hero ·
   support prop · blurred foreground (`role: fg`, big, cut by the frame) for depth.
4. **Script-driven motion everywhere a verb moves:** nailed → hammer shake; overturned → table shake + coins spin;
   shouted → crowd shake; arrested at night → rain + lightning + torches sway; darkness → lightning + clouds;
   washed → ripples; rolled away → stone spin_away; alive → float + glow; walked → walk_r/l. ≥ 3 moving/weather layers
   per chapter (`app/layout.py` fails the plan otherwise).
5. **Labels under props** (V1 "MORE WEALTH"): a list = props dropping in one by one in ONE shot, each with its label under it.
6. Pose changes go in the sentence that contains their word (an `at_word` from another sentence fires at frame 0).

## Our signature (our own devices — pick the ones THIS topic needs; at most 2.5 per minute, one card per shot)
1. **Place + time anchors:** `date_stamp` at every time jump; `map_inset` with a route when people move between places.
2. **Bible clock:** for any story told over hours/days, a `clock` that returns at each chapter (tension, timeline).
3. **Original-language morph:** every key Hebrew/Greek word = `morph` (original glows → English stamps in).
4. **Viewer choice:** 1–2 `choice` moments per video ("What would YOU choose?") at the story's real decision points.
5. **Mascot:** our oil-lamp `mascot` reacts once per chapter (wow / sad / scared / happy / think), never over a face.
6. **Storm kit:** at the darkest moment: rain + lightning + thunder → a short dark beat (dip_black) → `fx-builtin-dawn` + rays + choir.
7. **Recap cards:** a `recap` of 3 cards before the final call (save-worthy for Shorts/Reels).
8. **Golden thread:** every prophecy → fulfilment = `golden_thread` (OT card, gold thread, NT card lights up). ≥ 1 per video.
9. **Movie vs Bible:** when the script corrects a popular idea = `myth_bible` (red X on the myth, the Bible card slides in).
10. **Then vs today:** an ancient size, crowd, sum or time = `compare` (two bars to scale + the modern thing), not a plain number.
11. **Evidence cabinet:** an archaeological find = `artifact` (museum case, spotlight, plaque "CONFIRMS: <verse>").
12. **Guess, then reveal:** 1–2 per video = `guess` (question, 3-2-1 "pause and guess", answer stamps in).
13. **POV:** once per chapter at a big moment = `pov` overlay ("JERUSALEM · AD 33" / "You are in the crowd") on a deep shot.
14. **Hidden lamp:** one tiny `hidden_lamp` per video in a quiet corner of a painting; near the end ask "Where did you spot the lamp?".
15. **Original-language voice:** a key `morph` carries `say` (pronunciation clip, `app/say_word.py`, paid — ask first).
16. **Audio logo: REMOVED** (user 2026-12-04: the shofar is not wanted). Never add it; `audio_logo` stays off.

**Pace comes first (pace-and-layers):** every device above sits ON a held shot (median shot ≥ 4 s, 3–4 layers). Card
devices (golden_thread, myth_bible, compare, artifact, guess) go on a painting — their see-through scrim keeps the
layers visible — and stay up ≥ 4–5 s (`app/layout.py` fails them otherwise). Never place one in a 2-second shot.

**Variety is checked, not hoped for** (`app/planfile.py` fails the plan): `keyword` ≤ 25 % of all texts; the same device
at most 2 times in a row (labels exempt, a stack in one scene counts once); ≥ 5 kinds of device per chapter; ≥ 6
different signature devices only in videos of 10+ minutes — short videos use fewer (max 2.5 per minute). The v3 plan used `keyword` for 31 of 91 texts and no signature device at all.


## Taste rules (2026-12-05 review — the owner called an agent's video "bekar"; all of these are now checked)
- **Your own structure.** Never copy another plan's device order or on-screen lines (no "Good question!" mascot on every
  video). Read the topic, find ITS strongest 3–4 moments, and build the video around them. `planfile.py` fails a plan
  whose device order is ≥ 60 % like another project's.
- **Fewer, bigger devices.** Signature devices at most 2.5 per minute (min 3) and only ONE card device per shot
  (golden_thread, myth_bible, compare, artifact, guess, choice, recap, map_inset, clock, pov). A 1-minute video with 13
  signature devices looked like a checklist, not a story.
- **Max 3 texts on screen at once** (all labels = 1, a stack = 1). The layout fix makes the oldest leave.
- **Cards never cover a face.** Characters under a card fade out while it is up (layout fix) — so plan card moments on
  a painting without the hero's face in the middle, or let the hero leave first.
- **Figures don't cover each other's faces** (soldiers in front of Jesus): put the crowd beside the hero, not on him.
- **Camera:** one move for at most half of the shots — mix push_in, pull_out, pan_lr, pan_rl, tilt_up and crops.
- **Clouds in the sky** (`feet_y` ≈ 0.1), never on the ground.
- **The logo corner stays empty** (no prop or text inside the channel logo's box; the layout fix moves them).
- **No dead air:** a text stays until the next one arrives; a painting never sits empty after a cut.
- **The end can be read:** a last `recap` / `choice` needs `pause_after` ≥ 3 on the last scene.

## Ref 10 rules (2026-12-06, first 3 min of "The Entire Bible Drawn and Explained") — `docs/EDITING_STYLE_BIBLE.md` §9
- Overview / list topics: open with category shelf (J1) + word-by-word title (J2) + number ladder (J7); `meta.opening` = `number_hook`.
- One colour + one icon per category, kept all video; chapter card washed in that colour (J31).
- Chapter intro chain: section word (J20) → count circle (J21) → theme emblems (J22) → held emblems over a 1-s montage (J23) or swapping split (J24).
- Use converging arrows (J12), meaning shapes (J26), zoom into a card (J27), book trail map (J28) where the topic needs them — not all at once (Taste rules still apply).
