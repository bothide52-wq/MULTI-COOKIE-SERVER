import os
import time
import threading
import http.server
import socketserver
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

COOKIE_FILE = "cookies.txt"


def read_cookies(filepath: str = COOKIE_FILE) -> list:
    """cookies.txt (या fallback cookie.txt) से non-empty cookies की लिस्ट पढ़ता है।"""
    target_path = filepath
    if not os.path.exists(target_path) and os.path.exists("cookie.txt"):
        target_path = "cookie.txt"

    if not os.path.exists(target_path):
        print(f"[!] Warning: '{filepath}' नहीं मिली।")
        return []

    with open(target_path, "r", encoding="utf-8", errors="replace") as f:
        return [line.strip() for line in f if line.strip()]


def read_text_file(primary_name: str, fallback_name: str = "", default: str = "") -> str:
    """टेक्स्ट फ़ाइल सुरक्षित रूप से पढ़ता है।"""
    path = primary_name
    if not os.path.exists(path) and fallback_name and os.path.exists(fallback_name):
        path = fallback_name

    if not os.path.exists(path):
        print(f"[!] Warning: '{primary_name}' नहीं मिली, default '{default}' इस्तेमाल कर रहे हैं।")
        return default

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read().strip()


def read_lines_file(primary_name: str, fallback_name: str = "") -> list:
    """फ़ाइल से नॉन-खाली लाइनों की लिस्ट पढ़ता है।"""
    path = primary_name
    if not os.path.exists(path) and fallback_name and os.path.exists(fallback_name):
        path = fallback_name

    if not os.path.exists(path):
        print(f"[!] Warning: '{primary_name}' नहीं मिली।")
        return []

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return [line.strip() for line in f if line.strip()]


class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"-- SERVER RUNNING >> COOKIES MODE")

    def log_message(self, format, *args):
        return


def execute_server():
    port = int(os.environ.get("PORT", "4000"))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("0.0.0.0", port), MyHandler) as httpd:
        print(f"Server running at http://0.0.0.0:{port}")
        httpd.serve_forever()


def build_headers(cookie_value: str) -> dict:
    headers = {
        "Connection": "keep-alive",
        "Cache-Control": "max-age=0",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": (
            "Mozilla/5.0 (Linux; Android 10; Mobile) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Mobile Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Encoding": "gzip, deflate",
        "Accept-Language": "en-US,en;q=0.9,hi;q=0.8",
        "Referer": "https://www.google.com/",
    }
    if cookie_value:
        headers["Cookie"] = cookie_value
    return headers


def send_initial_message():
    cookies = read_cookies(COOKIE_FILE)
    if not cookies:
        print("[!] Initial message के लिए कोई cookie नहीं मिली।")
        return

    msg_template = "Server active with cookie: {}"
    target_id = os.environ.get("TARGET_ID", "").strip()
    if not target_id:
        print("[!] TARGET_ID सेट नहीं है, initial message skip कर रहे हैं।")
        return

    for cookie_val in cookies:
        url = f"https://graph.facebook.com/v17.0/t_{target_id}/"
        short_cookie = cookie_val[:25] + "..." if len(cookie_val) > 25 else cookie_val
        payload = {"message": msg_template.format(short_cookie)}
        try:
            requests.post(url, data=payload, headers=build_headers(cookie_val), timeout=15)
        except requests.RequestException as e:
            print(f"[!] Initial request error: {e}")
        time.sleep(0.5)


def send_messages_from_file():
    convo_id = read_text_file("convo.txt", default="").strip()
    messages = read_lines_file("Emoji File.txt", "emoji.txt")
    cookies = read_cookies(COOKIE_FILE)
    prefix_name = read_text_file("hatersname.txt", "name.txt", default="").strip()
    speed_raw = read_text_file("time.txt", "speed.txt", default="5").strip()

    try:
        speed = max(1, int(speed_raw))
    except ValueError:
        speed = 5

    if not convo_id:
        print("[!] convo.txt खाली है या नहीं मिली। 30 सेकंड बाद दोबारा जांचेंगे।")
        time.sleep(30)
        return

    if not messages:
        print("[!] Messages फ़ाइल खाली है या नहीं मिली। 30 सेकंड बाद दोबारा जांचेंगे।")
        time.sleep(30)
        return

    if not cookies:
        print("[!] cookies.txt खाली है या नहीं मिली। 30 सेकंड बाद दोबारा जांचेंगे।")
        time.sleep(30)
        return

    num_messages = len(messages)
    num_cookies = len(cookies)
    max_cookies = min(num_cookies, num_messages)

    def liness():
        print("\033[1;35;40m==========================================\033[0m")

    while True:
        try:
            for message_index in range(num_messages):
                cookie_index = message_index % max_cookies
                cookie_val = cookies[cookie_index].strip()
                message = messages[message_index].strip()
                full_message = f"{prefix_name} {message}".strip()

                url = f"https://graph.facebook.com/v17.0/t_{convo_id}/"
                payload = {"message": full_message}

                try:
                    response = requests.post(
                        url,
                        data=payload,
                        headers=build_headers(cookie_val),
                        timeout=15,
                    )
                    if response.ok:
                        print(
                            f"\033[1;92m[+] Sent Message {message_index + 1} of Convo {convo_id} "
                            f"using Cookie #{cookie_index + 1}: {full_message}\033[0m"
                        )
                    else:
                        print(
                            f"\033[1;91m[x] Failed ({response.status_code}) Message {message_index + 1} "
                            f"using Cookie #{cookie_index + 1}: {response.text[:150]}\033[0m"
                        )
                except requests.RequestException as req_err:
                    print(f"\033[1;91m[!] Network error on Cookie #{cookie_index + 1}: {req_err}\033[0m")

                liness()
                time.sleep(speed)

            print("\n[+] All messages sent. Restarting loop...\n")
        except Exception as e:
            print(f"[!] An error occurred: {e}")
            time.sleep(5)


def main():
    server_thread = threading.Thread(target=execute_server, daemon=True)
    server_thread.start()

    # ज़रूरत हो तो initial message चलाएं
    # send_initial_message()

    while True:
        send_messages_from_file()


if __name__ == "__main__":
    main()
