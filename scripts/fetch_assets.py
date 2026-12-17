#!/usr/bin/env python
"""fetch_assets.py - download credited, license-safe photos for shorts-lab themes.

Sources (no API key needed):
  * Openverse  https://api.openverse.org/v1/images/   (anonymous, <= 20 per page)
  * Wikimedia Commons API (fallback / top-up)

Only CC0, Public Domain, CC BY and CC BY-SA images are accepted; NC/ND and
unknown licences are rejected. Every downloaded image is re-encoded with
Pillow (RGB, short side >= 500 px, max side 1400 px, JPEG q82) which also
strips EXIF/metadata.

Outputs:
  assets/photos/<key>/<provider>_<sha1[:8]>.jpg
  assets/photos/manifest.json
  assets/credits.md

Usage:
  python scripts/fetch_assets.py                  # top up every key to 6 photos
  python scripts/fetch_assets.py --only router,wifi --count 6
  python scripts/fetch_assets.py --clean-samples  # delete sample_*.jpg where a key has >= 5 credited
  python scripts/fetch_assets.py --sheet          # also rebuild data/photo_sheet.jpg (also --sheet-only)
"""
from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import pathlib
import random
import re
import sys
import time
from dataclasses import dataclass, field

import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
PHOTOS = ROOT / "assets" / "photos"
MANIFEST = PHOTOS / "manifest.json"
CREDITS = ROOT / "assets" / "credits.md"
SHEET = ROOT / "data" / "photo_sheet.jpg"

USER_AGENT = "shorts-lab/1.0 (personal youtube shorts assets)"
HEADERS = {"User-Agent": USER_AGENT}
OPENVERSE_API = "https://api.openverse.org/v1/images/"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"

TIMEOUT = 20
MAX_SIDE = 1400
MIN_SHORT_SIDE = 500
JPEG_QUALITY = 82
MIN_BYTES = 25_000          # ignore tiny icons / tracking pixels
MIN_FINAL_BYTES = 30_000    # processed JPEG smaller than this is clip-art, not a photo
MAX_BYTES = 15_000_000      # ignore absurd originals
TOTAL_BUDGET_MB = 35
SAMPLES_TO_KEEP_UNTIL = 5   # a key needs >= this many credited photos before samples go

# Openverse sub-sources that are rasterised vector clip-art rather than photos.
BLOCK_SOURCES = {"svgsilh"}
# Titles that scream icon/illustration; rejected before downloading.
TITLE_BLOCK = re.compile(
    r"\b(symbol|icon|icons|logo|logos|clipart|clip art|vector|drawing|illustration|"
    r"diagram|silhouette|signage|pictogram)\b", re.I)

# key -> search query (used for CC BY / BY-SA tiers and Wikimedia Commons).
# Order matters for the contact sheet / report.
QUERIES: dict[str, str] = {
    "router": "wifi router",
    "wifi": "wifi signal antenna",
    "ethernet": "ethernet cable network",
    "laptop": "laptop computer",
    "desktop": "desktop computer setup",
    "monitor": "computer monitor",
    "keyboard": "keyboard",
    "cpu": "cpu processor chip",
    "gpu": "graphics card gpu",
    "ssd": "ssd hard drive",
    "usb": "usb flash drive",
    "cable": "cables computer",
    "phone": "smartphone",
    "android": "android smartphone",
    "windows": "windows laptop computer",
    "terminal": "computer code screen",
    "security": "padlock computer security",
    "server": "server rack",
    "tools": "repair tools electronics",
    "desk": "desk setup computer",
}

# Short queries for the Openverse CC0 / PD tiers: Openverse's licence filter
# returns almost nothing for long multi-word queries, but works on 1-2 words.
SHORT_QUERIES: dict[str, str] = {
    "router": "router",
    "wifi": "wifi",
    "ethernet": "ethernet",
    "laptop": "laptop",
    "desktop": "desktop",
    "monitor": "monitor",
    "keyboard": "keyboard",
    "cpu": "cpu",
    "gpu": "gpu",
    "ssd": "ssd",
    "usb": "usb",
    "cable": "cables",
    "phone": "smartphone",
    "android": "android",
    "windows": "windows",
    "terminal": "terminal",
    "security": "padlock",
    "server": "server",
    "tools": "tools",
    "desk": "desk",
}


