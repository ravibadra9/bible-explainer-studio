"""Shared sound library, made once and reused by every project (through the never-pay-twice cache).
SFX: ElevenLabs sound effects via ai33pro (60 credits per second).  Music: Suno instrumental beds via ai33pro
(one request gives two tracks).  Files: library/sfx/<id>.mp3, library/music/<mood>-01.mp3, -02.mp3"""
import json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "library"

# id: (prompt, seconds, gain under the voice in dB, pre_roll = ends on its time instead of starting there)
SFX = {
    "whoosh_soft": ("soft quick air whoosh for a scene transition, clean, subtle, no music", 0.8, -15, True),
    "swoosh_up": ("quick soft upward swoosh as an object rises into view, clean, no music", 0.7, -15, False),
    "pop": ("soft clean pop for text appearing on screen, short, satisfying, no music", 0.5, -14, False),
    "thud": ("deep soft cinematic impact thud, short, no music", 1.0, -10, False),
    "boom_low": ("low cinematic boom hit with a short tail, no music", 2.0, -9, False),
    "riser": ("short cinematic riser swelling up, ending abruptly, no music", 1.5, -13, True),
    "paper_snap": ("paper card flick and snap, short, crisp, no music", 0.6, -14, False),
    "typing": ("light old typewriter typing, a few soft keys, no music", 1.5, -20, False),
    "page_turn": ("old book page turning, soft, no music", 1.0, -16, False),
    "sparkle": ("gentle magical shimmer sparkle, soft, no music", 1.2, -18, False),
    "heartbeat": ("two slow deep heartbeats, cinematic, no music", 1.5, -12, False),
    # catchy pack (2026-12-03)
    "ding": ("bright cartoon ding, clean bell, short, satisfying, for a fact appearing, no music", 0.8, -14, False),
    "boing": ("short playful cartoon boing spring, light, no music", 0.7, -14, False),
    "whip": ("fast sharp whip swish for a quick transition, cartoon style, no music", 0.5, -14, False),
    "click": ("crisp camera shutter click, short, no music", 0.5, -14, False),
    "glass": ("small bright glass clink ting, short, no music", 0.6, -14, False),
    "coin": ("cartoon coin collect sparkle sound, short, no music", 0.6, -14, False),
    "stamp": ("heavy rubber stamp slam on paper, short punchy, no music", 0.6, -12, False),
    "magic": ("short magical shimmer whoosh with chimes, appearing, no music", 1.2, -16, False),
    "tick": ("clock ticking fast, four ticks, crisp, no music", 1.0, -16, False),
    "hit": ("punchy cinematic hit with a short bass tail, trailer style, no music", 1.0, -10, False),
    # story sounds added for "Who Was Jesus" (2026-12-03)
    "hammer_clang": ("single heavy iron hammer strike driving a nail into wood, sharp metallic clang, no music", 0.8, -10, False),
    "crowd_shout": ("angry ancient crowd shouting and jeering together, short burst, no music", 2.0, -12, False),
    "stone_roll": ("heavy round stone rolling and grinding across rock, deep rumble, no music", 2.0, -10, False),
    "thunder": ("distant low rolling thunder rumble, dark and heavy, no music", 2.5, -10, False),
    "choir_swell": ("short heavenly choir aah swell with soft bright shimmer, uplifting, no drums", 2.0, -14, False),
    "wind_gust": ("lonely dry wind gust over a bare hill, soft, no music", 2.0, -16, False),
    "crickets_night": ("quiet night ambience with soft crickets, calm, no music", 2.0, -18, False),
    "flame_whoosh": ("torch flame igniting with a short fiery whoosh, no music", 0.8, -14, False),
    "sword_ring": ("metal sword drawn from a sheath with a bright ring, short, no music", 0.8, -12, False),
    # audio logo (2026-12-04): opens every chapter — the channel's sound signature
    "shofar": ("single ancient ram's horn shofar blast, one long clear call rising slightly at the end, reverent, "
               "solo, natural room echo, no music, no drums", 3.0, -10, False),
}
SFX_CREDITS_PER_S = 60

MOODS = {
    "mystery": "Slow mysterious cinematic ambient underscore, soft piano and warm pads, documentary narration bed, gentle and steady, no drums, no vocals",
    "tension": "Tense cinematic documentary underscore, low pulsing strings, subtle soft percussion, steady, no vocals",
    "reverent": "Reverent peaceful ambient pad with soft choir textures and warm strings, worshipful, slow, no drums, no vocals",
    "somber": "Somber emotional underscore with cello and low piano, slow and sad, documentary, no vocals",
    "hopeful": "Hopeful warm cinematic underscore, soft piano and strings with gentle bells, uplifting, no vocals",
    "epic": "Epic building cinematic orchestral underscore, steady drums, strings and brass, documentary climax, no vocals",
    "warm": "Warm gentle storytelling underscore with soft acoustic guitar and piano, calm and friendly, no vocals",
}
MUSIC_CREDITS = 3600  # per request (seen in the ai33pro docs); gives two tracks
WORLD_MOOD = {"EDEN": "warm", "EXILE": "somber", "PAPER": "mystery", "DESERT": "tension", "CURSE": "somber",
              "COSMOS": "mystery", "GLORY": "hopeful"}


