"""Write docs/VISUAL_GRAMMAR.md from data/visual_grammar.json (run after vg_build.py)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "data" / "visual_grammar.json").read_text(encoding="utf-8"))
L = []
w = L.append

w("# Visual Grammar — what the competitor shows for each kind of sentence (Phase 1, 2026-12-08)")
w("")
w("Rule book for the **Visual Director** engine. Data: `data/visual_grammar.json` (all numbers + 1,182 labelled rows).")
w("Made by: `scripts/vg_sentences.py` → `scripts/vg_sheets.py` → hand labels `data/vg/labels/*.txt` → `scripts/vg_build.py` → `scripts/vg_doc.py`.")
w("")
w("## 1. How it was made (honest)")
w("- 10 reference videos, 3 windows each: first 3 min + 3 min at ~40 % + 3 min at ~75 % (79 min of video).")
w("- Sentences from the faster-whisper word times (already in `reference/analysis*/` and `reference/study_new/V*/`).")
w("- For every sentence 3 frames (start / middle / end, or one per shot when there is a cut) on contact sheets "
  "(`data/vg/sheets/`, 99 sheets); **every sheet looked at by eye** and each sentence labelled: type, hero + pose, props, "
  "cutouts on screen at the 3 frames, positions, text device, camera, what was added.")
w("- 'Named by the voice' is an automatic word match (prop name word = spoken word), so it is a **low estimate**; by eye "
  "the main new prop is almost always tied to a spoken noun.")
w("- Videos: " + ", ".join(f"{v['id']} = {v['title']}" for v in d["source"]["videos"]) + ".")
w("")
o = d["overall"]
w("## 2. Big numbers (refs vs our video #1 vs target)")
w("| Measure | Refs (all) | Refs first 3 min | Our video #1 | **Target** |")
w("|---|---|---|---|---|")
t = d["targets"]
w(f"| Cutouts on screen (middle of sentence) | {o['all']['cutouts_on_screen_mean']} | {o['first_3_min']['cutouts_on_screen_mean']} | 1.54 | **≥ {t['cutouts_on_screen_mid_sentence']['target']} (3.0 first 3 min)** |")
w(f"| New cutouts per minute | {o['all']['new_props_per_min']} | {o['first_3_min']['new_props_per_min']} | 4–5 | **≥ {t['new_cutouts_per_min']['target']} (22 first 3 min)** |")
w(f"| Sentences that bring a new cutout | {o['all']['sentence_with_new_prop_pct']} % | {o['first_3_min']['sentence_with_new_prop_pct']} % | ~20 % (est.) | **≥ 75 %** |")
w(f"| Cutout added inside the sentence (held shot) | {o['all']['new_cutout_inside_sentence_pct']} % | {o['first_3_min']['new_cutout_inside_sentence_pct']} % | low | **≥ 35 %, 2–4 per held shot** |")
w(f"| Sentences with an empty screen (0 cutouts) | {o['all']['zero_cutout_pct']} % | {o['first_3_min']['zero_cutout_pct']} % | 16 % of frames | **0 %** |")
w(f"| Cuts per minute | {o['all']['cuts_per_min']} | {o['first_3_min']['cuts_per_min']} | 5.8 | **8 (10 first 3 min)** |")
w(f"| Presenter on screen | {o['all']['presenter_pct']} % | {o['first_3_min']['presenter_pct']} % | — | 12–18 % |")
w("| SFX per minute | 25–35 | — | 26 | **30–35** |")
w("")
w("Text devices used (share of sentences, all refs): " + ", ".join(f"{k} {v} %" for k, v in o["all"]["text_pct"].items()) + ".")
w("Camera: push on " + str(o["all"]["camera_pct"].get("push", 0)) + " % of sentences (never still), a hard cut inside "
  + str(o["all"]["camera_pct"].get("cut", 0)) + " %.")
w("Hero position: left " + str(o["all"]["hero_third_pct"]["L"]) + " %, centre " + str(o["all"]["hero_third_pct"]["C"])
  + " %, right " + str(o["all"]["hero_third_pct"]["R"]) + " % — when text is in the shot, the hero is left or right, the text on the other side.")
w("")
w("## 3. Per video")
w("| Ref | Sentences | Cutouts on screen | New cutouts / min | Cuts / min | Empty-screen sentences | Main sentence types |")
w("|---|---|---|---|---|---|---|")
for v, r in d["per_video"].items():
    mix = ", ".join(f"{k} {p}%" for k, p in list(r["type_mix_pct"].items())[:4])
    w(f"| {v} | {r['rows']} | {r['cutouts_on_screen_mean']} | {r['new_props_per_min']} | {r['cuts_per_min']} | {r['zero_cutout_pct']} % | {mix} |")
w("")
w("Best density: **V7 Jacob** (19.4 new/min) and **R2/R1** (18/17). Sparsest: **R3** and **Ref A** (argument videos, long verse pages). "
  "Every ref has empty stretches (full-page verses 10–30 s, lone figure 12–15 s) — **that is where we beat them**.")
w("")
w("## 4. Sentence types — what the refs show (numbers) and what we do")
w("A sentence can have 2 types (e.g. PER+ACT); numbers count both. 'New props' = cutouts that were not on screen in the sentence before.")
w("")
w("| Type | Meaning | Rows | Cutouts on screen | New props / sentence | Added inside % | Empty % | Hero % | Top text devices |")
w("|---|---|---|---|---|---|---|---|---|")
for k, r in d["rules_by_type"].items():
    td = ", ".join(f"{a} {b}%" for a, b in list(r["text_devices_pct"].items())[:3])
    w(f"| **{k}** | {r['meaning']} | {r['rows']} | {r['cutouts_on_screen']['mean']} | {r['new_props_per_sentence']} | {r['new_cutout_inside_sentence_pct']} | {r['zero_cutout_pct']} | {r['hero_pct']} | {td} |")
w("")
w("### Recipe per type (the Visual Director uses this)")
for k, r in d["director_rules"].items():
    if k.startswith("_"):
        continue
    w(f"**{k}** — {r['visual']}  ")
    w(f"Props to add: {r['props'][0]}–{r['props'][1]} · text: {', '.join(r['text'])} · camera: {r['camera']}  ")
    w(f"Seen: {'; '.join(r['ref_examples'])}  ")
    w(f"**Beat them:** {r['beat']}")
    if "timing" in r:
        w(f"Timing: {r['timing']}")
    w("")
w("## 5. Global rules")
for g in d["global_rules"]:
    w(f"- {g}")
w("")
w("## 6. Fixed screen zones (no-overlap plan for Phase 2)")
w("| Zone | x | y | Use |")
w("|---|---|---|---|")
for k, z in d["zones"].items():
    if k.startswith("_") or k in ("rules", "fg_frame"):
        continue
    w(f"| {k} | {z.get('x0', 0)}–{z.get('x1', 1)} | {z['y0']}–{z['y1']} | {z.get('_use', '')} |")
w("Rules: " + "; ".join(d["zones"]["rules"]) + ".")
w("")
w("## 7. New devices found in this study (locked in `reference/DEVICE_CATALOG.md` section K)")
w("| # | Device | What | Seen | Use | Status |")
w("|---|---|---|---|---|---|")
for n in d["new_devices"]:
    w(f"| {n['id']} | {n['name']} | {n['what']} | {n['seen']} | {n['use']} | {n['status']} |")
w("")
w("## 8. Character and prop style (owner asked 2026-12-08)")
s = d["styles"]
w("Base style guide: `docs/STYLE_PROMPT_EXAMPLES.md` (read first). What this study adds:")
for k, v in s["common"].items():
    w(f"- **{k}:** {v}")
w("")
w("| Ref | How its characters / props look |")
w("|---|---|")
for k, v in s["per_reference"].items():
    w(f"| {k} | {v} |")
w("")
w("Prompt templates (fill the {} parts):")
for k, v in s["prompt_templates"].items():
    w(f"- **{k}:** {v}")
w("")
w("Most-added props in the 10 refs (what to keep in our library, drawn in OUR style): "
  + ", ".join(f"{k} ({v})" for k, v in list(d["prop_frequency"].items())[:50]) + ".")
w("")
w("## 9. Subscribe / engagement timing seen")
w("- Subscribe ask: V7 at 1:10, V1 at 1:15, R4 at 2:29 — always right after the promise of the video, over a blurred scene, 4–8 s.")
w("- Ref 4 promise device: YOU figure + progress bar filling + power-up shape (\"commit to watching the entire video…\").")
w("- V9 donation ask at 2:14; V9 cross-promo card of its own older video at 15:38.")
w("- Rhetorical questions are open loops (Q type, 6 % of sentences) — Phase 3 must pay each one off.")
w("")
w("## 10. Phase 2 contract (for any agent)")
c = d["phase2_contract"]
w(f"Input: {c['input']}")
for i, st in enumerate(c["steps"], 1):
    w(f"{i}. {st}")
w("Gates: " + "; ".join(c["gates"]) + ".")
w("")
w("## 11. Phase 2 — the Visual Director engine (built 2026-12-08)")
w("- `app/director.py projects/<p> [--copy-assets] [--opening X]` → plan.json, prompts.csv, director/theme.json, director/decisions.md.")
w("- `app/density.py <plan.json>` = the density gate (targets above; real word times from voice/words.json when present).")
w("- `data/vg/make_lexicon.py` → `data/vg/lexicon.json`: spoken word → picture (109 objects, 30 people, 29 places); reuses any image that")
w("  already exists in projects/*/assets (0 credits). Add rows when the director prints 'words with no picture'.")
w("- Same script → same plan (deterministic). Scene split = the old builders' split, so a voice made before is reused (0 credits).")
w("- Test on video #1 (`projects/why-jesus-prayed-director`): planfile 0 errors · density PASS (3.5 cutouts on screen, 21.6 new/min,")
w("  27.3 new/min first 3 min, 0 empty sentences) · layout 0 errors. Old hand-made plan of the same video: 1.24 on screen, 7.8 new/min.")
w("")
(ROOT / "docs" / "VISUAL_GRAMMAR.md").write_text("\n".join(L), encoding="utf-8")
print("lines", len(L))
