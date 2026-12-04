"""Mix (free, local): voice + music beds per segment + sound effects -> build/voice/mix.wav.
Levels come from app_settings.json (user choices, 2026-12-03): music `music_under_db` (14) under the voice, ducking
another `duck_db` (8) while the voice speaks (fast down, held through short pauses); 2 s crossfades between segments;
a held [[PAUSE]] dips the music 12 dB; SFX at SFX_LEVEL dB vs the voice (silence trimmed, pitch variants rotated);
final loudness `mix_lufs` (−16 LUFS), peaks `mix_peak` (−1.5 dBTP)."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_tools as vt  # noqa: E402
import sound  # noqa: E402

SR = vt.SR
# how loud each sound sits against the voice's speech level (0 = as loud as the voice)
SFX_LEVEL = {"pop": -3, "thud": 0, "boom_low": 0, "whoosh_soft": -4, "swoosh_up": -4, "riser": -6,
             "paper_snap": -3, "typing": -8, "page_turn": -5, "sparkle": -6, "heartbeat": -3,
             "ding": -4, "boing": -5, "whip": -4, "click": -5, "glass": -5, "coin": -5, "stamp": -1, "magic": -5, "tick": -7, "hit": 0,
             "shofar": -2, "say": 2, "hammer_clang": 0, "crowd_shout": -3, "stone_roll": -2, "thunder": -2, "choir_swell": -5,
             "wind_gust": -8, "crickets_night": -10, "flame_whoosh": -5, "sword_ring": -4}


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def env_follow(x, win=0.05):
    h = int(win * SR)
    n = len(x) // h
    if not n:
        return np.zeros(len(x))
    e = np.repeat(np.sqrt(np.mean(x[: n * h].reshape(n, h) ** 2, axis=1) + 1e-12), h)
    return np.concatenate([e, np.full(len(x) - len(e), e[-1])])  # same length as x


def smooth(v, sec):
    k = max(1, int(sec * SR))
    c = np.cumsum(np.insert(v, 0, 0))
    out = (c[k:] - c[:-k]) / k
    return np.concatenate([out, np.full(len(v) - len(out), out[-1] if len(out) else 1.0)])


def music_track(paths, length):
    """Loop the mood's tracks (alternating) with 2 s crossfades until `length` samples."""
    srcs = [vt.decode(p) for p in paths]
    fade = int(2 * SR)
    out = np.zeros(0, np.float32)
    i = 0
    while len(out) < length:
        x = srcs[i % len(srcs)]
        if len(out) >= fade and len(x) > fade:
            r = np.linspace(0, 1, fade, dtype=np.float32)
            out[-fade:] = out[-fade:] * (1 - r) + x[:fade] * r
            out = np.concatenate([out, x[fade:]])
        else:
            out = np.concatenate([out, x])
        i += 1
    return out[:length]


