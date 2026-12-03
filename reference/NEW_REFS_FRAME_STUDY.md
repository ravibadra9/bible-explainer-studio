# New references — true frame-by-frame study (2026-12-03)

8 videos from the "Bible Animations" channel in `reference/New folder/` (V1–V9; `1 (4).mp4` = Ref 5, skipped).
About 9.5 hours, ~1 million frames. **Every frame** was read (not sampled). Tools: `scripts/fbf_pass.py` (per frame:
cut score, camera fit, local change, sharpness, text colours), `scripts/fbf_summary.py` (cuts, transitions, camera
per shot, pops, rack focus, text, sound sync per frame, voice sync via transcript), `scripts/fbf_table.py`,
`scripts/grid_range.py`. Data + review strips: `reference/study_new/V*/` (`summary.json`, `opening_timeline.txt`,
`events.csv`, `strip_opening/transitions/pops/slides/text.jpg`). All strips were checked by eye; numbers that the eye
showed to be wrong are noted.

| V | topic (seen) | min |
|---|---|---|
| V1 | King Solomon (most successful to ever live) | 41 |
| V2 | long "whole Bible" compilation | 140 |
| V3 | long compilation (Pentateuch etc.) | 202 |
| V5 | Jonah / fear of God + kings map | 48 |
| V6 | Saul & Samuel / David (cinematic, letterbox, has a sponsor ad) | 50 |
| V7 | Jacob (arcs, masterpiece) | 36 |
| V8 | Why does God allow suffering (argument) | 16 |
| V9 | Noah (600-year-old man building a ship) | 36 |

## 1. Numbers (per frame, whole video)

| V | cuts/min | shot median s | camera still % | rack-focus/min | new things/min | gap median s | wpm | text vs spoken word | sound hit vs cut | pause vs speech | cut on sentence end |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 8.5 | 4.9 | 27 | 6.1 | 21.8 | 0.8 | 162 | 0.00 s | 0 f | −9.2 dB | 11 % |
| V2 | 4.4 | 11.1 | 21 | 3.7 | 12.5 | 3.0 | 160 | 0.00 s | +1 f | −9.4 dB | 7 % |
| V5 | 7.8 | 6.1 | 41 | 3.2 | 14.2 | 2.9 | 155 | 0.00 s | 0 f | −8.8 dB | 2 % |
| V6 | 5.2 | 9.8 | 7 | 1.7 | 7.8 | 5.0 | 180 | 0.00 s | +2 f | −7.8 dB | 13 % |
| V7 | 3.3 | 10.4 | 16 | 6.3 | 13.9 | 2.0 | 177 | +0.06 s | 0 f | −4.6 dB | 18 % |
| V8 | 6.9 | 6.6 | 26 | 7.2 | 23.9 | 1.0 | 160 | 0.00 s | +1 f | −6.2 dB | 9 % |
| V9 | 4.3 | 10.9 | 28 | 3.7 | 11.4 | 3.4 | 153 | 0.00 s | 0 f | −10.8 dB | 9 % |
| V3 | 6.9 | 6.5 | 26 | 4.6 | 15.5 | 2.8 | 165 | −0.02 s | +1 f | −12.0 dB | 4 % |

"Camera still %" counts shots with no camera move; the strips show that most of these still have something
moving inside (a rise, a rack focus, a drifting cloud). Our rule "camera never still" stays: we are stricter on purpose.
Pops/min is undercounted (small character motion is not a "pop"); trust the strips for entrance style.
V6 includes a real-footage sponsor ad (≈4:40–5:30): its numbers are a little low.

### What the numbers say (locked findings)
1. **Keyword text lands on the spoken word**: median 0.00 s, 80 % within ±0.2 s, in every video.
   → plan: `at_word` = the keyword itself, never the sentence start.
2. **Sound hit 0–2 frames after the cut** (V8: 60 of 112 cuts at +1 f). The high band dips ~6 dB in the 10 frames
   **before** a cut (a tiny breath), then the hit. → SFX `at` = cut frame; leave ~0.3 s air before big hits.
3. **Cuts fall mid-sentence, on keywords** (only 2–18 % at a sentence end; ~0.7 cuts per sentence).
   → don't cut only at sentence boundaries; split long sentences at their keyword.
4. **Voice 153–180 wpm** (our 180 is the top end; fine). Pauses drop 5–11 dB → music stays low, never swells into gaps.
5. **Pace has two modes**: short argument videos (V1, V8) ≈ 22–24 new things/min, gap median ≤1 s; long story
   compilations (V2, V9) ≈ 11–13/min. Our videos follow the **fast mode** (user rule: something new every 1–3 s).
