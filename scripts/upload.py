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
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
TXT = ROOT / "scripts-text"
STATE = ROOT / "data" / "uploaded.json"
TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"


class QuotaExceeded(Exception):
    pass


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


def next_slots(start: datetime, count: int, intervals: list[float]) -> list[datetime]:
    """Slot 1 = start, then each next slot adds intervals[i % len] (hours)."""
    out, t = [], start
    for i in range(count):
        out.append(t)
        if i < count - 1:
            t = t + timedelta(hours=intervals[i % len(intervals)])
    return out


def parse_start(text: str) -> datetime:
    if not text:
        return datetime.now(timezone.utc).replace(microsecond=0)
    s = text.strip()
    if s.endswith("Z"):
        dt = datetime.fromisoformat(s[:-1]).replace(tzinfo=timezone.utc)
    elif "T" in s or " " in s:
        try:
            dt = datetime.fromisoformat(s)
        except ValueError:
            die(f"Bad --schedule-start: {text}")
        local = datetime.now().astimezone().tzinfo
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=local)
    else:
        die("Use ISO like 2026-12-16T18:00 or 2026-12-16T18:00:00Z")
    return dt.astimezone(timezone.utc).replace(microsecond=0)


def upload_one(path: Path, token: str, privacy: str, category: str = "28",
               publish_at: datetime | None = None) -> str:
    title, desc, tags = script_meta(path.stem)
    status = {"privacyStatus": "private" if publish_at else privacy, "selfDeclaredMadeForKids": False}
    if publish_at:
        status["publishAt"] = publish_at.isoformat().replace("+00:00", "Z")
    meta = {
        "snippet": {"title": title, "description": desc, "tags": tags, "categoryId": category},
        "status": status,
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
        if e.code == 429 or any(k in body for k in ("quotaExceeded", "rateLimitExceeded", "dailyLimitExceeded", "uploadLimitExceeded")):
            raise QuotaExceeded(f"YouTube quota reached while uploading '{title}'.")
        if "has not been used in project" in body or "it is disabled" in body:
            die(f"YouTube Data API v3 is not enabled for this project:\n{body[:350]}\n"
                "Enable it: console.cloud.google.com/apis/library/youtube.googleapis.com")
        if e.code == 403:
            die(f"Upload refused for '{title}': {body[:400]}")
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
    p.add_argument("--schedule", action="store_true", help="stagger publish times")
    p.add_argument("--schedule-start", default="",
                   help="ISO start, e.g. 2026-12-16T18:00 (local) or ...Z. Default: now")
    p.add_argument("--intervals", default="2,3,4,6",
                   help="hours between publish slots, cycled (default 2,3,4,6)")
    p.add_argument("--limit", type=int, default=0, help="max uploads this run (quota is ~6/day)")
    p.add_argument("--dir", default="", help="folder of mp4s (default output/)")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    STATE.parent.mkdir(parents=True, exist_ok=True)
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}

    src = Path(args.dir) if args.dir else OUT
    files = sorted(src.glob("*.mp4"), key=lambda x: x.name)
    if args.only:
        wanted = {s.strip() for s in args.only.split(",") if s.strip()}
        files = [f for f in files if f.stem in wanted or f.name in wanted]

    todo = [f for f in files if f.name not in state]
    if args.limit:
        todo = todo[:args.limit]

    intervals = [float(x) for x in args.intervals.split(",") if x.strip()] or [2, 3, 4, 6]
    if args.schedule or args.schedule_start:
        start = parse_start(args.schedule_start)
        slots = next_slots(start, len(todo), intervals)
    else:
        slots = [None] * len(todo)

    print(f"{len(files)} videos found, {len(todo)} not uploaded yet.")
    if not todo or args.dry_run:
        tz = datetime.now().astimezone().tzinfo
        for f, when in zip(todo, slots):
            label = when.astimezone(tz).strftime("%a %d %b %H:%M") if when else "immediately"
            print(f"  would upload: {f.name}  ->  {script_meta(f.stem)[0]}  [{label}]")
        return

    token = access_token()
    for f, when in zip(todo, slots):
        # YouTube wants publishAt at least a few minutes in the future; first slot goes live now.
        pub = when if when and when > datetime.now(timezone.utc) + timedelta(minutes=10) else None
        try:
            vid = upload_one(f, token, args.privacy, publish_at=pub)
        except QuotaExceeded as q:
            print(f"⏸  {q} Stopping — the remaining videos go out tomorrow.")
            break
        state[f.name] = {
            "id": vid,
            "publishAt": pub.isoformat().replace("+00:00", "Z") if pub else None,
            "uploadedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        if pub:
            tz = datetime.now().astimezone().tzinfo
            label = "scheduled for " + pub.astimezone(tz).strftime("%a %d %b %H:%M")
        else:
            label = "published"
        print(f"✅ {f.name} -> https://youtube.com/shorts/{vid}  ({label})")


if __name__ == "__main__":
    main()
