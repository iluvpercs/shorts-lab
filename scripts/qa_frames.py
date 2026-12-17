#!/usr/bin/env python3
"""QA pass for rendered Shorts: metadata checks + contact sheets for eyeballing.

Usage (from the project root):
    python scripts/qa_frames.py                       # every output/*.mp4
    python scripts/qa_frames.py --glob "03*.mp4"       # only 033-052
    python scripts/qa_frames.py --glob "033-*.mp4" --frames 6

Writes:
    output/qa/<video>.jpg        one 4-frame contact sheet per video
    output/qa/_overview.jpg      first frame of every checked video, in a grid
    output/qa/report.json        programmatic checks per video
and prints a PASS/FLAG table.
"""
import argparse
import json
import math
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
QA = OUT / "qa"

CHECKS = {
    "min_seconds": 8.0,
    "max_seconds": 59.5,
    "min_motion": 3.0,      # mean abs diff between first and last sampled frame (0-255)
    "min_std": 12.0,        # frame brightness std: avoids flat/blank frames
}


def ffmpeg_paths():
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    from make_short import find_ffmpeg

    ff = Path(find_ffmpeg())
    probe = ff.with_name(ff.name.replace("ffmpeg", "ffprobe"))
    return ff, probe


def probe(ffprobe: Path, path: Path) -> dict:
    cmd = [str(ffprobe), "-v", "error", "-show_entries",
           "format=duration,size:stream=codec_type,width,height,r_frame_rate",
           "-of", "json", str(path)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except json.JSONDecodeError:
        return {}
    streams = d.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fps = 0.0
    if v.get("r_frame_rate", "").count("/"):
        num, den = v["r_frame_rate"].split("/")
        fps = float(num) / float(den) if float(den) else 0.0
    return {
        "width": v.get("width"), "height": v.get("height"), "fps": round(fps, 2),
        "duration": round(float(d.get("format", {}).get("duration", 0) or 0), 2),
        "bytes": int(d.get("format", {}).get("size", 0) or 0),
        "audio": a is not None,
    }


def grab(ffmpeg: Path, path: Path, seconds: float, dest: Path) -> Image.Image | None:
    r = subprocess.run([str(ffmpeg), "-y", "-v", "error", "-ss", f"{seconds:.3f}",
                        "-i", str(path), "-frames:v", "1", "-vf", "scale=540:960",
                        str(dest)], capture_output=True, text=True)
    if r.returncode != 0 or not dest.exists():
        return None
    try:
        with Image.open(dest) as im:
            return im.convert("RGB").copy()
    except Exception:
        return None


def frame_stats(im: Image.Image) -> tuple[float, float]:
    g = im.convert("L").resize((90, 160))
    px = list(g.getdata())
    mean = sum(px) / len(px)
    var = sum((p - mean) ** 2 for p in px) / len(px)
    return mean, math.sqrt(var)


def diff(a: Image.Image, b: Image.Image) -> float:
    ga = a.convert("L").resize((90, 160))
    gb = b.convert("L").resize((90, 160))
    pa, pb = list(ga.getdata()), list(gb.getdata())
    return sum(abs(x - y) for x, y in zip(pa, pb)) / len(pa)


def sheet(frames: list[Image.Image], labels: list[str], dest: Path):
    fw, fh, pad, head = 270, 480, 12, 46
    cols = len(frames)
    W = cols * fw + (cols + 1) * pad
    H = fh + 2 * pad + head
    img = Image.new("RGB", (W, H), (18, 18, 22))
    d = ImageDraw.Draw(img)
    for i, (fr, lab) in enumerate(zip(frames, labels)):
        x = pad + i * (fw + pad)
        img.paste(fr.resize((fw, fh), Image.Resampling.LANCZOS), (x, head))
        d.text((x + 4, 14), lab, fill=(235, 235, 235))
    img.save(dest, "JPEG", quality=88)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", default=str(OUT))
    p.add_argument("--glob", default="*.mp4")
    p.add_argument("--frames", type=int, default=4)
    p.add_argument("--sheet-dir", default=str(QA))
    args = p.parse_args()

    ffmpeg, ffprobe = ffmpeg_paths()
    sheet_dir = Path(args.sheet_dir)
    sheet_dir.mkdir(parents=True, exist_ok=True)

    videos = sorted(p for p in Path(args.dir).glob(args.glob) if p.is_file())
    if not videos:
        print("no videos matched", args.glob)
        return

    report, overview, flags_total = {}, [], 0
    print(f"{'video':<34} {'len':>6} {'size':>9} {'fps':>5} {'audio':>5} {'motion':>7}  status")
    for v in videos:
        meta = probe(ffprobe, v)
        dur = meta.get("duration", 0) or 0
        fracs = [(i + 0.5) / args.frames for i in range(args.frames)]
        frames, labels = [], []
        for i, f in enumerate(fracs):
            t = max(0.15, min(dur - 0.15, dur * f)) if dur else 0.5
            img = grab(ffmpeg, v, t, sheet_dir / f"_{v.stem}_{i}.png")
            if img:
                frames.append(img)
                labels.append(f"{t:.1f}s")
        flags = []
        if not meta:
            flags.append("no metadata")
        if (meta.get("width"), meta.get("height")) != (1080, 1920):
            flags.append(f"size {meta.get('width')}x{meta.get('height')}")
        if not (CHECKS["min_seconds"] <= dur <= CHECKS["max_seconds"]):
            flags.append(f"duration {dur:.1f}s")
        if not meta.get("audio"):
            flags.append("no audio")
        motion = 0.0
        stds = []
        if len(frames) >= 2:
            motion = diff(frames[0], frames[-1])
            if motion < CHECKS["min_motion"]:
                flags.append("static frames")
        for fr in frames:
            _, std = frame_stats(fr)
            stds.append(std)
            if std < CHECKS["min_std"]:
                flags.append("flat frame")
                break
        if frames:
            sheet(frames, labels, sheet_dir / f"{v.stem}.jpg")
            overview.append(frames[0])
        report[v.name] = {**meta, "motion": round(motion, 2),
                          "std": round(sum(stds) / len(stds), 1) if stds else 0,
                          "flags": sorted(set(flags))}
        flags_total += bool(flags)
        status = "OK" if not flags else "FLAG: " + ", ".join(sorted(set(flags)))
        print(f"{v.stem:<34} {dur:>5.1f}s {meta.get('bytes', 0)/1e6:>7.2f}MB "
              f"{meta.get('fps', 0):>5} {str(bool(meta.get('audio'))):>5} {motion:>7.1f}  {status}")

    if overview:
        cols = min(5, len(overview))
        rows = math.ceil(len(overview) / cols)
        tw, th, pad = 216, 384, 8
        img = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (16, 16, 20))
        for i, fr in enumerate(overview):
            x = pad + (i % cols) * (tw + pad)
            y = pad + (i // cols) * (th + pad)
            img.paste(fr.resize((tw, th), Image.Resampling.LANCZOS), (x, y))
        img.save(sheet_dir / "_overview.jpg", "JPEG", quality=86)

    (sheet_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\n{len(videos)} videos, {flags_total} flagged. Sheets: {sheet_dir}")
    print(f"overview: {sheet_dir / '_overview.jpg'}")


if __name__ == "__main__":
    main()
