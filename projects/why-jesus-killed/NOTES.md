# NOTES — Why Was Jesus Killed?

- Title: Why Was Jesus Killed?
- Format: argument (a hard question answered)
- Minutes: 3 (duration target); plan_stats estimates 3.5 minutes from the spoken
  words + pauses + 0.3 s per scene, the same way it estimates 3.4 minutes for the
  3-minute demo.
- Word count: 554 spoken words (script text only; cues, headings, settings,
  pronunciations and speaker labels excluded). Target was 540 ±5% (513–567).
- Scene count: 69 scenes (s001–s069), one per sentence or dialogue line, fragments
  kept as their own scenes.
- Asset count: 53 assets — 21 characters, 10 backgrounds, 22 props. No
  bg-builtin / fx-builtin assets need prompts (they are drawn in code); every one
  of the 53 assets has a full prompt in prompts.csv (batch 1: 21 characters;
  batch 2: 32 backgrounds + props).
- Chapters: 4 — c00 The Question (s001–s012), c01 The Charges (s013–s026),
  c02 The Trial (s027–s042), c03 The Deeper Why (s043–s069).
- Music segments: 4 — mystery, tension, somber, hopeful (gain −21 dB each).
- Motifs: MOT-CROSS (pr-roman-cross-01), MOT-CROWN (pr-god-crown-symbol-01),
  MOT-COIN (pr-coin-pouch-01), each appearing 4–5 times.

## Validator output (tools/planfile.py) — last lines

```
Title: Why Was Jesus Killed?
Scenes: 69   Words: 554   Chapters: 4   Music segments: 4
Assets: 53  {'ch': 21, 'bg': 10, 'pr': 22}
Speakers: {'NARRATOR': 64, 'RICHARD': 1, 'VERSE': 4}
Scenes the planner is unsure about: s032, s065

Everything checks out.
```

## plan_stats output (tools/plan_stats.py)

```
{
 "minutes": 3.5,
 "scenes": 69,
 "scenes_per_min": 19.7,
 "painting_changes_per_min": 15.4,
 "keywords_per_min": 16.3,
 "events_per_min": 59.1,
 "scenes_with_crops": 64,
 "presenter_interrupts": 3,
 "camera": {"push_in": 25, "pan_lr": 12, "pull_out": 15, "pan_rl": 11, "tilt_up": 6},
 "music_segments": 4,
 "chapters": 4,
 "assets": 53,
 "fix": ["looks dense enough"]
}
```

Targets hit: ~20 scenes/min (19.7), ~12 painting changes/min (15.4),
~15 keywords/min (16.3), ~45+ events/min (59.1), 64 of 69 scenes carry a
camera.frame crop, 3 presenter interrupts, no camera hold anywhere.

## The 2 doubt scenes (qc.doubt_scenes)

1. s032 — "The charge they brought to Pilate was treason, that Jesus called
   himself a king." The Gospels report the charge before Pilate in more than
   one form (kingship, forbidding taxes, perverting the nation — Luke 23:2);
   "treason" is my one-word summary of it, not a word the Gospels use.
   Check the wording before voicing.
2. s065 — John 3:16, "For God so loved the world, that he gave his only born
   Son, that whoever believes in him should not perish, but have eternal
   life." The verse is shown as a WEB verse card. I am least sure of the WEB
   rendering "only born Son" (WEB's rendering of the Greek); verify the exact
   WEB wording against a WEB text before rendering.

## Anything I could not do / had to check by hand

- No PDF copy of the prompts was made (the zip's prompt-PDF tool was not
  included; prompts.csv is the complete prompt list).
- The two "scenes not found verbatim in script" notes from the build check are
  only punctuation/whitespace artefacts: s012 has a double space where a
  [[SFX]] cue was stripped, and s052 drops the quotation marks around part of
  the Mark 10:45 phrase in the plan text. The spoken words match the script.
- Character prompts run 122–156 words, above the 50–110 word guideline in
  image_prompt_rules.md — the same is true of the demo's own character prompts
  (84–156 words, average 106), because the fixed character description plus
  the style block plus the green-screen block are long. The fixed descriptions
  were kept verbatim rather than shortened.
- WEB wording: the four quoted verses (Isaiah 53:5, Romans 6:23, Mark 10:45,
  John 3:16) are quoted as WEB. Caiaphas's line in s023 is a paraphrase of
  John 11:50 and is shown only in a speech bubble, never as a verse card.
  No other Bible facts were invented; where a detail was a summary rather
  than a quotation it is narrated, not quoted.
- The 3.8 GB bible-explainer-studio.rar was not touched or extracted, as
  instructed. This package was built only from the uploaded package.zip.
- No images, voice, music or rendered video were produced — the package is
  the script, the edit plan, the image prompts and these notes, ready for the
  render app.
