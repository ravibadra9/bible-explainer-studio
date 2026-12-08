# Device catalogue — Ref 1 watched minute by minute (32 min, 1 frame per second, 2026-12-03)

Source strips: `reference/analysis_Ref1/minutes/min_00.jpg … min_32.jpg`. "How often" is counted from the strips
(roughly; per 30 minutes). Status: ✅ engine has it · 🆕 built in this pass · ⏳ later.

## A. Shots and camera
| # | Device | Seen at | How often | Status |
|---|---|---|---|---|
| A1 | **One painting, many shots**: cut between the wide view and tight crops of the same illustration (crop on a face, on the serpent, on a hand) | 2:12, 2:55, 13:44, 16:26, 17:37 … | every scene set; 3–8 crops per painting | 🆕 `camera.frame` |
| A2 | Slow push / pull / pan on every shot, never fully still | everywhere | ~100 % | ✅ |
| A3 | Very wide panorama with a slow sideways pan | 18:24, 23:40 | 4–6 | ✅ pan_lr |
| A4 | Over-the-shoulder: big blurred person or hand in the foreground | 8:23, 15:24, 16:01 | ~15 | ✅ fg layer |
| A5 | Crowd seen from behind in the foreground looking at the subject | 16:06, 17:11, 18:17 | ~10 | ✅ fg layer |
| A6 | Big foreground branch / object framing the shot | 13:44, 14:41, 20:24 | ~15 | ✅ fg layer |
| A7 | Extreme close-up of a face or object (hand + nail, apple) | 23:27, 27:22, 30:47 | ~10 | ✅ shot close + frame |

## B. Text
| # | Device | Seen at | How often | Status |
|---|---|---|---|---|
| B1 | Orange keyword, outline + 3D, on dark box | everywhere | 4–6 per minute | ✅ |
| B2 | **Small line above or below the big word** ("Sprouted / ALMONDS", "TREES / perspective") | 0:03, 12:09, 28:51, 31:06 | ~60 | 🆕 `above`, `sub` |
| B3 | **Word swaps in the same spot** (WARPED→MANGLED→FRUIT, LAMPS→LANTERNS→TORCHES, ARRESTED→COURT→ILLEGAL TRIAL) | 2:07, 21:27, 23:32 | ~25 | 🆕 auto replace |
| B4 | **Title builds word by word with the voice** ("CAUGHT in a" → "CURSE") | 9:24, 21:59 | ~20 | 🆕 `build` |
| B5 | Subtitle line swaps under a fixed title ("WALKED / 3 days" → "/ to his DEATH") | 7:00, 9:49 | ~15 | 🆕 via B3 on `stack` |
| B6 | Stack grows to 2–3 lines ("CHERUBIM / Protecting Humans / from SIN") | 4:42, 17:04 | ~25 | ✅ stack |
| B7 | **Red keyword for negative words** (WITHERED, BLOOD, DOUBTS, LIFELESS, CURSE) | 16:19, 20:03, 24:17, 27:06 | ~20 | 🆕 `tone: red` |
| B8 | Question keywords ("WHY?", "TANTRUM?", "COURAGE?") | 9:05, 16:24, 16:27 | ~10 | ✅ |
| B9 | Two words placed left and right of the subject ("MAN" ← → "WOOD") | 24:47 | ~5 | ✅ x/y |
| B10 | **Word shatters into pieces**, replaced by its opposite (CURSE → HEALING) | 27:08 | ~3 | 🆕 `exit: shatter` |
| B11 | Small place title ("NEW YORK", "GARDEN OF EDEN", "LUZ") | 1:03, 1:39, 13:52 | ~15 | ✅ keyword small / label |
| B12 | Name label above a person; **big name intro + trait tag** ("TIM" + "Super Smart Bible Nerd") | 0:59, 5:04, 5:11 | ~40 | 🆕 `trait` |
| B13 | **Label renames itself** (LUZ→BETHEL, JACOB→ISRAEL) | 14:00–14:09 | ~4 | 🆕 via B3 on `label` |
| B14 | "YOU" tag on a generic person (addresses the viewer) | 3:31, 22:22 | ~8 | ✅ label |
| B15 | Verse card beside/over the scene, **yellow highlight sweeping as spoken** | 3:51, 8:54, 10:04, 20:39 | ~15 | ✅ (sweep 🆕) |
| B16 | **Dictionary card on the grid**: 'WORD' + Hebrew + numbered meanings, presenter on the left | 8:00, 9:27, 13:55, 20:20, 25:17 | ~6 | 🆕 `dict` |
| B17 | Two similar words stacked for comparison ('SHAQED' / 'SHOQED') | 13:06 | ~2 | ✅ stack |
| B18 | Speech bubbles: dialogue alternating, **text typing in**; big bubble from the screen edge; **many small bubbles over a crowd** ("CRUCIFY HIM") | 2:17, 8:09, 17:00, 23:44 | ~30 | 🆕 typing, `edge`, crowd |
| B19 | Emote icons over a head (red "!" shock, "?", "…") | 10:53 | ~5 | 🆕 `emote` |
| B20 | Ellipsis / suspense words ("AGONY…", "COULD BE HIM…") | 20:10, 19:28 | ~6 | ✅ |
| B21 | **Title turns into a verse card** in the same spot | 20:53 | ~3 | 🆕 via B3 |

