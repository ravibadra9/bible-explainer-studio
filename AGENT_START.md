# AGENT START — read this first, then work step by step

> **Making a package for the owner's Render Tool?** Follow `FOR_ANY_AI_AGENT.md` (topic → plan.json + image prompts / assets.zip). This file is the full reference.

You are working in **Bible Explainer Studio**: it turns a Bible topic into a finished long-form (≈25 min) 16:9
animated explainer MP4. You write the script and the edit plan; the code renders it. This file tells you what to
install, the exact order of steps, the quality gates, and what you must ask the owner before doing.

> The owner is a beginner who writes Hinglish. Reply in **simple English, short steps**.
> "Basic editing" is a fail. Earlier agents failed because they (1) used plain `keyword` titles for most texts,
> (2) used none of the signature devices, (3) changed shots every 2–3 s. The checks below now reject all three.

---

## 0. Ground rules (never break these)
1. **Ask before anything that costs money** (voice, music, sound effects, pronunciation clips = ai33pro credits).
   Every paid script first prints the cost; show that number to the owner and wait for a clear "yes".
2. **Ask before a full render** (it takes a long time). Free checks and still frames are fine.
3. **Never print, paste or commit the API key.** It lives in the `AI33_API_KEY` environment variable or `.env`
   (git-ignored). Never commit `.env`, `app_settings.json`, `cache/`, `projects/*/assets/`, `projects/*/voice/`,
   `projects/*/build/`, `projects/*/out/` (all already in `.gitignore`).
4. Verses are **World English Bible**, word for word. Never invent Bible facts. God is never shown with a face.
5. Don't re-study the reference videos (they are not in the repo); the findings are in the `.md` files.

---

## 1. Install (once per machine)

| Need | Version | Why |
|---|---|---|
| Python | 3.11 | planner tools, timing, cutouts, mix |
| Node.js + npm | 18 or newer (tested 24) | the render engine (Remotion, React) |
| ffmpeg | any recent, on PATH | audio mix and joining video parts |
| Chrome headless | downloaded by Remotion itself on first render | draws the frames |
| Internet | first run only | npm packages, Whisper model, Google Fonts |

**Windows (PowerShell):**
```powershell
winget install Python.Python.3.11; winget install OpenJS.NodeJS.LTS; winget install Gyan.FFmpeg
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
cd engine; npm install; cd ..
copy app_settings.example.json app_settings.json
```

**Linux / cloud sandbox (bash):**
```bash
sudo apt-get update && sudo apt-get install -y python3.11 python3.11-venv ffmpeg nodejs npm \
  libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxrandr2 \
  libgbm1 libpango-1.0-0 libasound2        # libraries Chrome headless needs
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
(cd engine && npm install)
cp app_settings.example.json app_settings.json
```
In the commands below, `PY` means `.venv\Scripts\python` (Windows) or `.venv/bin/python` (Linux).
`customtkinter` is only for the owner's desktop app (`Start Studio.bat`); you use the command-line steps.

**API key (only for paid steps):** ask the owner to set it — `AI33_API_KEY` as an environment variable, or a line
`AI33_API_KEY=...` in `.env` (copy `.env.example`). Do not ask them to paste it into the chat.

**Smoke test (free, no key, no images):**
```bash
PY -I app/planfile.py projects/demo-trees/plan.json          # prints a report (old demo: variety errors are expected)
PY app/placeholder_art.py projects/demo-trees                  # stand-in images so the engine can draw
PY app/resolve.py projects/demo-trees --settings app_settings.json
cd engine && npx remotion still src/index.ts Explainer ../projects/demo-trees/out/still.png \
  --public-dir=../projects/demo-trees/build --frame=90 && cd ..
```
If `still.png` shows the stand-in pictures with text, the install works.

---

## 2. Read (in this order — the rest is reference only)
1. `CLAUDE.md` — owner + locked rules (short).
2. `.claude/skills/bible-explainer-studio/SKILL.md` — the full workflow for a new video (script → plan → prompts).
3. `.claude/skills/bible-explainer-studio/references/planner_rules.md` — **"Our signature" (16 devices) and
   "Pace comes first"** are mandatory.
4. `docs/PLAN_FORMAT.md` — exact JSON fields (the tables "Signature devices" list every field).
5. `docs/EDITING_STYLE_BIBLE.md` — the locked editing style. `docs/STYLE_PROMPT_EXAMPLES.md` — mandatory style guide + example prompts for Characters, Props, and Layers (`bg`/`mid`/`fg`). `HANDOFF.md` — latest state and decisions.
Example plans to copy the **structure** from (not their pace): `projects/why-jesus-killed-v3/build_plan.py` +
`plan.json` (the newest, held shots). Note: older plans fail today's variety check — don't copy their device mix.

