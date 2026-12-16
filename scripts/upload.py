#!/usr/bin/env python3
"""Upload rendered Shorts to YouTube. Requires OAuth:
YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN.
State is kept in data/uploaded.json so nothing is uploaded twice.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
TXT = ROOT / "scripts-text"
STATE = ROOT / "data" / "uploaded.json"
TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


def env(name):
    v = os.environ.get(name, "").strip()
    if v:
        return v
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith(name + "="):
                return line.split("=", 1)[1].strip().strip("\"'")
    return ""


def access_token():
    cid, secret, refresh = env("YOUTUBE_CLIENT_ID"), env("YOUTUBE_CLIENT_SECRET"), env("YOUTUBE_REFRESH_TOKEN")
    if not (cid and secret and refresh):
        die("Missing YOUTUBE_CLIENT_ID / YOUTUBE_CLIENT_SECRET / YOUTUBE_REFRESH_TOKEN.")
    data = urllib.parse.urlencode({
        "client_id": cid, "client_secret": secret,
        "refresh_token": refresh, "grant_type": "refresh_token",
    }).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(TOKEN_URL, data=data), timeout=30) as r:
            return json.loads(r.read())["access_token"]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        die(f"Token refresh failed ({e.code}): {body[:400]}\n"
            "Re-run scripts/youtube_auth.py to get a fresh refresh token.")


def script_meta(mp4_name):
    txt = TXT / (mp4_name + ".txt")
    meta, body = {}, []
    if txt.exists():
        for line in txt.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            m = re.match(r"^#\s*([A-Za-z][\w-]*)\s*:\s*(.+)$", s)
            if m:
                meta[m.group(1).lower()] = m.group(2).strip()
                continue
            if not s.startswith("#") and s:
                body.append(s)
    title = meta.get("title") or re.sub(r"^\d+-", "", mp4_name).replace("-", " ").title()
    title = title[:95]
    desc = meta.get("desc") or " ".join(body)
    desc = (desc[:3800] + "\n\n#shorts #tech #pc #stickman #animation").strip()
    tags = [t.strip() for t in meta.get("tags", "shorts,tech,pc,stickman,animation").split(",") if t.strip()]
    return title, desc, tags[:15]


def upload_one(path: Path, token: str, privacy: str, category: str = "28") -> str:
    title, desc, tags = script_meta(path.stem)
    meta = {
        "snippet": {"title": title, "description": desc, "tags": tags, "categoryId": category},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
    }
    raw = json.dumps(meta).encode()
    size = path.stat().st_size
    req = urllib.request.Request(
        UPLOAD_URL + "?uploadType=resumable&part=snippet,status",
        data=raw,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/mp4",
            "X-Upload-Content-Length": str(size),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            loc = r.headers.get("Location")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        if "quotaExceeded" in body or e.code == 403:
            die(f"YouTube quota/403 on '{title}': {body[:300]}\n"
                "Daily upload quota is ~6 videos. Retry tomorrow or request more quota.")
        die(f"Upload init failed ({e.code}): {body[:400]}")
    if not loc:
        die("No resumable upload URL returned.")

    put = urllib.request.Request(
        loc, data=path.read_bytes(),
        headers={"Content-Type": "video/mp4", "Content-Length": str(size)},
        method="PUT",
    )
    with urllib.request.urlopen(put, timeout=300) as r:
        data = json.loads(r.read())
    return data["id"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--all", action="store_true", help="upload every mp4 in output/")
    p.add_argument("--only", default="", help="comma separated names like 004-usb-colors")
    p.add_argument("--privacy", default=env("YT_PRIVACY") or "public",
                   choices=["public", "unlisted", "private"])
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    STATE.parent.mkdir(parents=True, exist_ok=True)
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}

    files = sorted(OUT.glob("*.mp4"), key=lambda x: x.name)
    if args.only:
        wanted = {s.strip() for s in args.only.split(",") if s.strip()}
        files = [f for f in files if f.stem in wanted or f.name in wanted]

    todo = [f for f in files if f.name not in state]
    print(f"{len(files)} videos found, {len(todo)} not uploaded yet.")
    if not todo or args.dry_run:
        for f in todo:
            print("  would upload:", f.name, "->", script_meta(f.stem)[0])
        return

    token = access_token()
    for f in todo:
        vid = upload_one(f, token, args.privacy)
        state[f.name] = vid
        STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        print(f"✅ {f.name} -> https://youtube.com/shorts/{vid}")


if __name__ == "__main__":
    main()
