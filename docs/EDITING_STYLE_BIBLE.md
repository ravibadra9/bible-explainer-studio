# Editing Style Bible — the mixed style of all 5 references (locked base, 2026-12-03)

**Read this before writing any edit plan.** It mixes everything measured on the five "Bible Animations" references
(A slavery · B/Ref 1 trees · C/Ref 2 ocean · D/Ref 3 genocide · E/Ref 4 full movie; Ref 5 = Ref 2 at 60 fps for motion).
Rules here win over habit. Exact JSON fields: `docs/PLAN_FORMAT.md`. Numbers: `reference/STYLE_PROFILE.md`.
Device list with timestamps: `reference/DEVICE_CATALOG.md`. Sentence → device table: skill `references/planner_rules.md`.

The one-line summary an editor would give: **"2.5D cut-out explainer — Ken Burns on painted stills, punch-in reframes,
kinetic typography on the spoken word, stop-motion pose swaps, freeze-frame presenter interrupts, hard cuts with sound
design on every hit."**

---

## 1. What these editing techniques are called (editor's names → our plan field)

| Editor's name | What it looks like | Our plan field | Seen most in |
|---|---|---|---|
| **2.5D / cut-out (parallax) animation** | flat paintings + cut-out figures on layers that move at different depths | layers + `role` (bg/mid/hero/fg depth) | all |
| **Ken Burns effect** | slow zoom or pan over a still painting | `camera.move` push_in / pull_out / pan | all (push ≈ 28 %) |
| **Punch-in / reframe (digital crop)** | cut from wide to a tighter crop of the *same* painting | `camera.frame {x,y,zoom}` | B, C (3–8 crops per painting) |
| **Limited animation, pose-to-pose (stop-motion swap)** | the figure jumps between a few drawings on the beat | layer `poses[]` | all presenters/characters |
| **Idle / secondary motion** | figures breathe, bob, sway; never frozen | `motion: idle_bob/sway/float` | all (≈7 % pixels always moving) |
| **Living stills / cinemagraph** | water, clouds, rain move inside a still painting | `fx-builtin-waves/clouds/rain/ripples` | C, Ref 5 |
| **Kinetic typography** | key words appear exactly when spoken | `keyword` + `at_word`, `build` | all (3.5–4.5 / min) |
| **Text replace / word swap** | a new word replaces the old one in the same spot | consecutive keywords, same x/y | B, C |
| **Lower third / name super** | name over a person + a trait tag | `label` + `size: big` + `trait/traits` | A, D, E (Richard) |
| **Callout / annotation** | arrows, lines, labels pointing at things | `connectors` arrow / label_line | all |
| **Quote card / pull quote** | verse on a card beside the subject, key words highlighted | `verse_card` (x 0.3/0.7) + `highlight` | A, D |
| **Full-page scripture insert** | whole screen becomes a printed Bible page | `verse_card plain` on `bg-builtin-bible_page` | C, D |
| **Speech bubble (comic insert)** | dialogue types in a bubble; crowd = many small bubbles | `bubble`, `size: small`, `edge` | all |
| **Freeze-frame interrupt / talking-head insert** | the shot freezes and greys, the presenter pops up in front | `freeze_prev: true` + presenter `slide_up` | B, C (every 1–2 min) |
| **Explainer board / whiteboard** | grid paper board with words, lists, dictionary card | `bg-builtin-grid` + `dict/numbered/checklist/tiles` | A, D (¼–⅓ of shots) |
| **Word study insert** | original Hebrew/Greek word in a library, meaning under it | `bg-builtin-library` + keyword `case: mixed` + `sub_tone` | C |
| **Rack focus / focus pull** | background blurs and greys when the hero arrives | `focus {bg_blur, bg_grey}` | D most (19 %) |
| **Dirty frame / foreground framing** | big blurred object or crowd in front | `role: fg` | B (≈1 in 6) |
| **Split screen** | two halves compared, divider + arrow | layer `clip` + connector | B, E |
| **Circle compare / recap grid** | two or more circle pictures with labels | `tiles` (`shape: circle`) | C, B |
| **Count-up ticker** | a big number counting up | `counter` | E |
| **Checklist build** | items tick in one by one | `checklist` | E |
| **Strike-through correction** | wrong word crossed out, right word under it | keyword `exit: strike` + `strike_to` | C |
| **Text shatter** | a word breaks into pieces, replaced by its opposite | keyword `exit: shatter` | B |
| **Red slash** | an object gets a red "no" slash | layer `cross: {at_word}` | E |
| **Big 3D word behind the subject** | huge red word behind a character | `big_word` (behind) | all, on peaks |
| **Emote pop** | "!", "?", "…" over a head | `emote` | B |
| **Colour grade / look** | night, red, fire, sepia, spotlight, glory | `grade`, `world` | all |
| **Spotlight / god rays** | cone of light or rays from above | `fx-builtin-spotlight/rays/halo` | B |
| **Ghost / aura overlay** | translucent glowing figure, holy outline | layer `ghost`, `aura` | B |
| **Iris in / iris out (keyhole)** | circle opens at the start, closes at the end | `transition_in: iris`, `mask: circle`, `exit_transition: iris_out` | B |
| **Hard cut** | straight cut (≈90 %) | `transition_in: cut` | all |
| **Cross-dissolve** | soft blend at chapter changes | `dissolve` | all (≈5 %) |
| **Flash cut** | white flash on a sudden break | `flash` | B |
| **Whip / speed-lines transition (time jump)** | spin into speed lines, travel to another era | `bg-builtin-speedlines` + `spin_away` | B |
| **Cold open montage (sizzle)** | the first 20–50 s preview the stops fast | short scenes, 1.5 s each | B, C |
| **Chapter card + bug** | chapter title, then a faint chapter name + medallion stay on screen | `chapter_title`, chapters `icon`, `hud` | B, C |
| **Route / map animation** | dotted path with an icon travelling along it | connector `route` + `icon` | B, C, E |
| **Stop header** | last stop / next stop medallions on poles | `stops` | C |
| **Parchment flashback** | the scene as a torn picture on a desk | layer `style: parchment` + `bg-builtin-desk` | C |
| **End screen** | 2 video slots + subscribe, last 15–20 s | `fx-builtin-endscreen` | all |
| **Sound design: whoosh, riser (pre-lap), impact on the cut, pops on text** | every cut and text has a sound | `sfx` (+ automatic) | all |
| **Audio ducking** | music drops under the voice | mixer (≈21 dB under speech) | all |
| **Beat / breathing pause** | 0.8 s silence after a punch, music dips | `pause_after: 0.8` | all |
| **Historical montage cold open** | 5–6 eras/places, ~4 s each, one word/tag per shot | short scenes + keyword/label | A |
| **Accusation checklist + word cloud** | ✓ items tick in, then insult words stack, giant "TRUE?" behind | `checklist` + keywords + `big_word` | E |
| **Topic medallions / menu + corner bug** | circle pictures held in hands; the chosen one shrinks to a corner | `tiles` circle + `hud` | E |
| **Tag stack** | 3–5 small tags pile up beside a figure, one per phrase | consecutive `label`/keyword `stack` | A, D |
| **Word equation** | "SERVE = WORSHIP", "Abuse = Slavery" built on screen | keyword `build` | A, D |
| **Desaturated photo + paper note** | grey tilted photo with a pinned note of bullet facts | layer `style: parchment` + grade grey | A |
| **Caption title (sentence)** | small orange sentence top-centre + white sub-line | keyword `size: small` + `sub` | E (Women) |
| **Prop swap on one painting** | same painting, the prop changes per spoken word (cow → slave → wife) | consecutive prop layers | E |
| **Callback monitor** | an earlier verse page plays on a TV with a red progress bar | photo layer `style: screen` | A |
| **Progress bar** | yellow bar fills under YOU: how far the journey is | ⏳ (new fx) | E |
| **Choice split** | heaven ticket in a hand | fire; or YOU dark Earth | God gold glow | layer `clip` | A, E |

