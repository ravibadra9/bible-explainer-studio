# Bible Explainer Studio: plan and decisions (2026-12-02)

A separate project from the blocky studio (`Documents\blocky-studio`). Shares no code, rules or lessons with it.
Goal: long-form (about 25 min) 16:9 Bible explainer videos with the editing style of the "Bible Animations" channel,
and then better than it. First reference analysed: `reference/ANALYSIS.md` (read it first).

## The user
- A beginner ("noob"): explain in simple steps, plain words, short commands, one decision at a time. Writes in Hinglish;
  answer in simple English.
- Careful with usage credits: do mechanical work with local scripts, look at as few images as possible
  (one contact sheet per reference video), and say up front what costs credits.
- Has these skills already: `script-bible-explainer` (25-minute "Every X Explained" scripts) and
  `image-bible-explainer` (watercolor image prompts for Google Flow). Reuse what fits; the visual style here is a 2D
  cartoon cut-out explainer, not watercolor, so its style rules do not carry over.
- PC: Windows 11, NVIDIA GTX 1660 SUPER, good RAM; Node 26, Python 3.11, ffmpeg 8 and yt-dlp installed. Also has a
  MacBook M2 16 GB.

## What the user wants (in their words, summarised)
1. Give a script, get an **edit plan**: for every place in the script, which prop/cutout appears, which keyframe
   animation or motion, which infographic or text, exactly like the reference videos do.
2. Get the **image prompts** (about 200 to 230 per video). The user generates the images and gives back props and
   cutouts.
3. A **local tool** takes the script + the edit plan + the props, makes the voice-over through the **ai33pro API**,
   adds background music and sound effects, and **renders on the PC** unattended.
4. The result looks like the reference videos, then goes beyond them.
5. Study about **10 reference videos** of this type (one done) to learn the editing style properly.

## The design agreed so far
| Step | Who | Cost |
|---|---|---|
| Script → edit plan | AI (a skill) | credits |
| Plan → image prompts with IDs and file names | AI | credits |
| Making the images | the user (Flow or similar) | their image credits |
| Voice-over via ai33pro | the tool | ai33pro credits |
| Word timing, cutouts, sizing, sound, music, render | the tool, locally | free |
| Quality check against the reference profile | tool + AI | a few credits |

Understanding the script needs an AI; everything after the plan is deterministic local code. So: a skill (the brain)
plus a local studio (the hands). Suggested engine: Remotion (React), 2D layers; renders fast.

### Edit plan
- About 180 scenes for 25 minutes. Each scene is anchored to **words** (not seconds), so a new voice take still fits.
- Per scene: lines covered, background ID, characters/props with placement, graphic devices, animation, transition,
  sound cues, music mood. Delivered as a readable review page before any image is made.
- Device rules learned from the references, for example: verse quoted → verse card (exact text typing in);
  number → big orange number stack; journey or place → map with route; list → torn paper note; grim → black and
  white + slow push; question → question-mark icon; comparison → 1/2/3 panels.

### Image prompts and assets
- Every asset gets an ID and file name (`ch_jesus_pointing_right.png`, `bg_017_library.png`) and follows one fixed
  style bible so all images look like one series. Own character design: never the channel's faceless bowl-head
  figures.
- The tool checks the asset folder: missing files, wrong names, too-small images.

### Size and position (the user's main concern)
1. Auto-trim each cutout to its visible pixels and measure its real box; the AI's image size does not matter.
2. The plan places things in screen fractions: feet at 88 % of frame height, centre at 30 % across, height 60 %.
3. Fixed shot sizes: wide 20-30 % of frame height, medium (full body) 60-75 %, close (half body) 110-130 % cropped
   at the bottom like the reference.
4. A real-size table per asset (adult 1.0, child 0.6, coin bowl 0.15, ship 4.0) keeps relative scale.
5. Each background gets a floor line so characters stand on the ground; prompts ask for an eye-level camera.
6. Prompts ask for a facing direction; the tool mirrors when the plan needs the other side.
7. A local visual adjuster page: preview each scene, drag/resize, save overrides into the plan (no code).

### Voice and sound
- ai33pro API: the agent does not know it yet. Needs the user's link to its API documentation. The key goes into a
  local `.env` file, never into chat. Send text in chunks, retry, cache finished parts, then align every word.