def run(project: Path, st: dict, progress=None):
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    tl = json.loads((project / "build" / "timeline.json").read_text(encoding="utf-8"))
    fps = tl["fps"]
    voice = vt.decode(project / "voice" / "voice.wav")
    N = len(voice)
    vlevel = db(voice[env_follow(voice) > 10 ** (-40 / 20)]) if N else -20
    # ---- music segments (scene ranges -> sample ranges) ----
    start_of = {s["id"]: s["from"] / fps for s in tl["scenes"]}
    end_of = {s["id"]: (s["from"] + s["dur"]) / fps for s in tl["scenes"]}
    segs = plan.get("music_segments") or []
    if not segs:  # one segment per run of the same world mood
        cur = None
        for s in plan["scenes"]:
            m = sound.WORLD_MOOD.get(s.get("world"), "mystery")
            if cur and cur["mood"] == m:
                cur["last_scene"] = s["id"]
            else:
                cur = {"first_scene": s["id"], "last_scene": s["id"], "mood": m}
                segs.append(cur)
    music = np.zeros(N, np.float32)
    fade = int(2 * SR)
    for g in segs:
        paths = sound.music_paths(g.get("mood", "mystery"))
        if not paths:
            continue
        a = int(start_of.get(g["first_scene"], 0) * SR)
        b = min(N, int(end_of.get(g["last_scene"], N / SR) * SR) + fade)
        if b <= a:
            continue
        m = music_track(paths, b - a)
        m = m / (np.sqrt(np.mean(m ** 2)) + 1e-9) * 10 ** ((vlevel - st.get("music_under_db", 14.0) + float(g.get("gain_db", -21) + 21)) / 20)
        ramp = np.ones(b - a, np.float32)
        f = min(fade, (b - a) // 2)
        ramp[:f] = np.linspace(0, 1, f)
        ramp[-f:] = np.minimum(ramp[-f:], np.linspace(1, 0, f))
        music[a:b] += m * ramp
    # ---- ducking: -3 dB while speaking, -12 dB on held pauses ----
    speaking = (env_follow(voice) > 10 ** ((vlevel - 18) / 20)).astype(np.float32)
    # ducking (user, 2026-12-03): music drops duck_db while the voice speaks, fast down (0.12 s), slow back up (0.5 s)
    sp = smooth(speaking, 0.12)
    hold = np.zeros_like(sp)
    k = int(0.5 * SR)
    if len(sp):
        c = np.cumsum(np.insert(speaking, 0, 0))
        idx = np.arange(len(speaking))
        lo = np.maximum(0, idx - k)
        hold = ((c[idx + 1] - c[lo]) > 0).astype(np.float32)  # spoken within the last 0.5 s -> stay ducked
    duck = 10 ** (-st.get("duck_db", 8.0) * smooth(np.maximum(sp, hold), 0.12) / 20)
    for s in plan["scenes"]:
        if float(s.get("pause_after", 0)) > 0 and s["id"] in end_of:
            p = int((end_of[s["id"]] - float(s["pause_after"])) * SR)
            q = min(N, p + int(1.5 * SR))
            if 0 <= p < q:
                duck[p:q] *= 10 ** (-12 / 20)
    music *= duck
    # ---- sound effects ----
    fx = np.zeros(N, np.float32)
    cache, rr = {}, {}
    placed = 0
    for s in tl["scenes"]:
        for x in s.get("sfx", []):
            sid = x["id"]
            if x.get("file"):  # a project clip (e.g. a Hebrew/Greek pronunciation for a morph): played as it is
                vp = Path(x["file"])
                if not vp.exists():
                    continue
            else:
                if not sound.sfx_path(sid).exists():  # known ids, or the user's own file with that name
                    continue
                # round-robin variants (pitch 0.88 / 1.0 / 1.14) so the same sound never repeats back to back
                vars_ = sorted((sound.LIB / "sfx" / "variants").glob(f"{sid}_v*.wav")) or [sound.sfx_path(sid)]
                rr[sid] = rr.get(sid, -1) + 1
                vp = vars_[rr[sid] % len(vars_)]
            if vp not in cache:
                y = vt.decode(vp)
                on = np.argmax(np.abs(y) > 0.05 * np.max(np.abs(y)))  # trim silence before the hit, so it lands on time
                y = y[max(0, on - int(0.005 * vt.SR)):]
                # loudness by the loud part (RMS of the top 300 ms), not by the peak
                k = max(1, int(0.3 * vt.SR))
                e = np.convolve(y ** 2, np.ones(k) / k, mode="same")
                cache[vp] = y / (np.sqrt(np.max(e)) + 1e-9)
            y = cache[vp]
            # level relative to the voice (dB): SFX_LEVEL below, plus the settings' sfx_boost
            gain = 10 ** ((vlevel + SFX_LEVEL.get(sid, -6) + st.get("sfx_boost_db", 0) + x.get("gain_db", 0)) / 20)
            t = (s["from"] + x["frame"]) / fps
            a = int(t * SR) - (len(y) if (x.get("pre_roll", sound.SFX[sid][3] if sid in sound.SFX else False)) else 0)
            a0, b0 = max(0, a), min(N, a + len(y))
            if b0 > a0:
                fx[a0:b0] += y[a0 - a:b0 - a] * gain
                placed += 1
    mixf = voice + music + fx
    out_dir = project / "build" / "voice"
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = out_dir / "premix.wav"
    vt.write_wav(raw, mixf / max(1.0, float(np.max(np.abs(mixf)))))
    # ---- loudness to the reference level (two-pass loudnorm) ----
    I, TP, LRA = st.get("mix_lufs", -22.0), st.get("mix_peak", -3.0), max(5.0, st.get("mix_lra", 3.0) + 4)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af",
                        f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    af = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), "-ac", "2",
                    str(out_dir / "mix.wav")], check=True)
    raw.unlink(missing_ok=True)
    return {"seconds": round(N / SR, 1), "sfx_placed": placed, "music_segments": len(segs)}
