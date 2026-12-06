"""Never pay twice.

Every paid result is stored under a hash of its exact inputs. Before any API call:
  1. the file is already in the cache          -> use it (free)
  2. the ledger has a task_id for this hash     -> the request was sent before a crash: poll that task again (free)
  3. the ledger says 'sending' but no task_id   -> unclear if the server got it: raise UnsureSend, the app asks the user
  4. otherwise                                  -> send once, write the task_id to the ledger at once, then wait
The ledger (cache/ledger.json) also records the credits every task cost."""
import hashlib, json, os, threading, time
from pathlib import Path


class UnsureSend(Exception):
    pass


class PaidCache:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.dir = self.root / "paid"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.ledger_path = self.root / "ledger.json"
        self.lock = threading.Lock()
        self.ledger = {}
        if self.ledger_path.exists():
            try:
                self.ledger = json.loads(self.ledger_path.read_text(encoding="utf-8"))
            except ValueError:
                self.ledger = {}

    @staticmethod
    def key(kind, params: dict) -> str:
        blob = json.dumps({"kind": kind, **params}, sort_keys=True, ensure_ascii=False)
        return kind + "-" + hashlib.sha256(blob.encode("utf-8")).hexdigest()[:24]

    def path_for(self, k, ext):
        return self.dir / f"{k}{ext}"

    def _save(self):
        tmp = self.ledger_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.ledger, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.ledger_path)

    def _set(self, k, **fields):
        with self.lock:
            e = self.ledger.setdefault(k, {})
            e.update(fields)
            e["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
            self._save()

    def cached(self, kind, params, ext):
        p = self.path_for(self.key(kind, params), ext)
        return p if p.exists() and p.stat().st_size > 0 else None

    def forget_unsure(self, kind, params):
        """User confirmed: re-send a request whose first send is unknown."""
        k = self.key(kind, params)
        with self.lock:
            if self.ledger.get(k, {}).get("status") == "sending":
                self.ledger.pop(k)
                self._save()

    def run(self, api, kind, params, submit, ext=".mp3", on_progress=None, label=""):
        """submit() -> task_id (the only paid step). Returns (file_path, task_json or None)."""
        from ai33 import result_url
        k = self.key(kind, params)
        out = self.path_for(k, ext)
        meta_path = self.path_for(k, ".json")
        if out.exists() and out.stat().st_size > 0:
            return out, (json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else None)
        e = self.ledger.get(k, {})
        tid = e.get("task_id")
        if not tid:
            if e.get("status") == "sending":
                raise UnsureSend(label or k)
            self._set(k, kind=kind, label=label[:80], status="sending")
            try:
                tid = submit()
            except Exception as e:  # noqa: BLE001
                # an HTTP 4xx answer (e.g. 429 "too many tasks in queue") means the server refused it: nothing was
                # created or charged, so the request is not "unsure" (2026-12-05: a full queue blocked the voice)
                if "HTTP 4" in str(e):
                    with self.lock:
                        self.ledger.pop(k, None)
                        self._save()
                raise
            self._set(k, task_id=tid, status="sent")
        task = api.wait(tid, on_progress=on_progress)
        url = result_url(task)
        if not url:
            self._set(k, status="error", error="no audio url in finished task")
            raise RuntimeError("The finished task has no audio link.")
        tmp = out.with_suffix(ext + ".part")
        api.download(url, tmp)
        os.replace(tmp, out)
        meta_path.write_text(json.dumps(task, ensure_ascii=False), encoding="utf-8")
        self._set(k, status="done", file=out.name, credits=task.get("credit_cost"))
        return out, task

    def credits_spent(self):
        return sum(float(e.get("credits") or 0) for e in self.ledger.values())
