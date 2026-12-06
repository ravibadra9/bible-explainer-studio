# Handover Notes — Why Didn't People Help Jesus During the Crucifixion?

- **Final MP4:** `projects/why-didnt-people-help-jesus/out/Why_Didnt_People_Help_Jesus_During_the_Crucifixion_1080p.mp4`
- **Specs:** `1920x1080`, `30 fps`, **72.68 s** (`72.8 MB`, `44.1 kHz` mixed audio), `169 words`, `13 scenes` across `8 held shots`, `3 chapters`
- **Format / Opening:** `argument` / `question_slam` (`NO HELP?` on frame 1)
- **Word-for-word WEB Verses:** `Matthew 26:56`, `Mark 15:31`
- **Art & Layer Style:** All 19 real images imported from `crucifixion_batch1_images.zip` following `docs/STYLE_PROMPT_EXAMPLES.md` (charcoal-sepia `#231F20` ink monochrome characters & Tier A props, Tier B tactile props, lineless atmospheric `bg-*`, `pr-mid-*` midground cutouts, and blurred `pr-fg-*` dirty-frame foreground layers).

## Quality Gates
- **Gate A (`planfile.py`):** `Everything checks out.` (0 errors, 0 warnings)
- **Density (`plan_stats.py`):** `looks dense enough` (`keywords_per_min: 3.8`, `events_per_min: 29.4–30.4`)
- **Assets (`assets_intake.py`):** `17 ok, 2 warn` (`pr-crown-thorns-01`, `pr-fg-olive-branch-01` edge-margin notes), `0 failed, 0 missing`
- **Gate B (`layout.py`):** `0 errors, 1 warning` (`labels/warn` on `s001`)
- **Gate C (`render_qa.py`):** `black: 0`, `blank: 1` (`0.5 s` at `50.8 s` — verified via extracted frame `qa_50_8.jpg` / `qa_51_3.jpg` as the 10-frame `defocus` transition into `s010`, not an empty frame)

## Devices Per Chapter
| Chapter | Devices Used | Signature Devices |
|---|---|---|
| `c00` Fear of Rome (s001–s004) | `big_word`, `caption_bar`, `keyword`, `label`, `pov`, `number`, `fx-clouds`, `fx-rain`, `fx-lightning` | `pov` |
| `c01` Scattered Friends (s005–s008) | `label`, `verse_card`, `myth_bible`, `bubble`, `fx-stars`, `fx-rays`, `fx-clouds` | `myth_bible` |
| `c02` Why He Stayed (s009–s013) | `label`, `bubble`, `quote_badge`, `keyword` (`strike`), `choice`, `fx-spotlight`, `fx-rays`, `fx-dawn`, `fx-halo`, `fx-burst` | `choice`, `fx-builtin-dawn` |

- **Median shot length:** `~8.2 s` (8 shots across 72.7 s)
- **Keyword share:** `2 / 14` texts (`14.3 %`, well below 25 % cap)
- **2 scenes least sure about:** `s007` (`myth_bible` card over Pilate court) and `s012` (`choice` card over dawn Golgotha)
