"""Ref 10 device test plan (J1 shelf, J2 build, J7 dissolve ladder, J9 tilt, J10 bg swaps, J25 flip, J26 shape, J30 echo,
J19 subscribe, J18/J20 quiet, J23 hold_scenes, J24 split swaps). Free: stills only."""
import json
A = lambda i, k, c=True: {"id": i, "kind": k, "cutout": c, "prompt": "test", "batch": 1, "real_height": 1.0}
assets = [A(x, "bg", False) for x in ["bg-egypt-temple-01", "bg-sinai-camp-01", "bg-heaven-sky-01", "bg-mount-carmel-01",
          "bg-nile-island-01", "bg-jerusalem-street-01"]] + [A(x, "pr") for x in ["pr-heart-01", "pr-old-scroll-01", "pr-scales-01",
          "pr-god-crown-symbol-01", "pr-ink-bottle-01", "pr-owner-seal-01"]] + [A("ch-presenter-explain-01", "ch"), A("ch-israelites-crowd-01", "ch")]
icons = ["pr-heart-01", "pr-old-scroll-01", "pr-scales-01", "pr-god-crown-symbol-01", "pr-ink-bottle-01", "pr-owner-seal-01"]
names = ["Law", "History", "Poetry", "Prophets", "Gospels", "Letters"]
sc = []
def S(i, text, layers, tbs, **kw):
    sc.append({"id": i, "speaker": "NARRATOR", "text": text, "chapter": "c01", "world": "PAPER", "shot": "medium",
               "camera": kw.pop("camera", {"move": "push_in", "amount": 1.05}), "layers": layers, "text_blocks": tbs, **kw})
S("s01", "This is the entire Bible drawn and explained in one single video for everyone.",
  [{"asset": "bg-builtin-grid", "role": "bg"}],
  [{"style": "stack", "text": "THIS IS THE ENTIRE BIBLE", "build": True, "at_word": "This", "y": 0.2, "anim": "pop"},
   {"style": "shelf", "at_word": "drawn", "y": 0.66, "items": [{"label": n, "asset": a, "at_word": "drawn"} for n, a in zip(names, icons)]}])
S("s02", "Six months of work, sixty six books, one thousand chapters, thirty one thousand verses.",
  [{"asset": "bg-heaven-sky-01", "role": "bg"}],
  [{"style": "number", "text": "6 MONTHS", "at_word": "Six", "y": 0.5, "anim": "pop"},
   {"style": "number", "text": "66 BOOKS", "at_word": "sixty", "y": 0.5, "swap": "dissolve"},
   {"style": "number", "text": "1,189 CHAPTERS", "at_word": "thousand", "y": 0.5, "swap": "dissolve"},
   {"style": "number", "text": "31,102 VERSES", "at_word": "verses", "y": 0.5, "swap": "dissolve"}])
S("s03", "The Old Testament shows the temple, the camp and the mountain, and then the card turns over.",
  [{"asset": "bg-builtin-grid", "role": "bg"},
   {"asset": "bg-egypt-temple-01", "role": "hero", "x": 0.32, "feet_y": 0.78, "height": 0.42, "style": "photo", "tilt3d": [22, 6],
    "enter": {"type": "rise", "at_word": "Old"}, "poses": [{"asset": "bg-sinai-camp-01", "at_word": "camp"}, {"asset": "bg-mount-carmel-01", "at_word": "mountain"}]},
   {"asset": "bg-nile-island-01", "role": "mid", "x": 0.72, "feet_y": 0.8, "height": 0.42, "style": "photo", "tilt3d": [-22, 6],
    "enter": {"type": "slide_r", "at_word": "temple"}, "flip_to": {"asset": "bg-jerusalem-street-01", "at_word": "turns"}}],
  [{"style": "label", "text": "OLD TESTAMENT", "at_word": "Old", "x": 0.3, "y": 0.2}])
S("s04", "Penta means five, five books, and the heart keeps shaking with it.",
  [{"asset": "bg-heaven-sky-01", "role": "bg"},
   {"asset": "pr-heart-01", "role": "hero", "x": 0.78, "feet_y": 0.75, "height": 0.4, "motion": "shake", "echo": True, "enter": {"type": "pop", "at_word": "heart"}}],
  [{"style": "shape", "number": 5, "text": "Penta", "at_word": "Penta", "x": 0.33, "y": 0.5}])
S("s05", "Is that going to be you? Subscribe so you never miss a book.",
  [{"asset": "bg-jerusalem-street-01", "role": "bg"}],
  [{"style": "quiet", "text": "Is that going to be you?", "at_word": "Is", "y": 0.3},
   {"style": "subscribe", "text": "A new book every week", "at_word": "Subscribe"}],
  focus={"at_word": "Is", "bg_blur": 8, "bg_grey": 0.3})
S("s06", "Genesis has three big themes: God himself, his people, his land.",
  [{"asset": "bg-builtin-clouds", "role": "bg"} if False else {"asset": "bg-heaven-sky-01", "role": "bg"}],
  [{"style": "quiet", "text": "Genesis", "tone": "dark", "size": "big", "at_word": "Genesis", "y": 0.2},
   {"style": "tiles", "at_word": "three", "y": 0.55, "hold_scenes": 2,
    "items": [{"label": "God himself", "asset": "pr-god-crown-symbol-01", "at_word": "God"}, {"label": "His people", "asset": "pr-scales-01", "at_word": "people"},
              {"label": "His land", "asset": "pr-old-scroll-01", "at_word": "land"}]}])
S("s07", "Noah and the flood.", [{"asset": "bg-nile-island-01", "role": "bg"}], [], focus={"at_word": 0, "bg_blur": 3, "bg_grey": 0.7}, camera={"move": "drift"})
S("s08", "Abraham in the camp.", [{"asset": "bg-sinai-camp-01", "role": "bg"}], [], focus={"at_word": 0, "bg_blur": 3, "bg_grey": 0.7}, camera={"move": "drift"})
S("s09", "His people on the left and his land on the right, swapping again and again.",
  [{"asset": "bg-egypt-temple-01", "role": "bg", "clip": [0, 0.5], "poses": [{"asset": "bg-jerusalem-street-01", "at_word": "land"}, {"asset": "bg-sinai-camp-01", "at_word": "again"}]},
   {"asset": "bg-mount-carmel-01", "role": "bg", "clip": [0.5, 1], "poses": [{"asset": "bg-nile-island-01", "at_word": "land"}, {"asset": "bg-heaven-sky-01", "at_word": "again"}]}],
  [{"style": "label", "text": "HIS PEOPLE", "at_word": "people", "x": 0.25, "y": 0.85}, {"style": "label", "text": "HIS LAND", "at_word": "land", "x": 0.75, "y": 0.85}],
  camera={"move": "drift"})
plan = {"version": 1, "meta": {"title": "Ref 10 device test", "format": "explainer", "duration_target_min": 1, "fps": 30,
        "resolution": [1920, 1080], "language": "en", "translation": "WEB", "opening": "number_hook"},
        "cast": {"NARRATOR": {"role": "narrator", "asset": "ch-presenter-explain-01"}}, "chapters": [{"id": "c01", "title": "Test", "number": 1, "first_scene": "s01"}],
        "music_segments": [], "assets": assets, "scenes": sc, "qc": {"warnings": []}}
json.dump(plan, open("plan.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(sc), "scenes")
