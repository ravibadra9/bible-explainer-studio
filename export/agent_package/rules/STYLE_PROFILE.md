# Style profile: "Bible Animations" long-form explainers (5 references, updated 2026-12-03)

| Ref | File | Topic / format | Length |
|---|---|---|---|
| A | `bible_animations.mp4` (youtu.be/6I0d5twx8r8) | "Does the Bible say slavery is wrong?": argument | 24.6 min |
| B | `Ref 1.mp4` | "The entire Bible from a tree's perspective": journey, 8 stops | 32.2 min |
| C | `Ref 2.mp4` | "The entire Bible from the ocean's perspective": journey, 13 stops | 36.2 min |
| D | `Ref 3.mp4` | "God commanded genocide?": argument, 3 hard cases | 29.0 min |
| E | `Ref 4.mp4` | "The God of the Old Testament (full movie)": a compilation that contains A and D plus a women episode | 87.0 min |

All five are from the same channel. E repeats A and D, so its numbers confirm rather than add.
Tools: `scripts/analyze_video.py` (cuts, colour), `transcribe.py`, `voice_stats.py`, `deep_style.py` (camera, text
animation, labels, transitions, sound hits, palette), `logo_music.py` (watermark, music changes). Raw data in
`analysis*/` (`analysis.json`, `voice.json`, `deep.json`, `logo_music.json`). Looked at: one overview sheet per video,
and for A the text-entrance and transition strips.
Also adopted: rules from the user's EDIT-DIRECTOR v3.1 PDF (see PLAN.md); where the PDF and these measurements differ,
these measurements win.

## 1. Cutting and pacing
| Measure | A | B | C | D | E | **Target (25 min)** |
|---|---|---|---|---|---|---|
| Scene changes per min | 7.4 | 13.1 | 10.4 | 5.0 | 7.5 | **8–10** (argument 7–9, journey 10–13) |
| Shot median (s) | 7.5 | 4.0 | 5.5 | 10.3 | 6.6 | **5.5–7** |
| Shot 10th–90th pct (s) | 2.2–13.8 | 1.0–8.8 | 1.6–9.6 | 1.3–23 | 1.6–15 | 1.5–14 |
| First 2 min, cuts/min | 7.5 | 18 | 10.5 | 5.5 | 6–14 | **opening faster than the body** |
- Journey videos (B, C) cut faster than argument videos (A, D); D holds long shots on verse pages and grid boards.
- Single dips to 2.5–5 cuts/min sit on emotional beats. The last 2 minutes are the brightest part of every video (luma 175–200).
- Grim sections drop to luma 100–135: night, storm, hell, the cross.

## 2. Camera inside shots (`deep_style.py`, ORB + RANSAC at 4 fps)
| | A | B | C | D | E | **Target** |
|---|---|---|---|---|---|---|
| Push-in shots | 29 % | 26 % | 40 % | 24 % | 26 % | **~28 %** |
| Pull-out | 17 % | 7 % | 18 % | 28 % | 13 % | ~15 % |
| Pan | 13 % | 7 % | 15 % | 12 % | 17 % | ~13 % |
| Camera still (things move inside) | 41 % | 60 % | 27 % | 36 % | 43 % | ~44 % |
| Push speed (% scale per s) | 1.1 | 0.9 | 1.0 | 1.7 | 0.9 | **≈1 %/s**; whole push ≈ +4–7 % (D up to +13 %) |
| Pan speed (% of width per s) | 1.6 | 1.3 | 1.2 | 3.0 | 1.3 | ≈1.3 %/s |
| Local animation (pixels changing after camera removal) | 7.6 % | 6.6 % | 7.5 % | 7.0 % | 8.1 % | **≈7 %: figures always move a little** |
| Shots with a focus pull / background blur | 7 % | 3 % | 6 % | 19 % | 9 % | ~8 % |

