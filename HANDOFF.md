# HANDOFF — read this first (Status now = 2026-12-07, Muse handoff + competitor style locked)

> **MANDATORY AGENT PROTOCOL (START & END OF EVERY SESSION):**
> 1. **START FIRST:** Always read this `HANDOFF.md` **before** doing any work.
> 2. **IMAGE PROMPTS RULE (MANDATORY):** Before writing ANY image prompt (`plan.json`, `prompts.csv`, `prompts_batch_*.pdf`), **check `docs/STYLE_PROMPT_EXAMPLES.md` and `.claude/skills/bible-explainer-studio/references/image_prompt_rules.md` FIRST** so every Character, Prop, and Layer (`bg`/`mid`/`fg`) prompt follows the upgraded competitor-grade style examples and produces high-contrast, impressive output.
> 3. **END ALWAYS:** At the end of every task, update **"Status now"** below and rebuild **`HANDOFF.pdf`** so `HANDOFF.pdf` is always up to date.

**Talking to the user:** beginner, writes Hinglish → simple English / Hinglish, short steps, short messages. Show the ai33pro cost
before every paid step and wait for a yes. Never paste API keys. **User rule: script & story come first (never force rigid time buckets onto a script); ask before any paid step or unrequested render.** New machine / other agent: `AGENT_START.md` first.

## Status now (this section wins over everything under "History")

### Latest (2026-12-06 — video #1 "Why Did Jesus Pray to God If He Is God?" planned, 11 min)
- New logo `library/logo.png` ("Why In The Bible", old one = `library/logo_old_square.png`), top-right only, 16 % wide,
  65 % opacity — approved on `export/logo_preview/*.jpg`. Saved in app_settings.json.
- Project `projects/why-jesus-prayed/`: `script.md` (1,792 words, all 21 quotes checked word for word on ebible.org WEB),
  `assets_prayed.py` (70 assets: 57 new in the 2026-12-06 editorial-ink style + 13 reused from why-didnt-people-help-jesus,
  copied to assets/inbox and taken in), `build_plan.py` → `plan.json` (137 scenes, 64 shots, opening `pov_drop`).
- All 9 engagement moments the owner asked for are in (bible §10). Checks: planfile 0 ✗ · plan_stats 20.2 events/min ·
  layout.py 0 errors (with stand-ins for the 57 missing images — re-run after the real images).
- Prompts: `projects/why-jesus-prayed/prompts_batch_1.pdf` (1 PDF, 57 images, owner chose 1). Next: owner makes images →
- Images in (2026-12-06, `Downloads/prayer_batch1_images.zip`, 57/57): intake 66 ok, 4 warn. Fixed by hand in assets/cut
  (a re-intake would undo it): green sliver between `pr-god-hands-01`, pink spill on `pr-fg-reeds-01`. layout.py 0 errors
  with real images. Stills: `out/stills/sheet.jpg`. Removed code clouds (blobs) and code storm waves (brown bands).
  Engine bug: text `timeline` with word labels in `defs` shows "NaN" — replaced by a ruler here; fix the template later.
- Voice made (owner said yes; 10,515 credits), mix −16.0 LUFS. **Final rendered:**
  `projects/why-jesus-prayed/out/Why_Did_Jesus_Pray_to_God_If_He_Is_God_1080p.mp4` (11:04, 1080p30, render_qa 0 issues).
  The "ONE GOD 1" chapter card (5 s plain, flagged blank) was replaced by the glory crown + chapter title.
