---
name: agent-comparison-test
description: "User gives export/package.zip to another AI agent; when they bring its package back, rate it vs ours in %"
metadata:
  node_type: memory
  type: project
  originSessionId: b502ee32-ac11-4a91-a869-690b2f65dc08
  modified: 2026-12-03T17:42:44.728Z
---

On 2026-12-03 made `export/package.zip` (master prompt START_HERE_AGENT_PROMPT.md + rules + who-was-jesus demo + validators).
User gives it to another agent (asks only topic + duration), then brings back `<slug>_package.zip`.

**Why:** user wants to know how good the other agent is compared to us.
**How to apply:** score with `export/RATING_RUBRIC.md` (kept outside the zip, blind); unzip into its own folder, run validators with `-I`, compare with our package for the same topic + duration, give % = their/our total. See [[editing-style-bible]].
