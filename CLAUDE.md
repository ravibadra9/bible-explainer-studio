# Bible Explainer Studio — read first (every chat)

> **MANDATORY HANDOFF RULE:**
> 1. **START FIRST:** Always read `HANDOFF.md` (and `C:\Users\admin\Documents\GeoGlobeTales\HANDOFF.md` for GeoGlobe Shorts) **before** doing anything.
> 2. **END ALWAYS:** Update `HANDOFF.md` (`Status now` + `GeoGlobeTales\HANDOFF.md`) and run `C:\Users\admin\Documents\GeoGlobeTales\make_handoff_pdf.py` at the end of every session so `HANDOFF.pdf` is always current.

**User:** beginner, writes Hinglish. Reply in simple English, short steps, short messages. Show the ai33pro cost
before every paid step and wait for a yes. Never paste API keys. Keep command output short (print summaries only).

**Any AI agent making a video for the Render Tool:** `FOR_ANY_AI_AGENT.md`. **Other agents / new machine:** read `AGENT_START.md` first (install, step-by-step pipeline, quality gates, what to ask).

**Start here:** `HANDOFF.md` (what's done, what's next) → `docs/EDITING_STYLE_BIBLE.md` (the locked, mixed editing
style of all 5 references, technique names, editor decision guide, mistakes never to repeat).

**Making a video:** use the skill `bible-explainer-studio` (script → plan.json → prompt PDFs). Rules live in
`.claude/skills/bible-explainer-studio/references/*.md`, `docs/STYLE_PROMPT_EXAMPLES.md` (**read before writing any image prompt**), `docs/PLAN_FORMAT.md`, `reference/DEVICE_CATALOG.md`,
`reference/STYLE_PROFILE.md`. Do not re-study the reference videos unless asked; findings are in those files.

**Locked rules for every edit plan**
1. Mix devices from all 5 references (≥3 refs per chapter); write the mix line in `qc.warnings`.
2. Camera never still (no `hold`); one painting carries 3–8 crops; something new every 1–3 s.
3. Opening: image + text within 0.5 s, fast montage in the first 20 s.
4. Nothing outside the frame; no text over faces; no overlapping texts; one hero per shot.
5. Maximum props and maximum varied SFX; music ducks hard; voice −16 LUFS.
6. Our own art (teal-robe presenter, Richard), never the reference's characters/logo/music; God never a face.
7. Validate: `.venv/Scripts/python -I app/planfile.py <plan>` and `app/plan_stats.py <plan>` before images; after
   resolve, `app/layout.py <proj>` must show 0 errors; after render, `scripts/render_qa.py <video>` (no blanks).

**Running steps outside the app:** after images change, run `app/resolve.py <proj> --settings app_settings.json`
before `app/render.py <proj> 1080` (render.py alone reuses the old timeline).

**Save what you learn:** new user preferences or style findings go into `docs/EDITING_STYLE_BIBLE.md` and a
memory note, not only into the chat.
