---
name: muse-ai-bundle
description: export/muse_bundle.zip + 00_PROMPT_FOR_MUSE.md let muse.ai study more reference videos frame by frame in our bible §5 format
metadata:
  type: project
---

2026-12-03 the user asked for a complete bundle to give muse.ai so it can analyse more reference videos frame by frame
"the same way" as our studies. Made `export/muse_bundle/` + `export/muse_bundle.zip` (24 MB): `00_PROMPT_FOR_MUSE.md`
(method: map first, 1 frame / 4 s (2 s in the first 2 min), compare with the bible, output = one §5 section + §1/§3 rows),
`1_style_rules/` (bible, catalog, profile, plan format, planner rules, Ref 5 opening) and `2_frame_sheets/` (Ref A, 3, 4).

**Why:** the user wants extra analysis from another AI without losing our format.
**How to apply:** when the user pastes muse.ai results, add them to `docs/EDITING_STYLE_BIBLE.md` (§5 section, §1/§3 rows)
and rebuild the zip if the bible changed a lot. If muse.ai needs sheets, make them with the ffmpeg line in the prompt.
Related: [[editing-style-bible]], [[frame-study-new-refs]].
