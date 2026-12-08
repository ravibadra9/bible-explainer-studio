# Visual Grammar — what the competitor shows for each kind of sentence (Phase 1, 2026-12-08)

Rule book for the **Visual Director** engine. Data: `data/visual_grammar.json` (all numbers + 1,182 labelled rows).
Made by: `scripts/vg_sentences.py` → `scripts/vg_sheets.py` → hand labels `data/vg/labels/*.txt` → `scripts/vg_build.py` → `scripts/vg_doc.py`.

## 1. How it was made (honest)
- 10 reference videos, 3 windows each: first 3 min + 3 min at ~40 % + 3 min at ~75 % (79 min of video).
- Sentences from the faster-whisper word times (already in `reference/analysis*/` and `reference/study_new/V*/`).
- For every sentence 3 frames (start / middle / end, or one per shot when there is a cut) on contact sheets (`data/vg/sheets/`, 99 sheets); **every sheet looked at by eye** and each sentence labelled: type, hero + pose, props, cutouts on screen at the 3 frames, positions, text device, camera, what was added.
- 'Named by the voice' is an automatic word match (prop name word = spoken word), so it is a **low estimate**; by eye the main new prop is almost always tied to a spoken noun.
- Videos: R1 = Entire Bible from a tree's perspective, R2 = Entire Bible from the ocean's perspective, R3 = Genocide in the Bible (argument), R4 = Slavery & genocide - Dawkins (argument), RA = Slavery in the Bible (argument), V1 = King Solomon, V5 = Jonah, V7 = Jacob (map story), V8 = Why does God allow suffering, V9 = Noah.

## 2. Big numbers (refs vs our video #1 vs target)
| Measure | Refs (all) | Refs first 3 min | Our video #1 | **Target** |
|---|---|---|---|---|
| Cutouts on screen (middle of sentence) | 1.91 | 2.08 | 1.54 | **≥ 2.5 (3.0 first 3 min)** |
| New cutouts per minute | 14.8 | 16.3 | 4–5 | **≥ 18 (22 first 3 min)** |
| Sentences that bring a new cutout | 58 % | 70 % | ~20 % (est.) | **≥ 75 %** |
| Cutout added inside the sentence (held shot) | 24 % | 32 % | low | **≥ 35 %, 2–4 per held shot** |
| Sentences with an empty screen (0 cutouts) | 9 % | 5 % | 16 % of frames | **0 %** |
| Cuts per minute | 7.9 | 9.4 | 5.8 | **8 (10 first 3 min)** |
| Presenter on screen | 14 % | 19 % | — | 12–18 % |
| SFX per minute | 25–35 | — | 26 | **30–35** |

Text devices used (share of sentences, all refs): none 28 %, kw 27 %, label 19 %, verse 12 %, sub 9 %, num 7 %, date 7 %, build 4 %, stack 4 %, bubble 3 %, title 3 %, list 3 %.
Camera: push on 96 % of sentences (never still), a hard cut inside 46 %.
Hero position: left 16 %, centre 37 %, right 8 % — when text is in the shot, the hero is left or right, the text on the other side.

## 3. Per video
| Ref | Sentences | Cutouts on screen | New cutouts / min | Cuts / min | Empty-screen sentences | Main sentence types |
|---|---|---|---|---|---|---|
| R1 | 95 | 2.17 | 17.2 | 13.5 | 0 % | ACT 18%, CLAIM 16%, WORD 7%, GOD 7% |
| R2 | 120 | 2.27 | 18.2 | 10.0 | 4 % | GOD 18%, ACT 12%, EMO 10%, CLAIM 9% |
| R3 | 139 | 1.78 | 11.3 | 4.7 | 9 % | CLAIM 17%, VERSE 12%, ACT 11%, PER 10% |
| R4 | 133 | 2.04 | 16.6 | 8.0 | 10 % | CLAIM 16%, ACT 11%, ARG 10%, PER 9% |
| RA | 117 | 1.42 | 11.9 | 5.5 | 14 % | VERSE 21%, CLAIM 18%, ARG 9%, WORD 9% |
| V1 | 120 | 1.62 | 12.2 | 10.9 | 12 % | VERSE 19%, CLAIM 18%, CTA 10%, WORD 9% |
| V5 | 103 | 1.64 | 13.4 | 9.8 | 14 % | VERSE 14%, LIST 13%, CLAIM 13%, EMO 12% |
| V7 | 142 | 2.3 | 19.4 | 5.3 | 4 % | ACT 20%, CLAIM 13%, VERSE 8%, EMO 6% |
| V8 | 92 | 2.4 | 15.7 | 7.4 | 3 % | CLAIM 16%, LIST 14%, ARG 13%, Q 11% |
| V9 | 121 | 1.49 | 12.2 | 3.7 | 17 % | CLAIM 18%, LIST 17%, ACT 14%, VERSE 10% |

