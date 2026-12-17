#!/usr/bin/env python3
"""BLUEPRINT theme -- a deep-navy technical drafting sheet for Shorts.

Every frame is an engineering drawing: navy drafting paper with a fine cyan
(minor) / white (major) grid, registration crosses, a drawing-sheet border with
corner marks and a small title block, an icy chalk stickman drawn as technical
linework (double stroke + construction circle + dimension lines) and one real
photo taped in as a duotone "reference photo" panel.

Palette metadata (``#palette:``) drives the grid / highlight colour; the paper
stays navy so any accent keeps contrast.  Scene variants move the reference
panel: "1" right-middle, "2" left-middle, "3" wide strip above the captions.

Only stdlib + Pillow.  Static layers are cached per palette/scene, photos are
cached per (scene, index) so steady-state frames cost one image copy plus a
handful of vector draw calls.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

try:  # imported as ``themes.blueprint`` (scripts/ is on sys.path)
    from themes import (
        CYCLE, H, POSES, W, accent, font, mix, photo_tinted, progress_counter,
        wrap_lines,
    )
except ImportError:  # pragma: no cover - direct relative import
    from . import (
        CYCLE, H, POSES, W, accent, font, mix, photo_tinted, progress_counter,
        wrap_lines,
    )

NAME = "blueprint"

# ------------------------------------------------------------------ palette
NAVY_EDGE = (5, 14, 29)
NAVY_CENTRE = (14, 38, 68)
NAVY_MID = (11, 31, 58)
NAVY_LIGHT = (18, 48, 82)

SHEET_L, SHEET_T, SHEET_R, SHEET_B = 56, 56, 1024, 1856
BLOCK = (64, 1646, 684, 1740)          # title block (bottom-left, under captions)
GRID_MINOR, GRID_MAJOR = 36, 180

CAPTION_BAND = (1300, 360)             # y, height of the darkened caption strip


# ------------------------------------------------------------------ helpers
def _pt(p, ang_deg, length):
    """Angle 0 = straight down, positive rotates toward +x."""
    a = math.radians(ang_deg)
    return (p[0] + length * math.sin(a), p[1] + length * math.cos(a))


def _smooth(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return x * x * (3.0 - 2.0 * x)


def _partial(pts, k: float):
    """First ``k`` fraction (by length) of a polyline."""
    if k <= 0.002 or len(pts) < 2:
        return []
    if k >= 0.998:
        return list(pts)
    segs = list(zip(pts, pts[1:]))
    total = sum(math.dist(a, b) for a, b in segs) or 1.0
    want = total * k
    out = [pts[0]]
    for a, b in segs:
        seg = math.dist(a, b)
        if want >= seg:
            out.append(b)
            want -= seg
        else:
            t = want / seg if seg else 0.0
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            break
    return out


def _arrow(d, a, b, col, size=14, width=2):
    d.line([a, b], fill=col, width=width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-1, 1):
        t = ang + math.pi + s * 0.44
        d.line([b, (b[0] + math.cos(t) * size, b[1] + math.sin(t) * size)],
               fill=col, width=width)


def _dashed(d, a, b, col, width=2, dash=12, gap=10):
    ax, ay = a
    bx, by = b
    length = math.hypot(bx - ax, by - ay)
    if length <= 0:
        return
    ux, uy = (bx - ax) / length, (by - ay) / length
    pos = 0.0
    while pos < length:
        e = min(pos + dash, length)
        d.line([(ax + ux * pos, ay + uy * pos), (ax + ux * e, ay + uy * e)],
               fill=col, width=width)
        pos = e + gap


def _cross(d, x, y, r, col, width=2):
    d.line([(x - r, y), (x + r, y)], fill=col, width=width)
    d.line([(x, y - r), (x, y + r)], fill=col, width=width)


def _tw(d, text, fnt, track):
    """Tracked (letter-spaced) text width."""
    if not text:
        return 0.0
    return sum(d.textlength(c, font=fnt) for c in text) + track * (len(text) - 1)


def _tracked(d, xy, text, fnt, fill, track, anchor="la"):
    x, y = xy
    total = _tw(d, text, fnt, track)
    if anchor[0] == "m":
        x -= total / 2.0
    elif anchor[0] == "r":
        x -= total
    for c in text:
        d.text((x, y), c, font=fnt, fill=fill, anchor="l" + anchor[1])
        x += d.textlength(c, font=fnt) + track


_BAND_CACHE: dict[tuple, Image.Image] = {}


def _caption_band():
    """Soft near-black strip so burned-in karaoke captions stay legible."""
    key = CAPTION_BAND
    im = _BAND_CACHE.get(key)
    if im is not None:
        return im
    _, bh = key
    strip = Image.new("L", (1, bh), 0)
    px = strip.load()
    for y in range(bh):
        t = y / max(1, bh - 1)
        # fade in / hold / fade out
        a = min(1.0, t / 0.18, (1.0 - t) / 0.22)
        px[0, y] = int(150 * max(0.0, a) ** 0.85)
    im = strip.resize((W, bh), Image.Resampling.BILINEAR)
    _BAND_CACHE[key] = im
    return im


# ------------------------------------------------------------------ renderer
class Renderer:
    def __init__(self, meta: dict, root: Path):
        self.meta = dict(meta or {})
        self.root = Path(root)
        self.acc = accent(self.meta, "cyan")

        self.chalk = mix((240, 250, 255), self.acc, 0.06)
        self.core = mix(NAVY_MID, (0, 0, 0), 0.52)
        self.head_fill = mix(NAVY_LIGHT, self.acc, 0.05)
        self.c_grid1 = mix(NAVY_MID, self.acc, 0.13)
        self.c_grid2 = mix(NAVY_MID, self.acc, 0.34)
        self.c_border = mix(NAVY_LIGHT, self.acc, 0.60)
        self.c_dim = mix(self.c_border, (0, 0, 0), 0.35)
        self.c_text = mix((212, 234, 250), self.acc, 0.16)
        self.c_text_dim = mix((148, 176, 204), self.acc, 0.12)
        self.c_paper = NAVY_CENTRE

        self.lay = {k: self._layout(k) for k in ("1", "2", "3")}

        self._bgs: dict[str, Image.Image] = {}
        self._photos: dict[tuple, Image.Image] = {}
        self._ph: dict[tuple, Image.Image] = {}
        self._titles: dict[str, Image.Image] = {}
        self._title_y: dict[str, int] = {}
        self._stamps: dict[str, Image.Image] = {}
        self._blocks: dict[tuple, Image.Image] = {}
        self._rot: dict[str, Image.Image] = {}
        self._tape: dict[str, Image.Image] = {}
        self._probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))

    # -------------------------------------------------------------- layout
    @staticmethod
    def _layout(scene: str) -> dict:
        if scene == "2":
            return dict(cx=660, ground=1244, s=1.0, photo=(86, 516, 392, 900),
                        text_side=1, dim_x=884, pidx=1)
        if scene == "3":
            return dict(cx=540, ground=952, s=0.80, photo=(84, 1000, 996, 1222),
                        text_side=-1, dim_x=704, pidx=2)
        return dict(cx=414, ground=1244, s=1.0, photo=(678, 516, 996, 900),
                    text_side=-1, dim_x=622, pidx=0)

    # ------------------------------------------------------------ backdrop
    def _bg(self, scene: str) -> Image.Image:
        bg = self._bgs.get(scene)
        if bg is not None:
            return bg
        lay = self.lay.get(scene, self.lay["1"])

        mask = Image.radial_gradient("L").resize((W, H), Image.Resampling.BILINEAR)
        img = Image.composite(Image.new("RGB", (W, H), NAVY_EDGE),
                              Image.new("RGB", (W, H), NAVY_CENTRE), mask)
        d = ImageDraw.Draw(img)

        # --- drafting grid -------------------------------------------------
        for x in range(0, W + 1, GRID_MINOR):
            major = (x % GRID_MAJOR) == 0
            d.line([(x, 0), (x, H)], fill=self.c_grid2 if major else self.c_grid1,
                   width=1)
        for y in range(0, H + 1, GRID_MINOR):
            major = (y % GRID_MAJOR) == 0
            d.line([(0, y), (W, y)], fill=self.c_grid2 if major else self.c_grid1,
                   width=1)

        # paper noise
        n = Image.effect_noise((W, H), 20).convert("L").point(lambda v: v // 14)
        img = ImageChops.add(img, Image.merge("RGB", (n, n, n)))
        d = ImageDraw.Draw(img)

        # dark strip behind the burned-in captions
        band_y, band_h = CAPTION_BAND
        img.paste(Image.new("RGB", (W, band_h), (2, 6, 14)),
                  (0, band_y), _caption_band())
        d = ImageDraw.Draw(img)

        # --- sheet border --------------------------------------------------
        d.rectangle((SHEET_L, SHEET_T, SHEET_R, SHEET_B), outline=self.c_border,
                    width=2)
        d.rectangle((SHEET_L + 10, SHEET_T + 10, SHEET_R - 10, SHEET_B - 10),
                    outline=self.c_dim, width=1)
        # corner brackets
        for cx, cy, sx, sy in ((SHEET_L, SHEET_T, 1, 1),
                               (SHEET_R, SHEET_T, -1, 1),
                               (SHEET_L, SHEET_B, 1, -1),
                               (SHEET_R, SHEET_B, -1, -1)):
            d.line([(cx, cy), (cx + sx * 54, cy)], fill=self.acc, width=4)
            d.line([(cx, cy), (cx, cy + sy * 54)], fill=self.acc, width=4)

        # margin coordinate ticks
        for y in range(140, SHEET_B - 60, 96):
            d.line([(SHEET_L, y), (SHEET_L + 10, y)], fill=self.c_dim, width=2)
            d.line([(SHEET_R - 10, y), (SHEET_R, y)], fill=self.c_dim, width=2)
        for x in range(140, SHEET_R - 60, 96):
            d.line([(x, SHEET_T), (x, SHEET_T + 10)], fill=self.c_dim, width=2)
            d.line([(x, SHEET_B - 10), (x, SHEET_B)], fill=self.c_dim, width=2)

        # registration crosses in the sheet corners (outside the content)
        for x, y in ((SHEET_L + 36, SHEET_B - 210), (SHEET_R - 36, SHEET_T + 210),
                     (SHEET_R - 36, SHEET_B - 210)):
            _cross(d, x, y, 16, self.c_dim, 2)
            d.ellipse((x - 24, y - 24, x + 24, y + 24), outline=self.c_dim, width=1)

        # --- reference-photo frame ----------------------------------------
        x0, y0, x1, y1 = lay["photo"]
        d.rectangle((x0 - 16, y0 - 16, x1 + 16, y1 + 16), outline=self.c_border,
                    width=2)
        d.rectangle((x0 - 7, y0 - 7, x1 + 7, y1 + 7), outline=self.c_dim, width=1)
        for cx, cy, sx, sy in ((x0 - 16, y0 - 16, 1, 1), (x1 + 16, y0 - 16, -1, 1),
                               (x0 - 16, y1 + 16, 1, -1), (x1 + 16, y1 + 16, -1, -1)):
            d.line([(cx, cy), (cx + sx * 30, cy)], fill=self.acc, width=3)
            d.line([(cx, cy), (cx, cy + sy * 30)], fill=self.acc, width=3)

        # --- title-block frame --------------------------------------------
        bx0, by0, bx1, by1 = BLOCK
        d.rectangle(BLOCK, outline=self.c_border, width=2)
        d.line([(bx0, by0 + 46), (bx1, by0 + 46)], fill=self.c_dim, width=1)
        d.line([(bx0 + 402, by0), (bx0 + 402, by0 + 46)], fill=self.c_dim, width=1)

        self._bgs[scene] = img
        return img

    # -------------------------------------------------------------- photos
    def _placeholder(self, w: int, h: int) -> Image.Image:
        key = (w, h)
        im = self._ph.get(key)
        if im is not None:
            return im
        im = Image.new("RGB", (w, h), mix(NAVY_MID, self.acc, 0.05))
        d = ImageDraw.Draw(im)
        for x in range(-h, w, 26):
            d.line([(x, 0), (x + h, h)], fill=mix(NAVY_MID, self.acc, 0.13), width=1)
        # schematic connector / cable
        cy = h // 2
        d.rounded_rectangle((w * 0.16, cy - 26, w * 0.34, cy + 26), radius=8,
                            outline=self.c_dim, width=3)
        d.line([(w * 0.34, cy), (w * 0.62, cy)], fill=self.c_dim, width=3)
        d.rounded_rectangle((w * 0.62, cy - 16, w * 0.78, cy + 16), radius=6,
                            outline=self.c_dim, width=3)
        for i in range(4):
            px = w * 0.18 + i * 14
            d.line([(px, cy - 18), (px, cy + 18)], fill=mix(NAVY_MID, self.acc, 0.35),
                   width=2)
        _arrow(d, (w * 0.16, cy + 52), (w * 0.34, cy + 52), self.c_dim, 10, 2)
        _arrow(d, (w * 0.34, cy + 52), (w * 0.16, cy + 52), self.c_dim, 10, 2)
        f = font(24, "mono")
        _tracked(d, (w / 2, h - 34), "NO REF. PHOTO", f, self.c_text_dim, 3, "ma")
        self._ph[key] = im
        return im

    def _photo(self, img: Image.Image, d, dg, lay: dict, p: float, scene: str):
        x0, y0, x1, y1 = lay["photo"]
        w, h = x1 - x0, y1 - y0
        idx = lay["pidx"] + (1 if p > 0.36 else 0) + (1 if p > 0.72 else 0)
        key = (scene, idx, w, h)
        im = self._photos.get(key)
        if im is None:
            if len(self._photos) > 24:
                self._photos.clear()
            rgb = mix((70, 160, 220), self.acc, 0.25)
            im = photo_tinted(self.meta, self.root, idx, w, h, rgb=rgb, amount=0.62,
                              gray=True)
            if im is None:
                im = self._placeholder(w, h)
            self._photos[key] = im
        img.paste(im, (x0, y0))

        # inner registration marks over the image
        for cx, cy in ((x0 + 18, y0 + 18), (x1 - 18, y0 + 18),
                       (x0 + 18, y1 - 18), (x1 - 18, y1 - 18)):
            _cross(d, cx, cy, 9, self.acc, 1)

        # callout chip
        label = f"REF. PHOTO {idx + 1:02d}"
        f = font(23, "mono")
        tw = d.textlength(label, font=f)
        cw, ch = tw + 30, 40
        cx0, cy0 = x0 + 12, y0 + 12
        dg.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=4,
                             fill=(8, 22, 42, 214), outline=self.acc + (255,), width=2)
        d.text((cx0 + cw / 2, cy0 + ch / 2 - 1), label, font=f,
               fill=self.c_text, anchor="mm")

        # tape strips
        tape = self._tape_tile()
        img.paste(tape, (x0 - 30, y0 - 24), tape)
        img.paste(tape, (x1 - 86, y1 - 30), tape)

    def _tape_tile(self) -> Image.Image:
        im = self._tape.get("t")
        if im is not None:
            return im
        w, h = 114, 38
        tile = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.rectangle((0, 0, w * 4, h * 4), fill=(206, 228, 244, 40))
        d.line([(0, 3), (w * 4, 3)], fill=(220, 238, 250, 86), width=4)
        d.line([(0, h * 4 - 3), (w * 4, h * 4 - 3)], fill=(220, 238, 250, 86), width=4)
        # torn ends
        for i in range(0, h * 4, 22):
            d.polygon([(0, i), (10, i + 11), (0, i + 22)], fill=(0, 0, 0, 0))
            d.polygon([(w * 4, i), (w * 4 - 10, i + 11), (w * 4, i + 22)],
                      fill=(0, 0, 0, 0))
        im = tile.resize((w, h), Image.Resampling.LANCZOS).rotate(
            -7, expand=True, resample=Image.Resampling.BICUBIC)
        self._tape["t"] = im
        return im

    # ------------------------------------------------------------- stickman
    def _stroke(self, d, dg, pts, width, glow=True):
        if glow:
            dg.line(pts, fill=self.acc + (34,), width=width + 12, joint="curve")
        d.line(pts, fill=self.chalk, width=width, joint="curve")
        d.line(pts, fill=self.core, width=max(3, int(width * 0.54)), joint="curve")

    def _joint(self, d, p, r):
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=self.chalk)
        d.ellipse((p[0] - r * 0.5, p[1] - r * 0.5, p[0] + r * 0.5, p[1] + r * 0.5),
                  fill=self.core)

    def _figure(self, t: float, pose: str, lay: dict, walk_k: float) -> dict:
        """Joint geometry for the current frame (no drawing)."""
        s = lay["s"]
        cx = lay["cx"]
        ground = lay["ground"]
        if walk_k < 1.0:
            cx = -180 + (lay["cx"] + 180) * walk_k
            pose = "walk"
        bob = 4.5 * s * math.sin(t * 2.2)
        hip = (cx + 9 * s * math.sin(t * 0.9), ground - 258 * s + bob)
        lean = 3.0 * math.sin(t * 1.3)
        shoulder = _pt(hip, 180 + lean, 212 * s)
        head = _pt(shoulder, 180 + lean, 96 * s)
        r = 74 * s

        if pose == "walk":
            sw = 30.0 * math.sin(t * 11.0)
            legs = ((-15 + sw * 0.55, -6 + sw * 0.25), (15 - sw * 0.55, 6 - sw * 0.25))
        else:
            legs = ((-13, -5), (13, 5))
        knees, feet = [], []
        for a1, a2 in legs:
            knee = _pt(hip, a1, 132 * s)
            feet.append(_pt(knee, a2, 132 * s))
            knees.append(knee)

        (la, lf), (ra, rf) = POSES.get(pose, POSES["idle"])
        wob = 5.0 * math.sin(t * 7.0)
        arms = []
        for side, up, fore in ((-1, la, lf), (1, ra, rf)):
            elbow = _pt(shoulder, up, 108 * s)
            arms.append((elbow, _pt(elbow, fore + wob * side, 98 * s)))

        return dict(s=s, cx=cx, ground=ground, hip=hip, shoulder=shoulder,
                    head=head, r=r, knees=knees, feet=feet, arms=arms,
                    pose=pose, hand=arms[1][1], hand_l=arms[0][1])

    def _draw_figure(self, d, dg, fig: dict, t: float):
        s = fig["s"]
        lw = max(9, int(round(18 * s)))
        jr = lw * 0.5
        hip, shoulder, head = fig["hip"], fig["shoulder"], fig["head"]
        r = fig["r"]

        # ---- legs
        for i, (knee, foot) in enumerate(zip(fig["knees"], fig["feet"])):
            side = -1 if i == 0 else 1
            self._stroke(d, dg, [hip, knee, foot], lw)
            self._joint(d, knee, jr)
            self._stroke(d, dg, [foot, (foot[0] + side * 48 * s, foot[1] + 4 * s)],
                         lw, glow=False)

        # ---- torso
        self._stroke(d, dg, [hip, shoulder], lw)
        self._joint(d, hip, jr)

        # ---- arms
        for (elbow, hand) in fig["arms"]:
            self._stroke(d, dg, [shoulder, elbow, hand], lw)
            self._joint(d, elbow, jr * 0.9)
            self._joint(d, hand, jr * 1.15)
        self._joint(d, shoulder, jr * 0.9)

        # ---- head
        hx, hy = head
        dg.ellipse((hx - r - 26 * s, hy - r - 26 * s, hx + r + 26 * s, hy + r + 26 * s),
                   outline=self.acc + (26,), width=int(2 * s) + 1)
        d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=self.head_fill,
                  outline=self.chalk, width=lw)
        inset = lw * 0.85
        d.ellipse((hx - r + inset, hy - r + inset, hx + r - inset, hy + r - inset),
                  outline=self.core, width=max(3, int(lw * 0.5)))

        # construction circle (dashed)
        cr = r + 20 * s
        for i in range(14):
            a0 = i * (360 / 14)
            dg.arc((hx - cr, hy - cr, hx + cr, hy + cr), a0, a0 + 15,
                   fill=self.acc + (95,), width=2)

        # ---- face
        pose = fig["pose"]
        ey = hy - 8 * s
        ex = 25 * s
        if pose in ("cheer", "shrug"):
            for sx in (-1, 1):
                d.ellipse((hx + sx * ex - 11 * s, ey - 12 * s,
                           hx + sx * ex + 11 * s, ey + 8 * s), fill=self.chalk)
                d.ellipse((hx + sx * ex - 5 * s, ey - 8 * s,
                           hx + sx * ex + 5 * s, ey + 2 * s), fill=self.core)
            d.line([(hx - 48 * s, hy - 34 * s), (hx - 12 * s, hy - 44 * s)],
                   fill=self.chalk, width=max(5, int(8 * s)))
            d.line([(hx + 48 * s, hy - 34 * s), (hx + 12 * s, hy - 44 * s)],
                   fill=self.chalk, width=max(5, int(8 * s)))
            mr = 16 * s
            d.ellipse((hx - mr, hy + 32 * s - mr, hx + mr, hy + 32 * s + mr),
                      fill=self.chalk)
            d.ellipse((hx - mr * 0.5, hy + 32 * s - mr * 0.5,
                       hx + mr * 0.5, hy + 32 * s + mr * 0.5), fill=self.core)
        else:
            for sx in (-1, 1):
                d.ellipse((hx + sx * ex - 8 * s, ey - 8 * s,
                           hx + sx * ex + 8 * s, ey + 8 * s), fill=self.chalk)
            # determined / angry brows
            d.line([(hx - 46 * s, hy - 30 * s), (hx - 10 * s, hy - 19 * s)],
                   fill=self.chalk, width=max(5, int(9 * s)))
            d.line([(hx + 46 * s, hy - 30 * s), (hx + 10 * s, hy - 19 * s)],
                   fill=self.chalk, width=max(5, int(9 * s)))
            mw = (14 + 7 * math.sin(t * 11.0)) * s
            d.line([(hx - mw, hy + 34 * s), (hx + mw, hy + 34 * s)],
                   fill=self.chalk, width=max(5, int(7 * s)))

        # ---- datum line + ground hatch
        cx, ground = fig["cx"], fig["ground"]
        _dashed(d, (cx - 300 * s, ground), (cx + 300 * s, ground), self.c_dim, 2, 18, 10)
        for i in range(-3, 4):
            x = cx + i * 46 * s
            d.line([(x, ground + 7), (x + 22 * s, ground + 27)], fill=self.c_dim,
                   width=2)

    # ---------------------------------------------------------- annotations
    def _rot_label(self, text: str, size: int = 22) -> Image.Image:
        key = f"{text}|{size}"
        im = self._rot.get(key)
        if im is not None:
            return im
        f = font(size, "mono")
        w = int(self._probe.textlength(text, font=f)) + 10
        tile = Image.new("RGBA", (w, size + 12), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((5, size * 0.05), text, font=f,
                                  fill=self.c_text_dim + (255,))
        im = tile.rotate(90, expand=True)
        self._rot[key] = im
        return im

    def _annotate(self, img, d, dg, t: float, p: float, fig: dict, lay: dict):
        s = fig["s"]
        side = lay["text_side"]
        m = 78
        step = min(2, int(p * 3))
        notes = ("SIGNAL: WEAK", f"LATENCY {42 - 4 * step} ms", f"FIX {step + 1}/3")

        # ---- note block (stacked margin labels) + one leader to the hand
        f = font(29, "mono")
        ly0 = 452
        lh = 42
        k0 = _smooth((p - 0.04) / 0.10)
        if k0 > 0:
            block_w = max(d.textlength(n, font=f) for n in notes)
            if side < 0:
                tx = m + 18
                bar_x = m + 4
                x0 = m + 18 + block_w + 20
            else:
                tx = W - m - 18 - block_w
                bar_x = W - m + 2
                x0 = W - m - 18 - block_w - 20
            d.line([(bar_x, ly0 + 4), (bar_x, ly0 + lh * (len(notes) - 1) + 30)],
                   fill=self.acc, width=3)
            for i, note in enumerate(notes):
                k = _smooth((p - 0.04 - i * 0.05) / 0.10)
                if k <= 0:
                    continue
                ly = ly0 + i * lh
                shown = note[:max(1, int(round(len(note) * k)))]
                d.text((tx, ly), shown, font=f, fill=self.c_text)
                d.rectangle((tx - 13, ly + 12, tx - 6, ly + 19), fill=self.acc)

            # single leader from the block to the raised hand
            k = _smooth((p - 0.10) / 0.16)
            tgt = (fig["hand"][0] + side * 24 * s, fig["hand"][1] - 8 * s)
            path = [(x0, ly0 + 16), (x0 - side * 40, ly0 + 16), tgt]
            seg = _partial(path, k)
            if len(seg) >= 2:
                d.line(seg, fill=self.c_dim, width=2)
                if k > 0.85:
                    _arrow(d, seg[-2], seg[-1], self.acc, 13, 2)
                else:
                    d.ellipse((seg[-1][0] - 4, seg[-1][1] - 4,
                               seg[-1][0] + 4, seg[-1][1] + 4), fill=self.acc)

        # ---- vertical dimension line in the gutter
        dx = lay["dim_x"]
        k2 = _smooth((p - 0.14) / 0.18)
        top = fig["head"][1] - fig["r"] - 10 * s
        bot = fig["ground"]
        if k2 > 0:
            y_end = top + (bot - top) * k2
            d.line([(dx, top), (dx, y_end)], fill=self.c_dim, width=2)
            d.line([(dx - 12, top), (dx + 12, top)], fill=self.c_dim, width=2)
            if k2 > 0.98:
                d.line([(dx - 12, bot), (dx + 12, bot)], fill=self.c_dim, width=2)
                _arrow(d, (dx, bot - 40), (dx, bot), self.c_dim, 12, 2)
                _arrow(d, (dx, top + 40), (dx, top), self.c_dim, 12, 2)
            lab = self._rot_label("H 6.10")
            mid = (top + y_end) / 2
            dg.rectangle((dx + 6, mid - lab.height / 2, dx + 8 + lab.width,
                          mid + lab.height / 2), fill=(8, 22, 42, 200))
            img.paste(lab, (int(dx + 8), int(mid - lab.height / 2)), lab)

        # datum label
        f2 = font(20, "mono")
        _tracked(d, (dx - 96, fig["ground"] + 12), "DATUM A", f2,
                 self.c_text_dim, 3, "la")

    # ---------------------------------------------------------------- title
    def _title_layer(self, title: str):
        up = (title or "").strip().upper()
        if not up:
            return None
        lay = self._titles.get(up)
        if lay is not None:
            return lay

        probe = self._probe
        size = 100
        lines = [up]
        track = 6.0
        while size >= 42:
            f = font(size, "display")
            track = size * 0.055
            lines = wrap_lines(probe, up, f, 872)
            if len(lines) > 2:
                size -= 4
                continue
            if max(_tw(probe, ln, f, track) for ln in lines) <= 872:
                break
            size -= 4

        f = font(size, "display")
        lh = int(size * 1.06) + 8
        im = Image.new("RGBA", (W, 460), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        y = 92
        for ln in lines:
            # glow pass then crisp icy-white pass
            _tracked(d, (W / 2, y), ln, f, self.acc + (58,), track, "ma")
            _tracked(d, (W / 2, y + 2), ln, f, (247, 253, 255, 255), track, "ma")
            y += lh

        # dimension underline with outward arrowheads
        uy = y + 12
        _arrow(d, (W / 2, uy), (100, uy), self.c_border + (255,), 15, 2)
        _arrow(d, (W / 2, uy), (W - 100, uy), self.c_border + (255,), 15, 2)
        for x in (100, W - 100):
            d.line([(x, uy - 9), (x, uy + 9)], fill=self.c_border + (255,), width=2)
        for i in range(1, 8):
            x = 100 + (W - 200) * i / 8
            d.line([(x, uy - 5), (x, uy + 5)], fill=self.c_dim + (200,), width=1)

        self._titles[up] = im
        self._title_y[up] = int(uy)
        return im

    def _stamp(self, text: str):
        im = self._stamps.get(text)
        if im is not None:
            return im
        f = font(30, "mono")
        tw = self._probe.textlength(text, font=f)
        w = int(tw) + 52
        im = Image.new("RGBA", (w + 6, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((2, 2, w + 2, 60), radius=6, fill=self.acc + (30,),
                            outline=self.acc + (255,), width=3)
        d.text(((w + 4) / 2, 31), text, font=f, fill=(240, 252, 255, 255),
               anchor="mm")
        self._stamps[text] = im
        return im

    def _block_text(self, counter_txt: str, title: str):
        key = (counter_txt, title[:40])
        im = self._blocks.get(key)
        if im is not None:
            return im
        bx0, by0, bx1, by1 = BLOCK
        im = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f1 = font(27, "mono")
        f2 = font(19, "mono")
        d.text((12, 9), f"DWG {counter_txt}", font=f1, fill=self.c_text + (255,))
        d.text((414, 12), "SHEET 1/1", font=f2, fill=self.c_text_dim + (255,))
        tt = (title or "").upper()
        while tt and d.textlength(tt, font=f2) > 376:
            tt = tt[:-2]
        if tt and tt != (title or "").upper():
            tt = tt[:-1] + ".."
        d.text((12, 55), tt, font=f2, fill=self.c_text_dim + (255,))
        d.text((414, 55), "SCALE 1:1", font=f2, fill=self.c_text_dim + (255,))
        self._blocks[key] = im
        if len(self._blocks) > 16:
            self._blocks.pop(next(iter(self._blocks)))
        return im

    # ---------------------------------------------------------------- ruler
    def _ruler(self, d, p: float):
        x0, x1, y = 96, 984, 1300
        d.line([(x0, y), (x1, y)], fill=self.c_dim, width=2)
        n = 32
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            major = (i % 4) == 0
            h = 15 if major else 8
            on = (i / n) <= p + 1e-6
            d.line([(x, y), (x, y - h)], fill=self.acc if on else self.c_dim,
                   width=3 if major else 2)
        fw = (x1 - x0) * p
        if fw > 2:
            d.line([(x0, y + 5), (x0 + fw, y + 5)], fill=self.acc, width=3)
        f = font(21, "mono")
        d.text((x0, y - 40), "0", font=f, fill=self.c_text_dim, anchor="la")
        d.text((x1, y - 40), f"{int(round(p * 100)):02d}%", font=f,
               fill=self.c_text_dim, anchor="ra")

    # ---------------------------------------------------------------- frame
    def frame(self, t: float, pose: str, duration: float, title: str = "",
              counter: str = "", progress: float | None = None) -> Image.Image:
        if progress is None or progress != progress:
            progress = (t / duration) if duration else 0.0
        p = max(0.0, min(1.0, float(progress)))
        scene = str(self.meta.get("scene", "1") or "1")
        if scene not in self.lay:
            scene = "1"
        lay = self.lay[scene]

        img = self._bg(scene).copy()
        d = ImageDraw.Draw(img)
        dg = ImageDraw.Draw(img, "RGBA")

        walk_k = 1.0
        if t < 0.9:
            k = max(0.0, t / 0.9)
            walk_k = 1.0 - (1.0 - k) ** 2
            pose = "walk"

        self._photo(img, d, dg, lay, p, scene)

        # slow scanning line across the drawing
        sy = 360 + ((t * 0.085) % 1.0) * 900
        for i, a in enumerate((8, 16, 30, 54)):
            dg.line([(SHEET_L + 4, sy - i * 3), (SHEET_R - 4, sy - i * 3)],
                    fill=self.acc + (a,), width=2 if i == 3 else 1)

        fig = self._figure(t, pose, lay, walk_k)

        # pulsing halo behind the head
        pr = 0.5 + 0.5 * math.sin(t * 1.7)
        hx, hy = fig["head"]
        rr = 190 * fig["s"]
        dg.ellipse((hx - rr, hy - rr, hx + rr, hy + rr),
                   fill=self.acc + (5 + int(6 * pr),))

        # annotations sit *behind* the figure so leaders never cut the body
        self._annotate(img, d, dg, t, p, fig, lay)
        self._draw_figure(d, dg, fig, t)

        tl = self._title_layer(title)
        stamp = self._stamp(progress_counter(counter, p).upper())
        if tl is not None:
            img.paste(tl, (0, 0), tl)
            sy_stamp = self._title_y.get((title or "").strip().upper(), 300) + 10
            img.paste(stamp, (988 - stamp.width, sy_stamp), stamp)
        else:
            img.paste(stamp, (988 - stamp.width, 96), stamp)

        self._ruler(d, p)

        # title block text + blinking tick
        bx0, by0, bx1, by1 = BLOCK
        blk = self._block_text(progress_counter(counter, p).upper(), title)
        img.paste(blk, (bx0, by0), blk)
        blink = 90 + int(140 * (0.5 + 0.5 * math.sin(t * 3.9)))
        dg.rectangle((bx1 - 20, by0 + 8, bx1 - 8, by0 + 20),
                     fill=self.acc + (blink,))
        return img


def build(meta: dict, root) -> Renderer:
    return Renderer(meta, Path(root))
