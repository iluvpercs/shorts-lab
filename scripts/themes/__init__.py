#!/usr/bin/env python3
"""Theme renderer registry + shared helpers for the multi-style Shorts pipeline.

A theme module lives at ``scripts/themes/<name>.py`` and must expose::

    NAME = "<name>"
    def build(meta: dict, root: Path) -> Renderer

``meta`` is a script's lowercase metadata dict (title, counter, palette,
photos, theme, voice, ...). ``root`` is the project root; photos live under
``root / "assets" / "photos" / "<key>" / *.jpg``.

The returned renderer must implement::

    frame(t, pose, duration, title, counter, progress) -> PIL.Image

returning a 1080x1920 RGB image for time ``t`` (seconds) of a ``duration``
second video. ``pose`` is one of ``stickman.CYCLE`` values, ``progress`` is
``t / duration`` in 0..1. Frames are piped raw RGB into ffmpeg and captions
(ASS karaoke) are burned in afterwards around y ~ 1330-1620, so keep primary
visuals above y ~ 1300 or give captions a dark backing.

Only stdlib + Pillow are allowed inside theme modules. Public API of the
theme: ``build(meta, root)`` and ``Renderer.frame(...)``.
"""
from __future__ import annotations

import functools
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageOps

W, H, FPS = 1080, 1920, 30

PHOTO_KEYS = [
    "router", "wifi", "ethernet", "laptop", "desktop", "monitor", "keyboard",
    "cpu", "gpu", "ssd", "usb", "cable", "phone", "android", "windows",
    "terminal", "security", "server", "tools", "desk",
]

