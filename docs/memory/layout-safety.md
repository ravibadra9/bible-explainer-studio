---
name: layout-safety
description: "User's top complaints in renders = text/props out of frame, props switching too fast, overlaps; layout checker + render scan now enforce it"
metadata:
  node_type: memory
  type: feedback
  originSessionId: b502ee32-ac11-4a91-a869-690b2f65dc08
  modified: 2026-12-03T19:27:49.924Z
---

On 2026-12-04 the user reviewed a render and said the main problems were text and props going out of the screen, props switching/moving too fast, and lots of overlapping. I also found empty boards (14 s of blank screen in a 3:40 video).

**Why:** these break the "perfection" goal more than missing devices do; the user notices them at once.
**How to apply:** every project goes through `app/layout.py` (auto-fix inside resolve.py; `python app/layout.py <proj>` must show 0 errors) and after render `scripts/render_qa.py <video>`. Rules are in planner_rules "Layout safety rules". Never hand over a render without both checks. Related: [[editing-style-bible]], [[frame-study-new-refs]].
