---
name: bible-explainer-studio
description: Makes a long-form 16:9 Bible explainer video package in the editing style of the "Bible Animations" channel — asks for a title (or title + brief) and a duration, then writes the script, the edit plan (plan.json for the local Bible Explainer Studio app) and the background / character / prop image prompts as PDFs in the number of batches the user wants. Use whenever the user in this studio asks for a new video, a script, an edit plan, image prompts, or gives a Bible topic or title with a length.
---

# Bible Explainer Studio — the brain

The user is a beginner who writes Hinglish. Reply in **simple English, short steps**. They are careful with usage:
do not re-read big files you already know, do not look at images unless asked, and keep chat messages short —
the work goes into files.

Everything is grounded in measurements of the reference channel. Read these **once per run** (they are the rules):
- `references/planner_rules.md` — how to turn sentences into scenes (devices, timing, density, chapters, sound)
- `references/image_prompt_rules.md` — style blocks, green screen, character sheet, naming
- `docs/STYLE_PROMPT_EXAMPLES.md` — **MUST READ before writing any image prompt**: detailed competitor-grade Character, Prop, and Layer (`bg`/`mid`/`fg`) example prompts
- `references/script_rules.md` — how to use the master script prompt here
- Only if something is unclear: `docs/PLAN_FORMAT.md` (exact JSON fields), `reference/DEVICE_CATALOG.md`,
  `reference/STYLE_PROFILE.md`.

## Step 0 — ask (one message, nothing else)
Ask exactly two things, then stop and wait:
1. **Title** — or title + a short brief (what angle, what to include).
2. **Duration** in minutes (default 25).

## Step 1 — script (start right after the answer)
Follow `references/script_rules.md` (the user's SCRIPT ARCHITECT ULTRA v3 prompt, adapted). Pick the format:
**journey** ("the entire Bible from X's perspective", stops in Bible order) or **argument** (a hard question answered).
Word budget = duration × **165** (narrator David at speed 0.92 + pause tightening ≈ 160–165 wpm; competitor 153–180). Keep the inline cues (`[[SFX]]`,
`[[MOOD]]`, `[[BADGE]]`, `[[PILL]]`, `[[QUOTE]]`, `[[PAUSE]]`, `[[VERIFY]]`). Every quoted verse is **WEB**, word for word.

Make the project folder `projects/<short-slug>/` and save `script.md` (with cues and headings). Show the user only
the 8-line auto-settings, the act/chapter list and the word count — not the whole script — and continue.

## Step 2 — edit plan
Turn the script into `projects/<slug>/plan.json` following `references/planner_rules.md` and `docs/PLAN_FORMAT.md`.
For long scripts write it in chapter-sized parts (use a small Python helper that appends scenes) instead of one giant
message. Then validate — this is mandatory:
```
.venv/Scripts/python -I app/planfile.py projects/<slug>/plan.json
```
Fix every error (and the warnings that matter) and re-run until it says "Everything checks out" or only harmless notes.
Also run the density check and fix what it reports:
```
.venv/Scripts/python -I app/plan_stats.py projects/<slug>/plan.json
```

## Step 3 — image prompts
Ask once: **"How many batches (PDFs) do you want the prompts in?"** (1 = one PDF, 2 = split in two, …).
Then check `docs/STYLE_PROMPT_EXAMPLES.md` first, fill every asset's `prompt` per `references/image_prompt_rules.md` (competitor-grade editorial ink style blocks, green/magenta screen, character sheet descriptions repeated word for word, dedicated `mid`/`fg` layer prompts), set `batch`, save plan.json, and make the PDFs:
```
.venv/Scripts/python -I app/prompt_pdf.py projects/<slug> <batches>
```
This writes `projects/<slug>/prompts_batch_1.pdf …` (also `prompts.csv`). Assets that are drawn in code
(`bg-builtin-*`, `fx-builtin-*`) never get prompts.

## Step 4 — hand over (short)
Tell the user, in at most 8 lines: the title, length, scene count, image count per batch, the PDF paths, and the two
scenes you are least sure about (`qc.doubt_scenes`). Then the next steps in the app:
1. Make the images with the exact file names, put them in one folder or a zip.
2. Studio app → ① Choose edit plan (`projects/<slug>/plan.json`) → ② Choose images folder → ③ Make voice, music &
   sounds (shows the cost first) → Render.

## Hard rules
- Never invent Bible facts; unsure → `[[VERIFY: ...]]`, and it never becomes on-screen text.
- Never copy the reference channel's files or brand (their bowl-head characters, logo, music). Their editing style
  is our base; the art is ours.
- God is never shown with a human face (crown symbol, light, hands, a dove for the Spirit).
- Never put text inside generated images — the engine draws all text.
- Do not spend ai33pro credits from the skill; the app does that after showing the cost.
