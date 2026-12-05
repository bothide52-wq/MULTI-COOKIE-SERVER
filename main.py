
import os
import time
import requests

def send_web_request():
    # convo.txt से UID / convo ID पढ़ना
    if not os.path.exists("convo.txt"):
        print("[!] convo.txt फ़ाइल नहीं मिली।")
        return
    
    with open("convo.txt", "r", encoding="utf-8") as f:
        convo_id = f.read().strip()

    # cookies.txt से कुकीज़ पढ़ना
    if not os.path.exists("cookies.txt"):
        print("[!] cookies.txt फ़ाइल नहीं मिली।")
        return

    with open("cookies.txt", "r", encoding="utf-8") as f:
        cookie_string = f.read().strip()

    if not convo_id or not cookie_string:
        print("[!] convo.txt या cookies.txt में डेटा खाली है।")
        return

    # HTTP Session तैयार करना
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Content-Type": "application/x-www-form-urlencoded",
        "Cookie": cookie_string
    })

    # अपना कस्टम या टेस्ट वेब एंडपॉइंट यहाँ डालें
    target_url = "https://httpbin.org/post"

    payload = {
        "recipient_id": convo_id,
        "message": "Test Message"
    }

    try:
        response = session.post(target_url, data=payload, timeout=15)
        print(f"Status Code: {response.status_code}")
        print("Response Snippet:", response.text[:200])
    except requests.RequestException as e:
        print(f"[!] Request Fail: {e}")

if __name__ == "__main__":
    send_web_request()
