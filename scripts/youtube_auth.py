#!/usr/bin/env python3
"""One-time: obtain a YouTube refresh token for auto-upload.

Before running:
  1. Google Cloud project -> APIs & Services -> OAuth consent screen
     (External, add your own Gmail as a test user, then PUBLISH the app so the
     refresh token does not expire after 7 days).
  2. Credentials -> Create credentials -> OAuth client ID -> Desktop app.
  3. Run:  python scripts/youtube_auth.py   (paste client ID + secret when asked)
"""
import http.server
import json
import socketserver
import threading
import urllib.parse
import urllib.request
import webbrowser

SCOPE = "https://www.googleapis.com/auth/youtube.upload"
PORT = 8765
REDIRECT = f"http://localhost:{PORT}/"


def main():
    cid = input("Client ID: ").strip()
    secret = input("Client secret: ").strip()

    auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cid, "redirect_uri": REDIRECT, "response_type": "code",
        "scope": SCOPE, "access_type": "offline", "prompt": "consent",
    })

    result = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(q)
            if "code" in params:
                result["code"] = params["code"][0]
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(b"<h3>Done. You can close this tab.</h3>")
            else:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"<h3>No code in callback. Check the URL.</h3>")
                result["error"] = str(params)

        def log_message(self, *a):
            pass

    srv = socketserver.TCPServer(("localhost", PORT), H)
    threading.Thread(target=srv.handle_request, daemon=True).start()
    print("Opening browser... if it doesn't open, paste this URL manually:\n" + auth_url)
    try:
        webbrowser.open(auth_url)
    except Exception:
        pass
    while "code" not in result and "error" not in result:
        pass
    srv.server_close()
    if "code" not in result:
        print("Auth error:", result.get("error"))
        return

    data = urllib.parse.urlencode({
        "code": result["code"], "client_id": cid, "client_secret": secret,
        "redirect_uri": REDIRECT, "grant_type": "authorization_code",
    }).encode()
    with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data)) as r:
        tok = json.loads(r.read())

    print("\n=== SAVE THESE (GitHub repo Settings -> Secrets and variables -> Actions) ===")
    print("YOUTUBE_CLIENT_ID    =", cid)
    print("YOUTUBE_CLIENT_SECRET=", secret)
    print("YOUTUBE_REFRESH_TOKEN=", tok.get("refresh_token", "(none - revoke app access and retry)"))
    # also write locally for local uploads
    try:
        with open(".env", "a", encoding="utf-8") as f:
            f.write(f"\nYOUTUBE_CLIENT_ID={cid}\nYOUTUBE_CLIENT_SECRET={secret}\n"
                    f"YOUTUBE_REFRESH_TOKEN={tok.get('refresh_token','')}\n")
        print("\nAlso appended to .env for local use.")
    except OSError:
        pass


if __name__ == "__main__":
    main()
