import os
import sys
import time
import json
import random
import threading
import subprocess
import http.server
import socketserver
from platform import system
import requests


class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b"-- SERVER RUNNING>>SONI")

    def log_message(self, format, *args):
        return


def execute_server():
    PORT = int(os.environ.get("PORT", 4000))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), MyHandler) as httpd:
        print("Server running at http://localhost:{}".format(PORT), flush=True)
        httpd.serve_forever()


def get_base_headers(cookie_value):
    return {
        'Connection': 'keep-alive',
        'Cache-Control': 'max-age=0',
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Linux; Android 8.0.0; Samsung Galaxy S9 Build/OPR6.170623.017; wv) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.125 Mobile Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'Accept-Encoding': 'gzip, deflate',
        'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8',
        'referer': 'www.google.com',
        'Cookie': cookie_value
    }


def load_lines(filename):
    if not os.path.exists(filename):
        print(f"[!] File not found: {filename}", flush=True)
        return []
    with open(filename, 'r', encoding='utf-8', errors='replace') as f:
        return [line.strip() for line in f.readlines() if line.strip()]


def send_messages_from_file():
    convo_id = ""
    if os.path.exists('convo.txt'):
        with open('convo.txt', 'r', encoding='utf-8', errors='replace') as file:
            convo_id = file.read().strip()

    messages = load_lines('Emoji File.txt')
    cookies = load_lines('cookies.txt')

    haters_name = ""
    if os.path.exists('hatersname.txt'):
        with open('hatersname.txt', 'r', encoding='utf-8', errors='replace') as file:
            haters_name = file.read().strip()

    speed = 5
    if os.path.exists('time.txt'):
        with open('time.txt', 'r', encoding='utf-8', errors='replace') as file:
            raw_speed = file.read().strip()
            if raw_speed.isdigit():
                speed = max(1, int(raw_speed))

    print(
        f"[INFO] convo_id={convo_id!r} | cookies={len(cookies)} | messages={len(messages)} | speed={speed}",
        flush=True
    )

    if not convo_id or not cookies or not messages:
        print("[!] convo.txt, cookies.txt या Emoji File.txt में से कोई खाली या missing है।", flush=True)
        time.sleep(15)
        return

    def liness():
        print('\033[1;35;40m==========================================', flush=True)

    while True:
        try:
            for message_index, message in enumerate(messages):
                cookie_index = message_index % len(cookies)
                cookie_val = cookies[cookie_index]
                full_text = f"{haters_name} {message}".strip()

                url = f"https://graph.facebook.com/v17.0/t_{convo_id}/"
                parameters = {'message': full_text}

                response = requests.post(
                    url,
                    json=parameters,
                    headers=get_base_headers(cookie_val),
                    timeout=15
                )

                if response.ok:
                    print(
                        f"\033[1;92m[+] Sent Message {message_index + 1} of Convo {convo_id} "
                        f"Cookie {cookie_index + 1}: {full_text}",
                        flush=True
                    )
                else:
                    print(
                        f"\033[1;91m[x] Failed ({response.status_code}) Message {message_index + 1} "
                        f"with Cookie {cookie_index + 1}: {response.text[:200]}",
                        flush=True
                    )
                liness()
                time.sleep(speed)

            print("\n[+] All messages sent. Restarting the process...\n", flush=True)
        except Exception as e:
            print(f"[!] An error occurred: {e}", flush=True)
            time.sleep(5)


def main():
    server_thread = threading.Thread(target=execute_server, daemon=True)
    server_thread.start()
    send_messages_from_file()


if __name__ == '__main__':
    main()
              
