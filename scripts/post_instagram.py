#!/usr/bin/env python3
"""Mirror published YouTube Shorts to Instagram Reels (optional, free).

Uses the Instagram API with Unified Login or Facebook Login (host: graph.facebook.com;
override with IG_GRAPH_HOST). Runs only when IG_USER_ID + IG_ACCESS_TOKEN are configured (env or .env).

Flow per video (a rendered output/<stem>.mp4 whose YouTube publishAt has passed):
  1. Upload the MP4 to a temporary public GitHub Release asset (public URL).
  2. POST /<IG_ID>/media  media_type=REELS, video_url=<asset URL>,
                          caption=<title/desc/hashtags>, is_ai_generated=true
  3. Poll GET /<container_id>?fields=status_code until FINISHED.
  4. POST /<IG_ID>/media_publish  creation_id=<container_id> -> media id.
  5. Delete the temporary release, record data/instagram.json.

State: data/instagram.json maps script stem -> {"media_id", "postedAt"}.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
STATE_YT = ROOT / "data" / "uploaded.json"
STATE_IG = ROOT / "data" / "instagram.json"
GRAPH = "https://graph.facebook.com"  # set after env() is defined
GH_API = "https://api.github.com"
API_VERSION = "v27.0"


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


GRAPH = (env("IG_GRAPH_HOST") or GRAPH).rstrip("/")


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8") or "null") or default
    except Exception:
        return default


def save_state(state: dict):
    STATE_IG.parent.mkdir(parents=True, exist_ok=True)
    STATE_IG.write_text(
        json.dumps(dict(sorted(state.items())), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def http_json(url: str, data: dict | None = None, token: str = "", method: str | None = None):
    body = json.dumps(data).encode("utf-8") if data is not None else None
    headers = {"Accept": "application/json", "User-Agent": "shorts-lab"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            raw = r.read().decode("utf-8", "replace")
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"error": raw[:500]}
    except Exception as e:  # network
        return 0, {"error": str(e)[:300]}


def gh_request(url: str, token: str, data=None, raw: bytes | None = None,
               content_type: str | None = None, method: str | None = None):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "shorts-lab",
        "X-GitHub-Api-Version": "2022-11-28",
        "Authorization": f"Bearer {token}",
    }
    body = None
    if raw is not None:
        body = raw
        headers["Content-Type"] = content_type or "application/octet-stream"
    elif data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            txt = r.read().decode("utf-8", "replace")
            return r.status, (json.loads(txt) if txt else {})
    except urllib.error.HTTPError as e:
        txt = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(txt)
        except Exception:
            return e.code, {"error": txt[:500]}
    except Exception as e:
        return 0, {"error": str(e)[:300]}


def repo_slug() -> str:
    slug = env("GITHUB_REPOSITORY")
    if slug:
        return slug
    import subprocess
    try:
        url = subprocess.check_output(["git", "remote", "get-url", "origin"], cwd=ROOT, text=True).strip()
        m = re.search(r"github\.com[:/]([^/]+)/([^/.]+)", url)
        if m:
            return f"{m.group(1)}/{m.group(2)}"
    except Exception:
        pass
    return ""


def delete_release(slug: str, tag: str, token: str):
    code, rel = gh_request(f"{GH_API}/repos/{slug}/releases/tags/{tag}", token)
    if code == 200 and rel.get("id"):
        gh_request(f"{GH_API}/repos/{slug}/releases/{rel['id']}", token, method="DELETE")
    # Deleting a release keeps its git tag; remove it so tag pushes never pile up / trigger runs.
    gh_request(f"{GH_API}/repos/{slug}/git/refs/tags/{urllib.parse.quote(tag)}", token, method="DELETE")


def upload_to_release(mp4: Path, tag: str, slug: str, token: str) -> str | None:
    delete_release(slug, tag, token)
    code, rel = gh_request(
        f"{GH_API}/repos/{slug}/releases", token,
        data={
            "tag_name": tag,
            "name": f"IG mirror {tag}",
            "body": "Temporary public MP4 used to publish a Reel. Safe to delete.",
            "prerelease": True,
        },
    )
    if code not in (200, 201):
        print(f"  ! release create failed ({code}): {str(rel)[:200]}")
        return None
    upload_url = str(rel.get("upload_url", "")).split("{")[0]
    name = mp4.name
    code, asset = gh_request(
        f"{upload_url}?name={urllib.parse.quote(name)}", token,
        raw=mp4.read_bytes(), content_type="video/mp4", method="POST",
    )
    if code not in (200, 201):
        print(f"  ! asset upload failed ({code}): {str(asset)[:200]}")
        return None
    url = asset.get("browser_download_url") or ""
    return url or None


def ig_caption(desc: str, limit: int = 2200) -> str:
    """Trim a description to Instagram's caption limit, keeping the hashtag line."""
    desc = (desc or "").strip()
    if len(desc) <= limit:
        return desc
    lines = desc.split("\n")
    tail = ""
    if lines and lines[-1].lstrip().startswith("#"):
        tail = lines[-1].strip()
        head = "\n".join(lines[:-1]).rstrip()
    else:
        head = desc
    room = limit - (len(tail) + 2 if tail else 0)
    if tail and room > 50:
        cut = head[:room]
        if "\n" in cut:
            cut = cut[: cut.rfind("\n")]
        return (cut.rstrip() + "\n\n" + tail).strip()
    cut = desc[:limit]
    if "\n" in cut:
        cut = cut[: cut.rfind("\n")]
    return cut.rstrip()


