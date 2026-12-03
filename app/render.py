"""Render a project to MP4 in sections, so a crash only loses the section in progress.

- The timeline is split into sections (default 2 minutes). Each section renders silent to out/parts/part_NNN.mp4.
- A section that already finished for the same timeline is skipped (resume). Changing the plan, voice or quality
  changes the timeline hash and starts fresh.
- The parts are joined without re-encoding, then the mixed audio (build/voice/mix.wav) is added once.
usage: python render.py <project_dir> [1080|720]"""
import hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine"
SECTION_S = 120


def run(project: Path, quality=1080, progress=None, section_s=SECTION_S):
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
    done_frames = sum(b - a + 1 for i, (a, b) in enumerate(sections) if i in man["done"])

    def report(extra, msg):
        if progress:
            progress((done_frames + extra) / max(1, total), msg)

    for i, (a, b) in enumerate(sections):
        part = parts_dir / f"part_{i:03d}.mp4"
        if i in man["done"] and part.exists():
            continue
        tmp = parts_dir / f"part_{i:03d}.tmp.mp4"
        cmd = ["npx", "remotion", "render", "src/index.ts", "Explainer", str(tmp.resolve()),
               f"--public-dir={(project / 'build').resolve()}", f"--frames={a}-{b}", f"--width={w}", f"--height={h}",
               "--muted", "--log=info"]
        p = subprocess.Popen(cmd, cwd=ENGINE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace", shell=(sys.platform == "win32"))
        last = []
        for line in p.stdout:
            last = (last + [line])[-20:]
            m = re.search(r"Rendered (\d+)/(\d+)", line)
            if m:
                report(int(m.group(1)), f"Section {i + 1} of {len(sections)}: frame {m.group(1)}/{m.group(2)}")
        if p.wait() != 0 or not tmp.exists():
            raise RuntimeError(f"Section {i + 1} failed. Press Render again to continue.\n" + "".join(last[-6:]))
        tmp.replace(part)
        man["done"].append(i)
        man_p.write_text(json.dumps(man), encoding="utf-8")
        done_frames += b - a + 1
        report(0, f"Section {i + 1} of {len(sections)} done")

    report(0, "Joining sections and adding the sound")
    # frame-exact join: remux every part to MPEG-TS and join with the concat protocol (mp4 concat drops a frame per join)
    tss = []
    for i in range(len(sections)):
        ts = parts_dir / f"part_{i:03d}.ts"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(parts_dir / f"part_{i:03d}.mp4"), "-c", "copy",
                        "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(ts)], check=True)
        tss.append(ts.name)
    silent = parts_dir / "joined.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "concat:" + "|".join(tss), "-c", "copy", "-fflags", "+genpts",
                    silent.name], check=True, cwd=parts_dir)
    for t in tss:
        (parts_dir / t).unlink(missing_ok=True)
    title = re.sub(r"[^A-Za-z0-9 _-]+", "", tl.get("title") or project.name).strip().replace(" ", "_")[:60] or project.name
    final = project / "out" / f"{title}_{h}p.mp4"
    audio = project / "build" / "voice" / "mix.wav"
    if audio.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(final)], check=True)
    else:
        shutil.copy(silent, final)
    silent.unlink(missing_ok=True)
    report(0, "Done")
    return final


if __name__ == "__main__":
    out = run(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 1080,
              lambda k, m: print(f"{k * 100:5.1f}%  {m}", flush=True))
    print("video:", out)
