---
name: user-sound-preferences
description: "User wants maximum, varied, clearly audible SFX, strong music ducking and a loud voice"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 20793db2-cb73-4fd0-9b21-aace9ff1228e
  modified: 2026-12-02T20:48:28.920Z
---

Maximum SFX: a sound on every element, each kind its own catchy sound, clearly audible (pops ~4 dB under the voice,
hits at voice level). Music must duck hard under the voice (~21 dB under speech). Voice loud: mix at −16 LUFS.

**Why:** the user said "sfx ka hi game hai" — inaudible SFX (an early bug: 30 dB too quiet) made the test feel flat.
**How to apply:** defaults in `app/studio.py` / `app_settings.json` (`sfx_level: max`, `duck_db`, `music_under_db`,
`mix_lufs`); levels per sound in `app/mix.py` SFX_LEVEL. Always measure SFX level vs voice after a mix change.
User also said not to worry about ai33pro credits for quality (2026-12-03), but still show the cost estimate first.
Related: [[style-base-locked]].
