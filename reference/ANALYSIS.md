# Reference analysis: "Bible Animations" long-form explainer

Source: https://youtu.be/6I0d5twx8r8 (downloaded 2026-12-02 for analysis only, 720p, `reference/bible_animations.mp4`).
Measured files (in `reference/analysis/`): `analysis.json` (cuts, colour), `analysis/transcript.json` (word timings), contact sheets `analysis/sheet_*.jpg`,
2 fps strips `analysis/inshot_*.jpg`.

## Format
- 16:9 landscape, 24 min 34 s, 4,330 words. A Bible topic answered as an argument ("Does the Bible say slavery is wrong?").
- Look: 2D cut-out cartoon. White figures with thick black outlines and no faces (their design is the channel's brand,
  so a new skill must use its own character design). Painted, softly blurred backgrounds (desert towns, libraries,
  churches, ships, maps). Motion graphics sit on top.

## Editing numbers
| Measure | Value |
|---|---|
| Scene changes | 183 (7.4 per minute); shot mean 8.0 s, median 7.5 s, 10th to 90th percentile 2.2 to 13.8 s, longest 30 s |
| Pacing over time | 6 to 10 per minute until minute 20, then 3.5 to 5.5 per minute (slower, reflective ending) |
| Graphic events inside a shot | about one every 2 to 3 s (keyword pop, card, arrow, character slide); measured from the 2 fps strips |
| Motion inside shots | median frame change 2.1; only 7 % of frames still. Something always drifts, walks or zooms |
| Brightness | mean luma 155 (bright, high-key), saturation 61; gets brighter toward the end (148 to 175) |
| Detail | edge density 10.6 % |

## Recurring graphic devices (the editing grammar)
1. **Keyword stack:** one big orange word (heavy sans, dark shadow), then smaller white words in black boxes stacking
   under it, each popping in on the spoken word, all fading out together ("6 YEARS / every / 7 Years / FREED").
2. **Verse card:** book + chapter:verse as a title, the verse typed in below, on a paper or grid card; sometimes over a
   grey printed-Bible page with a vignette. Key words highlighted in yellow.
3. **Torn paper notes** with handwritten-style bullet points sliding in at an angle.
4. **Map** sliding in, with a dotted route and a small icon travelling along it.
5. **Big red/orange title word** in 3D lettering behind or in front of a character ("SLAVES", "FAIL", "ENDING"),
   sometimes cracked or split apart.
6. **Character slides in from the frame edge** (half-body, close to camera) to "react", or walks across the scene.
7. **Rack focus:** the background blurs when text appears; black-and-white grade for grim moments.
8. **Icons:** question marks, arrows, clocks, shields, coins, crowns, a Bible book; numbered 1/2/3 panels.
9. **Transitions:** mostly soft crossfades and blurs, a few slides; no hard whips.

## Narration and sound
| Measure | Value |
|---|---|
| Pace | 176 words/min; pause median 0.42 s; only 1 pause over 1 s |
| Sentences | median 12 words (mean 12.9, 90th percentile 22, max 40); only 7 % are 4 words or fewer |
| Voice | first person, conversational teacher; 28 questions, "you" 62 times; ends on a direct challenge to the viewer |
| Music | a bed about 10 dB under the voice (measured in the pauses); whooshes and pops on graphics |

## Story shape (from the transcript)
Hook with a vivid historical scene and a number ("500 years ago… 30 pieces of silver") → the uncomfortable verse
stated plainly → "we'll be exploring" promise → a sceptic character's objection → word study (Hebrew "ebed") →
law by law with verse cards → modern comparison → turn to Jesus/Paul ("charge it to me") → the question asked again
and answered → personal challenge and call ("The choice is yours").

## Can a skill make this? Verdict
- **Editing and motion: yes, in code.** Every device above is 2D layering, text animation, slides, blur, crossfades
  and camera drift, which Remotion does well and renders fast.
- **The art is the hard part.** About 180 different scenes need painted backgrounds and many character poses.
  Code alone can draw simple outline figures (SVG puppets), not painted backgrounds. Practical route: generated
  images (backgrounds and characters on plain backgrounds, cut out automatically), animated in code. This is close to
  the user's existing `image-bible-explainer` pipeline, but with a new, original character style.
- **Script:** the user's `script-bible-explainer` skill already writes 25-minute scripts in this family.
