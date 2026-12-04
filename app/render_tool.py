"""Bible Explainer — Render Tool (CustomTkinter). One window: paste an agent's edit plan, pick the images, press Start.

Inputs : ai33pro API key · voice · model · speed · edit plan (paste or plan.json) · images (folder or .zip)
         · own sound folder (optional: SFX / music with matching names are reused, never re-made)
         · output folder · quality
Steps  : 1 Check plan → 2 Images → 3 Voice + 4 SFX/music (side by side, parallel requests) → 5 Mix
         → 6 Timing + layout safety (nothing outside the frame, no overlaps) → 7 Render (GPU + CPU workers) → 8 Final check
Safe   : paid steps show the credits first and wait for Yes; every paid result is cached (never pay twice);
         the render keeps finished sections, so Stop / a crash / a GPU crash continues from where it left off.
Start with "Render Tool.bat" (installs what is missing first)."""
import json, os, queue, re, shutil, subprocess, sys, threading, time, traceback
from pathlib import Path
from tkinter import filedialog, messagebox
import customtkinter as ctk

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nowindow  # noqa: E402,F401  (no console windows for ffmpeg / npx)
from ai33 import Ai33  # noqa: E402
from paidcache import PaidCache  # noqa: E402
from sysmon import SysMon  # noqa: E402
import cli_common, planfile, assets_intake, voice, sound, mix, resolve, render  # noqa: E402

PROJECTS, CACHE = ROOT / "projects", ROOT / "cache"
TOOL_SETTINGS = ROOT / "render_tool_settings.json"   # paths + choices only, never the key
KEYRING = ("bible-explainer-studio", "ai33")
ACCENT, OK, BAD, WARN, MUTED, CARD = "#EF9D17", "#3FB950", "#F85149", "#D29922", "#8B949E", "#22272E"
STEPS = ["Check plan", "Images", "Voice", "SFX + music", "Mix", "Timing + layout safety", "Render", "Final check"]
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def hms(s):
    if s is None:
        return "—"
    s = int(s)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def extract_plan(text: str) -> dict:
    """Agent output -> plan dict. Accepts pure JSON, ```json fenced``` JSON, or JSON with chat text around it."""
    t = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", t, re.S)
    if m:
        t = m.group(1)
    try:
        return json.loads(t)
    except ValueError:
        a, b = t.find("{"), t.rfind("}")
        if a < 0 or b <= a:
            raise ValueError("No edit plan (JSON) found in the pasted text.")
        return json.loads(t[a:b + 1])


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50] or "video"


