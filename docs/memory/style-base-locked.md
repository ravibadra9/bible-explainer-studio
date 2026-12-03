---
name: style-base-locked
description: "Where the reference channel's measured editing style lives and the rule that every plan must follow it, not fresh guessing"
metadata:
  node_type: memory
  type: project
  originSessionId: 20793db2-cb73-4fd0-9b21-aace9ff1228e
  modified: 2026-12-02T20:48:24.542Z
---

The "Bible Animations" editing style, measured on 5 reference videos (2026-12-02/03), is the fixed base of every
video in this studio. The planner must apply the recorded rules, not invent placement per script:
- `.claude/skills/bible-explainer-studio/references/planner_rules.md` — sentence → device rules (what goes where)
- `.claude/skills/bible-explainer-studio/references/image_prompt_rules.md` — style blocks, green screen, presenter
- `reference/DEVICE_CATALOG.md` (~76 devices, A–H), `reference/STYLE_PROFILE.md` (numbers), `docs/PLAN_FORMAT.md`
- `app/plan_stats.py` checks every plan against the reference density before images are made.

**Why:** the user explicitly wants the style "locked" so it is never forgotten or re-decided per video; their style
is the base, our own additions go on top (only their files/brand are not copied).
**How to apply:** when a new device or preference appears, add it to these files (catalog + planner rules + engine),
not just to the chat. See [[user-sound-preferences]] and [[presenter-design]].
