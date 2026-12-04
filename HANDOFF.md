# HANDOFF — read this first (Status now = 2026-12-04, ~9 PM IST)

**Talking to the user:** beginner, writes Hinglish → simple English, short steps, short messages. Show the ai33pro cost
before every paid step and wait for a yes. Never paste API keys. **User rule (2026-12-04): do nothing without asking;
never render until the user says so.** New machine / other agent: `AGENT_START.md` first.

## Status now (this section wins over everything under "History")

### Done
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
