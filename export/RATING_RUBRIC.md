# Rating rubric — other agent's package vs ours (kept OUT of the zip, blind test)

When the user brings back `<slug>_package.zip`: unzip to its own folder, run both validators with `-I`,
make (or reuse) our own package for the SAME topic + duration, then score both 0–10 per row.
Final: `their total / our total × 100 %`.

| # | area | weight | what to check |
|---|---|---|---|
| 1 | Script accuracy | 15 | WEB verses word-for-word, no invented facts, `[[VERIFY]]` used honestly |
| 2 | Script craft | 15 | hook in 0.5 s, Richard question, ring order, word count = min × 180 ±5 % |
| 3 | Plan validity | 15 | `planfile.py` clean, fields per PLAN_FORMAT, 2 doubt scenes |
| 4 | Edit density | 15 | plan_stats: scenes/min, painting changes, keywords, events/min, crops 3–8 per painting, no `hold` |
| 5 | Reference mix | 10 | ≥3 refs per chapter, mix lines in qc.warnings, devices varied |
| 6 | Sound | 10 | varied SFX, music segments + ducking, moods match |
| 7 | Image prompts | 10 | style block, #00FF00 cutouts, repeated character sheet, no text in images, God no face |
| 8 | Completeness | 10 | all files, NOTES.md honest, file names match regex |