- `app/render.py` now renders per piece (owner's request): fingerprint per 30-s piece + ffprobe check; only missing,
  changed or broken pieces re-render, then the fast TS join. Tested (0 / 2 / 1 pieces). Manifest version 2.
  intake → voice/music/SFX (cost first; music moods all exist, SFX all exist) → 720p preview → render_qa → 1080p.

### Latest (2026-12-06 — "Why In The Bible" channel plan + Top 40 PDF)
- vidIQ research (Paper & Grace account, ~4,870 credits left): channel name DECIDED **Why In The Bible**
  (@WhyInTheBible, free on YouTube 4 Dec); every title starts with "Why…", search-driven + debate (pinned question).
- Master topic list with hooks, briefs, search data, debate/safety tags: `docs/WHY_TOP40.md` → **`docs/WHY_TOP40.pdf`**
  (7 pages). #7 Tattoos is already rendered. Older lists: `docs/WHY_TOP20_DEBATE.md`, `docs/WHY_CHANNEL_PLAN.md`,
  `docs/VIRAL_TOPICS_50.md`.
- Next: video #1 "Why Did Jesus Pray to God If He Is God?" — skill started, waiting for the owner's duration answer.

### Latest (2026-12-06 — Ref 10 "The Entire Bible Drawn and Explained" first 3 min locked)
- Owner asked to lock every device of https://www.youtube.com/watch?v=mTPHF1iDUwA (Bible Animations, 3:21:56), first 3 min
  above all; then said "enough, lock what is done". Studied 0:00–3:00 from REAL frames (built-in browser: seek + canvas
  grab every 1 s, 0.5 s in 0:00–0:20; contact sheets). Shot list: `reference/study_Ref10/FIRST_3_MIN.md`.
- Locked devices **J1–J31** in `reference/DEVICE_CATALOG.md` (category shelf, word-by-word title, number ladder,
  tilted picture cards, converging arrows, theme emblems, fixed overlay + montage, swapping split, card flip, meaning
  shape, zoom into card, book trail map, echo, colour-washed chapter card …); rules in `docs/EDITING_STYLE_BIBLE.md` §9
  and planner_rules "Ref 10 rules"; export/agent_package/rules copies appended.
- **Engine batch built the same day** (owner: "Yes, build them"): text styles `shelf`, `shape`, `subscribe`, `quiet`
  (new file `engine/src/Ref10.tsx`, THIN_FONT in fonts.ts); text fields `swap: "dissolve"`, `hold_scenes: N`, `build` on
  `stack`; layer fields `tilt3d`, `flip_to`, `echo`; `poses` now work on bg layers (split halves / cards). Wired in
  resolve.py (+ NEW_Y defaults), layout.py boxes, planfile.py TEXT_STYLES; documented in docs/PLAN_FORMAT.md "Ref 10 devices"
  (+ export copy). Checked on stills: `projects/ref10-device-test/` (make_plan.py → plan.json, out/sheet.jpg). tsc clean.
  Only J14 (structure diagram) has no dedicated template yet (tiles + arrows work). export/agent_package/tools/resolve.py NOT synced.
- vidIQ video_watch was tried first (~305 vidIQ credits): its text for most ranges was INVENTED (wrong books/scenes) —
  do not use it as evidence. 3:00–3:21:56 of the video is not studied.
- **Pushed 2026-12-06** (commit 85e6c16: Ref 10 + engine batch + render/voice pipeline fixes). Left out on purpose:
  GeoGlobe session files (GeoGlobeTales/, geo projects, export/agent_package/tools/resolve.py), project assets/outputs.
  Voice A/B (v2 vs v3) verdict still pending from the owner.

### Latest (2026-12-06 — v3 emotion-tag voice test, ai33pro vs ElevenLabs direct)
- Tested `eleven_v3` audio tags ([sad] [whispers] [angry] [excited] …) in 2 rounds: round 1 = 1 short sentence × 10 tags,
  round 2 = 5 passages (~300 chars) tagged vs untagged. Paths: ai33pro (David) and ElevenLabs direct (Brian, user's FREE key).
  Clips: `library/voice_tests/emotions/`, `emotions2/` (+ zips). Spent ~4,400 ai33pro credits + ~1,950 ElevenLabs chars in total.
- Findings: both paths understand the tags (never read aloud); the effect is small and inconsistent; tagged ≈ untagged —
  the **wording** drives the emotion; no measurable win for ElevenLabs direct; [whispers] not clearly realised by either.
  The user's free ElevenLabs key cannot use library voices (David) — ai33pro stays the voice path.
- Our videos still use `eleven_multilingual_v2` + mix LRA 3 dB (flattens dynamics). Open decision for the user: try v3 for a
  whole chapter by ear, loosen mix LRA to ~7 dB. Per-scene emotion tags NOT built (low value per the tests).
- ElevenLabs key is in git-ignored `.env` (ELEVENLABS_API_KEY); the user will reset it (it was pasted in chat).
- Also today (not yet pushed): render.py retries failed sections, lighter GPU worker (cores//3 tabs), x264 preset kept
  per video (new = veryfast); resolve.py newest image wins + intake deletes stale stand-ins; placeholder_art never shadows
  real images; paidcache clears HTTP-4xx refusals; voice.prefetch waits on ai33pro 429 queue-full. Tattoo video rendered:
  `projects/why-did-god-forbid-tattoos/out/Why_Did_God_Forbid_Tattoos_1080p.mp4` (12:15, QA 0 issues).
- Chapter-1 A/B (2026-12-06): `library/voice_tests/ch1_compare/` A = v2 (current) vs B = eleven_v3 (test project
  `projects/tattoos-ch1-v3-test`, 1,729 credits). v3: word match 99.3 % (v2 98.2 %), pitch movement 53.6 vs 52.5 Hz,
  final loudness range 2.1 vs 2.0 LU — measurably the same. CORRECTION: the mix does NOT flatten the voice (loudnorm
  linear=true; mix_lra is only a ceiling, already 7); narration is naturally ~2 LU. Waiting for the user's ear verdict
  on A vs B before switching the default model.

### Latest (2026-12-06 — Bible Explainer Studio: Competitor Character / Prop / Layer Style Upgrade)
- **Competitor Style Observation & Prompt Examples Added (`docs/STYLE_PROMPT_EXAMPLES.md`):**
  - Studied competitor frame sheets (`reference/study_new/V1–V9`, `study_Ref3`, `study_Ref4`, `study_RefA`) vs. our earlier renders (`projects/why-jesus-killed-v3/assets/`).
  - **Characters:** Upgraded from faceless pastel storybook cartoons to **crisp pure white + cool-grey 2-tone cel-shaded monochrome editorial ink cutouts** with bold black vector-ink outlines and expressive semi-realistic comic faces (eyes, brows, mouths, drapery folds). Our presenter keeps our unique **deep teal robe + mustard sash + brown satchel** in matching crisp editorial ink quality (never copy their bowl-head).
  - **Props (3 Tiers):** Tier A inked monochrome story/architecture props; Tier B tactile selective-colour hero props (coins, torches, torn parchment maps, wooden desks); Tier C graphic emblems & interactive inked hands.
  - **Layers (`bg` + `mid` + `hero` + `fg`):** Added detailed example prompts for **lineless** atmospheric painted `bg-*` backgrounds (instant figure-ground pop), `pr-mid-*` midground cutouts (`0.85×`), and blurred dark `ch-fg-*` / `pr-fg-*` dirty-frame foreground cutouts (`1.45×`: over-the-shoulder watcher, crowd heads row, olive branches, artist hand with marker) + a 4-layer JSON composition recipe.
  - **Updated Rules & Docs:** `.claude/skills/bible-explainer-studio/references/image_prompt_rules.md`, `SKILL.md`, `docs/EDITING_STYLE_BIBLE.md` (§8), `CLAUDE.md`, `AGENT_START.md`, `FOR_ANY_AI_AGENT.md`, and `docs/memory/art-style-competitor-upgrade.md`.
  - **Mandatory Rule:** Always check `docs/STYLE_PROMPT_EXAMPLES.md` **before** writing any image prompts so output quality stays high.
- **Muse Handoff Created (`export/MUSE_HANDOFF.md` + `export/MUSE_HANDOFF.pdf`):** Complete read-first guide for `muse.ai` covering ground rules, reading order, mandatory `#231F20` Character/Prop/4-Layer art style (`docs/STYLE_PROMPT_EXAMPLES.md`), Gate A/B/C commands, Mode A (video package creation), and Mode B (frame-by-frame reference study); `export/muse_bundle.zip` upgraded from 3 videos to **all 14 visual reference folders (13+ studied videos, ~253 devices + Ref 10 shot list)**.
- **New 1-Min Video Completed (`projects/why-didnt-people-help-jesus/`):**
  - Final MP4: `projects/why-didnt-people-help-jesus/out/Why_Didnt_People_Help_Jesus_During_the_Crucifixion_1080p.mp4` (`1920x1080`, `30 fps`, **72.68 s**, `13 scenes / 169 words`, `8 held shots`, `4-layer depth`).
  - All 19 real competitor-style images imported (`17 ok, 2 minor edge-margin warnings, 0 failed, 0 missing`); voice + mix generated (`1,120 credits`, cached).
  - Checks passed: `planfile.py` ("Everything checks out."), `plan_stats.py` ("looks dense enough"), `layout.py` (**0 errors**, 1 warning), `render_qa.py` (`0 black`, `1 blank` `0.5 s` at `50.8 s` verified as the `defocus` transition into `s010`). Remind user to rotate the ai33pro key pasted in chat.

### Earlier (2026-12-06 — GeoGlobeTales V2 & Snake Island Short)
- **GeoGlobeTales Device Pack V2 (2026-12-05/06):** 79 of 88 devices + 9 of 15 looks built in `engine/src/Geo*.tsx` (`GeoDevices.tsx`, `GeoDevices2.tsx`, `GeoDevices3.tsx`, `GeoDevices4.tsx`, `GeoMapExtras.tsx`, `GeoMap.tsx`). Test reels: `projects/geo-device-pack-v2..v2f`.
- **Snake Island V2 Short Completed (`projects/snake-island-v2/`):**
  - Final MP4: `projects/snake-island-v2/out/Why_the_Navy_Guards_Snake_Island_1080p.mp4` (`1080×1920`, `30 fps`, **102.13 s**, 19 scenes / 271 words).
  - Custom ElevenLabs VO uploaded by user, tightened & word-aligned locally via `align_uploaded_voice.py` (`0.26 s` median pause, `0.967` word match) — 0 paid credits spent.
  - All checks passed: `planfile.py` clean · `layout.py` **0 errors, 0 warnings** · `render_qa.py` **0 blank, 0 black, 0 issues**.
- **Master GeoGlobe Handoff & Specs:** `C:\Users\admin\Documents\GeoGlobeTales\HANDOFF.md` (and `HANDOFF.pdf`), `GEOGLOBETALES_DEVICE_LOCK_V2.md`, `ASSET_PROMPTS.md`.
- **Solved GeoGlobe Gotchas:**
  - `words_of()` splits `4,000` at the comma (`4,` + `000`) — write `4000`/`430000` in spoken `scene["text"]` (keep `4,000` in visual blocks) and anchor `at_word` to non-comma words.
  - `cont: true` merges `highlights`, `routes`, `pins`, `brackets` only — put `circles`/`shapes` on the opening scene of a shot.
  - Zoomed-in ocean on `light`/`parchment`/`relief`/`satellite_dark` can trigger `render_qa` blank/black — frame nearby coastline (`zoom ~8.4–9.6`) or use `satellite` + frame-0 elements.
  - Always re-run `resolve.py` after `mix.py` so `timeline.json` links `"audio": "voice/mix.wav"`.
  - Use `npx.cmd` in Windows PowerShell for `remotion still`.

### Done (Earlier Bible Explainer Studio Milestones — 2026-12-04)
- **Style is locked and studied:** `docs/EDITING_STYLE_BIBLE.md` = mixed style of all references (§1 technique names,
  §3 decision table, §4 hard rules, §5 frame studies of Ref 3 / Ref A / Ref 4, §6 eight new refs, §7 signature devices).
  8 new reference videos studied every frame → `reference/NEW_REFS_FRAME_STUDY.md` (136 devices). ≈ 222 devices total.
- **Voice:** narrator + verse = ElevenLabs **David** (`elevenlabs_gSaBu1pZi4Eb56QGbOoS`), speed **0.92**, word budget
  = minutes × 165. `app_settings.json` is not in git (example: `app_settings.example.json`).
- **Engine:** new devices batch 1 + batch 2 (`engine/src/Templates.tsx`), held shots (`"cont": true`), 16 signature
  devices (date/map, clock, morph, choice, oil-lamp mascot, storm→dawn, recap, golden thread, myth vs Bible, compare,
  artifact, guess, POV, hidden lamp, `say` pronunciation, shofar chapter logo). Fields: `docs/PLAN_FORMAT.md`.
  ⚠ Engine TypeScript of batch 2 not compiled yet on this PC (`npm install` in `engine/` not run).
- **Quality gates:** `app/planfile.py` (now FAILS on keyword > 25 %, same device 3× in a row, < 5 devices per chapter,
  < 6 signature devices) · `app/plan_stats.py` · `app/layout.py <proj>` (out of frame, overlaps, too-fast props,
  shots ≥ 4 s, 3–4 layers, motion per chapter; 0 errors needed) · `scripts/render_qa.py <video>` (no blanks).
  Run Python with `-I -X utf8` in Git Bash, or the ✓/✗ signs crash the print.
- **Projects:**
  - `projects/why-jesus-killed-v3/` — our latest plan (47 held shots, 37 FX layers), rendered 2026-12-04 01:50
    (before signature batch 2). v2 and the other agent's version are kept for comparison (75 % vs our older 72 %).
  - `projects/who-was-jesus/` — pilot. v1 rendered (3:08). **Plan v2** written 2026-12-03 (`build_plan.py`, 72 scenes,
    same words → cached voice 0 credits, same 56 images; v1 kept as `build_plan_v1.py` / `plan_v1.json`). User said
    "not now" to its preview. ⚠ v2 is **outdated**: it fails the new planfile variety checks (50/99 texts are plain
    keywords) and its painting changes every ~2.5 s, against the newer "held shots ≥ 4 s" rule (memory pace-and-layers).
    Re-plan it like v3 before any render.
- **Bundles for other AIs:** `export/package.zip` (agent package + validators; rubric `export/RATING_RUBRIC.md`) and
  **`export/muse_bundle.zip`** (24 MB: `00_PROMPT_FOR_MUSE.md` + style rules + all frame sheets) so muse.ai can study
  more references frame by frame in the same format as bible §5. Its answers → paste back → add to the bible.
- GitHub: `origin` = github.com/ravibadra9/bible-explainer-studio (logged in, main up to date at `6e5114f`).
  Images, voice, music, renders stay on this PC (git-ignored).

### Next (in this order — ask the user before each)
1. `cd engine && npm install`, then check one still frame of each batch-2 template.
2. Re-plan the pilot `who-was-jesus` (or the next new video) with held shots + signature devices, so it passes planfile,
   plan_stats and layout.py. Then ask → 720p preview → `render_qa.py` → 1080p.
3. If the user brings muse.ai results: add each video as a §5 section + §1/§3 rows in the bible (same format).
4. Ideas: sound-per-device study, local WEB Bible for verse checks, one art style for backgrounds and characters,
   then a full new video and rate it again (target 90–95 %).

### Open questions waiting on the user
- Render v4 / a new video with the 16 signature devices? (user said: templates only until asked)
- Paid extras need a yes each time: `say` pronunciation clips and the shofar logo (ai33pro; show the cost first).
- Character voice for Richard not chosen yet.
- Ref 5 opening replica (`projects/ref5-opening`) still waits for the user's 14 images (`PROMPTS.md`).
- Credits: the why-jesus-killed run cost 10,825 by balance but 6,968 by our ledger (3,857 unexplained); check the
  ai33pro usage page. Remind once: regenerate the ai33pro key that was pasted in an old chat.

---

# History (older notes — may be outdated; "Status now" above wins)

## Old HANDOFF (written 2026-12-03, updated until 2026-12-04 early morning)

### Who / how to talk
The user is a beginner, writes Hinglish; reply in **simple English, short steps, short messages**. They said not to worry
about ai33pro credits for quality, but still **show the cost estimate before every paid step**. Never paste API keys.

### Read these files (they hold everything decided)
1. `PLAN.md` — every decision, rules, milestones and status (long; skim headings).
2. `docs/memory/*.md` — memory notes (style locked, sound preferences, presenter design). Same notes exist in
   Claude's project memory.
3. Skill `.claude/skills/bible-explainer-studio/` — `SKILL.md` + `references/planner_rules.md`, `image_prompt_rules.md`,
   `script_rules.md`. **Plans must follow these rules** (the user's main worry: "lock the style, don't forget it").
4. `reference/DEVICE_CATALOG.md` (~80 devices from 5 reference videos), `reference/STYLE_PROFILE.md` (numbers),
   `reference/REF5_OPENING_BREAKDOWN.md`, `docs/PLAN_FORMAT.md` (all plan.json fields incl. v1.1 additions).

### What works (all tested)
- App `Start Studio.bat` (CustomTkinter, 3 pages: Studio steps 1–4, Render, Settings). Steps 1 plan, 2 images
  (folder/zip → green/magenta key / AI remover → ✅⚠️❌), 3 voice+music+SFX (cost first, never-pay-twice cache),
  **Render** (`app/render.py`: 2-min sections, resume, frame-exact MPEG-TS join, adds mix.wav, opens MP4).
- Engine `engine/` (Remotion 4.0.545). Python env `.venv` (`-I` flag; local imports via sys.path in each module).
  Commands: `.venv/Scripts/python -I app/planfile.py <plan>` · `app/plan_stats.py <plan>` · `app/prompt_pdf.py <proj> <batches>`
  · `app/assets_intake.py <proj> [zip|folder]` · `app/render.py <proj> 1080|720`.
- Voice (OLD, replaced 2026-12-04 by David, see the end): Liam `elevenlabs_TX3LPaxmHKxFdv7VOQHJ`, eleven_multilingual_v2, speed 0.87 + local pause tightening →
  ~180 wpm. ≈1.12 credits/char (ai33 transcript is switched off). Key in Windows Credential Manager.
- Sound: 30 SFX (`library/sfx`; the 9 new ones have no pitch variants yet), music moods made: **mystery, warm, somber, hopeful** (`library/music`).
  Max SFX, hard ducking, mix −16 LUFS (user preferences).

### Status (updated 2026-12-03, 9 PM; the old chat was exported to Downloads as a backup)
**Pilot "Who Was Jesus? Why He Died?" v1 is rendered:** `projects/who-was-jesus/out/Who_Was_Jesus_Why_He_Died_1080p.mp4`
(3:08, 53 scenes, 56 images all imported, voice + 4 music moods + 30 SFX mixed; ≈14,800 ai33pro credits spent; the
voice is cached, so re-planning with the SAME script text costs 0 credits).
Files: `build_plan.py` (scenes; re-run → plan.json), `fill_prompts.py` (prompts), `prompts_batch_1.pdf`.

**User verdict on v1: not good enough.** Problems:
1. Looked like it copied only one reference (the Ref 4 demo pattern: presenter on grid, Richard, numbered, counters).
2. Felt "stuck / hung": camera `hold`/`drift` on 23 scenes → still stretches of 1.5–3.7 s (measured with freezedetect).
3. Opening boring (dark iris ~1.5 s before anything moves).
4. Must have no element outside the frame and no needless overlap.
5. Small: code clouds look like white blobs on painted skies (remove); end-screen boxes behind the presenter;
   an empty grid moment at ~1:04.

### Next (in this order)
1. Frame study (user will give the reference paths in the new chat): Ref 3 is DONE (`docs/EDITING_STYLE_BIBLE.md` §5,
   sheets in `reference/study_Ref3/`). DONE too (2026-12-03): Ref A and Ref 4 sections in §5 (sheets in `reference/study_RefA/`, `reference/study_Ref4/`). Older note: Ref A (`reference/bible_animations.mp4`, sheets in
   `reference/study_RefA/`, 13 × 2 min), Ref 4 (only rough study so far) and any new references the user gives.
   Method: ffmpeg `fps=1/4,scale=320,drawtext time,tile=6x5` → read the sheets → add a section per ref to §5 of the
   bible (structure, new devices, pace) → save after EACH video (the 5-hour limit can run out midway).
   Ref 1 and Ref 2 were already studied minute by minute (`reference/DEVICE_CATALOG.md`); Ref 5 = Ref 2 at 60 fps.
2. Build `app/layout_check.py` (reads `build/timeline.json`: layer boxes with real image aspect and camera.frame zoom,
   text boxes estimated from font size; flags out-of-frame, text over faces, text-on-text overlap, still camera).
3. Plan v2 of the pilot following `docs/EDITING_STYLE_BIBLE.md` (mix all refs, no hold, strong opening montage).
   Same script → no new voice cost. Maybe 2–3 new images (e.g. a foreground olive branch).
4. Engine: make `hold`/`drift` always move a little (slow push), drop clouds on painted skies.
5. Render speed (measured: ≈ real time; GPU `--gl=angle` only ≈10 % faster; NVENC not usable by Remotion on Windows):
   add `--gl=angle`, bundle once for all sections, 720p preview before the 1080p final.
6. Master prompt for other AI agents (paused by the user; source = CLAUDE.md + EDITING_STYLE_BIBLE + skill rules).

### Other open items
- GitHub: folder is a git repo (1 clean commit, images/music/videos/keys ignored). `gh` installed; `gh auth login --web`
  was started (code 6908-1D90, may have expired) — if the user says done, check `gh auth status`, then
  `gh repo create bible-explainer-studio --private --source . --push`. Re-run login if needed.
- Preview & adjust screen (step 4 of the Studio page) — still a placeholder.
- Verse voice: still Liam; Rachel waiting for the user's yes/no. Character voice for Richard not chosen.
- Ref 5 opening replica (`projects/ref5-opening`): rendered with stand-ins + voice; waiting for the user's 14 images
  (`PROMPTS.md`). Ref 4 demo (`projects/ref4-demo`) done with real images.
- Remind once: regenerate the ai33pro key that was pasted in chat.

### Update 2026-12-03 (late): plan v2 written
- Frame study done for Ref A and Ref 4 (bible §5), user confirmed.
- `projects/who-was-jesus/build_plan.py` = **v2** (v1 kept as `build_plan_v1.py` / `plan_v1.json`): 72 scenes (v1: 53),
  same spoken text per chapter (asserted → cached voice, 0 credits), same 56 assets (0 new images), no `hold`,
  opening montage of 8 shots in ~20 s, mix line in `qc.warnings`. `planfile.py`: 0 errors; `plan_stats.py`: "dense enough".
- Next: user OK → `app/resolve.py projects/who-was-jesus --settings app_settings.json` → `app/render.py ... 720` preview
  → 1080 final. Layout check (`app/layout_check.py`) is still not built.


### Update 2026-12-04 — what is new (read this; it overrides older lines above)
**Voice:** narrator + verse = **David - Engaging, Professional & Clear** `elevenlabs_gSaBu1pZi4Eb56QGbOoS`, speed **0.92**
(picked by the user after matching the competitor narrator; Liam ranked #208 of 407). Word budget = minutes × **165**.
`app_settings.json` is not in git — set these two values in Settings on a new PC. Tools: `scripts/voice_print.py`.

**Style study:** 8 new reference videos studied frame by frame (every frame + every shot) →
`reference/NEW_REFS_FRAME_STUDY.md` (§1 numbers, §5 full inventory: E1–E25, T1–T59, C1–C38, S1–S14 = 136 devices),
`docs/EDITING_STYLE_BIBLE.md` §6, planner_rules "Frame-study rules". Total locked devices ≈ 222 (86 old + 136 new).
Key numbers: keyword text exactly on the spoken word; SFX 0–2 frames after the cut; cuts mid-sentence on keywords.

**Engine (all checked on rendered frames):** batch 1 (defocus / dip_black / slide_down transitions, slam_big, type,
fly_l/fly_r, caption_bar, tint, fill_at, letterbox, motion blur) and batch 2 in `engine/src/Templates.tsx` (acronym,
evidence, sticky, ruler, orbit, branch, equation, quote_badge, bars, pause, measure, progress, bible_map, distance,
pyramid, chapter_card, word_study, count_tiles, lens, pixelate, skew panels, label pointer, DAY tags). Fields:
`docs/PLAN_FORMAT.md` (sections "New devices" and "Batch 2 templates").

**Layout safety (user's top complaints: out of frame, overlaps, too-fast props; plus empty boards):**
`app/layout.py` checks and auto-fixes inside `app/resolve.py`; `python app/layout.py <proj>` must show 0 errors;
after render `scripts/render_qa.py <video>`. Rules: planner_rules "Layout safety rules". Never hand over a render
without both checks.

**Projects:**
- `projects/why-jesus-killed/` — another agent's plan (Claude 5.5 with export/package.zip), rendered as given in David's
  voice, rated **75 %** vs our old demo **72 %**; with our layout fixes: 82 errors → 0, blank screen 14.3 s → 1.0 s.
- `projects/why-jesus-killed-v2/` — **our own plan** for the same script + same 53 images (`build_plan.py`, 79 scenes,
  all new devices); voice/music reused from cache (0 credits). Rendered for the user to judge.
- Images, voice, music and renders stay on this PC (git-ignored); the 53 images came from
  `why-jesus-killed_assets (1).zip` in Downloads.

**Agent package:** `export/package.zip` (rules, demo, validators + `tools/layout_check.py` that works without images).
Rubric for rating other agents: `export/RATING_RUBRIC.md` (kept outside the zip).

**Fixed today:** green-screen cutout when figures touch the image edge; ai33 "server busy" while polling now retries.
`scripts/produce_cached.py <proj>` makes voice/mix only from cache (no key, can never spend).
**Credits note:** the why-jesus-killed run cost 10,825 by balance but 6,968 by our ledger — 3,857 unexplained (check ai33
usage page); treat music cost estimates as unsure.

**Next ideas:** sound-per-device study (which SFX each device uses); WEB Bible local copy for verse checks; one art
style for backgrounds and characters; then a full new video with the new devices and rate again (target 90–95 %).

## 2026-12-04 (late) — Render Tool + agent directions
- `Render Tool.bat` → `app/render_tool.py`: paste any agent's plan.json, pick images (folder/zip), own sounds, logo
  (drag on a preview, size, opacity, lock), output folder → Check only (free) / START. Live CPU/RAM/GPU/VRAM, speed, ETA.
- `app/render.py`: 30 s sections, GPU worker (`--gl=angle`) + CPU worker (`--gl=swangle`) in parallel, resume, GPU-crash retry on CPU.
- Voice parts and SFX are requested in parallel (`voice.prefetch`, `sound.make_library(workers=4)`); own SFX by file name.
- Shofar / `audio_logo` removed (owner). v3 plan fixed: passes planfile (0 ✗) and layout (0 errors), 12 signature devices.
- Any agent: `FOR_ANY_AI_AGENT.md` (fetch → topic → plan.json + image prompts / assets.zip, never paid steps or render).
