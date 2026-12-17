#!/usr/bin/env python3
"""MAGAZINE theme renderer — glossy editorial cover / print spread.

A full-bleed real photo, duotoned toward the palette accent and carrying
baked print grain, fills the 1080x1920 frame. Each frame crops a 1080x1920
Ken Burns window out of a cached 1300x2311 layer, so no resize happens per
frame. Three photos are used across the clip with a quick page-flip slide +
white flash at progress milestones (0.36, 0.70).

Per-scene layout (``meta["scene"]``):
  "1" headline top-left (first line in the accent colour)
  "2" headline centred with an accent underline
  "3" headline top + 880x520 white-bordered photo inset card over a blurred
      tinted fill photo

Everything else is editorial dressing: tracked mono kicker, serif headline
fitted to the width, accent issue badge showing ``progress_counter``, photo
credit tag, rotating "EXCLUSIVE" starburst, halftone edge strips, rules and
page folio. The stickman is a cut-out sticker (dark contour + cream border +
drop shadow + ink figure) standing on a torn-paper shelf, walking in during
the first 0.9 s. A dark multiply scrim is baked into the cached photo layer
so the burned-in ASS captions around y 1300-1700 pop.

Only stdlib + Pillow. Public API: ``NAME``, ``build(meta, root)`` and
``Renderer.frame(t, pose, duration, title, counter, progress)``.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

try:  # imported as ``themes.magazine`` by make_short
    from themes import (ACCENT_HEX, H, POSES, W, font, hex_rgb, mix,
                        photo_pool, photo_tinted, progress_counter, wrap_lines)
except ImportError:  # pragma: no cover - direct import from scripts/themes
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from themes import (ACCENT_HEX, H, POSES, W, font, hex_rgb, mix,
                        photo_pool, photo_tinted, progress_counter, wrap_lines)

NAME = "magazine"

# cached enlarged photo layer (aspect 1080:1920, room for the Ken Burns pan)
BIG_W, BIG_H = 1300, 2311
SCRIM_Y = (BIG_H - H) // 2       # 195: vertical offset the scrim is baked at
CREAM = (246, 241, 230)
INK = (17, 14, 20)
GROUND = 1280                    # feet line
SHELF_TOP = GROUND - 6
MILESTONES = (0.36, 0.70)        # progress where the photo flips
FLIP = 0.30                      # seconds of page-flip transition
KICKER = "GEEKY DORK TECH · ISSUE 01"

_HEX6 = re.compile(r"#?([0-9a-f]{6})")


def _resolve_accent(meta, default: str = "crimson"):
    """Accent RGB for a script palette (case-safe).

    ``themes.hex_rgb`` looks up ``ACCENT_HEX`` *after* lower-casing its input
    and then matches a lower-case-only regex, so named palettes come back as
    white. We lower-case the looked-up hex ourselves and hand ``hex_rgb`` a
    plain ``#rrggbb`` string.
    """
    for key in ("palette", "accent", "color"):
        v = str((meta or {}).get(key, "") or "").strip().lower()
        if not v:
            continue
        named = ACCENT_HEX.get(v)
        if named:
            v = str(named).strip().lower()
        m = _HEX6.fullmatch(v)
        if m:
            return hex_rgb("#" + m.group(1), default)
    d = str(ACCENT_HEX.get(str(default).strip().lower(), "#E63956")).strip().lower()
    return hex_rgb(d if _HEX6.fullmatch(d) else "#e63956")


def _lum(rgb) -> float:
    return (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255.0


def _pt(p, ang_deg, length):
    """Angle 0 = straight down, positive rotates toward +x."""
    a = math.radians(ang_deg)
    return (p[0] + length * math.sin(a), p[1] + length * math.cos(a))


def _ease_out(k: float) -> float:
    k = max(0.0, min(1.0, k))
    return 1.0 - (1.0 - k) ** 3


def _add_grain(im: Image.Image, sigma: float = 14.0) -> Image.Image:
    """Zero-mean print grain (returns a new image)."""
    n = Image.effect_noise(im.size, float(sigma))
    return ImageChops.add(im, Image.merge("RGB", (n, n, n)), 1.0, -128)


def _vgrad(w: int, h: int, top, bot) -> Image.Image:
    """Vertical RGB gradient built from a 1-px strip (cheap)."""
    strip = Image.new("RGB", (1, h))
    px = strip.load()
    for y in range(h):
        k = y / max(1, h - 1)
        px[0, y] = (int(top[0] + (bot[0] - top[0]) * k),
                    int(top[1] + (bot[1] - top[1]) * k),
                    int(top[2] + (bot[2] - top[2]) * k))
    return strip.resize((w, h), Image.Resampling.NEAREST)


class Renderer:
    def __init__(self, meta: dict, root):
        self.meta = dict(meta or {})
        self.root = Path(root)
        self.acc = _resolve_accent(self.meta, "crimson")
        sc = str(self.meta.get("scene", "1") or "1").strip()
        self.scene = sc if sc in ("1", "2", "3") else "1"
        self.on_acc = INK if _lum(self.acc) > 0.40 else CREAM
        self.title_default = self.meta.get("title", "") or ""
        self.counter_default = self.meta.get("counter", "") or ""
        self.kicker = str(self.meta.get("kicker") or KICKER).strip().upper()

        self._big: dict[int, Image.Image] = {}
        self._tags: dict[int, Image.Image] = {}
        self._cards: dict[int, Image.Image] = {}
        self._fallbacks: dict[tuple[int, int], Image.Image] = {}
        self._head: dict[str, tuple[Image.Image, int]] = {}
        self._pool = tuple(photo_pool(self.meta, self.root))
        self._probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))

        self._scrim = self._make_scrim()           # L-free multiply layer, 1080x1920
        self._scrim_wide = self._scrim.resize((BIG_W, H), Image.Resampling.NEAREST)
        self._halftone = self._make_halftone()
        self._star = self._make_star()
        self._star_rots = [self._star.rotate((i - 12) * 1.0, resample=Image.Resampling.BILINEAR)
                           for i in range(25)]     # -12..+12 degrees, 1 deg steps
        self._scratch = Image.new("RGB", (W, H), INK)

    # ------------------------------------------------------------ static layers
    def _make_scrim(self) -> Image.Image:
        """Multiply layer: 255 = untouched photo, dark = scrim."""
        strip = Image.new("RGB", (1, H))
        px = strip.load()
        a = self.acc
        for y in range(H):
            if y < 600:                      # top gradient behind the headline
                t = y / 600.0
                v = 1.0 - 0.84 * (1.0 - t) ** 1.6
            elif y < 1130:                   # clean photo window
                v = 1.0
            elif y < 1310:                   # ramp into the caption band
                k = (y - 1130) / 180.0
                k = k * k * (3 - 2 * k)
                v = 1.0 - 0.845 * k
            elif y < 1735:                   # caption band: strong dark scrim
                v = 0.155
            elif y < 1850:
                v = 0.155 + 0.10 * ((y - 1735) / 115.0)
            else:
                v = 0.255
            dark = 1.0 - v
            r = v * (255 + (a[0] - 255) * dark * 0.42)
            g = v * (255 + (a[1] - 255) * dark * 0.42)
            b = v * (255 + (a[2] - 255) * dark * 0.42)
            px[0, y] = (max(0, min(255, int(r))), max(0, min(255, int(g))),
                        max(0, min(255, int(b))))
        return strip.resize((W, H), Image.Resampling.NEAREST)

    def _make_halftone(self) -> Image.Image:
        tw, th, s = 66, 660, 2
        im = Image.new("RGBA", (tw * s, th * s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        step = 16 * s
        rows = th * s // step + 1
        for j in range(rows):
            fy = 1.0 - abs((j / max(1, rows - 1)) - 0.5) * 2.0
            fade = max(0.0, fy) ** 0.7
            rr = (2.0 + 3.4 * fade) * s
            alpha = int(35 + 135 * fade)
            for i in range(tw * s // step + 2):
                x = i * step + (step // 2 if j % 2 else 0)
                y = j * step + step // 2
                fx = 1.0 - (x / (tw * s)) * 0.55
                d.ellipse((x - rr * fx, y - rr, x + rr * fx, y + rr),
                          fill=(*self.acc, alpha))
        return im.resize((tw, th), Image.Resampling.LANCZOS)

    def _make_star(self) -> Image.Image:
        size, s = 200, 3
        n = size * s
        im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        c = n / 2.0
        spikes = 12
        pts = []
        for i in range(spikes * 2):
            ang = math.pi * i / spikes - math.pi / 2
            r = (96 if i % 2 == 0 else 73) * s
            pts.append((c + r * math.cos(ang), c + r * math.sin(ang)))
        sh = [(x + 5 * s, y + 6 * s) for x, y in pts]
        d.polygon(sh, fill=(0, 0, 0, 100))
        d.polygon(pts, fill=(*self.acc, 255))
        d.ellipse((c - 56 * s, c - 56 * s, c + 56 * s, c + 56 * s),
                  outline=(*self.on_acc, 110), width=2 * s)
        d.text((c, c - 17 * s), "EXCLUSIVE", font=font(21 * s, "display"),
               fill=(*self.on_acc, 255), anchor="mm")
        d.line([(c - 36 * s, c + 2 * s), (c + 36 * s, c + 2 * s)],
               fill=(*self.on_acc, 170), width=2 * s)
        d.text((c, c + 19 * s), "PC TIPS", font=font(19 * s, "mono"),
               fill=(*self.on_acc, 240), anchor="mm")
        return im.resize((size, size), Image.Resampling.LANCZOS)

    def _photo_key(self, idx: int) -> str:
        if not self._pool:
            return "TECH"
        p = self._pool[idx % len(self._pool)]
        k = p.parent.name if p.parent.name.lower() != "photos" else p.stem
        return (k or "tech").upper()[:14]

    def _tag(self, idx: int) -> Image.Image:
        t = self._tags.get(idx)
        if t is not None:
            return t
        s = 2
        h = 54
        f = font(23 * s, "mono")
        f2 = font(19 * s, "mono")
        txt = f"PHOTO · {self._photo_key(idx)}"
        tw = self._probe.textlength(txt, font=f) / s
        nw = self._probe.textlength("01", font=f2) / s
        w = int(30 + tw + 18 + nw + 16)
        im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((0, 0, w * s - 1, h * s - 1), fill=(*CREAM, 250))
        d.rectangle((0, 0, 13 * s, h * s - 1), fill=(*self.acc, 255))
        d.text((30 * s, h * s // 2), txt, font=f, fill=(*INK, 255), anchor="lm")
        d.text(((w - 16) * s, h * s // 2), "01", font=f2,
               fill=(*self.acc, 255), anchor="rm")
        t = im.resize((w, h), Image.Resampling.LANCZOS)
        self._tags[idx] = t
        return t

    def _fallback(self, w: int, h: int) -> Image.Image:
        """Generated duotone panel when no photo is available."""
        key = (w, h)
        fb = self._fallbacks.get(key)
        if fb is not None:
            return fb
        acc = self.acc
        top = tuple(min(255, int(c * 0.52 + 26)) for c in acc)
        fb = _vgrad(w, h, top, (12, 10, 16))
        d = ImageDraw.Draw(fb, "RGBA")
        for i in range(-h, w + h, 46):
            d.line([(i, 0), (i + h, h)], fill=(255, 255, 255, 14), width=10)
        for yy in range(120, h, 34):
            for xx in range(16, w, 34):
                d.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), fill=(*acc, 70))
        rr = w * 0.42
        d.ellipse((w * 0.5 - rr, h * 0.30, w * 0.5 + rr, h * 0.30 + 2 * rr),
                  outline=(*CREAM, 46), width=max(4, w // 160))
        rr2 = rr * 0.55
        d.ellipse((w * 0.5 - rr2, h * 0.42 - rr2, w * 0.5 + rr2, h * 0.42 + rr2),
                  outline=(*acc, 110), width=max(4, w // 180))
        self._fallbacks[key] = fb
        return fb

    # ------------------------------------------------------------ photo layers
    def _big_layer(self, idx: int) -> Image.Image:
        """Cached 1300x2311 layer: duotoned photo + grain + baked scrim."""
        big = self._big.get(idx)
        if big is not None:
            return big
        acc = self.acc
        base = photo_tinted(self.meta, self.root, idx, BIG_W, BIG_H, rgb=acc, amount=0.30)
        if base is None:
            big = self._fallback(BIG_W, BIG_H)
        else:
            # duotone (shadows -> black, lights -> accent) blended back with the
            # colour-washed photo so a hint of the original colour survives
            gray = ImageOps.grayscale(base).convert("RGB")
            duo = ImageChops.multiply(gray, Image.new("RGB", base.size, acc))
            big = Image.blend(duo, base, 0.38)
            big = ImageEnhance.Contrast(big).enhance(1.10)
        if self.scene == "3":  # blurred tinted fill behind the inset card
            sm = big.resize((BIG_W // 5, BIG_H // 5), Image.Resampling.BILINEAR)
            sm = sm.filter(ImageFilter.GaussianBlur(2.4))
            big = sm.resize((BIG_W, BIG_H), Image.Resampling.BICUBIC)
        big = _add_grain(big, 12.0)
        # bake the multiply scrim (top gradient + caption band) into the layer;
        # the pan stays inside the baked window so it never shows an edge
        band = big.crop((0, SCRIM_Y, BIG_W, SCRIM_Y + H))
        big.paste(ImageChops.multiply(band, self._scrim_wide), (0, SCRIM_Y))
        self._big[idx] = big
        return big

    def _bg(self, t: float, duration: float, idx: int) -> Image.Image:
        """Crop a 1080x1920 Ken Burns window out of the cached layer (no resize)."""
        big = self._big_layer(idx)
        p = max(0.0, min(1.0, t / duration))
        x0 = (BIG_W - W) // 2 + int(round(34.0 * math.sin(t * 0.13 + 0.4) + 16.0 * (1.0 - p)))
        ypan = 42.0 * (0.5 + 0.5 * math.sin(t * 0.09 + 1.1)) + 10.0 * p
        y0 = SCRIM_Y - int(round(max(0.0, min(48.0, ypan))))
        x0 = max(0, min(BIG_W - W, x0))
        y0 = max(0, min(SCRIM_Y, y0))
        return big.crop((x0, y0, x0 + W, y0 + H))

    def _page_flip(self, t: float, duration: float, a: int, b: int, k: float):
        e = k * k * (3.0 - 2.0 * k)
        prev = self._bg(t, duration, a)
        cur = self._bg(t, duration, b)
        out = self._scratch.copy()
        off = int(round(W * (1.0 - e)))
        if off < W:
            if off > 0:
                out.paste(prev, (off - W, 0))
            out.paste(cur, (off, 0))
        flash = (math.sin(math.pi * e) ** 0.75) * 0.70
        return out, flash

    def _card(self, idx: int) -> Image.Image:
        """Scene 3 inset: 880x520 photo, white border, soft shadow (cached RGBA)."""
        c = self._cards.get(idx)
        if c is not None:
            return c
        pw, ph, b, pad, sx, sy = 880, 520, 12, 30, 12, 16
        im = photo_tinted(self.meta, self.root, idx, pw, ph, rgb=self.acc, amount=0.18)
        im = self._fallback(pw, ph) if im is None else ImageEnhance.Contrast(im).enhance(1.08)
        cw, chh = pw + 2 * b, ph + 2 * b
        tile = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.rectangle((0, 0, cw - 1, chh - 1), fill=(*CREAM, 255))
        tile.paste(im, (b, b))
        td.rectangle((b - 2, b - 2, b + pw + 1, b + ph + 1), outline=(*INK, 70), width=2)
        alpha = Image.new("L", (cw + 2 * pad, chh + 2 * pad), 0)
        alpha.paste(tile.split()[3], (pad + sx, pad + sy))
        alpha = alpha.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.62))
        out = Image.new("RGBA", alpha.size, (0, 0, 0, 0))
        out.putalpha(alpha)
        out.alpha_composite(tile, (pad, pad))
        self._cards[idx] = out
        return out

    # ------------------------------------------------------------ text helpers
    @staticmethod
    def _tracked_w(d, text: str, fnt, tr: float) -> float:
        return sum(d.textlength(c, font=fnt) for c in text) + tr * max(0, len(text) - 1)

    @staticmethod
    def _tracked(d, xy, text: str, fnt, fill, tr: float):
        x, y = xy
        for ch in text:
            d.text((x, y), ch, font=fnt, fill=fill)
            x += d.textlength(ch, font=fnt) + tr

    def _layout(self, title: str) -> dict:
        d = self._probe
        txt = " ".join((title or "").split()).upper()
        if self.scene == "1":
            max_w, start, max_lines, y0 = 900, 108, 3, 158
        elif self.scene == "2":
            max_w, start, max_lines, y0 = 920, 104, 3, 158
        else:
            max_w, start, max_lines, y0 = 920, 88, 2, 138
        lines: list[str] = []
        size = start
        f = font(size, "serif")
        if txt:
            while size > 44:
                f = font(size, "serif")
                cand = wrap_lines(d, txt, f, max_w)
                if len(cand) <= max_lines and max(d.textlength(l, font=f) for l in cand) <= max_w:
                    lines = cand
                    break
                size -= 4
            else:
                f = font(44, "serif")
                lines = wrap_lines(d, txt, f, max_w)[:max_lines]
        lh = int(round(size * 1.04))
        widths = [d.textlength(l, font=f) for l in lines]
        return {"f": f, "lines": lines, "lh": lh, "size": size, "y0": y0,
                "widths": widths, "end": y0 + lh * len(lines)}

    def _header_tile(self, title: str) -> tuple[Image.Image, int]:
        """Pre-rendered RGBA header (kicker, rules, headline, underline).

        Returns (tile, badge_y). Pasted once per frame at the slide-in offset.
        """
        hit = self._head.get(title)
        if hit is not None:
            return hit
        sc = self.scene
        acc = self.acc
        acc_txt = mix(acc, (255, 255, 255), 0.16)
        lay = self._layout(title)
        end = lay["end"] + (16 if (sc == "2" and lay["lines"]) else 0)
        th = int(min(H, end + 10))
        tile = Image.new("RGBA", (W, th), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile, "RGBA")
        # ---- kicker (tracked mono, accent)
        fk = font(27, "mono")
        tr = 3.0
        kw = self._tracked_w(d, self.kicker, fk, tr)
        if sc == "1":
            kx, ky = 70, 92
        elif sc == "2":
            kx, ky = (W - kw) / 2, 92
        else:
            kx, ky = (W - kw) / 2, 74
        self._tracked(d, (kx, ky), self.kicker, fk, (*acc_txt, 255), tr)
        # ---- rules under the kicker
        ry = ky + 42
        rw = 96
        rx = 70 if sc == "1" else (W - rw) / 2
        d.rectangle((rx, ry, rx + rw, ry + 5), fill=(*acc, 255))
        d.rectangle((rx + rw + 8, ry + 2, rx + rw + 148, ry + 4), fill=(*CREAM, 90))
        # ---- headline (soft shadow + fill)
        f = lay["f"]
        y = lay["y0"]
        for i, (line, lwid) in enumerate(zip(lay["lines"], lay["widths"])):
            x = 70 if sc == "1" else (W - lwid) / 2
            col = acc_txt if (sc == "1" and i == 0) else CREAM
            d.text((x, y + 5), line, font=f, fill=(0, 0, 0, 130))
            d.text((x, y), line, font=f, fill=(*col, 255))
            y += lay["lh"]
        if sc == "2" and lay["lines"]:
            uw = int(min(640, max(280, lay["widths"][-1])))
            ux = (W - uw) / 2
            d.rectangle((ux, y + 10, ux + uw, y + 20), fill=(*acc, 255))
        hit = (tile, int(end + 24))
        self._head[title] = hit
        return hit

    def _badge(self, d, txt: str, y: float, dx: int = 0):
        f = font(34, "mono")
        w = int(d.textlength(txt, font=f)) + 68
        h = 66
        x = 70 + dx if self.scene == "1" else (W - w) / 2 + dx
        d.rounded_rectangle((x + 3, y + 6, x + w + 3, y + h + 6), radius=33, fill=(0, 0, 0, 100))
        d.rounded_rectangle((x, y, x + w, y + h), radius=33, fill=(*self.acc, 255))
        d.rounded_rectangle((x + 4, y + 4, x + w - 4, y + h - 4), radius=29,
                            outline=(*CREAM, 70), width=2)
        d.text((x + 34, y + h / 2 - 1), txt, font=f, fill=(*self.on_acc, 255), anchor="lm")

    # ------------------------------------------------------------ decor
    def _tag_and_star(self, img, d, t: float, idx: int, sc: str):
        tag = self._tag(idx)
        if sc == "1":
            img.paste(tag, (70, 664), tag)
            scx, scy = W - 152, 610
        elif sc == "2":
            img.paste(tag, (W - 70 - tag.width, 664), tag)
            scx, scy = 146, 612
        else:
            img.paste(tag, (100, 990), tag)
            scx, scy = W - 126, 446
        ang = 8.0 * math.sin(t * 0.8 + 0.5) + 4.0 * math.sin(t * 0.31)
        rot = self._star_rots[max(0, min(24, int(round(ang)) + 12))]
        d.ellipse((scx - 56, scy - 52, scx + 66, scy + 72), fill=(0, 0, 0, 70))
        img.paste(rot, (int(scx - rot.width / 2), int(scy - rot.height / 2)), rot)

    def _ground(self, d):
        top = SHELF_TOP
        pts = []
        x = 0
        while x <= W:
            pts.append((x, top + 2.2 * math.sin(x * 0.045 + 0.7) + 1.6 * math.sin(x * 0.13)))
            x += 30
        pts += [(W, top + 2), (W, top + 26), (0, top + 26)]
        d.polygon(pts, fill=(*CREAM, 244))
        d.rectangle((0, top + 21, W, top + 26), fill=(*mix(CREAM, INK, 0.20), 255))
        for i in range(9):
            xx = 74 + i * 110
            col = self.acc if i % 3 == 1 else mix(CREAM, INK, 0.40)
            d.rectangle((xx, top + 22, xx + 44, top + 26), fill=(*col, 255))

    def _footer(self, d, progress: float):
        f = font(24, "mono")
        d.line([(70, 1792), (W - 70, 1792)], fill=(*CREAM, 55), width=2)
        d.text((70, 1808), "GEEKY DORK TECH", font=f, fill=(*CREAM, 185))
        folio = f"{1 + int(max(0.0, min(0.999, progress)) * 59):02d}"
        d.text((W - 70, 1808), folio, font=font(28, "display"), fill=(*CREAM, 215), anchor="ra")
        d.rectangle((W - 70 - 44, 1784, W - 70 - 30, 1788), fill=(*self.acc, 220))

    # ------------------------------------------------------------ stickman cut-out
    def _stickman(self, d, pose: str, t: float, cx: float, ground: float, s: float):
        lw = max(3, int(round(13 * s)))
        ow = lw + max(7, int(round(17 * s)))          # cream sticker border
        cw = ow + max(4, int(round(8 * s)))           # dark contour outside it
        hip_y = ground - 258 * s
        bob = 4.0 * math.sin(t * 2.2) * s
        shift = 11.0 * math.sin(t * 0.9) * s
        hip = (cx + shift, hip_y + bob)
        lean = 3.0 * math.sin(t * 1.3)
        shoulder = _pt(hip, 180 + lean, 212 * s)
        head = _pt(shoulder, 180 + lean, 96 * s)
        r = 74 * s

        # legs (walk cycle when pose == "walk")
        if pose == "walk":
            sw = 30.0 * math.sin(t * 11.0)
            legs = ((-15 + sw, -6 + sw * 0.45), (15 - sw, 6 - sw * 0.45))
        else:
            legs = ((-13, -5), (13, 5))
        chains = []
        for side, (a1, a2) in zip((-1, 1), legs):
            knee = _pt(hip, a1, 132 * s)
            foot = _pt(knee, a2, 132 * s)
            chains.append([hip, knee, foot, (foot[0] + side * 46 * s, foot[1] + 4 * s)])
        chains.append([hip, shoulder])                # torso
        # arms
        (la, lf), (ra, rf) = POSES.get(pose, POSES["idle"])
        wob = 5.0 * math.sin(t * 7.0)
        hands: dict[int, tuple[float, float]] = {}
        forearms: dict[int, float] = {}
        for side, up, fore in ((-1, la, lf), (1, ra, rf)):
            elbow = _pt(shoulder, up, 108 * s)
            hand = _pt(elbow, fore + wob * side, 98 * s)
            chains.append([shoulder, elbow, hand])
            hands[side] = hand
            forearms[side] = fore + wob * side

        def stroke(pts_list, col, w):
            rr = w / 2.0
            for ch in pts_list:
                d.line(ch, fill=col, width=w, joint="curve")
                for p in (ch[0], ch[-1]):
                    d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=col)

        # 1) drop shadow, offset down-right (whole sticker silhouette)
        ox, oy = 9 * s, 11 * s
        sh = [[(p[0] + ox, p[1] + oy) for p in ch] for ch in chains]
        stroke(sh, (8, 6, 12, 95), cw)
        d.ellipse((head[0] + ox - r - cw / 2, head[1] + oy - r - cw / 2,
                   head[0] + ox + r + cw / 2, head[1] + oy + r + cw / 2), fill=(8, 6, 12, 95))
        # 2) dark contour so the cut-out reads on bright photos too
        stroke(chains, (12, 10, 16, 165), cw)
        d.ellipse((head[0] - r - cw / 2, head[1] - r - cw / 2,
                   head[0] + r + cw / 2, head[1] + r + cw / 2), fill=(12, 10, 16, 165))
        # 3) cream sticker border
        stroke(chains, (*CREAM, 255), ow)
        d.ellipse((head[0] - r - ow / 2, head[1] - r - ow / 2,
                   head[0] + r + ow / 2, head[1] + r + ow / 2), fill=(*CREAM, 255))
        # 4) ink figure
        stroke(chains, (*INK, 255), lw)
        d.ellipse((head[0] - r, head[1] - r, head[0] + r, head[1] + r),
                  fill=(*CREAM, 255), outline=(*INK, 255), width=lw)

        # ---- face (expression by pose)
        hx, hy = head
        ink = (*INK, 255)
        w5 = max(2, int(round(5 * s)))
        w8 = max(2, int(round(8 * s)))
        w9 = max(2, int(round(9 * s)))
        if pose in ("cheer", "shrug"):
            # surprised: wide eyes, raised brows, open round mouth
            for ex in (-27, 27):
                d.ellipse((hx + (ex - 14) * s, hy - 26 * s, hx + (ex + 14) * s, hy + 4 * s),
                          fill=(*CREAM, 255), outline=ink, width=w5)
                d.ellipse((hx + (ex - 5) * s, hy - 17 * s, hx + (ex + 5) * s, hy - 7 * s), fill=ink)
            d.line([(hx - 50 * s, hy - 36 * s), (hx - 12 * s, hy - 46 * s)], fill=ink, width=w8)
            d.line([(hx + 50 * s, hy - 36 * s), (hx + 12 * s, hy - 46 * s)], fill=ink, width=w8)
            mrx, mry = (17, 20) if pose == "cheer" else (14, 17)
            d.ellipse((hx - mrx * s, hy + (34 - mry) * s, hx + mrx * s, hy + (34 + mry) * s), fill=ink)
        elif pose == "think":
            # thinking: eyes looking up, one raised brow, flat mouth
            for ex in (-27, 27):
                d.ellipse((hx + (ex - 13) * s, hy - 24 * s, hx + (ex + 13) * s, hy + 2 * s),
                          fill=(*CREAM, 255), outline=ink, width=max(2, int(round(4 * s))))
                d.ellipse((hx + (ex - 6) * s, hy - 23 * s, hx + (ex + 6) * s, hy - 11 * s), fill=ink)
            d.line([(hx - 48 * s, hy - 40 * s), (hx - 10 * s, hy - 46 * s)], fill=ink, width=w8)
            d.line([(hx + 46 * s, hy - 28 * s), (hx + 10 * s, hy - 38 * s)], fill=ink, width=w8)
            d.line([(hx - 15 * s, hy + 38 * s), (hx + 15 * s, hy + 38 * s)], fill=ink, width=w8)
        else:
            # determined: focused eyes, angled brows, talking mouth
            for ex in (-27, 27):
                d.ellipse((hx + (ex - 7) * s, hy - 12 * s, hx + (ex + 7) * s, hy + 2 * s), fill=ink)
            d.line([(hx - 48 * s, hy - 34 * s), (hx - 8 * s, hy - 24 * s)], fill=ink, width=w9)
            d.line([(hx + 48 * s, hy - 34 * s), (hx + 8 * s, hy - 24 * s)], fill=ink, width=w9)
            mw = (18 + 6 * math.sin(t * 11.0)) * s
            d.line([(hx - mw, hy + 36 * s), (hx + mw, hy + 36 * s)], fill=ink, width=w8)

        # ---- accent action lines beside the raised hand
        if pose in ("point", "cheer"):
            raised = (1,) if pose == "point" else (-1, 1)
            wa = max(3, int(round(9 * s)))
            ac = (*self.acc, 255)
            for side in raised:
                hxp, hyp = hands[side]
                pulse = 3.0 * math.sin(t * 9.0 + side)
                for k, off in enumerate((-26, 0, 26)):
                    a = math.radians(forearms[side] + off)
                    ux, uy = math.sin(a), math.cos(a)
                    r0 = (54.0 + pulse + (6.0 if off == 0 else 0.0)) * s
                    r1 = r0 + (28.0 + 4.0 * math.sin(t * 11.0 + k * 1.7 + side)) * s
                    p0 = (hxp + ux * r0, hyp + uy * r0)
                    p1 = (hxp + ux * r1, hyp + uy * r1)
                    d.line([p0, p1], fill=ac, width=wa)
                    for p, f in ((p0, 0.5), (p1, 0.62)):
                        rr = wa * f
                        d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=ac)

    # ------------------------------------------------------------ frame
    def _decorate(self, img, d, t, progress, idx, title, counter, pose, walk_k):
        sc = self.scene
        drop = 1.0 - _ease_out(min(1.0, t / 0.40))
        dx = int(round(-70 * drop))
        # halftone strips hugging the photo edges
        ht = self._halftone
        img.paste(ht, (0, 580), ht)
        img.paste(ht.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (W - ht.width, 580), ht)
        # thin print rule above the photo window
        d.line([(70, 618), (W - 70, 618)], fill=(*CREAM, 62), width=2)
        # scene 3 inset card
        if sc == "3":
            card = self._card(idx)
            cx0 = (W - (card.width - 60)) // 2 - 30
            cy0 = 426 - 30 + int(round(2.5 * math.sin(t * 1.1)))
            img.paste(card, (cx0, cy0), card)
        # photo credit tag + rotating starburst
        self._tag_and_star(img, d, t, idx, sc)
        # headline block (pre-rendered tile slid in during the first 0.4 s)
        tile, badge_y = self._header_tile(title)
        img.paste(tile, (dx, 0), tile)
        ctxt = progress_counter(counter or "", progress).strip().upper()
        if ctxt:
            self._badge(d, ctxt, badge_y, dx)
        # torn-paper shelf + stickman cut-out
        self._ground(d)
        if sc == "3":
            cx, ground, scale = W // 2, GROUND, 0.62
        else:
            cx, ground, scale = W // 2, GROUND, 1.0
        if walk_k is not None:
            e = _ease_out(walk_k)
            cx = -170 * scale + (cx + 170 * scale) * e
        self._stickman(d, pose, t, cx, ground, scale)
        # folio
        self._footer(d, progress)

    def frame(self, t: float, pose: str, duration: float, title: str = "",
              counter: str = "", progress: float | None = None) -> Image.Image:
        duration = max(0.01, float(duration or 0.01))
        t = max(0.0, float(t))
        if progress is None:
            progress = t / duration
        progress = max(0.0, min(1.0, float(progress)))
        title = title or self.title_default
        counter = counter or self.counter_default
        pose = pose or "idle"

        # walk-in during the first 0.9 s
        walk_k = None
        if t < 0.9:
            walk_k = t / 0.9
            pose = "walk"

        idx = 0
        for m in MILESTONES:
            if progress >= m:
                idx += 1

        img = None
        flash = 0.0
        dt = FLIP / duration
        for i, m in enumerate(MILESTONES):
            if m <= progress < m + dt:
                img, flash = self._page_flip(t, duration, i, i + 1, (progress - m) / dt)
                break
        if img is None:
            img = self._bg(t, duration, idx)
        d = ImageDraw.Draw(img, "RGBA")
        self._decorate(img, d, t, progress, idx, title, counter, pose, walk_k)
        if flash > 0.004:
            d.rectangle((0, 0, W, H), fill=(255, 255, 255, int(255 * flash)))
        return img


def build(meta: dict, root) -> Renderer:
    """Theme entry point: return a renderer for ``meta`` at project ``root``."""
    return Renderer(meta, root)