# ------------------------------------------------------------------ fonts
_FONT_KINDS = {
    "sans": [
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "display": [
        "C:/Windows/Fonts/ariblk.ttf",
        "C:/Windows/Fonts/impact.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "mono": [
        "C:/Windows/Fonts/consolab.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationMono-Bold.ttf",
    ],
    "mono-regular": [
        "C:/Windows/Fonts/consola.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ],
    "serif": [
        "C:/Windows/Fonts/georgiab.ttf",
        "C:/Windows/Fonts/timesbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSerif-Bold.ttf",
    ],
    "serif-italic": [
        "C:/Windows/Fonts/georgiai.ttf",
        "C:/Windows/Fonts/timesi.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
    ],
}
_font_path_cache: dict[str, str | None] = {}
_font_cache: dict[tuple[str, int], object] = {}


def _font_path(kind: str) -> str | None:
    if kind not in _font_path_cache:
        found = None
        for p in _FONT_KINDS.get(kind, _FONT_KINDS["sans"]):
            if Path(p).exists():
                found = p
                break
        _font_path_cache[kind] = found
    return _font_path_cache[kind]


def font(size: int, kind: str = "sans"):
    """Cached FreeType font. kind: sans | display | mono | mono-regular | serif | serif-italic."""
    key = (kind, int(size))
    if key not in _font_cache:
        from PIL import ImageFont

        path = _font_path(kind)
        if path:
            _font_cache[key] = ImageFont.truetype(path, int(size))
        else:
            try:
                _font_cache[key] = ImageFont.load_default(size=int(size))
            except TypeError:
                _font_cache[key] = ImageFont.load_default()
    return _font_cache[key]


def wrap_lines(draw, text: str, fnt, max_w: int) -> list[str]:
    """Word-wrap text to max_w pixels using the given draw + font."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, text: str, max_w: int, start_size: int, kind: str = "sans", min_size: int = 12):
    size = int(start_size)
    while size > min_size:
        f = font(size, kind)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return font(min_size, kind)


# ------------------------------------------------------------------ colours
# Named accent colours used across themes via script metadata ``#palette:``.
ACCENT_HEX = {
    "amber": "#FFC12E",
    "yellow": "#FFD23F",
    "gold": "#E8B23A",
    "orange": "#FF9F43",
    "coral": "#FF6B6B",
    "red": "#EF4444",
    "crimson": "#E63956",
    "rose": "#FF5C8A",
    "pink": "#FF7EB6",
    "magenta": "#FF4FD8",
    "violet": "#A78BFA",
    "purple": "#8B5CF6",
    "indigo": "#6366F1",
    "blue": "#3B82F6",
    "sky": "#57B8FF",
    "cyan": "#3BD4F0",
    "teal": "#2EC4B6",
    "mint": "#8FE3C0",
    "lime": "#B6E84B",
    "green": "#4CD964",
    "forest": "#2F9E5B",
    "ocean": "#1D9BD1",
    "sunset": "#FF7A59",
    "white": "#FFFFFF",
    "cream": "#F3EEE2",
    "mono": "#FFFFFF",
    "gray": "#9CA3AF",
}


def hex_rgb(value, default: str | tuple[int, int, int] = "#FFFFFF") -> tuple[int, int, int]:
    """Parse '#RRGGBB', a named ACCENT_HEX colour, or an (r,g,b) tuple."""
    if isinstance(value, (tuple, list)) and len(value) == 3:
        return tuple(int(v) for v in value)  # type: ignore[return-value]
    s = str(value or "").strip().lower()
    s = ACCENT_HEX.get(s, s)
    if not s:
        return hex_rgb(default)
    if s.startswith("0x"):
        s = "#" + s[2:]
    m = re.fullmatch(r"#?([0-9a-f]{6})", s)
    if not m:
        return hex_rgb(default)
    h = m.group(1)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def accent(meta: dict, default: str = "amber") -> tuple[int, int, int]:
    """Accent colour for a script from metadata (#palette / #accent / #color)."""
    for k in ("palette", "accent", "color"):
        v = (meta or {}).get(k, "").strip()
        if v and v.lower() in ACCENT_HEX or re.fullmatch(r"#?[0-9a-fA-F]{6}", v or ""):
            return hex_rgb(v, default)
    return hex_rgb(default)


def mix(a, b, k: float) -> tuple[int, int, int]:
    """Blend two RGB colours: k=0 -> a, k=1 -> b."""
    k = max(0.0, min(1.0, k))
    return tuple(int(round(a[i] + (b[i] - a[i]) * k)) for i in range(3))


def luminance(rgb) -> float:
    return (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255.0


def darken(rgb, k: float):
    return mix(rgb, (0, 0, 0), k)


def lighten(rgb, k: float):
    return mix(rgb, (255, 255, 255), k)


# ------------------------------------------------------------------ photos
_IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}


@functools.lru_cache(maxsize=64)
def _photo_pool(photos_str: str, root_str: str) -> tuple[Path, ...]:
    root = Path(root_str)
    base = root / "assets" / "photos"
    if not base.is_dir():
        return ()
    all_photos = tuple(sorted(p for p in base.rglob("*") if p.suffix.lower() in _IMG_EXT
                              and p.is_file() and not p.name.startswith("_")))
    keys = [k.strip().lower() for k in re.split(r"[,\s;]+", photos_str or "") if k.strip()]
    picked: list[Path] = []
    for key in keys:
        kd = base / key
        if kd.is_dir():
            hits = sorted(p for p in kd.iterdir()
                          if p.suffix.lower() in _IMG_EXT and p.is_file()
                          and not p.name.startswith("_"))
            if hits:
                # Up to 4 photos per key so videos don't reuse the same two shots.
                picked.extend(hits[:4])
                continue
        # explicit filename anywhere under assets/photos
        for p in all_photos:
            if p.stem.lower() == key or p.name.lower() == key:
                picked.append(p)
                break
    if picked:
        return tuple(picked)
    return all_photos


def photo_pool(meta: dict, root) -> tuple[Path, ...]:
    """Pool of photo paths for the script: keys from ``#photos:`` first, else all."""
    return _photo_pool(str((meta or {}).get("photos", "")), str(root))


@functools.lru_cache(maxsize=128)
def _load_photo_cached(path_str: str) -> Image.Image | None:
    try:
        with Image.open(path_str) as im:
            im = im.convert("RGB")
            im.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
            return im.copy()
    except Exception:
        return None


def load_photo(path) -> Image.Image | None:
    """Load a photo as RGB, max side 1600 px (cached)."""
    return _load_photo_cached(str(path))


@functools.lru_cache(maxsize=256)
def _fit_cached(path_str: str, w: int, h: int) -> Image.Image | None:
    im = load_photo(path_str)
    if im is None:
        return None
    try:
        return ImageOps.fit(im, (int(w), int(h)), method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))
    except Exception:
        return None


def photo_fit(path, w: int, h: int) -> Image.Image | None:
    """Center-cropped (cover) photo resized to exactly wxh (cached)."""
    return _fit_cached(str(path), int(w), int(h))


def photo_at(meta: dict, root, index: int, w: int, h: int) -> Image.Image | None:
    """Pick a photo from the script's pool (round-robin by index), fitted to wxh."""
    pool = photo_pool(meta, root)
    if not pool:
        return None
    return photo_fit(pool[index % len(pool)], w, h)


@functools.lru_cache(maxsize=64)
def _tint_cached(path_str: str, w: int, h: int, rgb: tuple[int, int, int], amount: float, gray: bool):
    im = photo_fit(path_str, w, h)
    if im is None:
        return None
    out = ImageOps.grayscale(im).convert("RGB") if gray else im.copy()
    if amount > 0:
        solid = Image.new("RGB", out.size, rgb)
        out = Image.blend(out, solid, max(0.0, min(1.0, amount)))
    return out


def photo_tinted(meta: dict, root, index: int, w: int, h: int,
                 rgb=(255, 255, 255), amount: float = 0.35, gray: bool = False) -> Image.Image | None:
    """Photo with a soft colour wash (cached). amount 0..1."""
    pool = photo_pool(meta, root)
    if not pool:
        return None
    p = pool[index % len(pool)]
    return _tint_cached(str(p), int(w), int(h), tuple(rgb), float(amount), bool(gray))


def cover(im: Image.Image, w: int, h: int) -> Image.Image:
    """Crop/resize any PIL image to cover wxh."""
    return ImageOps.fit(im, (int(w), int(h)), method=Image.Resampling.LANCZOS)


def grain(im: Image.Image, strength: int = 8) -> Image.Image:
    """Add subtle paper/film noise (returns new image)."""
    n = Image.effect_noise(im.size, float(strength)).convert("L").point(lambda v: v // 10)
    return ImageChops.add(im, Image.merge("RGB", (n, n, n)))


# ------------------------------------------------------------------ stickman pose data
_CYCLE = ["point", "explain", "open", "shrug", "point", "cheer", "explain", "think", "open"]
POSES = {
    "idle": ((-16, -8), (16, 8)),
    "walk": ((-34, -20), (34, 22)),
    "point": ((-22, -14), (118, 138)),
    "explain": ((-28, -58), (66, 102)),
    "shrug": ((-72, -152), (72, 152)),
    "cheer": ((-150, -166), (150, 166)),
    "think": ((-20, -12), (34, 170)),
    "open": ((-82, -112), (82, 112)),
    "stop": ((-20, -14), (95, 178)),
}
CYCLE = _CYCLE
_COUNTER_RE = re.compile(r"^(.*?)(\d+)\s*/\s*(\d+)\s*$")


def progress_counter(counter: str, progress: float) -> str:
    """'LIE 1/3' -> 'LIE 1/3' then 'LIE 2/3' then 'LIE 3/3' as progress goes 0->1."""
    m = _COUNTER_RE.match((counter or "").strip())
    if not m:
        return counter
    prefix, cur, total = m.group(1), m.group(2), int(m.group(3))
    if total <= 0:
        return counter
    p = max(0.0, min(progress, 0.9999))
    idx = max(1, min(total, 1 + int(p * total)))
    return f"{prefix}{idx:0{len(cur)}d}/{total}"


def pose_at(cues: list[dict], t: float) -> str:
    """Same pose cycling rule as make_short.compose_stickman."""
    idx = 0
    for j, c in enumerate(cues):
        if c["start"] <= t:
            idx = j
    return CYCLE[idx % len(CYCLE)]


# ------------------------------------------------------------------ registry
class _StickmanAdapter:
    """Wraps the original stickman renderer with the theme renderer interface."""

    def __init__(self, meta: dict):
        from stickman import StickmanRenderer

        self.r = StickmanRenderer()
        self.title = meta.get("title", "")
        self.counter = meta.get("counter", "")

    def frame(self, t, pose, duration, title, counter, progress):
        return self.r.frame(t, pose, duration, title or self.title, counter or self.counter, progress)


_THEME_NAMES = ("blueprint", "magazine", "scrapbook", "terminal", "neon")


def get_renderer(theme: str, meta: dict, root, **kwargs):
    """Return a renderer for ``theme`` (or the classic stickman adapter)."""
    theme = (theme or meta.get("theme") or "").strip().lower()
    if theme in ("", "stickman", "classic", "whiteboard"):
        return _StickmanAdapter(meta)
    if theme in ("gradient",):
        raise ValueError("gradient uses the ffmpeg path, not get_renderer")
    import importlib

    mod = importlib.import_module(f"themes.{theme}")
    return mod.build(meta, Path(root))
