import json
import queue
import shutil
import subprocess
import threading
import time
from dataclasses import dataclass

@dataclass(frozen=True)
class Limit:
    minutes: int
    used: float
    reset: int

class Collector:
    def __init__(self, timeout=20):
        self.timeout = timeout
        self.proc = None
        self.seq = 0

    def __enter__(self):
        executable = shutil.which("codex.cmd") or shutil.which("codex")
        if not executable:
            raise RuntimeError("Codex CLI not found")
        self.proc = subprocess.Popen([executable, "app-server"], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        self.messages = queue.Queue()
        def reader():
            try:
                for line in self.proc.stdout:
                    try:
                        self.messages.put(json.loads(line))
                    except ValueError:
                        continue
            finally:
                self.messages.put(None)
        threading.Thread(target=reader, daemon=True).start()
        try:
            self.request("initialize", {"clientInfo":{"name":"token-usage-monitor","version":"0.1.0"}})
            self.send({"method":"initialized"})
            return self
        except Exception:
            self.__exit__(None,None,None)
            raise

    def send(self, message):
        self.proc.stdin.write(json.dumps(message)+"\n")
        self.proc.stdin.flush()

    def request(self, method, params=None):
        self.seq += 1
        message = {"id":self.seq,"method":method}
        if params is not None:
            message["params"] = params
        self.send(message)
        deadline = time.monotonic()+self.timeout
        while True:
            remaining = deadline-time.monotonic()
            if remaining <= 0:
                raise TimeoutError(method)
            try:
                reply = self.messages.get(timeout=remaining)
            except queue.Empty:
                raise TimeoutError(method) from None
            if reply is None:
                raise RuntimeError("App Server disconnected")
            if reply.get("id") != self.seq:
                continue
            if "error" in reply:
                raise RuntimeError("App Server request failed: "+method)
            return reply["result"]

    def read(self):
        return parse_limits(self.request("account/rateLimits/read"))

    def __exit__(self, *args):
        if self.proc:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
            self.proc.stdin.close()
            self.proc.stdout.close()

def parse_limits(result):
    limits = result["rateLimits"]
    parsed = []
    for key in ("primary","secondary"):
        item = limits.get(key)
        if item and item.get("resetsAt") is not None:
            limit = Limit(int(item["windowDurationMins"]),float(item["usedPercent"]),int(item["resetsAt"]))
            if limit.minutes in (300,10080) and 0 <= limit.used <= 100:
                parsed.append(limit)
    if {x.minutes for x in parsed} != {300,10080}:
        raise ValueError("Expected both Codex quota windows")
    return parsed
