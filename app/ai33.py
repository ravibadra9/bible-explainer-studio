"""ai33.pro API client. The key travels only in the xi-api-key header and is never printed or logged.
Docs: docs/ai33pro_api.md. Every paid call should go through paidcache.PaidCache so nothing is paid twice."""
import time
import requests

BASE = "https://api.ai33.pro"
PROVIDERS = ["elevenlabs", "minimax", "fishaudio", "edge", "kokoro", "vbee", "clone"]
DEFAULT_NARRATOR = {"voice_id": "elevenlabs_TX3LPaxmHKxFdv7VOQHJ", "name": "Liam - Energetic narrator"}
DEFAULT_VERSE = {"voice_id": "elevenlabs_21m00Tcm4TlvDq8ikWAM", "name": "Rachel - Classic calm"}


class Ai33Error(Exception):
    pass


class Ai33:
    def __init__(self, key: str, timeout: int = 60):
        self.key = (key or "").strip()
        self.s = requests.Session()
        self.s.headers["xi-api-key"] = self.key
        self.timeout = timeout

    # ---------- low level ----------
    def _check(self, r):
        if r.status_code == 401:
            raise Ai33Error("The API key is wrong or expired (401).")
        if r.status_code >= 400:
            raise Ai33Error(f"HTTP {r.status_code}: {r.text[:200]}")
        try:
            return r.json()
        except ValueError:
            raise Ai33Error("The server did not return JSON.")

    def _get(self, path, **params):
        params = {k: v for k, v in params.items() if v not in (None, "")}
        return self._check(self.s.get(BASE + path, params=params, timeout=self.timeout))

    def _post_form(self, path, fields):
        files = {k: (None, str(v)) for k, v in fields.items() if v is not None}
        d = self._check(self.s.post(BASE + path, files=files, timeout=self.timeout))
        if not d.get("success", False):
            raise Ai33Error(str(d.get("message") or d)[:300])
        return d

    def _post_json(self, path, body):
        d = self._check(self.s.post(BASE + path, json=body, timeout=self.timeout))
        if d.get("success") is False:
            raise Ai33Error(str(d.get("message") or d)[:300])
        return d

    # ---------- account / lists (free) ----------
    def credits(self) -> int:
        d = self._get("/v1/credits")
        if d.get("success") is False:
            raise Ai33Error(d.get("message", "credits check failed"))
        return int(float(d.get("credits", 0)))

    def tts_models(self):
        d = self._get("/v1/models")
        items = d if isinstance(d, list) else d.get("data", [])
        return [m for m in items if m.get("can_do_text_to_speech", True)]

    def voices(self, provider="elevenlabs", search=None, language=None, gender=None, page=1, page_size=100):
        d = self._get("/v3/voices", provider=provider, search=search, language=language, gender=gender,
                      page=page, page_size=page_size)
        data = d.get("data", [])
        if provider == "elevenlabs" and not search and page == 1:
            ids = {v.get("voice_id") for v in data}
            data = [v for v in (DEFAULT_NARRATOR, DEFAULT_VERSE) if v["voice_id"] not in ids] + data
        return data, d.get("pagination", {})

    # ---------- tasks ----------
    def task(self, task_id):
        return self._get(f"/v1/task/{task_id}")

    def wait(self, task_id, poll=4, max_wait=900, on_progress=None):
        t0 = time.time()
        while time.time() - t0 < max_wait:
            try:
                s = self.task(task_id)
            except Ai33Error as e:  # "server_busy" / 5xx while polling: the task is still running, just ask again later
                if "503" in str(e) or "502" in str(e) or "busy" in str(e).lower():
                    time.sleep(poll * 2)
                    continue
                raise
            st = s.get("status")
            if on_progress:
                on_progress(st, s.get("progress"))
            if st == "done":
                return s
            if st in ("error", "failed"):
                raise Ai33Error(str(s.get("error_message") or s)[:300])
            time.sleep(poll)
        raise Ai33Error("The task took too long (it is still saved and will be picked up next time).")

    def download(self, url, dst):
        with requests.get(url, stream=True, timeout=180) as r:
            r.raise_for_status()
            with open(dst, "wb") as f:
                for c in r.iter_content(1 << 16):
                    f.write(c)

    # ---------- paid submits (call these only through PaidCache) ----------
    def submit_tts(self, text, voice_id, model_id=None, speed=1.0, dictionary_id=None):
        return self._post_form("/v3/text-to-speech", {
            "text": text, "voice_id": voice_id, "model_id": model_id, "speed": speed,
            # their transcript costs ~13 % extra; word timing is done locally for free instead (app/voice.py)
            "with_transcript": "false", "pronunciation_dictionary_id": dictionary_id})["task_id"]

    def submit_music(self, description, instrumental=True):
        return self._post_json("/v1s/task/music-generation", {
            "create_mode": "simple", "gpt_description_prompt": description[:500],
            "make_instrumental": bool(instrumental)})["task_id"]

    def submit_sfx(self, text, seconds=None):
        return self._post_json("/v1/task/sound-effect", {
            "text": text[:450], "duration_seconds": seconds, "prompt_influence": 0.4, "loop": False,
            "model_id": "eleven_text_to_sound_v3"})["task_id"]

    # ---------- pronunciation dictionary (free) ----------
    def make_dictionary(self, name, rules):
        body = {"name": name, "rules": [{"from": r["from"], "to": r["to"], "matchType": "word",
                                         "caseSensitive": False} for r in rules]}
        return self._post_json("/v3/dictionaries", body)["dictionary"]["id"]


def result_url(task: dict):
    """The audio URL of a finished task (different task types put it in different places)."""
    m = task.get("metadata") or {}
    return task.get("output_uri") or m.get("audio_url") or m.get("output_uri")
