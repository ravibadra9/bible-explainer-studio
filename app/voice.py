"""Voice step: plan -> voice chunks (ai33pro, through the never-pay-twice cache) -> local pause tightening ->
local word alignment (faster-whisper, free) -> one voice track with exact per-scene word times.

Writes  <project>/voice/voice.wav   and   <project>/voice/words.json  =
  {"scenes": {sid: [[word, start, end], ...] (seconds from the scene start)},
   "scene_start": {sid: s}, "scene_len": {sid: s}, "total": s}
Word lists use the same tokenizer as resolve.py, so word anchors in the plan resolve to the right word."""
import difflib, hashlib, json, re, sys, wave
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_tools as vt  # noqa: E402
from resolve import words_of  # noqa: E402

CREDITS_PER_CHAR = 1.12   # measured 2026-12-03: 390 credits / 349 chars without ai33's transcript
MAX_CHARS = 1200          # chunk size: small enough that one edit re-makes little, big enough for natural flow
SR = vt.SR


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def voice_for(speaker, plan, st):
    role = plan.get("cast", {}).get(speaker, {}).get("role", "narrator")
    if role == "verse" and st.get("verse_separate"):
        return st["verse"]
    if role == "character":
        cv = st.get("character_voices", {}).get(speaker)
        if cv:
            return cv
    return st["narrator"]


def make_chunks(plan, st):
    """Consecutive scenes with the same voice and chapter, up to MAX_CHARS."""
    chunks, cur = [], None
    for s in plan["scenes"]:
        v = voice_for(s["speaker"], plan, st)["voice_id"]
        key = (v, s.get("chapter"))
        text = s["text"].strip()
        if cur and cur["key"] == key and len(cur["text"]) + len(text) + 1 <= MAX_CHARS:
            cur["scenes"].append(s["id"])
            cur["text"] += " " + text
        else:
            cur = {"key": key, "voice_id": v, "scenes": [s["id"]], "text": text}
            chunks.append(cur)
    return chunks


def chunk_params(ch, st, dict_id):
    return {"text": ch["text"], "voice_id": ch["voice_id"], "model_id": st["model"], "speed": st["speed"],
            "dict": dict_id}


def dictionary_id(api, plan, cache_dir: Path):
    rules = plan.get("pronunciations") or []
    if not rules:
        return None
    h = hashlib.sha1(json.dumps(rules, sort_keys=True).encode()).hexdigest()[:12]
    f = cache_dir / "dicts.json"
    known = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if h not in known:
        known[h] = api.make_dictionary(f"studio-{h}", rules)  # free
        f.write_text(json.dumps(known, indent=1), encoding="utf-8")
    return known[h]


def estimate(project: Path, st, cache):
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    chunks = make_chunks(plan, st)
    dict_known = None
    if plan.get("pronunciations"):
        f = cache.root / "dicts.json"
        h = hashlib.sha1(json.dumps(plan["pronunciations"], sort_keys=True).encode()).hexdigest()[:12]
        dict_known = (json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}).get(h, "pending")
    todo = [c for c in chunks if not cache.cached("tts", chunk_params(c, st, dict_known), ".mp3")]
    chars = sum(len(c["text"]) for c in todo)
    return {"chunks": len(chunks), "to_make": len(todo), "chars": chars,
            "credits": int(chars * CREDITS_PER_CHAR + 0.5), "total_chars": sum(len(c["text"]) for c in chunks)}


_model = None


def whisper_words(wav_path):
    global _model
    from faster_whisper import WhisperModel
    if _model is None:
        _model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = _model.transcribe(str(wav_path), word_timestamps=True, vad_filter=False)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in (s.words or []) if w.word.strip()]


def align(script_words, heard):
    """Give every script word a (start, end) from the transcriber's words; fill gaps by interpolation."""
    a = [norm(w) for w in script_words]
    b = [norm(w) for w, _, _ in heard]
    times = [None] * len(a)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (heard[blk.b + k][1], heard[blk.b + k][2])
    # interpolate unmatched words between known neighbours
    known = [i for i, t in enumerate(times) if t]
    if not known:
        total = heard[-1][2] if heard else len(a) * 0.33
        return [(i * total / len(a), (i + 1) * total / len(a)) for i in range(len(a))], 0.0
    for i in range(len(a)):
        if times[i]:
            continue
        lo = max([k for k in known if k < i], default=None)
        hi = min([k for k in known if k > i], default=None)
        t0 = times[lo][1] if lo is not None else max(0.0, times[hi][0] - 0.3 * (hi - i))
        t1 = times[hi][0] if hi is not None else times[lo][1] + 0.3 * (i - lo)
        n = (hi if hi is not None else i + 1) - (lo if lo is not None else i - 1) - 1
        k = i - (lo if lo is not None else i - 1) - 1
        step = (t1 - t0) / max(1, n)
        times[i] = (t0 + k * step, t0 + (k + 1) * step)
    return times, len(known) / len(a)


