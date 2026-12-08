# Reference density report — props, characters, shots, SFX (2026-12-08)

Owner's request: count props / cutouts / characters per scene, per 10 s, per minute and per video in the reference
videos, plus SFX, and compare with our video #1 ("Why Did Jesus Pray…", 11:04).

## How it was measured (honest)
| What | How | Reliability |
|---|---|---|
| Shots (cuts) | ffmpeg scene detection over the **full length** of 6 references (5 fps, threshold 8). Same method on our video found 64 shots vs 63 real → method is accurate. | high |
| Cutouts on screen (characters + props) | Counted **by eye** on 1 frame every 2 s, in 2 windows per reference (0:00–2:00 and 2 min at 45 % of the video) = 60 frames × 2 windows × 6 refs = **720 frames** | good (sample, ±15 %) |
| New cutouts per minute | Distinct new characters/props appearing in each counted minute | good (sample) |
| Texts on screen | Same frames | good |
| SFX | Tried 2 automatic detectors and **tested them on our own video, where every SFX time is known**: 85 % false hits (speech "s/t/k" sounds look like whooshes). Not used. The older study (STYLE_PROFILE.md) measured that **cuts and keyword pops carry an SFX** in all refs (+4.7…+6.2 dB high band at cuts). An exact reference SFX count needs vocal separation (e.g. the free Demucs tool) — not installed. | see note |

## Per reference (videos in reference/)
| Ref | Length | Shots | Shots/min (whole) | Shots/min first 3 min | Median shot | Cutouts on screen / frame | New cutouts / min | Texts / frame |
|---|---|---|---|---|---|---|---|---|
| Ref 1 (Trees, journey) | 32.2 min | 377 | **11.7** | **14.7** | 4.6 s | **2.2 – 3.7** (avg ≈ 2.9) | **10 – 30** (avg ≈ 17) | 0.6 |
| Ref 2 (Ocean, journey) | 36.2 min | 353 | 9.7 | 10.3 | 5.8 s | 1.5 – 1.8 (4 with roadmap icons) | 7 – 19 (≈ 11) | 0.6 |
| Ref 3 (Genocide, argument) | 29.1 min | 120 | 4.1 | 3.7 | 12.4 s | 1.0 – 2.7 (≈ 1.6) | 4 – 12 (≈ 9) | 0.9 |
| Ref 4 (Slavery/genocide, argument) | 87.0 min | 586 | 6.7 | 12.0 | 7.2 s | 2.0 – 3.8 (≈ 2.6) | 10 – 14 (≈ 12) | 1.2 |
| Ref A (Slavery, argument) | 24.6 min | 160 | 6.5 | 5.3 | 8.7 s | 1.5 – 2.6 (≈ 2.1) | 5 – 14 (≈ 9) | 0.8 |
| New 1 (6) (David, cinematic story) | 49.8 min | 295 | 5.9 | 8.3 | 8.6 s | 1.5 – 2.4 (≈ 1.9) | 3 – 8 (≈ 5) | 0.5 |
| **OUR video #1** | 11.1 min | 64 | 5.8 | 6.3 | 9.5 s | **1.54** (16 % of frames have none) | **4 – 5** (17 in minute 1) | ≈ 1.0 |

Per 10 seconds (= per-minute ÷ 6):
| | Shots / 10 s | New cutouts / 10 s | 10-s windows with no cut |
|---|---|---|---|
| Ref 1 | 1.95 | ≈ 2.8 | 4 % |
| Ref 2 | 1.61 | ≈ 1.8 | 6 % |
| Ref 4 | 1.12 | ≈ 2.0 | 24 % |
| Ref A | 1.07 | ≈ 1.5 | 17 % |
| Ref 3 | 0.68 | ≈ 1.5 | 43 % |
| **Ours** | 0.94 | **≈ 0.75** | 27 % |

Per scene (shot): references put **2–4 cutouts in one held shot and add them one by one** (Ref 4 1:00–2:00: slave +
scribe + desk, then "50 SHEKELS" coin bag, then a heart, then a speech bubble, all in one shot; Ref 4 39:10: Richard
alone, then Bible + tag, then money bag, then sword, then ? marks, then 2 picture cards). Ours: **52 of 63 shots had no
prop at all**; props entered 23 times in 11 min (2.1 / min).

