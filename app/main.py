import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SECRETS_DIR = Path(os.environ.get("SECRETS_DIR", "/etc/app-secrets"))
PORT = int(os.environ.get("PORT", "8080"))


def mask(value: str) -> str:
    if len(value) <= 4:
        return "****"
    return f"{value[:2]}****{value[-2:]}"


def read_secrets() -> dict:
    result = {}
    if not SECRETS_DIR.is_dir():
        return result
    for entry in sorted(SECRETS_DIR.iterdir()):
        if entry.name.startswith("..") or not entry.is_file():
            continue
        if entry.name == "_raw":
            continue
        result[entry.name] = mask(entry.read_text().strip())
    return result


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: dict) -> None:
        payload = json.dumps(body, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        if self.path == "/healthz":
            self._send(200, {"status": "ok"})
            return
        if self.path == "/":
            secrets = read_secrets()
            self._send(
                200 if secrets else 503,
                {
                    "secrets_dir": str(SECRETS_DIR),
                    "keys": secrets,
                    "read_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            return
        self._send(404, {"error": "not found"})

    def log_message(self, fmt: str, *args) -> None:
        print(f"{self.address_string()} {fmt % args}", flush=True)


if __name__ == "__main__":
    print(f"listening on :{PORT}, reading {SECRETS_DIR}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