6. **Motion blur on every fast move**: 50–82 % of non-hard transitions and 15–30 % of pops show a clear blur dip.

## 2. Devices seen frame by frame (new or sharper than before)
Status: ✅ engine has it (plan field) · ⏳ to build in the engine.

| # | Device (frame-exact) | Seen | Plan field / status |
|---|---|---|---|
| I1 | **Motion blur on every fast move** — entrances, whips, slams are blurred for 2–4 frames, then sharp | all | ⏳ engine: blur along motion when speed > ~2 % frame/frame |
| I2 | **Defocus transition**: whole shot blurs out over ~12–15 f → hard cut → new shot blurs in over ~10 f | V8 (many), V1, V7 | ✅ `transition_in: defocus` |
| I3 | **Rack focus inside a shot**: blurred labels/background sharpen (or blur) while the camera drifts — keeps a long hold alive | V8 split-screen 20 s, V1, V7 | ✅ `focus {bg_blur, bg_grey}` (blur→sharp direction ⏳) |
| I4 | **Slide-down push transition**: new scene slides over the old one in ~6 f with blur | V8 0:04 | ⏳ `transition_in: slide_down` (layer slides ✅) |
| I5 | **Whip zoom into a card/object used as a cut** (~6 f, blur) and whip zoom-out | V8, V5 whale | ✅ `whip` (blur ⏳) |
| I6 | **Big word slam**: huge orange text with radial zoom blur in 2 f, background darkens + blurs behind | V8 "AT THE SAME TIME" | ✅ `big_word` + `focus` (zoom blur ⏳) |
| I7 | **Giant title scale-down from oversize** in 2 f, small word above ("KING / SOLOMON") | V1 0:00.2 | ✅ `chapter_title` (oversize start ⏳) |
| I8 | **Title behind the character** (depth layering: text sits behind the figure) | V7 "JACOB" | ⏳ `text.layer: behind` |
| I9 | **Word-by-word tagline** ("MOST SUCCESSFUL TO EVER LIVE", "CHANGE HUMANITY FOREVER") and **typewriter letters** ("POLITICS") | V1, V9, V7 | ⏳ `text.reveal: word / letter` |
| I10 | **Count-up digits** 6 → 60 → 600 + small subline "YEAR OLD MAN" | V9 0:01 | ✅ `counter` |
| I11 | **Two-line lower title**: big orange line + small white subline ("BECOME ATHEISTS / Turning away from God!") | V8 0:07 | ✅ `stack` |
| I12 | **Black caption bar** at the bottom with orange text | V8 | ⏳ text style `caption_bar` |
| I13 | **Tilted black tag** flies in from off-screen, ~5° tilt, blur, 7 f ease-out | V1 "Judah" | ✅ `label` (tilt ⏳) |
| I14 | **Word cloud of tags** around a character (FALSELY TRIED, BEATEN, MOCKED…), one per spoken word | V8 13:24 | ✅ several `label` on word cues |
| I15 | **List build**: icon + black label pairs pop ~2 s apart (MORE WEALTH / WIVES / POWER) | V1 0:05 | ✅ `checklist` / props + label |
| I16 | **#1–#4 black tiles** pop 0.2 s apart from the edges | V8 0:04 | ✅ `tiles` / `numbered` |
| I17 | **Rise from the bottom with blur, 4–5 f** — the main entrance for presenter, picture cards, crosses, props | all | ✅ `enter: rise` (blur ⏳) |
| I18 | **Pose change = 4 f ghost dissolve** (both poses visible for a moment) | V8, V5 | ✅ pose swap with `enter: ghost`/`fade` |
| I19 | **Presenter peeks in** from the top / side edge, giant head | V8 0:12 | ✅ `enter: peek` |
| I20 | **Speech bubble fades in** next to a figure | V8, V6 | ✅ `bubble` |
| I21 | **Curved arrow draws itself** from one figure to another (David → Solomon) + small name label | V1 0:14 | ✅ `arrow` + `draw` |
| I22 | **Black name tag on the chest** of each character (SAUL, SAMUEL) | V6 | ✅ `label` |
| I23 | **Split-screen comparison** (Moral Evil / Natural Evil; Pagan fear / Holy fear) held 15–20 s with rack focus and drift | V8, V5 | ✅ `clip` split + `focus` |
| I24 | **Slanted panels**: 3 diagonal strips with circled 1 2 3; START / END panels wipe sideways | V9 0:14 | ⏳ `clip` slanted (`clip_skew`) |
| I25 | **Graph-paper board** with framed picture cards and verse cards (PROVERBS 9:10) | V5, V7 | ✅ `bg-builtin-grid` + `card` + `verse_card` |
| I26 | **Roadmap of arcs** (yellow cards, map pins, blue connectors), camera travels along it | V7 0:00 | ✅ `roadmap` |
| I27 | **Frame-in-frame**: crowd from behind watching a framed picture, ray-burst background, title above | V7 0:09 | ✅ fg layer + `bg-builtin-speedlines` (+ frame card) |
| I28 | **White flash 3–8 f → white silhouette → colour/line fills in** ("power reveal") | V7 1:29, 23:20 | ✅ `flash` + `silhouette` (fill-in ⏳) |
| I29 | **Dip to black** at chapter ends / mood drops | V5, V7 | ✅ `transition_in: dip_black` |
| I30 | **Blurred foreground layer** (palm leaves, crowd heads) drifting faster than the scene (parallax) | V5, V7 | ✅ fg layer |
| I31 | **Cinematic letterbox + slow cold open** (15 s candle + floating light dots, then dissolve) for serious story videos | V6 | ⏳ `meta.letterbox` (use rarely; user wants the fast opening) |
| I32 | **Big orange chapter number** in a corner | V5 | ✅ chapter HUD |
| I33 | **Background slowly darkens** under a title / question ("Why does GOD ALLOW suffering?" two-tone) | V8 | ✅ `focus.bg_grey` |