# --------------------------------------------------------------------------- #
# Licences
# --------------------------------------------------------------------------- #
# bucket -> (rank, pretty name). Lower rank = preferred.
BUCKETS = {"cc0": 0, "pdm": 0, "by-sa": 1, "by": 1}
ALLOWED = set(BUCKETS)


def license_bucket(raw: str | None) -> str | None:
    """Map a licence string from either API to cc0|pdm|by|by-sa, else None."""
    s = re.sub(r"[\s_]+", " ", (raw or "").strip().lower())
    s = re.sub(r"^creative ?commons[ -]?", "cc ", s)
    s = re.sub(r"^cc[- ]?", "cc ", s)
    s = s.strip()
    if "public domain" in s or s in ("pdm", "pd", "pdm 1.0", "publicdomain"):
        return "pdm"
    if s in ("cc 0", "cc zero", "cc 0 1.0", "cc 0 universal"):
        return "cc0"
    # Reject any NonCommercial / NoDerivatives variant outright.
    if re.search(r"(?:^|[\s-])(nc|nd)(?:[\s-]|$)", s):
        return None
    if re.match(r"^cc by[ -]?sa(?:\s|$)", s) or s.startswith("cc bysa") or s in ("by-sa", "by sa"):
        return "by-sa"
    if re.match(r"^cc by(?:\s|$)", s) or s == "by":
        return "by"
    return None


def license_display(bucket: str, version: str = "") -> str:
    version = (version or "").strip()
    if bucket == "cc0":
        return f"CC0 {version or '1.0'}"
    if bucket == "pdm":
        return "Public Domain"
    if bucket == "by":
        return f"CC BY {version}".strip()
    if bucket == "by-sa":
        return f"CC BY-SA {version}".strip()
    return bucket


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_") or "unknown"


def strip_html(text: str | None) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text or ""))).strip()


# --------------------------------------------------------------------------- #
# Candidate model + API search
# --------------------------------------------------------------------------- #
@dataclass
class Candidate:
    provider: str            # "openverse" | "wikimedia"
    origin: str              # sub-source e.g. flickr, stocksnap, wikimedia commons
    url: str
    thumb: str | None
    bucket: str              # cc0 | pdm | by | by-sa
    version: str
    creator: str
    landing_url: str
    title: str = ""
    width: int = 0
    height: int = 0
    order: int = 0
    extra: dict = field(default_factory=dict)

    @property
    def score(self) -> tuple:
        area = max(self.width * self.height, 0)
        return (BUCKETS[self.bucket], -area, self.order, self.url)


def _get_json(session: requests.Session, url: str, params: dict, log, tries: int = 3):
    """GET JSON with retry/backoff. Returns dict or None."""
    for attempt in range(tries):
        try:
            r = session.get(url, params=params, headers=HEADERS, timeout=TIMEOUT)
        except requests.RequestException as e:
            log(f"  ! {type(e).__name__} {url}: {str(e)[:90]}")
            time.sleep(1.5 * (attempt + 1))
            continue
        if r.status_code == 200:
            try:
                return r.json()
            except ValueError:
                return None
        if r.status_code in (429, 500, 502, 503, 504):
            wait = 2.0 * (attempt + 1)
            log(f"  ~ HTTP {r.status_code} from {url.split('/')[2]}, backing off {wait:.0f}s")
            time.sleep(wait)
            continue
        return None
    return None


