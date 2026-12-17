#!/usr/bin/env python3
"""Scrapbook / corkboard desk-collage theme.

Warm handmade board: speckled cork texture, polaroid prints held by masking
tape and push-pins, a torn paper scrap carrying the ink stickman, an index-card
title with a paperclip, a sticky-note counter badge and a stitched progress
thread along a torn charcoal caption band.

Only stdlib + Pillow.  Static layers (cork, paper, torn masks, polaroids,
title card) are built once and cached; ``frame`` only pastes cached patches and
draws the stickman as vectors.
"""
from __future__ import annotations

import functools
import math
import random
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from themes import (W, H, POSES, ACCENT_HEX, font, hex_rgb, mix, photo_at,
                    progress_counter, wrap_lines)

NAME = "scrapbook"

# ------------------------------------------------------------------ palette
CORK = (196, 156, 110)
CORK_DARK = (150, 108, 68)
CORK_LIGHT = (232, 202, 162)
PAPER = (248, 244, 233)
CREAM = (243, 236, 220)
INK = (38, 32, 27)
PENCIL = (126, 114, 98)
CHARCOAL = (36, 31, 28)

# scrap geometry (canvas coords of the paper scrap centre)
SCRAP_W, SCRAP_H = 566, 646
SCRAP_CX, SCRAP_CY = 540, 992
GROUND_LOCAL = 232.0
BAND_Y, BAND_H = 1288, 424

# photo slots per scene: (cx, cy, photo w, photo h, rotation deg)
SCENES = {
    "1": [(858, 618, 300, 348, 6), (838, 900, 272, 300, -4)],
    "2": [(838, 600, 296, 336, -7), (194, 1058, 250, 286, 5)],
    "3": [(300, 570, 278, 300, -5), (740, 520, 292, 270, 4),
          (930, 900, 236, 262, -3)],
}
PHOTO_IDX = {"1": [0, 1], "2": [1, 2], "3": [0, 2, 1]}
DECOR = {
    "1": [("note", "TIP", (100, 500), -7), ("star", "", (1000, 1150), 0)],
    "2": [("note", "FIX", (100, 700), 6), ("star", "", (995, 1230), 0)],
    "3": [("note", "WOW", (110, 1010), 5), ("star", "", (1000, 1240), 0)],
}


def _lum(c) -> float:
    return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255.0


def _accent(meta: dict, default: str = "coral") -> tuple:
    """Palette colour for a script.

    ``themes.accent`` / ``themes.hex_rgb`` only match lowercase hex, while
    ``ACCENT_HEX`` stores uppercase values, so named palettes fall back to
    white there.  Normalise the name/hex ourselves before delegating.
    """
    for k in ("palette", "accent", "color"):
        v = str((meta or {}).get(k, "") or "").strip().lower()
        if not v:
            continue
        v = ACCENT_HEX.get(v, v).strip().lower()
        if re.fullmatch(r"#?[0-9a-f]{6}", v):
            return hex_rgb(v)
    v = ACCENT_HEX.get(default.lower(), default.lower()).strip().lower()
    return hex_rgb(v, (255, 107, 107))


def _clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def _step(p, ang_deg, length):
    """Angle 0 = straight down, positive rotates toward +x (stickman.py rule)."""
    a = math.radians(ang_deg)
    return (p[0] + length * math.sin(a), p[1] + length * math.cos(a))


# ------------------------------------------------------------------ textures
def _torn_mask(w: int, h: int, seed: int, amp: int = 10, step: int = 30) -> Image.Image:
    """Deckle-edged rectangle mask with a ragged perimeter."""
    rnd = random.Random(seed)
    pts = []

    def edge(x0, y0, x1, y1, nx, ny):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(n):
            k = i / n
            pts.append((x0 + (x1 - x0) * k + rnd.uniform(-amp, amp) * nx,
                        y0 + (y1 - y0) * k + rnd.uniform(-amp, amp) * ny))

    m = amp + 1
    edge(m, m, w - m, m, 0, 1)
    edge(w - m, m, w - m, h - m, 1, 0)
    edge(w - m, h - m, m, h - m, 0, 1)
    edge(m, h - m, m, m, 1, 0)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    return mask