def read_wav(p):
    with wave.open(str(p)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def prefetch(project: Path, st, api, cache, workers=4, progress=None):
    """Send all voice chunks at the same time (up to `workers`), so make_voice() then finds them in the cache.
    Same inputs -> same cache keys as make_voice(), so nothing is paid twice. Returns the number of chunks."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    dict_id = dictionary_id(api, plan, cache.root)
    chunks = make_chunks(plan, st)

    def one(ch):
        import time
        p = chunk_params(ch, st, dict_id)
        for attempt in range(40):  # ai33pro allows 10 queued tasks per account: wait and retry when it is full (HTTP 429)
            try:
                return cache.run(api, "tts", p, lambda: api.submit_tts(ch["text"], p["voice_id"], p["model_id"], p["speed"], dict_id),
                                 label=ch["text"][:60])
            except Exception as e:  # noqa: BLE001
                if "HTTP 429" not in str(e) or attempt == 39:
                    raise
                if progress:
                    progress(done, len(chunks), "ai33pro queue is full, waiting 20 s")
                time.sleep(20)
    done = 0
    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        futs = [ex.submit(one, ch) for ch in chunks]
        for f in as_completed(futs):
            f.result()  # re-raise the first error
            done += 1
            if progress:
                progress(done, len(chunks), f"voice part {done} of {len(chunks)} ready")
    return len(chunks)


def make_voice(project: Path, st, api, cache, progress=None):
    plan = json.loads((project / "plan.json").read_text(encoding="utf-8"))
    scenes = {s["id"]: s for s in plan["scenes"]}
    vdir = project / "voice"
    (vdir / "chunks").mkdir(parents=True, exist_ok=True)
    dict_id = dictionary_id(api, plan, cache.root)
    chunks = make_chunks(plan, st)
    seg_audio, seg_words = {}, {}
    match_rates = []
    for i, ch in enumerate(chunks):
        if progress:
            progress(i, len(chunks), f"voice part {i + 1} of {len(chunks)}")
        params = chunk_params(ch, st, dict_id)
        mp3, _ = cache.run(api, "tts", params,
                           lambda ch=ch, p=params: api.submit_tts(ch["text"], p["voice_id"], p["model_id"], p["speed"], dict_id),
                           label=ch["text"][:60])
        key = mp3.stem
        tight = vdir / "chunks" / f"{key}-p{st.get('pause_target', 0.26)}.wav"
        if not tight.exists():
            vt.tighten_pauses(mp3, tight, target_median=st.get("pause_target", 0.26), keep_short=st.get("pause_keep_short", 0.15))
        wj = tight.with_suffix(".words.json")
        if wj.exists():
            heard = [tuple(x) for x in json.loads(wj.read_text(encoding="utf-8"))]
        else:
            heard = whisper_words(tight)
            wj.write_text(json.dumps(heard), encoding="utf-8")
        x = read_wav(tight)
        # script words per scene, in order
        per_scene = [(sid, words_of(scenes[sid]["text"])) for sid in ch["scenes"]]
        flat = [w for _, ws in per_scene for w in ws]
        times, rate = align(flat, heard)
        match_rates.append(rate)
        # cut points: halfway between one scene's last word and the next scene's first word
        bounds, k = [], 0
        for sid, ws in per_scene:
            bounds.append((k, k + len(ws)))
            k += len(ws)
        cuts = [0.0]
        for j in range(len(bounds) - 1):
            end_prev = times[bounds[j][1] - 1][1]
            start_next = times[bounds[j + 1][0]][0]
            cuts.append((end_prev + start_next) / 2)
        cuts.append(len(x) / SR)
        for j, (sid, ws) in enumerate(per_scene):
            a, b = cuts[j], cuts[j + 1]
            seg_audio[sid] = x[int(a * SR):int(b * SR)]
            seg_words[sid] = [[w, round(times[bounds[j][0] + n][0] - a, 3), round(times[bounds[j][0] + n][1] - a, 3)]
                              for n, w in enumerate(ws)]
    # the references start speaking on frame 1: trim lead-in silence of the first scene to 0.05 s
    first = plan["scenes"][0]["id"]
    if seg_words.get(first):
        lead = seg_words[first][0][1] - 0.05
        if lead > 0:
            seg_audio[first] = seg_audio[first][int(lead * SR):]
            seg_words[first] = [[w, round(a - lead, 3), round(b - lead, 3)] for w, a, b in seg_words[first]]
    # assemble in plan order, adding the plan's held pauses
    out, starts, lens, t = [], {}, {}, 0.0
    for s in plan["scenes"]:
        sid = s["id"]
        seg = seg_audio[sid]
        pad = np.zeros(int(float(s.get("pause_after", 0)) * SR), np.float32)
        starts[sid] = round(t, 3)
        out += [seg, pad]
        L = (len(seg) + len(pad)) / SR
        lens[sid] = round(L, 3)
        t += L
    y = np.concatenate(out) if out else np.zeros(1, np.float32)
    vt.write_wav(vdir / "voice.wav", y)
    info = {"scenes": seg_words, "scene_start": starts, "scene_len": lens, "total": round(t, 3),
            "voice": st["narrator"]["name"], "speed": st["speed"], "model": st["model"],
            "word_match": round(float(np.mean(match_rates)), 3) if match_rates else None}
    (vdir / "words.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    if progress:
        progress(len(chunks), len(chunks), "voice done")
    return info