## C. Elements and motion
| # | Device | Seen at | How often | Status |
|---|---|---|---|---|
| C1 | Characters slide in from the edge, props rise / pop | everywhere | ~80 | ✅ |
| C2 | **Presenter interrupt**: last shot freezes, blurs and greys; the presenter steps in front | 3:23, 7:13, 8:16, 12:00, 14:17, 16:56, 21:13, 22:07, 25:06 | ~20 | 🆕 `freeze_prev` |
| C3 | **Recap tiles**: earlier shots as small pictures, labels popping one by one | 3:37, 18:44, 19:07, 25:35 | ~6 | 🆕 `tiles` |
| C4 | **Ghost overlay**: huge faint God symbol in the sky, translucent glowing angel, see-through memory figure | 7:24, 8:28, 11:13 | ~10 | 🆕 `alpha`, `ghost` |
| C5 | God's crown symbol peeking in from a frame edge / rising behind | 13:08, 14:10, 14:53, 11:52 | ~8 | ✅ layer + rise |
| C6 | **Glowing aura** around a holy figure; warm halo behind a character | 22:22, 28:54, 29:15 | ~8 | 🆕 `aura`, `fx-halo` |
| C7 | Object swap in place (lamb → ram, apple → rotten apple) | 8:33, 30:59 | ~6 | ✅ exit + enter |
| C8 | Branches growing over an image (draw-on growth) | 26:32 | ~3 | 🆕 enter `grow` |
| C9 | Silhouette / shadow in the foreground; shadow sweeping across a face | 3:19, 23:30 | ~5 | 🆕 `silhouette` |
| C10 | Joke props (hot dog) | 1:06 | ~3 | ✅ |
| C11 | Hand reaching for an object | 30:47 | ~3 | ✅ slide |
| C12 | Map / roadmap: numbered round medallions, a route line drawing, a boat or icon travelling along it | 0:11, 11:23 | intro + chapters | 🆕 route icon |
| C13 | Ground opening under a crowd, fire and light coming down | 11:37, 11:42 | ~3 | ⏳ |
| C14 | Many small labels on an object ("LIGHTS" over the earth) | 22:13 | ~3 | ✅ labels |

## D. Light, colour and effects
| # | Device | Seen at | How often | Status |
|---|---|---|---|---|
| D1 | **Orange-red colour wash** over a scene for temptation, anger, hell | 2:38, 3:19, 28:26 | ~10 | 🆕 grade `fire` |
| D2 | Glowing radial background with a symbol in the centre (apple, Jesus) | 2:30, 3:15, 15:45 | ~10 | ✅ builtin glory |
| D3 | **Spotlight cone** from above in the dark; light rays | 21:21, 23:55 | ~5 | 🆕 `fx-spotlight`, `fx-rays` |
| D4 | **Fiery glowing portal** | 29:18, 30:29 | ~4 | 🆕 `fx-portal` |
| D5 | Sepia / grey world for despair; dark circular spotlight around a character | 27:50, 29:11 | ~5 | 🆕 grade `sepia`, `vignette_spot` |
| D6 | Night with moon, red sky at the cross, dark grade | many | ~25 % of shots | ✅ |
| D7 | Bars breaking with a white flash | 29:06 | ~2 | 🆕 transition `flash` |

