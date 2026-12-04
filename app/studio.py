"""Bible Explainer Studio — desktop app (CustomTkinter). Three pages:
  Studio   : one scrolling page — 1 Edit plan · 2 Images · 3 Voice & music · 4 Preview
  Render   : make the MP4
  Settings : API key, voice, model, speed, logo
The skill (in Claude) writes the edit plan, which already holds the script. The app never asks for a script.
Start with "Start Studio.bat". The ai33pro key is stored in Windows Credential Manager (keyring), never in a file."""
import json, os, queue, re, shutil, sys, threading
from pathlib import Path
from tkinter import filedialog, messagebox
import customtkinter as ctk

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nowindow  # noqa: E402,F401  (no console windows for ffmpeg / npx)
from ai33 import Ai33, Ai33Error, PROVIDERS, DEFAULT_NARRATOR  # noqa: E402
from paidcache import PaidCache  # noqa: E402
import planfile  # noqa: E402

SETTINGS = ROOT / "app_settings.json"
PROJECTS = ROOT / "projects"
LIBRARY = ROOT / "library"
CACHE = ROOT / "cache"
KEYRING_SERVICE = "bible-explainer-studio"
ACCENT, ACCENT_H, OK, BAD, MUTED, CARD = "#EF9D17", "#C98210", "#3FB950", "#F85149", "#8B949E", "#22272E"

DEFAULTS = {
    "narrator": DEFAULT_NARRATOR, "verse": DEFAULT_NARRATOR, "verse_separate": False,
    "model": "eleven_multilingual_v2", "speed": 0.87, "provider": "elevenlabs",
    # matched to the reference videos on 2026-12-03 (see PLAN.md "Voice match"): pause tightening + mix loudness
    "sfx_level": "max", "pause_target": 0.26, "pause_keep_short": 0.15, "mix_lufs": -16.0, "mix_lra": 3.0, "mix_peak": -1.5, "music_under_db": 14.0, "duck_db": 8.0,
    "logo_file": "", "logo_corner": "top_right", "logo_width_pct": 14.0, "logo_opacity_pct": 18.0,
    "logo_margin_pct": 1.5, "last_project": "",
}


def load_settings():
    s = dict(DEFAULTS)
    if SETTINGS.exists():
        try:
            s.update(json.loads(SETTINGS.read_text(encoding="utf-8")))
        except ValueError:
            pass
    return s


def save_settings(s):
    SETTINGS.write_text(json.dumps(s, indent=1), encoding="utf-8")


def get_key():
    try:
        import keyring
        k = keyring.get_password(KEYRING_SERVICE, "ai33") or ""
    except Exception:
        k = ""
    # headless machines (agents, servers) have no keyring: read AI33_API_KEY from the environment or .env
    if not k:
        k = os.environ.get("AI33_API_KEY", "")
    if not k and (ROOT / ".env").exists():
        for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("AI33_API_KEY="):
                k = line.split("=", 1)[1].strip()
    return k


def set_key(k):
    import keyring
    keyring.set_password(KEYRING_SERVICE, "ai33", k.strip())


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50] or "project"


def big_button(parent, text, cmd, primary=True, width=220):
    return ctk.CTkButton(parent, text=text, command=cmd, width=width, height=38,
                         font=ctk.CTkFont(size=14, weight="bold"),
                         fg_color=ACCENT if primary else None, hover_color=ACCENT_H if primary else None,
                         text_color="black" if primary else None)


class Step(ctk.CTkFrame):
    """One numbered card on the Studio page: title, state badge, body."""
    def __init__(self, parent, number, title):
        super().__init__(parent, fg_color=CARD, corner_radius=12)
        self.pack(fill="x", padx=4, pady=8)
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=16, pady=(12, 4))
        ctk.CTkLabel(head, text=f"{number}", width=34, height=34, corner_radius=17, fg_color=ACCENT,
                     text_color="black", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")
        ctk.CTkLabel(head, text=title, font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=10)
        self.badge = ctk.CTkLabel(head, text="", font=ctk.CTkFont(size=14, weight="bold"))
        self.badge.pack(side="right")
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="x", padx=16, pady=(0, 14))

    def state(self, text, color=MUTED):
        self.badge.configure(text=text, text_color=color)


