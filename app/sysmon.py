"""Live machine usage for the Render Tool: CPU %, RAM, and (NVIDIA) GPU %, VRAM, temperature.
GPU numbers come from nvidia-smi; without it the GPU shows as "not measured" (rendering still uses the GPU)."""
import shutil, subprocess, threading, time

NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class SysMon:
    def __init__(self, every=1.5):
        self.every = every
        self.data = {"cpu": 0.0, "ram_used": 0.0, "ram_total": 0.0, "gpu": None, "vram_used": None, "vram_total": None,
                     "gpu_temp": None, "gpu_name": None, "cores": 0}
        self.smi = shutil.which("nvidia-smi")
        self._stop = threading.Event()
        threading.Thread(target=self._loop, daemon=True).start()

    def _gpu(self):
        if not self.smi:
            return
        try:
            out = subprocess.run([self.smi, "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu,name",
                                  "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5,
                                 creationflags=NOWIN).stdout.strip().splitlines()[0]
            u, mu, mt, tp, name = [x.strip() for x in out.split(",", 4)]
            self.data.update(gpu=float(u), vram_used=float(mu) / 1024, vram_total=float(mt) / 1024, gpu_temp=float(tp),
                             gpu_name=name)
        except Exception:
            pass

    def _loop(self):
        import psutil
        psutil.cpu_percent(None)
        self.data["cores"] = psutil.cpu_count() or 0
        while not self._stop.is_set():
            vm = psutil.virtual_memory()
            self.data.update(cpu=psutil.cpu_percent(None), ram_used=(vm.total - vm.available) / 2 ** 30,
                             ram_total=vm.total / 2 ** 30)
            self._gpu()
            time.sleep(self.every)

    def gpu_busy(self):
        """True when the graphics card is already full: the next render section is then drawn on the CPU."""
        d = self.data
        if d["gpu"] is None:
            return False
        return d["gpu"] >= 95 or (d["vram_total"] and d["vram_used"] / d["vram_total"] >= 0.9)

    def stop(self):
        self._stop.set()