Best density: **V7 Jacob** (19.4 new/min) and **R2/R1** (18/17). Sparsest: **R3** and **Ref A** (argument videos, long verse pages). Every ref has empty stretches (full-page verses 10–30 s, lone figure 12–15 s) — **that is where we beat them**.

## 4. Sentence types — what the refs show (numbers) and what we do
A sentence can have 2 types (e.g. PER+ACT); numbers count both. 'New props' = cutouts that were not on screen in the sentence before.

| Type | Meaning | Rows | Cutouts on screen | New props / sentence | Added inside % | Empty % | Hero % | Top text devices |
|---|---|---|---|---|---|---|---|---|
| **HOOK** | opening tease / promise of the video | 55 | 2.36 | 1.89 | 38 | 2 | 60 | kw 51%, label 29%, none 16% |
| **PER** | a person is named or introduced | 168 | 1.85 | 1.2 | 30 | 1 | 96 | label 34%, none 32%, kw 25% |
| **PLACE** | a place / land / city / journey stop | 40 | 1.88 | 1.62 | 32 | 0 | 80 | none 35%, kw 30%, label 28% |
| **NUM** | a number, amount, size or count | 71 | 2.27 | 1.35 | 38 | 10 | 51 | num 63%, kw 32%, label 27% |
| **TIME** | a date, era, age or duration | 34 | 1.74 | 1.5 | 35 | 0 | 94 | none 35%, label 32%, kw 24% |
| **ACT** | a physical action or event happens | 198 | 2.17 | 1.46 | 32 | 2 | 81 | none 51%, kw 18%, date 17% |
| **EMO** | an emotion or inner state | 130 | 1.93 | 0.89 | 18 | 3 | 84 | none 52%, kw 22%, verse 11% |
| **VERSE** | a Bible quote is read | 170 | 1.11 | 0.52 | 16 | 42 | 46 | verse 65%, date 16%, kw 11% |
| **Q** | a question to the viewer or rhetorical question | 69 | 1.88 | 0.94 | 20 | 12 | 62 | kw 23%, q 22%, none 19% |
| **CON** | contrast: but / however / instead / versus | 95 | 1.94 | 0.87 | 27 | 4 | 74 | kw 39%, label 24%, none 18% |
| **LIST** | a list of items / steps | 126 | 1.94 | 1.46 | 37 | 7 | 57 | label 40%, kw 28%, num 25% |
| **CLAIM** | a statement of fact or teaching point | 269 | 2 | 0.89 | 21 | 5 | 70 | kw 36%, none 26%, label 21% |
| **ARG** | a critic's objection or an argument step | 70 | 2.33 | 1.21 | 33 | 3 | 76 | kw 30%, label 30%, sub 14% |
| **CAUSE** | reason or consequence (because / so / therefore) | 39 | 2.03 | 0.95 | 23 | 10 | 72 | kw 36%, label 23%, none 21% |
| **DIAL** | someone speaks (dialogue, 'he said') | 49 | 1.9 | 0.86 | 14 | 10 | 84 | bubble 45%, verse 20%, date 14% |
| **WORD** | word study: Hebrew/Greek word, meaning of a name | 86 | 1.65 | 0.84 | 13 | 10 | 52 | kw 57%, sub 21%, label 17% |
| **GOD** | God speaks or acts | 126 | 2 | 1.46 | 32 | 3 | 58 | none 36%, kw 29%, label 16% |
| **OBJ** | an object is the focus (ark, idol, coin, tree) | 51 | 1.92 | 1.67 | 35 | 0 | 37 | kw 49%, sub 27%, none 27% |
| **CTA** | viewer address: subscribe / comment / you | 59 | 2.22 | 0.85 | 31 | 2 | 81 | none 31%, label 27%, kw 22% |
| **LINK** | bridge / signpost ('let's look', 'here's the thing') | 81 | 2.12 | 0.67 | 20 | 4 | 80 | none 43%, kw 15%, label 14% |
| **SUM** | summary / recap / conclusion | 28 | 2.68 | 1.29 | 43 | 0 | 75 | none 46%, kw 21%, label 14% |

