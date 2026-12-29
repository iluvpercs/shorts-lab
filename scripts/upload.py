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


def photo_credits(photos_str):
    """Attribution block for CC BY / CC BY-SA photos used by this script."""
    keys = [k.strip().lower() for k in re.split(r"[,\s;]+", photos_str or "") if k.strip()]
    mf = ROOT / "assets" / "photos" / "manifest.json"
    if not keys or not mf.exists():
        return ""
    try:
        manifest = json.loads(mf.read_text(encoding="utf-8"))
    except Exception:
        return ""
    lines, seen = [], set()
    for key in keys:
        entries = manifest.get(key)
        if not entries:
            for v in manifest.values():
                entries = [e for e in v if Path(e.get("file", "")).name == key]
                if entries:
                    break
        for e in entries or []:
            if e.get("license_bucket") in ("cc0", "pdm", ""):
                continue
            rel = e.get("file", "")
            if not rel or rel in seen or not (ROOT / rel).exists():
                continue
            seen.add(rel)
            who = e.get("creator") or "Unknown"
            lic = e.get("license") or ""
            title = (e.get("title") or "").replace("\n", " ")[:60]
            link = e.get("landing_url") or ""
            lines.append(f"- {title} - {who} ({lic}) {link}".strip())
    if not lines:
        return ""
    return "Photo credits:\n" + "\n".join(lines[:12])


def music_credit(mp4_name):
    """Attribution line for the background track used by this render.

    Output sidecars (output/<stem>.music.json, written by make_short.py) are
    authoritative. For older renders without a sidecar, new scripts (033+)
    fall back to the deterministic library pick.
    """
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import music_lib
    except Exception:
        return ""
    side = OUT / f"{mp4_name}.music.json"
    if side.exists():
        try:
            info = json.loads(side.read_text(encoding="utf-8"))
        except Exception:
            info = {}
        if info.get("mode") == "library":
            return music_lib.credit(info)
        return ""
    head = (mp4_name or "")[:3]
    if head.isdigit() and int(head) >= 33:
        return music_lib.credit(music_lib.pick(int(head)))
    return ""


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
    title = (meta.get("title") or re.sub(r"^\d+-", "", mp4_name).replace("-", " ").title()).strip()
    # Tested-for-Creators 3,098-Short study: titles WITH a hashtag did ~5% better.
    # YouTube's title limit is 100 chars, so make room for " #shorts" before trimming.
    if "#" not in title:
        suffix = " #shorts"
        title = title[: 100 - len(suffix)].rstrip() + suffix
    title = title[:100]
    desc = meta.get("desc") or " ".join(body)
    # YouTube rejects `<` and `>` in descriptions (invalidDescription); use arrows instead.
    desc = desc.replace(">", "→").replace("<", "←")
    foot = "\n\n#shorts #tech #pc #stickman #animation"
    mcred = music_credit(mp4_name)
    if mcred:
        desc = desc[:3300] + "\n\n" + mcred
    desc = (desc[:3500] + foot).strip()[:4900]
    tags = [t.strip() for t in meta.get("tags", "shorts,tech,pc,stickman,animation").split(",") if t.strip()]
    return title, desc, tags[:15]


def is_story(mp4_name: str) -> bool:
    """Story pieces carry '#counter: STORY x/y'. They go LAST in the queue.

    Channel data (Dec 2026): the 10 terminal-theme story Shorts (134-143) got
    0-10 views each (median 1.5) while classic-look quick tips reached 113-913.
    The 3,098-Short study agrees: famous stories everyone already knows flop.
    So stories stay in the backlog and never jump ahead of the quick tips.
    """
    txt = TXT / (mp4_name + ".txt")
    if not txt.exists():
        return False
    try:
        return "#counter: story" in txt.read_text(encoding="utf-8").lower()
    except Exception:
        return False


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


# Best-time-to-upload windows from the channel's Shorts schedule (local time):
# Mon-Thu 6-9, 12-14, 19-22 · Fri 6-9, 12-14, 20-23 · Sat/Sun 7-10, 12-15, 20-23.
PEAK_WINDOWS = {
    0: [(6, 9), (12, 14), (19, 22)],
    1: [(6, 9), (12, 14), (19, 22)],
    2: [(6, 9), (12, 14), (19, 22)],
    3: [(6, 9), (12, 14), (19, 22)],
    4: [(6, 9), (12, 14), (20, 23)],
    5: [(7, 10), (12, 15), (20, 23)],
    6: [(7, 10), (12, 15), (20, 23)],
}


def get_tz(name: str = "Asia/Kolkata"):
    name = (name or "Asia/Kolkata").strip()
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name)
    except Exception:
        if name in ("Asia/Kolkata", "Asia/Calcutta", "IST"):
            return timezone(timedelta(hours=5, minutes=30))
        return timezone.utc


def taken_publish_times(state: dict) -> set:
    """UTC publish times already booked by uploaded entries (so two runs never share a slot)."""
    taken = set()
    for e in state.values():
        raw = e.get("publishAt") if isinstance(e, dict) else None
        if not raw:
            continue
        try:
            dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            taken.add(dt.astimezone(timezone.utc).replace(second=0, microsecond=0))
        except ValueError:
            pass
    return taken


def peak_slots(start_utc: datetime, count: int, tz_name: str = "Asia/Kolkata",
               skip: set | None = None) -> list[datetime]:
    """Next `count` upload times inside the channel's Shorts peak windows (2 per window, 6/day).

    Slots already booked by earlier uploads (`skip`, UTC datetimes) are ignored, so
    the queue never double-books a minute or stacks more than 6 videos on one day
    when a push run and the daily cron run land close together.
    """
    skip = skip or set()
    tz = get_tz(tz_name)
    earliest = start_utc + timedelta(minutes=15)
    out = []
    day = start_utc.astimezone(tz).date()
    for _ in range(120):
        for h0, h1 in PEAK_WINDOWS[day.weekday()]:
            span = (h1 - h0) * 60
            for frac in (0.20, 0.75):
                mins = h0 * 60 + int(round(span * frac / 5.0)) * 5
                local = datetime(day.year, day.month, day.day, mins // 60, mins % 60, tzinfo=tz)
                utc = local.astimezone(timezone.utc)
                if utc >= earliest and utc not in skip:
                    out.append(utc)
                    if len(out) >= count:
                        return out
        day = day + timedelta(days=1)
    return out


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
    p.add_argument("--peak-windows", action="store_true",
                   help="schedule slots inside the Shorts best-time windows (6-9, 12-14, 19-22 local; "
                        "weekend/Friday evening variants) instead of --intervals")
    p.add_argument("--schedule-tz", default=env("SCHEDULE_TZ") or "Asia/Kolkata",
                   help="timezone for --peak-windows (default Asia/Kolkata)")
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
    # Quick tips first (classic look, the format that actually gets views);
    # story scripts are parked at the back of the queue.
    todo.sort(key=lambda f: (1 if is_story(f.stem) else 0, f.name))
    if args.limit:
        todo = todo[:args.limit]

    intervals = [float(x) for x in args.intervals.split(",") if x.strip()] or [2, 3, 4, 6]
    if args.peak_windows or args.schedule or args.schedule_start:
        start = parse_start(args.schedule_start)
        if args.peak_windows:
            slots = peak_slots(start, len(todo), args.schedule_tz, skip=taken_publish_times(state))
        else:
            slots = next_slots(start, len(todo), intervals)
        if len(slots) < len(todo):
            slots += [None] * (len(todo) - len(slots))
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
