#!/usr/bin/env python3
"""Curated background-music library + energy-peak segment picker.

Tracks in assets/music/ are mellow melodic-house / dance-pop / future-bass
tracks by well-known NCS artists (Alan Walker, Cartoon, Tobu, Elektronomia,
Unknown Brain, Diviners, Culture Code, Janji, JJD, 32Stitches) from ncs.io.
NCS music is free for independent creators to use in their videos (AI voices
allowed, monetisation allowed) as long as the track is credited and, on Shorts
/ Instagram, @nocopyrightsounds and #ncs are tagged. Every rendered video
records the pick in output/<stem>.music.json and upload.py appends the credit
line to the description/caption automatically.
"""
from __future__ import annotations

import array
import json
import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MUSIC_DIR = ROOT / "assets" / "music"
MANIFEST = MUSIC_DIR / "manifest.json"
DEFAULT_CREATOR = "NCS"
DEFAULT_SOURCE = "ncs.io"
DEFAULT_LICENSE = "NCS Usage Policy"
DEFAULT_LICENSE_URL = "https://ncs.io/usage-policy"


def load_library() -> list[dict]:
    """Manifest entries whose MP3 is actually present on disk."""
    try:
        items = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except Exception:
        return []
    lib = []
    for e in items if isinstance(items, list) else []:
        if isinstance(e, dict) and (MUSIC_DIR / str(e.get("file", ""))).is_file():
            lib.append(e)
    return lib


def pick(seed: int) -> dict | None:
    """Deterministic track for a script number (stable between render + upload)."""
    lib = load_library()
    if not lib:
        return None
    try:
        idx = int(seed) % len(lib)
    except Exception:
        idx = sum(map(ord, str(seed))) % len(lib)
    return lib[idx]


def credit(entry: dict | None) -> str:
    if not entry:
        return ""
    line = entry.get("credit")
    if line:
        # NCS Shorts / Instagram credit requirement: artist + track + tag + hashtag
        return f"Music: {line} @nocopyrightsounds #ncs"
    return (
        f'Music: "{entry.get("title", "")}" by {entry.get("creator", DEFAULT_CREATOR)} '
        f'({entry.get("source", DEFAULT_SOURCE)}) - {entry.get("license", DEFAULT_LICENSE)} '
        f'({entry.get("license_url", DEFAULT_LICENSE_URL)})'
    )


def peak_start(ffmpeg: str, track: Path, seconds: float, sr: int = 8000,
               hop_s: float = 0.25) -> float:
    """Start offset (s) of the highest-energy contiguous `seconds` window.

    Decodes the track to 8 kHz mono PCM, measures frame energy every 0.25 s and
    slides a window of `seconds`. This picks the loudest / most energetic part
    of the track (hook / drop) instead of a quiet intro. Returns 0.0 on any
    problem so a render can never fail because of the analysis.
    """
    try:
        r = subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(track),
             "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"],
            capture_output=True,
        )
        raw = r.stdout
        n = len(raw) // 2
        if r.returncode != 0 or n <= 0:
            return 0.0
        samples = array.array("h")
        samples.frombytes(raw[: n * 2])
        hop = max(1, int(sr * hop_s))
        frames = []
        for i in range(0, n - hop + 1, hop):
            chunk = samples[i:i + hop]
            frames.append(sum(x * x for x in chunk) / hop)
        if not frames:
            return 0.0
        win = max(1, int(math.ceil(seconds / hop_s)))
        if len(frames) <= win:
            return 0.0
        prefix = [0.0]
        for e in frames:
            prefix.append(prefix[-1] + e)
        best_i, best_e = 0, -1.0
        for i in range(0, len(frames) - win + 1):
            e = prefix[i + win] - prefix[i]
            if e > best_e:
                best_i, best_e = i, e
        total = n / sr
        start = best_i * hop_s
        return max(0.0, min(start, max(0.0, total - seconds - 0.05)))
    except Exception:
        return 0.0


if __name__ == "__main__":
    import sys
    lib = load_library()
    print(f"{len(lib)} tracks in {MUSIC_DIR}")
    for i, e in enumerate(lib):
        print(f"{i:2d}  {e.get('title')}  ({e.get('bpm')} bpm, {e.get('length')}, {e.get('bytes', 0) // 1024} KB)")
    if len(sys.argv) > 2:
        ffmpeg = sys.argv[1]
        e = pick(int(sys.argv[2]))
        if e:
            p = MUSIC_DIR / e["file"]
            s = peak_start(ffmpeg, p, 32.0)
            print(f"peak start for {e['title']}: {s:.2f}s")
