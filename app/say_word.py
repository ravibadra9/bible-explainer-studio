"""Make a short pronunciation clip of a Hebrew/Greek word for a `morph` (signature device 8, 2026-12-04). PAID (ai33pro TTS).

Without --yes it only prints the cost and stops. With --yes it makes the clip through the never-pay-twice cache and
saves it to <project>/audio/say-<name>.mp3; put `"say": "audio/say-<name>.mp3"` on the morph in plan.json.
Tip: write the word the way it sounds (transliteration, e.g. "kheh-sed"), with a full stop after it for a clean ending.
usage: python app/say_word.py <project_dir> <name> "<text to speak>" [--voice <voice_id>] [--speed 0.85] [--yes]"""
import argparse, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ai33 import Ai33  # noqa: E402
from paidcache import PaidCache  # noqa: E402
from voice import CREDITS_PER_CHAR  # noqa: E402
from cli_common import CACHE, get_key, load_settings  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project"); ap.add_argument("name"); ap.add_argument("text")
    ap.add_argument("--voice", default=None); ap.add_argument("--speed", type=float, default=0.85)
    ap.add_argument("--yes", action="store_true", help="really pay and make the clip")
    a = ap.parse_args()
    st = load_settings()
    voice_id = a.voice or st["narrator"]["voice_id"]
    params = {"text": a.text, "voice_id": voice_id, "model_id": st["model"], "speed": a.speed}
    cache = PaidCache(CACHE)
    out = Path(a.project) / "audio" / f"say-{a.name}.mp3"
    cached = cache.path_for(cache.key("tts", params), ".mp3").exists()
    cost = 0 if cached else int(len(a.text) * CREDITS_PER_CHAR + 0.5)
    print(f"Clip: \"{a.text}\" ({len(a.text)} chars), voice {voice_id}, speed {a.speed}")
    print(f"Cost: {cost} credits" + (" (already made once, free)" if cached else ""))
    if not a.yes:
        print("Nothing made. Run again with --yes to make it.")
        return
    key = get_key()
    if not key and not cached:
        sys.exit("No API key yet. Paste it in the studio's Settings first.")
    api = Ai33(key)
    f, _ = cache.run(api, "tts", params, lambda: api.submit_tts(a.text, voice_id, st["model"], a.speed, None), label=f"say {a.name}")
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(f, out)
    print(f"Saved: {out}  ->  on the morph: \"say\": \"audio/say-{a.name}.mp3\"")


if __name__ == "__main__":
    main()
