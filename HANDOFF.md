# HANDOFF — read this first (written 2026-12-03; **latest state: section "Update 2026-12-04" at the end**)

## Who / how to talk
The user is a beginner, writes Hinglish; reply in **simple English, short steps, short messages**. They said not to worry
about ai33pro credits for quality, but still **show the cost estimate before every paid step**. Never paste API keys.

## Read these files (they hold everything decided)
1. `PLAN.md` — every decision, rules, milestones and status (long; skim headings).
2. `docs/memory/*.md` — memory notes (style locked, sound preferences, presenter design). Same notes exist in
   Claude's project memory.
3. Skill `.claude/skills/bible-explainer-studio/` — `SKILL.md` + `references/planner_rules.md`, `image_prompt_rules.md`,
   `script_rules.md`. **Plans must follow these rules** (the user's main worry: "lock the style, don't forget it").
4. `reference/DEVICE_CATALOG.md` (~80 devices from 5 reference videos), `reference/STYLE_PROFILE.md` (numbers),
   `reference/REF5_OPENING_BREAKDOWN.md`, `docs/PLAN_FORMAT.md` (all plan.json fields incl. v1.1 additions).

## What works (all tested)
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

## Status (updated 2026-12-03, 9 PM; the old chat was exported to Downloads as a backup)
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

## Next (in this order)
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

## Other open items
- GitHub: folder is a git repo (1 clean commit, images/music/videos/keys ignored). `gh` installed; `gh auth login --web`
  was started (code 6908-1D90, may have expired) — if the user says done, check `gh auth status`, then
  `gh repo create bible-explainer-studio --private --source . --push`. Re-run login if needed.
- Preview & adjust screen (step 4 of the Studio page) — still a placeholder.
- Verse voice: still Liam; Rachel waiting for the user's yes/no. Character voice for Richard not chosen.
- Ref 5 opening replica (`projects/ref5-opening`): rendered with stand-ins + voice; waiting for the user's 14 images
  (`PROMPTS.md`). Ref 4 demo (`projects/ref4-demo`) done with real images.
- Remind once: regenerate the ai33pro key that was pasted in chat.

## Update 2026-12-03 (late): plan v2 written
- Frame study done for Ref A and Ref 4 (bible §5), user confirmed.
- `projects/who-was-jesus/build_plan.py` = **v2** (v1 kept as `build_plan_v1.py` / `plan_v1.json`): 72 scenes (v1: 53),
  same spoken text per chapter (asserted → cached voice, 0 credits), same 56 assets (0 new images), no `hold`,
  opening montage of 8 shots in ~20 s, mix line in `qc.warnings`. `planfile.py`: 0 errors; `plan_stats.py`: "dense enough".
- Next: user OK → `app/resolve.py projects/who-was-jesus --settings app_settings.json` → `app/render.py ... 720` preview
  → 1080 final. Layout check (`app/layout_check.py`) is still not built.


## Update 2026-12-04 — what is new (read this; it overrides older lines above)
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
