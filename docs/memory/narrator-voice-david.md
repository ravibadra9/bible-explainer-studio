---
name: narrator-voice-david
description: "Narrator voice = ElevenLabs \"David - Engaging, Professional & Clear\" at speed 0.92 (picked 2026-12-04, replaces Liam)"
metadata:
  node_type: memory
  type: user
  originSessionId: b502ee32-ac11-4a91-a869-690b2f65dc08
  modified: 2026-12-03T18:56:41.079Z
---

User was not happy with Liam. On 2026-12-04 the competitor narrator was measured (pitch ~139 Hz, wide expression 12–19 semitones, bright, 153–180 wpm); 407 ElevenLabs male US voices were ranked (Liam #208). David/Patrick/Joe were tested on the hook (747 credits) and the **user picked David**. Set in `app_settings.json` (narrator + verse), speed 0.92; word budget now duration × 165.

**Why:** user wants the voice to sound like the competitor channel's narrator (expressive, bright storyteller).
**How to apply:** use David for new videos; tools: `scripts/voice_print.py`, `cache/voice_rank.json` (ranking), `cache/voice_test/`. Never clone the competitor's voice. Related: [[user-sound-preferences]].