---

## 2. What each reference is best at (its signature) — use all of them, not one

| Ref | Format | Its signature moves (take these) |
|---|---|---|
| **A** slavery (24.6 min) | argument | hard-quote hook; sceptic characters with names; grid-board explainers; quote cards beside the subject; word study (*ebed*); "the choice is yours" ending |
| **B / Ref 1** trees (32 min) | journey | the fastest cutting (13/min); one painting → 3–8 punch-ins; keyhole iris opening; cold-open montage; speed-line time jumps; foreground framing; text shatter; ghost/aura; spotlight; emotes; YOU tag |
| **C / Ref 2** ocean (36 min) | journey | library word studies; full-page Bible verses; stop headers with route; strike-through corrections; mixed-case titles with 3–4 sub lines; circle compare; parchment-on-desk; living water (Ref 5) |
| **D / Ref 3** genocide (29 min) | argument | the slowest, heaviest pace (5 cuts/min): long holds on verse pages and grid boards; most focus pulls (19 %); fragments (14 %); longer pauses on big beats; faster push (1.7 %/s, up to +13 %) |
| **E / Ref 4** full movie (87 min) | argument compilation | checklist of accusations; numbered questions; count-up numbers; character with stacked traits; red slash; three-panel split; YOU → goal route |

**Mix rule (user, 2026-12-03):** every chapter uses devices from at least **three** different references, and every
video uses something from **all five**. In the plan's `qc.warnings` write one line: "Ref A: … · Ref 1: … · Ref 2: … · Ref 3: … · Ref 4/5: …".