## 3. Opening recipes (first 24 s, every 6th frame, checked by eye)
- **V8 (argument)**: 0.2 s card zooms out of blur → cards slide in one by one → white-on-black label at 0.8 s →
  2.6 s big word slam → 4.0 s slide-down to new scene, 4 tiles pop 0.2 s apart → 7.0 s two-line lower title →
  12 s defocus transition, bubble + presenter peek → 22.4 s blur out, crosses rise over a crowd.
- **V1 (person)**: 0.2 s giant name title slam + small "KING" → character rises behind → tagline word by word →
  4.6 s hard cut to board, card grows, list build (3 items, 2 s apart) → 13 s bright scene, "THE 10TH SON",
  arrow draws from father → presenter alone ~5 s → slide to "SECRET".
- **V7 (story)**: roadmap with arcs and pins (camera travels) → name title behind character → frame-in-frame
  "MASTERPIECE" → fast whip → typewriter "POLITICS" → white-out to desert → silhouettes → presenter rises.
- **V9 (story)**: count-up "600 / YEAR OLD MAN" → two-line "BUILDING A SHIP" → "WHY?" + presenter rises →
  "CHANGE HUMANITY FOREVER" word by word → slanted 1-2-3 panels → START / END panels.
- **V6 (cinematic)**: 15 s slow candle cold open → dissolve into characters with name tags. (Slowest; not our model.)

Common rule: **text on screen by 0.2–0.8 s**, a new element every 0.2–2 s in the first 20 s, at least 4 different
devices in the first 20 s (title slam, list/tiles, lower title, transition type change).

## 4. Do NOT copy
Their bowl/crown-head characters, the "BIBLE ANIMATIONS" logo sting, the real-footage sponsor ad, stock photos of
real people (V7 "THERAPY" collage), their music. We copy the *editing*, never the art.


## 5. FULL device inventory — every shot of V1, V6, V7, V8, V9 and every 3rd shot of V2, V3, V5 (2026-12-04)
Sheets: `reference/study_new/V*/shots/shots_NN.jpg` (each shot = 2 frames, 25 % and 85 % in). ~170 distinct devices.
Type: **E** engine motion/transition · **T** text/graphic template (engine draws) · **C** composition/art (image prompt +
layer layout) · **S** structure/framework (script + plan). Status: ✅ engine/plan can do it now · ⏳ engine to build ·
🎨 = only needs the right image prompt + layout (no engine work).

