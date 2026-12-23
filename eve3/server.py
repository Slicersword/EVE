"""M01 - local web server (Python standard library only): the face, a control page and a small JSON API.

Default: listens on 127.0.0.1 only. If the owner sets network.host to 0.0.0.0 the home LAN can reach it.
The HTML pages, their scripts, styles and sounds are public; status from another device, audio priority
and every command need the token.
"""
from __future__ import annotations
import hmac, ipaddress, json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zipfile import ZipFile
from .expressions import CLIPS, WEB
from urllib.parse import parse_qs, urlparse

MAX_BODY = 4096
MAX_HOME_BODY = 32768
PAGES = {"/": "face.html", "/control": "control.html", "/expressions": "expressions.html", "/home": "home.html"}
EXPRESSION_ASSETS = {
    "/home.css": ("home.css", "text/css"),
    "/home.js": ("home.js", "text/javascript"),
    "/eve-face.css": ("eve-face.css", "text/css"),
    "/eve-face.js": ("eve-face.js", "text/javascript"),
    "/eva-face-art.js": ("eva-face-art.js", "text/javascript"),
    "/expression-audio.js": ("expression-audio.js", "text/javascript"),
    "/expression-assets.json": ("expressions.json", "application/json"),
}


def host_allowed(host_header: str) -> bool:
    """Blocks DNS-rebinding: the browser must be addressing this Pi by IP, localhost or *.local."""
    host = (host_header or "").rsplit(":", 1)[0].strip("[]").lower()
    if host in ("localhost",) or host.endswith(".local"):
        return True
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def make_handler(runtime):
    class Handler(BaseHTTPRequestHandler):
        server_version = "EVE"
        sys_version = ""
        protocol_version = "HTTP/1.1"
        timeout = 15                                     # drop idle or stalled connections

        def log_message(self, *args):                    # no access log: nothing private ends up on disk
            pass

        def _send(self, code, body: bytes, ctype="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", ctype if ctype.startswith("audio/") else ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            if self.close_connection:
                self.send_header("Connection", "close")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Security-Policy", "default-src 'self' 'unsafe-inline'; connect-src 'self'; media-src 'self' blob:")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, code, obj):
            self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

        def _local(self) -> bool:
            return self.client_address[0] in ("127.0.0.1", "::1")

        def _token_ok(self, query=None) -> bool:
            given = self.headers.get("X-EVE-Token") or ((query or {}).get("t") or [""])[0]
            return isinstance(given, str) and hmac.compare_digest(given.encode(), runtime.token.encode())

        def do_GET(self):
            if not host_allowed(self.headers.get("Host", "")):
                return self._json(403, {"ok": False, "message": "bad host"})
            url = urlparse(self.path)
            if url.path in PAGES:
                return self._send(200, (WEB / PAGES[url.path]).read_bytes(), "text/html")
            if url.path in EXPRESSION_ASSETS:
                file, mime = EXPRESSION_ASSETS[url.path]
                return self._send(200, (WEB / file).read_bytes(), mime)
            if url.path.startswith("/sfx/"):
                name = url.path.removeprefix("/sfx/")
                if name.endswith(".wav") and name[:-4] in CLIPS:
                    with ZipFile(WEB / "expression-sounds.zip") as pack:
                        return self._send(200, pack.read(name), "audio/wav")
            if url.path == "/api/audio-priority":
                if not self._token_ok():
                    return self._json(401, {"ok": False, "message": "token required"})
                return self._json(200, runtime.audio_priority())
            if url.path == "/api/status":
                if not (self._local() or self._token_ok(parse_qs(url.query))):
                    return self._json(401, {"ok": False, "message": "token required"})
                return self._json(200, runtime.status())
            self._json(404, {"ok": False, "message": "not found"})

        def _read_body(self):
            """Consume the body before any reply, so a refusal cannot corrupt the next request."""
            try:
                length = int(self.headers.get("Content-Length", ""))
            except ValueError:
                length = None
            if length is None or not 0 <= length <= MAX_HOME_BODY or self.headers.get("Transfer-Encoding"):
                self.close_connection = True
                return length, b""
            return length, self.rfile.read(length)

        def do_POST(self):
            length, raw = self._read_body()
            if not host_allowed(self.headers.get("Host", "")):
                return self._json(403, {"ok": False, "message": "bad host"})
            path = urlparse(self.path).path
            if path not in ("/api/command", "/api/home-command"):
                return self._json(404, {"ok": False, "message": "not found"})
            if not self._token_ok():
                return self._json(401, {"ok": False, "message": "token required"})
            if length is None:
                return self._json(411, {"ok": False, "message": "length required"})
            limit = MAX_HOME_BODY if path == "/api/home-command" else MAX_BODY
            if not 0 < length <= limit:
                return self._json(413, {"ok": False, "message": "request too large"})
            try:
                body = json.loads(raw.decode("utf-8"))
                name, args = body["name"], body.get("args", {})
            except (ValueError, KeyError, TypeError, UnicodeError):
                return self._json(400, {"ok": False, "message": "bad JSON"})
            if path == "/api/home-command" and (not isinstance(name, str) or not name.startswith("home.")):
                return self._json(400, {"ok": False, "message": "home command required"})
            try:
                ok, message = runtime.execute(name, args, source="owner")
            except Exception as exc:                      # answer instead of dropping the connection
                return self._json(500, {"ok": False, "message": f"internal error: {type(exc).__name__}"})
            self._json(200, {"ok": bool(ok), "message": message})

    return Handler


def serve(runtime, host: str, port: int) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), make_handler(runtime))
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, name="eve3-http", daemon=True).start()
    return server