---

## 3. Think like an editor — scene decisions

Ask these five questions for every sentence, in this order:
1. **What is the one thing the viewer must see?** That is the hero (one per shot). Everything else is support or ambient.
2. **Same place/idea as before?** → keep the painting, change the crop (punch-in). **New place/time/idea?** → new painting
   (time jump → speed lines; flashback → parchment or iris).
3. **What is the key word?** → kinetic text on that exact word. Negative → red. Number → counter/number. Name → label.
   Correction → strike. Opposite → shatter. List → checklist/numbered/tiles. Quote → bubble or verse card.
4. **How should it feel?** → grade (night, red, fire, sepia, spot, glow) + music mood + pace (dark = slower, fewer cuts).
5. **What moves?** → camera (never still), one entrance on the naming word, idle motion on figures, living water/clouds,
   a pose swap every 1.5–3 s while a character speaks. Something new every 1–3 s.

| Sentence type | Best edit (mix of refs) |
|---|---|
| Hook / first line | a different opening every video from the **Opening menu** (planner_rules; `meta.opening`) — the keyhole iris only now and then, never `mask: circle`; first text by 0.5 s; never a black first frame |
| Hard question / accusation | Ref 4 checklist or numbered questions; presenter think pose; Richard bubble + "?" emote |
| Introducing a person | slide in on their name; Ref 4 big label + trait (traits stack for main characters) |
| Place / time | wide painting + small place title; time jump → Ref 1 speed lines + counter "700 YEARS" |
| Story action | Ken Burns + 3–5 punch-ins on the same painting; entrances on the verbs; foreground framing once per painting |
| Hebrew / Greek word | Ref 2 library word study or Ref A/D grid dictionary card (original + sounds-like + meanings) |
| Scripture | Ref A/D quote card beside the subject (x 0.3/0.7) with yellow highlight; long or central verse → Ref 2/3 full page |
| Correction / "not X but Y" | Ref 2 strike-through; opposite pair → Ref 1 shatter |
| Contrast / before–after | split screen + arrow, or Ref 2 circle compare tiles |
| Recap | Ref 1 recap tiles (circle pictures, labels pop on the words) |
| Emotional peak / death | Ref 3 pace: slow, long hold, spotlight or spot grade, heartbeat, 0.8 s pause, no clutter |
| Reveal / resolution | glow grade, god rays, choir, gold word; brightest part of the video is the end |
| Talking to the viewer | Ref 1 YOU tag on a person or Ref 4 route from YOU to the goal |
| Every 1–2 minutes | freeze-frame presenter interrupt (different pose each time) |
| Real history fact | Ref A historical montage / grey photo + paper note / map with route |
| List of accusations or insults | Ref 4 checklist → word cloud → giant "TRUE?" |
| Several facts about one person | Ref A tag stack beside the figure (one tag per phrase) |
| "X means Y" | word equation (SERVE = WORSHIP) or Ref A sunburst word study (struck wrong word, meanings around) |
| Price / buying / value | Ref 4 prop swap on one painting + coin pile |
| Recalling an earlier verse | Ref A callback monitor (TV with progress bar) |
| Sadness / abuse | Ref 4 dark crouched figure + grey grade + red word |
| End | YOUR CHOICE + end screen 15–20 s + iris out |

---

## 4. Hard rules learned from the pilot (2026-12-03) — never repeat these mistakes

1. **The camera is never still.** Do not use `hold`; use slow push / pull / pan / drift with a crop change. A still
   camera reads as "the video hung". (Pilot v1: 23 of 53 scenes on hold/drift → 1.5–3.7 s still stretches.)
2. **The opening grabs in the first second**: first image + text by 0.5 s, a cut every 1.5–2.5 s for the first 20 s.
3. **Nothing leaves the frame** — every layer and text box fully inside the frame (after the crop zoom), 2 % margin;
   only a bottom-edge crop of a presenter/close-up is allowed on purpose.
4. **No needless overlap**: text never covers a face; two texts never overlap; props don't cover faces; one hero.
5. **Don't build the whole video on the grid + presenter.** Story chapters live in paintings; boards are for
   explanations (≤ ⅓ of shots).
