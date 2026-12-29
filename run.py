"""Start the demo on this computer only. Usage: python3 run.py [port]"""
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from triage import triage
from triage.paste import split_messages
from triage.rules import CATEGORIES

ROOT = Path(__file__).parent
FILES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
         "/style.css": ("style.css", "text/css")}
MAX_BODY = 40_000
MAX_MESSAGES = 50


class Problem(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


class Queue:
    """Everything lives in memory and is gone when the demo stops."""

    def __init__(self, classifier=None):
        self.classifier = classifier
        self.lock = threading.RLock()
        self.reset()

    def reset(self):
        with self.lock:
            self.items, self.next_id = {}, 1
            for s in json.loads((ROOT / "data" / "samples.json").read_text(encoding="utf-8")):
                self._add(s["text"], s["sender"], s["time"])

    def _add(self, text, sender, time):
        row = triage(text, sender, classifier=self.classifier)
        row.update(id=self.next_id, time=time, status="waiting", reply=row["draft"])
        self.items[self.next_id] = row
        self.next_id += 1
        return row["id"]

    def add(self, block, sender, time):
        parts = split_messages(block, sender)
        if not parts:
            raise Problem(400, "Paste a message first.")
        if len(parts) > MAX_MESSAGES:
            raise Problem(400, f"Please paste {MAX_MESSAGES} messages or fewer at a time.")
        with self.lock:
            return [self._add(p["text"], p["sender"], time) for p in parts]

    def act(self, item_id, action, body):
        with self.lock:
            row = self.items.get(item_id)
            if not row:
                raise Problem(404, "That message is no longer in the queue.")
            if action == "approve":
                reply = str(body.get("reply", "")).strip()
                if not reply:
                    raise Problem(400, "The reply is empty.")
                row["reply"], row["status"] = reply, "approved"
            elif action == "reopen":
                row["status"] = "waiting"
            elif action == "done":
                row["status"] = "done"
            elif action == "category":
                if body.get("category") not in CATEGORIES:
                    raise Problem(400, "Unknown category.")
                row.update(triage(row["text"], row["sender"], body["category"]))
                row.update(reply=row["draft"], status="waiting")
            else:
                raise Problem(404, "Unknown action.")
            return row

    def all(self):
        with self.lock:
            return list(self.items.values())


def make_handler(queue):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, status, body, kind="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def _local(self):
            # Stops other websites open in the same browser from reaching the demo.
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            return host in ("127.0.0.1", "localhost")

        def do_GET(self):
            if not self._local():
                return self._send(403, {"error": "Local use only."})
            if self.path in FILES:
                name, kind = FILES[self.path]
                return self._send(200, (ROOT / "web" / name).read_bytes(), kind)
            if self.path == "/api/queue":
                return self._send(200, {"items": queue.all(), "categories": CATEGORIES})
            self._send(404, {"error": "Not found."})

        def do_POST(self):
            try:
                if not self._local():
                    raise Problem(403, "Local use only.")
                if (self.headers.get("Content-Type") or "").split(";")[0] != "application/json":
                    raise Problem(415, "Send JSON.")
                try:
                    length = int(self.headers.get("Content-Length") or 0)
                except ValueError:
                    raise Problem(400, "Bad length.")
                if not 0 <= length <= MAX_BODY:
                    raise Problem(413, "That is too long for the demo.")
                try:
                    body = json.loads(self.rfile.read(length) or b"{}")
                except ValueError:
                    raise Problem(400, "Could not read that.")
                if not isinstance(body, dict):
                    raise Problem(400, "Could not read that.")
                parts = self.path.strip("/").split("/")
                if parts == ["api", "messages"]:
                    ids = queue.add(str(body.get("text", "")), str(body.get("sender", ""))[:60], str(body.get("time", ""))[:5])
                    return self._send(201, {"ids": ids})
                if parts == ["api", "reset"]:
                    queue.reset()
                    return self._send(200, {"ok": True})
                if len(parts) == 4 and parts[:2] == ["api", "items"] and parts[2].isdecimal():
                    return self._send(200, queue.act(int(parts[2]), parts[3], body))
                raise Problem(404, "Not found.")
            except Problem as p:
                self.close_connection = True
                self._send(p.status, {"error": str(p)})

    return Handler


def make_server(port=8000, classifier=None):
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(Queue(classifier)))


def main(classifier=None):
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    try:
        server = make_server(port, classifier)
    except OSError:
        sys.exit(f"Port {port} is busy. Try another one, for example {port + 1}, after the command.")
    print(f"Order triage demo: http://127.0.0.1:{port}\nPress Ctrl and C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
