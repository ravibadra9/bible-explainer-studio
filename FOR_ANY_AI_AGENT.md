# For any AI agent — make a Bible Explainer video package for the Render Tool

**Copy-paste prompt for the owner to give any agent (Claude, ChatGPT, Gemini, Codex, …):**

> Fetch https://github.com/ravibadra9/bible-explainer-studio (branch `main`) and follow `FOR_ANY_AI_AGENT.md`
> exactly. Topic: **<title / Bible topic>**. Length: **<minutes>** minutes. Image batches: **<number>**.

---

## What you deliver (the Render Tool's inputs)

The owner renders everything with the **Render Tool** (`Render Tool.bat`). It needs exactly these from you:

| Render Tool input | You deliver | Notes |
|---|---|---|
| 3 · Edit plan | `delivery/<slug>/plan.json` | the full edit plan (it already holds the script). Must pass the checks below. |
| 4 · Images | `delivery/<slug>/prompts_batch_*.pdf` + `prompts.csv` | one prompt per asset id. The owner makes the images (Google Flow) and names each file `<asset-id>.png/.jpg`. |
| 4 · Images (only if you can make images) | `delivery/<slug>/assets.zip` | files named **exactly** `<asset-id>.png` / `.jpg`; backgrounds 16:9 ≥ 1920 px; characters/props on flat green `#00FF00` (magenta `#FF00FF` for green subjects). |
| 5 · Own sounds (optional) | nothing | use only SFX ids from `app/sound.py` (`SFX = {…}`); other ids stay silent. |
| — | `delivery/<slug>/script.md` + `NOTES.md` | script for reading; notes = what you checked (see "Hand over"). |

API key, voice, model, logo and output folder are chosen by the owner in the tool. **You never need the key.**

---

## Visual Director (2026-12-08) — the edit plan is made by code, not by your taste

After the script is written, **do not hand-write the edit plan.** Run the director; it reads the rule book
(`data/visual_grammar.json`, made from 1,182 sentences of 10 reference videos) and the word → picture dictionary
(`data/vg/lexicon.json`) and writes `plan.json`, `prompts.csv`, `director/decisions.md`:
```bash
.venv/Scripts/python -I -X utf8 app/director.py projects/<slug> --copy-assets   # free; reuses existing images
.venv/Scripts/python -I -X utf8 app/planfile.py projects/<slug>/plan.json        # 0 errors
.venv/Scripts/python -I -X utf8 app/density.py projects/<slug>/plan.json         # density gate must PASS
.venv/Scripts/python -I -X utf8 app/resolve.py projects/<slug> --settings app_settings.json   # then layout: 0 errors
```
If the density gate fails, the director prints the script's words that have no picture yet: add drawable ones to
`data/vg/make_lexicon.py` (OBJECTS), run it, run the director again. Never pad with unrelated props. Same script =
same plan (deterministic), so every agent delivers the same thing.

## Step by step

**0. Fetch**
```bash
git clone https://github.com/ravibadra9/bible-explainer-studio.git && cd bible-explainer-studio
# already have it: git pull origin main
```
Install only what the free checks need (see `AGENT_START.md` §1 for Linux/Windows details):
```bash
python3.11 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt   # Windows: .venv\Scripts\python
cd engine && npm install && cd ..        # only for preview stills (step 6)
cp app_settings.example.json app_settings.json
```
`PY` below = `.venv/bin/python -X utf8` (Linux) or `.venv\Scripts\python -X utf8` (Windows).

**1. Take the topic.** Use the topic, minutes and batches from the owner's message. If one is missing, ask once
(default 25 min, 4 batches). Ask nothing else.

**2. Read the rules (in this order, all of them):**
`CLAUDE.md` → `.claude/skills/bible-explainer-studio/SKILL.md` → `references/script_rules.md` →
`references/planner_rules.md` (**"Our signature"** + **"Pace comes first"** are mandatory) →
`references/image_prompt_rules.md` → `docs/STYLE_PROMPT_EXAMPLES.md` (read BEFORE writing any prompt) → `docs/PLAN_FORMAT.md` (every field) → `docs/EDITING_STYLE_BIBLE.md`.
Copy only the **method** of `projects/why-jesus-killed-v3/build_plan.py` (Python helpers that write plan.json) — **never its
devices, their order, its opening or its on-screen lines.** `planfile.py` fails a plan that is ≥ 60 % like another project
or opens the same way. Read the **Opening menu** and **Taste rules** in `planner_rules.md` before planning.

**3. Script** → `projects/<slug>/script.md`. Words = minutes × 165 (±5 %). Verses: World English Bible, word for word.

**4. Edit plan** → `projects/<slug>/build_plan.py` → `projects/<slug>/plan.json`.
Set `meta.opening` (a type from the Opening menu that no other project uses). Find this topic's own 3–4 big moments
and give each ONE signature device (max 2.5 per minute, one card per shot); vary the camera; end with room to read.

**5. Gate A — plan checks (fix until clean):**
```bash
PY -I app/planfile.py projects/<slug>/plan.json      # must show 0 "✗" lines
PY -I app/plan_stats.py projects/<slug>/plan.json    # fix "nothing but a background" scenes
```

**6. Gate B — layout safety (nothing outside the frame, no overlaps, no text on faces):**
```bash
PY app/placeholder_art.py projects/<slug>                       # stand-in images (free)
PY app/resolve.py projects/<slug> --settings app_settings.json  # estimated timing + auto layout fixes
PY app/layout.py projects/<slug>                                # must show 0 errors
```
The Render Tool runs the same check and **refuses to render** if any layout error is left — so fix them here.
Card devices (golden_thread, myth_bible, compare, artifact, guess) must sit on a shot that lasts ≥ 4–5 s: put
them on a sentence pair that is held (`"cont": true`), not on a 2-second line. Optional: a few preview stills
(`AGENT_START.md` smoke test) — look at them.

**7. Image prompts** (free — **check `docs/STYLE_PROMPT_EXAMPLES.md` first** for Character, Prop & Layer style blocks before writing any prompt):
```bash
PY app/prompt_pdf.py projects/<slug> <batches>      # -> prompts_batch_*.pdf + prompts.csv
```

**8. Package** — copy into `delivery/<slug>/`: `plan.json`, `script.md`, `prompts_batch_*.pdf`, `prompts.csv`,
`assets.zip` (only if you made images), `NOTES.md`. Then either push a branch `agent/<slug>` (never push to `main`)
or attach the folder as a zip in the chat.

---

## Never
- Never run paid steps (`scripts/produce_paid.py`, `app/say_word.py`) or ask for the API key. The owner's tool does
  voice / SFX / music and shows the cost first.
- Never render the full video. The owner renders in the Render Tool.
- Never use the shofar / `audio_logo` (removed by the owner). Never show God's face. No reference channel's
  characters, logo or music — our own presenter (teal robe + mustard sash) and Richard.
- Never claim a check passed if you did not run it.

## Hand over (`NOTES.md`)
Minutes, words, scenes · last lines of planfile, plan_stats and layout (0 ✗, 0 errors) · per chapter: devices used
and signature devices · median shot length · keyword share · the 2 scenes you are least sure about · what you
could not do.

## What the owner does with it
Double-click `Render Tool.bat` → paste `plan.json` (or pick the file) → pick the images folder / `assets.zip` →
pick voice, model, logo, output → **Check only (free)** (shows the cost + layout) → **START**.
