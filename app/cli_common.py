"""Settings + API key for the command-line tools (no desktop GUI needed, works on a headless machine or an agent).
Settings: app_settings.json (copy app_settings.example.json on a new machine). Key: Windows Credential Manager
(set by the desktop app) -> AI33_API_KEY environment variable -> AI33_API_KEY=... line in .env. Never print the key."""
import json, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ROOT / "app_settings.json"
EXAMPLE = ROOT / "app_settings.example.json"
CACHE = ROOT / "cache"


def load_settings():
    s = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    if SETTINGS.exists():
        s.update(json.loads(SETTINGS.read_text(encoding="utf-8")))
    return s


def get_key():
    try:
        import keyring
        k = keyring.get_password("bible-explainer-studio", "ai33") or ""
    except Exception:
        k = ""
    if not k:
        k = os.environ.get("AI33_API_KEY", "")
    if not k and (ROOT / ".env").exists():
        for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("AI33_API_KEY="):
                k = line.split("=", 1)[1].strip()
    return k