6. **Mix all references** (section 2) and write the mix line in `qc.warnings`.
7. **Props: maximum** (user) — a prop pops on almost every concrete noun (tools, coins, star, scroll, torch…).
8. Check before images: `app/planfile.py`, `app/plan_stats.py`, and the layout check `app/layout.py` (built
   2026-12-04: frame edges, overlaps, faces, speed, empty boards; it also fixes them automatically inside resolve.py).
   After the render: `scripts/render_qa.py`. See planner_rules "Layout safety rules".

---

## 5. Frame study notes per reference (added as each study is done)
- Ref 1 (B): minute by minute, 1 fps → `reference/DEVICE_CATALOG.md` A–E.
- Ref 2 (C): minutes 0–15 at 1 fps, rest at 1 frame / 2 s → catalog F.
- Ref 4 (E): 1 frame / 4 s → catalog G.
- Ref 5: motion study at 60 fps → catalog H.
- Ref 3 (D), Ref A and Ref 4 (E): see below (frame studies of 2026-12-03, 1 frame / 4 s).

### Ref 3 (D) "God commanded genocide?" — frame study 2026-12-03 (1 frame / 4 s, 15 sheets in `reference/study_Ref3/`)
**Structure:** hook = two contrasting verses on full Bible pages (Luke 18:16 gentle → 1 Samuel 15:3 harsh) → presenter
peeks up over the page → "CHAPTERS" card (3D Bible + three case names popping in a row) → cast intro on the grid
(Richard, Lisa, Joe, each with a small name tag) → case cards ("GENOCIDE #2" small banner + big "AMALEK" + sword prop) →
… → ending **returns to the opening painting and the opening verse** (bookend / ring structure) → "PERFECT LOVE" +
"That's why you need Jesus" over the brightest painting.
**New or confirmed devices (take these):**
- **Contrast verse pair** as the cold open; later verses **continue on the same page** (text replaced, page stays).
- **Presenter peek**: presenter rises from the bottom edge, half body cut by the frame, in front of a verse page or painting (this bottom crop is intended).
- **Map card insert**: a framed map with a location pin and region label floats over a blurred painting; a sword icon/X marks places.
- **Case/chapter card**: small dark banner "GENOCIDE #2" above a huge orange title + an icon prop below it.
- **Tag cloud**: many small name tags (Amorites, Hittites, Perizzites…) pop around one figure, one per spoken name.
- **Fact stack + big number**: "once a day / 6 days / 7 times" stacked beside a huge "13".
- **Word equation**: `"totally destroyed" = "herem"` built on screen; definition stack under an orange word
  ("HEREM / something handed over to God so completely that nobody can ever buy it back").
- **Growing list beside a prop**: sword on the grid, "GOD / did do it himself / he didn't just do it himself / he did it to himself" — one line per phrase.
- **Photo pile on a desk**: the painting becomes a tilted photo with a tag ("small fortified town"); more photos slide in on top; presenter points at them.
- **Picture inside a bubble**: a speech/thought bubble that holds a small picture instead of words.
- **Modern analogy scene**: a school corridor with a student ("Math test got me…") to explain an idea — the reference cuts to everyday life.
- **Three-column comparison**: ISRAEL (tag) · YOU (simple figure) · JESUS (tag) on a flat colour background.
- **Two tags left and right of a symbol**: "GOD old" / "GOD new" around the crown; "God is not less moral / less good" around the presenter.
- **Lineage line**: a horizontal line on the grid with figures appearing one by one (Rahab → King David → Jesus).
- **Split screen with a hard divider**, a label on each half (CANAANITE | ISRAELITE), presenter in front.
- **Red slash on an object** (crown, skull) and on a person's label; **skull pop** for deaths; **count numbers** (24,000 / 12,000 / 85) over crowds.
- **Giant hand from the frame edge** pointing at a character; **extreme close-up of a face** (Richard) for his objection.
- **Crowd chant bubbles** ("NO!" from guards on both sides).
- **Foreground figures blurred on both sides** framing a distant crowd (dirty frame left + right).
- **Lower-case "hang on…" keyword** with ellipsis for a pause-and-think moment; **"EASY"** in a white box (contrast style).
- **Mid-video SUBSCRIBE card** (one, ~16 min) and the channel logo sting between cases (ours: own logo, optional).
**Pace:** long holds on verse pages (several sheets of the same page), slower cutting, heavy use of the presenter in
front of pages, many focus pulls (painting blurred, figure sharp).

