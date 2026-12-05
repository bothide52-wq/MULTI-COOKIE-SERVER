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


def read_text_file(filename: str, default: str = "") -> str:
    if not os.path.exists(filename):
        print(f"[!] Missing file: {filename}", flush=True)
        return default
    with open(filename, "r", encoding="utf-8", errors="replace") as f:
        return f.read().strip()


def read_lines_file(filename: str) -> list:
    if not os.path.exists(filename):
        print(f"[!] Missing file: {filename}", flush=True)
        return []
    with open(filename, "r", encoding="utf-8", errors="replace") as f:
        return [line.strip() for line in f.readlines() if line.strip()]


def build_session(cookie_str: str) -> requests.Session:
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
    for part in cookie_str.split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            session.cookies.set(k.strip(), v.strip())
    return session


def run_message_loop():
    target_url = os.environ.get("TARGET_URL", "https://httpbin.org/post").strip()

    while True:
        convo_id = read_text_file("convo.txt")
        prefix_name = read_text_file("hatersname.txt")
        raw_speed = read_text_file("time.txt", "5")
        speed = max(1, int(raw_speed)) if raw_speed.isdigit() else 5

        cookies = read_lines_file("cookies.txt")
        messages = read_lines_file("Emoji File.txt")

        print(
            f"[INFO] target_url={target_url!r} | convo_id={convo_id!r} | "
            f"cookies={len(cookies)} | messages={len(messages)} | speed={speed}s",
            flush=True,
        )

        if not target_url or not convo_id or not cookies or not messages:
            print("[!] TARGET_URL, convo.txt, cookies.txt या Emoji File.txt में से कुछ खाली है। 15s बाद retry होगा।", flush=True)
            time.sleep(15)
            continue

        sessions = [build_session(c) for c in cookies]

        try:
            for idx, msg in enumerate(messages):
                s_idx = idx % len(sessions)
                session = sessions[s_idx]
                full_text = f"{prefix_name} {msg}".strip()

                payload = {
                    "convo_id": convo_id,
                    "message": full_text,
                }

                try:
                    resp = session.post(target_url, data=payload, timeout=15)
                    print(
                        f"[{'+' if resp.ok else 'x'}] #{idx + 1}/{len(messages)} "
                        f"(Cookie #{s_idx + 1}, Status {resp.status_code}): {full_text}",
                        flush=True,
                    )
                except requests.RequestException as e:
                    print(f"[!] Request Error (#{idx + 1}, Cookie #{s_idx + 1}): {e}", flush=True)

                time.sleep(speed)

            print("[INFO] एक पूरा चक्र (cycle) पूरा हुआ, दोबारा शुरू कर रहे हैं...", flush=True)
        except Exception as e:
            print(f"[!] Loop Error: {e}", flush=True)
            time.sleep(5)


if __name__ == "__main__":
    start_web_server()
    run_message_loop()
          