def openverse_search(session, query: str, pages: int, log, license_filter: str | None = None) -> list[Candidate]:
    """Anonymous Openverse allows page_size <= 20. Paginate `pages` pages.

    `license_filter` is passed to the API to shape the result pool (e.g. "cc0",
    "pdm", "by"); every result is still re-checked locally with license_bucket().
    """
    out: list[Candidate] = []
    for page in range(1, pages + 1):
        params = {"q": query, "page_size": 20, "page": page, "mature": "false"}
        if license_filter:
            params["license"] = license_filter
        data = _get_json(session, OPENVERSE_API, params, log)
        if not data or not data.get("results"):
            break
        for i, item in enumerate(data["results"]):
            bucket = license_bucket(item.get("license"))
            if bucket not in ALLOWED:
                continue
            url = item.get("url") or ""
            if not url:
                continue
            # Skip obvious non-photo formats; Pillow will still validate.
            ext = (item.get("extension") or url.rsplit(".", 1)[-1].split("?")[0]).lower()
            if ext in ("svg", "gif", "tif", "tiff", "webm", "mp3", "mp4", "pdf"):
                continue
            origin = (item.get("source") or "openverse").lower()
            title = (item.get("title") or "").strip()
            if origin in BLOCK_SOURCES or TITLE_BLOCK.search(title):
                continue
            out.append(Candidate(
                provider="openverse",
                origin=origin,
                url=url,
                thumb=item.get("thumbnail") or None,
                bucket=bucket,
                version=str(item.get("license_version") or ("1.0" if bucket == "cc0" else "")),
                creator=(item.get("creator") or "").strip() or "Unknown",
                landing_url=item.get("foreign_landing_url") or "",
                title=title,
                width=int(item.get("width") or 0),
                height=int(item.get("height") or 0),
                order=len(out),
            ))
        time.sleep(random.uniform(0.25, 0.4))
        if len(out) >= 60:
            break
    return out