def sfx_path(sid):
    return LIB / "sfx" / f"{sid}.mp3"


def music_paths(mood):
    return sorted((LIB / "music").glob(f"{mood}-*.mp3"))


def moods_needed(plan):
    m = {seg.get("mood") for seg in plan.get("music_segments", []) if seg.get("mood")}
    if not m:
        m = {WORLD_MOOD.get(s.get("world"), "mystery") for s in plan["scenes"]}
    return sorted(x for x in m if x in MOODS)


def sfx_needed(timeline):
    used = {x["id"] for s in timeline["scenes"] for x in s.get("sfx", [])}
    return sorted(u for u in used if u in SFX)


def estimate(plan, timeline):
    s_todo = [s for s in sfx_needed(timeline) if not sfx_path(s).exists()]
    m_todo = [m for m in moods_needed(plan) if not music_paths(m)]
    cs = sum(max(60, int(SFX[s][1] * SFX_CREDITS_PER_S + 0.999)) for s in s_todo)
    return {"sfx_to_make": s_todo, "music_to_make": m_todo, "credits": cs + MUSIC_CREDITS * len(m_todo)}


AUDIO_EXT = {".mp3", ".wav", ".ogg", ".m4a", ".flac", ".aac"}


def sfx_ids_in(timeline_or_plan):
    return sorted({x["id"] for s in timeline_or_plan["scenes"] for x in s.get("sfx", []) if not x.get("file")})


def import_user_sfx(folder: Path, wanted=None):
    """Copy the user's own sound files into the library when the file name matches an SFX id
    ('Hammer Clang.wav' -> hammer_clang). Files already in the library are kept (no re-making, no paying).
    Returns the list of ids taken from the folder."""
    import re, subprocess
    if not folder or not Path(folder).is_dir():
        return []
    (LIB / "sfx").mkdir(parents=True, exist_ok=True)
    taken = []
    for p in Path(folder).rglob("*"):
        if not p.is_file() or p.suffix.lower() not in AUDIO_EXT:
            continue
        sid = re.sub(r"[^a-z0-9]+", "_", p.stem.lower()).strip("_")
        if (wanted is not None and sid not in wanted) or sfx_path(sid).exists():
            continue
        if p.suffix.lower() == ".mp3":
            shutil.copy2(p, sfx_path(sid))
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-b:a", "192k", str(sfx_path(sid))], check=True,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        taken.append(sid)
    return taken


def make_library(api, cache, plan, timeline, progress=None, workers=4):
    """Make the missing SFX and music beds. SFX are sent in parallel (up to `workers`), music runs beside them."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    (LIB / "sfx").mkdir(parents=True, exist_ok=True)
    (LIB / "music").mkdir(parents=True, exist_ok=True)
    todo_s = [s for s in sfx_needed(timeline) if not sfx_path(s).exists()]
    todo_m = [m for m in moods_needed(plan) if not music_paths(m)]
    n = len(todo_s) + len(todo_m)
    k = 0

    def one_sfx(sid):
        prompt, secs = SFX[sid][0], SFX[sid][1]
        f, _ = cache.run(api, "sfx", {"text": prompt, "seconds": secs}, lambda p=prompt, s=secs: api.submit_sfx(p, s),
                         label=f"sfx {sid}")
        shutil.copy(f, sfx_path(sid))
        return f"sound effect ready: {sid}"

    def one_music(mood):
        params = {"text": MOODS[mood], "instrumental": True}
        f, task = cache.run(api, "music", params, lambda d=MOODS[mood]: api.submit_music(d, True), label=f"music {mood}")
        shutil.copy(f, LIB / "music" / f"{mood}-01.mp3")
        urls = ((task or {}).get("metadata") or {}).get("all_audio_urls") or []
        if len(urls) > 1:  # the second track comes free with the same request
            try:
                api.download(urls[1], LIB / "music" / f"{mood}-02.mp3")
            except Exception:
                pass
        return f"music ready: {mood}"

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        futs = [ex.submit(one_sfx, s) for s in todo_s] + [ex.submit(one_music, m) for m in todo_m]
        for f in as_completed(futs):
            msg = f.result()
            k += 1
            if progress:
                progress(k, n, msg)
    if progress:
        progress(n, n, "sound library ready")
