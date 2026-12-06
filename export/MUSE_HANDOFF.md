# Bible Explainer Studio — Complete Handoff for Muse (Read First, Work Accordingly)

> **HOW TO USE THIS FILE (FOR MUSE / EXTERNAL AI):**
> Read this entire handoff **before** doing any work for Bible Explainer Studio. Follow every rule below strictly so your scripts, edit plans, image prompts, and reference studies match the locked studio standard on the first pass.

**Last updated:** 2026-12-07 · **Repo:** `github.com/ravibadra9/bible-explainer-studio` (branch `main`)

---

## 1. Who You Are Working With & Ground Rules

- **Owner / Language:** Beginner creator who writes in Hinglish. Always reply in **simple English or Hinglish, short steps, short messages**.
- **Never spend credits without asking:** Never run paid API commands (`scripts/produce_paid.py --yes`, `app/say_word.py --yes`) or ask the user to paste an API key. Always calculate and show the `ai33pro` credit estimate first (`produce_paid.py` without `--yes`) and wait for an explicit `"yes"`.
- **Never run a full video render unasked:** Free checks (`planfile.py`, `plan_stats.py`, `resolve.py`, `layout.py`) and preview stills (`remotion still`) are fine; ask before running `app/render.py`.
- **Script & story come first:** Never force a rigid timeline or mechanical device checklist onto a script. Understand the sentence meaning first, then pick the best editing device to serve that line.
- **Bible accuracy:** Every quoted verse MUST be **World English Bible (WEB)**, word for word. Never invent Bible facts (mark uncertain facts `[[VERIFY: ...]]`).
- **Original brand identity:** Never copy the competitor's ("Bible Animations") faceless bowl-head mascot, channel logo, sponsor ads, or music.
  - **Our Presenter:** Deep teal robe (`#0D5C63`) + mustard-yellow sash (`#E5A922`) + brown leather satchel (never all-white bowl-head).
  - **God:** Never shown with a human face — use our crisp inked **5-point crown emblem**, radiant light, or **giant inked hands** reaching from the frame edges.
  - **Holy Spirit:** Crisp inked white dove with light rays.

---

## 2. Exact Files to Read (In This Order)

**In the full repo (`bible-explainer-studio`):**
1. `HANDOFF.md` — latest project state and decisions.
2. `docs/STYLE_PROMPT_EXAMPLES.md` — **MANDATORY BEFORE WRITING ANY IMAGE PROMPT** (locked competitor-grade Character, Prop, and Layer style blocks + worked examples).
3. `.claude/skills/bible-explainer-studio/references/image_prompt_rules.md` — character sheet rules, chroma-key screens, asset naming regex.
4. `.claude/skills/bible-explainer-studio/references/script_rules.md` — word budget (`minutes × 165`), `journey` vs `argument` formats, cues, WEB verses.
5. `.claude/skills/bible-explainer-studio/references/planner_rules.md` — sentence → device mapping, **Opening menu**, **Taste rules**, **16 Signature devices**, **Pace comes first**, **Layout safety**.
6. `docs/PLAN_FORMAT.md` — exact JSON schema for `plan.json` (layers, text_blocks, camera, transitions, batch 1 & 2 templates, signature devices, Ref 10 devices).
7. `docs/EDITING_STYLE_BIBLE.md` — the locked mixed editing style (§1–§8).
8. `reference/DEVICE_CATALOG.md` + `reference/NEW_REFS_FRAME_STUDY.md` + `reference/study_Ref10/FIRST_3_MIN.md` — **ALL ~253 locked competitor devices** (`A–H`, `E1–E25`, `T1–T59`, `C1–C38`, `S1–S14`, `J1–J31`) measured across **all 13+ studied reference videos** (never limit yourself to just 3 references!).
9. **Newest worked example (copy structure/layering method only, never its lines/opening):** `projects/why-didnt-people-help-jesus/build_plan.py` + `script.md` + `plan.json` (1-min 4-layer video completed 2026-12-06).