### Recipe per type (the Visual Director uses this)
**HOOK** — hero + 2-3 named props in the first shot, title within 0.5 s; fast montage 1 shot per 1-2 s; teaser cards / numbered roadmap / counters  
Props to add: 2–4 · text: kw, build, num, title · camera: push + hard cuts every 1.5-3 s  
Seen: R1-003 numbered tree roadmap; V1-002 list build MORE WEALTH/WIVES/POWER; V9-001 count-up 600 + pull-out; V5-009 chapter board; R4-001..006 checklist then giant TRUE?  
**Beat them:** refs avg 2.4 cutouts in hooks; we use 3+ and never repeat the same opening (meta.opening)

**PER** — the person rises/slides in on the NAME word; black name tag above head (I22) + optional trait tag; when several facts follow, trait tags stack beside the figure one per phrase  
Props to add: 1–2 · text: label, tag · camera: push  
Seen: R3-063 David + Ahimelek tags; R4-083 Zimri/Kozbi tags pop on names; R3-045 Richard + 5 trait tags; V1-031 Joab  
**Beat them:** refs 1.2 new props per PER sentence; we add 1 identity prop (crown, staff, bow) with the name

**PLACE** — wide painting + small place title (or map card with pin); hero small in the scene; route line if travelling  
Props to add: 1–3 · text: label, map, date · camera: pull/pan wide then push  
Seen: R1-013 GARDEN OF EDEN medallion; R3-021 Sidon/Tyre labels; V7-014 CANAAN ~2000BC; V5-072 distance ruler  
**Beat them:** always add place label + 1 landmark prop; use the distance ruler (K8) for journeys

**NUM** — the number is the hero: big number / count-up / coin stack or money bag WITH the number label, placed by the thing it counts  
Props to add: 1–2 · text: num, kw · camera: push or punch  
Seen: R4-014 money bags 50 / 30 shekels above the man and woman; RA-006 coin stack 30; R3-069 big 85; V9-059 2,500 TIMES; V7-089 400 MEN behind army  
**Beat them:** refs 63% use a number device; we use 100%: every number in the script gets a number device + a counting prop

**TIME** — time-jump device (clock with speed rays, dip to black, date chip) then the new era scene  
Props to add: 1–2 · text: date, num, label · camera: cut / dip  
Seen: R1-049 clock with rays; R2-115 day/night montage; V7-111 dip to black 'Night falls'  
**Beat them:** one time device per jump + tag with the number of years

**ACT** — hold one painting; the hero's pose swaps to the verb; the object of the verb enters ON the verb (bread on 'bread', sword on 'sword'); 2-4 entries inside the held shot  
Props to add: 1–3 · text: none, kw · camera: push; cut only on new place  
Seen: R3-064 bread then sword pop; R4-086/087/088 tent arrow, hearts, Phinehas, skull + red strike; V5-060 shelter appears on 'builds'; V7-094..096 two tents, red splat, sheep wave  
**Beat them:** refs 1.46 new props per action sentence; target 2 and the voice names each

