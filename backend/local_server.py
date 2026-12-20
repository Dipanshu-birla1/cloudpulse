"""Zero-dependency local dev server to demo CloudPulse live in the browser."""
import json
import uuid
import time
import urllib.request
from datetime import datetime, timezone
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

MONITORS = [
    {"id": "aws-01", "name": "AWS Status", "url": "https://aws.amazon.com", "status": "UP", "status_code": 200, "latency_ms": "142.5", "last_checked": datetime.now(timezone.utc).isoformat()},
    {"id": "gh-02", "name": "GitHub API", "url": "https://api.github.com", "status": "UP", "status_code": 200, "latency_ms": "188.2", "last_checked": datetime.now(timezone.utc).isoformat()},
]

def ping_url(url: str) -> dict:
    start = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CloudPulse/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            return {"status": "UP", "status_code": resp.status, "latency_ms": str(round((time.perf_counter() - start) * 1000, 1))}
    except Exception:
        return {"status": "DOWN", "status_code": 0, "latency_ms": str(round((time.perf_counter() - start) * 1000, 1))}

class Handler(SimpleHTTPRequestHandler):
    def _send_json(self, data, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        if self.path == "/api/monitors":
            return self._send_json(MONITORS)
        if self.path == "/api/check-all":
            for m in MONITORS:
                m.update(ping_url(m["url"]))
                m["last_checked"] = datetime.now(timezone.utc).isoformat()
            return self._send_json(MONITORS)
        if self.path in ("/", "/index.html"):
            html = Path("frontend/index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(html)
            return
        self.send_error(404)

    def do_POST(self):
        if self.path == "/api/monitors":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or "{}")
            url = body.get("url", "").strip()
            res = ping_url(url)
            item = {"id": str(uuid.uuid4())[:8], "name": body.get("name") or url, "url": url, **res, "last_checked": datetime.now(timezone.utc).isoformat()}
            MONITORS.append(item)
            return self._send_json(item, 201)

    def do_DELETE(self):
        if self.path.startswith("/api/monitors/"):
            mid = self.path.split("/")[-1]
            global MONITORS
            MONITORS = [m for m in MONITORS if m["id"] != mid]
            return self._send_json({"deleted": mid})

if __name__ == "__main__":
    print("CloudPulse running at http://localhost:8000")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