## E. Transitions and structure
| # | Device | Seen at | How often | Status |
|---|---|---|---|---|
| E1 | Hard cuts (~90 %) | everywhere | — | ✅ |
| E2 | **Opening through a keyhole** in a dark wall; **circular porthole frame** for flashbacks | 0:00, 0:07, 1:17 | ~6 | 🆕 `mask: circle`, transition `iris` |
| E3 | **Iris close** (dark circle closing in) | 27:47 | ~3 | 🆕 `iris_out` |
| E4 | **"Travel" transition**: character spins and shrinks into the centre of speed-lines; **time jump** clock spinning on speed-lines | 10:48, 11:20, 14:40, 29:43 | ~6 | 🆕 builtin `speedlines`, motion `spin_away`, `spin` |
| E5 | Rapid preview montage, 1.5 s per stop | 0:27–0:50, 24:28 | 2–3 | ✅ short scenes |
| E6 | **Chapter name faint at the top centre all chapter; chapter medallion top-left** | 2:00+, 4:57, 10:51 | always | 🆕 HUD |
| E7 | Split screen with a divider and a curved arrow between halves | 26:10, 28:28 | ~4 | 🆕 `clip` + arrow |
| E8 | Recurring modern presenter room (sofa, plant) between stories | every 1–2 min | ~30 | ✅ (a background) |
| E9 | End screen: 2 video slots + Subscribe circle over a moving scene, ~15–20 s | 31:50 | 1 | 🆕 builtin `endscreen` |
| E10 | Scene shrinks into a B&W photo on a desk; torn notes (from Ref A) | Ref A 0:09 | ~3 | ⏳ (torn note ✅) |

## Pace inside a shot (from the strips)
A new text or element arrives every **1–3 s**; a painting is held **10–40 s** while 3–8 crops and 3–6 text
changes play over it; the presenter room returns every **1–2 minutes**.