- Music: tracks the user has the rights to (for example the YouTube Audio Library); duck about 10 dB under the voice
  as the reference does. Sound effects mapped to devices (pop for keywords, whoosh for slides, paper for notes,
  typing for verses).
- Render in sections (for example 2 minutes each) and join; resume after a crash. Estimate 30-90 min for 25 min at
  1080p30; measure on the pilot.

## Challenges and their answers
| # | Challenge | Answer |
|---|---|---|
| 1 | Same character looking the same in 40 images | character sheet first, Flow reference images, fixed description in every prompt |
| 2 | White characters on white backgrounds cannot be cut out | generate characters on solid green or magenta; remove it locally (free) |
| 3 | AI images write wrong text | no text in images, ever; the tool draws all text and verses |
| 4 | Bible verse copyright | KJV and WEB are public domain; NIV/ESV have quoting limits. The user picks one |
| 5 | The reference uses rigged puppets (walks, arm moves) | slide, bob, squash, flip, and swapping 2-3 poses; a real walk cycle needs extra images |
| 6 | Perspective mismatch | fix the camera angle in every prompt |
| 7 | Colour mismatch between cutout and background | a light colour grade over the whole frame |
| 8 | 200-230 images per video | a reusable asset library that grows each video |
| 9 | Hebrew/Greek words mispronounced (e.g. "ebed") | a pronunciation list sent with the voice request |
| 10 | Long TTS requests fail | chunk, retry, keep finished parts |
| 11 | Music copyright | only licensed tracks |
| 12 | Copying the channel too closely | copy the editing grammar, not their characters or exact look |
| 13 | YouTube reused-content and AI-voice disclosure | original script, images and edit; mark the AI voice when uploading |

## Going beyond the reference
2.5D parallax (separate background layers), light effects (god rays, dust, particles, fire glow), animated
infographics (counters, bars, timelines), chapter titles (YouTube chapters), an automatic thumbnail draft and end
screen, and a quality score against the reference profile after every video with lessons carried forward.

## Next steps (agreed order)
1. The user sends 9 more reference video links. Ask before each download (name, source, size); download at 720p into
   `reference/`. Measure locally (cuts, shot lengths, in-shot events, motion, colour, voice pace, pauses, music level,
   sentence lengths, story shape); look at one contact sheet per video. Combine all 10 into one style profile.
2. Build the studio: planner skill, prompt sheet, 2D engine with the device library, size/position system, visual
   adjuster, ai33pro voice connection, audio mix, sectioned render.
3. Pilot: a 3-minute test before any 25-minute video.
4. Then full videos.

## Style rule (user decision, 2026-12-03)
The reference channel's full editing style is our **base**, copied as closely as we can (rhythm, text, devices,
transitions, sound, story shape). We then **add our own styles on top**. The only things we never copy are their
actual files and brand marks: their character designs, drawings, logo, music and footage (copyright). We make our
own versions in the same style.

## Sound rule (user, 2026-12-03)
**Maximum SFX** by default (`sfx_level: max` — a sound on every text, entrance and connector, ≥0.2 s apart; Settings
has less / normal / max). **Strong ducking**: music sits 14 dB under the voice and drops another 8 dB while the voice
speaks (fast down 0.12 s, stays down through pauses < 0.5 s) → ≈ 21 dB under speech. **Louder voice**: final mix
−16 LUFS, peaks −1.5 dBTP (was −22 to match the reference; the user wants it louder).

## Build status (milestones)
- [x] **M1 (2026-12-03):** own venv (`.venv`, CustomTkinter 6), `docs/PLAN_FORMAT.md` + `docs/plan_example.json`,
  `app/ai33.py`, `app/paidcache.py` (never pay twice, tested with a fake server: crash → resume, no second submit),
  `app/planfile.py` (plan checker), `app/studio.py` (Project, Plan, Settings tabs working), `Start Studio.bat`.
  Key stored in Windows Credential Manager (keyring) instead of `.env`.
