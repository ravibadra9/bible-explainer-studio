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


def default_workers():
    """[(name, gl, concurrency)]: a GPU worker always (Chrome falls back by itself if there is no GPU), plus a CPU
    worker on machines with enough cores and memory."""
    cores = os.cpu_count() or 4
    try:
        import psutil
        ram_gb = psutil.virtual_memory().total / 2 ** 30
    except Exception:
        ram_gb = 8
    w = [("GPU", "angle", max(2, cores // 2))]
    if cores >= 8 and ram_gb >= 12:
        w.append(("CPU", "swangle", max(2, cores // 4)))
    return w


def _kill(p):
    if p and p.poll() is None:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True, creationflags=NOWIN)
        else:
            p.kill()


def run(project: Path, quality=1080, progress=None, section_s=SECTION_S, stats=None, stop: threading.Event | None = None,
        workers=None, gpu_busy=None):
    """progress(fraction, message); stats(dict) with fps / eta / per-worker state; stop = Event to pause (parts kept)."""
    tl_path = project / "build" / "timeline.json"
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    fps, total = tl["fps"], tl["durationInFrames"]
    w, h = (1920, 1080) if int(quality) >= 1080 else (1280, 720)
    key = hashlib.sha1(tl_path.read_bytes() + f"{w}x{h}|{section_s}".encode()).hexdigest()[:12]
    parts_dir = project / "out" / "parts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    man_p = parts_dir / "manifest.json"
    man = json.loads(man_p.read_text(encoding="utf-8")) if man_p.exists() else {}
    if man.get("key") != key:  # different timeline or quality: old parts are no longer valid
        for p in parts_dir.glob("part_*.mp4"):
            p.unlink()
        man = {"key": key, "done": []}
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
               f"--gl={gl}", f"--concurrency={conc}", "--muted", "--log=info"]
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

    def worker(name, gl0, conc):
        nonlocal done_frames
        while not stop.is_set() and not errors:
            try:
                i = todo.get_nowait()
            except queue.Empty:
                return
            gl = gl0
            if gl0 == "angle" and gpu_busy and gpu_busy():
                gl = "swangle"  # graphics card is full: draw this section on the CPU
            with lock:
                live[name] = {"section": i + 1, "frame": 0, "of": sections[i][1] - sections[i][0] + 1, "gl": gl}
            try:
                try:
                    render_section(name, i, gl, conc)
                except RuntimeError:
                    if gl == "swangle":
                        raise
                    with lock:
                        live[name].update(frame=0, gl="swangle", retry=True)
                    report(f"{name}: section {i + 1} failed on the GPU, trying again on the CPU")
                    render_section(name, i, "swangle", conc)
            except Stopped:
                todo.put(i)
                return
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
    final = project / "out" / f"{title}_{h}p.mp4"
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