@functools.lru_cache(maxsize=64)
def _paper_texture(w: int, h: int, base: tuple, seed: int) -> Image.Image:
    im = Image.new("RGB", (w, h), base)
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(max(40, int(w * h / 900))):
        x, y = rnd.randrange(w), rnd.randrange(h)
        r = rnd.choice((1, 1, 2))
        d.ellipse((x - r, y - r, x + r, y + r),
                  fill=mix(base, (150, 140, 118), rnd.uniform(0.02, 0.10)))
    n = Image.effect_noise((w, h), 12).convert("L").point(lambda v: (v - 128) // 12)
    return ImageChops.add(im, Image.merge("RGB", (n, n, n)))


def _paper_scrap(w: int, h: int, base: tuple, seed: int, amp: int = 10) -> Image.Image:
    mask = _torn_mask(w, h, seed, amp)
    out = _paper_texture(w, h, base, seed).convert("RGBA")
    out.putalpha(mask)
    edge = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(5)))
    ec = Image.new("RGBA", (w, h), mix(base, (118, 98, 76), 0.30) + (255,))
    ec.putalpha(edge.point(lambda v: int(v * 0.5)))
    out.alpha_composite(ec)
    return out


def _drop(rgba: Image.Image, blur: int = 11, alpha: int = 82,
          off=(6, 12), pad: int = 26) -> Image.Image:
    """Add a soft drop shadow around a rotated RGBA patch."""
    w, h = rgba.size
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a = rgba.getchannel("A").point(lambda v: int(v * alpha / 255))
    sh = Image.new("RGBA", rgba.size, (26, 18, 12, 255))
    sh.putalpha(a)
    tmp = Image.new("RGBA", out.size, (0, 0, 0, 0))
    tmp.paste(sh, (pad + off[0], pad + off[1]))
    out.alpha_composite(tmp.filter(ImageFilter.GaussianBlur(blur)))
    out.alpha_composite(rgba, (pad, pad))
    return out


@functools.lru_cache(maxsize=48)
def _tape(w: int, h: int, rgb: tuple, alpha: int, angle: int) -> Image.Image:
    """Masking-tape strip with torn ends, sheen and faint fibres."""
    rnd = random.Random(w * 7 + h * 3 + len(rgb))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    x = 0
    while x < w:
        pts.append((x, rnd.uniform(0, 3)))
        x += 11
    pts.append((w, 1))
    pts.append((w - rnd.uniform(3, 10), h * 0.5))
    pts.append((w, h - 1))
    x = w
    while x > 0:
        pts.append((x, h - rnd.uniform(0, 3)))
        x -= 11
    pts.append((0, h - 1))
    pts.append((rnd.uniform(3, 10), h * 0.5))
    d.polygon(pts, fill=rgb + (alpha,))
    d.line(pts + [pts[0]], fill=mix(rgb, (120, 100, 70), 0.35) + (min(255, alpha),), width=2)
    for k in (0.3, 0.55, 0.78):
        d.line((4, h * k, w - 4, h * k + rnd.uniform(-2, 2)),
               fill=mix(rgb, (255, 255, 255), 0.55) + (70,), width=1)
    return im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)


@functools.lru_cache(maxsize=16)
def _pin(r: int, rgb: tuple) -> Image.Image:
    s = r * 2 + 14
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    d.ellipse((c - r - 1, c - r + 3, c + r + 3, c + r + 7), fill=(30, 20, 14, 60))
    d.ellipse((c - r, c - r, c + r, c + r), fill=mix(rgb, (0, 0, 0), 0.30) + (255,))
    d.ellipse((c - r + 2, c - r + 2, c + r - 2, c + r - 2), fill=rgb + (255,))
    d.ellipse((c - r * 0.52, c - r * 0.66, c + r * 0.02, c - r * 0.20),
              fill=(255, 255, 255, 150))
    return im


@functools.lru_cache(maxsize=4)
def _vignette() -> Image.Image:
    sw, sh = 54, 96
    v = Image.new("L", (sw, sh))
    px = v.load()
    for y in range(sh):
        for x in range(sw):
            dx = (x / (sw - 1) - 0.5) * 2.0
            dy = (y / (sh - 1) - 0.5) * 2.0
            r = math.hypot(dx * 0.82, dy * 0.72)
            k = _clamp((r - 0.50) / 0.90)
            px[x, y] = int(255 * (1.0 - 0.32 * k))
    return v.resize((W, H), Image.Resampling.BICUBIC).convert("RGB")