**EMO** — close-up of the hero, pose matches the feeling, grade (red fire = anger/curse, grey = grief, dark void = despair), one emotive icon (heart, tears, !, ?) or red keyword  
Props to add: 0–1 · text: none, kw, red, emote · camera: slow push, longer hold (≤6 s)  
Seen: R1-024 red grade; R2-015 'He is Alone' thin text; V5-024 tiny figure in black void; R4-102 crouched figure dark room  
**Beat them:** refs often go empty here (0.9 new props); we add one emotive icon and the grade change counts as the 'new thing'

**VERSE** — verse card BESIDE the speaker or the scene (text-right zone), yellow highlight sweeps the key words as spoken; full-page parchment only for the 1-2 central verses of the video and max 4 s  
Props to add: 1–2 · text: verse, date · camera: slow push on the card  
Seen: R1-086 verse card above the figure; RA-111 verse over angry crowd; R4-043 highlight sweep; V7-066 dark verse box in dream scene; V7-142 verse in speech bubble  
**Beat them:** refs show 0 cutouts on 42% of verse sentences (long full-page dwell up to 30 s). We keep hero/prop + card, so the screen is never empty

**Q** — question text right of hero (q style) + big '?' icons around the head; for 'why' questions use a two-tone question title over a darkening bg  
Props to add: 1–2 · text: q, kw, emote · camera: push  
Seen: R2-087/088 two question lines stack under '?'; R3-018 ? marks around God crown; V8-003 Why does GOD / ALLOW suffering?; V8-016 Q -> A card  
**Beat them:** every rhetorical question = open loop: tag it so phase 3 can pay it off

**CON** — two sides at once: split screen, A | B tags either side of the hero, word swap (A becomes B), struck-through red word + correction  
Props to add: 1–2 · text: vs, swap, red, kw · camera: split or push  
Seen: R1-073 MAN <- -> WOOD; R2-111 Cup of Wrath IN / Water of Life OUT; RA-080/081 split Can't be owned | Can be owned; RA-093 NEW LAW struck -> new family; V1-115 before/after picture cards  
**Beat them:** every contrast sentence gets a 2-sided layout; never a single keyword

**LIST** — build ONE item per spoken word: numbered tiles / checklist ticks / black tags / icon+label pairs; if each item is a scene, 1 quick shot (1-2 s) per item  
Props to add: 2–6 · text: list, label, num, build · camera: push; quick cuts for scene items  
Seen: R4-003 checklist ticks per word; V1-055 8 word tags pop; V8-073 word cloud of 6 tags; V8-053..056 porthole vignettes; R1-070 GOPHER/CYPRESS/CEDAR 3 shots  
**Beat them:** items appear exactly on their words (refs 37% add inside; we 100% for lists)

**CLAIM** — hold the scene; keyword or 2-line stack in text-right zone; add one supporting prop that illustrates the claim  
Props to add: 1–2 · text: kw, stack, sub · camera: push  
Seen: R4-104/105 stack builds beside reading Joe; V5-080 mixed-size stack; R2-076 4-line stack  
**Beat them:** refs 0.9 new props per claim; we 1.5 (claims are 23% of all sentences — the biggest density gap)

**ARG** — critic character (our own) + quote tags / word cloud; props for each accusation (money bag on 'plunder', sword on 'swords'); then answer with a red strike or a 'TRUE?' slam  
Props to add: 1–3 · text: label, quote, kw, red · camera: push; freeze + presenter interrupt for the answer  
Seen: R3-047/048 numbered tiles + money bag + sword; R3-083/084 tags swap unpleasant -> evil; R4-001..006 checklist -> TRUE?; V8-014 ring diagram removes a statement  
**Beat them:** every objection gets a prop per noun + visible answer device

**CAUSE** — A -> B: curved arrow from cause to effect, or tag -> arrow -> tag flow on a board  
Props to add: 1–2 · text: kw, sub, label · camera: push  
Seen: V5-020 tag -> arrow -> tag; R4-129 reason tags beside each figure; V1-063 Laziness = Poverty  
**Beat them:** always draw the arrow (K-flow); refs often only use text