## 3. Text
**Keyword title** (orange `#EF9D17` ≈ `#F0A015`, heavy sans, dark outline + shadow, usually on a dark see-through box)
| | A | B | C | D | E | **Target** |
|---|---|---|---|---|---|---|
| New keyword titles per min | 3.5 | 4.9 | 4.2 | 1.9 | 3.5 | **3.5–4.5** |
| Hold on screen (median s) | 5.1 | 3.5 | 4.0 | 6.2 | 5.1 | **4–5 s** |
| Share of screen time with a keyword | 36 % | 31 % | 28 % | 22 % | 36 % | **~30 %** |
| Entrance time (median s) | 0.13 | 0.10 | 0.07 | 0.13 | 0.17 | **0.1–0.25 s** |
| Entrance kind: fade / instant / wipe / scale-pop / slide | 21/20/35/15/8 | 45/28/19/7/1 | 40/43/6/7/5 | 13/31/40/13/4 | 41/17/26/10/7 | **fade 35, instant 25, wipe 25, pop 10, slide 5** |
| Vertical centre (fraction of height) | 0.31 | 0.41 | 0.31 | 0.25 | 0.32 | **0.30, horizontally centred** |
| Block height (fraction of frame) | 0.09 | 0.07 | 0.10 | 0.09 | 0.08 | 0.08–0.10 (big title words up to 0.5) |
| Delay after the cut (median s) | 2.6 | 1.1 | 1.8 | 2.5 | 1.9 | **≈2 s: on the spoken word, not on the cut** |
- Seen in the strips: the word fades in from ~30 % opacity while shrinking from ~115 % to 100 % in ~0.25 s, then drifts
  slightly upward while held. Following words (white in black boxes) stack under it, one per spoken word. It leaves with the cut.
- Out animation: mostly instant (with the cut), 0.03–0.4 s fade otherwise.

**Name labels / small boxed words** (white caps on black box): 1.7–4.3 per min, held 1.2–2.5 s, sitting at
~0.3 of frame height above the person.

**Verse card**: reference as the underlined title, verse in a small serif/sans below, on a grey printed-Bible page with
a vignette or on a grid card; it zooms up from small (~0.3 s). Key words highlighted yellow. **Speech bubbles** hold short quotes.

## 4. Transitions
| | A | B | C | D | E | **Target** |
|---|---|---|---|---|---|---|
| Hard cut | 86 % | 93 % | 96 % | 79 % | 88 % | **≈90 %** |
| Dissolve | 9 % | 4 % | 3 % | 6 % | 4 % | ~5 % (chapter/act changes), 0.3–0.6 s |
| Other (zoom/blur/slide) | 6 % | 3 % | 1 % | 16 % | 9 % | ≤5 % |
Movement between ideas happens inside the scene (props rising from the bottom, characters sliding in, a card zooming
up), not through fancy transitions.

## 5. Sound
| | A | B | C | D | E | **Target** |
|---|---|---|---|---|---|---|
| Words per min | 176 | 176 | 177 | 194 | 186 | **176–190** (timing comes from the real voice) |
| Pause median (s) | 0.42 | 0.48 | 0.46 | 0.42 | 0.46 | 0.45 |
| Pauses > 1 s per min | 0.04 | 0.09 | 0.06 | 0.28 | 0.21 | ~0.1–0.3 (only on big beats) |
| Sentence median / p90 (words) | 12/22 | 12/24 | 12/22 | 9/18 | 10/22 | **10–12 / 22** |
| Fragments ≤ 4 words | 7 % | 8 % | 5 % | 14 % | 10 % | 8–10 % |
| Music under voice (dB, in pauses) | 9.7 | 11.4 | 11.0 | 4.3 | 8.4 | **≈10 dB** (D is louder) |
| Sound hit at cuts, high band (dB over random) | +4.7 | +5.9 | +4.8 | +6.2 | +5.4 | **an SFX on most cuts** |
| Sound hit at keyword pops, high / low band (dB over random) | +5.3/+2.6 | +2.5/+3.4 | +2.3/+1.7 | +6.0/+3.8 | +4.0/+2.2 | **pop/whoosh + soft thump on keyword pops** |
| Music track changes, clear / soft, per 10 min | 2.8/4.1 | 1.2/4.0 | 1.1/3.9 | 1.7/5.2 | 2.0/4.1 | **clear change every 3–7 min, softer shift every ~2.5 min** |
- Music changes land on structure points: the end of the hook, the sponsor slot, each new stop/chapter or new
  character, and the climax/resolution. The voice starts on frame 1 (0 s silence).

