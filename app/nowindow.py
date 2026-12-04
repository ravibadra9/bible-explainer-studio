"""Desktop apps run with pythonw (no console). Without this, every ffmpeg / npx call opens its own console window
for a moment; closing it (or a Ctrl+C reaching it) kills the program with exit code 0xC000013A
(seen 2026-12-05: "ffmpeg ... returned non-zero exit status 3221225786" while mixing).
import nowindow  (first, before other app modules)  ->  every subprocess on Windows starts with CREATE_NO_WINDOW."""
import subprocess, sys

if sys.platform == "win32" and not getattr(subprocess.Popen, "_nowindow", False):
    _orig_init = subprocess.Popen.__init__

    def _init(self, *a, **kw):
        if not kw.get("creationflags"):
            kw["creationflags"] = subprocess.CREATE_NO_WINDOW
        _orig_init(self, *a, **kw)

    subprocess.Popen.__init__ = _init
    subprocess.Popen._nowindow = True