**DIAL** — speech bubble next to the speaker's head (text typing in); God speaks = bubble/quote by the crown emblem; long speech = quote builds word by word above the head  
Props to add: 0–1 · text: bubble, quote · camera: push; pose swap every 1.5-3 s  
Seen: R1-019 COME CLOSER bubble; R4-016 No! Stop it!; V7-040 quote builds above Esau; R3-094 'take vengeance' tag by God crown  
**Beat them:** speaker's listener in frame too (2 cutouts min)

**WORD** — word-study set: library book stack / grid dictionary card / word above an open bible; original word + meaning sub; meanings pop around the word; word equation A = B  
Props to add: 1–2 · text: kw, sub, dict, label · camera: push  
Seen: R2-031 library Rachaph / To Hover; R1-040 LUZ dictionary card; RA-025 EBED meanings pop around; R3-044 'totally destroyed' = 'herem'; V7-103 JACOB / THE HEEL GRASPER  
**Beat them:** add the THING the word means as a prop (drop for 'water', eagle for 'hover')

**GOD** — God = white crown emblem / giant hands / light from above; rises behind or peeks from an edge; never a face; when God acts, his hands do the action (split the sea, hold the earth)  
Props to add: 1–2 · text: none, kw · camera: push; rays/glow  
Seen: R2-023 crown + hands from the water; R3-017 crown beside map + sword; V8-007 crown edge watching every scene; V7-065 God only as light  
**Beat them:** use our own emblem (glory crown / hands / light); refs 1.46 props; we pair the emblem with what God acts on

**OBJ** — the object alone is the hero (grid board or glow burst) + label under it; then put it back into the story scene  
Props to add: 1–2 · text: kw, plabel, sub · camera: push  
Seen: R2-106/107 cup alone then MYSTERIOUS; R1-022 apple in glow + IMMORTALITY; V5-089 tiny worm  
**Beat them:** object named = object shown in the same second

**CTA** — viewer figure with a YOU tag, our subscribe UI card, presenter pointing; promise devices (progress bar fills, star rating)  
Props to add: 1–2 · text: label, cta · camera: push; freeze + presenter  
Seen: R4-021/022 YOU + progress bar; R4-025..027 subscribe emblem + stats card at 2:29; V1-015 SUBSCRIBE at 1:15; V7-011/012 subscribe click at 1:10 + YOU + 5 stars  
**Beat them:** our own UI design only; never their logo
Timing: refs ask to subscribe at 1:10-2:30, always right after the promise of the video; phase 3 puts ours right after the first reveal (~2:30)

**LINK** — presenter aside (freeze + presenter rises in front of blurred last shot, pose swaps every 1-1.5 s) or roadmap/chapter board callback  
Props to add: 0–1 · text: none, num · camera: freeze, push  
Seen: R1-028 presenter room; R4-090 presenter interrupt; V7-056 roadmap fly-in  
**Beat them:** max 3 s; the frozen scene behind keeps its cutouts so density stays

**SUM** — callback picture cards of earlier shots fly in beside the hero, or storyboard desk recap (K1): prints + hand writing tags  
Props to add: 2–4 · text: label · camera: pan along the cards  
Seen: V7-074..083 pause -> desk prints -> tags; V7-091/092 callback cards; V5-042..046 picture cards on grid  
**Beat them:** recap = 3+ cards; each card = an earlier image (0 new art cost)

## 5. Global rules
- Hold the background 4-12 s; add 2-4 named cutouts inside the hold, each on its word, each with an SFX.
- A new painting only for a new place/time/idea; otherwise punch-in / crop the same painting.
- Text goes in the text-right zone when a hero stands left; centre text only on empty boards.
- Every cutout carries over to the next sentence if the shot continues (refs: props persist 2-4 sentences).
- One emotional drop per chapter may slow down (≤ 6 s hold, 1 cutout), but never an empty screen.
- Presenter interrupts: every 60-120 s, max 3 s, frozen scene behind.
- God never with a face: crown emblem, hands, light.
- Our art only: our presenter, our critic character, our emblem, our logo top-right.