class Tool(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("Bible Explainer — Render Tool")
        self.geometry("1380x880")
        self.minsize(1180, 760)
        self.q = queue.Queue()
        self.st = cli_common.load_settings()
        self.ts = json.loads(TOOL_SETTINGS.read_text(encoding="utf-8")) if TOOL_SETTINGS.exists() else {}
        self.mon = SysMon()
        self.stop_ev = threading.Event()
        self.running = False
        self.voice_ids, self.model_ids = {}, {}
        self.render_stats = {}
        self.step_t0 = {}
        self.grid_columnconfigure(0, weight=0, minsize=520)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.build_inputs()
        self.build_progress()
        self.after(100, self.pump)
        self.after(1000, self.tick)
        if self.key_entry.get():
            self.load_voices_models(quiet=True)

    # ------------------------------------------------------------------ inputs
    def section(self, parent, title):
        f = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=10)
        f.pack(fill="x", pady=5, padx=4)
        ctk.CTkLabel(f, text=title, font=("Segoe UI", 14, "bold"), anchor="w").pack(fill="x", padx=12, pady=(8, 2))
        return f

    def path_row(self, parent, key, label, kinds):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(0, 8))
        e = ctk.CTkEntry(row, placeholder_text=label)
        e.pack(side="left", fill="x", expand=True)
        if self.ts.get(key):
            e.insert(0, self.ts[key])
        for k in kinds:
            ctk.CTkButton(row, text={"dir": "Folder…", "zip": ".zip…", "json": "File…"}[k], width=72,
                          command=lambda k=k, e=e: self.browse(e, k)).pack(side="left", padx=(6, 0))
        return e

    def browse(self, entry, kind):
        if kind == "dir":
            p = filedialog.askdirectory()
        elif kind == "zip":
            p = filedialog.askopenfilename(filetypes=[("Zip", "*.zip")])
        else:
            p = filedialog.askopenfilename(filetypes=[("Edit plan", "*.json *.txt *.md"), ("All", "*.*")])
        if p:
            entry.delete(0, "end")
            entry.insert(0, p)
            if entry is getattr(self, "assets", None) and hasattr(self, "canvas"):
                self.draw_logo()  # preview on one of the new backgrounds
            if kind == "json":
                self.plan_box.delete("1.0", "end")
                self.plan_box.insert("1.0", Path(p).read_text(encoding="utf-8", errors="replace"))

    def build_inputs(self):
        left = ctk.CTkScrollableFrame(self, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=(10, 4), pady=10)
        ctk.CTkLabel(left, text="Render Tool", font=("Segoe UI", 24, "bold"), text_color=ACCENT, anchor="w").pack(fill="x", padx=6)
        ctk.CTkLabel(left, text="Paste the plan, pick the images, press Start.", text_color=MUTED, anchor="w").pack(fill="x", padx=6)

        s = self.section(left, "1  ai33pro API key")
        row = ctk.CTkFrame(s, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(0, 8))
        self.key_entry = ctk.CTkEntry(row, show="•", placeholder_text="paste key (saved in Windows, never in a file)")
        self.key_entry.pack(side="left", fill="x", expand=True)
        k = cli_common.get_key()
        if k:
            self.key_entry.insert(0, k)
        ctk.CTkButton(row, text="Save + test", width=100, command=self.test_key).pack(side="left", padx=(6, 0))
        self.credit_lbl = ctk.CTkLabel(s, text="", text_color=MUTED, anchor="w")
        self.credit_lbl.pack(fill="x", padx=12, pady=(0, 6))

        s = self.section(left, "2  Voice and model")
        self.voice_menu = ctk.CTkOptionMenu(s, values=[self.st["narrator"]["name"]], dynamic_resizing=False)
        self.voice_menu.set(self.st["narrator"]["name"])
        self.voice_menu.pack(fill="x", padx=12, pady=(0, 6))
        row = ctk.CTkFrame(s, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(0, 6))
        self.model_menu = ctk.CTkOptionMenu(row, values=[self.st["model"]], width=250)
        self.model_menu.set(self.st["model"])
        self.model_menu.pack(side="left")
        ctk.CTkButton(row, text="Load list", width=90, command=lambda: self.load_voices_models()).pack(side="left", padx=6)
        row = ctk.CTkFrame(s, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(0, 10))
        ctk.CTkLabel(row, text="Speed").pack(side="left")
        self.speed_lbl = ctk.CTkLabel(row, text=f"{self.st['speed']:.2f}", width=40)
        self.speed = ctk.CTkSlider(row, from_=0.7, to=1.2, number_of_steps=50,
                                   command=lambda v: self.speed_lbl.configure(text=f"{v:.2f}"))
        self.speed.set(self.st["speed"])
        self.speed.pack(side="left", fill="x", expand=True, padx=8)
        self.speed_lbl.pack(side="left")

        s = self.section(left, "3  Edit plan  (paste the agent's output, or pick plan.json)")
        self.plan_path = self.path_row(s, "plan", "plan.json (optional if you paste below)", ["json"])
        self.plan_box = ctk.CTkTextbox(s, height=150, font=("Consolas", 11))
        self.plan_box.pack(fill="x", padx=12, pady=(0, 10))
        if self.ts.get("plan") and Path(self.ts["plan"]).exists():
            self.plan_box.insert("1.0", Path(self.ts["plan"]).read_text(encoding="utf-8", errors="replace"))

        s = self.section(left, "4  Images  (folder or .zip, names = asset ids)")
        self.assets = self.path_row(s, "assets", "images folder or .zip", ["dir", "zip"])
        s = self.section(left, "5  Own sound folder  (optional)")
        ctk.CTkLabel(s, text="hammer_clang.mp3 → used for SFX 'hammer_clang' · tension.mp3 → music 'tension'.\n"
                             "Anything already made before is reused from the library (never made or paid twice).",
                     text_color=MUTED, justify="left", anchor="w", wraplength=460).pack(fill="x", padx=12)
        self.sounds = self.path_row(s, "sounds", "sound folder (optional)", ["dir"])
        self.build_logo(left)
        s = self.section(left, "7  Output")
        self.out_dir = self.path_row(s, "out", "folder for the final MP4", ["dir"])
        row = ctk.CTkFrame(s, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(0, 10))
        self.quality = ctk.CTkSegmentedButton(row, values=["1080p", "720p"])
        self.quality.set(self.ts.get("quality", "1080p"))
        self.quality.pack(side="left")

        row = ctk.CTkFrame(left, fg_color="transparent")
        row.pack(fill="x", padx=4, pady=10)
        self.check_btn = ctk.CTkButton(row, text="Check only (free)", height=44, width=150, fg_color="transparent",
                                       border_width=2, command=lambda: self.start(check_only=True))
        self.check_btn.pack(side="left")
        self.start_btn = ctk.CTkButton(row, text="▶  START", height=44, font=("Segoe UI", 16, "bold"), fg_color=ACCENT,
                                       hover_color="#C98210", text_color="black", command=self.start)
        self.start_btn.pack(side="left", fill="x", expand=True, padx=8)
        self.stop_btn = ctk.CTkButton(row, text="■  Stop", height=44, width=100, fg_color="#6E2B2B", state="disabled",
                                      command=self.stop)
        self.stop_btn.pack(side="left")

    # ------------------------------------------------------------------ logo (upload, drag to place, size, lock)
    PW, PH = 460, 259  # preview size (16:9)

    def build_logo(self, left):
        s = self.section(left, "6  Logo  (optional — drag it on the preview)")
        st = self.st
        lf = st.get("logo_file") or ""
        self.logo = {"file": str(ROOT / lf) if lf and not Path(lf).is_absolute() else lf,
                     "w": float(st.get("logo_width_pct", 14)), "op": float(st.get("logo_opacity_pct", 18)),
                     "x": st.get("logo_x"), "y": st.get("logo_y"), "locked": bool(st.get("logo_locked", False))}
        if self.logo["file"] and not Path(self.logo["file"]).exists():
            self.logo["file"] = ""
        self.logo_img = None
        self._bg_key, self._bg = None, None
        row = ctk.CTkFrame(s, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(0, 6))
        ctk.CTkButton(row, text="Upload logo…", width=120, command=self.upload_logo).pack(side="left")
        ctk.CTkButton(row, text="Remove", width=80, fg_color="transparent", border_width=1, command=self.remove_logo).pack(side="left", padx=6)
        self.lock_sw = ctk.CTkSwitch(row, text="Lock position", command=self.toggle_lock)
        if self.logo["locked"]:
            self.lock_sw.select()
        self.lock_sw.pack(side="left", padx=6)
        import tkinter as tk
        self.canvas = tk.Canvas(s, width=self.PW, height=self.PH, bg="#111", highlightthickness=1, highlightbackground="#444")
        self.canvas.pack(padx=12, pady=(0, 6))
        self.canvas.bind("<ButtonPress-1>", self.logo_press)
        self.canvas.bind("<B1-Motion>", self.logo_drag)
        self.canvas.bind("<ButtonRelease-1>", lambda e: setattr(self, "_drag", None))
        self._drag = None
        for key, label, lo, hi in [("w", "Size", 3, 40), ("op", "Opacity", 5, 100)]:
            r = ctk.CTkFrame(s, fg_color="transparent")
            r.pack(fill="x", padx=12, pady=(0, 4))
            ctk.CTkLabel(r, text=label, width=60, anchor="w").pack(side="left")
            val = ctk.CTkLabel(r, text=f"{self.logo[key]:.0f} %", width=50)
            sl = ctk.CTkSlider(r, from_=lo, to=hi, number_of_steps=hi - lo,
                               command=lambda v, k=key, l=val: (self.logo.__setitem__(k, float(v)), l.configure(text=f"{v:.0f} %"),
                                                                self.clamp_logo(), self.draw_logo()))
            sl.set(self.logo[key])
            sl.pack(side="left", fill="x", expand=True, padx=6)
            val.pack(side="left")
            self.logo_sliders = getattr(self, "logo_sliders", {})
            self.logo_sliders[key] = (sl, val)
        self.logo_hint = ctk.CTkLabel(s, text="", text_color=MUTED, anchor="w")
        self.logo_hint.pack(fill="x", padx=12, pady=(0, 8))
        self.load_logo_img()
        self.after(300, self.draw_logo)

    def load_logo_img(self):
        from PIL import Image
        self.logo_img = Image.open(self.logo["file"]).convert("RGBA") if self.logo["file"] else None
        if self.logo_img and (self.logo["x"] is None or self.logo["y"] is None):  # start at top-right, 1.5 % margin
            w, h = self.logo_wh()
            self.logo["x"], self.logo["y"] = 1 - 0.015 - w, 0.015
        self.clamp_logo()

    def logo_wh(self):
        """logo width and height as fractions of the frame"""
        w = self.logo["w"] / 100
        im = self.logo_img
        return w, (w * im.height / im.width * 16 / 9) if im else 0

    def clamp_logo(self):
        if not self.logo_img or self.logo["x"] is None:
            return
        w, h = self.logo_wh()  # never outside the frame
        self.logo["x"] = min(max(0.0, self.logo["x"]), max(0.0, 1 - w))
        self.logo["y"] = min(max(0.0, self.logo["y"]), max(0.0, 1 - h))

    def preview_bg(self):
        """A real background from the chosen images (bg-*), else from the newest project, else a plain board."""
        from PIL import Image
        import zipfile, io
        src = self.assets.get().strip() if hasattr(self, "assets") else self.ts.get("assets", "")
        if src == self._bg_key and self._bg is not None:
            return self._bg
        im = None
        try:
            p = Path(src) if src else None
            if p and p.is_dir():
                c = sorted(x for x in p.rglob("*") if x.name.lower().startswith("bg") and x.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
                im = Image.open(c[0]) if c else None
            elif p and p.suffix.lower() == ".zip" and p.exists():
                with zipfile.ZipFile(p) as z:
                    c = sorted(n for n in z.namelist() if Path(n).name.lower().startswith("bg") and Path(n).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
                    im = Image.open(io.BytesIO(z.read(c[0]))) if c else None
            if im is None:
                c = sorted(PROJECTS.glob("*/assets/bg-*.jpg"), key=lambda x: -x.stat().st_mtime)
                im = Image.open(c[0]) if c else None
        except Exception:
            im = None
        im = (im.convert("RGB") if im else Image.new("RGB", (16, 9), (40, 44, 52))).resize((self.PW, self.PH))
        self._bg_key, self._bg = src, im
        return im

    def draw_logo(self):
        from PIL import Image, ImageTk
        frame = self.preview_bg().copy()
        c = self.canvas
        c.delete("all")
        if self.logo_img:
            w, h = self.logo_wh()
            lw, lh = max(1, int(w * self.PW)), max(1, int(h * self.PH))
            lg = self.logo_img.resize((lw, lh), Image.LANCZOS)
            a = lg.getchannel("A").point(lambda v: int(v * self.logo["op"] / 100))
            lg.putalpha(a)
            x0, y0 = int(self.logo["x"] * self.PW), int(self.logo["y"] * self.PH)
            frame.paste(lg, (x0, y0), lg)
        self._preview = frame
        self._tk = ImageTk.PhotoImage(frame)
        c.create_image(0, 0, image=self._tk, anchor="nw")
        if self.logo_img:
            col = "#3FB950" if self.logo["locked"] else "#EF9D17"
            c.create_rectangle(x0, y0, x0 + lw, y0 + lh, outline=col, dash=() if self.logo["locked"] else (4, 3))
            self.logo_hint.configure(text=("🔒 Locked" if self.logo["locked"] else "Drag the logo to move it") +
                                     f"  ·  x {self.logo['x'] * 100:.0f} %, y {self.logo['y'] * 100:.0f} %  ·  in the video it stays here the whole time")
        else:
            c.create_text(self.PW / 2, self.PH / 2, text="No logo yet — press Upload logo…", fill="#ccc", font=("Segoe UI", 12))
            self.logo_hint.configure(text="")

    def logo_press(self, e):
        if not self.logo_img or self.logo["locked"]:
            return
        w, h = self.logo_wh()
        fx, fy = e.x / self.PW, e.y / self.PH
        if self.logo["x"] <= fx <= self.logo["x"] + w and self.logo["y"] <= fy <= self.logo["y"] + h:
            self._drag = (fx - self.logo["x"], fy - self.logo["y"])
        else:  # click elsewhere: jump the logo there (centred on the click)
            self._drag = (w / 2, h / 2)
            self.logo_drag(e)

    def logo_drag(self, e):
        if not self._drag or self.logo["locked"]:
            return
        self.logo["x"], self.logo["y"] = e.x / self.PW - self._drag[0], e.y / self.PH - self._drag[1]
        self.clamp_logo()
        self.draw_logo()

    def toggle_lock(self):
        self.logo["locked"] = bool(self.lock_sw.get())
        self.draw_logo()

    def upload_logo(self):
        p = filedialog.askopenfilename(filetypes=[("Logo image", "*.png *.jpg *.jpeg *.webp")])
        if not p:
            return
        from PIL import Image
        dst = ROOT / "library" / "logo.png"
        dst.parent.mkdir(exist_ok=True)
        Image.open(p).convert("RGBA").save(dst)  # always PNG (keeps transparency)
        self.logo.update(file=str(dst), x=None, y=None, locked=False, op=80.0)  # clearly visible to start with
        sl, val = self.logo_sliders["op"]
        sl.set(80)
        val.configure(text="80 %")
        self.lock_sw.deselect()
        self.load_logo_img()
        self.draw_logo()
        self.log(f"Logo loaded: {Path(p).name}. Drag it on the preview, set the size, then lock it.")

    def remove_logo(self):
        self.logo.update(file="", x=None, y=None)
        self.logo_img = None
        self.draw_logo()

    def logo_settings(self):
        if not self.logo_img:
            return {"logo_file": ""}
        f = Path(self.logo["file"])
        try:
            rel = str(f.relative_to(ROOT))
        except ValueError:
            rel = str(f)
        return {"logo_file": rel, "logo_x": round(self.logo["x"], 4), "logo_y": round(self.logo["y"], 4),
                "logo_width_pct": round(self.logo["w"], 1), "logo_opacity_pct": round(self.logo["op"], 1),
                "logo_locked": self.logo["locked"]}

    # ------------------------------------------------------------------ progress side
    def build_progress(self):
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(4, 10), pady=10)
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(3, weight=1)

        steps = ctk.CTkFrame(right, fg_color=CARD, corner_radius=10)
        steps.grid(row=0, column=0, sticky="ew")
        self.step_lbls = []
        for i, name in enumerate(STEPS):
            r, c = divmod(i, 4)
            f = ctk.CTkFrame(steps, fg_color="transparent")
            f.grid(row=r, column=c, sticky="w", padx=12, pady=6)
            icon = ctk.CTkLabel(f, text="○", width=22, font=("Segoe UI", 16), text_color=MUTED)
            icon.pack(side="left")
            ctk.CTkLabel(f, text=f"{i + 1}. {name}", anchor="w").pack(side="left")
            sub = ctk.CTkLabel(f, text="", text_color=MUTED, anchor="w", width=90)
            sub.pack(side="left", padx=6)
            self.step_lbls.append((icon, sub))
        for c in range(4):
            steps.grid_columnconfigure(c, weight=1)

        bars = ctk.CTkFrame(right, fg_color=CARD, corner_radius=10)
        bars.grid(row=1, column=0, sticky="ew", pady=8)
        self.now_lbl = ctk.CTkLabel(bars, text="Ready.", font=("Segoe UI", 15, "bold"), anchor="w")
        self.now_lbl.pack(fill="x", padx=12, pady=(8, 2))
        self.step_bar = ctk.CTkProgressBar(bars, height=14, progress_color=ACCENT)
        self.step_bar.set(0)
        self.step_bar.pack(fill="x", padx=12, pady=4)
        self.all_bar = ctk.CTkProgressBar(bars, height=8)
        self.all_bar.set(0)
        self.all_bar.pack(fill="x", padx=12, pady=(2, 10))

        mon = ctk.CTkFrame(right, fg_color=CARD, corner_radius=10)
        mon.grid(row=2, column=0, sticky="ew")
        self.tiles = {}
        for i, (k, t) in enumerate([("cpu", "CPU"), ("ram", "RAM"), ("gpu", "GPU"), ("vram", "GPU memory"),
                                    ("speed", "Render speed"), ("eta", "Time left"), ("elapsed", "Elapsed"), ("sections", "Sections")]):
            r, c = divmod(i, 4)
            f = ctk.CTkFrame(mon, fg_color="#1B1F24", corner_radius=8)
            f.grid(row=r, column=c, sticky="ew", padx=6, pady=6)
            ctk.CTkLabel(f, text=t, text_color=MUTED, anchor="w").pack(fill="x", padx=10, pady=(6, 0))
            v = ctk.CTkLabel(f, text="—", font=("Segoe UI", 20, "bold"), anchor="w")
            v.pack(fill="x", padx=10)
            b = ctk.CTkProgressBar(f, height=6)
            b.set(0)
            b.pack(fill="x", padx=10, pady=(2, 8))
            self.tiles[k] = (v, b)
        for c in range(4):
            mon.grid_columnconfigure(c, weight=1)
        self.workers_lbl = ctk.CTkLabel(mon, text="", text_color=MUTED, anchor="w", justify="left")
        self.workers_lbl.grid(row=2, column=0, columnspan=4, sticky="ew", padx=12, pady=(0, 8))

        self.log_box = ctk.CTkTextbox(right, font=("Consolas", 12))
        self.log_box.grid(row=3, column=0, sticky="nsew", pady=(8, 0))
        self.log_box.configure(state="disabled")

    # ------------------------------------------------------------------ thread-safe UI
    def ui(self, fn, *a):
        self.q.put((fn, a))

    def pump(self):
        try:
            while True:
                fn, a = self.q.get_nowait()
                fn(*a)
        except queue.Empty:
            pass
        self.after(100, self.pump)

    def log(self, msg, color=None):
        def w():
            self.log_box.configure(state="normal")
            self.log_box.insert("end", time.strftime("%H:%M:%S  ") + msg + "\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        self.ui(w)

    def step(self, i, state, sub="", frac=None):
        icons = {"run": ("◐", ACCENT), "ok": ("✓", OK), "warn": ("!", WARN), "fail": ("✗", BAD), "skip": ("–", MUTED), "wait": ("○", MUTED)}

        def w():
            ic, col = icons[state]
            self.step_lbls[i][0].configure(text=ic, text_color=col)
            self.step_lbls[i][1].configure(text=sub)
            if state == "run":
                self.now_lbl.configure(text=f"Step {i + 1}: {STEPS[i]}" + (f" — {sub}" if sub else ""))
            if frac is not None:
                self.step_bar.set(max(0, min(1, frac)))
            self.all_bar.set((i + (frac or 0 if state == "run" else 1)) / len(STEPS))
        if state == "run" and i not in self.step_t0:
            self.step_t0[i] = time.time()
        self.ui(w)

    def tick(self):
        d = self.mon.data
        v, b = self.tiles["cpu"]
        v.configure(text=f"{d['cpu']:.0f} %")
        b.set(d["cpu"] / 100)
        v, b = self.tiles["ram"]
        if d["ram_total"]:
            v.configure(text=f"{d['ram_used']:.1f} / {d['ram_total']:.0f} GB")
            b.set(d["ram_used"] / d["ram_total"])
        v, b = self.tiles["gpu"]
        if d["gpu"] is None:
            v.configure(text="not measured")
        else:
            t = d["gpu_temp"] or 0
            v.configure(text=f"{d['gpu']:.0f} %  ·  {t:.0f}°C",
                        text_color=BAD if t >= render.HOT_REST else WARN if t >= render.HOT_SLOW else ("gray10", "gray90"))
            b.set(d["gpu"] / 100)
        v, b = self.tiles["vram"]
        if d["vram_total"]:
            v.configure(text=f"{d['vram_used']:.1f} / {d['vram_total']:.0f} GB")
            b.set(d["vram_used"] / d["vram_total"])
        rs = self.render_stats
        if rs:
            self.tiles["speed"][0].configure(text=f"{rs['fps_render']:.1f} frames/s")
            self.tiles["eta"][0].configure(text=hms(rs["eta_s"]))
            self.tiles["elapsed"][0].configure(text=hms(rs["elapsed_s"]))
            self.tiles["sections"][0].configure(text=f"{rs['sections_done']} / {rs['sections']}")
            self.tiles["sections"][1].set(rs["done_frames"] / max(1, rs["total"]))
            ws = [f"{k} worker: {v['note']}" if not v.get("section") else
                  f"{k} worker ({'graphics card' if v['gl'] == 'angle' else 'processor'}): section {v['section']}, "
                  f"frame {v['frame']}/{v['of']}" + (f"  ·  {v['note']}" if v.get("note") else "")
                  for k, v in sorted(rs["workers"].items())]
            self.workers_lbl.configure(text="\n".join(ws) or "")
        if d.get("gpu_name"):
            self.tiles["gpu"][0].master.winfo_children()[0].configure(text=f"GPU · {d['gpu_name'].replace('NVIDIA GeForce ', '')}")
        self.after(1000, self.tick)

    # ------------------------------------------------------------------ key / voices
    def api(self):
        return Ai33(self.key_entry.get().strip())

    def test_key(self):
        k = self.key_entry.get().strip()
        if not k:
            return
        try:
            import keyring
            keyring.set_password(*KEYRING, k)
        except Exception:
            pass

        def work():
            try:
                c = self.api().credits()
                self.ui(lambda: self.credit_lbl.configure(text=f"✓ Key works · {c:,} credits", text_color=OK))
                self.load_voices_models(quiet=True)
            except Exception as e:  # noqa: BLE001
                self.ui(lambda: self.credit_lbl.configure(text=f"✗ Key not accepted: {str(e)[:80]}", text_color=BAD))
        threading.Thread(target=work, daemon=True).start()

    def load_voices_models(self, quiet=False):
        def work():
            try:
                api = self.api()
                data, _ = api.voices(self.st.get("provider", "elevenlabs"), None, "English", None)
                models = api.tts_models()
            except Exception as e:  # noqa: BLE001
                if not quiet:
                    self.log(f"Could not load voices: {e}")
                return
            self.voice_ids = {x.get("name", x["voice_id"])[:60]: {"voice_id": x["voice_id"], "name": x.get("name", x["voice_id"])}
                              for x in data}
            self.voice_ids.setdefault(self.st["narrator"]["name"][:60], self.st["narrator"])
            self.model_ids = {(m.get("name") or m["model_id"]): m["model_id"] for m in models if m.get("model_id")}

            def w():
                self.voice_menu.configure(values=sorted(self.voice_ids))
                self.voice_menu.set(self.st["narrator"]["name"][:60])
                names = list(self.model_ids) or [self.st["model"]]
                self.model_menu.configure(values=names)
                self.model_menu.set(next((n for n, i in self.model_ids.items() if i == self.st["model"]), names[0]))
                if not quiet:
                    self.log(f"{len(self.voice_ids)} voices and {len(names)} models loaded.")
            self.ui(w)
        threading.Thread(target=work, daemon=True).start()

    # ------------------------------------------------------------------ run
    def collect(self):
        v = self.voice_ids.get(self.voice_menu.get()) or self.st["narrator"]
        st = dict(self.st)
        st["narrator"] = v
        if not st.get("verse_separate"):
            st["verse"] = dict(v)
        st["model"] = self.model_ids.get(self.model_menu.get(), self.model_menu.get())
        st["speed"] = round(float(self.speed.get()), 2)
        st.update(self.logo_settings())
        self.ts.update(plan=self.plan_path.get().strip(), assets=self.assets.get().strip(), sounds=self.sounds.get().strip(),
                       out=self.out_dir.get().strip(), quality=self.quality.get())
        TOOL_SETTINGS.write_text(json.dumps(self.ts, indent=1), encoding="utf-8")
        # remember the voice choice for the studio and the command-line tools too
        try:
            sp = cli_common.SETTINGS
            cur = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
            cur.update(narrator=st["narrator"], verse=st["verse"], model=st["model"], speed=st["speed"], **self.logo_settings())
            sp.write_text(json.dumps(cur, indent=1), encoding="utf-8")
        except Exception:
            pass
        return st

    def start(self, check_only=False):
        if self.running:
            return
        st = self.collect()
        text = self.plan_box.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("Edit plan", "Paste the agent's edit plan, or pick a plan.json.")
            return
        self.running = True
        self.stop_ev.clear()
        self.step_t0.clear()
        self.render_stats = {}
        for i in range(len(STEPS)):
            self.step(i, "wait")
        self.start_btn.configure(state="disabled")
        self.check_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        threading.Thread(target=self.pipeline, args=(st, text, check_only), daemon=True).start()

    def stop(self):
        self.stop_ev.set()
        self.log("Stopping… finished render sections are kept. Press START again to continue from here.")

    def finish(self, msg, color=OK):
        def w():
            self.running = False
            self.start_btn.configure(state="normal")
            self.check_btn.configure(state="normal")
            self.stop_btn.configure(state="disabled")
            self.now_lbl.configure(text=msg, text_color=color)
        self.ui(w)

    def ask_yes(self, title, msg):
        ev, ans = threading.Event(), {}

        def w():
            ans["yes"] = messagebox.askyesno(title, msg)
            ev.set()
        self.ui(w)
        ev.wait()
        return ans["yes"]

    def check_stop(self):
        if self.stop_ev.is_set():
            raise render.Stopped()

    def pipeline(self, st, text, check_only):
        cur = 0
        try:
            # 1 ---------------------------------------------------------------- plan
            self.step(0, "run")
            plan = extract_plan(text)
            title = plan.get("meta", {}).get("title") or "video"
            project = PROJECTS / slug(title)
            project.mkdir(parents=True, exist_ok=True)
            new = json.dumps(plan, indent=1, ensure_ascii=False)
            pj = project / "plan.json"
            if not pj.exists() or pj.read_text(encoding="utf-8") != new:
                pj.write_text(new, encoding="utf-8")
            rep = planfile.check(pj)
            for e in rep["errors"]:
                self.log("PLAN ERROR  " + e)
            notes = [wn for wn in rep["warnings"] if "same visual type" not in wn]
            for wn in notes[:12]:
                self.log("plan note   " + wn)
            if rep["errors"]:
                self.step(0, "fail", f"{len(rep['errors'])} errors")
                return self.finish("The plan has errors (see the log). Ask the agent to fix them, then paste again.", BAD)
            self.step(0, "ok", f"{rep['stats']['scenes']} scenes")
            self.log(f"Plan OK: '{title}' · {rep['stats']['scenes']} scenes · project folder projects/{project.name}")

            # 2 ---------------------------------------------------------------- images
            cur = 1
            self.step(1, "run")
            src = Path(self.ts["assets"]) if self.ts.get("assets") else None
            if src and not src.exists():
                raise FileNotFoundError(f"Images not found: {src}")
            r = assets_intake.run(project, src, lambda i, n, aid: self.step(1, "run", f"{i}/{n}", i / max(1, n)))
            c = r["counts"]
            bad = [a for a, x in r["index"].items() if x["status"] in ("missing", "failed")]
            if bad:
                self.log("Missing or failed images: " + ", ".join(bad[:20]) + (" …" if len(bad) > 20 else ""))
                self.step(1, "fail", f"{len(bad)} missing")
                return self.finish(f"{len(bad)} images are missing. Add them (file name = asset id) and press START again.", BAD)
            self.step(1, "warn" if c["warn"] else "ok", f"{c['ok'] + c['warn']}/{r['total']}")
            if c["warn"]:
                self.log(f"{c['warn']} cutouts could be better (they will still render).")
            self.check_stop()

            # own sounds + cost --------------------------------------------------
            tl, _ = resolve.resolve(project, st)
            wanted = set(sound.sfx_ids_in(plan)) | set(sound.MOODS)
            took = sound.import_user_sfx(Path(self.ts["sounds"]), wanted) if self.ts.get("sounds") else []
            for m in [t for t in took if t in sound.MOODS]:  # a music file: becomes <mood>-01.mp3
                shutil.move(str(sound.sfx_path(m)), str(sound.LIB / "music" / f"{m}-01.mp3"))
            if took:
                self.log("Taken from your sound folder: " + ", ".join(took))
            unknown = [s for s in sound.sfx_ids_in(plan) if s not in sound.SFX and not sound.sfx_path(s).exists()]
            if unknown:
                self.log("SFX with no recipe and no file (they stay silent): " + ", ".join(unknown))
            cache = PaidCache(CACHE)
            v_est = voice.estimate(project, st, cache)
            s_est = sound.estimate(plan, tl)
            credits = v_est["credits"] + s_est["credits"]
            self.log(f"Cost: voice {v_est['credits']} credits ({v_est['to_make']} of {v_est['chunks']} parts new) · "
                     f"SFX/music {s_est['credits']} credits ({len(s_est['sfx_to_make'])} SFX, {len(s_est['music_to_make'])} music new)")
            new_s = s_est["sfx_to_make"] + [f"music {m}" for m in s_est["music_to_make"]]
            if new_s:
                self.log("New sounds to make: " + ", ".join(new_s))
            if check_only:
                self.step(2, "skip", f"{v_est['credits']} cr")
                self.step(3, "skip", f"{s_est['credits']} cr")
                iss = tl.get("layout_issues", [])
                er = [i for i in iss if i["level"] == "error"]
                self.log(f"Layout (estimated timing): {len(tl.get('layout_fixes', []))} fixed automatically, "
                         f"{len(er)} errors, {len(iss) - len(er)} warnings")
                for i in iss:
                    self.log(f"  {i['level']:5} {i['scene']} {i['t']:6.1f}s {i['kind']}: {i['msg']}")
                self.step(5, "fail" if er else ("warn" if iss else "ok"), f"{len(er)} errors")
                msg = f"Check done. Making this video costs about {credits:,} ai33pro credits. Nothing was spent."
                return self.finish(msg + (" Layout has errors — see the log." if er else ""), BAD if er else OK)
            api = self.api()
            if credits > 0:
                try:
                    bal = f"{api.credits():,}"
                except Exception:
                    bal = "unknown"
                if not self.ask_yes("Paid step", f"Voice + sound effects + music will use about {credits:,} ai33pro credits.\n"
                                                 f"Your balance: {bal}.\n\nAlready-made parts are reused for free.\nContinue?"):
                    return self.finish("Stopped before any paid step. Nothing was spent.", WARN)

            # 3 + 4 ------------------------------------------------------------- voice and sounds side by side
            cur = 2
            self.step(2, "run")
            self.step(3, "run")
            errs = []

            def do_voice():
                try:
                    voice.prefetch(project, st, api, cache, workers=4,
                                   progress=lambda k, n, m: self.step(2, "run", f"{k}/{n} sent", 0.6 * k / max(1, n)))
                    voice.make_voice(project, st, api, cache,
                                     lambda k, n, m: self.step(2, "run", f"timing {k}/{n}", 0.6 + 0.4 * k / max(1, n)))
                    self.step(2, "ok")
                except Exception as e:  # noqa: BLE001
                    errs.append(("Voice", e))
                    self.step(2, "fail")

            def do_sound():
                try:
                    sound.make_library(api, cache, plan, tl, lambda k, n, m: (self.step(3, "run", f"{k}/{n}"), self.log(m)), workers=4)
                    self.step(3, "ok")
                except Exception as e:  # noqa: BLE001
                    errs.append(("SFX/music", e))
                    self.step(3, "fail")
            ths = [threading.Thread(target=do_voice), threading.Thread(target=do_sound)]
            for t in ths:
                t.start()
            for t in ths:
                t.join()
            if errs:
                raise RuntimeError(f"{errs[0][0]}: {errs[0][1]}")
            self.check_stop()

            # 5 ---------------------------------------------------------------- mix
            cur = 4
            self.step(4, "run")
            mix.run(project, st)
            self.step(4, "ok")

            # 6 ---------------------------------------------------------------- timing + layout safety
            cur = 5
            self.step(5, "run")
            tl, missing = resolve.resolve(project, st)
            iss = tl.get("layout_issues", [])
            er = [i for i in iss if i["level"] == "error"]
            self.log(f"Layout: {len(tl.get('layout_fixes', []))} fixed automatically, {len(er)} errors, {len(iss) - len(er)} warnings")
            for i in iss:
                self.log(f"  {i['level']:5} {i['scene']} {i['t']:6.1f}s {i['kind']}: {i['msg']}")
            if er:
                self.step(5, "fail", f"{len(er)} errors")
                return self.finish("Not rendering: layout errors (see the log). Send the list to the agent to fix the plan.", BAD)
            self.step(5, "warn" if iss else "ok", f"{len(iss)} warnings" if iss else "clean")
            self.check_stop()

            # 7 ---------------------------------------------------------------- render
            cur = 6
            self.step(6, "run")
            q = 1080 if self.ts.get("quality", "1080p").startswith("1080") else 720
            wk = render.default_workers()
            self.log("Render workers: " + " + ".join(f"{n} ({'graphics card' if g == 'angle' else 'processor'}, {c} tabs"
                                                     f"{', only when the GPU has room' if x else ''})" for n, g, c, x in wk))
            self.log(f"GPU heat rules: half speed at {render.HOT_SLOW}°C, rest at {render.HOT_REST}°C until {render.COOL_OK}°C, "
                     f"emergency stop at {render.HOT_KILL}°C (the CPU keeps rendering).")

            def stats(sn):
                self.render_stats = sn
            final = render.run(project, q, lambda f, m: self.step(6, "run", f"{f * 100:.0f}%", f), stats=stats,
                               stop=self.stop_ev, workers=wk, monitor=lambda: self.mon.data)
            self.step(6, "ok")

            # 8 ---------------------------------------------------------------- final check + copy
            cur = 7
            self.step(7, "run")
            qa_dir = final.parent / "qa"
            qa_dir.mkdir(exist_ok=True)
            subprocess.run([sys.executable, "-I", "-X", "utf8", str(ROOT / "scripts" / "render_qa.py"), str(final), str(qa_dir)],
                           capture_output=True, text=True, creationflags=NOWIN)
            qa = json.loads((qa_dir / "qa.json").read_text(encoding="utf-8")) if (qa_dir / "qa.json").exists() else {}
            probs = qa.get("problems") or qa.get("issues") or []
            self.log(f"Final check: {len(probs)} problem(s) found" + (f" — see {qa_dir / 'qa_sheet.jpg'}" if probs else ""))
            self.step(7, "warn" if probs else "ok")
            dst = final
            if self.ts.get("out"):
                od = Path(self.ts["out"])
                od.mkdir(parents=True, exist_ok=True)
                dst = od / final.name
                shutil.copy2(final, dst)
            self.log(f"VIDEO READY: {dst}")
            self.finish(f"✓ Done — {dst.name}")
            try:
                os.startfile(dst.parent)
            except Exception:
                pass
        except render.Stopped:
            self.step(cur, "wait", "paused")
            self.finish("Paused. Press START to continue from where it stopped.", WARN)
        except Exception as e:  # noqa: BLE001
            self.log("ERROR: " + str(e))
            self.log(traceback.format_exc().splitlines()[-1])
            self.step(cur, "fail")
            self.finish("Stopped with an error (see the log). Press START to try again — finished work is kept.", BAD)


if __name__ == "__main__":
    Tool().mainloop()
