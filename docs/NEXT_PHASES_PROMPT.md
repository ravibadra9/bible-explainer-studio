# Visual Director — Phase 3, 4, 5: prompt for any AI agent (Antigravity, Claude, Codex …)

Copy everything inside the box below and give it to the agent.

---

```text
You are working on the repo https://github.com/ravibadra9/bible-explainer-studio (branch main).
The owner is a beginner and writes Hinglish: reply in simple English, short steps.

READ FIRST (in this order): HANDOFF.md ("Status now"), CLAUDE.md, FOR_ANY_AI_AGENT.md, docs/VISUAL_GRAMMAR.md,
docs/EDITING_STYLE_BIBLE.md §10–§11, docs/REF_DENSITY_REPORT.md, app/director.py, app/density.py, data/visual_grammar.json
("targets", "director_rules", "zones", "phase2_contract"), data/vg/make_lexicon.py.

WHERE WE ARE
- Phase 1 (done): rule book from 10 reference videos (1,182 sentences) -> docs/VISUAL_GRAMMAR.md + data/visual_grammar.json.
- Phase 2 (done): app/director.py turns script.md into plan.json + prompts.csv + director/decisions.md (deterministic),
  app/density.py is the density gate. Test: projects/why-jesus-prayed-director (video #1 re-plan) passes
  planfile 0 errors, density PASS (3.5 cutouts on screen, 21.6 new/min, 0 empty sentences), layout 0 errors.
- Phases 3, 4, 5 below are still to do. Do ONE phase, show the owner the result, and ask before the next one.

HARD RULES (never break)
1. Never render a video and never make a paid call (ai33pro voice, music, images) without showing the cost and getting
   the owner's "yes". Never paste or print API keys.
2. Voice of video #1 is already made and cached: DO NOT change the text of any scene in
   projects/why-jesus-prayed-director/plan.json (same text = 0 credits; a changed sentence = paid voice again).
3. Our own art only: our teal-robe presenter, our characters, our logo top-right. Never copy the reference channel's
   characters, logo, music or exact lines. God is never shown with a face (crown emblem, hands, light only).
4. The brain lives in code + data, not in your taste: change rules in app/*.py or data/*.json, not by hand-editing a plan.
5. Before you hand anything over, run the gates (all must pass):
   .venv/Scripts/python -I -X utf8 app/planfile.py <plan.json>          -> 0 errors
   .venv/Scripts/python -I -X utf8 app/density.py <plan.json>           -> PASS
   .venv/Scripts/python -I -X utf8 app/resolve.py <project> --settings app_settings.json   -> "layout: ... 0 errors"
   (+ your new retention gate in Phase 3)
6. At the end: update HANDOFF.md "Status now", run C:\Users\admin\Documents\GeoGlobeTales\make_handoff_pdf.py,
   commit only your own files, push only when the owner says so.

====================================================================================================
PHASE 3 — Retention + subscribe engine
WHY: density (Phase 2) makes every second full, but full is not the same as gripping. The owner wants the first
3–5 minutes to hold 100 % of viewers and push them to subscribe, with an engagement moment every ~2 minutes.
Today these moments are placed by luck (director.py only adds a few signature devices). Phase 3 makes retention a
rule-based, checked part of every plan, the same for every agent.

BUILD
A. app/retention.py  (usage: python app/retention.py projects/<p> [--apply])
   Reads script.md + plan.json, finds and plans these, then (with --apply) writes them into plan.json:
   1. Hook (0–5 s): scene 1 must show a picture + text on word 0–1 and state the video's question or stakes.
      Use meta.opening from director.py (opening menu in planner_rules; never the same opening as another project).
   2. Open loops: find promises in the script ("stay to the end", "I'll show you", "later", "the fourth clue",
      "one prayer has your name") and rhetorical questions (sentence type Q). Each open loop must get an on-screen
      marker when it opens (e.g. caption_bar pinned at the top, a `progress` tracker, a locked-padlock prop) and a
      visible payoff when it closes (unlocked padlock / stamp "ANSWERED" / progress step lit). Aim: 3 open loops in
      the first 3 minutes. Report any question that is never answered.
   3. Pattern change every 20–30 s: a new background, a presenter interrupt (freeze_prev), a card device or a grade
      change. List any 30-s stretch with none and fix it (camera.frame crop or presenter interrupt).
   4. Subscribe ask: once, right after the first big reveal / promise, between 1:10 and 3:30 (the references ask
      at 1:10, 1:15 and 2:29, always just after they say what the viewer will get). Use text style `subscribe`
      (our UI) over a blurred scene, 3–6 s. Never in the first 60 s, never twice.
   5. Engagement moments about every 1.5–2 min (owner's list, bible §10): cross question ("comment YES or NO"),
      quiz pause (`guess`, answer revealed later), "where are you watching from" (`world_card`), number vote,
      Amen moment, hidden lamp, next-video vote (`choice`) at the end, pinned comment text in meta.pinned_comment.
      No cramming: max 1 engagement device per minute, and only the hook + one open loop in the first 30 s.
   6. If the script itself lacks a hook / promise / question at the right time, DO NOT rewrite it for video #1
      (voice is cached). Instead print "script suggestions" (which line to add where) for the NEXT videos.
B. Retention gate inside app/retention.py (exit code 1 on fail), and call it at the end of app/director.py:
   hook ≤ 5 s with text on word 0–1 · ≥ 3 open loops in the first 3 min · every open loop paid off ·
   no 30-s stretch without a pattern change · exactly 1 subscribe ask between 1:10 and 3:30 ·
   engagement moment every ≤ 2.5 min after minute 2 · ≤ 1 engagement device per minute.
   Put the targets in data/visual_grammar.json under "retention_targets" (not hard-coded).
C. Tests: run on projects/why-jesus-prayed-director (must pass all gates, scene texts unchanged) and on
   projects/demo-director-why-did-god-forbid-tattoos. Write the results into director/retention_report.md.
DONE = retention.py + gate + targets in JSON + both tests pass + docs/VISUAL_GRAMMAR.md new section "Phase 3" +
HANDOFF updated. Show the owner the report and ask before Phase 4.

====================================================================================================
PHASE 4 — Re-make video #1 with the engine and compare with the references
WHY: the engine must be proven on a real video before we trust it. Video #1 ("Why Did Jesus Pray to God If He Is
God?") was weak on props (1.24 cutouts on screen vs refs ~2–3.7). Its voice is cached, so the re-make costs 0 voice
credits; only images are needed (the owner makes them for free in Google Flow).

STEPS (ask the owner before each step that renders)
1. Give the owner the new image prompts: projects/why-jesus-prayed-director/prompts.csv (rows without "yes" in the
   reused column, ~22 props) as a PDF via app/prompt_pdf.py. The owner makes the images and names each file <asset-id>.png.
2. Intake the images (app/assets_intake.py), re-run director (--copy-assets), all gates (planfile, density,
   retention, resolve/layout 0 errors).
3. Make STILLS only (frame sheet, 1 frame every 2 s of the first 3 min + 2 min in the middle) and look at every
   frame yourself: no overlaps, no text on faces, nothing cut at the top, props named by the voice, God without a
   face. List faults and fix them in code/data, not by hand. Show the owner the sheet.
4. Only after the owner's "yes": 720p preview render -> scripts/render_qa.py (0 blanks) -> owner review -> 1080p.
5. Compare with the references using the same method as docs/REF_DENSITY_REPORT.md (scripts/ref_density.py,
   720 frames counted the same way, SFX with scripts/sfx_count_demucs.py). Write docs/VIDEO1_V2_COMPARE.md:
   old video #1 vs new vs refs (cutouts on screen, new per min, shots/min, SFX/min, empty frames).
DONE = new render that beats the references on the density numbers, 0 layout / render_qa faults, comparison doc,
owner approval.

====================================================================================================
PHASE 5 — Package for every agent + make it better over time
WHY: the owner wants the SAME quality no matter which agent makes the video. Phase 2–4 live in the repo, but
other agents still follow the older hand-made route in export/agent_package.

STEPS
1. export/agent_package: add app/director.py, app/density.py, app/retention.py, data/visual_grammar.json,
   data/vg/lexicon.json, data/vg/make_lexicon.py; update its README and FOR_ANY_AI_AGENT.md so the only allowed way
   to make plan.json is: script -> director.py -> gates.
2. A test kit: projects/demo-director-* scripts + their expected gate results; a scorecard (export/RATING_RUBRIC.md)
   updated with the density + retention numbers.
3. Known weak spots to improve (one at a time, each with a test):
   - pronoun "he/him" is not resolved: story shots fall back to the chapter's main Bible person;
   - 1-minute shorts fail the on-screen target (single-sentence shots): add a short-video rule set;
   - the lexicon grows only by hand: when the density gate fails the director prints the script's words with no
     picture — add drawable ones to data/vg/make_lexicon.py (never pad with unrelated props).
DONE = an agent with no chat history can clone the repo, run the package on a new script and get a plan that passes
every gate.
```
