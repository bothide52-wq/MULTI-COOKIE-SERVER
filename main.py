
import os
import time
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(b'{"status": "ok", "service": "running"}')

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        _ = self.rfile.read(length)
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(b'{"status": "received"}')

    def log_message(self, format, *args):
        return


def start_web_server():
    port = int(os.environ.get("PORT", "8000"))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"[INFO] Web server running on port {port}", flush=True)


def read_file_text(filename: str) -> str:
    if not os.path.exists(filename):
        print(f"[!] Missing file: {filename}", flush=True)
        return ""
    with open(filename, "r", encoding="utf-8", errors="replace") as f:
        return f.read().strip()


def send_once():
    convo_id = read_file_text("convo.txt")
    cookie_str = read_file_text("cookies.txt")
    target_url = os.environ.get("TARGET_URL", "https://httpbin.org/post").strip()

    if not convo_id or not cookie_str or not target_url:
        print("[!] convo.txt, cookies.txt या TARGET_URL खाली/missing है।", flush=True)
        return

    session = requests.Session()
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Linux; Android 10; Mobile) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Mobile Safari/537.36"
        ),
        "Content-Type": "application/x-www-form-urlencoded",
        "Cookie": cookie_str,
    })

    payload = {
        "convo_id": convo_id,
        "message": "Test message",
    }

    try:
        resp = session.post(target_url, data=payload, timeout=15)
        print(f"[INFO] Status Code: {resp.status_code}", flush=True)
        print(f"[INFO] Response Snippet: {resp.text[:300]}", flush=True)
    except requests.RequestException as e:
        print(f"[!] Request Error: {e}", flush=True)


if __name__ == "__main__":
    start_web_server()
    send_once()

    # Process को चालू रखें ताकि Render पर 'Application exited early' न आए
    while True:
        time.sleep(60)