def wait_container(container_id: str, token: str, tries: int = 12, delay: int = 10) -> str:
    url = f"{GRAPH}/{API_VERSION}/{container_id}?fields=status_code"
    status = ""
    for _ in range(tries):
        code, res = http_json(url, token=token)
        if code == 200:
            status = res.get("status_code", "")
            if status == "FINISHED":
                return status
            if status in ("ERROR", "EXPIRED"):
                print(f"  ! container {container_id} status {status}: {str(res)[:200]}")
                return status
        else:
            print(f"  ! container poll error ({code}): {str(res)[:200]}")
        time.sleep(delay)
    return status or "TIMEOUT"


def publishing_quota(ig_user: str, token: str) -> tuple[int | None, int | None]:
    """Return (quota_total, quota_used) for Instagram's 24h publishing window (best effort)."""
    url = f"{GRAPH}/{API_VERSION}/{ig_user}/content_publishing_limit?fields=quota_usage,config"
    code, res = http_json(url, token=token)
    if code != 200 or not isinstance(res, dict):
        return None, None
    rows = res.get("data") or []
    if not rows or not isinstance(rows[0], dict):
        return None, None
    row = rows[0]
    try:
        used = int(row.get("quota_usage"))
    except Exception:
        return None, None
    total = None
    cfg = row.get("config") or {}
    try:
        if isinstance(cfg, dict) and cfg.get("quota_total") is not None:
            total = int(cfg["quota_total"])
    except Exception:
        total = None
    return total, used


def post_one(stem: str, mp4: Path, caption: str, ig_user: str, token: str,
             slug: str, gh_token: str, keep_release: bool = False) -> dict | None:
    tag = f"ig-{stem}"
    print(f"· {stem}: uploading public copy...")
    video_url = upload_to_release(mp4, tag, slug, gh_token)
    if not video_url:
        return None
    print(f"  public url ready")
    code, res = http_json(
        f"{GRAPH}/{API_VERSION}/{ig_user}/media", token=token,
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "is_ai_generated": "true",
        },
    )
    if code not in (200, 201) or not res.get("id"):
        print(f"  ! container create failed ({code}): {str(res)[:300]}")
        if not keep_release:
            delete_release(slug, tag, gh_token)
        return None
    cid = res["id"]
    print(f"  container {cid}: processing...")
    status = wait_container(cid, token)
    if status != "FINISHED":
        print(f"  ! container not ready ({status}); will retry next run")
        return None
    code, res = http_json(
        f"{GRAPH}/{API_VERSION}/{ig_user}/media_publish", token=token,
        data={"creation_id": cid},
    )
    if code not in (200, 201) or not res.get("id"):
        print(f"  ! publish failed ({code}): {str(res)[:300]}")
        return None
    media_id = res["id"]
    if not keep_release:
        delete_release(slug, tag, gh_token)
    print(f"  ✅ posted to Instagram: media {media_id}")
    return {"media_id": media_id, "postedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def main():
    ap = argparse.ArgumentParser(description="Post published Shorts to Instagram Reels")
    ap.add_argument("--limit", type=int, default=6)
    ap.add_argument("--delay", type=float, default=4.0, help="seconds to pause between posts")
    ap.add_argument("--only", default="", help="script stem to post (testing)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--keep-release", action="store_true")
    a = ap.parse_args()

    ig_user, token = env("IG_USER_ID"), env("IG_ACCESS_TOKEN")
    if not (ig_user and token):
        print("Instagram not configured (IG_USER_ID / IG_ACCESS_TOKEN); skipping.")
        return

    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        from upload import script_meta
    except Exception as e:
        die(f"cannot import upload.script_meta: {e}")

    gh_token = env("GITHUB_TOKEN")
    slug = repo_slug()
    yt = load_json(STATE_YT, {})
    ig = load_json(STATE_IG, {})
    now = datetime.now(timezone.utc)

    cands = []
    for name, entry in yt.items():
        stem = name[:-4] if name.endswith(".mp4") else name
        if stem in ig:
            continue
        mp4 = OUT / f"{stem}.mp4"
        if not mp4.exists():
            continue
        if a.only and stem != a.only:
            continue
        when = entry.get("publishAt") or entry.get("uploadedAt") or ""
        try:
            dt = datetime.fromisoformat(when.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        except Exception:
            dt = None
        if dt is not None and dt > now + __import__("datetime").timedelta(minutes=5):
            continue
        cands.append((dt or datetime.min.replace(tzinfo=timezone.utc), stem, mp4))

    cands.sort()
    if not cands:
        print("No published Shorts waiting for Instagram.")
        return

    if not (gh_token and slug):
        print("Missing GITHUB_TOKEN / repo slug; cannot create public video URL. Skipping.")
        return

    quota_total, quota_used = publishing_quota(ig_user, token)
    limit = a.limit
    if quota_total is not None and quota_used is not None:
        remaining = max(0, quota_total - quota_used)
        print(f"Instagram publishing limit: {quota_used}/{quota_total} used in the 24h window, {remaining} left.")
        limit = min(limit, remaining) if a.limit > 0 else remaining
    if limit <= 0:
        print("Instagram publishing limit reached; skipping until the window resets.")
        return
    print(f"{len(cands)} published Shorts not yet on Instagram; posting up to {limit}.")

    posted = 0
    for dt, stem, mp4 in cands:
        if posted >= limit:
            break
        title, desc, _tags = script_meta(stem)
        caption = ig_caption(desc)
        if a.dry_run:
            print(f"[dry-run] {stem}: {mp4.stat().st_size/1e6:.1f} MB, caption {len(caption)} chars")
            posted += 1
            continue
        res = post_one(stem, mp4, caption, ig_user, token, slug, gh_token,
                       keep_release=a.keep_release)
        if res:
            ig[stem] = res
            save_state(ig)
            posted += 1
            if posted < limit and a.delay > 0:
                time.sleep(a.delay)
    print(f"Instagram done: {posted} posted.")


if __name__ == "__main__":
    main()