**Inside `export/muse_bundle.zip` (all files included for Muse):**
- `1_style_rules/` — ALL 11 rule & catalog docs above (`STYLE_PROMPT_EXAMPLES.md`, `image_prompt_rules.md`, `planner_rules.md`, `script_rules.md`, `EDITING_STYLE_BIBLE.md`, `DEVICE_CATALOG.md`, `NEW_REFS_FRAME_STUDY.md`, `STYLE_PROFILE.md`, `PLAN_FORMAT.md`, `REF5_OPENING_BREAKDOWN.md`, `study_Ref10_FIRST_3_MIN.md`).
- `2_frame_sheets/` — **14 visual frame-sheet & motion-strip folders covering ALL 13+ studied videos** (NOT just 3!):
  - `study_Ref1` (Trees, 32 min, 11 sheets) · `study_Ref2` (Ocean, 36 min, 10 sheets) · `study_Ref3` (Genocide, 29 min, 15 sheets) · `study_Ref4` (Full Movie / Women, 87 min, 44 sheets) · `study_Ref5_60fps` (60 fps motion strips, 3 strips) · `study_RefA` (Slavery, 25 min, 13 sheets)
  - `study_V1_Solomon` (41 min, 13 sheets/strips) · `study_V2_Compilation1` (140 min, 11) · `study_V3_Compilation2` (202 min, 16) · `study_V5_Jonah` (48 min, 8) · `study_V6_David_Saul` (50 min, 11) · `study_V7_Jacob` (36 min, 9) · `study_V8_Suffering` (16 min, 9) · `study_V9_Noah` (36 min, 10).
- **Use the full device library across ALL 14 folders** when designing edits — never repeat only 2–3 templates!

---

## 3. MANDATORY Image Prompt & Visual Layer Standard (2026-12-06 Lock)

> **RULE:** Before writing ANY `prompt` in `plan.json`, `prompts.csv`, or `prompts_batch_*.pdf`, you **MUST check `docs/STYLE_PROMPT_EXAMPLES.md` first**.

Why: Early warm pastel dot-eye characters blended into warm backgrounds and looked childish. Full 1080p study of the competitor (`Ref 1`, `Ref 3`, `Ref 4`, `Ref A`, `1 (1)–(9).mp4`) locked this **4-part visual DNA**:

### A. Characters (High-Contrast Monochrome Editorial Ink)
- **Colours & Linework:** Bold dark charcoal-sepia vector-ink outlines (`#231F20`, thick outer contour + finer inner drapery lines), **pure white base fill (`#FFFFFF`)** with **warm taupe-grey two-tone cel shading (`#D6CECC`)** in cloth folds and shadows. Because characters are crisp monochrome ink, they pop off every coloured background.
- **Faces (Critical):** Semi-realistic adult graphic-novel proportions (~7 heads tall), sculpted jawline, strong brow ridge, **horizontal slit/closed eyelids**, clean inked nose bridge, detailed hair/beard linework — **NO cartoon dot-eyes, NO oversized eyeballs/pupils, NO cheerful kids' smiles** on biblical/serious cast (only comedic/angry modern sceptics like Richard add glasses or a frown line).
- **Character Sheet Rule:** Define each character's physical description once and repeat it **word-for-word** in every pose (`3–5 poses` per main character; `8 poses` for our teal+mustard presenter).
- **Villain / Sin Exception:** Solid deep crimson red (`#B91C1C`) with dark maroon shadow planes and `#231F20` outlines.

