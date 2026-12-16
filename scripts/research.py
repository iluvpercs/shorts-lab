#!/usr/bin/env python3
"""
Free YouTube research. Replaces the paid TubeLab searches.

Uses the YouTube Data API v3 (free, 10,000 quota units/day).
  search.list      = 100 units  (the expensive one, be stingy)
  videos.list      =   1 unit   (50 videos at once)
  channels.list    =   1 unit   (50 channels at once)
  playlistItems    =   1 unit
  commentThreads   =   1 unit

Commands
  niche     Find outlier Shorts for a topic (the main one)
  channel   Dump a channel's videos and flag its outliers
  comments  Mine top comments on a video
  quota     Show what you have left today

Examples
  python scripts/research.py niche "windows tips" --days 30
  python scripts/research.py niche "ai tools" "pc build" --days 60 --sort ratio
  python scripts/research.py channel @mkbhd
  python scripts/research.py comments dQw4w9WgXcQ
"""

import argparse
import hashlib
import json
import math
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CACHE = DATA / "cache"
OUT = DATA / "research"
API = "https://www.googleapis.com/youtube/v3/"

COST = {"search": 100, "videos": 1, "channels": 1, "commentThreads": 1, "playlistItems": 1}
_spent = 0


# ---------------------------------------------------------------- setup

def load_key() -> str | None:
    key = os.environ.get("YOUTUBE_API_KEY")
    if key:
        return key.strip()
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("YOUTUBE_API_KEY"):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def die(msg: str, code: int = 1):
    print(msg, file=sys.stderr)
    sys.exit(code)


def api(endpoint: str, params: dict, key: str, cache: bool = True) -> dict:
    global _spent
    params = {k: v for k, v in params.items() if v not in (None, "", [])}
    params["key"] = key
    url = API + endpoint + "?" + urllib.parse.urlencode(params, safe=",")

    CACHE.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha1(url.replace(key, "KEY").encode()).hexdigest()[:16]
    cf = CACHE / f"{endpoint}_{h}.json"

    if cache and cf.exists():
        print(f"  · cache hit {endpoint}")
        return json.loads(cf.read_text(encoding="utf-8"))

    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                body = json.loads(r.read().decode("utf-8"))
            _spent += COST.get(endpoint, 1)
            cf.write_text(json.dumps(body), encoding="utf-8")
            return body
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:400]
            if e.code in (403, 429) and attempt < 2:
                print(f"  · {e.code}, backing off...")
                import time
                time.sleep(3 * (attempt + 1))
                continue
            if e.code == 403:
                die(
                    "403 from YouTube. Most likely one of:\n"
                    "  - quota exhausted for today (resets midnight Pacific)\n"
                    "  - the API key has YouTube Data API v3 disabled\n"
                    "  - the key is restricted to other referrers/IPs\n"
                    f"detail: {detail}"
                )
            die(f"HTTP {e.code} on {endpoint}: {detail}")
        except urllib.error.URLError as e:
            die(f"Network error: {e.reason}")
    return {}


# ---------------------------------------------------------------- helpers

def days_ago(iso: str) -> float:
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return max((datetime.now(timezone.utc) - dt).total_seconds() / 86400, 0.25)


def num(x) -> int:
    try:
        return int(x)
    except (TypeError, ValueError):
        return 0


def human(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.1f}K"
    return str(n)