@functools.lru_cache(maxsize=1)
def _cork() -> Image.Image:
    im = Image.new("RGB", (W, H), CORK)
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for _ in range(78):                       # soft tonal blotches
        x, y = rnd.randrange(-70, W + 70), rnd.randrange(-70, H + 70)
        rx, ry = rnd.randint(46, 132), rnd.randint(34, 104)
        c = mix(CORK, CORK_DARK if rnd.random() < 0.5 else CORK_LIGHT,
                rnd.uniform(0.05, 0.14))
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=c)
    for _ in range(5200):                     # cork speckles
        x, y = rnd.randrange(W), rnd.randrange(H)
        r = rnd.choice((1, 1, 2, 2, 3))
        c = mix(CORK, rnd.choice(((120, 84, 52), (232, 204, 166),
                                  (168, 120, 78), (210, 176, 132))),
                rnd.uniform(0.25, 0.70))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    n = Image.effect_noise((W, H), 14).convert("L").point(lambda v: (v - 128) // 14)
    im = ImageChops.add(im, Image.merge("RGB", (n, n, n)))
    return ImageChops.multiply(im, _vignette())


# ------------------------------------------------------------------ small bits
@functools.lru_cache(maxsize=32)
def _decor_tile(kind: str, word: str, acc: tuple, angle: int) -> Image.Image:
    if kind == "note":
        w = h = 168
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        fill = mix(acc, (255, 255, 255), 0.12)
        d.rectangle((0, 0, w, h), fill=fill + (255,))
        d.polygon([(w, h), (w, h - 40), (w - 40, h)],
                  fill=mix(fill, (0, 0, 0), 0.20) + (255,))
        d.rectangle((7, 7, w - 8, h - 8), outline=mix(fill, (0, 0, 0), 0.10) + (255,), width=2)
        col = INK if _lum(fill) > 0.58 else (252, 248, 238)
        f = font(44, "display")
        tw = d.textlength(word, font=f)
        d.text(((w - tw) / 2, 26), word, font=f, fill=col)
        for i, yy in enumerate((96, 118, 140)):
            d.line((26, yy, w - 26 - (14 if i == 2 else 0), yy), fill=col + (120,), width=4)
        im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        return _drop(im, blur=9, alpha=70, off=(4, 8), pad=20)

    # star sticker
    s = 96
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rr = 40 if i % 2 == 0 else 17
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    d.polygon(pts, fill=mix(acc, (255, 255, 255), 0.30) + (255,))
    d.line(pts + [pts[0]], fill=mix(acc, (0, 0, 0), 0.25) + (255,), width=4, joint="curve")
    d.ellipse((c - 10, c - 12, c - 1, c - 4), fill=(255, 255, 255, 170))
    im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    return _drop(im, blur=7, alpha=60, off=(3, 6), pad=16)


@functools.lru_cache(maxsize=24)
def _title_card(title: str, acc: tuple) -> Image.Image:
    text = " ".join((title or "").split()).upper()
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    size, lines = 88, [""]
    while size >= 38:
        f = font(size, "display")
        lines = wrap_lines(probe, text, f, 660) if text else [""]
        lh = int(size * 1.10)
        if len(lines) <= 3 and 62 + len(lines) * lh + 54 <= 336:
            break
        size -= 3
    f = font(size, "display")
    lines = (lines or [""])[:3]
    lh = int(size * 1.10)
    tw = max(int(probe.textlength(l, font=f)) for l in lines)
    cw = max(440, min(764, tw + 104))
    ch = 62 + len(lines) * lh + 54

    card = _paper_scrap(cw, ch, PAPER, 31, amp=7)
    d = ImageDraw.Draw(card)
    y = 38
    for i, ln in enumerate(lines):
        lw = probe.textlength(ln, font=f)
        d.text(((cw - lw) / 2 + (3 if i % 2 else -3), y), ln, font=f, fill=INK)
        y += lh
    # accent underline dashes under the last line
    ly = y + 10
    total = min(cw - 130, 250)
    x0 = (cw - total) / 2
    seg = total / 5.6
    for i in range(5):
        a = x0 + i * seg * 1.4
        d.line((a, ly, a + seg, ly), fill=acc, width=9)

    pad = 26
    out = Image.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
    out.alpha_composite(card, (pad, pad))
    tp = _tape(168, 48, (242, 229, 194), 205, 9)
    out.alpha_composite(tp, (max(0, pad - 54), max(0, pad - 16)))
    tp2 = _tape(150, 46, (242, 229, 194), 200, -7)
    out.alpha_composite(tp2, (max(0, pad + cw - tp2.width + 44),
                              max(0, pad + ch - tp2.height + 10)))
    pn = _pin(14, acc)
    out.alpha_composite(pn, (pad + cw // 2 - pn.width // 2, pad - 8))
    # paperclip on the left edge
    d2 = ImageDraw.Draw(out)
    clx, cly = pad - 12, pad + ch // 3
    for k, (ow, oh) in enumerate(((30, 96), (18, 70))):
        d2.rounded_rectangle((clx - ow // 2, cly - oh // 2, clx + ow // 2, cly + oh // 2),
                             radius=ow // 2, outline=(168, 168, 176, 255), width=7)
    rot = out.rotate(-1.1, resample=Image.Resampling.BICUBIC, expand=True)
    return _drop(rot, blur=12, alpha=88, off=(7, 13), pad=26)


@functools.lru_cache(maxsize=16)
def _counter_note(text: str, acc: tuple) -> Image.Image:
    w, h = 206, 176
    fill = mix(acc, (255, 255, 255), 0.10)
    im = Image.new("RGBA", (w, h), fill + (255,))
    d = ImageDraw.Draw(im)
    d.polygon([(w, h), (w, h - 38), (w - 38, h)], fill=mix(fill, (0, 0, 0), 0.20) + (255,))
    d.rectangle((6, 6, w - 7, h - 7), outline=mix(fill, (0, 0, 0), 0.12) + (255,), width=2)
    col = INK if _lum(fill) > 0.58 else (252, 248, 238)
    txt = " ".join((text or "").split()).upper()
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    size = 44
    while size > 20:
        f = font(size, "display")
        ls = wrap_lines(probe, txt, f, w - 36)
        if len(ls) <= 2:
            break
        size -= 2
    f = font(size, "display")
    ls = wrap_lines(probe, txt, f, w - 36)[:2]
    lh = int(size * 1.16)
    y = (h - len(ls) * lh) // 2 - 4
    for ln in ls:
        lw = probe.textlength(ln, font=f)
        d.text(((w - lw) / 2, y), ln, font=f, fill=col)
        y += lh
    out = Image.new("RGBA", (w + 44, h + 44), (0, 0, 0, 0))
    out.alpha_composite(im, (22, 22))
    pn = _pin(12, mix(acc, (0, 0, 0), 0.25))
    out.alpha_composite(pn, (30, 16))
    rot = out.rotate(5, resample=Image.Resampling.BICUBIC, expand=True)
    return _drop(rot, blur=10, alpha=80, off=(5, 10), pad=22)


# ------------------------------------------------------------------ board
@functools.lru_cache(maxsize=8)
def _caption_band(acc: tuple) -> Image.Image:
    bw, bh = W, BAND_H
    mask = _torn_mask(bw, bh, 21, amp=12, step=26)
    base = Image.new("RGB", (bw, bh), CHARCOAL)
    d = ImageDraw.Draw(base)
    rnd = random.Random(4)
    for _ in range(150):
        y = rnd.randrange(bh)
        x0 = rnd.randrange(bw)
        d.line((x0, y, x0 + rnd.randint(40, 320), y),
               fill=mix(CHARCOAL, (72, 64, 58), rnd.uniform(0.2, 0.8)),
               width=rnd.choice((1, 2, 3)))
    d.line((24, 26, bw - 24, 26), fill=mix(CHARCOAL, (232, 220, 198), 0.17), width=3)
    d.line((24, bh - 18, bw - 24, bh - 18), fill=mix(CHARCOAL, (232, 220, 198), 0.15), width=3)
    out = base.convert("RGBA")
    out.putalpha(mask.point(lambda v: int(v * 0.972)))
    for i, x in enumerate((30, 380, 720)):
        tp = _tape(240, 44, mix(acc, (255, 255, 255), 0.22), 175, -4 + i * 4)
        out.alpha_composite(tp, (x, 2))
    # stitch guide along the bottom edge
    for i in range(36):
        x = 140 + i * 22
        d2 = ImageDraw.Draw(out)
        d2.line((x, bh - 52, x + 13, bh - 52), fill=(96, 88, 80, 255), width=3)
    return out


@functools.lru_cache(maxsize=8)
def _bottom_note(acc: tuple) -> Image.Image:
    w, h = 320, 108
    im = _paper_scrap(w, h, CREAM, 77, amp=8)
    d = ImageDraw.Draw(im)
    for i, yy in enumerate((34, 56, 78)):
        d.line((28, yy, w - 40 - (26 if i == 2 else 0), yy),
               fill=mix(CREAM, PENCIL, 0.45) + (255,), width=4)
    tp = _tape(120, 38, mix(acc, (255, 255, 255), 0.30), 190, -12)
    im.alpha_composite(tp, (w - 120, -8))
    rot = im.rotate(-2.4, resample=Image.Resampling.BICUBIC, expand=True)
    return _drop(rot, blur=9, alpha=70, off=(5, 10), pad=20)


def _border(im: Image.Image):
    mask = Image.new("L", (W, H), 255)
    inner = Image.new("L", (W, H), 0)
    pts = []
    rnd = random.Random(12)
    m = 15
    for x in range(m, W - m, 40):
        pts.append((x, m + rnd.uniform(-3, 3)))
    for y in range(m, H - m, 40):
        pts.append((W - m + rnd.uniform(-3, 3), y))
    for x in range(W - m, m, -40):
        pts.append((x, H - m + rnd.uniform(-3, 3)))
    for y in range(H - m, m, -40):
        pts.append((m + rnd.uniform(-3, 3), y))
    ImageDraw.Draw(inner).polygon(pts, fill=255)
    mask = ImageChops.subtract(mask, inner)
    im.paste(Image.new("RGB", (W, H), CREAM), (0, 0), mask)
    tp = _tape(210, 54, (240, 226, 190), 200, 44)
    im.paste(tp, (0, 0), tp)
    tp2 = _tape(190, 50, (240, 226, 190), 195, -44)
    im.paste(tp2, (W - tp2.width + 10, H - tp2.height + 10), tp2)


@functools.lru_cache(maxsize=8)
def _board(acc: tuple, scene: str) -> Image.Image:
    im = _cork().copy()
    _border(im)
    for kind, word, (x, y), ang in DECOR.get(scene, DECOR["1"]):
        tile = _decor_tile(kind, word, acc, ang)
        im.paste(tile, (int(x - tile.width / 2), int(y - tile.height / 2)), tile)
    band = _caption_band(acc)
    im.paste(band, (0, BAND_Y), band)
    nb = _bottom_note(acc)
    im.paste(nb, (56, 1734), nb)
    return im


# ------------------------------------------------------------------ polaroid
def _placeholder(w: int, h: int, rgb: tuple, seed: int) -> Image.Image:
    c1 = mix(rgb, (255, 255, 255), 0.62)
    c2 = mix(rgb, (38, 34, 30), 0.34)
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.line((0, y, w, y), fill=mix(c1, c2, y / max(1, h - 1)))
    for i in range(-h, w, 56):
        d.line((i, 0, i + h, h), fill=mix(c2, c1, 0.45), width=15)
    cx, cy = w // 2, int(h * 0.44)
    k = min(w, h) / 300.0
    d.rounded_rectangle((cx - 74 * k, cy - 50 * k, cx + 74 * k, cy + 50 * k),
                        radius=int(16 * k), outline=(255, 255, 255), width=max(4, int(8 * k)))
    d.ellipse((cx - 20 * k, cy - 20 * k, cx + 20 * k, cy + 20 * k),
              outline=(255, 255, 255), width=max(3, int(7 * k)))
    return im


def _make_polaroid(photo, w: int, h: int, ang: float, acc: tuple,
                   seed: int, corner: int = 0) -> Image.Image:
    B, BB = 16, 62
    fw, fh = w + 2 * B, h + B + BB
    card = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rectangle((0, 0, fw - 1, fh - 1), fill=(251, 248, 241, 255))
    d.rectangle((0, 0, fw - 1, fh - 1), outline=(224, 216, 202, 255), width=2)
    card.paste(photo if photo is not None else _placeholder(w, h, acc, seed), (B, B))
    d.rectangle((B - 1, B - 1, B + w, B + h), outline=(206, 198, 186, 255), width=2)
    d.line((B + 16, B + h + 34, B + w - 48, B + h + 34), fill=(204, 196, 184, 255), width=5)

    pad = 24
    out = Image.new("RGBA", (fw + pad * 2, fh + pad * 2), (0, 0, 0, 0))
    out.alpha_composite(card, (pad, pad))
    tp = _tape(200, 58, (243, 230, 195), 208, -32 if corner == 0 else 30)
    tx = pad - 34 if corner == 0 else pad + fw - tp.width + 30
    out.alpha_composite(tp, (max(0, min(tx, out.width - tp.width)), max(0, pad - 18)))
    pn = _pin(15, acc)
    out.alpha_composite(pn, (min(out.width - pn.width, pad + fw - pn.width // 2 - 6),
                             max(0, pad - 8)))
    rot = out.rotate(ang, resample=Image.Resampling.BICUBIC, expand=True)
    return _drop(rot, blur=12, alpha=86, off=(7, 13), pad=28)


# ------------------------------------------------------------------ renderer
class ScrapbookRenderer:
    def __init__(self, meta: dict, root):
        self.meta = dict(meta or {})
        self.root = Path(root)
        self.acc = _accent(self.meta, "coral")
        scene = str(self.meta.get("scene", "1") or "1").strip()
        self.scene = scene if scene in SCENES else "1"
        self.title = self.meta.get("title", "")
        self.counter = self.meta.get("counter", "")
        self.board = _board(self.acc, self.scene)
        self._pol: dict = {}

    # -------------------------------------------------- photos
    def _polaroid(self, slot: int, idx: int) -> Image.Image:
        key = (slot, idx)
        pol = self._pol.get(key)
        if pol is None:
            _x, _y, w, h, ang = SCENES[self.scene][slot]
            photo = photo_at(self.meta, self.root, idx, w, h)
            pol = _make_polaroid(photo, w, h, ang, self.acc,
                                 seed=slot * 31 + idx * 7, corner=slot % 2)
            self._pol[key] = pol
        return pol

    def _paste_photos(self, img, progress: float, t: float):
        stage = 0 if progress < 0.33 else (1 if progress < 0.67 else 2)
        if stage == 0:
            k = _clamp(t / 0.55)
        elif stage == 1:
            k = _clamp((progress - 0.33) / 0.035)
        else:
            k = _clamp((progress - 0.67) / 0.035)
        k = 1.0 - (1.0 - k) ** 2
        for i, (x, y, _w, _h, _a) in enumerate(SCENES[self.scene]):
            idx = PHOTO_IDX[self.scene][i] + stage
            pol = self._polaroid(i, idx)
            if k < 1.0:
                sc = 0.90 + 0.10 * k
                pw, ph = max(1, int(pol.width * sc)), max(1, int(pol.height * sc))
                p2 = pol.resize((pw, ph), Image.Resampling.BILINEAR)
                ox = (1.0 - k) * 42 * (1 if i % 2 == 0 else -1)
                oy = -(1.0 - k) * 34
                img.paste(p2, (int(x + ox - pw / 2), int(y + oy - ph / 2)), p2)
            else:
                img.paste(pol, (int(x - pol.width / 2), int(y - pol.height / 2)), pol)

    # -------------------------------------------------- stickman
    def _stick(self, img, t: float, pose: str, dx: float, rot: float):
        d = ImageDraw.Draw(img)
        cx = SCRAP_CX + dx + 3.0 * math.sin(t * 0.62)
        cy = SCRAP_CY + 2.0 * math.sin(t * 1.15)
        a = math.radians(rot)
        ca, sa = math.cos(a), math.sin(a)
        lw = 11

        def P(x, y):
            return (cx + x * ca + y * sa, cy - x * sa + y * ca)

        def line(pts, width=lw, fill=INK):
            d.line([P(*p) for p in pts], fill=fill, width=width, joint="curve")

        def dot(x, y, r, fill=INK):
            px, py = P(x, y)
            d.ellipse((px - r, py - r, px + r, py + r), fill=fill)

        gy = GROUND_LOCAL
        bob = 4.0 * math.sin(t * 2.2)
        shift = 9.0 * math.sin(t * 0.9)
        hip = (shift, gy - 212 + bob)
        lean = 3.0 * math.sin(t * 1.3)
        shoulder = _step(hip, 180 + lean, 170)
        head = _step(shoulder, 180 + lean, 77)
        r = 59

        # legs
        if pose == "walk":
            sw = 26.0 * math.sin(t * 11.0)
            legs = ((-14 + sw, -6 + sw * 0.45), (14 - sw, 6 - sw * 0.45))
        else:
            legs = ((-13, -5), (13, 5))
        for side, (a1, a2) in zip((-1, 1), legs):
            knee = _step(hip, a1, 106)
            foot = _step(knee, a2, 106)
            line([hip, knee, foot])
            dot(knee[0], knee[1], 6)
            line([foot, (foot[0] + side * 38, foot[1] + 3)])

        # torso
        line([hip, shoulder])
        dot(hip[0], hip[1], 7)

        # arms
        (la, lf), (ra, rf) = POSES.get(pose, POSES["idle"])
        wob = 5.0 * math.sin(t * 7.0)
        hands = {}
        for side, up, fore in ((-1, la, lf), (1, ra, rf)):
            elbow = _step(shoulder, up, 80)
            hand = _step(elbow, fore + wob * side, 72)
            line([shoulder, elbow, hand])
            dot(elbow[0], elbow[1], 6)
            dot(hand[0], hand[1], 9)
            hands[side] = hand

        if pose == "point":
            hx0, hy0 = hands[1]
            pulse = 3.0 * math.sin(t * 9.0)
            for k, off in enumerate((-24, 0, 24)):
                ang = math.radians(rf + off)
                ux, uy = math.sin(ang), math.cos(ang)
                r0 = 24.0 + pulse + (5.0 if off == 0 else 0.0)
                r1 = r0 + 20.0 + 4.0 * math.sin(t * 11.0 + k * 1.7)
                line([(hx0 + ux * r0, hy0 + uy * r0),
                      (hx0 + ux * r1, hy0 + uy * r1)], width=8)
        elif pose == "cheer":
            for side in (-1, 1):
                hx0, hy0 = hands[side]
                dot(hx0 + side * 26, hy0 - 18, 5, self.acc)
                dot(hx0 + side * 12, hy0 - 40, 3, self.acc)

        # head
        hx, hy = P(*head)
        d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=PAPER, outline=INK, width=lw)

        def eye(cx_, cy_, rx, ry, fill=INK, outline=None, wd=0):
            px, py = P(head[0] + cx_, head[1] + cy_)
            d.ellipse((px - rx, py - ry, px + rx, py + ry),
                      fill=fill, outline=outline, width=wd)

        def seg(p1, p2, width=8, fill=INK):
            d.line([P(head[0] + p1[0], head[1] + p1[1]),
                    P(head[0] + p2[0], head[1] + p2[1])], fill=fill, width=width)

        if pose in ("cheer", "shrug"):
            for ex in (-21, 21):
                eye(ex, -8, 12, 12, PAPER, INK, 4)
                eye(ex, -10, 4, 4)
            seg((-40, -28), (-10, -37), 7)
            seg((40, -28), (10, -37), 7)
            mrx, mry = (13, 15) if pose == "cheer" else (11, 13)
            eye(0, 27, mrx, mry)
        elif pose == "think":
            for ex in (-21, 21):
                eye(ex, -9, 11, 11, PAPER, INK, 4)
                eye(ex, -17, 4, 4)
            seg((-38, -31), (-8, -37), 7)
            seg((36, -22), (8, -30), 7)
            seg((-12, 30), (12, 30), 7)
        else:
            for ex in (-21, 21):
                eye(ex, -6, 6, 6)
            seg((-38, -27), (-7, -19), 8)
            seg((38, -27), (7, -19), 8)
            mw = 13 + 5 * math.sin(t * 11)
            seg((-mw, 30), (mw, 30), 7)

    # -------------------------------------------------- progress
    def _progress(self, d, progress: float):
        x0, x1, y = 150, 930, 1660
        n = 34
        step = (x1 - x0) / n
        filled = progress * n
        done = int(filled)
        for i in range(n):
            a = x0 + i * step
            b = a + step * 0.62
            if i < done:
                d.line((a, y, b, y), fill=self.acc, width=9)
            else:
                d.line((a, y, b, y), fill=(104, 96, 88), width=5)
        if done < n:
            k = filled - done
            a = x0 + done * step
            d.line((a, y, a + step * 0.62 * k, y), fill=self.acc, width=9)
        tip = x0 + min(filled, n) * step
        for i in range(4):
            ang = math.radians(i * 90 + 45)
            d.line((tip + 9 * math.cos(ang), y + 9 * math.sin(ang),
                    tip + 17 * math.cos(ang), y + 17 * math.sin(ang)),
                   fill=self.acc, width=3)

    # -------------------------------------------------- frame
    def frame(self, t: float, pose: str, duration: float,
              title: str = "", counter: str = "", progress: float | None = None):
        if progress is None:
            progress = t / max(duration, 0.01)
        progress = _clamp(float(progress))

        if t < 0.9:
            k = t / 0.9
            dx = -780.0 * (1.0 - (1.0 - k) ** 2)
            pose = "walk"
        else:
            dx = 0.0

        img = self.board.copy()

        rot = -2.0 + 0.85 * math.sin(t * 0.75)
        rot_q = round(rot * 2) / 2
        scrap = _scrap_variant(int(round(rot_q * 10)), self.acc)
        img.paste(scrap, (int(SCRAP_CX + dx - scrap.width / 2),
                          int(SCRAP_CY + 2.0 * math.sin(t * 1.1) - scrap.height / 2)), scrap)

        self._paste_photos(img, progress, t)
        self._stick(img, t, pose, dx, rot_q)

        card = _title_card(title or self.title, self.acc)
        img.paste(card, (50, 82), card)

        txt = progress_counter(counter or self.counter, progress)
        if txt:
            badge = _counter_note(txt, self.acc)
            img.paste(badge, (812, 92), badge)

        self._progress(ImageDraw.Draw(img), progress)
        return img


# ------------------------------------------------------------------ scrap layer
@functools.lru_cache(maxsize=24)
def _scrap_variant(ang10: int, acc: tuple) -> Image.Image:
    w, h = SCRAP_W, SCRAP_H
    scrap = _paper_scrap(w, h, PAPER, 5, amp=11)
    d = ImageDraw.Draw(scrap)
    cx, cy = w // 2, h // 2
    gy = int(cy + GROUND_LOCAL)
    d.ellipse((cx - 130, gy - 10, cx + 130, gy + 26),
              fill=mix(PAPER, (110, 92, 74), 0.22) + (255,))
    for k, dy in enumerate((0, 3)):
        pts = []
        x = cx - 198
        while x <= cx + 198:
            pts.append((x, gy + dy + 2.2 * math.sin((x - cx) * 0.06 + k * 1.7)))
            x += 16
        d.line(pts, fill=PENCIL + (255,), width=5 if k == 0 else 3, joint="curve")
    for i in range(-5, 6):
        x = cx + i * 36
        d.line((x, gy + 20, x + 15, gy + 35),
               fill=mix(PAPER, PENCIL, 0.55) + (255,), width=3)
    tp = _tape(214, 62, (244, 232, 198), 205, -8)
    scrap.alpha_composite(tp, (int(cx - tp.width / 2), 4))
    tp2 = _tape(136, 46, mix(acc, (255, 255, 255), 0.35), 200, 26)
    scrap.alpha_composite(tp2, (min(w - tp2.width, w - 60), min(h - tp2.height, h - 74)))
    rot = scrap.rotate(ang10 / 10.0, resample=Image.Resampling.BICUBIC, expand=True)
    return _drop(rot, blur=11, alpha=80, off=(6, 12), pad=30)


def build(meta: dict, root) -> ScrapbookRenderer:
    return ScrapbookRenderer(meta, root)