### B. Props (3 Clear Tiers)
- **Tier A — Inked Monochrome Story & Natural Props:** Scrolls, scales, crowns, stone gates, thorn bushes — `#FFFFFF` + `#D6CECC` + `#231F20` ink (matches characters).
- **Tier B — Tactile Accent-Coloured Hero Props:** Wooden ships, wooden crossbeams, scribe desks, gold/silver coins, flaming torches, torn parchment maps — muted natural colour + wood/metal/paper linework + `#231F20` ink outlines.
- **Tier C — Graphic Emblems & Interactive Hands:** God 5-point crown emblem, giant inked hands, artist hand holding a black marker.

### C. 2.5D Multi-Layer Depth (`bg` → `mid` → `hero/support` → `fg`)
Our engine (`engine/src/Scene.tsx`) moves each role at a different parallax speed (`bg: 0.55×`, `mid: 0.85×`, `hero: 1.0×`, `fg: 1.45×`). Every strong painting shot uses **3–4 layers**:
1. **Background (`bg-*`, 16:9):** **LINELESS** atmospheric gouache/watercolour painting (`NO black ink outlines` on background hills, walls, or trees) + open uncluttered lower-third floor space so inked foreground characters pop cleanly.
2. **Midground (`pr-mid-*`, `role: mid`):** Separate cutout stone gates, city walls, olive groves, tents, or distant crowds.
3. **Hero / Support (`ch-*`, `pr-*`):** Crisp monochrome inked characters and props.
4. **Foreground "Dirty Frame" (`ch-fg-*` / `pr-fg-*`, `role: fg`, `blur: 5–7`):** Dark desaturated over-the-shoulder observers, bottom-edge crowd heads, blurred desert rock mounds, blurred olive/palm branches, blurred library bookshelves, or tent-opening flaps framing the shot edges.

### D. Chroma-Key & Asset Naming Rules (`app/planfile.py` + `app/cutout.py`)
- Asset IDs MUST match `^(bg|ch|pr|fx|card)-[a-z0-9]+(-[a-z0-9]+)*-\d{2}$`.
  - Use `pr-fg-*` / `pr-mid-*` (NEVER `fg-*` or `mid-*`, or `planfile.py` fails the regex).
  - Never set `kind: "ch"` on a blurred foreground crowd-heads cutout (`pr-fg-crowd-heads-01` should be `kind: "pr"` so `layout.py` does not flag `over_face`).
- **Green screen (`#00FF00`):** Default for all `ch-*` and `pr-*`.
- **Magenta screen (`#FF00FF`, `"screen": "magenta"`):** Required whenever the subject contains green (olive branches, trees, grass, serpent).
- **Clean Margin:** Every cutout prompt MUST specify a clean margin from **left, top, and right** image edges (otherwise `cutout.py` flags `subject touches the image edge`).

---

## 4. Editing, Pace & Quality Gates (What Every Plan Must Pass)

- **Voice & Timing:** Narrator = ElevenLabs **David** (`elevenlabs_gSaBu1pZi4Eb56QGbOoS`), speed **0.92**; budget = `minutes × 165` words (±5 %).
- **Held Shots & Pace:** Group sentences with `"cont": true` so paintings hold **4–8 s median** (`layout.py` fails if median shot `< 4.0 s`). Add new elements every **1–3 s** inside the held shot. Props stay `≥ 1.5 s`.
- **Weather / Motion:** At least **3 moving/weather layers per chapter** (`fx-builtin-clouds`, `rain`, `lightning`, `stars`, `rays`, `dawn`, `idle_bob`, `sway`, `walk_l/r`, `float`, `shake`). Clouds belong in the sky (`feet_y ≈ 0.1`).
- **Variety & Taste Limits (enforced by `app/planfile.py` & `app/layout.py`):**
  - Pick a unique `meta.opening` not used by another project (`cold_open`, `question_slam`, `number_hook`, `myth_hook`, `pov_drop`, `quote_open`, `object_reveal`, `keyhole` — note `object_reveal` was used in tattoos and `question_slam` in crucifixion). Never use `mask: circle` on scene 1.
  - `keyword` ≤ **25 %** of text blocks; same device ≤ **2×** in a row; `≥ 5` device kinds per chapter (for 8+ text chapters); max **2.5 signature devices per minute** (`min 3` for short videos, `≥ 6` for 10+ min videos); **1 card device per shot**; max **3 texts on screen at once**.
  - **No character faces under full-frame cards** (`myth_bible`, `choice`, `golden_thread`, `compare`, `artifact`, `guess`, `recap`).
  - **Camera variety:** No single camera move on `> 50 %` of shots (`push_in`, `pull_out`, `pan_lr`, `pan_rl`, `tilt_up`, `drift` + `camera.frame` punch-in crops).
  - **`verse_card` `highlight`:** Must be a **list of strings** (`["left him and fled"]`), never a bare string (otherwise Remotion throws `(t.highlight || []).map is not a function`).
  - **Top-right logo corner** stays empty; **last scene** ending on `recap`/`choice` needs `pause_after ≥ 3.0`.