def dur_seconds(iso: str) -> int:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    h, mi, s = (int(g or 0) for g in m.groups())
    return h * 3600 + mi * 60 + s


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def save_report(name: str, markdown: str, payload: dict) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    base = OUT / f"{slug(name)}-{stamp}"
    base.with_suffix(".md").write_text(markdown, encoding="utf-8")
    base.with_suffix(".json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return base.with_suffix(".md")


# ---------------------------------------------------------------- core

def hydrate(video_ids: list[str], key: str) -> dict[str, dict]:
    """id -> {snippet, statistics, contentDetails}"""
    out = {}
    for i in range(0, len(video_ids), 50):
        chunk = video_ids[i:i + 50]
        r = api("videos", {"part": "snippet,statistics,contentDetails", "id": ",".join(chunk)}, key)
        for item in r.get("items", []):
            out[item["id"]] = item
    return out


def channel_stats(channel_ids: list[str], key: str) -> dict[str, dict]:
    out = {}
    ids = list(dict.fromkeys(channel_ids))
    for i in range(0, len(ids), 50):
        chunk = ids[i:i + 50]
        r = api("channels", {"part": "snippet,statistics", "id": ",".join(chunk)}, key)
        for item in r.get("items", []):
            out[item["id"]] = {
                "title": item["snippet"]["title"],
                "handle": item["snippet"].get("customUrl", ""),
                "subs": num(item["statistics"].get("subscriberCount")),
                "videos": num(item["statistics"].get("videoCount")),
            }
    return out


def score_row(v: dict, ch: dict) -> dict:
    s, st = v["snippet"], v["statistics"]
    views = num(st.get("viewCount"))
    age = days_ago(s["publishedAt"])
    subs = ch.get("subs", 0)
    secs = dur_seconds(v["contentDetails"].get("duration"))
    ratio = (views / subs) if subs >= 1000 else None
    return {
        "id": v["id"],
        "title": s["title"],
        "url": f"https://youtube.com/shorts/{v['id']}",
        "channel": s["channelTitle"],
        "channel_id": s["channelId"],
        "channel_url": f"https://youtube.com/channel/{s['channelId']}",
        "subs": subs,
        "views": views,
        "likes": num(st.get("likeCount")),
        "comments": num(st.get("commentCount")),
        "age_days": round(age, 1),
        "per_day": round(views / age),
        "ratio": round(ratio, 2) if ratio else None,
        "seconds": secs,
        "is_short": 0 < secs <= 185,
        "published": s["publishedAt"][:10],
        "lang": s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "",
        "tags": s.get("tags", [])[:8],
    }


def mostly_ascii(text: str) -> bool:
    if not text:
        return False
    return sum(1 for c in text if ord(c) < 128) / len(text) >= 0.95


FOREIGN_RANGES = [
    (0x0400, 0x04FF),  # Cyrillic
    (0x0590, 0x05FF),  # Hebrew
    (0x0600, 0x06FF),  # Arabic
    (0x0900, 0x097F),  # Devanagari
    (0x0E00, 0x0E7F),  # Thai
    (0x3040, 0x30FF),  # Japanese
    (0x4E00, 0x9FFF),  # CJK
    (0xAC00, 0xD7AF),  # Hangul
]


def foreign_script(text: str) -> bool:
    for ch in text:
        o = ord(ch)
        if any(lo <= o <= hi for lo, hi in FOREIGN_RANGES):
            return True
    return False


# gaming / off-topic words that wreck a "pc tips" search. Always dropped.
DEFAULT_EXCLUDE = [
    "roblox", "fortnite", "gta", "geometry dash", "minecraft", "pvp",
    "blox fruits", "free fire", "valorant", "call of duty", "fifa",
    "door", "curtain", "fenster", "dicas", "facil",
]


def rank_table(rows: list[dict], sort: str, limit: int) -> str:
    keymap = {"per_day": lambda r: r["per_day"], "ratio": lambda r: (r["ratio"] or 0), "views": lambda r: r["views"]}
    rows = sorted(rows, key=keymap[sort], reverse=True)[:limit]

    lines = [
        "| # | Video | Channel | Subs | Views | Views/day | x subs | Age |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(rows, 1):
        ratio = f"{r['ratio']}x" if r["ratio"] is not None else "—"
        subs = human(r["subs"]) if r["subs"] else "—"
        title = r["title"].replace("|", "/")[:70]
        lines.append(
            f"| {i} | [{title}]({r['url']}) | [{r['channel']}]({r['channel_url']}) | "
            f"{subs} | {human(r['views'])} | {human(r['per_day'])} | {ratio} | {r['age_days']:.0f}d |"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------- commands

def cmd_niche(args, key):
    queries = args.queries
    since = (datetime.now(timezone.utc) - timedelta(days=args.days)).strftime("%Y-%m-%dT00:00:00Z")
    all_ids: list[str] = []
    per_query: dict[str, list[str]] = {}

    for q in queries:
        print(f"· searching '{q}'")
        r = api("search", {
            "part": "snippet",
            "q": q,
            "type": "video",
            "videoDuration": args.duration,
            "order": args.order,
            "publishedAfter": since,
            "maxResults": min(args.per_query, 50),
            "regionCode": args.region,
            "relevanceLanguage": "en",
        }, key)
        ids = [i["id"]["videoId"] for i in r.get("items", []) if i.get("id", {}).get("videoId")]
        per_query[q] = ids
        all_ids.extend(ids)

    if not all_ids:
        die("No results. Widen --days or change the query.")

    print(f"· hydrating {len(all_ids)} videos")
    vids = hydrate(all_ids, key)
    chans = channel_stats([v["snippet"]["channelId"] for v in vids.values()], key)

    rows = []
    seen: set[str] = set()
    for q, ids in per_query.items():
        for vid in ids:
            v = vids.get(vid)
            if not v:
                continue
            row = score_row(v, chans.get(v["snippet"]["channelId"], {}))
            if args.shorts_only and not row["is_short"]:
                continue
            if args.max_subs and row["subs"] and row["subs"] > args.max_subs:
                continue
            if args.en_only:
                if row["lang"] and not row["lang"].startswith("en"):
                    continue
                if foreign_script(row["title"]):
                    continue
                if not row["lang"] and not mostly_ascii(row["title"]):
                    continue
            blocked = DEFAULT_EXCLUDE + [w.strip() for w in args.exclude.split(",") if w.strip()]
            if any(w.lower() in row["title"].lower() for w in blocked):
                continue
            if args.min_subs and row["subs"] < args.min_subs:
                continue
            if args.min_ratio and (row["ratio"] or 0) < args.min_ratio:
                continue
            if row["id"] in seen:
                continue
            seen.add(row["id"])
            row["query"] = q
            rows.append(row)

    if not rows:
        die("All results filtered out. Raise --max-subs or drop --shorts-only.")

    md = [
        f"# 🔍 Niche scan: {', '.join(queries)}",
        "",
        f"- Window: last {args.days} days · sorted by **{args.sort}** · {len(rows)} videos kept",
        f"- Queries: {', '.join(f'`{q}`' for q in queries)}",
        "",
        rank_table(rows, args.sort, args.limit),
        "",
    ]

    small = [r for r in rows if 1000 <= r["subs"] <= 100_000]
    if small:
        small = sorted(small, key=lambda r: r["per_day"], reverse=True)[:10]
        md += [
            "## Small channels winning (1K–100K subs)",
            "",
            "This is the table that matters. Big channels winning is expected; a small channel pulling this is an open format.",
            "",
            "| Video | Channel | Subs | Views | Views/day | x subs |",
            "|---|---|---|---|---|---|",
        ]
        for r in small:
            md.append(
                f"| [{r['title'].replace('|', '/')[:70]}]({r['url']}) | "
                f"[{r['channel']}]({r['channel_url']}) | {human(r['subs'])} | "
                f"{human(r['views'])} | {human(r['per_day'])} | {r['ratio'] or '—'}x |"
            )
        md += [""]

    md += [
        "## What to do with this",
        "",
        "- 2+ channels under 50K subs pulling 10x their sub count = the format is real and the niche is open.",
        "- Every video is a proof point. Open the top 3 and note the first 3 seconds word for word.",
        "- Run `comments` on the top 3 to find what the audience still wants.",
        "",
        f"_API cost: {_spent} units of 10,000 today._",
    ]
    md = "\n".join(md)
    path = save_report("niche-" + "-".join(queries), md, {"rows": rows})
    print(md)
    print(f"\nSaved: {path}")


def cmd_channel(args, key):
    handle = args.handle.lstrip("@")
    r = api("channels", {"part": "snippet,statistics,contentDetails", "forHandle": handle}, key)
    if not r.get("items"):
        die(f"Channel @{handle} not found.")
    ch = r["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]

    ids, token = [], None
    while len(ids) < args.max_videos:
        pr = api("playlistItems", {"part": "contentDetails", "playlistId": uploads,
                                   "maxResults": 50, "pageToken": token}, key)
        ids += [i["contentDetails"]["videoId"] for i in pr.get("items", [])]
        token = pr.get("nextPageToken")
        if not token:
            break

    vids = hydrate(ids[: args.max_videos], key)
    chans = {ch["id"]: {
        "title": ch["snippet"]["title"],
        "handle": ch["snippet"].get("customUrl", ""),
        "subs": num(ch["statistics"].get("subscriberCount")),
    }}
    rows = [score_row(v, chans[ch["id"]]) for v in vids.values()]

    avg = sum(r["views"] for r in rows) / max(len(rows), 1)
    for r_ in rows:
        r_["vs_avg"] = round(r_["views"] / avg, 2) if avg else 0

    hits = [r_ for r_ in rows if r_["vs_avg"] >= 2.0]
    md = [
        f"# 📺 Channel: {ch['snippet']['title']}",
        "",
        f"- {human(num(ch['statistics'].get('subscriberCount')))} subs · "
        f"{len(rows)} videos sampled · average {human(int(avg))} views",
        f"- **{len(hits)} outliers** at 2x the channel average or better",
        "",
        "## Outliers",
        "",
        rank_table(hits, "views", 20) if hits else "_No 2x outliers in this sample._",
        "",
        "## All videos, newest first",
        "",
        rank_table(rows, "per_day", 40),
        "",
        f"_API cost: {_spent} units._",
    ]
    md = "\n".join(md)
    path = save_report("channel-" + handle, md, {"rows": rows, "avg": avg})
    print(md)
    print(f"\nSaved: {path}")


def cmd_comments(args, key):
    r = api("commentThreads", {
        "part": "snippet", "videoId": args.video_id,
        "order": "relevance", "maxResults": 100, "textFormat": "plainText",
    }, key)
    items = r.get("items", [])
    if not items:
        die("No comments (disabled, or none yet).")

    md = [f"# 💬 Comments: {args.video_id}", "", "| Likes | Comment |", "|---|---|"]
    payload = []
    for it in items[: args.limit]:
        c = it["snippet"]["topLevelComment"]["snippet"]
        text = c["textDisplay"].replace("\n", " ").replace("|", "/")[:220]
        md.append(f"| {num(c.get('likeCount'))} | {text} |")
        payload.append({"likes": num(c.get("likeCount")), "text": c["textDisplay"]})
    md += ["", "_Look for: questions (make that video), objections (kill that idea), "
           "and exact phrases people use (use them as your hook)._",
           "", f"_API cost: {_spent} units._"]
    md = "\n".join(md)
    path = save_report("comments-" + args.video_id, md, {"comments": payload})
    print(md)
    print(f"\nSaved: {path}")


def cmd_quota(args, key):
    print(f"Used {_spent} units this run. Daily free limit is 10,000.")
    print("Rough budget: 60 niche searches = 6,000 units, plus ~200 for hydration.")


# ---------------------------------------------------------------- cli

def main():
    p = argparse.ArgumentParser(description="Free YouTube research (no TubeLab needed).")
    sub = p.add_subparsers(dest="cmd", required=True)

    n = sub.add_parser("niche", help="Find outlier videos for one or more topics")
    n.add_argument("queries", nargs="+")
    n.add_argument("--days", type=int, default=30)
    n.add_argument("--per-query", type=int, default=30)
    n.add_argument("--duration", default="short", choices=["short", "medium", "long", "any"])
    n.add_argument("--order", default="viewCount", choices=["viewCount", "relevance", "date", "rating"])
    n.add_argument("--sort", default="per_day", choices=["per_day", "ratio", "views"])
    n.add_argument("--limit", type=int, default=25)
    n.add_argument("--max-subs", type=int, default=0, help="ignore channels bigger than this")
    n.add_argument("--min-subs", type=int, default=0, help="ignore channels smaller than this")
    n.add_argument("--min-ratio", type=float, default=0, help="ignore videos below this views/subs ratio")
    n.add_argument("--exclude", default="", help="comma separated words to drop from titles")
    n.add_argument("--en-only", action="store_true", default=True)
    n.add_argument("--shorts-only", action="store_true", default=True)
    n.add_argument("--region", default="US")
    n.set_defaults(func=cmd_niche)

    c = sub.add_parser("channel", help="Dump a channel and flag its outliers")
    c.add_argument("handle")
    c.add_argument("--max-videos", type=int, default=60)
    c.set_defaults(func=cmd_channel)

    m = sub.add_parser("comments", help="Mine top comments on a video")
    m.add_argument("video_id")
    m.add_argument("--limit", type=int, default=40)
    m.set_defaults(func=cmd_comments)

    q = sub.add_parser("quota", help="Explain the quota")
    q.set_defaults(func=cmd_quota)

    args = p.parse_args()
    key = load_key()
    if not key:
        die(
            "No API key found.\n\n"
            "Get one free in about 4 minutes:\n"
            "  1. console.cloud.google.com -> create project\n"
            "  2. APIs & Services -> Library -> 'YouTube Data API v3' -> Enable\n"
            "  3. Credentials -> Create credentials -> API key -> copy it\n"
            "  4. Put it in shorts-lab/.env as:  YOUTUBE_API_KEY=AIza...\n\n"
            "Then run the same command again."
        )
    args.func(args, key)


if __name__ == "__main__":
    main()