## 6. Fixed screen zones (no-overlap plan for Phase 2)
| Zone | x | y | Use |
|---|---|---|---|
| top_no_go | 0–1 | 0.0–0.08 |  |
| logo | 0.8–1.0 | 0.0–0.12 |  |
| hero_left | 0.04–0.44 | 0.1–1.0 |  |
| hero_centre | 0.3–0.7 | 0.1–1.0 | only when no text block in the shot |
| text_right | 0.5–0.96 | 0.12–0.62 |  |
| prop_row | 0.46–0.98 | 0.6–0.96 |  |
| prop_corner_top_left | 0.03–0.25 | 0.1–0.35 | small icon props, medallions |
Rules: no text over any face; no two texts overlap; no cutout outside the frame unless enter/exit motion; one hero per shot; label sits under its prop, never on a face.

## 7. New devices found in this study (locked in `reference/DEVICE_CATALOG.md` section K)
| # | Device | What | Seen | Use | Status |
|---|---|---|---|---|---|
| K1 | Storyboard desk recap | the story pauses (grey + pause icon), the frame becomes a print on a wooden desk, a hand with a marker writes black tags on it one per phrase (ROCK BOTTOM, PUNISHMENT, REPERCUSSIONS); camera slides along earlier prints | V7 16:39-17:15, 28:27-28:40 | SUM / analysis of a scene | ⏳ |
| K2 | Pause-icon freeze | scene freezes, desaturates, big white pause bars appear, before an explanation | V7 16:39, 28:20 | LINK into analysis | ⏳ |
| K3 | Callback memory cards | tilted picture cards of EARLIER shots fly in beside the hero while the voice reminds us (memory) | V7 27:10, 27:37; V5 20:40 | SUM / TIME callbacks | ✅ via tilt3d photo cards (J9) |
| K4 | Statement plaques + ring | coloured plaques (small 'Statement #n' + black label + coloured icon above) on dark wood; then placed on a ring diagram where one gets struck through | V8 0:00-2:30 | ARG with several premises | ⏳ |
| K5 | Acronym tiles | black letter tiles drop in one by one to form a word (S-A-F-E); each step later gets its own tile + label card | V8 8:28, 8:46, 12:11, 13:54 | LIST of steps / method | ⏳ (tiles exist, acronym template missing) |
| K6 | Question -> answer card | small black question tag at top of a grid board, the answer in orange quotes pops below | V8 2:00, 2:20 | ARG / Q answers | ✅ via stack (small + big) |
| K7 | Porthole vignettes | each list item is a mini scene inside a round porthole frame with a caption (REMOVING CANCER, ELIMINATES CRIMINALS...) | V8 9:16-9:31 | LIST of hypotheticals | ✅ via mask circle frame (E2) |
| K8 | Distance ruler | two place boxes (WEST / EAST) on a ruler; coloured bars grow with the miles (2,500 vs 500) | V5 37:00 | PLACE + NUM journeys | ⏳ |
| K9 | Cut-away window | a round window on a figure shows what is inside (twins in the womb), then it moves/kicks | V7 2:48 | ACT inside a body/building | ⏳ |
| K10 | Body-part highlight | one part of a figure turns red/colour to show the injury or focus (Jacob's hip) | V7 28:53 | ACT injury, no gore | ⏳ (fx color on a layer) |
| K11 | Paint splat violence | a red paint splat covers the attacked thing instead of showing violence | V7 27:21 | ACT violence, family-safe | ✅ prop |
| K12 | Fixed hero, background swaps | hero stays in place while the backgrounds behind dissolve (desert -> sea, scene -> scene) to show time/list/change | V7 15:12, V9 1:16, V5 19:50 | LIST / TIME / CON | ✅ via bg poses (J10) |
| K13 | Numbered reason board | grid board: small black section tag on top, big outline number, black thesis bar, then verse lines + corner props (book top-left, figure bottom corner) | V9 16:00-29:30 | ARG with reasons 1-2-3 | ⏳ |
| K14 | Good/Bad number lower bar | slanted black lower bar with the point name + small coloured 'Good number five' line, stays across verse pages | V1 17:54-19:20, 31:20-33:50 | LIST counted across a long section | ✅ via I11 two-line lower title |
| K15 | Verse in a bubble | the verse text + reference is inside the speaker's speech bubble | V7 29:40 | DIAL + VERSE | ✅ bubble |
| K16 | Sort into columns | two category tags at top left/right; an item tag pops by the figure then slides under one category | Ref A 12:23 | CON / classification | ⏳ |
| K17 | Own-video callback card | a card of the channel's earlier video slides in when it is mentioned (cross-promo) | V9 15:38 | CTA in the middle of a video | ✅ photo card (use OUR thumbnails only) |

## 8. Character and prop style (owner asked 2026-12-08)
Base style guide: `docs/STYLE_PROMPT_EXAMPLES.md` (read first). What this study adds:
- **characters:** pure white fill, warm taupe-grey 2-tone cel shade, bold charcoal outline (thick outer, thin inner), adult proportions, minimal sculpted faces (slit eyes, brow, beard lines), no colour on clothes except one accent when the story needs it (red robe, gold crown, bloody hands)
- **props:** same line weight and white/taupe body as the characters; ONE strong accent colour per prop that carries meaning (gold coins, red cup/blood, orange fire, blue water, green plant); simple readable silhouette; drawn at medium size so 2-4 fit beside a hero
- **icons:** flat bold icons on solid tiles: black tiles with white numbers/letters, coloured silhouettes (red strongman = power, yellow thinker = knowing, blue hugging pair = love), white crown emblem for God
- **text_cards:** black rectangular tags with white caps (names, traits, facts); orange 3D keyword with dark outline; parchment or grid-paper verse cards with bold title + small body
- **backgrounds:** flat painterly colour, soft gradient sky, light texture, slightly blurred so white cutouts pop; boards: light grid paper, dark wood, parchment, library shelves

| Ref | How its characters / props look |
|---|---|
| R1 | white line-art figures and trees on saturated cartoon landscapes; props mostly white (trees, rods) + colour accents (green serpent, orange fire); hot-dog style joke props |
| R2 | same; strong blue sea palette; God as white symbols (dove-shape spirit, crown + hands); props as round medallion pictures on a roadmap; library word-study set |
| R3 | muted warm greys, grid boards, many black word tags, parchment pages; few props (map card, sword, money bag) — the sparsest ref |
| R4 | warm orange/brown; round picture medallions fixed in a corner as section badges; dense held shots (money bags with numbers, hearts, skull with red strike, idol head) |
| RA | warm office/library sets; torn paper notes, map cards, monitor with progress bar; YOU figure; struck words |
| V1 | bright flat colour washes per section (orange power, green money, purple love); slanted lower bars; number tiles; very thin minimal verse pages on grid |
| V5 | teal storm palette; cute rounded fish (comedy prop); chapter structure board in purple; tilted black boxes for slams |
| V7 | single-hue colour-washed scenes (pink/red), big close-up figures, wooden desk with prints + drawing hand, roadmap of yellow arc cards |
| V8 | dark wood plaques with coloured icons, ring diagram, porthole vignettes, acronym tiles, warm orange heaven |
| V9 | flat bright sea/desert, giant scale contrast (giants vs tiny man), grid reason boards with outline numbers |

Prompt templates (fill the {} parts):
- **character:** Full-body {who}, {pose}, {clothing}. Style: crisp white figure with warm taupe-grey two-tone cel shading, bold charcoal ink outline (thick outer, thin inner lines), adult proportions, minimal sculpted face ({expression} shown with brows and mouth line only), {one accent colour if any}. Isolated on a plain flat green background (#00FF00) for cut-out, no shadow on the ground, no text, 16:9 canvas, figure fills 85% of the height.
- **prop:** Single {object} ({what it must show}), drawn in the same ink style as the characters: white/taupe body with bold charcoal outline, ONE accent colour {accent} for {meaning}, simple readable silhouette, three-quarter view, no hands, no text, isolated on a plain flat green background (#00FF00), centred, fills 70% of the frame.
- **icon_tile:** Flat bold icon of {thing} in {colour} on a transparent/green background, thick simple shapes, no outline texture, no text.
- **background:** {place}, {time of day}, flat painterly cartoon background with soft gradient sky and light texture, slightly soft focus, no characters, no text, wide 16:9, leave the left third and the lower right quarter calm for cutouts and text.
- **god:** Never a face: white five-point crown emblem with soft glow, or two large inked hands reaching from the frame edge, or a beam of light from above.

Most-added props in the 10 refs (what to keep in our library, drawn in OUR style): god crown (52), crowd (33), sea (13), ark (12), boat (12), waves (12), tags (12), cross (11), city (11), bible (10), hand (9), map card (8), tree (7), eve (7), town (7), clouds (7), earth (7), shelter (7), river (6), crowd fg (6), hands (6), verse card (6), bubble (6), office (6), jesus (5), henry (5), crown (5), soldier (5), god hand (5), parted sea (5), rock island (5), cup (5), cliff (5), arrows (5), open bible (5), sword (5), richard (5), desk (5), picture cards (5), army (5), scene (5), library (5), ship (5), desert (5), island (4), adam (4), glow (4), almond tree (4), roadmap (4), book stacks (4).

## 9. Subscribe / engagement timing seen
- Subscribe ask: V7 at 1:10, V1 at 1:15, R4 at 2:29 — always right after the promise of the video, over a blurred scene, 4–8 s.
- Ref 4 promise device: YOU figure + progress bar filling + power-up shape ("commit to watching the entire video…").
- V9 donation ask at 2:14; V9 cross-promo card of its own older video at 15:38.
- Rhetorical questions are open loops (Q type, 6 % of sentences) — Phase 3 must pay each one off.

## 10. Phase 2 contract (for any agent)
Input: projects/<p>/script.md (+ cached voice word times when they exist)
1. split sentences (same splitter as scripts/vg_sentences.py)
2. detect types (type_detector_hints, priority)
3. theme pass: list people, places, objects, numbers of the script -> prop list
4. for each sentence pick a recipe from director_rules[type]; resolve props to named nouns; reuse held painting until place/time/idea changes
5. place cutouts/text in zones; solve overlaps on real alpha outlines
6. emit plan.json + image prompts from styles.prompt_templates
Gates: app/planfile.py; app/plan_stats.py; app/layout.py (alpha outlines, zones, faces); density gate: cutouts_on_screen ≥ 2.5, new_cutouts_per_min ≥ 18, 2-4 adds per held shot, no zero-cutout sentence, SFX 30-35/min; render_qa + frame-sheet review.

## 11. Phase 2 — the Visual Director engine (built 2026-12-08)
- `app/director.py projects/<p> [--copy-assets] [--opening X]` → plan.json, prompts.csv, director/theme.json, director/decisions.md.
- `app/density.py <plan.json>` = the density gate (targets above; real word times from voice/words.json when present).
- `data/vg/make_lexicon.py` → `data/vg/lexicon.json`: spoken word → picture (109 objects, 30 people, 29 places); reuses any image that
  already exists in projects/*/assets (0 credits). Add rows when the director prints 'words with no picture'.
- Same script → same plan (deterministic). Scene split = the old builders' split, so a voice made before is reused (0 credits).
- Test on video #1 (`projects/why-jesus-prayed-director`): planfile 0 errors · density PASS (3.5 cutouts on screen, 21.6 new/min,
  27.3 new/min first 3 min, 0 empty sentences) · layout 0 errors. Old hand-made plan of the same video: 1.24 on screen, 7.8 new/min.