Per video (estimate = new cutouts / min × minutes; many characters return, so distinct image files are fewer):
| | Cutout appearances in the video | Likely distinct images |
|---|---|---|
| Ref 1 (32 min) | ≈ 550 | ≈ 200–250 |
| Ref 4 (87 min) | ≈ 1,000 | ≈ 350+ |
| Ref A (25 min) | ≈ 220 | ≈ 120–150 |
| Ref 3 (29 min) | ≈ 260 | ≈ 120 |
| **Ours (11 min)** | **≈ 70** | **70** (57 new + 13 reused) |
(The planner rule "25 min → 200–230 images" matches Ref 1; for 11 min that is ≈ 90–100 images, we used 70.)

## SFX (measured with Demucs, 2026-12-08)
Method: Demucs (free, open source, own env `.venv-demucs/`) split each 2-min window into voice and music+effects; sharp
onsets in the music+effects track were counted. **Calibrated on our own video**, whose 113 SFX in the same windows are
known: best setting finds 0.83× the true number (recall 0.55, precision 0.65) → counts below are corrected by ÷0.83 and
are **estimates (±30 %)**. Script: `scripts/sfx_count_demucs.py`.

| Window (2 min) | SFX / min (corrected) | SFX / 10 s | 10-s windows with no SFX |
|---|---|---|---|
| Ref 1 start / mid | 33 / 35 | 4.6 / 4.8 | 0 % / 0 % |
| Ref 2 start / mid | 30 / 32 | 4.1 / 4.4 | 0 % / 0 % |
| Ref 3 start / mid | 26 / 29 | 3.6 / 4.0 | 17 % / 8 % |
| Ref 4 start / mid | 30 / 22 | 4.2 / 3.0 | 8 % / 0 % |
| Ref A start / mid | 27 / 14 | 3.8 / 1.9 | 8 % / 0 % |
| New 1 (6) start / mid | (76 / 38 — its cinematic drum music fools the counter; not used) | | |
| **Ours** start / mid (detected) | 30 / 26 (**true: 28 / min**) | 4.2 / 3.7 | 0 % |

- **Result:** the references use about **25–35 SFX per minute** (≈ 4–5 per 10 s); journey videos (Ref 1, 2) the most,
  argument videos (Ref 3, A) a little fewer. **Ours (≈ 26–28 / min, exact 25.9 over the whole video) is at their level,
  not above** — earlier estimate corrected. Per shot: Ref 1 ≈ 3 SFX per shot (shots are short), ours 4.5 (long shots).
- Ours: 287 SFX, 25 different sounds (click 43, ding 21, boing 19, sparkle 17, whip 16 …).
- Target: **30–35 SFX / min**, one on every prop entrance, cut and text pop; never a 10-s window without one.

## Patterns seen in the references
1. **Opening minute = montage of cutouts:** Ref 1 shows ~30 different cutouts in the first 60 s (8 numbered trees, bush,
   ram, priest, almond branch, fig, olive, Adam & Eve, cross sign); Ref 2 a 13-stop roadmap of medallions; Ref 4 a
   checklist + 3 picture medallions; Ref A ship → chained slave → note → map with a route ship → coins.
2. **Hold the shot, add meaningful props inside it** (see Ref 4 above). The background stays; the story is built with
   objects that the narration names (coin bag on "50 shekels", heart on "loves", sword on "sword").
3. **Every prop is literal and named by the voice** (bread + sword when David gets bread and a sword; skulls on "drowned";
   dice in a game; a heart, a bubble "No! Stop it!").
4. **Argument sections slow down** (Ref 3 13:05–14:05: 1.0 cutout/frame, a 12-s verse page, Richard close-ups) — but
   they still add tags, a giant hand, ? marks.
5. **Characters stand apart, never covering each other's faces**; labels sit beside or above heads, never on faces.
6. **Hero on one side, text on the other** (Ref 4, Ref A, Ref 1 mid): character left/right third, title in the empty
   side — the owner asked for exactly this.
7. Cinematic-story refs (New 1 (6)) use few props and long close-ups — not our base style.

## Targets for our next plans (proposal — waiting for the owner's OK)
| Measure | Ours now | Target |
|---|---|---|
| Cutouts on screen per frame | 1.54 | **≥ 2.5** (≥ 3 in the first 2 min) |
| New cutouts per minute | 4–5 | **≥ 10** (≥ 20 in minute 1) |
| Shots with no prop | 52 of 63 | **0** — every shot has ≥ 1 named prop |
| Prop entrances per shot | 0.4 | **2–4**, added one by one on their words |
| Shots per min, first 3 min | 6.3 | **10–12** |
| Shots per min after | 5.8 | 6–8 |
| Images for 11 min | 70 | **90–110** (reuse characters, more props) |
| SFX per min | 25.9 | **30–35**, one on every prop entrance, cut and text pop |
