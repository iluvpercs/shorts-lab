#!/usr/bin/env python3
"""
Turn a text file into a finished 1080x1920 Short with TTS voiceover and burned-in captions.

No microphone needed. No editor needed.

  python scripts/make_short.py scripts-text/001-sample.txt
  python scripts/make_short.py scripts-text/001-sample.txt --bg assets/desk.jpg --voice en-US-AvaMultilingualNeural
  python scripts/make_short.py scripts-text/001-sample.txt --caps karaoke
  python scripts/make_short.py scripts-text/001-sample.txt --caps karaoke --highlight "&H0000E5FF"
  python scripts/make_short.py --all
  python scripts/make_short.py --voices

Caption modes:
  --caps phrase     Whole phrase shown at once (default, white text).
  --caps karaoke    Word-by-word highlighted captions: the active word uses
                    --highlight (default yellow &H0000E5FF, ASS BGR hex) while
                    unsung words stay in --color (default white).

Output lands in output/<name>.mp4 plus a matching .srt.
"""

import argparse
import asyncio
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
ASSETS = ROOT / "assets"
FPS = 30
W, H = 1080, 1920

VOICES = {
    "andrew": "en-US-AndrewMultilingualNeural",
    "ava": "en-US-AvaMultilingualNeural",
    "brian": "en-US-BrianMultilingualNeural",
    "emma": "en-US-EmmaMultilingualNeural",
    "guy": "en-US-GuyNeural",
    "jenny": "en-US-JennyNeural",
}


# ---------------------------------------------------------------- ffmpeg

def find_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    roots = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/WinGet/Packages",
        Path("C:/ProgramData/chocolatey/bin"),
        Path("C:/ffmpeg/bin"),
    ]
    for root in roots:
        if not root.exists():
            continue
        for hit in root.rglob("ffmpeg.exe"):
            return str(hit)
    die(
        "ffmpeg not found.\n"
        "Install it with:  winget install Gyan.FFmpeg\n"
        "Then close and reopen your terminal (or just re-run, this script also looks in the winget folder)."
    )


def die(msg: str, code: int = 1):
    print(msg, file=sys.stderr)
    sys.exit(code)


# ---------------------------------------------------------------- text prep

