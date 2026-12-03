import json, os, sys
rows = []
for v in sys.argv[1:]:
    p = os.path.join(v, "summary.json")
    if not os.path.exists(p): continue
    S = json.load(open(p)); a = S["audio"]; c = S["camera"]
    g = lambda d, k="median": (d or {}).get(k)
    rows.append([v, S["minutes"], S["cuts"]["per_min"], g(S["shot_s"]), S["cuts"]["kinds"], S["cuts"].get("pct_nonhard_with_motion_blur"),
                 c["pct_shots_still"], g(c["zoom_push_in"]), S["pops"]["per_min"], g(S["pops"]["entrance_frames"]), S["pops"]["pct_with_motion_blur"],
                 S["rack_focus"]["per_min"], S["text"]["orange_keyword"]["per_min"], S["rhythm"]["new_events_per_min"], g(S["rhythm"]["gap_s"]), S["rhythm"]["pct_gaps_over_3s"],
                 a.get("words_per_min"), g(a.get("text_minus_word_start_s")), (a.get("cut_sync") or {}).get("median_lag_frames"), g(a.get("pause_vs_speech_db")), a.get("cuts_within_0_3s_of_sentence_end_pct")])
hdr = ["vid", "min", "cuts/min", "shot_med_s", "cut kinds", "blur%trans", "still%", "pushZ", "pops/min", "popF", "pop blur%", "focus/min", "orange/min", "new/min", "gap_med", "gaps>3s%", "wpm", "text-word s", "cut-sound f", "pause dB", "cut@sent%"]
for r in rows:
    print(" | ".join(f"{h}={x}" for h, x in zip(hdr, r)))