- [x] **M2 (2026-12-03):** `engine/` (Remotion 4.0.545, React 19.3.1; Montserrat + Inter): layers with
  enter (cut/rise/drop/slide/pop/fade/draw) and motion (bob/sway/pulse/drift/shake), camera (push/pull/pan/tilt/drift),
  focus (background blur + grey), world tints and grades, text styles (keyword, stack, label, big_word, number,
  bubble, chapter_title, verse_card synced to the voice with highlights), arrows/routes that draw on, dissolves, logo.
  `app/resolve.py` (plan → frame timeline; estimated timing until the voice exists; titles auto-lift above the hero),
  `app/placeholder_art.py`, `scripts/frame_strip.py`. Demo: `projects/demo-trees/out/demo.mp4` — 15 s rendered at
  720p in 18 s (about 1.2× real time, so ~30 min for 25 min at 720p; measure 1080p in the pilot).
  Render: `cd engine && npx remotion render src/index.ts Explainer <out.mp4> --public-dir=<project>/build [--width=1280 --height=720]`.
- [ ] M3: Images tab: folder/zip intake, name matching, green removal, trim, measure, ✅/❌.
  The user drops plain generated images; the tool makes the cutouts itself: (1) already-transparent PNG → kept;
  (2) green `#00FF00` background → chroma key + green-spill cleanup + soft 1–2 px edge; (3) any other background →
  fallback local AI remover (rembg, free). Then trim to visible pixels, measure, save to `assets/cut/`, show on a
  checkerboard so the user can spot a bad cut and redo just that image. Backgrounds (`bg-`) are never cut.
- [x] **M3 (2026-12-03):** `app/cutout.py` (transparent → keep; green/magenta/flat screen → CrCb chroma key with soft
  edge, spill cleanup, speck removal; else rembg AI remover, model `bria-rmbg` 1 GB downloaded once to `~/.rembg`),
  checks (cut off at edge, screen colour inside, < 400 px), `app/assets_intake.py` (folder or zip → `assets/inbox`,
  forgiving name matching, newest file wins, unchanged files skipped, `assets/index.json`, checkerboard thumbnails),
  Studio step 2 with ✅/⚠️/❌ grid, filters and "Fill missing with stand-ins". Tested on made-up images.
- **Voice match (2026-12-03, 3 paid samples = 1,344 credits; ~1.3 credits per character, so a 25-min script
  of ~25,000 characters ≈ 32,000 credits):** Liam (`elevenlabs_TX3LPaxmHKxFdv7VOQHJ`, eleven_multilingual_v2)
  at speed 1.0 = 186 wpm with long pauses (0.56 s / 0.62 s after sentences). Default now **speed 0.87 + local pause
  tightening (silence median target 0.26 s, `app/voice_tools.py`)** = 180 wpm, pauses 0.48 s, sentence gaps 0.54 s —
  the references measure 176–177 wpm, 0.46–0.48 s, ~0.5 s. Loudness: references are **-22 LUFS integrated, LRA ~3,
  peaks -3.5 dBFS**; the mix targets that (`mix_lufs` in settings). Samples in `library/voice_tests/`.
  For the faster argument style (186–194 wpm) use speed ≈ 0.90.
