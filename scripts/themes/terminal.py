#!/usr/bin/env python3
"""TERMINAL theme -- an old-school CRT / hacker console look.

Concept
-------
A dark phosphor screen: monospace type, scanlines, vignette, a terminal window
chrome (dots + ``shorts-lab -- bash`` header), a typed command-style title with
a blinking block cursor, ``[ KEY 2/3 ]`` badges, a ``[████░░░░] 42%`` block
progress bar, a duotone/ASCII photo window, falling code in the margins and a
glowing line-art stickman with a blurred phosphor bloom.

Only stdlib + Pillow.  Static layers (background, scanlines, chrome, ASCII
photo windows, sweep band) are cached; per frame we paste a pre-brightened base
variant (CRT flicker), a photo tile, a half-res blurred glow box for the figure
and draw vector text/shapes.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from themes import (ACCENT_HEX, H, W, font, hex_rgb, mix, photo_pool,
                    photo_tinted, progress_counter, wrap_lines)

NAME = "terminal"


def _accent(meta: dict, default: str = "green") -> tuple[int, int, int]:
    """Palette lookup that survives named colours (ACCENT_HEX is upper-case)."""
    for k in ("palette", "accent", "color"):
        v = str((meta or {}).get(k, "") or "").strip()
        if not v:
            continue
        named = ACCENT_HEX.get(v.lower())
        if named:
            return hex_rgb(named)
        if v.startswith("#") and len(v) == 7:
            return hex_rgb(v.lower())
    return hex_rgb(ACCENT_HEX.get(default.lower(), "#4CD964"))

BG_BASE = (4, 9, 7)                 # near-black, slightly greenish
STATUS_LINES = (
    "> scanning…",
    "> ok",
    "> grep -r truth /",
    "> reading stdin",
    "> ok",
    "> tail -f log",
)
ASCII_RAMP = " .:-=+*#%@"
CODE_CHARS = "01<>[]{}#$%&+=/\\|_-abcdefx"

# photo window: (x, y, w, h)
WINDOWS = {
    "1": (560, 500, 420, 300),
    "2": (60, 500, 420, 300),
    "3": (300, 940, 740, 290),
}
GROUND = {"1": 1252, "2": 1252, "3": 1252}
FIG_CX = {"1": 296, "2": 744, "3": 186}
FIG_S = {"1": 1.0, "2": 1.0, "3": 0.74}

PAD = 12            # tile padding
BAR_H = 36          # tile label bar height

_TITLE_X = 92
_TITLE_Y = 132
_TITLE_MAXW = 840


def _pt(p, ang_deg, length):
    """Point at ``length`` from ``p``; angle 0 = down, positive toward +x."""
    a = math.radians(ang_deg)
    return (p[0] + length * math.sin(a), p[1] + length * math.cos(a))


class Renderer:
    def __init__(self, meta: dict, root):
        self.meta = dict(meta or {})
        self.root = Path(root)
        self.col = _accent(self.meta, "green")
        self.title = str(self.meta.get("title", "") or "")
        self.counter = str(self.meta.get("counter", "") or "")

        scene = str(self.meta.get("scene", "1") or "1").strip()
        self.scene = scene if scene in WINDOWS else "1"
        self.win = WINDOWS[self.scene]
        self.ground = GROUND[self.scene]
        self.fig_cx = FIG_CX[self.scene]
        self.fig_s = FIG_S[self.scene]

        self.bg = mix(BG_BASE, self.col, 0.08)
        self.bg_dark = mix(BG_BASE, self.col, 0.03)
        self.core = mix(self.col, (255, 255, 255), 0.72)

        self._blobs: dict[tuple, Image.Image] = {}
        self._scan_cache: dict[tuple[int, int], Image.Image] = {}
        self._variants: dict[int, Image.Image] = {}
        self._tiles: dict[tuple, Image.Image] = {}
        self._pool = photo_pool(self.meta, self.root)
        self._tlay: tuple[str, tuple[int, list[str]]] | None = None
        self._row_y = 380

        self._base = self._build_base()
        self._sweep = self._build_sweep()
        self._f_code = font(22, "mono-regular")
        self._f_label = font(22, "mono")
        self._f_badge = font(30, "mono")
        self._f_bar = font(30, "mono")
        self._f_status = font(24, "mono-regular")

    # ------------------------------------------------------------ helpers
    def _blob(self, size, alpha: int) -> Image.Image:
        """Cached soft radial mask, peak alpha ``alpha``."""
        key = (int(size[0]), int(size[1]), int(alpha))
        m = self._blobs.get(key)
        if m is None:
            try:
                g = Image.radial_gradient("L").resize(
                    (int(size[0]), int(size[1])), Image.Resampling.BILINEAR)
            except Exception:  # very old Pillow: draw concentric ellipses
                g = Image.new("L", (int(size[0]), int(size[1])), 0)
                gd = ImageDraw.Draw(g)
                cx, cy = size[0] / 2, size[1] / 2
                steps = 28
                for i in range(steps, 0, -1):
                    k = i / steps
                    gd.ellipse((cx - cx * k, cy - cy * k, cx + cx * k, cy + cy * k),
                               fill=int(255 * (1.0 - k)))
            m = g.point(lambda v: int(v * alpha / 255))
            self._blobs[key] = m
        return m

    def _scan_mask(self, w: int, h: int, alpha: int = 58) -> Image.Image:
        key = (int(w), int(h), alpha)
        m = self._scan_cache.get(key)
        if m is None:
            m = Image.new("L", (int(w), int(h)), 0)
            md = ImageDraw.Draw(m)
            for y in range(0, int(h), 3):
                md.line([(0, y), (int(w), y)], fill=alpha)
            self._scan_cache[key] = m
        return m

    # ------------------------------------------------------------ static base
    def _build_base(self) -> Image.Image:
        col, bg = self.col, self.bg
        img = Image.new("RGB", (W, H), bg)
        d = ImageDraw.Draw(img)

        # phosphor bloom behind the figure + a cooler wash at the top
        blob = self._blob((820, 980), 30)
        img.paste(Image.new("RGB", blob.size, mix(bg, col, 0.55)),
                  (int(self.fig_cx - blob.size[0] / 2), int(self.ground - 900)), blob)
        blob2 = self._blob((980, 460), 16)
        img.paste(Image.new("RGB", blob2.size, mix(bg, col, 0.5)), (60, 70), blob2)

        # sparse code columns in the side margins
        rnd = random.Random(1337)
        fcol = font(24, "mono-regular")
        for cx in (40, 66, 988, 1014, 1040):
            y = rnd.randrange(-60, 10)
            while y < H - 60:
                if rnd.random() < 0.62:
                    d.text((cx, y), rnd.choice(CODE_CHARS), font=fcol,
                           fill=mix(bg, col, rnd.uniform(0.07, 0.22)))
                y += 34

        # scanlines
        img.paste((0, 0, 0), (0, 0), self._scan_mask(W, H, 52))

        # vignette
        try:
            vig = ImageOps.invert(Image.radial_gradient("L").resize(
                (W, H), Image.Resampling.BILINEAR)).point(lambda v: int(v * 0.40))
            img.paste((0, 0, 0), (0, 0), vig)
        except Exception:
            pass

        # caption band (captions are burned in on top, y ~ 1330-1620)
        d.rectangle((22, 1292, 1058, 1704), fill=mix(bg, (0, 0, 0), 0.55))
        d.line([(22, 1292), (1058, 1292)], fill=mix(bg, col, 0.30), width=2)
        d.text((40, 1300), ">", font=font(26, "mono"), fill=mix(bg, col, 0.45))

        # dotted ground line + hatch ticks
        gy = self.ground
        for x in range(30, 1052, 15):
            d.ellipse((x - 1, gy - 1, x + 1, gy + 1), fill=mix(bg, col, 0.38))
        for i in range(0, 29, 2):
            x = 30 + i * 35
            d.line([(x, gy + 16), (x + 11, gy + 29)], fill=mix(bg, col, 0.15), width=2)

        # window chrome
        edge = mix(bg, col, 0.36)
        d.rounded_rectangle((22, 22, 1058, 1898), radius=10, outline=edge, width=2)
        d.rectangle((22, 22, 1058, 98), fill=mix(bg, col, 0.09))
        d.line([(22, 98), (1058, 98)], fill=mix(bg, col, 0.42), width=2)
        for i, (cx, k) in enumerate(((58, 0.45), (86, 0.72), (114, 1.0))):
            d.ellipse((cx - 9, 51, cx + 9, 69), fill=mix(bg, col, k))
        d.text((148, 45), "shorts-lab — bash", font=font(28, "mono-regular"),
               fill=mix(bg, col, 0.60))
        d.line([(22, 1866), (1058, 1866)], fill=mix(bg, col, 0.26), width=2)
        d.text((40, 1876), "tty1 · 1080x1920 · 30fps · ctrl+c to quit",
               font=font(24, "mono-regular"), fill=mix(bg, col, 0.30))
        d.text((40, 1728), "shorts-lab@crt:~$", font=font(24, "mono-regular"),
               fill=mix(bg, col, 0.34))
        # faint system log under the caption band so the lower screen isn't dead
        flog = font(23, "mono-regular")
        dim = mix(bg, col, 0.17)
        for i, ln in enumerate((
                "[  0.000] crt0: phosphor warm-up ok",
                "[  0.412] usb0: 480Mbps · cable attached",
                "[  0.913] tty1: session shorts-lab started",
                "[  1.204] hint: never trust a free cable")):
            d.text((44, 1760 + i * 26), ln, font=flog, fill=dim)
        for x in range(1012, 1046, 6):
            d.point((x, 1764), fill=mix(bg, col, 0.30))
        return img

    def _build_sweep(self):
        band = Image.new("RGB", (W, 200), mix(self.bg, self.col, 0.42))
        mask = Image.new("L", (W, 200), 0)
        dm = ImageDraw.Draw(mask)
        for i in range(200):
            a = int(24 * math.sin(math.pi * i / 199.0) ** 1.4)
            dm.line([(0, i), (W, i)], fill=a)
        return band, mask

    def _variant(self, t: float) -> Image.Image:
        """Cached CRT-flicker brightness variant of the base (-2.8% .. +2.4%)."""
        lvl = int(round(2.0 + 2.0 * math.sin(t * 9.3) + 1.1 * math.sin(t * 31.7 + 1.1)))
        lvl = max(0, min(4, lvl))
        v = self._variants.get(lvl)
        if v is None:
            factor = (0.972, 0.986, 1.0, 1.012, 1.024)[lvl]
            v = ImageEnhance.Brightness(self._base).enhance(factor)
            self._variants[lvl] = v
        return v

    # ------------------------------------------------------------ photo tile
    def _tile(self, idx: int) -> Image.Image:
        key = (idx % len(self._pool)) if self._pool else ("none", idx)
        tile = self._tiles.get(key)
        if tile is None:
            try:
                tile = self._build_tile(idx)
            except Exception:
                tile = self._build_tile(-1)  # placeholder window, never crash
            self._tiles[key] = tile
        return tile

    def _build_tile(self, idx: int) -> Image.Image:
        _, _, w, h = self.win
        tw, th = w + 2 * PAD, BAR_H + h + PAD
        tile = Image.new("RGB", (tw, th), mix(self.bg, (0, 0, 0), 0.35))
        d = ImageDraw.Draw(tile)

        photo = None
        if idx >= 0:
            try:
                photo = photo_tinted(self.meta, self.root, idx, w, h,
                                     rgb=self.col, amount=0.55, gray=True)
            except Exception:
                photo = None
        area = self._ascii(photo, w, h) if photo is not None else self._placeholder(w, h)
        tile.paste(area, (PAD, BAR_H))

        # scanlines over the image window
        tile.paste((0, 0, 0), (PAD, BAR_H), self._scan_mask(w, h, 62))

        # frame + label bar
        d.rectangle((0, 0, tw - 1, th - 1), outline=mix(self.bg, self.col, 0.55), width=2)
        d.line([(PAD, BAR_H - 1), (tw - PAD, BAR_H - 1)],
               fill=mix(self.bg, self.col, 0.30), width=1)
        d.text((PAD, 5), "┌─ IMAGE ─", font=self._f_label,
               fill=mix(self.bg, self.col, 0.72))
        if idx >= 0 and self._pool:
            name = self._pool[idx % len(self._pool)].parent.name.upper()
        else:
            name = "NO SIGNAL"
        lbl = f"[{name}]"
        d.text((tw - PAD - 2 - d.textlength(lbl, font=self._f_label), 5), lbl,
               font=self._f_label, fill=self.col)
        # corner ticks
        for cx, cy, dx, dy in ((3, 3, 1, 1), (tw - 4, 3, -1, 1),
                               (3, th - 4, 1, -1), (tw - 4, th - 4, -1, -1)):
            d.line([(cx, cy), (cx + 14 * dx, cy)], fill=self.col, width=2)
            d.line([(cx, cy), (cx, cy + 14 * dy)], fill=self.col, width=2)
        return tile

    def _ascii(self, photo: Image.Image, w: int, h: int) -> Image.Image:
        """Duotone photo + luminance-driven ASCII overlay (built once, cached)."""
        g = ImageOps.grayscale(photo)
        g = ImageOps.autocontrast(g, cutoff=2).point(
            lambda v: int((v / 255.0) ** 1.45 * 255))
        cols = max(14, w // 13)
        rows = max(7, h // 18)
        small = g.resize((cols, rows), Image.Resampling.BOX)
        px = small.load()
        cw = w / float(cols)
        chh = h / float(rows)
        f = font(max(8, int(round(chh * 0.96))), "mono-regular")
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        col = self.col
        for ry in range(rows):
            for cx in range(cols):
                v = px[cx, ry]
                ch = ASCII_RAMP[min(9, v * 10 // 256)]
                if ch == " ":
                    continue
                a = 55 + int(v * 0.72)
                od.text((cx * cw, ry * chh - 2), ch, font=f,
                        fill=(col[0], col[1], col[2], min(235, a)))
        base = ImageEnhance.Brightness(photo).enhance(0.34).convert("RGBA")
        return Image.alpha_composite(base, ov).convert("RGB")

    def _placeholder(self, w: int, h: int) -> Image.Image:
        """Generated 'image window' used when no photo is available."""
        im = Image.new("RGB", (w, h), mix(self.bg, (0, 0, 0), 0.40))
        d = ImageDraw.Draw(im)
        grid = mix(self.bg, self.col, 0.10)
        for x in range(0, w, 24):
            d.line([(x, 0), (x, h)], fill=grid)
        for y in range(0, h, 24):
            d.line([(0, y), (w, y)], fill=grid)
        rnd = random.Random(4242)
        for _ in range(w * h // 900):
            x, y = rnd.randrange(w), rnd.randrange(h)
            d.point((x, y), fill=mix(self.bg, self.col, rnd.uniform(0.2, 0.5)))
        big = font(max(24, min(46, h // 6)), "mono")
        txt = "[ NO SIGNAL ]"
        d.text(((w - d.textlength(txt, font=big)) / 2, h * 0.40), txt,
               font=big, fill=self.col)
        sub = font(max(14, min(24, h // 12)), "mono-regular")
        s2 = "assets/photos/ · empty"
        d.text(((w - d.textlength(s2, font=sub)) / 2, h * 0.40 + big.size * 1.5), s2,
               font=sub, fill=mix(self.bg, self.col, 0.55))
        # disconnected plug glyph
        cx, cy = w // 2, int(h * 0.80)
        d.line([(cx - 60, cy), (cx + 20, cy)], fill=mix(self.bg, self.col, 0.7), width=5)
        d.line([(cx + 20, cy - 14), (cx + 20, cy + 14)], fill=mix(self.bg, self.col, 0.7), width=5)
        d.line([(cx + 34, cy - 10), (cx + 34, cy + 10)], fill=self.col, width=4)
        d.line([(cx + 46, cy - 10), (cx + 46, cy + 10)], fill=self.col, width=4)
        return im

    def _loading(self, d, x: int, y: int, w: int, h: int, t: float, dt: float):
        """Quick 'loading…' flicker when the photo index changes."""
        d.rectangle((x, y, x + w, y + h), fill=mix(self.bg, self.col, 0.12))
        rnd = random.Random(int(dt * 120) + 7)
        for i in range(0, h, 8):
            if rnd.random() < 0.55:
                d.line([(x, y + i), (x + w, y + i)],
                       fill=mix(self.bg, self.col, 0.20), width=1)
        f = font(34, "mono")
        dots = "." * (1 + int(dt * 14) % 3)
        txt = "> loading" + dots
        d.text((x + 26, y + h // 2 - 26), txt, font=f, fill=self.col)
        # block spinner
        n = 10
        k = int(dt * 40) % (n + 3)
        bar = "".join("█" if i < k else "░" for i in range(n))
        d.text((x + 26, y + h // 2 + 20), bar, font=font(26, "mono"),
               fill=mix(self.bg, self.col, 0.75))

    # ------------------------------------------------------------ overlays
    def _draw_status(self, d, t: float):
        txt = STATUS_LINES[int(t / 2.6) % len(STATUS_LINES)]
        w = d.textlength(txt, font=self._f_status)
        x = 1024 - w
        blink = (t % 1.4) < 0.9
        d.text((x, 47), txt, font=self._f_status,
               fill=mix(self.bg, self.col, 0.75 if blink else 0.30))

    def _draw_photo(self, img, d, t: float, p: float, duration: float):
        idx = 0 if p < 0.33 else (1 if p < 0.66 else 2)
        tile = self._tile(idx)
        x, y = self.win[0] - PAD, self.win[1] - BAR_H
        img.paste(tile, (x, y))
        dur = max(float(duration or 1.0), 0.01)
        for b in (0.33, 0.66):
            dt = t - b * dur
            if 0.0 <= dt < 0.30:
                self._loading(d, x, y, tile.size[0], tile.size[1], t, dt)
                break

    def _draw_sweep(self, img, t: float):
        band, mask = self._sweep
        y = int((t * 62.0) % (H + 300)) - 220
        img.paste(band, (0, y), mask)

    def _draw_code_sparks(self, d, t: float):
        rnd = random.Random(int(t * 6.0) * 7919 + 13)
        for _ in range(7):
            x = rnd.choice((44, 66, 988, 1014, 1040))
            y = rnd.randrange(112, 1250)
            d.text((x, y), rnd.choice(CODE_CHARS), font=self._f_code,
                   fill=mix(self.bg, self.col, 0.24))

    # ------------------------------------------------------------ title
    def _layout(self, title: str):
        up = (title or "").strip().upper()
        if self._tlay is not None and self._tlay[0] == up:
            return self._tlay[1]
        scratch = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        res = (0, [])
        if up:
            for size in range(84, 38, -2):
                f = font(size, "mono")
                lines = wrap_lines(scratch, up, f, _TITLE_MAXW)
                if len(lines) <= 3 and all(
                        scratch.textlength(l, font=f) <= _TITLE_MAXW for l in lines):
                    res = (size, lines)
                    break
            else:
                f = font(38, "mono")
                res = (38, wrap_lines(scratch, up, f, _TITLE_MAXW)[:3])
        self._tlay = (up, res)
        return res

    def _draw_title(self, img, d, t: float, title: str):
        size, lines = self._layout(title)
        if not lines:
            self._row_y = 300
            return
        f = font(size, "mono")
        lh = int(size * 1.16)
        tx = _TITLE_X + int(size * 0.60)
        y0 = _TITLE_Y

        total = sum(len(l) for l in lines)
        n = total if t >= 0.9 else int(round(total * max(0.0, t) / 0.9))
        shown: list[str] = []
        left = n
        for ln in lines:
            if left <= 0:
                break
            shown.append(ln[:left])
            left -= len(ln)

        # soft phosphor glow of the typed text (quarter res, blurred, upscaled)
        q = 4
        bw, bh = _TITLE_MAXW + 90, lh * len(lines) + 44
        gw, gh = max(4, bw // q), max(4, bh // q)
        glow = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gf = font(max(7, size // q + 1), "mono")
        for i, ln in enumerate(shown):
            gd.text(((tx - _TITLE_X) / q + 2, 10 + i * lh / q), ln, font=gf,
                    fill=(self.col[0], self.col[1], self.col[2], 235))
        glow = glow.filter(ImageFilter.GaussianBlur(2.4)).resize(
            (bw, bh), Image.Resampling.NEAREST)
        img.paste(glow, (_TITLE_X, y0 - 16), glow)

        # prompt + crisp text
        d.text((_TITLE_X, y0), ">", font=f, fill=mix(self.bg, self.col, 0.60))
        tcol = mix(self.col, (255, 255, 255), 0.30)
        for i, ln in enumerate(shown):
            d.text((tx, y0 + i * lh), ln, font=f, fill=tcol)

        # blinking block cursor at the end of the revealed text
        if (t % 1.06) < 0.62:
            if shown:
                li = len(shown) - 1
                cx = tx + d.textlength(shown[-1], font=f)
                cy = y0 + li * lh
            else:
                cx, cy = tx, y0
            cw = max(8, int(size * 0.55))
            d.rectangle((cx + 4, cy + int(size * 0.16), cx + 4 + cw, cy + int(size * 1.02)),
                        fill=self.col)

        self._row_y = y0 + len(lines) * lh + 18

    # ------------------------------------------------------------ counter row
    def _draw_counter_bar(self, d, p: float, counter: str, t: float):
        y = self._row_y
        txt = f"[ {progress_counter(counter, p).upper()} ]" if counter else "[ REC ]"
        f = self._f_badge
        tw = d.textlength(txt, font=f)
        bw = int(tw) + 34
        x = _TITLE_X
        d.rectangle((x, y, x + bw, y + 52), fill=self.col)
        d.text((x + 17, y + 9), txt, font=f, fill=self.bg_dark)

        # block progress bar: [██████░░░░░░] 42%
        fb = self._f_bar
        cw = d.textlength("M", font=fb)
        bx = x + bw + 24
        n = 24
        filled = int(round(p * n))
        xb = bx
        d.text((xb, y + 6), "[", font=fb, fill=mix(self.bg, self.col, 0.45))
        xb += cw
        d.text((xb, y + 6), "█" * filled, font=fb, fill=self.col)
        xb += cw * filled
        d.text((xb, y + 6), "░" * (n - filled), font=fb, fill=mix(self.bg, self.col, 0.34))
        xb += cw * (n - filled)
        d.text((xb, y + 6), "]", font=fb, fill=mix(self.bg, self.col, 0.45))
        xb += cw
        pct = f"{int(round(p * 100)):3d}%"
        d.text((xb + 10, y + 6), pct, font=fb, fill=mix(self.col, (255, 255, 255), 0.55))
        # thin underline
        d.line([(bx, y + 50), (min(1010, bx + cw * (n + 9)), y + 50)],
               fill=mix(self.bg, self.col, 0.22), width=1)

    # ------------------------------------------------------------ stickman
    def _geo(self, t: float, pose: str):
        s = self.fig_s
        gy = self.ground
        cx = float(self.fig_cx)
        if t < 0.9:
            k = t / 0.9
            k = 1.0 - (1.0 - k) ** 2
            cx = -170.0 + (cx + 170.0) * k
            pose = "walk"
        bob = 5.0 * s * math.sin(t * 2.2)
        shift = 10.0 * s * math.sin(t * 0.9)
        hip = (cx + shift, gy - 258.0 * s + bob)
        lean = 3.0 * math.sin(t * 1.3)
        shoulder = _pt(hip, 180 + lean, 212 * s)
        head = _pt(shoulder, 180 + lean, 96 * s)
        r = 74.0 * s
        lw = max(5, int(round(13 * s)))

        if pose == "walk":
            sw = 26.0 * math.sin(t * 11.0)
            angles = ((-15 + sw, -6 + sw * 0.45), (15 - sw, 6 - sw * 0.45))
        else:
            angles = ((-13, -5), (13, 5))
        legs = []
        for side, (a1, a2) in zip((-1, 1), angles):
            knee = _pt(hip, a1, 132 * s)
            foot = _pt(knee, a2, 132 * s)
            legs.append((side, hip, knee, foot))

        from themes import POSES

        (la, lf), (ra, rf) = POSES.get(pose, POSES["idle"])
        wob = 5.0 * math.sin(t * 7.0)
        arms = []
        for side, up, fore in ((-1, la, lf), (1, ra, rf)):
            elbow = _pt(shoulder, up, 108 * s)
            hand = _pt(elbow, fore + wob * side, 98 * s)
            arms.append((side, shoulder, elbow, hand, fore + wob * side))

        return dict(hip=hip, shoulder=shoulder, head=head, r=r, lw=lw,
                    legs=legs, arms=arms, pose=pose, s=s)

    def _draw_figure(self, img, d, t: float, pose: str):
        g = self._geo(t, pose)
        pose = g["pose"]
        s, lw = g["s"], g["lw"]
        hip = g["hip"]
        head = g["head"]
        r = g["r"]
        hx, hy = head

        # ground shadow
        d.ellipse((hip[0] - 118 * s, self.ground - 8, hip[0] + 118 * s, self.ground + 22),
                  fill=mix(self.bg, self.col, 0.11))

        polys = []
        for side, _h, knee, foot in g["legs"]:
            polys.append([hip, knee, foot, (foot[0] + side * 46 * s, foot[1] + 4 * s)])
        polys.append([hip, g["shoulder"]])
        for _side, sh, elbow, hand, _fore in g["arms"]:
            polys.append([sh, elbow, hand])

        # ---- glow: quarter-res RGBA box, blurred, nearest-upscaled
        xs, ys = [], []
        for poly in polys:
            for px, py in poly:
                xs.append(px)
                ys.append(py)
        xs += [hx - r, hx + r]
        ys += [hy - r, hy + r]
        bx0, by0 = int(min(xs)) - 46, int(min(ys)) - 46
        bx1, by1 = int(max(xs)) + 46, int(max(ys)) + 46
        bw, bh = max(8, bx1 - bx0), max(8, by1 - by0)
        q = 4
        gw, gh = max(4, bw // q), max(4, bh // q)
        layer = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        gcol = (self.col[0], self.col[1], self.col[2], 215)

        def T(pt):
            return ((pt[0] - bx0) / q, (pt[1] - by0) / q)

        glw = max(2, int(round(lw / q)) + 2)
        for poly in polys:
            ld.line([T(p) for p in poly], fill=gcol, width=glw, joint="curve")
        h0 = T((hx - r, hy - r))
        h1 = T((hx + r, hy + r))
        ld.ellipse((h0[0], h0[1], h1[0], h1[1]), outline=gcol, width=glw)
        layer = layer.filter(ImageFilter.GaussianBlur(2.6))
        up = layer.resize((bw, bh), Image.Resampling.NEAREST)
        img.paste(up, (bx0, by0), up)

        # ---- crisp line art
        core = self.core
        for poly in polys:
            d.line(poly, fill=core, width=lw, joint="curve")
        for _side, _h, knee, foot in g["legs"]:
            d.ellipse((knee[0] - lw * 0.55, knee[1] - lw * 0.55,
                       knee[0] + lw * 0.55, knee[1] + lw * 0.55), fill=core)
        for _side, _sh, elbow, hand, _f in g["arms"]:
            d.ellipse((elbow[0] - lw * 0.5, elbow[1] - lw * 0.5,
                       elbow[0] + lw * 0.5, elbow[1] + lw * 0.5), fill=core)
            d.ellipse((hand[0] - lw * 0.78, hand[1] - lw * 0.78,
                       hand[0] + lw * 0.78, hand[1] + lw * 0.78), fill=core)
        d.ellipse((hip[0] - lw * 0.6, hip[1] - lw * 0.6,
                   hip[0] + lw * 0.6, hip[1] + lw * 0.6), fill=core)

        # head: dark disc + glowing outline
        d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=self.bg_dark,
                  outline=core, width=lw)

        # ---- face
        thin = max(3, int(lw * 0.62))
        if pose in ("cheer", "shrug"):
            for ex in (-0.36, 0.36):
                exx = hx + ex * r
                d.ellipse((exx - 0.20 * r, hy - 0.36 * r, exx + 0.20 * r, hy + 0.04 * r),
                          fill=self.bg_dark, outline=core, width=max(3, lw // 2))
                d.ellipse((exx - 0.07 * r, hy - 0.24 * r, exx + 0.07 * r, hy - 0.08 * r),
                          fill=core)
            d.line([(hx - 0.66 * r, hy - 0.50 * r), (hx - 0.14 * r, hy - 0.62 * r)],
                   fill=core, width=thin)
            d.line([(hx + 0.66 * r, hy - 0.50 * r), (hx + 0.14 * r, hy - 0.62 * r)],
                   fill=core, width=thin)
            mr = 0.24 * r if pose == "cheer" else 0.20 * r
            d.ellipse((hx - mr, hy + 0.26 * r - mr, hx + mr, hy + 0.26 * r + mr), fill=core)
        elif pose == "think":
            for ex in (-0.36, 0.36):
                exx = hx + ex * r
                d.ellipse((exx - 0.18 * r, hy - 0.34 * r, exx + 0.18 * r, hy + 0.02 * r),
                          fill=self.bg_dark, outline=core, width=max(3, lw // 2))
                d.ellipse((exx - 0.08 * r, hy - 0.33 * r, exx + 0.08 * r, hy - 0.16 * r),
                          fill=core)
            d.line([(hx - 0.62 * r, hy - 0.56 * r), (hx - 0.12 * r, hy - 0.62 * r)],
                   fill=core, width=thin)
            d.line([(hx + 0.60 * r, hy - 0.36 * r), (hx + 0.14 * r, hy - 0.50 * r)],
                   fill=core, width=thin)
            d.line([(hx - 0.20 * r, hy + 0.52 * r), (hx + 0.20 * r, hy + 0.52 * r)],
                   fill=core, width=thin)
        else:
            for ex in (-0.36, 0.36):
                exx = hx + ex * r
                d.ellipse((exx - 0.09 * r, hy - 0.17 * r, exx + 0.09 * r, hy + 0.03 * r),
                          fill=core)
            d.line([(hx - 0.64 * r, hy - 0.47 * r), (hx - 0.10 * r, hy - 0.33 * r)],
                   fill=core, width=thin)
            d.line([(hx + 0.64 * r, hy - 0.47 * r), (hx + 0.10 * r, hy - 0.33 * r)],
                   fill=core, width=thin)
            mw = 0.23 * r + 0.07 * r * math.sin(t * 11.0)
            d.line([(hx - mw, hy + 0.50 * r), (hx + mw, hy + 0.50 * r)],
                   fill=core, width=thin)

        # emote glyph above the head
        if pose == "cheer":
            d.text((hx + r * 1.05, hy - r * 1.85), "!", font=font(int(52 * s), "mono"),
                   fill=self.col)
        elif pose == "think":
            d.text((hx + r * 1.05, hy - r * 1.85), "?", font=font(int(52 * s), "mono"),
                   fill=self.col)

        # action lines beside the raised hand for point / cheer
        if pose in ("point", "cheer"):
            sides = (1,) if pose == "point" else (-1, 1)
            for side, _sh, _elbow, hand, fore in g["arms"]:
                if side not in sides:
                    continue
                pulse = 3.0 * math.sin(t * 9.0 + side)
                for k, off in enumerate((-26, 0, 26)):
                    a = math.radians(fore + off)
                    ux, uy = math.sin(a), math.cos(a)
                    r0 = (52.0 + pulse + (6.0 if off == 0 else 0.0)) * s
                    r1 = r0 + (26.0 + 4.0 * math.sin(t * 11.0 + k * 1.7 + side)) * s
                    d.line([(hand[0] + ux * r0, hand[1] + uy * r0),
                            (hand[0] + ux * r1, hand[1] + uy * r1)],
                           fill=self.col, width=max(3, int(7 * s)))

    # ------------------------------------------------------------ frame
    def frame(self, t: float, pose: str, duration: float,
              title: str = "", counter: str = "",
              progress: float | None = None) -> Image.Image:
        if progress is None:
            progress = t / max(float(duration or 1.0), 0.01)
        p = max(0.0, min(1.0, float(progress)))
        title = (title or self.title or "").strip()
        counter = counter or self.counter

        img = self._variant(t).copy()
        d = ImageDraw.Draw(img)

        self._draw_status(d, t)
        self._draw_photo(img, d, t, p, duration)
        self._draw_figure(img, d, t, pose or "explain")
        self._draw_sweep(img, t)
        self._draw_title(img, d, t, title)
        self._draw_counter_bar(d, p, counter, t)
        self._draw_code_sparks(d, t)
        return img.copy()


def build(meta: dict, root) -> Renderer:
    return Renderer(meta, root)