class Studio(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("Bible Explainer Studio")
        self.geometry("1100x800")
        self.minsize(900, 640)
        self.st = load_settings()
        self.q = queue.Queue()
        self.after(80, self.pump)
        for d in (PROJECTS, LIBRARY, CACHE):
            d.mkdir(exist_ok=True)
        self.cache = PaidCache(CACHE)
        self.project = None

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(12, 0))
        ctk.CTkLabel(top, text="Bible Explainer Studio", font=ctk.CTkFont(size=22, weight="bold")).pack(side="left")
        self.status = ctk.CTkLabel(top, text="", text_color=MUTED)
        self.status.pack(side="right")

        self.tabs = ctk.CTkTabview(self, segmented_button_selected_color=ACCENT,
                                   segmented_button_selected_hover_color=ACCENT_H)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=10)
        self.p_studio = self.tabs.add("Studio")
        self.p_render = self.tabs.add("Render")
        self.p_settings = self.tabs.add("Settings")
        self.build_studio()
        self.build_render()
        self.build_settings()
        if self.st.get("last_project") and (PROJECTS / self.st["last_project"] / "plan.json").exists():
            self.open_project(PROJECTS / self.st["last_project"])
        if not get_key():
            self.tabs.set("Settings")
            self.say("First paste your ai33pro key here.")

    # ---------- helpers ----------
    def say(self, msg, color=MUTED):
        self.status.configure(text=msg, text_color=color)

    def bg(self, work, done=None, fail=None):
        """Run work() in a thread. Results go through a queue; only the UI thread touches widgets."""
        def run():
            try:
                r = work()
                if done:
                    self.q.put(lambda: done(r))
            except Exception as e:  # noqa: BLE001
                msg = str(e).replace(get_key() or "\0", "•••")
                self.q.put(lambda: (fail or (lambda m: self.say(m, BAD)))(msg))
        threading.Thread(target=run, daemon=True).start()

    def pump(self):
        while not self.q.empty():
            try:
                self.q.get_nowait()()
            except Exception as e:  # noqa: BLE001
                self.say(str(e)[:120], BAD)
        self.after(80, self.pump)

    def api(self):
        k = get_key()
        if not k:
            raise Ai33Error("No API key yet. Paste it in Settings and press Save.")
        return Ai33(k)

    def set_st(self, k, v):
        self.st[k] = v
        save_settings(self.st)

    # ================= STUDIO PAGE =================
    def build_studio(self):
        sc = ctk.CTkScrollableFrame(self.p_studio, fg_color="transparent")
        sc.pack(fill="both", expand=True)

        # 1 Edit plan
        self.s1 = Step(sc, 1, "Edit plan")
        r = ctk.CTkFrame(self.s1.body, fg_color="transparent")
        r.pack(fill="x")
        big_button(r, "Choose edit plan…", self.choose_plan).pack(side="left")
        self.recent = ctk.CTkOptionMenu(r, values=self.project_names() or ["no projects yet"], width=260,
                                        command=lambda n: self.open_project(PROJECTS / n))
        self.recent.set("or open a recent project")
        self.recent.pack(side="left", padx=12)
        self.plan_info = ctk.CTkLabel(self.s1.body, text="Pick the plan.json the skill gave you (or its project folder).",
                                      justify="left", anchor="w", text_color=MUTED)
        self.plan_info.pack(fill="x", pady=(10, 0))
        self.plan_more = ctk.CTkButton(self.s1.body, text="Show details", width=120, fg_color="transparent",
                                       border_width=1, command=self.toggle_plan_details)
        self.plan_details = ctk.CTkTextbox(self.s1.body, height=200, font=ctk.CTkFont(family="Consolas", size=12))
        self.details_open = False

        # 2 Images
        self.s2 = Step(sc, 2, "Images")
        r = ctk.CTkFrame(self.s2.body, fg_color="transparent")
        r.pack(fill="x")
        big_button(r, "Choose images folder…", lambda: self.images_from("folder")).pack(side="left")
        big_button(r, "…or a .zip file", lambda: self.images_from("zip"), primary=False, width=160).pack(side="left", padx=10)
        ctk.CTkButton(r, text="Fill missing with stand-ins", width=190, fg_color="transparent", border_width=1,
                      command=self.standins).pack(side="left", padx=4)
        self.img_info = ctk.CTkLabel(self.s2.body, text="Put your generated images in, as they are. The tool matches them "
                                     "to the plan by file name, cuts out characters and props, and shows ✅ / ⚠️ / ❌ for each.",
                                     text_color=MUTED, wraplength=900, justify="left")
        self.img_info.pack(anchor="w", pady=(10, 0))
        self.img_bar = ctk.CTkProgressBar(self.s2.body, progress_color=ACCENT)
        self.img_filter = ctk.CTkSegmentedButton(self.s2.body, values=["All", "Needs a look", "Missing"],
                                                 command=lambda v: self.show_thumbs())
        self.img_filter.set("All")
        self.thumbs = ctk.CTkScrollableFrame(self.s2.body, height=330, fg_color="#1B1F24")
        self.img_index = {}
        self._thumb_refs = []

        # 3 Voice & music
        self.s3 = Step(sc, 3, "Voice & music")
        self.voice_line = ctk.CTkLabel(self.s3.body, text="", justify="left", anchor="w")
        self.voice_line.pack(fill="x")
        r = ctk.CTkFrame(self.s3.body, fg_color="transparent")
        r.pack(fill="x", pady=(8, 0))
        big_button(r, "Make voice, music & sounds", self.make_sound).pack(side="left")
        ctk.CTkButton(r, text="Change voice", width=120, fg_color="transparent", border_width=1,
                      command=lambda: self.tabs.set("Settings")).pack(side="left", padx=10)
        self.listen_btn = ctk.CTkButton(r, text="▶ Listen to the mix", width=150, command=self.listen_mix)
        self.sound_info = ctk.CTkLabel(self.s3.body, text="Shows the credit cost first and waits for your OK. Anything "
                                       "already made is reused for free.", text_color=MUTED, justify="left", anchor="w")
        self.sound_info.pack(anchor="w", pady=(8, 0))
        self.sound_bar = ctk.CTkProgressBar(self.s3.body, progress_color=ACCENT)

        # 4 Preview
        self.s4 = Step(sc, 4, "Preview & adjust")
        ctk.CTkLabel(self.s4.body, text="Click any scene to see it. Fix size or position with sliders, then Save.",
                     text_color=MUTED).pack(anchor="w")
        self.s4.state("coming in the next build", MUTED)
        self.show_voice_line()

    def coming(self, what):
        messagebox.showinfo(what, f"{what} is the next part I am building. It will work here soon.")

    def project_names(self):
        return sorted(p.name for p in PROJECTS.iterdir() if (p / "plan.json").exists()) if PROJECTS.exists() else []

    def choose_plan(self):
        f = filedialog.askopenfilename(title="Choose plan.json", filetypes=[("Edit plan", "plan.json *.json")])
        if not f:
            return
        src = Path(f)
        rep = planfile.check(src)
        if rep["errors"] and not rep.get("stats"):
            messagebox.showerror("Edit plan", rep["errors"][0])
            return
        if src.parent.parent == PROJECTS:  # already inside a project
            self.open_project(src.parent)
            return
        p = PROJECTS / slug(rep.get("title") or src.parent.name)
        p.mkdir(parents=True, exist_ok=True)
        for sub in ("assets", "voice", "out"):
            (p / sub).mkdir(exist_ok=True)
        shutil.copy(src, p / "plan.json")
        for extra in src.parent.glob("*.pdf"):  # prompt PDFs travel with the plan
            shutil.copy(extra, p / extra.name)
        self.recent.configure(values=self.project_names())
        self.open_project(p)

    def open_project(self, p: Path):
        self.project = p
        self.set_st("last_project", p.name)
        self.recent.set(p.name)
        rep = planfile.check(p / "plan.json")
        s = rep.get("stats", {})
        mins = s.get("words", 0) / 176 if s.get("words") else 0
        self.plan_info.configure(
            text=f"{rep.get('title') or p.name}\n{s.get('scenes', 0)} scenes · {s.get('words', 0):,} words "
                 f"(≈{mins:.1f} min) · {s.get('assets', 0)} images needed · {s.get('chapters', 0)} chapters",
            text_color="white")
        if rep["errors"]:
            self.s1.state(f"❌ {len(rep['errors'])} problems", BAD)
        else:
            self.s1.state("✅ Ready", OK)
        self.plan_details.delete("1.0", "end")
        self.plan_details.insert("1.0", planfile.report_text(rep))
        self.plan_more.pack(anchor="w", pady=(8, 0))
        if rep["errors"] and not self.details_open:
            self.toggle_plan_details()
        self.say(f"Project: {p.name}", OK)
        if (p / "assets" / "inbox").exists():  # show the image status from last time (fast: unchanged files are skipped)
            self.run_intake()
        wj = p / "voice" / "words.json"
        if (p / "build" / "voice" / "mix.wav").exists() and wj.exists():
            w = json.loads(wj.read_text(encoding="utf-8"))
            self.sound_info.configure(text=f"Made earlier: {w.get('voice')} · speed {w.get('speed')} · "
                                           f"{w.get('total', 0) / 60:.1f} min. Press the button again after changing the plan "
                                           f"or voice — unchanged parts are reused free.", text_color="white")
            self.s3.state("✅ Ready", OK)
            self.listen_btn.pack(side="left", padx=4)
        else:
            self.s3.state("", MUTED)

    # ---------- 2 Images ----------
    def images_from(self, how):
        if not self.project:
            messagebox.showinfo("Images", "First choose the edit plan (step 1).")
            return
        if how == "zip":
            src = filedialog.askopenfilename(title="Choose the .zip with your images", filetypes=[("Zip file", "*.zip")])
        else:
            src = filedialog.askdirectory(title="Choose the folder with your images")
        if src:
            self.run_intake(Path(src))

    def run_intake(self, src=None):
        import assets_intake
        self.img_bar.pack(fill="x", pady=(8, 0), after=self.img_info)
        self.img_bar.set(0)
        self.s2.state("Working…", MUTED)

        def prog(i, n, aid):
            self.q.put(lambda: (self.img_bar.set(i / max(1, n)), self.say(f"Images: {aid} ({i + 1}/{n})")))
        self.bg(lambda: assets_intake.run(self.project, src, prog), self.intake_done)

    def intake_done(self, r):
        self.img_bar.pack_forget()
        self.img_index = r["index"]
        c, n = r["counts"], r["total"]
        ready = c["ok"] + c["warn"]
        txt = f"{ready} of {n} images ready   ·   ⚠️ {c['warn']} need a look   ·   ❌ {c['missing'] + c['failed']} missing or failed"
        if r["unmatched"]:
            txt += f"\nFiles with names not in the plan (ignored): {', '.join(r['unmatched'][:8])}" + (" …" if len(r["unmatched"]) > 8 else "")
        self.img_info.configure(text=txt, text_color="white")
        if c["missing"] + c["failed"] == 0:
            self.s2.state("✅ All images ready" if not c["warn"] else f"✅ Ready ({c['warn']} to check)", OK)
        else:
            self.s2.state(f"{ready}/{n} ready", ACCENT)
        self.img_filter.pack(anchor="w", pady=(10, 4))
        self.thumbs.pack(fill="x")
        self.show_thumbs()
        self.say("Images checked.", OK)

    def show_thumbs(self):
        from PIL import Image as PILImage
        for w in self.thumbs.winfo_children():
            w.destroy()
        self._thumb_refs = []
        mode = self.img_filter.get()
        items = [(k, v) for k, v in self.img_index.items()
                 if mode == "All" or (mode == "Needs a look" and v["status"] == "warn")
                 or (mode == "Missing" and v["status"] in ("missing", "failed"))]
        cols = 6
        for i, (aid, rec) in enumerate(items):
            cell = ctk.CTkFrame(self.thumbs, fg_color=CARD, corner_radius=8)
            cell.grid(row=i // cols, column=i % cols, padx=5, pady=5, sticky="n")
            rv = self.project / "assets" / "review" / f"{aid}.png"
            if rv.exists():
                im = PILImage.open(rv)
                im.thumbnail((128, 128))
                ci = ctk.CTkImage(light_image=im, dark_image=im, size=im.size)
                self._thumb_refs.append(ci)
                b = ctk.CTkButton(cell, image=ci, text="", width=132, height=132, fg_color="transparent",
                                  command=lambda a=aid: self.open_asset(a))
            else:
                b = ctk.CTkLabel(cell, text="no image", width=132, height=132, text_color=MUTED)
            b.pack(padx=4, pady=(4, 0))
            icon = {"ok": "✅", "warn": "⚠️", "missing": "❌", "failed": "❌"}[rec["status"]]
            ctk.CTkLabel(cell, text=f"{icon} {aid}"[:24], font=ctk.CTkFont(size=11)).pack(padx=4)
            if rec.get("issues"):
                ctk.CTkLabel(cell, text=rec["issues"][0][:60], font=ctk.CTkFont(size=10), text_color=MUTED,
                             wraplength=132, justify="left").pack(padx=4, pady=(0, 4))

    def open_asset(self, aid):
        for p in (self.project / "assets" / "cut" / f"{aid}.png", self.project / "assets" / f"{aid}.jpg"):
            if p.exists():
                os.startfile(p)
                return

    def standins(self):
        if not self.project:
            return
        if not messagebox.askyesno("Stand-in images", "Draw simple stand-in pictures for every missing image, so you can "
                                   "preview the video now? Your real images replace them later (same names)."):
            return
        import placeholder_art
        self.bg(lambda: placeholder_art.make_missing(self.project), lambda n: (self.say(f"{n} stand-ins made.", OK), self.run_intake()))

    # ---------- 3 Voice & music ----------
    def make_sound(self):
        if not self.project:
            messagebox.showinfo("Voice & music", "First choose the edit plan (step 1).")
            return
        import produce
        self.say("Working out the cost…")
        self.bg(lambda: produce.estimate(self.project, self.st, self.cache), self.confirm_sound)

    def confirm_sound(self, est):
        import produce
        v, s = est["voice"], est["sound"]
        lines = [f"Voice: {v['to_make']} of {v['chunks']} parts to make ({v['chars']:,} characters) ≈ {v['credits']:,} credits"]
        if v["to_make"] < v["chunks"]:
            lines.append(f"   ({v['chunks'] - v['to_make']} parts are already saved, free)")
        if s["sfx_to_make"]:
            lines.append(f"New sound effects (made once, reused forever): {', '.join(s['sfx_to_make'])}")
        if s["music_to_make"]:
            lines.append(f"New music moods (made once, reused forever): {', '.join(s['music_to_make'])}")
        lines.append("")
        lines.append(f"Total: about {est['credits']:,} ai33pro credits." if est["credits"] else "Everything is already saved: 0 credits.")
        if est["credits"] and not messagebox.askyesno("Voice & music — cost", "\n".join(lines) + "\n\nGo ahead?"):
            self.say("Cancelled. Nothing was spent.")
            return
        self.sound_bar.pack(fill="x", pady=(8, 0), after=self.sound_info)
        self.sound_bar.set(0)
        self.s3.state("Working…", MUTED)

        def prog(stage, k, n, msg):
            self.q.put(lambda: (self.sound_bar.set(k / max(1, n)), self.sound_info.configure(text=f"{stage}: {msg}", text_color="white")))

        def fail(m):
            from paidcache import UnsureSend
            self.sound_bar.pack_forget()
            self.s3.state("❌ Stopped", BAD)
            self.sound_info.configure(text=f"Stopped: {m}\nPress the button again: finished parts are kept and never paid twice.",
                                      text_color=BAD)
        self.bg(lambda: produce.run(self.project, self.st, self.api(), self.cache, prog), self.sound_done, fail)

    def sound_done(self, r):
        self.sound_bar.pack_forget()
        v = r["voice"]
        mins = r["seconds"] / 60
        self.sound_info.configure(
            text=f"Voice: {v['voice']} · speed {v['speed']} · {mins:.1f} min · words matched {int((v['word_match'] or 0) * 100)} %\n"
                 f"Music segments: {r['mix']['music_segments']} · sound effects placed: {r['mix']['sfx_placed']}", text_color="white")
        self.s3.state("✅ Voice, music & sounds ready", OK)
        self.listen_btn.pack(side="left", padx=4)
        self.say(f"Spent so far in total: {self.cache.credits_spent():,.0f} credits.", OK)

    def listen_mix(self):
        p = self.project / "build" / "voice" / "mix.wav"
        if p.exists():
            os.startfile(p)

    def toggle_plan_details(self):
        self.details_open = not self.details_open
        if self.details_open:
            self.plan_details.pack(fill="x", pady=(6, 0))
            self.plan_more.configure(text="Hide details")
        else:
            self.plan_details.pack_forget()
            self.plan_more.configure(text="Show details")

    def show_voice_line(self):
        n = self.st["narrator"]["name"]
        v = self.st["verse"]["name"] if self.st.get("verse_separate") else "same voice"
        self.voice_line.configure(text=f"Voice:  {n}      Bible verses:  {v}      Speed {self.st['speed']:.2f}")
        if hasattr(self, "voice_card"):
            self.voice_card.configure(text=f"🎙  {n}")
            self.verse_card.configure(text=f"📖  {self.st['verse']['name']}")

    # ================= RENDER PAGE =================
    def build_render(self):
        f = ctk.CTkFrame(self.p_render, fg_color=CARD, corner_radius=12)
        f.pack(fill="x", padx=4, pady=8)
        ctk.CTkLabel(f, text="Render the video", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(f, text="When steps 1–3 on the Studio page are green, press Render. You can leave the PC; "
                             "if it stops, press Render again and it continues where it stopped.",
                     text_color=MUTED, wraplength=900, justify="left").pack(anchor="w", padx=16)
        r = ctk.CTkFrame(f, fg_color="transparent")
        r.pack(fill="x", padx=16, pady=12)
        self.quality = ctk.CTkOptionMenu(r, values=["1080p (final)", "720p (quick check)"], width=180)
        self.quality.pack(side="left")
        self.render_btn = big_button(r, "Render", self.start_render)
        self.render_btn.pack(side="left", padx=12)
        self.open_btn = ctk.CTkButton(r, text="Open video", width=120, command=self.open_video)
        self.bar = ctk.CTkProgressBar(f, progress_color=ACCENT)
        self.bar.set(0)
        self.bar.pack(fill="x", padx=16, pady=(0, 6))
        self.render_state = ctk.CTkLabel(f, text="Not started", text_color=MUTED, justify="left", anchor="w")
        self.render_state.pack(anchor="w", padx=16, pady=(0, 14))
        self.last_video = None

    def start_render(self):
        if not self.project or not (self.project / "plan.json").exists():
            messagebox.showinfo("Render", "First choose the edit plan on the Studio page (step 1).")
            return
        import resolve, render
        tl, missing = resolve.resolve(self.project, self.st)
        if missing and not messagebox.askyesno("Render", f"{len(missing)} images are missing (they show as red boxes):\n"
                                               + ", ".join(missing[:8]) + "\n\nRender anyway?"):
            return
        if not tl.get("audio") and not messagebox.askyesno("Render", "No voice/music yet (step 3). Render a silent video?"):
            return
        q = 720 if self.quality.get().startswith("720") else 1080
        self.render_btn.configure(state="disabled", text="Rendering…")
        self.bar.set(0)

        def prog(k, msg):
            self.q.put(lambda: (self.bar.set(k), self.render_state.configure(text=f"{k * 100:.0f} %   {msg}", text_color="white")))

        def done(path):
            self.render_btn.configure(state="normal", text="Render")
            self.last_video = path
            self.render_state.configure(text=f"✅ Done: {path.name}", text_color=OK)
            self.open_btn.pack(side="left", padx=4)
            os.startfile(path)

        def fail(m):
            self.render_btn.configure(state="normal", text="Render")
            self.render_state.configure(text=f"Stopped: {m[:300]}\nFinished sections are kept — press Render to continue.",
                                        text_color=BAD)
        self.bg(lambda: render.run(self.project, q, prog), done, fail)

    def open_video(self):
        if self.last_video and self.last_video.exists():
            os.startfile(self.last_video)

    # ================= SETTINGS PAGE =================
    def build_settings(self):
        sc = ctk.CTkScrollableFrame(self.p_settings, fg_color="transparent")
        sc.pack(fill="both", expand=True)
        h = ctk.CTkFont(size=17, weight="bold")

        # API key
        k = ctk.CTkFrame(sc, fg_color=CARD, corner_radius=12)
        k.pack(fill="x", padx=4, pady=8)
        ctk.CTkLabel(k, text="ai33pro API key", font=h).pack(anchor="w", padx=16, pady=(12, 4))
        r = ctk.CTkFrame(k, fg_color="transparent")
        r.pack(fill="x", padx=16, pady=(0, 12))
        self.key_var = ctk.StringVar(value=get_key())
        ctk.CTkEntry(r, textvariable=self.key_var, show="•", width=380, placeholder_text="paste key here").pack(side="left")
        ctk.CTkButton(r, text="Save & test", width=110, command=self.test_key).pack(side="left", padx=8)
        self.key_state = ctk.CTkLabel(r, text="", text_color=MUTED)
        self.key_state.pack(side="left", padx=6)

        # Voice
        v = ctk.CTkFrame(sc, fg_color=CARD, corner_radius=12)
        v.pack(fill="x", padx=4, pady=8)
        ctk.CTkLabel(v, text="Voice", font=h).pack(anchor="w", padx=16, pady=(12, 2))
        ctk.CTkLabel(v, text="Your chosen voice:", text_color=MUTED).pack(anchor="w", padx=16)
        self.voice_card = ctk.CTkLabel(v, text="", font=ctk.CTkFont(size=16, weight="bold"), text_color=ACCENT)
        self.voice_card.pack(anchor="w", padx=16, pady=(2, 6))
        self.sep_var = ctk.BooleanVar(value=bool(self.st.get("verse_separate")))
        ctk.CTkCheckBox(v, text="Use a different voice for Bible verses", variable=self.sep_var,
                        command=self.toggle_separate).pack(anchor="w", padx=16)
        self.verse_card = ctk.CTkLabel(v, text="", font=ctk.CTkFont(size=14, weight="bold"))
        self.verse_card.pack(anchor="w", padx=40, pady=(2, 6))

        ctk.CTkLabel(v, text="Find a voice:", text_color=MUTED).pack(anchor="w", padx=16, pady=(8, 0))
        r = ctk.CTkFrame(v, fg_color="transparent")
        r.pack(fill="x", padx=16, pady=4)
        self.prov = ctk.CTkOptionMenu(r, values=PROVIDERS, width=130)
        self.prov.set(self.st.get("provider", "elevenlabs"))
        self.prov.pack(side="left")
        self.search = ctk.CTkEntry(r, width=200, placeholder_text="name, e.g. Liam")
        self.search.pack(side="left", padx=6)
        self.gender = ctk.CTkOptionMenu(r, values=["Any", "Male", "Female"], width=90)
        self.gender.pack(side="left")
        self.lang_en = ctk.CTkCheckBox(r, text="English only", width=110)
        self.lang_en.select()
        self.lang_en.pack(side="left", padx=8)
        ctk.CTkButton(r, text="Search", width=90, fg_color=ACCENT, hover_color=ACCENT_H, text_color="black",
                      command=self.fetch_voices).pack(side="left")
        self.voice_list = ctk.CTkScrollableFrame(v, height=240)
        self.voice_list.pack(fill="x", padx=16, pady=(4, 8))
        ctk.CTkLabel(self.voice_list, text="Press Search to see voices. ▶ plays a sample, 'Use' picks it.",
                     text_color=MUTED).pack(anchor="w")

        r = ctk.CTkFrame(v, fg_color="transparent")
        r.pack(fill="x", padx=16, pady=(4, 14))
        ctk.CTkLabel(r, text="Speed").pack(side="left")
        self.speed_lbl = ctk.CTkLabel(r, text=f"{self.st['speed']:.2f}", width=40)
        sp = ctk.CTkSlider(r, from_=0.5, to=1.5, number_of_steps=20, width=220,
                           command=lambda x: (self.speed_lbl.configure(text=f"{x:.2f}"), self.set_st("speed", round(x, 2)),
                                              self.show_voice_line()))
        sp.set(self.st["speed"])
        sp.pack(side="left", padx=6)
        self.speed_lbl.pack(side="left")
        ctk.CTkLabel(r, text="     Model").pack(side="left")
        self.model = ctk.CTkOptionMenu(r, values=[self.st["model"]], width=230, command=lambda m: self.set_st("model", m))
        self.model.set(self.st["model"])
        self.model.pack(side="left", padx=6)
        ctk.CTkButton(r, text="↻", width=34, command=self.fetch_models).pack(side="left")

        # Logo
        lg = ctk.CTkFrame(sc, fg_color=CARD, corner_radius=12)
        lg.pack(fill="x", padx=4, pady=8)
        ctk.CTkLabel(lg, text="Logo", font=h).pack(anchor="w", padx=16, pady=(12, 4))
        r = ctk.CTkFrame(lg, fg_color="transparent")
        r.pack(fill="x", padx=16)
        ctk.CTkButton(r, text="Upload logo PNG", command=self.upload_logo).pack(side="left")
        self.logo_lbl = ctk.CTkLabel(r, text=Path(self.st["logo_file"]).name if self.st["logo_file"] else "no logo yet",
                                     text_color=MUTED)
        self.logo_lbl.pack(side="left", padx=10)
        corner = ctk.CTkOptionMenu(r, values=["top_right", "top_left", "bottom_right", "bottom_left"], width=130,
                                   command=lambda x: self.set_st("logo_corner", x))
        corner.set(self.st["logo_corner"])
        corner.pack(side="left", padx=10)
        for key, label, lo, hi in [("logo_width_pct", "Size (% of width)", 5, 30), ("logo_opacity_pct", "Opacity (%)", 5, 100)]:
            rr = ctk.CTkFrame(lg, fg_color="transparent")
            rr.pack(fill="x", padx=16, pady=2)
            ctk.CTkLabel(rr, text=label, width=140, anchor="w").pack(side="left")
            val = ctk.CTkLabel(rr, text=f"{self.st[key]:.0f}", width=30)
            s = ctk.CTkSlider(rr, from_=lo, to=hi, width=260,
                              command=lambda x, kk=key, l=val: (l.configure(text=f"{x:.0f}"), self.set_st(kk, round(x, 1))))
            s.set(self.st[key])
            s.pack(side="left", padx=6)
            val.pack(side="left")
        ctk.CTkLabel(lg, text="Defaults match the reference channel: top-right, 14 % wide, 18 % opacity.",
                     text_color=MUTED).pack(anchor="w", padx=16, pady=(4, 14))
        r = ctk.CTkFrame(v, fg_color="transparent")
        r.pack(fill="x", padx=16, pady=(2, 6))
        ctk.CTkLabel(r, text="Sound effects").pack(side="left")
        sfxm = ctk.CTkSegmentedButton(r, values=["less", "normal", "max"], command=lambda x: self.set_st("sfx_level", x))
        sfxm.set(self.st.get("sfx_level", "max"))
        sfxm.pack(side="left", padx=8)
        ctk.CTkLabel(r, text="(press step 3 again to remix — free)", text_color=MUTED).pack(side="left")
        ctk.CTkLabel(v, text="The model list applies to ElevenLabs voices; other providers do not need a model.",
                     text_color=MUTED).pack(anchor="w", padx=16, pady=(0, 12))
        self.toggle_separate(init=True)
        if get_key():
            self.after(500, lambda: self.fetch_models(quiet=True))

    def toggle_separate(self, init=False):
        on = bool(self.sep_var.get())
        if not init:
            self.set_st("verse_separate", on)
            if not on:
                self.set_st("verse", dict(self.st["narrator"]))
        self.verse_card.configure(text_color="white" if on else MUTED)
        if on:
            self.verse_card.pack(anchor="w", padx=40, pady=(2, 6), after=self.verse_anchor())
        else:
            self.verse_card.pack_forget()
        self.show_voice_line()

    def verse_anchor(self):
        return [w for w in self.voice_card.master.winfo_children() if isinstance(w, ctk.CTkCheckBox)][0]

    def test_key(self):
        k = self.key_var.get().strip()
        if not k:
            return
        set_key(k)
        self.key_state.configure(text="Testing…", text_color=MUTED)
        self.bg(lambda: self.api().credits(),
                lambda c: (self.key_state.configure(text=f"Works ✓   {c:,} credits left", text_color=OK),
                           self.fetch_models(quiet=True)),
                lambda m: self.key_state.configure(text=m, text_color=BAD))

    def fetch_voices(self):
        prov = self.prov.get()
        self.set_st("provider", prov)
        g = None if self.gender.get() == "Any" else self.gender.get()
        lang = "English" if self.lang_en.get() else None
        self.say("Searching voices…")

        def work():
            data, _ = self.api().voices(prov, self.search.get().strip() or None, lang, g)
            if lang and not data:  # some providers name languages differently
                data, _ = self.api().voices(prov, self.search.get().strip() or None, None, g)
                data = [x for x in data if str(x.get("language", "")).lower().startswith("en")] or data
            return data
        self.bg(work, self.fill_voices)

    def fill_voices(self, voices):
        for w in self.voice_list.winfo_children():
            w.destroy()
        self.say(f"{len(voices)} voices found.", OK)
        role = "verse" if self.sep_var.get() else "narrator"
        self.use_buttons = []
        for x in voices[:100]:
            row = ctk.CTkFrame(self.voice_list, fg_color="transparent")
            row.pack(fill="x", pady=2)
            if x.get("preview_url"):
                ctk.CTkButton(row, text="▶", width=34, command=lambda u=x["preview_url"], i=x["voice_id"]: self.play_preview(u, i)).pack(side="left")
            else:
                ctk.CTkLabel(row, text="", width=34).pack(side="left")
            ctk.CTkLabel(row, text=x.get("name", x["voice_id"])[:50], width=360, anchor="w").pack(side="left", padx=8)
            info = " · ".join(str(i) for i in [x.get("gender"), x.get("accent")] if i)
            ctk.CTkLabel(row, text=info[:30], width=170, anchor="w", text_color=MUTED).pack(side="left")
            b = ctk.CTkButton(row, text="Use", width=70)
            b.configure(command=lambda x=x, b=b: self.pick(x, b))
            b.pack(side="left", padx=4)
            if self.sep_var.get():
                vb = ctk.CTkButton(row, text="Use for verses", width=110, fg_color="transparent", border_width=1)
                vb.configure(command=lambda x=x, b=vb: self.pick(x, b, verse=True))
                vb.pack(side="left", padx=4)
            if x["voice_id"] == self.st["narrator"]["voice_id"]:
                b.configure(text="✓ Chosen", fg_color=OK)
            self.use_buttons.append(b)
        _ = role

    def pick(self, x, button, verse=False):
        v = {"voice_id": x["voice_id"], "name": x.get("name", x["voice_id"])}
        if verse:
            self.set_st("verse", v)
            button.configure(text="✓ Verses")
        else:
            self.set_st("narrator", v)
            if not self.st.get("verse_separate"):
                self.set_st("verse", dict(v))
            for b in self.use_buttons:
                b.configure(text="Use", fg_color=["#3B8ED0", "#1F6AA5"])
            button.configure(text="✓ Chosen", fg_color=OK)
        self.show_voice_line()
        self.say("Voice chosen.", OK)

    def play_preview(self, url, vid):
        d = CACHE / "previews"
        d.mkdir(exist_ok=True)
        f = d / (re.sub(r"[^A-Za-z0-9_-]", "_", vid) + ".mp3")

        def work():
            if not f.exists():
                Ai33("").download(url, f)
            return f
        self.bg(work, lambda p: os.startfile(p))

    def fetch_models(self, quiet=False):
        def done(models):
            self.model_ids = {f"{m.get('name') or m['model_id']}": m["model_id"] for m in models if m.get("model_id")}
            names = list(self.model_ids) or [self.st["model"]]
            self.model.configure(values=names, command=lambda n: self.set_st("model", self.model_ids.get(n, n)))
            cur = next((n for n, i in self.model_ids.items() if i == self.st["model"]), names[0])
            self.model.set(cur)
            self.set_st("model", self.model_ids.get(cur, cur))
            if not quiet:
                self.say(f"{len(names)} ElevenLabs models loaded.", OK)
        self.bg(lambda: self.api().tts_models(), done, (lambda m: None) if quiet else None)

    def upload_logo(self):
        f = filedialog.askopenfilename(filetypes=[("PNG image", "*.png")])
        if not f:
            return
        dst = LIBRARY / "logo.png"
        shutil.copy(f, dst)
        self.set_st("logo_file", str(dst.relative_to(ROOT)))
        self.logo_lbl.configure(text="logo.png ✓", text_color=OK)


if __name__ == "__main__":
    Studio().mainloop()