- [~] **M4 (2026-12-03), built; SFX/music library not made yet (needs the user's OK for its one-time cost):**
  `app/voice.py` (chunks ≤1,200 chars per voice+chapter, cache, pronunciation dictionary, pause tightening, local
  faster-whisper alignment with difflib + interpolation, scene cutting, first word at 0.05 s, `voice/words.json`),
  `app/sound.py` (11 SFX + 7 music moods, made once into `library/`), `app/mix.py` (music per segment, 2 s
  crossfades, −10.5 dB under voice, −3 dB duck while speaking, −12 dB dip on held pauses, SFX with gains and
  pre-roll, two-pass loudnorm to −22 LUFS / −3 dBTP), `app/produce.py` (free estimate → run), resolver now uses real
  timing and adds automatic SFX (pop on text, swoosh on rises, paper snap on verse cards, whoosh on world/chapter
  changes). ai33 transcript switched off (saves ~13 %). Free test `projects/free-voice-test`: 97 % words matched,
  180 wpm, −21.9 LUFS, video and audio lengths equal.
- **Engine look upgrade (2026-12-03, after the user said the test looked "so basic"):** text in two layers (outline +
  6-step 3D depth + gradient fill), blur-in entrance, "[white]" words inside keywords, torn paper note with Caveat
  handwriting writing itself, big words drawn *behind* the hero, per-layer parallax camera with constant micro-drift,
  springy tilted entrances with motion blur, squash on drops, characters breathe/sway and bounce on their spoken
  words, float motion, ground contact shadows, photo-frame layer style, exits, dust/star particles, animated film
  grain + vignette, glow for GLORY, built-in backgrounds (`bg-builtin-grid|bible_page|desk|night|glory`), arrow
  labels. Look test: `projects/look-test` (dense 7-shot plan, free cached voice), prompts in
  `docs/look_test_prompts.md`. Still to add from the reference strip: scene shrinking into a B&W photo on a desk,
  map card with a route and an icon travelling along it.
- **Minute-by-minute study of Ref 1 (all 32 min, 2026-12-03):** `reference/DEVICE_CATALOG.md` lists 52 devices with
  how often they appear. Built into the engine: crops of one painting (`camera.frame`), presenter freeze, keyhole/iris,
  flash, chapter HUD + medallion, above/sub title lines, word-by-word build, auto word swaps and label renames, red tone,
  shatter exit, big name + trait, emotes, typing bubbles / crowd bubbles / edge callout, dictionary card, recap tiles,
  ghost, aura, silhouette, split screen, grow, spin/travel on speed lines, spotlight, rays, halo, portal, fire/sepia/spot
  grades, route with a travelling icon, end screen. Test: `projects/device-reel/out/reel.mp4` (55 s, stand-in art).
  Planner rule: hold one painting 10–40 s with 3–8 crops and a new text or element every 1–3 s.
- **Ref 2 studied (all 36 min, 2026-12-03):** 11 new devices added to `reference/DEVICE_CATALOG.md` (F1–F11) and built:
  stop header with two medallions + route + number (`stops`), library word-study background (`bg-builtin-library`,
  `sub_tone`), full-page Bible verse (`plain`), strike-through correction (`exit: strike`, `strike_to`), mixed-case titles
  and multi-line subs, grid divider, circle comparison tiles, parchment memory picture on a desk, red evil glow,
  orange labels. Test: `projects/device-reel-2/out/reel2.mp4`. Pixelated memory / photo stack still to do.
- [ ] M4 (old line): Voice & Sound: TTS per paragraph via the cache, word alignment, SFX library, Suno beds, mix.
- [x] **M5 (2026-12-03):** project skill `.claude/skills/bible-explainer-studio/` — `SKILL.md` (ask title/brief +
  duration → script → plan.json → batches → PDFs → 8-line hand-over), `references/script_rules.md` (master prompt
  at 180 wpm, journey / argument formats, WEB), `references/planner_rules.md` (all measured devices → when to use them,
  rhythm, chapters, sound, variety, asset budget), `references/image_prompt_rules.md` (style blocks, green/magenta
  screen, character sheet, naming, batches). Tools: `app/prompt_pdf.py` (batched PDFs + prompts.csv),
  `app/plan_stats.py` (density check against the reference). Tested on the look test (2 batches).
- Look test with the user's 8 real images (2026-12-03): all cut out cleanly, render good; lessons → image rules
  (simpler backgrounds, one character sheet so all characters share one style).
- [x] **Render tab (2026-12-03):** `app/render.py` — 2-minute sections rendered silent, resume after a crash (manifest keyed by
  timeline + quality + section length), frame-exact join via MPEG-TS, mix.wav added once; Render tab with progress bar,
  missing-image / no-audio warnings, opens the MP4. Tested: 4 sections, 1 redone on resume, 1473/1473 frames.
- [ ] M6 rest: Preview & adjust (scene list, preview frame, size/position/flip per layer, overrides into plan.json), 3-minute pilot.

## One skill, end to end (user request, 2026-12-03)
The studio gets its **own skill** (the user's story master prompt is added into it), so the whole pipeline is ours:
1. Skill asks the user: **title only** or **title + brief**, and **duration**. Nothing else.
2. Writes the script straight away (master prompt rules + the cue tags `[[SFX]]`, `[[MOOD]]`, `[[BADGE]]`, `[[PAUSE]]`…).
3. Writes the edit plan from the script (`plan.json`: scenes, layers, text, camera, SFX, music segments, voice roles).
4. Writes the background / character cutout / prop prompts from the plan. Asks **how many batches**: 1 → one PDF,
   2 → two PDFs split evenly, and so on. Every prompt carries its exact file name.
5. The user makes the images, then gives the tool an **assets folder or a .zip**. The tool unzips, matches files to the
   plan by name, cuts out, measures, and shows green/red per asset.
6. Voice (ai33pro), BGM (Suno via ai33pro, cached library) and SFX (library) are all driven by the plan; the tool makes
   them, mixes and renders.
Story writer = the user's **SCRIPT ARCHITECT ULTRA v3** master prompt, copied to
`skill/sources/MASTER_SCRIPT_PROMPT_v3_ULTRA.md` (with the EDIT-DIRECTOR PDF and its text beside it). It already writes
the cue tags the planner reads. Adaptations when it goes into our skill:
- **Words per minute:** not locked at 150. The tool measures the chosen voice's real speed once (a short, cached
  sample) and the skill uses that number (references run 176–194; fallback 165). Word count = duration × that wpm.
- **Bible quotes:** `[[QUOTE]]`/`[[PILL]]` verses use **WEB** text, word for word; unsure facts get `[[VERIFY]]`.
- **Formats:** keep its hook types and STORY-DEBATE cast (they match the references: Henry, Richard, Lisa, Joe);
  add the measured "Entire Bible from X's perspective" journey shape as a named preset.
- **Inputs asked:** title only, or title + brief, plus duration (the prompt's TOPIC + DURATION).
- **Output:** the script goes straight on to the edit plan and the prompt PDFs (batches as the user chooses); no
  pasting between chats.

### Hard rule for every character / prop prompt (user request, 2026-12-03)
Every `ch-` and `pr-` prompt the skill writes must ask for a green-screen image so the tool can cut it out perfectly:
- Ends with this fixed block: *"isolated single subject, centred, full body visible with a small margin, on a
  perfectly flat solid pure green background (#00FF00, chroma-key green screen), no shadow on the background, no
  ground, no floor, no gradient, no other objects, even lighting"*.
- Never green in the subject itself: no green clothes, leaves or plants on cutouts (trees, plants, the serpent → use
  **magenta #FF00FF** screen instead, and the prompt says so). The skill picks the screen colour per asset and writes
  it in the plan (`screen: green|magenta`).
- Backgrounds (`bg-`) never get a screen: full painted scene, eye-level camera, empty floor area where characters stand.

## GUI (user request, 2026-12-03)
One simple desktop app in **CustomTkinter** (Python). Remotion (Node) runs hidden behind it only for preview frames and
the render. Six tabs in order, each with one main button and a green tick when done:
1 Project (paste script, pick voice + speed) → 2 Plan (the AI skill in Claude Code writes `plan.json` + `prompts.json`
into the project folder; the app picks them up) → 3 Images (prompt list with Copy buttons, missing/OK status,
thumbnails, open-folder) → 4 Voice & Sound (ai33pro voice with a credit estimate first, word alignment, music + SFX)
→ 5 Preview & Adjust (scene list, preview frame, size/position sliders, saves overrides) → 6 Render (progress bar,
resumes after a crash, opens the MP4). Settings: ai33pro key saved to local `.env` only.

### Never pay twice (crash-safe cache), user request 2026-12-03
- Every paid result (voice chunk, music track, SFX, voice list) is saved in `cache/` under a hash of its exact inputs
  (text + voice_id + model + speed + dictionary). Before any API call the tool looks there first; a hit costs nothing.
- Voice is made per paragraph, so editing one paragraph re-makes only that paragraph.
- A `ledger.json` records every paid call (time, credits, file). A task already sent but not finished is resumed by
  its `task_id` (poll again), never sent twice.
- Music and SFX live in a shared library reused by every project. Free steps (cutouts, sizing, render sections) also
  cache, so a crash resumes where it stopped.
- Before any paid step the app shows the estimated credits and waits for OK.

### Settings tab
- Paste the ai33pro key, **Test** button, saved only to local `.env`.
- **Fetch voices**: provider dropdown (elevenlabs, minimax, edge, kokoro, fishaudio, vbee, clone) → `GET /v3/voices`
  with search/language/gender filters, ▶ preview, choose. Model dropdown where the provider has models.
- Two roles: **Narrator** and **Verse reader** (optional extra voices for dialogue characters). Default narrator
  **Liam** `elevenlabs_TX3LPaxmHKxFdv7VOQHJ`, default verse **Rachel** `elevenlabs_21m00Tcm4TlvDq8ikWAM` (taken from the
  user's ScriptCut Studio v6; awaiting the user's OK). Speed slider 0.5–1.5.

### Logo (measured on Ref 1 and Ref 4, which carry the channel logo)
- Top-right corner, margin ≈1.5 % of the frame from the top and right edges, width 13.6 % of frame width
  (Ref 4: up to 23 %), height ≈10 %. White logo at **≈18 % opacity** (range 13–29 %). On screen ~94 % of the video.
- App: logo upload (PNG with transparency), position (4 corners), size and opacity sliders, default = the measured values.
  Keyword titles and badges must avoid the logo corner.

### Background music changes (measured on all 5 references)
- Clear track changes about **1–3 per 10 min** (segments 2–7 min long); softer shifts about **4 per 10 min** (every ~2.5 min).
- They fall on structure points: end of the hook (~0:35–2:00), the sponsor slot, every new chapter/stop or new
  character introduction, and the climax/resolution.
- Plan therefore carries `music_segments` (t_in, t_out, mood, track) tied to chapters/MOOD; the mixer crossfades
  ~2 s between tracks, ducks to ≈ −10.5 dB under voice, dips 12 dB on big pauses. A mood library of Suno beds
  (mystery, tension, reverent, somber, hopeful, epic) is made once and reused.

### Rules adopted from the user's EDIT-DIRECTOR v3.1 PDF (all 12 approved 2026-12-03)
Source: `C:\Users\admin\Downloads\the eleventh\EDIT-DIRECTOR-skill-v3.1.pdf`. Where it conflicts with the measured
references, the measurements win (timing comes from the real voice, not 150 wpm; keyword titles sit upper-centre, not
top-right, because the logo is top-right).
1. Script cue tags `[[SFX: impact|whoosh|riser|boom]]`, `[[MOOD: divine|warm|nocturnal|judgment|neutral]]`,
   `[[BADGE: X]]`, `[[PILL: ref]]`, `[[QUOTE: who]]`, `[[PAUSE]]`, `[[VERIFY: claim]]`. The planner consumes every cue
   (cue coverage in = out); the voice step strips them. The script skill should write them.
2. Seven colour worlds (EDEN, EXILE, PAPER, DESERT, CURSE, COSMOS, GLORY, with their hex values) chosen by MOOD;
   each MOOD also picks the music bed. A world needs ≥3 consecutive shots.
3. Density per shot: 1 hero, ≤2 support, ≤3 ambient; amounts depend on the sentence's intent.
4. Props have anchor + parent (hand, head, ground) and move with the parent.
5. Each beat withholds one thing; 3–5 motifs return ≥3 times, the last time strongest.
6. Arousal is a sawtooth; the second-strongest unit comes first, the strongest last (flag, never reorder).
7. Dialogue: speaker change = cut, one speaker per shot, the listener reacts, hold or drift camera only.
8. PAUSE = +0.8 s, music dips 12 dB for 1–2 s, camera holds.
9. Whoosh/riser are pre-roll: they end on the cut. Impact/boom land on the cut.
10. One still shot every 20–25 s; per shot ≤2 elements accelerating, ≤4 moving, 1 text animation.
11. Anti-repeat: no shot type twice in a row, max 2 of one type in any 5, none above 22 %.
12. `[[VERIFY]]` facts never appear as on-screen text; every plan ends with a short QC summary naming the 2 shots it
    is least sure about.
Also useful from the PDF: the 16 visual types, 10 camera moves, 12 prop entrances, 14 prop motions, the text style
and animation ids, the SFX/music ids, the prop size table, the asset naming rule and the manifest/prompts/storyboard files.

## User answers (2026-12-02)
- References: the user wants only **3 more** videos studied (4 in total, not 10): `lmWp8x2bJgw`, `gnxFB8lU7fk`, `f8WkeH61qsA`.
  yt-dlp is blocked by YouTube's bot check on this PC, so the user downloads them by hand into `reference/`.
- ai33pro API: docs saved in `docs/ai33pro_api.md`. The key is stored in **Windows Credential Manager** (keyring,
  service `bible-explainer-studio`), never in a file (the first key was pasted in chat; the user was advised to regenerate it).
- Image tool: "other"; the user will use whatever tool we suggest. Prompts stay tool-neutral (plain English, no tool syntax).
- Bible translation: left to us → **WEB** (World English Bible): public domain, modern wording, reads cleanly in TTS.
- Music: **Suno via the ai33pro API** (instrumental beds per mood, cached and reused). Sound effects also via ai33pro.
