import os
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests

COOKIE_FILE = "cookies.txt"


def read_cookies(filepath: str = COOKIE_FILE) -> str:
    """cookies.txt (या fallback के रूप में cookie.txt) से cookie string पढ़ता है।"""
    target_path = filepath
    if not os.path.exists(target_path) and os.path.exists("cookie.txt"):
        target_path = "cookie.txt"

    if not os.path.exists(target_path):
        print(f"Warning: '{filepath}' नहीं मिली। खाली cookie के साथ आगे बढ़ रहे हैं।")
        return ""

    with open(target_path, "r", encoding="utf-8") as f:
        return f.read().strip()


def send_post_request(url: str, payload: dict, cookie_value: str = "") -> None:
    """दिए गए URL पर HTTP POST रिक्वेस्ट भेजता है।"""
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/json",
    }
    if cookie_value:
        headers["Cookie"] = cookie_value

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        print("Status Code:", response.status_code)
        print("Response:", response.text[:500])
    except requests.RequestException as e:
        print("Request Error:", e)


class SimplePostHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"status": "ok", "service": "running"}')

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8", errors="replace")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        response_msg = f'{{"status": "received", "bytes": {len(body)}}}'
        self.wfile.write(response_msg.encode("utf-8"))

    def log_message(self, format, *args):
        # अतिरिक्त console noise कम रखने के लिए
        return


def run_server(port: int = 8000) -> None:
    """बैकग्राउंड थ्रेड में लोकल HTTP सर्वर चलाता है।"""
    server = HTTPServer(("0.0.0.0", port), SimplePostHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"Server running on http://0.0.0.0:{port}")


if __name__ == "__main__":
    # 1. Render के PORT env variable (या डिफ़ॉल्ट 8000) पर सर्वर शुरू करें
    port = int(os.environ.get("PORT", "8000"))
    run_server(port=port)

    # 2. Cookies पढ़ें
    cookie_data = read_cookies(COOKIE_FILE)

    # 3. अपनी असली target URL और payload डालें
    target_url = os.environ.get("TARGET_URL", "https://httpbin.org/post")
    sample_payload = {"message": "hello"}

    if target_url:
        send_post_request(target_url, sample_payload, cookie_data)

    # 4. Process को चालू रखें ताकि Render Web Service exit न करे
    while True:
        time.sleep(60)
