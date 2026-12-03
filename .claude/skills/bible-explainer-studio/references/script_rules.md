# Script rules

Base: the user's master prompt `skill/sources/MASTER_SCRIPT_PROMPT_v3_ULTRA.md` (SCRIPT ARCHITECT ULTRA v3).
Read it once and follow it — hook types, 5 acts, 7-beat units, cast rules, sentence engine, retention engine, cues,
self-review — with these changes for this studio:

| Master prompt says | Here |
|---|---|
| 150 wpm, words = duration × 150 | **165 wpm**, words = duration × 165 (±5 %). Narrator David (2026-12-04) 153 wpm raw at 0.92 → ~165 after pause tightening; competitor 153–180 |
| Input TOPIC + DURATION | Title or title + brief, and duration |
| Preset STORY-DEBATE / LECTURE | Use **journey** or **argument** (below); both keep the named cast |
| Output 4 parts in chat | Save the full script to `projects/<slug>/script.md`; show only settings + chapter list + counts |
| Any Bible text | **WEB** (World English Bible), exact words, with the reference in `[[QUOTE: Book c:v]]` or `[[PILL: …]]` |

## Format A — journey ("The entire Bible from X's perspective")  (Ref 1 trees, Ref 2 ocean)
1. Cold open (0–50 s): the claim + "sounds strange, I know" over a fast montage of the stops (roadmap).
2. Frame character with a modern problem ("Our buddy Henry here has a bit of a problem…") — 2–3 lines.
3. Stops in Bible order, each 2–4 min: arrive (stop number) → set the scene → retell → a word study
   (Hebrew/Greek word + meaning) → the hidden link to Jesus → a short cut back to the frame character.
4. Climax at the cross (darkest, slowest), Revelation mirrors Genesis.
5. The frame character's problem is resolved by the theme (brightest). Next-video pitch + subscribe (last 20 s).
Number of stops: ~1 per 2.5 minutes (25 min → 8–10 stops).

## Format B — argument ("Did God really…?", "Does the Bible say…?")  (Ref A slavery, Ref 3 genocide)
Hard quote or accusation as the hook → "Wait, what?" + promise ("I'm not going to soften any of this") → sceptic /
seeker / believer characters introduced by name + one trait → cases one by one with verses and word studies →
zoom out to the bigger picture → the turn to Jesus → the question answered → a personal challenge ("The choice is yours").

## Always
- First sentence: a concrete picture or a number. Sentences ~12 words, 8–10 % fragments (≤ 4 words) after punches.
- Every 60–90 s a beat (reveal, number, question, subversion, cliffhanger, emotion shift).
- Word studies: 1 per stop / case (give the original word and a plain-English pronunciation for the dictionary).
- Mark every quote with its reference; mark every unsure fact `[[VERIFY]]`.
- Add a `PRONUNCIATIONS:` list at the end of script.md for Hebrew/Greek words and hard names (word → sounds-like).