### Ref A "Does the Bible say slavery is wrong?" — frame study 2026-12-03 (1 frame / 4 s, 13 sheets in `reference/study_RefA/`)
**Structure:** cold open = a **historical montage at ~4 s per shot** (500 YEARS ship on waves → chained crowd → "SLAVES"
on a grey photo with a paper note "Harsh labor / Terrible conditions" → Trans-Atlantic map with route → presenter steps in
front of the map) → verse card that makes the problem (Lev 25:44-46, highlight "slaves for life") → coins + "30" →
"Injured / Dead" tags → planet "SLAVERY is abolished" → the sceptic scene (Richard "God is a moral monster…" bubble, "?"
and "NO!" pops) → "SECRET MEANING" card (Bible + ? marks on a pinned grid paper) → **three answers numbered 1-2-3 on
parchment with a pointing hand** (7:40, again 16:28, 20:28 "2 / Were slaves considered as property or people?") →
each answer = verse page → painting with tags → Richard reacts in his library → ending: "EVERYBODY SERVES / someone"
→ "Whose?" → Romans 6:23 → strike "SLAVERY → somebody → EBED" → **split screen YOU on Earth (dark) | God crown (gold
glow)** with the line swapping "to earthly things" → "to king of kings". Ending is the brightest frame.
**New or confirmed devices (take these):**
- **Historical montage cold open**: 5–6 different eras/places, one per 4 s, each with ONE word or tag ("500 YEARS",
  "SLAVES", map). Not a still opening — every shot new.
- **Desaturated photo + paper note**: a grey, slightly tilted "photo" of a scene with a torn paper note pinned on it
  (bullet lines) — for real-history facts.
- **Map card with route**: old map on a wooden desk, a dotted red route and a ship icon; the verse card later floats on top of the same map.
- **Verse card ON the painting** (x 0.7, white box with grid paper texture) and **verse page that zooms in from blur**
  ("LEVITICUS 25" title sharpens first, then the text) — the page title builds before the text.
- **Word study on a sunburst**: pink speed-ray background, open Bible + orange "EBED", the wrong word struck ("Slaves"),
  then meanings pop around it (Official / Servant / Subject).
- **Word equation**: "SERVE = WORSHIP"; "Abuse = Slavery"; "SLAVERY ~~struck~~ / somebody / EBED" (strike then stack).
- **Tag stack that grows beside a figure**: "No Bank / No Welfare / No Gofundme / CentreLink", "FAILED farmer /
  Struggling / Debt / 6 Years" — one tag per spoken phrase, 3–5 tags (great for props-light lines).
- **Small sub-line under a big orange word** everywhere ("FREEDOM / from slavery", "PLANTED / slavery couldn't survive",
  "HARD / hearts") — the B2 pattern is constant in Ref A too.
- **Red X / slash on people** (Israelites crossed in red) and a slash on "Divorce" over a wedding painting.
- **Numbered questions with a pointing hand** (1 2 3 circles on parchment, hand enters from the bottom edge to point).
- **Three-panel split** with numbers (Release | Kill | Work), then the camera **zooms into panel 3** to continue the story there.
- **Presenter reaction poses as a story beat**: Richard in his library (reading → hands on head → "?" marks → grey
  "DARKNESS"/"DARK" red word over a black frame) — emotion shown by a black-and-white grade + red word.
- **Clock props pop around a reader** ("HOURS" + 3 clocks) — time passing.
- **"BACK AT WORK / next day"** scene-change title over a dark painting (time skip without speed lines).
- **TV / monitor insert**: a monitor in the library plays the earlier verse page with a red progress bar — a callback to
  something said before (rewind feel).
