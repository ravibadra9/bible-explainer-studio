---
name: signature-devices
description: 16 "our own" devices the competitor lacks (7 from batch 1 + 9 from batch 2) — user wants them in every plan; planfile.py enforces variety
metadata:
  type: project
---

2026-12-04 the user asked what we can do that Bible Animations does not, then said to add all 7 suggestions. Built as engine templates (engine/src/Templates.tsx: date_stamp, map_inset, clock, morph, choice, mascot, recap; fx-builtin-dawn) and checked on still frames. User said NOT to render a v4 with them yet — templates only.

**Why:** the user wants an edge over the competitor ("200 percent"), not just a copy of its style.
**How to apply:** every new plan uses the 7 per planner_rules "Our signature" where the script allows; mascot is our oil lamp (never the competitor's characters). Related: [[pace-and-layers]], [[frame-study-new-refs]].

2026-12-04 (later): the user asked for all 9 batch-2 ideas: golden_thread, myth_bible, compare, artifact, guess, pov, hidden_lamp (engine templates), morph `say` pronunciation (app/say_word.py, paid, shows cost first) and the shofar audio logo per chapter (sound.py, ElevenLabs via ai33pro, paid). The user also noticed that rendered videos keep using one device: counted, v3 = keyword 31/91 texts, 0 signature devices; who-was-jesus = keyword 50/99. So app/planfile.py now FAILS a plan on: keyword > 25 %, same device 3× in a row, < 5 devices per chapter, < 6 signature devices. Devices must still sit on held shots (layout.py: cards ≥ 4–5 s on a painting).
**User rule (2026-12-04):** do nothing without asking; never render until the user says so.