### Exact Validation Commands (Windows PowerShell)
```powershell
$PY = ".venv\Scripts\python.exe"
& $PY projects\<slug>\build_plan.py
& $PY -I -X utf8 app\planfile.py projects\<slug>\plan.json     # Must say "Everything checks out." (0 errors)
& $PY -I -X utf8 app\plan_stats.py projects\<slug>\plan.json   # Must say "looks dense enough"
& $PY -I -X utf8 app\prompt_pdf.py projects\<slug> <batches>   # Writes prompts_batch_*.pdf + prompts.csv
& $PY -X utf8 app\placeholder_art.py projects\<slug>           # Stand-ins before real images
& $PY -X utf8 app\resolve.py projects\<slug> --settings app_settings.json
& $PY -X utf8 app\layout.py projects\<slug>                    # Must show 0 errors
```
After user provides real images zip/folder:
```powershell
& $PY -X utf8 app\assets_intake.py projects\<slug> "<path-to-zip-or-folder>"
& $PY -X utf8 app\resolve.py projects\<slug> --settings app_settings.json
& $PY -X utf8 app\layout.py projects\<slug>                    # Must show 0 errors
```
Before paid voice/mix: run `scripts\produce_paid.py projects\<slug>` (WITHOUT `--yes`), show total credits to user, wait for `"yes"`. After render (`app\render.py`), run `scripts\render_qa.py <video.mp4>`.

---

## 5. Two Ways Muse Will Work With Us

### Mode A — Making a Video Package (`script.md` + `build_plan.py` + `plan.json` + Prompts)
1. Confirm **Title/Topic** and **Duration** (default 25 min unless specified).
2. Write `projects/<slug>/script.md` (`duration × 165` words, WEB verses, cues).
3. Write `projects/<slug>/build_plan.py` → `plan.json` using story-driven devices, 4-layer depth, and **prompts copied from `docs/STYLE_PROMPT_EXAMPLES.md` style blocks**.
4. Run Gate A (`planfile.py`, `plan_stats.py`), `prompt_pdf.py`, and Gate B (`placeholder_art.py`, `resolve.py`, `layout.py` → **0 errors**).
5. Deliver `NOTES.md` + `prompts_batch_*.pdf` + `prompts.csv` + `plan.json`, and inspect preview stills if rendered.

### Mode B — Frame-by-Frame Reference Study (For `EDITING_STYLE_BIBLE.md`)
When given a new reference video or contact sheets (`1 frame / 4 s`, `2 s` in first 2 min):
1. Map timestamps first (intro, chapters, repeats/sponsor skips).
2. Read every frame in order: record background style, camera move/crop, character/prop ink & shading style, foreground/midground layers, kinetic text timing/colour, transitions, colour grades, and sound hits.
3. Output one new `### Ref <name>` section for `docs/EDITING_STYLE_BIBLE.md` §5, plus new rows for §1 and §3, plus top 5 techniques to adopt and mistakes to avoid.