# Ref 2 additions (36 min, minutes 0–8 and 10–15 at 1 fps, the rest at 1 frame / 2 s, 2026-12-03)
Ref 2 repeats almost all of Ref 1's grammar (keyword + sub lines, word swaps, verse cards, presenter, glow, crops).
New or much more frequent:
| # | Device | Seen at | How often | Status |
|---|---|---|---|---|
| F1 | **Stop header**: two round medallions on poles (last stop / next stop) with a dotted route and the boat travelling; the stop number above the next one | 0:26, 5:11, 7:33, 13:19 … every chapter | 13 | 🆕 text `stops` |
| F2 | **Library word study**: book stacks + shelves, original word in white, meaning in orange under it (Rachaph / To Hover, Ruach / Wind, Breath, Spirit) | 2:09, 2:30, 7:05, 11:35, 13:50 … | ~15 | 🆕 `bg-builtin-library` + `sub_tone` |
| F3 | **Full-screen Bible page verse** (no card): underlined reference, text below on the grey printed page | 1:40, 3:24, 4:00, 7:23 … | ~20 | 🆕 verse `plain` |
| F4 | **Strike-through correction**: word crossed out in red, the right word appears under it (Crystal Sea → Crystal River; Frozen / Hardened → It's Still Flowing Water) | 35:00, 35:54 | ~3 | 🆕 exit `strike` |
| F5 | Mixed-case titles ("He Has Been / Sailing / His Rowboat", "Same Water") and **3–4 sub lines** under one title | 0:38, 12:14, 23:00 | ~30 | 🆕 `case: mixed`, multi-line `sub` |
| F6 | **Divider line on the grid** with a label on each side (God's Side / World Side; Waters are divided) | 2:35, 10:45 | ~4 | 🆕 connector `divider` |
| F7 | **Two circle pictures compared** with labels (HEAVEN Water / EARTH Water, PERFECT Calm / CURSED Chaotic) | 4:08, 5:01, 25:16 | ~5 | 🆕 tiles `shape: circle` |
| F8 | Scene shown as a **torn parchment picture on a wooden desk** (memory / storytelling) | 1:47, 23:16, 23:36, 26:48 | ~6 | 🆕 layer `style: parchment`, `bg-builtin-desk` |
| F9 | Red glow behind a monster / evil figure | 32:38 | ~3 | 🆕 fx `color` |
| F10 | Orange-on-black label titles ("Riding a Horse", "Bitter Cup") | 28:38, 32:56 | ~8 | 🆕 label `tone: orange` |
| F11 | Pixelated "memory" image, photo stack of past scenes | 4:25, 13:07 | ~2 | ⏳ |

# Ref 4 additions (87-min "full movie" argument compilation, 1 frame / 4 s, 2026-12-03)
Same grammar again; argument-video devices that are new:
| # | Device | Seen at | Status |
|---|---|---|---|
| G1 | **Checklist**: accusations tick in one by one (✓ PETTY ✓ UNJUST ✓ UNFORGIVING) | 0:12, 0:44 | 🆕 `checklist` |
| G2 | **Numbered questions**: 1 · 2 · 3 circles, each question appearing beside its number, a hand pointing | 12:12, 39:48, 47:52 | 🆕 `numbered` |
| G3 | **Counter**: a big number counting up (529,473 DEAD · 12,000 · 24,000) | 21:08, 38:00 | 🆕 `counter` |
| G4 | **Character with stacked traits** (Richard: divorced / middle aged / discord moderator / atheist) | 39:28, 46:00 | 🆕 label `traits[]` |
| G5 | **Red slash over an object** (crown, skull) | 36:32, 37:48 | 🆕 layer `cross: true` |
| G6 | Rank banner ("RANK #2"), topic medallions (GENOCIDE / SLAVERY / WOMEN) | 33:56, 0:32 | ✅ keyword + circle tiles |
| G7 | Three-panel split 1 | 2 | 3 | 20:52 | ✅ `clip` |
| G8 | Verse on a computer screen / monitor frame | 23:08 | ✅ photo layer |
| G9 | Channel logo sting between episodes; mid-video subscribe pop | 32:24, 44:48 | ⏳ own logo sting |
| G10 | Red dotted path from YOU to a goal ("FREEDOM") | 27:36 | ✅ route connector |

# Ref 5 = Ref 2 at 60 fps — motion study (2026-12-03)
Optical flow per region over 0.2 s (1280 px): sea band 70–80 % of pixels moving, 5–20 px/s in alternating directions
with vertical bob; sky clouds ~12 px/s sideways (~1 % width/s); walker +44 px/s (~3.4 % width/s); river ripples.
| # | Device | Status |
|---|---|---|
| H1 | Layered scrolling + bobbing waves, front layer over the hull | 🆕 `fx-builtin-waves_back/front` |
| H2 | Boat bob + rock (calm / storm) | 🆕 motion `boat`, `boat_storm` |
| H3 | Drifting clouds | 🆕 `fx-builtin-clouds`, motion `cloud` |
| H4 | Rain, lightning | 🆕 `fx-builtin-rain`, `fx-builtin-lightning` |
| H5 | Ripple rings on water | 🆕 `fx-builtin-ripples` |
| H6 | Walking across with step bounce | 🆕 motion `walk_r` / `walk_l` |


# New refs V1–V9 — true frame-by-frame study (8 videos, ~1 M frames, 2026-12-03)
Full study, numbers and opening recipes: `reference/NEW_REFS_FRAME_STUDY.md`. Planner: use every ✅ device; ⏳ = engine to-do.
Status: ✅ engine has it (plan field) · ⏳ to build in the engine.

| # | Device (frame-exact) | Seen | Plan field / status |
|---|---|---|---|
| I1 | **Motion blur on every fast move** — entrances, whips, slams are blurred for 2–4 frames, then sharp | all | ⏳ engine: blur along motion when speed > ~2 % frame/frame |
| I2 | **Defocus transition**: whole shot blurs out over ~12–15 f → hard cut → new shot blurs in over ~10 f | V8 (many), V1, V7 | ⏳ `transition_in: defocus` |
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
| I29 | **Dip to black** at chapter ends / mood drops | V5, V7 | ⏳ `transition_in: dip_black` |
| I30 | **Blurred foreground layer** (palm leaves, crowd heads) drifting faster than the scene (parallax) | V5, V7 | ✅ fg layer |
| I31 | **Cinematic letterbox + slow cold open** (15 s candle + floating light dots, then dissolve) for serious story videos | V6 | ⏳ `meta.letterbox` (use rarely; user wants the fast opening) |
| I32 | **Big orange chapter number** in a corner | V5 | ✅ chapter HUD |
| I33 | **Background slowly darkens** under a title / question ("Why does GOD ALLOW suffering?" two-tone) | V8 | ✅ `focus.bg_grey` |


# New refs — FULL inventory (~170 devices, every shot, 2026-12-04)
See `reference/NEW_REFS_FRAME_STUDY.md` §5: E1–E25 motion/transitions, T1–T59 text/graphics, C1–C38 composition, S1–S14 structure. Planner: per chapter use ≥2 E, ≥4 T, ≥3 C and ≥1 S device; ⏳ = engine to-do.


# Ref 10 — "The Entire Bible Drawn and Explained (Every Book)" (Bible Animations, 3:21:56) — LOCKED 2026-12-06
https://www.youtube.com/watch?v=mTPHF1iDUwA · first 3:00 studied from REAL frames (every 1 s, every 0.5 s in 0:00–0:20),
shot list in `reference/study_Ref10/FIRST_3_MIN.md`. Rest of the video NOT studied (owner said enough). vidIQ text
walkthroughs were checked against the frames and were invented → never lock devices from vidIQ text alone.
Status: ✅ plan field exists · ⏳ engine to-do. Engine batch built + checked on stills 2026-12-06 (fields in docs/PLAN_FORMAT.md "Ref 10 devices"). Never copy their bowl-head narrator, animal mascots, logo sting or music —
we use our presenter, our oil-lamp mascot and our own icons.

| # | Device | Seen at | Plan field / status |
|---|---|---|---|
| J1 | **Colour-block shelf**: a row of rounded coloured blocks (one colour per category) on graph paper; camera swoops close and travels along it | 0:00, 0:51–1:04 | ✅ `shelf` text style |
| J2 | **Word-by-word stacked title** in the first 3 s, each word its own size/colour ("THIS / IS THE / ENTIRE / BIBLE") | 0:00–0:02.5 | ✅ `build: true` on `stack` / `keyword` |
| J3 | **Icon on top of each category** (their animals; ours = own icons/lamp) — colour + icon identity per section | 0:03, 2:00 | ✅ props on blocks |
| J4 | **One big word per beat at the bottom while the camera travels** (DRAWN → ANIMATED → EXPLAINED, ~1 s each) | 0:03–0:05.5 | ✅ B3 word swaps + camera pan |
| J5 | **Two words sandwich the subject** (ONE above, VIDEO below) | 0:06–0:08.5 | ✅ two `keyword` with y |
| J6 | **Zoom-through into white** to change section | 0:09, 0:21 | ✅ `whip`/`flash` white |
| J7 | **Number ladder**: stats replace each other in one spot with a cross-dissolve (6 MONTHS → 66 BOOKS → 1,189 CHAPTERS → 31,102 VERSES), ~2.5 s each, last one pushes in | 0:09.5–0:21 | ✅ `swap: "dissolve"` on `number` / `keyword` |
| J8 | **1-second empty beat** (plain grey) before a new section | 0:22 | ✅ empty shot, `pause_after` |
| J9 | **Tilted 3D picture cards** floating on grey, black tag above + small caption on the card | 0:23–0:30 | ✅ layer `tilt3d` + `style: photo` |
| J10 | **Pictures swap inside a fixed card** every 1–2 s (montage in a frame) | 0:24–0:30 | ✅ `poses` (also on bg layers) |
| J11 | **Figure rises in front, background blurs/greys** (depth focus) | 0:31, 1:34, 2:40 | ✅ `enter: rise` + `focus` |
| J12 | **Converging arrows**: white arrows fly in from all sides pointing at the hero ("everything points to Him") | 0:33 | ✅ several `arrow` + `draw` |
| J13 | **Book-stack stage**: open book bridging two big stacks of books | 0:35 | ✅ props (library stage like F2) |
| J14 | **Structure diagram**: title + chapter boxes linked by red arrows (shows a book's shape, e.g. chiasm) | 0:40 | ✅ tiles + arrows (dedicated template ⏳) |
| J15 | **Map card with curved route arrows** from one city to many | 0:44 | ✅ map + route connector |
| J16 | **Long travelling pan along a row** (13 s hold kept alive only by camera travel) | 0:51–1:04 | ✅ pan_lr (≤ 13 s) |
| J17 | **Crowd on a floating disc** (thousands of tiny people) for "every person" | 1:05 | ✅ prop |
| J18 | **Quiet thin question**: small thin white centred text on a blurred background, no figure ("IS THAT GOING TO BE YOU?") | 1:17 | ✅ `quiet` style |
| J19 | **Subscribe ask as a UI mock** (button + poll card) over a blurred scene, ~3 s | 1:20 | ✅ `subscribe` style (our design) |
| J20 | **Quiet section word**: one thin word on a soft gradient before the big chapter card | 1:25 | ✅ `quiet` style (`tone: dark`) |
| J21 | **Count circle**: big number in a ringed circle ("3" themes coming) | 1:27 | ✅ `numbered` / tiles circle |
| J22 | **Theme emblems**: white icon + heavy word (crown GOD HIMSELF · crowd GODS PEOPLE · mountain GODS LAND) rise one by one | 1:30 | ✅ props + `label` (emblem style prompt) |
| J23 | **Fixed overlay + background montage**: emblems stay put while the dimmed picture behind cuts every ~1 s | 1:40–1:48 | ✅ text `hold_scenes` + `focus.bg_grey` |
| J24 | **Theme split-screen with swapping pairs**: 50/50 split, each half re-cuts every ~2 s, emblem at the bottom of each half | 1:49–1:57 | ✅ `clip` split + bg `poses` |
| J25 | **Category card that flips** to show its name; mini map on the card face | 2:00–2:03 | ✅ layer `flip_to` |
| J26 | **Meaning shape**: the word's meaning as geometry (pentagon with 1–5 for PENTA-teuch) pops over the card | 2:04 | ✅ `shape` style |
| J27 | **Zoom into the card face** to make it the next scene | 2:09 | ✅ `whip` into card / camera frame |
| J28 | **Book trail map**: book names + chapter counts linked by a dashed path; camera follows the path | 2:09–2:15 | ✅ `roadmap` |
| J29 | **Presenter holds up a card** (flag/picture) as a personal aside; background greys | 2:22 | ✅ presenter pose + prop + `focus` |
| J30 | **Echo / afterimage** behind a moving prop (dark duplicate trail) | 2:37, 2:41 | ✅ layer `echo` |
| J31 | **Colour-washed chapter card**: chapter name over the painting tinted in the section's colour | 2:57 | ✅ `chapter_title` + fx `color` |

Pace (0–3:00): new element every 0.5–1 s for the first 9 s, stat swap every 2.5 s, then every 1–3 s; longest hold 13 s
(moving camera). Opening recipe = J2 → J4 → J5 → J6 → J7 → J8 → J9/J10 → J11+J12 (8 devices in 34 s).

## K. Visual-grammar study devices (10 refs, sentence by sentence, 2026-12-08)

Source: `docs/VISUAL_GRAMMAR.md`, `data/visual_grammar.json` (1,182 labelled sentences). Status: ✅ engine has it · ⏳ later.

| # | Device | Seen at | Use | Status |
|---|---|---|---|---|
| K1 | **Storyboard desk recap**: the story pauses (grey + pause icon), the frame becomes a print on a wooden desk, a hand with a marker writes black tags on it one per phrase (ROCK BOTTOM, PUNISHMENT, REPERCUSSIONS); camera slides along earlier prints | V7 16:39-17:15, 28:27-28:40 | SUM / analysis of a scene | ⏳ |
| K2 | **Pause-icon freeze**: scene freezes, desaturates, big white pause bars appear, before an explanation | V7 16:39, 28:20 | LINK into analysis | ⏳ |
| K3 | **Callback memory cards**: tilted picture cards of EARLIER shots fly in beside the hero while the voice reminds us (memory) | V7 27:10, 27:37; V5 20:40 | SUM / TIME callbacks | ✅ via tilt3d photo cards (J9) |
| K4 | **Statement plaques + ring**: coloured plaques (small 'Statement #n' + black label + coloured icon above) on dark wood; then placed on a ring diagram where one gets struck through | V8 0:00-2:30 | ARG with several premises | ⏳ |
| K5 | **Acronym tiles**: black letter tiles drop in one by one to form a word (S-A-F-E); each step later gets its own tile + label card | V8 8:28, 8:46, 12:11, 13:54 | LIST of steps / method | ⏳ (tiles exist, acronym template missing) |
| K6 | **Question -> answer card**: small black question tag at top of a grid board, the answer in orange quotes pops below | V8 2:00, 2:20 | ARG / Q answers | ✅ via stack (small + big) |
| K7 | **Porthole vignettes**: each list item is a mini scene inside a round porthole frame with a caption (REMOVING CANCER, ELIMINATES CRIMINALS...) | V8 9:16-9:31 | LIST of hypotheticals | ✅ via mask circle frame (E2) |
| K8 | **Distance ruler**: two place boxes (WEST / EAST) on a ruler; coloured bars grow with the miles (2,500 vs 500) | V5 37:00 | PLACE + NUM journeys | ⏳ |
| K9 | **Cut-away window**: a round window on a figure shows what is inside (twins in the womb), then it moves/kicks | V7 2:48 | ACT inside a body/building | ⏳ |
| K10 | **Body-part highlight**: one part of a figure turns red/colour to show the injury or focus (Jacob's hip) | V7 28:53 | ACT injury, no gore | ⏳ (fx color on a layer) |
| K11 | **Paint splat violence**: a red paint splat covers the attacked thing instead of showing violence | V7 27:21 | ACT violence, family-safe | ✅ prop |
| K12 | **Fixed hero, background swaps**: hero stays in place while the backgrounds behind dissolve (desert -> sea, scene -> scene) to show time/list/change | V7 15:12, V9 1:16, V5 19:50 | LIST / TIME / CON | ✅ via bg poses (J10) |
| K13 | **Numbered reason board**: grid board: small black section tag on top, big outline number, black thesis bar, then verse lines + corner props (book top-left, figure bottom corner) | V9 16:00-29:30 | ARG with reasons 1-2-3 | ⏳ |
| K14 | **Good/Bad number lower bar**: slanted black lower bar with the point name + small coloured 'Good number five' line, stays across verse pages | V1 17:54-19:20, 31:20-33:50 | LIST counted across a long section | ✅ via I11 two-line lower title |
| K15 | **Verse in a bubble**: the verse text + reference is inside the speaker's speech bubble | V7 29:40 | DIAL + VERSE | ✅ bubble |
| K16 | **Sort into columns**: two category tags at top left/right; an item tag pops by the figure then slides under one category | Ref A 12:23 | CON / classification | ⏳ |
| K17 | **Own-video callback card**: a card of the channel's earlier video slides in when it is mentioned (cross-promo) | V9 15:38 | CTA in the middle of a video | ✅ photo card (use OUR thumbnails only) |