### E — motion and transitions
| # | Device | Seen | Status |
|---|---|---|---|
| E1 | Motion blur on every fast move (2–4 f) | all | ✅ automatic (batch 1) |
| E2 | Defocus transition: blur out ~12 f → cut → blur in ~10 f | V8, V1, V7 | ✅ `transition_in: defocus` |
| E3 | Rack focus inside a shot (labels/bg blur ↔ sharp) | all | ✅ `focus` (to-sharp ⏳) |
| E4 | Slide-down / push scene transition with blur (6 f) | V8 | ✅ `transition_in: slide_down` |
| E5 | Whip zoom into a card / object as the cut; whip zoom out | V8, V5 | ✅ `whip` |
| E6 | White flash 3–8 f → white silhouette → colour fill | V7 | ✅ flash + `silhouette` + `fill_at` |
| E7 | Dip to black / pure black beat 1–2.6 s between sections | V5, V7, V9 | ✅ `transition_in: dip_black` |
| E8 | Dissolve (pose swap 4 f; chapter 12 f) | all | ✅ |
| E9 | Rise from bottom 4–5 f (main entrance) | all | ✅ `rise` |
| E10 | Peek in from frame edge (presenter head, God's hand, giant finger) | V8, V1, V7 | ✅ `peek` |
| E11 | Tilted tag flies in from off-screen, settles at ~5° | V1, V7 | ✅ text `anim: fly_l / fly_r` |
| E12 | Fast list montage: 5 images × 1.2 s in the same mask (porthole), then replayed faster | V8 | ✅ (scenes ≥1.2 s + `mask: circle`) |
| E13 | Quick replay / callback montage of earlier shots 1.2 s each | V8, V7 | ✅ (reuse assets) |
| E14 | Camera travels along a roadmap / timeline | V7, V1 | ✅ `roadmap` + pan |
| E15 | Magnifier circle sweeping over a crowd/scene | V7, V3 | ✅ scene `lens` |
| E16 | X-ray / cut-away circle inset (twins in womb) | V7 | 🎨 + `mask: circle` |
| E17 | Character colour state change (white → red/orange when angry/sinful) | V5, V3, V7 | ✅ layer `tint {color, at_word}` |
| E18 | Ghost glow (Spirit on someone), oil drop falling | V6 | ✅ `ghost`/`aura` + fx |
| E19 | Pixelate / mosaic censor over a figure | V2 | ✅ layer `pixelate` |
| E20 | Light beam from above onto a figure | V9, V2 | ✅ grade `spot` / 🎨 |
| E21 | Letterbox cinematic bars + slow cold open | V6 | ✅ `meta.letterbox` |
| E22 | Pause icon freeze ("II" over the frame) | V1 | ✅ `pause` |
| E23 | Gauge / bar fills like liquid (OFFERING vs NET WORTH) | V1 | ✅ `bars` |
| E24 | Padlock locks / unlocks | V9, V5 | 🎨 two poses + `ghost` swap |
| E25 | Dice / lots thrown by a giant hand, red X stamped on pictures | V5 | ✅ prop + `cross` |

### T — text and graphic templates
| # | Device | Seen | Status |
|---|---|---|---|
| T1 | Orange keyword title (3D) on the spoken word | all | ✅ `keyword` |
| T2 | Two-tone title: small white kicker + big orange line ("DESTROY / EVERYTHING", "KING / SOLOMON") | all | ✅ `above` / `[white]` words |
| T3 | Word-by-word build ("CHANGE HUMANITY FOREVER") | V9, V1 | ✅ `build` |
| T4 | Typewriter letters ("POLITICS") | V7 | ✅ `anim: type` |
| T5 | Big word slam with zoom blur | V8 | ✅ `slam` |
| T6 | Giant title scaling down from oversize | V1 | ✅ `anim: slam_big` |
| T7 | Title behind the character | V7, V6, V1 | ✅ `behind` |
| T8 | Count-up number + small unit line ("600 / YEAR OLD MAN", "40,000 Stalls") | V9, V1 | ✅ `counter` |
| T9 | Big stat over a framed picture ("120,000" sheep) | V1 | ✅ `number` + photo layer |
| T10 | Black tag labels: name tag on chest, group labels over crowds, age tags | all | ✅ `label` |
| T11 | Tag with a pointer line to an object ("SLING", "5 SMOOTH STONES") | V6 | ✅ `label` + `point` |
| T12 | Tag stack building beside a figure (HUNGER/THIRST/TIREDNESS; THE PRINCE/THE HEIR…) | V8, V6, V9 | ✅ `stack` |
| T13 | Word cloud of tags around a figure | V8 | ✅ several `label` |
| T14 | Word orbit: words on a dashed circle around a figure (Steal/Run/Cheat) | V7 | ✅ `orbit` |
| T15 | Two trait words in two styles at two figures ("FRIENDLY WARM" vs "Crooked Deceptive") | V7 | ✅ two `keyword` (`case: mixed`) |
| T16 | Black caption bar / lower third with orange text; green lower-third with verse ref | V8, V1 | ✅ `caption_bar` |
| T17 | Question bar pinned at the top of a board ("Why does God allow…?") | V8 | ✅ `caption_bar edge: top` |
| T18 | Quote in quotes, two-tone ("Because he doesn't have the power…") | V8 | ✅ `keyword case mixed` |
| T19 | Quote badge in big white quotes on black ("Throw me overboard!") | V5 | ✅ `quote_badge` |
| T20 | Verse page: big ref heading + verse text on paper/parchment | all | ✅ `verse_card plain` |
| T21 | Small peach verse note card bottom-left | V6 | ✅ `verse_card` side (small ⏳) |
| T22 | Word-study card: original word on orange tag + definition note + English meaning tag ("chamas" → VIOLENCE) | V9, V2 | ✅ `word_study` |
| T23 | Original-script line with translation (Hebrew) | V5 | ✅ `dict.original` |
| T24 | Word equation ("ילד ≠ fathered", "= great-great-grandfather") | V2 | ✅ `equation` |
| T25 | Branch diagram: one word → two dashed branches (DESTROYED / RENEWED) | V5 | ✅ `branch` |
| T26 | Definition card next to a person ("Theodicy / Gottfried Leibniz 1710 / Greek / 'the vindication of God'") | V8 | ✅ `dict` + `label` |
| T27 | Acronym tiles S-A-F-E: each letter full-screen tile + word, then the row with words under | V8 | ✅ `acronym` (+ `focus`) |
| T28 | Numbered tiles grid filling 1…9 under a header ("Good use of money") | V1 | ✅ `count_tiles` |
| T29 | #1–#4 black tiles popping from the corners | V8 | ✅ `tiles` |
| T30 | Numbered list with coloured circles (TOLERATED / ACCOMMODATED / PARTICIPATED) | V1 | ✅ `numbered` |
| T31 | Checklist with green ticks | V9 | ✅ `checklist` |
| T32 | DAY 1–7 orange tags + words (schedule) | V2 | ✅ `numbered shape: tag` |
| T33 | Evidence slide template: header bar + big number + black title bar + text + orange ref | V9 | ✅ `evidence` |
| T34 | Speech bubble (typing), thought bubble with an image inside | all | ✅ `bubble` (image bubble ⏳) |
| T35 | "SOMEWHERE…" / time-place card on black | V9 | ✅ `keyword` on black bg |
| T36 | Asterisk joke text ("COULD HAVE*") | V9 | ✅ keyword |
| T37 | Strike-through + correction ("Earned" ✗ → Grace) | V7 | ✅ `exit: strike` |
| T38 | SUBSCRIBE / PRAY call-to-action pop | V1, V2 | ✅ `keyword` + prop |
| T39 | Chapter title card on black, red text + "CHAPTER n" | V6 | ✅ `chapter_title` (red/black ⏳) |
| T40 | Full-screen chapter card on gradient "POWER 1" (thin font) | V1 | ✅ `chapter_card` |
| T41 | Big orange chapter number in a corner | V5 | ✅ HUD |
| T42 | Measurement callout with arrows ("15 CUBITS = 22 feet") | V9 | ✅ `measure` |
| T43 | Place label swap ("ARARAT" → "ARMENIA"); river labels on a map | V9 | ✅ label swap |
| T44 | Name + meaning ("JUDAH (PRAISE)", "YESHUA (Yahweh Saves)") | V7 | ✅ `label` + `trait` |
| T45 | Literary-term tag tilted ("DRAMATIC IRONY") | V5 | ✅ `label rot` |
| T46 | Before/after captions under tilted recap cards ("He used to love the Lord / Now loves the wrong women") | V1 | ✅ photo layer + `stack` |
| T47 | Answer reveal tilted ("Yes. He had.") | V1 | ✅ keyword `rot` |
| T48 | Pros / cons tag columns either side of a figure | V2 | ✅ two `stack` |
| T49 | Section tracker lower third ("BLOCK 1: 1–8:26 (Who is Jesus?)") + block progress bar | V3 | ✅ `progress` |
| T50 | Rainbow book-section bars (Law/History/Poetry/Prophets…) + "31,102 VERSES" | V3 | ✅ `bible_map` |
| T51 | Chapter-map board, neon cards, current one lit ("CHAPTER 1 THE DESERTER…") | V5 | ✅ `roadmap`/`stops` (board style ⏳) |
| T52 | Sticky-note framework (POWER 1 / MONEY 2 / LOVE 3) on a ladder, returns each chapter | V1 | ✅ `sticky` |
| T53 | Wooden ruler timeline with year counter ("7 YEARS → 20 YEARS") | V7 | ✅ `ruler` |
| T54 | Globe with "YOU" and a dotted route to a pin; West→East distance line | V5 | ✅ `distance` + connector route |
| T55 | Statement cards on a wooden board, colour-coded with icons, recurring (callback board) | V8 | 🎨 + `tiles`/labels |
| T56 | Cards joined by lines in a ring (paradox cycle) | V8 | ✅ connectors |
| T57 | "VIEW 1 / VIEW 2 / VIEW 3" kicker framework + final stacked recap | V9 | ✅ `keyword above` + `stack` |
| T58 | Mind-map web: glowing circle with orbiting icons + lines ("ANCIENT WORLD") | V2 | ✅ connectors (🎨) |
| T59 | Pyramid / triangle hierarchy diagram | V3 | ✅ `pyramid` |

### C — composition and art ideas (image prompt + layout; no engine work)
C1 one painting, many crops · C2 over-the-shoulder giant back-of-head foreground (V6 uses it in most shots) ·
C3 God's giant hand framing from the edge / pointing at the viewer · C4 split-screen comparison held 15–20 s ·
C5 vertical panel lineup with name headers (4 wives) and greyed inactive side · C6 slanted 3-strip triptych (✅ layer `clip` + `skew`) ·
C7 3 framed vertical panels recap (Became Human / Limited by / Embraced Pain) · C8 parallel panels same composition
(Genesis 1 vs 7) · C9 "PARADOX | SOLUTION", "Before | After the fall", "WISE | UNWISE" full-screen colour halves ·
C10 frame-in-frame: crowd from behind watching a framed picture / TV with ratings · C11 museum "ART PIECE" frame on a wall ·
C12 artist's hand drawing with a marker on a printed frame on a wooden desk (V7, very frequent) · C13 polaroids scattered
on the desk (recap) · C14 scribe at a desk with an oil lamp + floating icon row (V9 narrator device) · C15 marionette strings
on characters · C16 chess pieces moved by a giant red hand · C17 bow framing the cross (visual pun) · C18 ball of yarn world ·
C19 "YOU" viewer avatar (with sunglasses) in scenes / in front of a thumbnail wall · C20 red solid villain figure (Satan) ·
C21 statue / bowl characters in huge repeating crowds and armies · C22 isometric temple plan / architectural model ·
C23 library hallway / many doors = options · C24 stage with curtains · C25 globe from space with incoming arrows ·
C26 hand holding a model over a 3D wire grid on black ("STORY VIEW") · C27 phone / laptop mockup showing a picture ·
C28 parchment scroll list · C29 rainbow arc over items · C30 gravestone, lightning bolt between two people (conflict) ·
C31 giant face extreme close-up with a quoted word · C32 colour-patterned background per chapter (teal / green / blue /
purple icon pattern) · C33 whole section in one tint (teal world) · C34 grey B/W flashback · C35 blurred foreground
leaves/heads (parallax) · C36 speed-line / ray-burst background for hero moments · C37 running-gag mascot (red koala) and a
personal aside (flag) — **ours must be our own mascot** · C38 real portraits (scientists) — **we draw them, no photos**.

### S — structure and frameworks (script + plan)
S1 hook statement on dark ("NOT FOR THE REASONS YOU PROBABLY THINK") · S2 numbered statements board that returns as a
callback · S3 acronym framework (S-A-F-E) built letter by letter through the video · S4 phase/sticky framework that marks
every chapter · S5 VIEW 1/2/3 compare-and-recap · S6 numbered evidence slides with one template · S7 word studies (original
word → meaning → link to "YOU") · S8 myth comparison lineup (Atrahasis / Gilgamesh / Genesis) · S9 quick callback montage
before the conclusion · S10 final CTA: God's hand points at the viewer + tilted tag ("IN HIS NAME") · S11 chapter map shown
again at each chapter with the current one lit · S12 "YOU" questions to the viewer ("Is this costing me anything?") ·
S13 black beats (1–2 s) before a big turn · S14 sponsor / donate segments — **skip in ours**.
