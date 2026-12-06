"""Render a project to MP4 in sections, so a crash only loses the section in progress.

- The timeline is split into sections (default 30 s). Each section renders silent to out/parts/part_NNN.mp4.
- A section that already finished for the same timeline is skipped (resume). Changing the plan, voice or quality
  changes the timeline hash and starts fresh.
- Sections are shared out to workers that run at the same time: a GPU worker (Chrome draws with the graphics card,
  --gl=angle) and a CPU worker (--gl=swangle). The faster worker simply takes more sections. When the graphics card is
  already full (gpu_busy() says so) the GPU worker draws its next section on the CPU instead. Measured 2026-12-04:
  angle vs swangle frames differ by < 1/255 (encoder noise), angle is ~3.4x faster on a GTX 1660 SUPER.
- If a section fails on the GPU it is tried once more on the CPU (a GPU driver crash does not stop the render).
- The parts are joined without re-encoding, then the mixed audio (build/voice/mix.wav) is added once.
usage: python render.py <project_dir> [1080|720]"""
import hashlib, json, os, queue, re, shutil, subprocess, sys, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine"
SECTION_S = 30
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class Stopped(Exception):
    pass


class TooHot(Exception):
    pass


# GPU heat / load rules (°C, %). The GPU worker draws as much as it can; the CPU worker keeps going all the time.
HOT_SLOW, HOT_REST, COOL_OK, HOT_KILL = 78, 85, 72, 90   # half tabs · rest until COOL_OK · stop the section now
GPU_FULL, VRAM_FULL = 95, 0.90                            # GPU full -> its next section is drawn on the CPU