def read_script(path: Path) -> tuple[str, dict]:
    """Returns (spoken text, metadata). Lines like '#title: ...' become metadata."""
    meta = {}
    body = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        m = re.match(r"^#\s*([A-Za-z][\w-]*)\s*:\s*(.+)$", s)
        if m:
            meta[m.group(1).lower()] = m.group(2).strip()
            continue
        if s.startswith("#"):
            continue
        body.append(line)
    text = " ".join(body)
    text = re.sub(r"[*_`>\[\]]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text, meta


# ---------------------------------------------------------------- tts

async def synth(text: str, voice: str, rate: str, mp3: Path):
    import edge_tts

    comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({
                    "text": chunk["text"],
                    "start": chunk["offset"] / 10_000_000,
                    "end": (chunk["offset"] + chunk["duration"]) / 10_000_000,
                })
    return words


def synth_with_retry(text: str, voice: str, rate: str, mp3: Path,
                     attempts: int = 6) -> list[dict]:
    """edge-tts sometimes drops a connection mid-stream; retry with backoff."""
    last: Exception | None = None
    for i in range(attempts):
        try:
            words = asyncio.run(synth(text, voice, rate, mp3))
            if words:
                return words
            last = RuntimeError("voice returned no words")
        except Exception as e:  # noqa: BLE001 - transient network/voice errors
            last = e
        wait = 2.0 + 2.5 * i
        print(f"  · voice attempt {i + 1}/{attempts} failed ({type(last).__name__}); retrying in {wait:.0f}s")
        time.sleep(wait)
    die(f"TTS failed after {attempts} attempts: {last}")


def fake_words(text: str, total: float) -> list[dict]:
    """Fallback when a voice returns no word boundaries."""
    tokens = text.split()
    if not tokens:
        return []
    weights = [len(t) + 1 for t in tokens]
    span = sum(weights)
    t, out = 0.0, []
    for tok, w in zip(tokens, weights):
        d = total * w / span
        out.append({"text": tok, "start": t, "end": t + d})
        t += d
    return out


def audio_duration(ffmpeg: str, path: Path) -> float:
    probe = str(Path(ffmpeg).with_name(Path(ffmpeg).name.replace("ffmpeg", "ffprobe")))
    if Path(probe).exists():
        r = subprocess.run(
            [probe, "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)],
            capture_output=True, text=True,
        )
        try:
            return float(r.stdout.strip())
        except ValueError:
            pass
    return 0.0


# ---------------------------------------------------------------- captions

def group_cues(words: list[dict], max_words: int = 3, max_chars: int = 16) -> list[dict]:
    cues, cur = [], []

    def flush():
        nonlocal cur
        if cur:
            cues.append({"text": " ".join(x["text"] for x in cur), "start": cur[0]["start"],
                         "end": cur[-1]["end"], "words": list(cur)})
            cur = []

    for w in words:
        # close the current cue BEFORE adding a word that would overflow the
        # line box (keeps bold karaoke captions off the frame edges)
        if cur and len(w["text"]) + 1 + sum(len(x["text"]) for x in cur) > max_chars:
            flush()
        cur.append(w)
        text = " ".join(x["text"] for x in cur)
        if len(cur) >= max_words or re.search(r"[.!?,;:]$", w["text"]):
            flush()
    flush()

    # hold each cue until the next one starts so there is no flicker gap
    for i in range(len(cues) - 1):
        cues[i]["end"] = max(cues[i]["end"], cues[i + 1]["start"])
    for c in cues:
        if c["end"] - c["start"] < 0.35:
            c["end"] = c["start"] + 0.35
    return cues


def ts(sec: float) -> str:
    sec = max(sec, 0)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def karaoke_text(cue: dict, cue_end: float | None = None) -> str:
    """Build ASS karaoke text: {\\k<cs>}WORD ... with a trailing gap to cue end."""
    words = cue.get("words")
    if not words:
        words = [{"text": cue["text"], "start": cue["start"], "end": cue.get("end", cue_end or cue["start"])}]
    end = cue["end"] if cue_end is None else cue_end
    parts = []
    used_cs = 0
    for w in words:
        dur_cs = max(1, int(round((w["end"] - w["start"]) * 100)))
        used_cs += dur_cs
        word = w["text"].upper().replace("\n", " ")
        parts.append(f"{{\\k{dur_cs}}}{word} ")
    cue_cs = max(1, int(round((end - cue["start"]) * 100)))
    remaining = cue_cs - used_cs
    if remaining > 0:
        parts.append(f"{{\\k{remaining}}}")
    return "".join(parts)


def write_ass(cues: list[dict], path: Path, font: str, size: int, color: str, margin_v: int,
              caps: str = "phrase", highlight: str = "&H0000E5FF"):
    if caps == "karaoke":
        style = (f"Style: Main,{font},{size},{highlight},{color},&H00000000,&H80000000,"
                 f"-1,0,0,0,100,100,0,0,1,9,2,2,90,90,{margin_v},1")
    else:
        style = (f"Style: Main,{font},{size},{color},&H000000FF,&H00000000,&H80000000,"
                 f"-1,0,0,0,100,100,0,0,1,9,2,2,90,90,{margin_v},1")
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{style}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for c in cues:
        if caps == "karaoke":
            text = karaoke_text(c)
        else:
            text = c["text"].upper().replace("\n", " ")
        lines.append(f"Dialogue: 0,{ts(c['start'])},{ts(c['end'])},Main,,0,0,0,,{text}")
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


def write_srt(cues: list[dict], path: Path):
    def s(t):
        h = int(t // 3600); m = int((t % 3600) // 60); sec = int(t % 60); ms = int((t % 1) * 1000)
        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

    body = []
    for i, c in enumerate(cues, 1):
        body.append(f"{i}\n{s(c['start'])} --> {s(c['end'])}\n{c['text'].upper()}\n")
    path.write_text("\n".join(body), encoding="utf-8")


# ---------------------------------------------------------------- background

def gradient(path: Path, top: tuple[int, int, int], bottom: tuple[int, int, int]):
    from PIL import Image, ImageChops

    ramp = Image.linear_gradient("L").resize((W, H))
    img = Image.composite(Image.new("RGB", (W, H), bottom), Image.new("RGB", (W, H), top), ramp)

    # soft centre glow so it is not a flat wall of colour
    from PIL import ImageFilter

    glow = (
        Image.radial_gradient("L").resize((W, H))
        .point(lambda v: max(0, 40 - v // 7))
        .filter(ImageFilter.GaussianBlur(60))
    )
    img = Image.composite(Image.new("RGB", (W, H), (58, 38, 88)), img, glow)

    # dither: kills the banding that 8-bit yuv420p causes in dark gradients
    n = Image.effect_noise((W, H), 10).convert("L").point(lambda v: v // 9)
    img = ImageChops.add(img, Image.merge("RGB", (n, n, n)))
    img.save(path)


def build_bg(ffmpeg: str, bg: Path | None, seconds: float, work: Path) -> tuple[Path, bool]:
    """Returns (path, is_video)."""
    if bg and bg.exists():
        return bg, bg.suffix.lower() in {".mp4", ".mov", ".webm", ".mkv"}
    fallback = work / "bg.png"
    gradient(fallback, (18, 22, 34), (42, 24, 60))
    return fallback, False


# ---------------------------------------------------------------- compose

def compose(ffmpeg: str, bg: Path, is_video: bool, audio: Path, ass: Path,
            out: Path, seconds: float, crf: int):
    frames = max(int(math.ceil(seconds * FPS)), FPS)
    ass_rel = ass.name  # cwd is the work dir, so no drive-colon escaping problems

    if is_video:
        vf = (
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},fps={FPS},setsar=1,"
            f"subtitles={ass_rel}[v]"
        )
        inputs = ["-stream_loop", "-1", "-i", str(bg), "-i", str(audio)]
    else:
        vf = (
            f"[0:v]scale={W*2}:{H*2},"
            f"zoompan=z='min(zoom+0.0006,1.22)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={W}x{H}:fps={FPS},"
            f"subtitles={ass_rel}[v]"
        )
        inputs = ["-i", str(bg), "-i", str(audio)]

    cmd = [
        ffmpeg, "-y", *inputs,
        "-filter_complex", vf,
        "-map", "[v]", "-map", "1:a",
        "-t", f"{seconds:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
        "-movflags", "+faststart",
        str(out),
    ]
    print("· encoding...")
    r = subprocess.run(cmd, cwd=ass.parent, capture_output=True, text=True)
    if r.returncode != 0:
        die("ffmpeg failed:\n" + (r.stderr or "")[-2500:])


# ---------------------------------------------------------------- music bed

def _lib_bed(ffmpeg: str, work: Path, seconds: float, seed: int) -> tuple[Path, dict] | None:
    """Cut the highest-energy window of the script's library track and peak-normalise it."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import music_lib
    except Exception as exc:
        print(f"  · music library unavailable: {exc}")
        return None
    entry = music_lib.pick(seed)
    if not entry:
        return None
    track = Path(music_lib.MUSIC_DIR) / entry["file"]
    if not track.is_file():
        return None
    dur = seconds + 0.15
    start = music_lib.peak_start(ffmpeg, track, dur)
    bed = work / "bed.wav"
    fade_out = max(0.0, dur - 0.3)
    af = (
        f"atrim=start={start:.3f}:duration={dur:.3f},asetpts=PTS-STARTPTS,"
        "aresample=48000,highpass=f=45,"
        "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=250,"
        "loudnorm=I=-20:TP=-1.5:LRA=8,aresample=48000,"
        f"afade=t=in:st=0:d=0.15,afade=t=out:st={fade_out:.3f}:d=0.3"
    )
    r = subprocess.run(
        [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(track),
         "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(bed)],
        capture_output=True, text=True,
    )
    if r.returncode != 0 or not bed.exists() or bed.stat().st_size < 2000:
        print("  · library track bed failed:", (r.stderr or "")[-300:])
        return None
    return bed, entry


def mix_music(ffmpeg: str, voice: Path, work: Path, seconds: float, seed: int,
              volume: float = 1.0, mode: str = "auto") -> tuple[Path | None, dict]:
    """Build an audible music bed and duck-mix it under the voiceover.

    mode: auto = library track if available, else procedural synth;
          track = library track only (falls back to synth if missing);
          synth = built-in procedural beat.
    Returns (mixed WAV or None, info dict). Any failure falls back to a quieter
    music bed or voice-only so a music problem can never break a render.
    """
    bed, info = None, {}
    if mode in ("auto", "track", "library"):
        res = _lib_bed(ffmpeg, work, seconds, seed)
        if res:
            bed, entry = res
            info = {"mode": "library", **entry}
    if bed is None:
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import music_gen
            bed = work / "bed.wav"
            music_gen.generate_bed(bed, seconds + 0.4, seed=seed, gain=1.0)
            info = {"mode": "synth", "title": f"synth beat #{seed}"}
        except Exception as exc:
            print(f"  · music skipped: {exc}")
            return None, info
    try:
        mix = work / "mix.wav"
        mvol = max(0.0, float(volume))
        # Bed sits around -20 LUFS before ducking; sidechaincompress pulls it
        # down ~6-8 dB while the narrator speaks (threshold 0.03 = -30 dBFS,
        # ratio 6) so speech stays clear but the beat is clearly audible in gaps.
        fc = (
            "[0:a]aresample=48000,volume=0.95,asplit=2[v1][vsc];"
            f"[1:a]aresample=48000,volume={mvol:.3f}[bed];"
            "[bed][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[duck];"
            "[v1][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.97:level=false[a]"
        )
        cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
               "-i", str(voice), "-i", str(bed),
               "-filter_complex", fc, "-map", "[a]",
               "-t", f"{seconds + 0.25:.3f}", "-ar", "48000", "-ac", "2",
               "-c:a", "pcm_s16le", str(mix)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not mix.exists() or mix.stat().st_size < 2000:
            print("  · music mix failed, using voice only:", (r.stderr or "")[-300:])
            return None, info
        return mix, info
    except Exception as exc:  # pragma: no cover
        print(f"  · music skipped: {exc}")
        return None, info


# ---------------------------------------------------------------- frame compose

def compose_frames(ffmpeg: str, renderer, audio: Path, ass: Path, out: Path,
                   cues: list[dict], seconds: float, meta: dict, crf: int):
    """Pipe renderer frames into ffmpeg, then burn the ASS captions in."""
    from themes import CYCLE

    title = meta.get("title", "")
    counter = meta.get("counter", "")
    frames = max(int(math.ceil(seconds * FPS)), FPS)
    log = ass.parent / "ffmpeg.log"

    cmd = [
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-filter_complex", f"[0:v]subtitles={ass.name}[v]",
        "-map", "[v]", "-map", "1:a",
        "-t", f"{seconds:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
        "-movflags", "+faststart",
        str(out),
    ]
    print(f"· rendering {frames} frames...")
    with open(log, "wb") as errf:
        proc = subprocess.Popen(cmd, cwd=ass.parent, stdin=subprocess.PIPE, stderr=errf)
        assert proc.stdin is not None
        for i in range(frames):
            t = i / FPS
            idx = 0
            for j, c in enumerate(cues):
                if c["start"] <= t:
                    idx = j
            pose = CYCLE[idx % len(CYCLE)]
            img = renderer.frame(t, pose, seconds, title, counter, t / seconds)
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        rc = proc.wait()
    if rc != 0:
        die("ffmpeg failed:\n" + log.read_text(encoding="utf-8", errors="replace")[-2500:])


def compose_stickman(ffmpeg: str, audio: Path, ass: Path, out: Path,
                     cues: list[dict], seconds: float, meta: dict, crf: int):
    from themes import get_renderer

    renderer = get_renderer("stickman", meta, ROOT)
    compose_frames(ffmpeg, renderer, audio, ass, out, cues, seconds, meta, crf)


# ---------------------------------------------------------------- one video

def make_one(ffmpeg: str, script_path: Path, args) -> Path:
    name = script_path.stem
    work = OUT / name
    work.mkdir(parents=True, exist_ok=True)

    text, meta = read_script(script_path)
    if not text:
        die(f"{script_path.name} is empty.")

    words_estimate = len(text.split())
    print(f"· {name}: {words_estimate} words (~{words_estimate/2.6:.0f}s of speech)")

    voice = VOICES.get((args.voice or meta.get("voice") or "andrew").lower(),
                       args.voice or meta.get("voice") or "andrew")
    rate = args.rate or meta.get("rate") or "+8%"
    mp3 = work / "voice.mp3"
    print(f"· generating voiceover ({voice})")
    words = synth_with_retry(text, voice, rate, mp3)

    dur = audio_duration(ffmpeg, mp3)
    if dur <= 0 and words:
        print("  · ffprobe unavailable, timing from word boundaries")
        dur = words[-1]["end"] + 0.25
    if dur <= 0:
        die("Could not read the audio duration. Is ffprobe installed with ffmpeg?")
    if not words:
        print("  · no word timings from this voice, estimating")
        words = fake_words(text, dur)

    dur = min(dur, args.max_seconds)
    cues = group_cues(words)
    ass = work / "captions.ass"
    write_ass(cues, ass, args.font, args.size, args.color, args.margin_v,
              caps=args.caps, highlight=args.highlight)
    write_srt(cues, work / "captions.srt")

    music = (getattr(args, "music", "auto") or "auto").lower()
    seed = int(name[:3]) if name[:3].isdigit() else sum(map(ord, name)) % 97
    track = mp3
    sidecar = OUT / f"{name}.music.json"
    if music == "off":
        try:
            sidecar.write_text(json.dumps({"mode": "off"}) + "\n", encoding="utf-8")
        except Exception:
            pass
    else:
        vol = float(getattr(args, "music_volume", 1.0))
        mixed, info = mix_music(ffmpeg, mp3, work, dur, seed, volume=vol, mode=music)
        try:
            sidecar.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except Exception:
            pass
        if mixed is not None:
            track = mixed
            if info.get("mode") == "library":
                print(f"· music bed: {info.get('title')} by {info.get('creator', 'Kevin MacLeod')} "
                      "(audible background, ducked under voice)")
            else:
                print(f"· music bed: synth #{seed} (ducked under voice)")

    out = OUT / f"{name}.mp4"
    theme = (args.theme or meta.get("theme") or "").strip().lower()
    if args.style == "gradient":
        bg_path = Path(args.bg) if args.bg else None
        bg, is_video = build_bg(ffmpeg, bg_path, dur, work)
        compose(ffmpeg, bg, is_video, track, ass, out, dur, args.crf)
    elif theme in ("", "stickman", "classic", "whiteboard"):
        compose_stickman(ffmpeg, track, ass, out, cues, dur, meta, args.crf)
    else:
        from themes import get_renderer

        renderer = get_renderer(theme, meta, ROOT)
        print(f"· theme: {theme}")
        compose_frames(ffmpeg, renderer, track, ass, out, cues, dur, meta, args.crf)
    shutil.copy(work / "captions.srt", OUT / f"{name}.srt")
    print(f"✅ {out}  ({dur:.1f}s)")
    return out


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description="Text file -> finished vertical Short.")
    p.add_argument("script", nargs="?", help="path to a .txt script")
    p.add_argument("--all", action="store_true", help="process every .txt in scripts-text/")
    p.add_argument("--voices", action="store_true", help="list voice shortcuts")
    p.add_argument("--voice", default=None,
                   help="voice shortcut or full edge-tts name (script #voice: is used when omitted)")
    p.add_argument("--rate", default=None, help="e.g. +8%%, -5%% (script #rate: is used when omitted)")
    p.add_argument("--style", default="stickman", choices=["stickman", "gradient"])
    p.add_argument("--theme", default="",
                   help="override the visual theme from the script's #theme: line "
                        "(blueprint, magazine, scrapbook, terminal, neon)")
    p.add_argument("--bg", default="", help="background image or video (gradient style only)")
    p.add_argument("--font", default="Arial" if os.name == "nt" else "DejaVu Sans")
    p.add_argument("--size", type=int, default=92)
    p.add_argument("--color", default="&H00FFFFFF", help="BASE text colour, ASS BGR hex. yellow = &H0000E5FF")
    p.add_argument("--caps", default="phrase", choices=["phrase", "karaoke"],
                   help="caption mode: phrase = whole phrase at once (default), "
                        "karaoke = highlight the active word as it is spoken")
    p.add_argument("--highlight", default="&H0000E5FF",
                   help="active-word colour for --caps karaoke, ASS BGR hex (default yellow &H0000E5FF)")
    p.add_argument("--margin-v", type=int, default=430)
    p.add_argument("--crf", type=int, default=21)
    p.add_argument("--music", default="auto", choices=["auto", "track", "synth", "off"],
                   help="background music: auto = licensed library track if present else synth (default), "
                        "track = library only, synth = procedural beat, off = voice only")
    p.add_argument("--music-volume", type=float, default=1.0,
                   help="music bed gain multiplier (default 1.0)")
    p.add_argument("--max-seconds", type=float, default=59)
    args = p.parse_args()

    if args.voices:
        for k, v in VOICES.items():
            print(f"{k:<8} {v}")
        return

    ffmpeg = find_ffmpeg()
    OUT.mkdir(parents=True, exist_ok=True)

    if args.all:
        files = sorted((ROOT / "scripts-text").glob("*.txt"))
        if not files:
            die("No .txt files in scripts-text/")
        for f in files:
            make_one(ffmpeg, f, args)
            time.sleep(1.5)  # gentle on the online TTS service during bulk renders
        return

    if not args.script:
        die("Give me a script path, or --all, or --voices.")
    path = Path(args.script)
    if not path.exists():
        die(f"Not found: {path}")
    make_one(ffmpeg, path, args)


if __name__ == "__main__":
    main()