def wikimedia_search(session, query: str, limit: int, log) -> list[Candidate]:
    out: list[Candidate] = []
    params = {
        "action": "query", "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6,
        "gsrlimit": limit, "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime", "iiurlwidth": 1280, "format": "json",
    }
    data = _get_json(session, COMMONS_API, params, log)
    if data and "error" in data and "too-busy" in json.dumps(data["error"]).lower():
        log("  ~ cirrussearch-too-busy, retrying once in 3s")
        time.sleep(3)
        data = _get_json(session, COMMONS_API, params, log)
    pages = ((data or {}).get("query") or {}).get("pages") or {}
    for p in sorted(pages.values(), key=lambda x: x.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        mime = ii.get("mime") or ""
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        em = ii.get("extmetadata") or {}
        lic_raw = (em.get("LicenseShortName") or {}).get("value", "")
        bucket = license_bucket(lic_raw)
        if bucket not in ALLOWED:
            continue
        # Extract trailing version, e.g. "CC BY-SA 4.0" -> "4.0"
        if bucket == "cc0":
            version = "1.0"
        else:
            m = re.search(r"(\d+(?:\.\d+)?)", lic_raw or "")
            version = m.group(1) if m else ""
        creator = strip_html((em.get("Artist") or {}).get("value")) or "Unknown"
        creator = re.sub(r"\s+", " ", creator)[:120]
        url = ii.get("thumburl") or ii.get("url")
        if not url:
            continue
        out.append(Candidate(
            provider="wikimedia",
            origin="wikimedia_commons",
            url=url,
            thumb=None,
            bucket=bucket,
            version=version,
            creator=creator,
            landing_url=ii.get("descriptionurl") or f"https://commons.wikimedia.org/wiki/{p.get('title','').replace(' ','_')}",
            title=(p.get("title") or "").removeprefix("File:"),
            width=int(ii.get("thumbwidth") or ii.get("width") or 0),
            height=int(ii.get("thumbheight") or ii.get("height") or 0),
            order=len(out),
            extra={"license_url": (em.get("LicenseUrl") or {}).get("value", "")},
        ))
    time.sleep(random.uniform(0.25, 0.4))
    return out


# --------------------------------------------------------------------------- #
# Download + image processing
# --------------------------------------------------------------------------- #
def download(session, url: str, log, tries: int = 3) -> bytes | None:
    """Fetch raw bytes. Returns None on permanent failure (403/404/etc)."""
    for attempt in range(tries):
        try:
            r = session.get(url, headers=HEADERS, timeout=TIMEOUT)
        except requests.RequestException as e:
            log(f"    ! download {type(e).__name__}: {str(e)[:80]}")
            time.sleep(1.0 * (attempt + 1))
            continue
        if r.status_code == 200:
            data = r.content
            if len(data) < MIN_BYTES or len(data) > MAX_BYTES:
                return None
            return data
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(2.5 * (attempt + 1))
            continue
        return None  # 403, 404, 410 ... try the next candidate
    return None


def process_image(raw: bytes) -> bytes | None:
    """Validate, convert to RGB, resize to <= 1400 px and re-encode as JPEG."""
    try:
        im = Image.open(io.BytesIO(raw))
        im.load()
    except Exception:
        return None
    try:
        if im.mode != "RGB":
            # Flatten transparency onto white.
            if im.mode in ("RGBA", "LA", "P"):
                rgba = im.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (255, 255, 255))
                bg.paste(rgba, mask=rgba.split()[-1])
                im = bg
            else:
                im = im.convert("RGB")
        if min(im.size) < MIN_SHORT_SIDE:
            return None
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
        if min(im.size) < MIN_SHORT_SIDE:
            return None
        buf = io.BytesIO()
        # No exif/icc passed -> metadata stripped.
        im.save(buf, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
        final = buf.getvalue()
        if len(final) < MIN_FINAL_BYTES:
            return None  # too flat/small to be a real photo
        return final
    except Exception:
        return None


def sha1(data: bytes) -> str:
    return hashlib.sha1(data).hexdigest()


# --------------------------------------------------------------------------- #
# Manifest helpers
# --------------------------------------------------------------------------- #
def rel(path: pathlib.Path) -> str:
    return path.relative_to(ROOT).as_posix()


def load_manifest() -> dict[str, list[dict]]:
    if MANIFEST.exists():
        try:
            data = json.loads(MANIFEST.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (ValueError, OSError):
            pass
    return {}


def key_files(key: str) -> list[pathlib.Path]:
    d = PHOTOS / key
    if not d.exists():
        return []
    return sorted(p for p in d.iterdir() if p.is_file() and p.suffix.lower() == ".jpg")


def is_sample(path: pathlib.Path) -> bool:
    return path.name.lower().startswith("sample")


def credited_files(key: str) -> list[pathlib.Path]:
    return [p for p in key_files(key) if not is_sample(p)]


def save_manifest(manifest: dict[str, list[dict]]) -> None:
    ordered = {k: manifest[k] for k in QUERIES if k in manifest}
    for k in sorted(manifest):
        ordered.setdefault(k, manifest[k])
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(ordered, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def seen_hashes(manifest: dict[str, list[dict]]) -> set[str]:
    """Hashes of files already on disk, so re-runs never duplicate photos."""
    seen = set()
    for key in QUERIES:
        for p in key_files(key):
            try:
                seen.add(sha1(p.read_bytes()))
            except OSError:
                pass
    return seen


# --------------------------------------------------------------------------- #
# Per-key fetch
# --------------------------------------------------------------------------- #
def fetch_key(session, key: str, target: int, manifest: dict, seen: set[str], log) -> tuple[int, list[str]]:
    """Top up `key` to `target` credited photos. Returns (added, errors)."""
    errors: list[str] = []
    existing = len(credited_files(key))
    need = target - existing
    if need <= 0:
        return 0, errors

    query = QUERIES[key]
    (PHOTOS / key).mkdir(parents=True, exist_ok=True)
    log(f"[{key}] {existing}/{target} credited -> need {need} (query: {query!r})")

    added = 0
    tried_urls: set[str] = set()

    def try_candidates(cands: list[Candidate]) -> None:
        nonlocal added
        for c in cands:
            if added >= need:
                return
            if c.url in tried_urls:
                continue
            tried_urls.add(c.url)
            log(f"  -> {c.provider}:{c.origin} {c.bucket} {c.title[:48]!r}")
            raw = download(session, c.url, log)
            if raw is None and c.thumb:
                raw = download(session, c.thumb, log)
            time.sleep(random.uniform(0.25, 0.4))
            if raw is None:
                log("     x download failed, next")
                continue
            raw_hash = sha1(raw)
            if raw_hash in seen:
                log("     = duplicate (source bytes), skipping")
                continue
            final = process_image(raw)
            if final is None:
                log("     = rejected (not a usable image / short side < 500)")
                continue
            final_hash = sha1(final)
            if final_hash in seen:
                log("     = duplicate (processed), skipping")
                continue
            seen.add(raw_hash)
            seen.add(final_hash)

            fname = f"{slug(c.origin)}_{final_hash[:8]}.jpg"
            path = PHOTOS / key / fname
            path.write_bytes(final)
            entry = {
                "file": rel(path),
                "source": f"{c.provider}:{c.origin}",
                "license": license_display(c.bucket, c.version),
                "license_bucket": c.bucket,
                "creator": c.creator,
                "landing_url": c.landing_url,
                "title": c.title,
                "query": query,
                "width": 0,
                "height": 0,
            }
            try:
                with Image.open(path) as im:
                    entry["width"], entry["height"] = im.size
            except Exception:
                pass
            if c.extra.get("license_url"):
                entry["license_url"] = c.extra["license_url"]
            manifest.setdefault(key, [])
            # replace any stale entry pointing at the same file
            manifest[key] = [e for e in manifest[key] if e.get("file") != entry["file"]]
            manifest[key].append(entry)
            added += 1
            log(f"     + {fname} ({len(final)//1024} KB, {entry['width']}x{entry['height']}, {entry['license']}, {c.creator[:30]})")

    # Licence tiers, best first. Each loader is only called if the previous
    # tier could not fill the key, which keeps API traffic (and credits list)
    # biased towards CC0 / Public Domain.
    def load_cc0_pd():
        q = SHORT_QUERIES.get(key, query)
        return (openverse_search(session, q, pages=2, log=log, license_filter="cc0")
                + openverse_search(session, q, pages=1, log=log, license_filter="pdm"))

    def load_by():
        return openverse_search(session, query, pages=2, log=log, license_filter="by")

    def load_by_sa():
        return openverse_search(session, query, pages=1, log=log, license_filter="by-sa")

    def load_wikimedia():
        return wikimedia_search(session, query, limit=20, log=log)

    tiers = [
        ("openverse cc0/pd", load_cc0_pd),
        ("openverse by", load_by),
        ("openverse by-sa", load_by_sa),
        ("wikimedia commons", load_wikimedia),
    ]
    for tier_name, loader in tiers:
        if added >= need:
            break
        try:
            pool = loader()
        except Exception as e:  # never let one provider kill the run
            errors.append(f"{key}: {tier_name} search failed: {type(e).__name__}: {e}")
            log(f"  ! {tier_name} search failed: {type(e).__name__}: {e}")
            continue
        pool = list({c.url: c for c in pool}.values())  # dedupe urls, keep order
        pool.sort(key=lambda c: c.score)
        log(f"  . {tier_name}: {len(pool)} candidate(s)")
        try_candidates(pool)

    if added < need:
        errors.append(f"{key}: short by {need - added} (have {existing + added}/{target})")
    return added, errors


# --------------------------------------------------------------------------- #
# Samples, manifest rebuild, credits
# --------------------------------------------------------------------------- #
def all_keys_have(n: int) -> bool:
    return all(len(credited_files(k)) >= n for k in QUERIES)


def prune_samples(log, require_all: bool = True) -> list[str]:
    """Delete sample_*.jpg for any key with >= 5 credited photos.

    Only fires when every key has >= 4 credited photos (unless require_all=False),
    so the project is never left without photos for a key.
    """
    removed = []
    if require_all and not all_keys_have(4):
        lacking = [k for k in QUERIES if len(credited_files(k)) < 4]
        log(f"samples kept: keys still below 4 credited photos: {', '.join(lacking)}")
        return removed
    for key in QUERIES:
        if len(credited_files(key)) < SAMPLES_TO_KEEP_UNTIL:
            continue
        for p in key_files(key):
            if is_sample(p):
                try:
                    p.unlink()
                    removed.append(rel(p))
                except OSError as e:
                    log(f"  ! could not delete {p}: {e}")
    return removed


def rebuild_manifest(manifest: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """Make manifest.json describe exactly what is on disk (credited + surviving samples)."""
    out: dict[str, list[dict]] = {}
    for key in QUERIES:
        old = {e.get("file"): e for e in manifest.get(key, []) if isinstance(e, dict)}
        entries = []
        for p in key_files(key):
            r = rel(p)
            if r in old and not is_sample(p):
                entries.append(old[r])
            elif is_sample(p):
                entries.append({
                    "file": r,
                    "source": "openverse",
                    "license": "unknown-sample",
                    "license_bucket": "uncredited",
                    "creator": "unknown",
                    "landing_url": "",
                    "title": "temporary sample (uncredited)",
                    "query": QUERIES[key],
                })
            else:
                # foreign file dropped into the folder, no metadata available
                entries.append({
                    "file": r, "source": "local", "license": "unknown",
                    "license_bucket": "uncredited", "creator": "unknown",
                    "landing_url": "", "title": "", "query": QUERIES[key],
                })
        if entries:
            out[key] = entries
    save_manifest(out)
    return out


def write_credits(manifest: dict[str, list[dict]]) -> None:
    def lic_rank(e):
        return BUCKETS.get(e.get("license_bucket", ""), 9)

    total = sum(len(v) for v in manifest.values())
    lines = [
        "# Photo credits",
        "",
        f"{total} photos in `assets/photos/`, grouped by theme key. Generated by `scripts/fetch_assets.py`.",
        "",
        "All images are CC0 / Public Domain / CC BY / CC BY-SA. CC BY and CC BY-SA require the",
        "credit line below to appear in the video description (see `assets/photos/README.md`).",
        "Machine-readable copy: `assets/photos/manifest.json`.",
        "",
    ]
    for key in QUERIES:
        entries = sorted(manifest.get(key, []), key=lambda e: (e["license_bucket"] == "uncredited",))
        if not entries:
            continue
        lines += [f"## {key} ({len(entries)})", ""]
        for e in entries:
            name = e.get("creator") or "Unknown"
            lic = e.get("license") or "unknown"
            src = e.get("source") or "unknown"
            link = e.get("landing_url") or "(no landing page)"
            title = (e.get("title") or "").replace("|", "/")[:80]
            title_part = f" - \"{title}\"" if title else ""
            lines.append(f"- `{pathlib.Path(e['file']).name}`{title_part} - **{lic}** - {name} - {src} - <{link}>")
        lines.append("")
    CREDITS.parent.mkdir(parents=True, exist_ok=True)
    CREDITS.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- #
# Contact sheet
# --------------------------------------------------------------------------- #
def build_sheet(manifest: dict[str, list[dict]], out_path: pathlib.Path = SHEET, per_key: int = 5) -> pathlib.Path:
    """Thumbnail grid: one row per key, `per_key` photos each, labelled."""
    cell_w, cell_h, label_h, gap = 240, 150, 20, 6
    cols = per_key
    rows = len(QUERIES)
    W = gap + cols * (cell_w + gap)
    H = gap + rows * (cell_h + label_h + gap)
    sheet = Image.new("RGB", (W, H), (18, 18, 22))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 14)
    except OSError:
        try:
            font = ImageFont.load_default(size=14)
        except TypeError:
            font = ImageFont.load_default()

    for r, key in enumerate(QUERIES):
        files = key_files(key)[:per_key]
        y = gap + r * (cell_h + label_h + gap)
        draw.text((gap + 2, y + 2), f"{key}  ({len(key_files(key))})", fill=(255, 220, 90), font=font)
        for c, p in enumerate(files):
            x = gap + c * (cell_w + gap)
            ty = y + label_h
            draw.rectangle([x, ty, x + cell_w, ty + cell_h], fill=(40, 40, 46))
            try:
                with Image.open(p) as im:
                    im = im.convert("RGB")
                    im.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
                    sheet.paste(im, (x + (cell_w - im.width) // 2, ty + (cell_h - im.height) // 2))
            except Exception:
                draw.text((x + 8, ty + 8), "unreadable", fill=(255, 80, 80), font=font)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "JPEG", quality=80, optimize=True)
    return out_path


# --------------------------------------------------------------------------- #
# Report
# --------------------------------------------------------------------------- #
def report(manifest: dict[str, list[dict]], clean_removed: list[str]) -> dict:
    print("\n" + "=" * 68)
    print("PHOTO REPORT")
    print("=" * 68)
    total_files = 0
    total_bytes = 0
    lic_mix: dict[str, int] = {}
    buckets: dict[str, int] = {}
    src_mix: dict[str, int] = {}
    below = []
    unreadable = []
    for key in QUERIES:
        files = key_files(key)
        good = 0
        size = 0
        for p in files:
            size += p.stat().st_size
            try:
                with Image.open(p) as im:
                    im.load()
                    ok = im.format == "JPEG" and im.mode == "RGB" and min(im.size) >= MIN_SHORT_SIDE
            except Exception:
                ok = False
            if ok:
                good += 1
            else:
                unreadable.append(rel(p))
        credited = len(credited_files(key))
        if credited < 5:
            below.append(f"{key}={credited}")
        total_files += len(files)
        total_bytes += size
        print(f"  {key:<10} files={len(files):<2} ok={good:<2} credited={credited:<2} {size/1024:6.0f} KB")
        for e in manifest.get(key, []):
            if is_sample(pathlib.Path(e["file"])):
                continue
            lic_mix[e["license"]] = lic_mix.get(e["license"], 0) + 1
            buckets[e["license_bucket"]] = buckets.get(e["license_bucket"], 0) + 1
            src_mix[e["source"]] = src_mix.get(e["source"], 0) + 1
    mb = total_bytes / (1024 * 1024)
    print("-" * 68)
    print(f"  total files: {total_files}   total size: {mb:.2f} MB (budget {TOTAL_BUDGET_MB} MB)")
    print(f"  credited licences: {dict(sorted(buckets.items()))}")
    print(f"  licence mix: {dict(sorted(lic_mix.items(), key=lambda kv: -kv[1]))}")
    print(f"  top sources: {sorted(src_mix.items(), key=lambda kv: -kv[1])[:6]}")
    print(f"  keys below 5 credited: {', '.join(below) if below else 'none'}")
    print(f"  samples removed this run: {len(clean_removed)}")
    print(f"  unreadable / invalid files: {', '.join(unreadable) if unreadable else 'none'}")
    if mb > TOTAL_BUDGET_MB:
        print(f"  WARNING: over the {TOTAL_BUDGET_MB} MB budget")
    print("=" * 68)
    return {"total_files": total_files, "total_bytes": total_bytes, "buckets": buckets,
            "below": below, "unreadable": unreadable}


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Download license-safe photos for shorts-lab theme keys.")
    ap.add_argument("--only", default="", help="comma-separated keys (default: all 20)")
    ap.add_argument("--count", type=int, default=6, help="target credited photos per key (default 6)")
    ap.add_argument("--clean-samples", action="store_true",
                    help="only delete leftover sample_*.jpg where the key has >= 5 credited photos, then exit")
    ap.add_argument("--sheet", action="store_true", help="rebuild data/photo_sheet.jpg after run")
    ap.add_argument("--sheet-only", action="store_true", help="only rebuild data/photo_sheet.jpg and exit")
    ap.add_argument("--quiet", action="store_true", help="less per-candidate logging")
    args = ap.parse_args(argv)

    log = (lambda *a: None) if args.quiet else (lambda *a: print(*a, flush=True))

    if args.only.strip():
        keys = [k.strip().lower() for k in args.only.split(",") if k.strip()]
        bad = [k for k in keys if k not in QUERIES]
        if bad:
            ap.error(f"unknown key(s): {', '.join(bad)}. Valid: {', '.join(QUERIES)}")
    else:
        keys = list(QUERIES)

    manifest = load_manifest()
    removed: list[str] = []

    if args.sheet_only:
        manifest = rebuild_manifest(manifest)
        p = build_sheet(manifest)
        print(f"contact sheet: {rel(p)} ({p.stat().st_size//1024} KB)")
        return 0

    if args.clean_samples:
        removed = prune_samples(log, require_all=False)
        manifest = rebuild_manifest(manifest)
        write_credits(manifest)
        print(f"removed {len(removed)} sample file(s)")
        for r in removed:
            print("  -", r)
        return 0

    session = requests.Session()
    seen = seen_hashes(manifest)
    errors: list[str] = []
    added_total = 0
    started = time.time()

    for key in keys:
        try:
            added, errs = fetch_key(session, key, args.count, manifest, seen, log)
            added_total += added
            errors += errs
        except Exception as e:  # belt and braces: one key never kills the run
            errors.append(f"{key}: unexpected {type(e).__name__}: {e}")
            log(f"[{key}] FAILED: {type(e).__name__}: {e}")
        save_manifest(manifest)  # checkpoint after every key

    # Auto-clean samples once the whole set is healthy.
    removed = prune_samples(log, require_all=True)
    manifest = rebuild_manifest(manifest)
    write_credits(manifest)

    if args.sheet:
        try:
            p = build_sheet(manifest)
            print(f"contact sheet: {rel(p)} ({p.stat().st_size//1024} KB)")
        except Exception as e:
            errors.append(f"sheet: {type(e).__name__}: {e}")

    print(f"\nfetched {added_total} new photo(s) in {time.time() - started:.0f}s")
    report(manifest, removed)
    if errors:
        print("NOTES / ISSUES:")
        for e in errors:
            print("  -", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