def default_workers():
    """[(name, gl, concurrency)]: a GPU worker always (Chrome falls back by itself if there is no GPU), plus a CPU
    worker on machines with enough cores and memory."""
    cores = os.cpu_count() or 4
    try:
        import psutil
        ram_gb = psutil.virtual_memory().total / 2 ** 30
    except Exception:
        ram_gb = 8
    w = [("GPU", "angle", max(2, cores // 3), False)]  # cores//2 tabs overloaded a 32-thread / 32 GB PC (Chrome start timeouts)
    if cores >= 8 and ram_gb >= 12:
        w.append(("CPU", "swangle", max(2, cores // 4), False))
    if cores >= 12 and ram_gb >= 16:  # a 2nd GPU worker that only starts a section while the GPU has room
        w.append(("GPU-2", "angle", max(2, cores // 4), True))
    return w


def _kill(p):
    if p and p.poll() is None:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True, creationflags=NOWIN)
        else:
            p.kill()


def run(project: Path, quality=1080, progress=None, section_s=SECTION_S, stats=None, stop: threading.Event | None = None,
        workers=None, gpu_busy=None, monitor=None, x264_preset="veryfast"):
    """progress(fraction, message); stats(dict) with fps / eta / per-worker state; stop = Event to pause (parts kept).
    monitor() -> {"gpu": %, "gpu_temp": °C, "vram_used", "vram_total", "cpu": %, "ram_used", "ram_total"} (app/sysmon.py)
    turns on the heat / load rules above; without it every worker just renders."""
    mon = monitor or (lambda: {})
    tl_path = project / "build" / "timeline.json"
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    fps, total = tl["fps"], tl["durationInFrames"]
    long_side, short_side = (1920, 1080) if int(quality) >= 1080 else (1280, 720)
    w, h = (short_side, long_side) if tl.get("width", 1920) < tl.get("height", 1080) else (long_side, short_side)
    key = hashlib.sha1(tl_path.read_bytes() + f"{w}x{h}|{section_s}".encode()).hexdigest()[:12]
    parts_dir = project / "out" / "parts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    man_p = parts_dir / "manifest.json"
    man = json.loads(man_p.read_text(encoding="utf-8")) if man_p.exists() else {}
    if man.get("key") != key:  # different timeline or quality: old parts are no longer valid
        for p in parts_dir.glob("part_*.mp4"):
            p.unlink()
        man = {"key": key, "done": [], "preset": x264_preset}
    # a half-finished render keeps the encoder setting its parts were made with (old parts = x264 default "medium"),
    # so all parts join cleanly
    preset = man.setdefault("preset", "medium" if man["done"] else x264_preset)
    step = section_s * fps
    sections = [(a, min(total, a + step) - 1) for a in range(0, total, step)]
    todo = queue.Queue()
    for i in range(len(sections)):
        if not (i in man["done"] and (parts_dir / f"part_{i:03d}.mp4").exists()):
            todo.put(i)
    lock = threading.Lock()
    done_frames = sum(b - a + 1 for i, (a, b) in enumerate(sections) if i in man["done"])
    resumed = done_frames
    live = {}          # worker -> {"section", "frame", "of", "gl"}
    procs = {}
    errors = []
    t0 = time.time()
    stop = stop or threading.Event()
    workers = workers or default_workers()

    def report(msg):
        with lock:
            now = done_frames + sum(v["frame"] for v in live.values())
            el = max(0.001, time.time() - t0)
            speed = (now - resumed) / el
            eta = (total - now) / speed if speed > 0.05 else None
            snap = {"done_frames": now, "total": total, "fps_render": round(speed, 1), "eta_s": eta, "elapsed_s": el,
                    "sections_done": len(man["done"]), "sections": len(sections),
                    "workers": {k: dict(v) for k, v in live.items()}}
        if progress:
            progress(now / max(1, total), msg)
        if stats:
            stats(snap)

    def render_section(name, i, gl, conc):
        a, b = sections[i]
        tmp = parts_dir / f"part_{i:03d}.{name}.tmp.mp4"
        cmd = ["npx", "remotion", "render", "src/index.ts", "Explainer", str(tmp.resolve()),
               f"--public-dir={(project / 'build').resolve()}", f"--frames={a}-{b}", f"--width={w}", f"--height={h}",
               f"--gl={gl}", f"--concurrency={conc}", f"--x264-preset={preset}", "--muted", "--log=info"]
        # veryfast (2026-12-05): the CPU (86 %) was the bottleneck, not the GPU (56 %); x264 encoding is CPU work, and
        # veryfast frees much of it for drawing frames, at a slightly bigger file and nearly the same look
        p = subprocess.Popen(cmd, cwd=ENGINE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace", shell=(sys.platform == "win32"), creationflags=NOWIN)
        procs[name] = p
        last, err_lines = [], []
        for line in p.stdout:
            if stop.is_set():
                _kill(p)
                break
            last = (last + [line])[-20:]
            if "error" in line.lower() and not line.lstrip().startswith("at "):
                err_lines = (err_lines + [line])[-4:]  # the stack after an error can be longer than 20 lines
            if gl == "angle" and (mon().get("gpu_temp") or 0) >= HOT_KILL:
                _kill(p)  # far too hot: stop this section now, it goes back in the queue
                p.wait()
                procs.pop(name, None)
                tmp.unlink(missing_ok=True)
                raise TooHot()
            m = re.search(r"Rendered (\d+)/(\d+)", line)
            if m:
                with lock:
                    live[name].update(frame=int(m.group(1)), of=int(m.group(2)))
                report(f"{name}: section {i + 1} of {len(sections)}, frame {m.group(1)}/{m.group(2)}")
        code = p.wait()
        procs.pop(name, None)
        if stop.is_set():
            tmp.unlink(missing_ok=True)
            raise Stopped()
        if code != 0 or not tmp.exists():
            tmp.unlink(missing_ok=True)
            # show the real message, not the React stack ("at performUnitOfWork …") or colour codes
            clean = [re.sub(r"\x1b\[[0-9;]*m", "", x).rstrip() for x in err_lines + last]
            clean = [x for x in clean if x.strip() and not x.lstrip().startswith("at ")]
            err = [x for x in clean if "error" in x.lower()]
            raise RuntimeError("\n".join((err or clean)[-4:]))
        tmp.replace(parts_dir / f"part_{i:03d}.mp4")

    def idle(name, note, secs=3):
        with lock:
            live[name] = {"section": 0, "frame": 0, "of": 0, "gl": "angle", "note": note}
        report(f"{name}: {note}")
        stop.wait(secs)
        with lock:
            live.pop(name, None)

    def gpu_room(d):
        if not d or d.get("gpu") is None:
            return False
        ram_free = (d.get("ram_total") or 0) - (d.get("ram_used") or 0)
        return d["gpu"] < 60 and d.get("cpu", 100) < 80 and ram_free > 6 and (d.get("gpu_temp") or 0) < HOT_SLOW - 3

    def worker(name, gl0, conc, extra=False):
        nonlocal done_frames
        while not stop.is_set() and not errors:
            gl, c, note = gl0, conc, ""
            if gl0 == "angle":
                d = mon()
                t = d.get("gpu_temp") or 0
                if t >= HOT_REST:  # rest the GPU until it cools; the CPU worker keeps rendering
                    while not stop.is_set() and (mon().get("gpu_temp") or 0) > COOL_OK:
                        idle(name, f"cooling down ({mon().get('gpu_temp') or t:.0f}°C)")
                    continue
                if extra and not gpu_room(d):
                    if todo.empty():
                        return
                    idle(name, "waiting (GPU has no spare room)", 5)
                    continue
                if t >= HOT_SLOW:
                    c, note = max(2, conc // 2), f"half speed, GPU hot ({t:.0f}°C)"
                full = (d.get("gpu") or 0) >= GPU_FULL or (d.get("vram_total") and d["vram_used"] / d["vram_total"] >= VRAM_FULL)
                if full or (gpu_busy and gpu_busy()):
                    gl, note = "swangle", "GPU full: this section on the CPU"
            try:
                i = todo.get_nowait()
            except queue.Empty:
                return
            with lock:
                live[name] = {"section": i + 1, "frame": 0, "of": sections[i][1] - sections[i][0] + 1, "gl": gl, "note": note}
            if note:
                report(f"{name}: {note}")
            try:
                # a failed section is tried again (GPU -> CPU, then twice more after a pause) before the render stops:
                # 2026-12-05 one "timed out connecting to the browser" under heavy load stopped a whole 12-min render
                tries = [gl, "swangle", "swangle", "swangle"] if gl == "angle" else ["swangle"] * 3
                for n_try, g_try in enumerate(tries):
                    try:
                        if n_try:
                            with lock:
                                live[name].update(frame=0, gl=g_try, retry=True)
                            report(f"{name}: section {i + 1} failed, trying again ({n_try}/{len(tries) - 1})")
                            stop.wait(10 if n_try > 1 else 2)
                            if stop.is_set():
                                raise Stopped()
                        render_section(name, i, g_try, c)
                        break
                    except RuntimeError:
                        if n_try == len(tries) - 1:
                            raise
            except Stopped:
                todo.put(i)
                return
            except TooHot:
                todo.put(i)
                with lock:
                    live.pop(name, None)
                report(f"{name}: GPU over {HOT_KILL}°C, section {i + 1} stopped and put back; cooling down")
                continue
            except Exception as e:  # noqa: BLE001
                errors.append(f"Section {i + 1} failed. Press Render again to continue from here.\n{e}")
                stop.set()
                return
            with lock:
                man["done"].append(i)
                man_p.write_text(json.dumps(man), encoding="utf-8")
                done_frames += sections[i][1] - sections[i][0] + 1
                live.pop(name, None)
            report(f"Section {i + 1} of {len(sections)} done ({name})")

    threads = [threading.Thread(target=worker, args=wk, daemon=True) for wk in workers]
    for t in threads:
        t.start()
    try:
        while any(t.is_alive() for t in threads):
            time.sleep(0.5)
            if stop.is_set():
                for p in list(procs.values()):
                    _kill(p)
    finally:
        for p in list(procs.values()):
            _kill(p)
    if errors:
        raise RuntimeError(errors[0])
    if stop.is_set() or len(man["done"]) < len(sections):
        raise Stopped()

    report("Joining sections and adding the sound")
    # frame-exact join: remux every part to MPEG-TS and join with the concat protocol (mp4 concat drops a frame per join)
    tss = []
    for i in range(len(sections)):
        ts = parts_dir / f"part_{i:03d}.ts"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(parts_dir / f"part_{i:03d}.mp4"), "-c", "copy",
                        "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(ts)], check=True, creationflags=NOWIN)
        tss.append(ts.name)
    silent = parts_dir / "joined.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "concat:" + "|".join(tss), "-c", "copy", "-fflags", "+genpts",
                    silent.name], check=True, cwd=parts_dir, creationflags=NOWIN)
    for t in tss:
        (parts_dir / t).unlink(missing_ok=True)
    title = re.sub(r"[^A-Za-z0-9 _-]+", "", tl.get("title") or project.name).strip().replace(" ", "_")[:60] or project.name
    final = project / "out" / f"{title}_{min(w, h)}p.mp4"
    audio = project / "build" / "voice" / "mix.wav"
    if audio.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(final)], check=True, creationflags=NOWIN)
    else:
        shutil.copy(silent, final)
    silent.unlink(missing_ok=True)
    report("Done")
    return final


if __name__ == "__main__":
    out = run(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 1080,
              lambda k, m: print(f"{k * 100:5.1f}%  {m}", flush=True))
    print("video:", out)