## 6. Look, layers, palette
- 2D cut-out cartoon: white figures with thick black outlines and no faces (the channel's brand; ours must differ).
  God is never a human face: a crown-shaped figure, a light burst, or hands holding the earth.
- Layers, back to front: painted background (blurs and greys out when a hero prop arrives) → midground
  figures/crowds → hero prop (rises from the bottom or pops) → big blurred foreground object → text → connectors
  (arrows, dotted routes, speech bubbles, name labels, numbered medallions) → grade/texture (dark, red, vignette,
  Bible-page paper) → logo.
- Palette (k-means over each video): off-white `#EEEDEC`/`#E0DCD9`, warm greys `#D6CCC0` `#9D9489` `#767260`, browns
  `#5F4832` `#AB793E`, sand `#DCAC61`/`#E6B46D`, near-black `#251E1D`, sea teal `#9BD6E3`/`#405053`; accent orange `#EF9D17`.
- Study scenes: grey grid-paper board (`#EFEFEC`-like) or an old printed Bible page with a vignette; together roughly a
  quarter to a third of shots in the argument videos.
- **Logo:** top-right, ≈1.5 % margin, width ≈14 % of the frame (E up to 23 %), white at ≈18 % opacity (13–29 %), on ~94 % of the video (B).

## 7. Graphic devices (from the overview sheets)
Keyword title + word stack · name labels · verse card (Bible page or grid card) · speech bubble · grid-board word study
(Hebrew/Greek, icons, crossed-out items) · roadmap with numbered medallions and a dotted route · labelled image tiles
and split comparisons ("GOD old / GOD new") · big 3D red word, cracked or bleeding · foreground blur framing ·
half-body slide-in · props rising from the bottom · dark/B&W/red grade · recurring modern characters (Henry,
Richard the sceptic, Lisa, Joe) in an apartment/office · channel logo sting between parts (D, E) · sponsor segment
with product footage and QR (skip) · end screen with 2 video slots + Subscribe (~15–20 s).

## 8. Story shapes
**Journey ("the entire Bible from X's perspective"), B and C:** cold open with the claim ("sounds strange, I know") over a
montage of the stops → a modern frame character with a problem → (sponsor) → stop by stop in Bible order (scene → event
→ word study → link to Jesus → back to the frame character), 2–4 min each → climax at the cross (darkest, slowest) →
Revelation mirrors Genesis → the frame character's problem resolved (brightest) → next-video pitch.

**Argument (A, D, E):** a hard quote or accusation as the hook (a verse, or Dawkins' quote in E) → "wait, what?" + the
promise ("I'm not going to soften any of this") → sceptic/seeker characters introduced (Richard, Lisa, Joe) → cases
one by one with verse cards and word studies (*ebed*, *herem*) → zoom out to the bigger picture → the turn to Jesus →
the question answered → a personal challenge ("The choice is yours").

## 9. What this means for our tool
- 25 min ≈ 4,400–4,700 words ≈ 200–250 scene changes; with reuse (same background, new text/prop), about 200–230 images.
- Something new appears every 2–3 s; the camera pushes in ~1 %/s on about a quarter of shots, and figures always move a little.
- Text: keyword titles upper-centre, 3.5–4.5 per min, 4–5 s hold, entering in 0.1–0.25 s on the spoken word; never two text animations at once.
- ≈90 % hard cuts, cuts and keyword pops carry an SFX, music ≈10 dB under the voice, changing at chapter points.
- Build first: keyword title + stack, name label, verse card, speech bubble, grid board, roadmap with route, prop
  rise/pop, background blur-and-grey focus, foreground blur, edge slide-in, dark grade, logo layer.