---

## 3. Make a video — step by step

| # | Step | Command / output | Cost |
|---|---|---|---|
| 1 | Ask the owner: **title (+ brief)** and **minutes** (default 25). Nothing else. | — | free |
| 2 | Script, words = minutes × **165** ±5 % | `projects/<slug>/script.md` (SKILL.md step 1) | free |
| 3 | Edit plan (write it with a small Python helper, like `build_plan.py`) | `projects/<slug>/plan.json` | free |
| 4 | **Gate A** — plan checks, fix until clean | `PY -I app/planfile.py projects/<slug>/plan.json` → no "PROBLEMS"<br>`PY app/plan_stats.py projects/<slug>/plan.json` | free |
| 5 | Image prompts + PDFs (check `docs/STYLE_PROMPT_EXAMPLES.md` first) | `prompts.csv`, `PY app/prompt_pdf.py projects/<slug> <batches>` | free |
| 6 | **Owner makes the images** (Google Flow) from the PDFs and gives you a folder/zip | — (you cannot make them) | owner |
| 7 | Bring images in (matches names, makes cutouts) | `PY app/assets_intake.py projects/<slug> <folder-or-zip>` → all "ok" | free |
| 8 | Timing + **Gate B** layout/pace | `PY app/resolve.py projects/<slug> --settings app_settings.json`<br>`PY app/layout.py projects/<slug>` → **0 errors** | free |
| 9 | Preview stills (5–10 frames across the video) | `npx remotion still …` (see smoke test) — look at them | free |
| 10 | Voice + music + SFX + mix: **show the cost, wait for yes** | `PY scripts/produce_paid.py projects/<slug>` → then `… --yes` | **paid** |
| 11 | Re-run step 8 (real voice timing) → 0 errors | same commands | free |
| 12 | **Ask the owner**, then render (720 preview first, 1080 final) | `PY app/render.py projects/<slug> 720` → `projects/<slug>/out/` | free, slow |
| 13 | **Gate C** — scan the video | `PY scripts/render_qa.py projects/<slug>/out/<video>.mp4` → no blanks | free |

No images yet? `PY app/placeholder_art.py projects/<slug>` gives stand-ins so you can check the edit (steps 8–9)
before the owner makes the real ones. Optional paid extras: Hebrew/Greek pronunciation clips
`PY app/say_word.py projects/<slug> <name> "<word>"` (prints cost; `--yes` to make) → `"say"` on a `morph`.
The `cache/` folder is not in git: on a new machine, paid items made on the owner's PC are paid again — tell the owner.

---

## 4. Quality gates (numbers — the scripts check them, you must pass them)
**Pace** — median shot ≥ 4 s; one painting held over 1–3 sentences (`"cont": true`); "something new every 1–3 s"
means a new element *inside* the held shot, never a new shot; 3–4 layers per painting shot; props on screen ≥ 1.5 s;
≥ 3 moving/weather layers per chapter.
**Variety** — `keyword` ≤ 25 % of texts; same device ≤ 2 times in a row; ≥ 5 kinds of device per chapter;
≥ 6 different signature devices per video (date_stamp, map_inset, clock, morph (+`say`), choice, mascot, recap,
fx-builtin-dawn, golden_thread, myth_bible, compare, artifact, guess, pov, hidden_lamp). Card devices sit on a
painting and stay ≥ 4–5 s.
**Layout** — nothing out of frame, no text on faces, no overlapping texts, no empty boards (layout.py, render_qa.py).

---

## 5. Hand over
Give the owner: the MP4 (or stills if not rendered yet), and `projects/<slug>/NOTES.md` with — minutes, word count,
scene count; the last lines of planfile, plan_stats, layout and render_qa; a table per chapter of devices used
(counts) and which signature devices; median shot length and keyword share; the 2 scenes you are least sure about;
anything you could not do. Never claim a check passed if you did not run it.

## 6. If something breaks
- `npx remotion` cannot start Chrome on Linux → install the libraries in step 1.
- Fonts missing in frames → the first render needs internet (Google Fonts).
- `UnicodeEncodeError` on Windows → add `-X utf8` after `PY`.
- Paid step stopped midway → just run it again: the cache resumes and never pays twice.
