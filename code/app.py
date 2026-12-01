"""Transport layer — tiny stdlib HTTP server. Binds 127.0.0.1 only.

GET  /                  -> demo HTML form
GET  /health            -> {"status":"ok"}
POST /api/appointment   -> JSON decision (200 accepted/rejected; 400 on bad body)
"""
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from rules import decide

HOST = "127.0.0.1"
PORT = int(os.environ.get("A6_PORT", "8120"))
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "index.html")
MAX_BODY = 10_000  # bytes; reject larger bodies (DoS guard)

_BAD = {"status": "rejected", "errors": ["bad_request"], "message": "Invalid request body."}


class Handler(BaseHTTPRequestHandler):
    server_version = "a6code/1.0"
    timeout = 10  # per-connection socket timeout (slow-client / slowloris guard)

    def version_string(self):
        return self.server_version  # do not leak the Python version

    def _send(self, code, obj, ctype="application/json; charset=utf-8"):
        body = obj if isinstance(obj, (bytes, bytearray)) else json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            try:
                with open(STATIC, "rb") as fh:
                    self._send(200, fh.read(), "text/html; charset=utf-8")
            except OSError:
                self._send(404, {"error": "not found"})
        elif self.path == "/health":
            self._send(200, {"status": "ok"})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/appointment":
            self._send(404, {"error": "not found"})
            return
        cl = self.headers.get("Content-Length") or ""
        if not re.fullmatch(r"\d+", cl):  # strict: no "+1", "1_0", whitespace, chunked
            self._send(400, _BAD)
            return
        length = int(cl)
        if length <= 0 or length > MAX_BODY:
            self._send(400, _BAD)
            return
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:  # ValueError, UnicodeDecodeError, RecursionError, ...
            self._send(400, _BAD)
            return
        if not isinstance(data, dict):
            self._send(400, _BAD)
            return
        try:
            result = decide(data)
        except Exception:  # never leak a traceback / drop the connection
            self._send(500, {"status": "rejected", "errors": ["server_error"],
                             "message": "Internal error."})
            return
        self._send(200, result)

    def log_message(self, *args):
        pass  # quiet


def main():
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print("appointment validator (code) on http://%s:%d" % (HOST, PORT))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.shutdown()


if __name__ == "__main__":
    main()
