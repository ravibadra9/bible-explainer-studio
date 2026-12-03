---
name: pace-and-layers
description: "User wants longer shots (props must not flash and vanish), 3–4 layer depth editing, weather/motion FX, labels under props — v2 plan failed these"
metadata:
  node_type: memory
  type: feedback
  originSessionId: b502ee32-ac11-4a91-a869-690b2f65dc08
  modified: 2026-12-03T20:01:00.057Z
---

2026-12-04, after watching our v2 render: props and scenes switch too fast (a prop shows and vanishes). Measured: our painting changed every 2.8 s (competitor holds a shot 4.9–11 s and adds new elements INSIDE it), 31 % of prop appearances < 1.5 s, the same element re-entered at every scene. User also asked again for: layer-based editing (3–4 layers: bg, mid/ambient, hero, support, fg/fx), unique motion like rain / thunderstorm / boat on waves (engine has fx-builtin rain, lightning, clouds, waves, ripples, rays, stars + motions boat, walk, cloud — v2 used none), and a text label under props (V1 "MORE WEALTH" style) — v2 used none.

**Why:** "Bible Animations is still the winner" — the gap is pace and depth, not device count.
**How to apply:** "something new every 1–3 s" means a new element inside a held shot, NOT a new shot. Plans: shot ≥ 4 s median, props on screen ≥ 1.5 s, elements carry over across sentences of the same shot, ≥ 3 layers per shot, ≥ 1 FX/ambient motion per chapter, labels under props. Answer: all devices ARE saved (catalog, study, style bible); the miss was in applying them — enforce with checks. Related: [[layout-safety]], [[frame-study-new-refs]].
