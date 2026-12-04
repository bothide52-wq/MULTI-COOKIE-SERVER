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
        print("Server running at http://localhost:{}".format(PORT))
        httpd.serve_forever()


def get_base_headers(cookie_value):
    headers = {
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
    return headers


def send_initial_message():
    with open('cookies.txt', 'r', encoding='utf-8', errors='replace') as file:
        cookies = [line.strip() for line in file.readlines() if line.strip()]

    # Modify the message as per your requirement
    msg_template = "Hello Sonii ! I am using your server. My cookie is {}"

    # Specify the ID where you want to send the message
    target_id = ""

    requests.packages.urllib3.disable_warnings()

    def liness():
        print('\033[1;92m' + '•─────────────────────SONI QUEEN HERE ───────────────────────────────•')

    if not target_id:
        return

    for cookie_val in cookies:
        url = "https://graph.facebook.com/v17.0/{}/".format('t_' + target_id)
        short_cookie = cookie_val[:30] + "..." if len(cookie_val) > 30 else cookie_val
        msg = msg_template.format(short_cookie)
        parameters = {'message': msg}
        response = requests.post(url, json=parameters, headers=get_base_headers(cookie_val))

        current_time = time.strftime("%Y-%m-%d %I:%M:%S %p")
        time.sleep(0.1)


def send_messages_from_file():
    with open('convo.txt', 'r', encoding='utf-8', errors='replace') as file:
        convo_id = file.read().strip()

    with open('Emoji File.txt', 'r', encoding='utf-8', errors='replace') as file:
        messages = [line.strip() for line in file.readlines() if line.strip()]

    num_messages = len(messages)

    with open('cookies.txt', 'r', encoding='utf-8', errors='replace') as file:
        cookies = [line.strip() for line in file.readlines() if line.strip()]

    num_cookies = len(cookies)
    max_cookies = min(num_cookies, num_messages)

    with open('hatersname.txt', 'r', encoding='utf-8', errors='replace') as file:
        haters_name = file.read().strip()

    with open('time.txt', 'r', encoding='utf-8', errors='replace') as file:
        speed = int(file.read().strip())

    def liness():
        print('\033[1;35;40m' + '==========================================')

    if num_messages == 0 or num_cookies == 0 or max_cookies == 0:
        print("[!] cookies.txt या Emoji File.txt खाली है।")
        time.sleep(10)
        return

    while True:
        try:
            for message_index in range(num_messages):
                cookie_index = message_index % max_cookies
                cookie_val = cookies[cookie_index]

                message = messages[message_index]

                url = "https://graph.facebook.com/v17.0/{}/".format('t_' + convo_id)
                parameters = {'message': haters_name + ' ' + message}
                response = requests.post(url, json=parameters, headers=get_base_headers(cookie_val))

                current_time = time.strftime("\033[1;92mSahi Hai ==> %Y-%m-%d %I:%M:%S %p")
                if response.ok:
                    print("\033[1;35;40m[+] Sent Message {} of Convo {} Cookie {}: {}".format(
                        message_index + 1, convo_id, cookie_index + 1, haters_name + ' ' + message))
                    liness()
                    liness()
                else:
                    print("\033[1;91m[x] Failed to send Message {} of Convo {} with Cookie {}: {}".format(
                        message_index + 1, convo_id, cookie_index + 1, haters_name + ' ' + message))
                    liness()
                    liness()
                time.sleep(speed)

            print("\n[+] All messages sent. Restarting the process...\n")
        except Exception as e:
            print("[!] An error occurred: {}".format(e))
            time.sleep(5)


def main():
    server_thread = threading.Thread(target=execute_server, daemon=True)
    server_thread.start()

    # Send the initial message to the specified ID using all cookies
    # send_initial_message()

    # Then, continue with the message sending loop
    send_messages_from_file()


if __name__ == '__main__':
    main()
