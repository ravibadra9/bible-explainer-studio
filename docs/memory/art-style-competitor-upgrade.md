---
name: art-style-competitor-upgrade
description: "Competitor-grade monochrome editorial ink characters, tiered props, lineless BGs, and 2.5D FG/MID layer prompt standards"
metadata:
  node_type: memory
  type: project
  modified: 2026-12-06T12:00:00+05:30
---

User observed (2026-12-06) that the competitor's ("Bible Animations") characters, props, and multi-layer depth look much more impressive than our earlier warm storybook dot-eye style.

**Locked visual upgrade (`docs/STYLE_PROMPT_EXAMPLES.md` + `image_prompt_rules.md`):**
1. **Characters:** Crisp pure white (`#FFFFFF`) + cool-grey 2-tone cel shading (`#CFD4DC`) with bold clean black vector-ink outlines (`#111111`), semi-realistic comic proportions, expressive eyes/brows/mouths. Keep our own presenter (deep teal robe + mustard sash + brown satchel) upgraded in the same crisp ink quality; never copy their bowl-head mascot.
2. **Props:** Tier A (monochrome white + cool-grey inked story/architecture props), Tier B (tactile selective-colour hero props: coins, torches, torn parchment maps, Polaroids, wooden desks), Tier C (graphic emblems & interactive inked hands).
3. **Layers:** Lineless atmospheric painted `bg-*` backgrounds (so inked characters pop cleanly) + separate `pr-mid-*` midground cutouts (`0.85x`) + dark blurred `ch-fg-*` / `pr-fg-*` dirty-frame cutouts (`1.45x`: over-the-shoulder watchers, bottom crowd heads, olive/palm branches, marker hand).

**Mandatory rule:** Before writing ANY image prompt (`plan.json`, `prompts.csv`, `prompts_batch_*.pdf`), always read `docs/STYLE_PROMPT_EXAMPLES.md` first so the output matches those exact style blocks.