- **Cast reveal in a modern office**: sceptic (Richard), believer, Lisa (name tag "Lisa" pops), each walks in on their line.
- **Crowd foreground**: rows of round heads blurred along the bottom edge, figure on a stage behind (dirty frame, constant).
- **YOU stick figure** on the grid with a red dotted route to "FREEDOM / from slavery" (Ref 4 route, confirmed).
- **Signpost prop** ("ISRAEL" sign beside a slave-refugee painting), **crowd protest signs** ("Leave EGYPT").
- **Pixelated / blurred-out word** before a reveal (EBED's Hebrew, verse title) — mosaic, then sharp.
- **Angel / halo presenter** on a cloud island ("Arguments / context does change the picture / context is everything").
- **Skull pop** over "Death", **heart prop** for "HARD hearts", **coins stack with a number** ("30").
**Pace:** ≈ 7.4 cuts/min; the opening montage cuts every ~4 s; verse pages hold 8–16 s but the text or highlight changes
inside them; painting shots usually carry 2–3 tag/word changes in 8 s, so something new appears every 2–4 s even on a
long shot. Presenter front-and-centre (big, cut by the bottom edge) in ≈ 1 of 6 shots.

### Ref 4 (E) "The God of the Old Testament — full movie" — frame study 2026-12-03 (1 frame / 4 s, 44 sheets in `reference/study_Ref4/`)
**Map of the 87 min:** 0:00–2:40 new compilation intro · 2:40–28:00 = Ref A (slavery) re-cut with a SLAVERY corner bug ·
28:00–57:05 = Ref 3 (genocide) · **57:05–87:00 = new "Women" episode** (studied here; sheets 29–44, sampled every other
sheet after 1:06) · 86:52 sponsor card (skip, never copy).
**Intro structure (0:00–2:40):** quote hook on a sandstorm painting ("Richard Dawkins" small tag) → title build
"THE MOST UNPLEASANT / OLD TESTAMENT" → **accusation checklist** ticking ✓ PETTY ✓ UNJUST ✓ UNFORGIVING ✓ CONTROL FREAK,
then **a cloud of insult words stacked in mixed sizes** (misogynistic / HOMOPHOBIC / RACIST / Capriciously…) → giant
3D "TRUE?" behind the stack → **God's hands hold three topic medallions** (GENOCIDE · SLAVERY · WOMEN, circle pictures)
→ each medallion moves to the corner while its case plays 6–8 s with ✓ quotes → back to the three medallions held by
the crown → **"Purity ✓ Love ✓ Justice"** checklist answer → YOU with a **yellow progress bar** filling (the journey of
the video) → cast in the library (JOE + the three medallions) → presenter points / SUBSCRIBE circle badge → episode 1.
**Women episode structure:** "BUY A COW → BUY A SLAVE → BUY A WIFE" word swap over the same desert painting (one
painting, three props swapped) → wedding arch "REALITY / for women" → verse cards on paintings → cast intro on the grid
with long captions ("RICHARD / The Atheist", "RICHARD SAYS / God is a moral monster…", "LISA / a christian") → each
law = a little story painting (wedding → accusation → crowd → elders) with a **caption title + sub-line at the top**
→ Hebrew word on the grid ('MOHAR' + Hebrew letters, 'CHAZAK') → Richard/Joe office arguments in speech bubbles →
women of the NT (Phoebe, Junia, Priscilla) each with a name + role caption → ending: "YOUR PRICE TAG IS / YOU" →
"IT COST JESUS' LIFE" → **split: crown with a HEAVEN ticket | fire** → Jesus in gold glow → **tag pile on YOU**
(LIAR / THIEF / ADULTERER / MURDERER) → "YOU ARE MY LORD AND SAVIOUR" → brightest frame last.
**New or confirmed devices (take these):**
- **Accusation checklist + insult word cloud + giant "TRUE?" behind** — the strongest argument hook in all refs.
- **Topic medallions held by giant hands** (three circle pictures in God's hands) as the chapter menu; the chosen one
  shrinks to a **corner bug** during its chapter.
- **Progress bar under YOU** (yellow bar fills as the journey starts) — a "how far we are" device.
- **Caption title style (later Ref 4 seasons)**: small all-caps orange sentence at the TOP centre + white sub-line under
  it ("IF THE MAN ACCUSED / his wife of CHEATING") — whole short sentences, not single words; changes every 4–8 s.
- **Same painting, prop swap per word**: cow → slave → wife on one desert painting; coins pile + gold medallion as props
  for "price".
- **Dark "crouched figure" emotion shot** (grey figure hugging knees in a dark cell) for abuse/sadness lines.
- **Mosaic / pixel-blur crowd** for "a group that couldn't testify" (pixelated people) — censorship feel.
- **Numbered two-panel split** (1 cross | 2 crowd) and three-panel cast split (1 Richard | 2 Lisa | 3 Joe).
- **Speech bubble with grawlix** ("!@#$%") for an angry outburst (no swearing shown).
- **Translation compare captions**: "JOE IS USING THE ESV / LISA IS USING THE NIV" stacked; "ESV SOFTENS / 'SEIZES HER'".
- **Big count on a picture card**: "529,473 DEAD" over a small framed battle painting on a pew background.
- **Rapid crowd-cut**: crowd seen from behind with raised fists in the foreground, the accused small in the middle.
- **Heaven ticket split**: a hand holds a "HEAVEN" ticket on the left half, fire on the right — choice framing.
- **Tag pile on YOU** at the end (stacked sin labels on the stick figure).
- Corner channel watermark + topic bug always on (ours: own small bug only).
**Pace:** intro ≈ 15 cuts/min (one new word or medallion every 2–4 s); the Women episode ≈ 8 cuts/min with a caption change
every 4–6 s; verse pages hold 8–12 s; Richard's office bubbles hold 8–12 s with a bubble change in the middle.


---

## 6. Frame-by-frame study of 8 new references (2026-12-03) — every frame, not sampled
Full results: `reference/NEW_REFS_FRAME_STUDY.md` (numbers per video, devices I1–I33, opening recipes).
Rules it adds to every plan:
1. **Keyword text on the keyword word** (`at_word` = that word): the channel is at 0.00 s median, ±0.2 s.
2. **SFX on the cut frame** (0–2 frames after); leave a short breath (~0.3 s) before big hits.
3. **Cut mid-sentence on keywords**, not only at sentence ends (~0.7 cuts per sentence in the channel; we go faster).
4. **First 20 s: ≥4 different devices** (title slam / list or tiles / two-line lower title / a different transition),
   text on screen by 0.5 s, a new element every 0.2–2 s.
5. **Main entrance = rise from the bottom** (4–5 frames); labels fly in tilted; pose changes = 4-frame ghost dissolve.
6. **Long holds only as split-screen comparisons** (≤ 15 s) and only with drift + rack focus (`focus`) + a label build.
7. **Use the new ✅ devices** every chapter: word-cloud tags (I14), list build (I15), tiles (I16), arrow draw (I21),
   name tags (I22), split compare (I23), board + picture cards (I25), roadmap (I26), frame-in-frame (I27),
   flash → silhouette (I28), fg parallax (I30). ⏳ devices (motion blur, defocus transition, word/letter reveal,
   text behind figure, caption bar, slanted panels, dip to black) are the engine to-do list.
8. Never copy: their characters, logo sting, sponsor ad, stock photos of real people, music.


## 7. Our signature (2026-12-04)
Seven devices the reference channel lacks — place/time stamp + map route, Bible clock, original-language morph, viewer choice, oil-lamp mascot, storm → dawn kit, recap cards. Fields: `docs/PLAN_FORMAT.md` "Signature devices"; rules: planner_rules "Our signature". Use all 7 in every video where the script allows.

Batch 2 (2026-12-04), nine more: golden thread (prophecy → fulfilment), movie vs Bible, then vs today, evidence cabinet, guess-then-reveal, POV "you are here", hidden lamp easter egg, original-language pronunciation on `morph`, shofar audio logo per chapter. All sit on held shots (pace first). `app/planfile.py` now fails plans that lean on `keyword` (> 25 %), repeat a device 3 times in a row, use < 5 devices in a chapter or < 6 signature devices.

**User rule (2026-12-04): no shofar / audio logo.** The user called it useless ("bekar hai"); `audio_logo` is off by default and must not be added back.

**Owner review (2026-12-05) of an agent's 1-minute video — "bekar", and every video starts the same.** Found: black
first frame + keyhole circle on every opening (a forced rule), clouds drawn as white ovals on the ground, 13 signature
devices in 64 s (a checklist, not a story), 6 texts on screen at once, prophecy/choice cards over the presenter's face,
soldiers over Jesus' face, a prop on the channel logo, a 2.5 s blank Bible page, push_in on every shot, a copied device
order ("Good question!" mascot again), a recap cut off by the end. All are now rules (planner_rules "Opening menu" +
"Taste rules") and checks (`planfile.py` originality/camera/density/end, `layout.py` clutter/cards/faces/logo/gaps).

---

## 8. Art, Prop, Character & Layer Style Upgrade (2026-12-06)
Observed across `reference/study_new/V1–V9`, `study_Ref3`, `study_Ref4`, `study_RefA` vs. our earlier warm storybook renders:
- **Characters & Tier A Props:** crisp pure white + cool-grey 2-tone cel-shaded monochrome editorial ink cutouts with bold black vector-ink outlines and expressive semi-realistic comic faces (jawlines, noses, expressive eyes/brows/mouths). Never copy their faceless bowl-head mascot; our presenter keeps **deep teal robe + mustard-yellow sash + brown satchel** in matching editorial ink quality.
- **Tier B Hero Props:** tactile selective muted colour (gold/silver coins, fiery torches, torn parchment maps, wooden desks, Polaroid frames) with sharp cel highlights and crisp ink contours.
- **Layers & 2.5D Figure-Ground Separation:** **lineless** atmospheric painted `bg-*` backgrounds (so inked characters pop cleanly) + separate `pr-mid-*` midground set-piece cutouts (`0.85×`) + dark blurred `ch-fg-*` / `pr-fg-*` "dirty frame" foreground cutouts (`1.45×`: over-the-shoulder observers, crowd heads, olive/palm branches, marker hand).
- **Mandatory workflow:** Always check `docs/STYLE_PROMPT_EXAMPLES.md` and `.claude/skills/bible-explainer-studio/references/image_prompt_rules.md` **before** writing any image prompt.

---

## 9. Ref 10 "The Entire Bible Drawn and Explained" — first 3 minutes locked (2026-12-06)
Devices J1–J31 in `reference/DEVICE_CATALOG.md` (shot list: `reference/study_Ref10/FIRST_3_MIN.md`). Rules it adds:
1. **Big overview / list topics** (every book, every king, every miracle…) open with a **category shelf** (J1) + a
   word-by-word title (J2) + a **number ladder** of stats (J7) — not a story cold open.
2. **Give each category a colour and an icon** (J3) and keep them for the whole video (cards, washes J31, shelf).
3. **Before a chapter**: quiet section word (J20) → count circle (J21) → theme emblems (J22) → emblems held over a
   1-s background montage (J23) or a split with swapping pairs (J24) → colour-washed chapter card (J31).
4. Use **meaning shapes** (J26) and **zoom into a card** (J27) to explain a word and move into the next scene.
5. A **1-second empty beat** (J8) is allowed between sections; a long hold (≤ 13 s) only with camera travel (J16).
6. Never copy: their bowl-head narrator, animal mascots, logo sting, subscribe card design or music.
7. **vidIQ text walkthroughs are not evidence**: they invented scenes for most ranges. Lock devices only from real frames.
8. Engine fields for these devices: `docs/PLAN_FORMAT.md` "Ref 10 devices" (shelf, shape, subscribe, quiet, swap dissolve, hold_scenes, tilt3d, flip_to, echo, bg poses).

## 10. Engagement moments + channel logo (owner, 2026-12-06 — "Why In The Bible")
Every video keeps adding viewer engagement, spaced about one every 1.5–2 min (never cramming; only the hook + an open loop
in the first 30 s). The first 3 minutes (script + edit) must be gripping enough that the viewer can't stop.
| Moment | Device in the plan |
|---|---|
| Open loop ("stay to the end, one prayer has your name in it") | `caption_bar` edge top + silhouette that fills in; paid off later |
| Cross question ("Is Richard right? Comment YES or NO") + pinned question | `ui` shape `alert` (phone notification, x 0.5, y ≈ 0.85; `sub` = small header) + `stamp` "QUESTION PINNED"; text in `meta.pinned_comment` |
| City / country ("Where are you watching from?") | `world_card` shape `paper` (full screen) + `subscribe` line |
| Quiz pause (A/B/C, answer later) | `pause` sign → `caption_bar` question → `numbered` options on their words → `guess` (3-2-1, answer stamps) |
| Myth check ("Did you believe it too?") | `myth_bible` (red X on the asking word, truth card) |
| Number vote ("Type 1 or 2") | `choice` (two picture cards + countdown) + `ui` alert |
| Amen moment | `big_word` AMEN at sunrise + `ui` alert |
| Hidden lamp hunt | `hidden_lamp` early + lamp `mascot` + `ui` alert near the end |
| Next-video vote | last `choice` with two topics, `pause_after` ≥ 5 |
Logo: new "Why In The Bible" logo (`library/logo.png`), top-right only, 16 % wide, 65 % opacity (approved on preview frames).
Layout gotcha: a `bubble` with `edge` always fails layout.py (its box starts at x −0.04) — use a normal bubble.
First full plan with all of these: `projects/why-jesus-prayed/` (build_plan.py).

## 11. Visual grammar — sentence → visual rule book (2026-12-08)
- Studied 1,182 sentences of 10 refs frame by frame (3 frames per sentence). Full rules: **`docs/VISUAL_GRAMMAR.md`**, data
  `data/visual_grammar.json` (types, numbers, recipes, zones, targets, new devices K1–K17, character/prop style + prompt templates).
- Refs average 1.9 cutouts on screen, 14.8 new cutouts/min (16.3 in the first 3 min), 58 % of sentences bring a new
  cutout, 24 % add one inside the sentence; 9 % of sentences have an empty screen (full-page verses, lone figure) — our
  chance to beat them. Targets: ≥ 2.5 on screen, ≥ 18 new/min (22 first 3 min), 2–4 adds per held shot, 0 empty sentences.
- Every number → number device + counting prop; every list → one item per spoken word; every contrast → two-sided layout;
  verses → card beside a hero (never an empty page > 4 s); God → crown emblem / hands / light only.
- Refs ask to subscribe right after the video's promise (1:10–2:30).
