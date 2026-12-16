#!/usr/bin/env python3
"""Stickman / whiteboard-frame renderer.

Draws a paper-textured 1080x1920 frame with a hand-drawn stickman, bold title,
optional counter pill and progress bar. No assets, no AI image service, no browser.

Features:
- Walk-in entrance during the first 0.9 s, then an ink stickman on a hatched
  ground line with a soft ground shadow under the feet.
- Pose-driven facial expressions: determined/angry (default), surprised
  (wide eyes + open round mouth) for "cheer"/"shrug", and thinking (eyes
  looking up, flat mouth, raised brow) for "think".
- Action lines beside the raised hand for "point" and "cheer".
- Deterministic pastel tech props beside the figure (popup window, warning
  triangle, robot, gear, wifi icon, floating "404"). The active pair changes
  every ~1/7 of the progress, and prop tiles plus composited paper+prop
  backgrounds are pre-rendered and cached so frames stay fast.
"""
import math
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

W, H = 1080, 1920
PAPER = (243, 238, 226)
INK = (28, 24, 20)
MUTED = (214, 207, 192)
YELLOW = (255, 196, 46)

# ---------------------------------------------------------------- tech props
PROP_INK = (98, 90, 78)          # softer warm-gray outline for props
SHADOW = (214, 205, 188)         # ground shadow under the figure
CARD_FILL = (250, 246, 236)
SKY = (186, 212, 234)
SKY_DARK = (104, 158, 206)
MINT = (190, 224, 208)
SUN = (250, 222, 150)
CORAL = (240, 170, 146)
RED_SOFT = (212, 108, 92)
GOLD = (224, 174, 78)
LEAF = (118, 172, 134)
LILAC = (214, 206, 236)
TEXT_LINE = (219, 212, 199)
_SS = 2                          # supersampling factor for prop tiles

# Per-bucket prop layout: x, y are top-left tile positions on the 1080x1920
# canvas. Props stay out of the header (top ~400px), the caption zone (below
# the ground line at y=1320) and the stickman's central silhouette.
PROP_LAYOUT = [
    [("window", 742, 468), ("wifi", 42, 610)],
    [("warning", 48, 486), ("404", 736, 1036)],
    [("gear", 62, 470), ("window", 742, 560)],
    [("robot", 54, 566), ("wifi", 800, 520)],
    [("404", 34, 500), ("gear", 800, 1000)],
    [("window", 24, 968), ("warning", 788, 520)],
    [("wifi", 70, 1000), ("robot", 800, 508)],
]

FONT_CANDIDATES = [
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/ariblk.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
]


def _find_font() -> str | None:
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return p
    return None


_FONT_PATH = _find_font()
_font_cache: dict[int, ImageFont.FreeTypeFont] = {}


def font(size: int):
    if size not in _font_cache:
        if _FONT_PATH:
            _font_cache[size] = ImageFont.truetype(_FONT_PATH, size)
        else:
            try:
                _font_cache[size] = ImageFont.load_default(size=size)
            except TypeError:
                _font_cache[size] = ImageFont.load_default()
    return _font_cache[size]


def _pt(p, ang_deg, length):
    """Angle 0 = straight down, positive rotates toward +x."""
    a = math.radians(ang_deg)
    return (p[0] + length * math.sin(a), p[1] + length * math.cos(a))


# (upper arm angle, forearm angle) for left and right; 0=down, 180=up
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
CYCLE = ["point", "explain", "open", "shrug", "point", "cheer", "explain", "think", "open"]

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
    idx = 1 + int(p * total)
    idx = max(1, min(total, idx))
    return f"{prefix}{idx:0{len(cur)}d}/{total}"


def _paper() -> Image.Image:
    base = Image.new("RGB", (W, H), PAPER)
    grain = Image.effect_noise((W, H), 16).convert("L").point(lambda v: v // 9)
    grain_rgb = Image.merge("RGB", (grain, grain, grain))
    return ImageChops.add(base, grain_rgb)


# ---------------------------------------------------------------- prop tiles
def _sc(vals):
    """Scale a flat coordinate tuple by the supersampling factor."""
    return tuple(int(round(v * _SS)) for v in vals)


def _tile(w: int, h: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (w * _SS, h * _SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _finish(im: Image.Image, w: int, h: int) -> Image.Image:
    return im.resize((w, h), Image.Resampling.LANCZOS)


def _prop_window() -> Image.Image:
    """Small popup-window card with title bar, dots, X button and text lines."""
    w, h, s = 310, 215, _SS
    im, d = _tile(w, h)
    # body + title bar
    d.rounded_rectangle(_sc((4, 4, 306, 211)), radius=20 * s, fill=CARD_FILL)
    d.rounded_rectangle(_sc((4, 4, 306, 62)), radius=20 * s, fill=SKY)
    d.rectangle(_sc((4, 36, 306, 62)), fill=SKY)
    d.line(_sc((4, 62, 306, 62)), fill=PROP_INK, width=6 * s)
    d.rounded_rectangle(_sc((4, 4, 306, 211)), radius=20 * s, outline=PROP_INK, width=6 * s)
    # traffic-light dots
    for cx, col in ((34, RED_SOFT), (60, GOLD), (86, LEAF)):
        d.ellipse(_sc((cx - 9, 24, cx + 9, 42)), fill=col)
    # close X
    d.line(_sc((268, 21, 292, 45)), fill=RED_SOFT, width=8 * s)
    d.line(_sc((292, 21, 268, 45)), fill=RED_SOFT, width=8 * s)
    # fake text lines + button
    for box in ((34, 96, 224, 112), (34, 132, 256, 148), (34, 168, 176, 184)):
        d.rounded_rectangle(_sc(box), radius=8 * s, fill=TEXT_LINE)
    d.rounded_rectangle(_sc((228, 158, 284, 194)), radius=14 * s,
                        fill=SUN, outline=PROP_INK, width=5 * s)
    return _finish(im, w, h)


def _prop_warning() -> Image.Image:
    """Soft-yellow warning triangle with an exclamation mark."""
    w, h, s = 270, 235, _SS
    im, d = _tile(w, h)
    tri = [(135, 16), (256, 214), (14, 214)]
    pts = [(x * s, y * s) for x, y in tri]
    d.polygon(pts, fill=SUN)
    d.line(pts + [pts[0]], fill=PROP_INK, width=7 * s, joint="curve")
    for x, y in pts:                       # round off the corners
        rr = 3.5 * s
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=PROP_INK)
    dark = (64, 56, 46)
    d.rounded_rectangle(_sc((126, 78, 144, 156)), radius=9 * s, fill=dark)
    d.ellipse(_sc((124, 178, 146, 200)), fill=dark)
    return _finish(im, w, h)


def _prop_robot() -> Image.Image:
    """Friendly pastel robot head with antenna, ears and chest panel."""
    w, h, s = 220, 252, _SS
    im, d = _tile(w, h)
    # antenna
    d.line(_sc((110, 58, 110, 26)), fill=PROP_INK, width=7 * s)
    d.ellipse(_sc((98, 8, 122, 32)), fill=RED_SOFT, outline=PROP_INK, width=5 * s)
    # ears
    d.rounded_rectangle(_sc((4, 108, 36, 168)), radius=12 * s,
                        fill=SUN, outline=PROP_INK, width=6 * s)
    d.rounded_rectangle(_sc((184, 108, 216, 168)), radius=12 * s,
                        fill=SUN, outline=PROP_INK, width=6 * s)
    # body + chest panel
    d.rounded_rectangle(_sc((62, 184, 158, 250)), radius=20 * s,
                        fill=SKY, outline=PROP_INK, width=6 * s)
    d.rounded_rectangle(_sc((84, 204, 136, 230)), radius=9 * s,
                        fill=CARD_FILL, outline=PROP_INK, width=4 * s)
    # head
    d.rounded_rectangle(_sc((26, 56, 194, 186)), radius=36 * s,
                        fill=MINT, outline=PROP_INK, width=7 * s)
    # eyes (pupils glance toward the middle)
    for ex, px in ((76, 80), (144, 140)):
        d.ellipse(_sc((ex - 20, 96, ex + 20, 136)), fill=CARD_FILL,
                  outline=PROP_INK, width=5 * s)
        d.ellipse(_sc((px - 9, 108, px + 9, 126)), fill=INK)
    # mouth
    d.rounded_rectangle(_sc((84, 148, 136, 164)), radius=8 * s, fill=(64, 56, 46))
    return _finish(im, w, h)


def _prop_gear() -> Image.Image:
    """Pastel eight-tooth cog with a centre hole and inner ring."""
    w, h, s = 230, 230, _SS
    im, d = _tile(w, h)
    cx = cy = 115.0
    pts = []
    for i in range(8):
        a = i * 45.0
        for da, rad in ((-20.0, 84.0), (-11.0, 108.0), (11.0, 108.0), (20.0, 84.0)):
            t = math.radians(a + da)
            pts.append(((cx + rad * math.sin(t)) * s, (cy - rad * math.cos(t)) * s))
    d.polygon(pts, fill=LILAC)
    d.line(pts + [pts[0]], fill=PROP_INK, width=6 * s, joint="curve")
    d.ellipse(_sc((cx - 58, cy - 58, cx + 58, cy + 58)),
              outline=(176, 166, 204), width=5 * s)
    d.ellipse(_sc((cx - 36, cy - 36, cx + 36, cy + 36)), fill=PAPER,
              outline=PROP_INK, width=6 * s)
    return _finish(im, w, h)


def _prop_wifi() -> Image.Image:
    """Light-blue wifi / signal arcs over a dot."""
    w, h, s = 240, 200, _SS
    im, d = _tile(w, h)
    cx, cy = 120, 168
    for rad in (48, 88, 128):
        d.arc(_sc((cx - rad, cy - rad, cx + rad, cy + rad)), 225, 315,
              fill=SKY_DARK, width=15 * s)
    d.ellipse(_sc((cx - 18, cy - 18, cx + 18, cy + 18)), fill=SKY_DARK)
    return _finish(im, w, h)


def _prop_404() -> Image.Image:
    """Floating pastel "404" sticker text with a soft offset shadow."""
    w, h, s = 330, 190, _SS
    im, d = _tile(w, h)
    f = font(150 * s)
    d.text((165 * s + 7 * s, 94 * s + 9 * s), "404", font=f,
           fill=(210, 200, 182), anchor="mm")
    d.text((165 * s, 94 * s), "404", font=f, fill=CORAL,
           stroke_width=4 * s, stroke_fill=(120, 104, 92), anchor="mm")
    return _finish(im, w, h)


_PROP_BUILDERS = {
    "window": _prop_window,
    "warning": _prop_warning,
    "robot": _prop_robot,
    "gear": _prop_gear,
    "wifi": _prop_wifi,
    "404": _prop_404,
}


class StickmanRenderer:
    def __init__(self, seed: int = 7):
        self.paper = _paper()
        self.seed = seed
        self.ground = 1320
        self.cx = W // 2
        self._props = {name: build() for name, build in _PROP_BUILDERS.items()}
        self._bases: dict[int, Image.Image] = {}

    # ------------------------------------------------------------ props
    def _bucket(self, progress: float) -> int:
        """Map progress 0..1 to one of the discrete prop layouts."""
        if progress != progress:  # NaN guard
            progress = 0.0
        p = max(0.0, min(1.0, float(progress)))
        return min(len(PROP_LAYOUT) - 1, int(p * len(PROP_LAYOUT)))

    def _base(self, bucket: int) -> Image.Image:
        """Cached paper + props layer for a prop bucket (never mutated)."""
        base = self._bases.get(bucket)
        if base is None:
            base = self.paper.copy()
            for name, x, y in PROP_LAYOUT[bucket]:
                tile = self._props[name]
                base.paste(tile, (x, y), tile)
            self._bases[bucket] = base
        return base

    # ------------------------------------------------------------ stickman
    def _stickman(self, d: ImageDraw.ImageDraw, pose: str, t: float):
        lw = 14
        hip_y = self.ground - 258
        bob = 5.0 * math.sin(t * 2.2)
        shift = 16.0 * math.sin(t * 0.9)
        hip = (self.cx + shift, hip_y + bob)

        lean = 3.0 * math.sin(t * 1.3)
        shoulder = _pt(hip, 180 + lean, 212)
        head = _pt(shoulder, 180 + lean, 96)
        r = 74
        gy = self.ground

        # soft ground shadow under the figure (legs + ground line sit on top)
        sx = hip[0]
        d.ellipse((sx - 132, gy - 14, sx + 132, gy + 32), fill=SHADOW)

        # legs: hip -> knee -> foot on ground (walk cycle when pose == "walk")
        if pose == "walk":
            sw = 30.0 * math.sin(t * 11.0)
            legs = ((-15 + sw, -6 + sw * 0.45), (15 - sw, 6 - sw * 0.45))
        else:
            legs = ((-13, -5), (13, 5))
        for side, (a1, a2) in zip((-1, 1), legs):
            knee = _pt(hip, a1, 132)
            foot = _pt(knee, a2, 132)
            d.line([hip, knee, foot], fill=INK, width=lw, joint="curve")
            d.ellipse((knee[0] - 7, knee[1] - 7, knee[0] + 7, knee[1] + 7), fill=INK)
            # foot
            d.line([foot, (foot[0] + side * 46, foot[1] + 4)], fill=INK, width=lw)

        # torso
        d.line([hip, shoulder], fill=INK, width=lw, joint="curve")
        d.ellipse((hip[0] - 8, hip[1] - 8, hip[0] + 8, hip[1] + 8), fill=INK)

        # arms
        (la, lf), (ra, rf) = POSES.get(pose, POSES["idle"])
        wob = 5.0 * math.sin(t * 7.0)
        hands: dict[int, tuple[float, float]] = {}
        forearms: dict[int, float] = {}
        for side, up, fore in ((-1, la, lf), (1, ra, rf)):
            elbow = _pt(shoulder, up, 108)
            hand = _pt(elbow, fore + wob * side, 98)
            d.line([shoulder, elbow, hand], fill=INK, width=lw, joint="curve")
            d.ellipse((elbow[0] - 7, elbow[1] - 7, elbow[0] + 7, elbow[1] + 7), fill=INK)
            d.ellipse((hand[0] - 11, hand[1] - 11, hand[0] + 11, hand[1] + 11), fill=INK)
            hands[side] = hand
            forearms[side] = fore + wob * side

        # action lines near the raised hand for "point" / "cheer"
        if pose in ("point", "cheer"):
            raised = (1,) if pose == "point" else (-1, 1)
            for side in raised:
                hx_p, hy_p = hands[side]
                pulse = 3.0 * math.sin(t * 9.0 + side)
                for k, off in enumerate((-26, 0, 26)):
                    a = math.radians(forearms[side] + off)
                    ux, uy = math.sin(a), math.cos(a)
                    r0 = 52.0 + pulse + (6.0 if off == 0 else 0.0)
                    r1 = r0 + 26.0 + 4.0 * math.sin(t * 11.0 + k * 1.7 + side)
                    d.line([(hx_p + ux * r0, hy_p + uy * r0),
                            (hx_p + ux * r1, hy_p + uy * r1)], fill=INK, width=9)

        # head
        hx, hy = head
        d.ellipse((hx - r, hy - r, hx + r, hy + r),
                  fill=PAPER, outline=INK, width=lw)

        # face: expression varies with pose
        if pose in ("cheer", "shrug"):
            # surprised: wide eyes, raised brows, open round mouth
            for ex in (-27, 27):
                d.ellipse((hx + ex - 14, hy - 26, hx + ex + 14, hy + 4),
                          fill=PAPER, outline=INK, width=5)
                d.ellipse((hx + ex - 5, hy - 17, hx + ex + 5, hy - 7), fill=INK)
            d.line([(hx - 50, hy - 36), (hx - 12, hy - 46)], fill=INK, width=8)
            d.line([(hx + 50, hy - 36), (hx + 12, hy - 46)], fill=INK, width=8)
            mrx, mry = (17, 20) if pose == "cheer" else (14, 17)
            d.ellipse((hx - mrx, hy + 34 - mry, hx + mrx, hy + 34 + mry), fill=INK)
        elif pose == "think":
            # thinking: eyes looking up, one raised brow, flat mouth
            for ex in (-27, 27):
                d.ellipse((hx + ex - 13, hy - 24, hx + ex + 13, hy + 2),
                          fill=PAPER, outline=INK, width=4)
                d.ellipse((hx + ex - 6, hy - 23, hx + ex + 6, hy - 11), fill=INK)
            d.line([(hx - 48, hy - 40), (hx - 10, hy - 46)], fill=INK, width=8)
            d.line([(hx + 46, hy - 28), (hx + 10, hy - 38)], fill=INK, width=8)
            d.line([(hx - 15, hy + 38), (hx + 15, hy + 38)], fill=INK, width=8)
        else:
            # determined / angry (default)
            for ex in (-27, 27):
                d.ellipse((hx + ex - 7, hy - 12, hx + ex + 7, hy + 2), fill=INK)
            # determined eyebrows
            d.line([(hx - 48, hy - 34), (hx - 8, hy - 24)], fill=INK, width=9)
            d.line([(hx + 48, hy - 34), (hx + 8, hy - 24)], fill=INK, width=9)
            # mouth: small talk oscillation
            mw = 18 + 6 * math.sin(t * 11)
            d.line([(hx - mw, hy + 36), (hx + mw, hy + 36)], fill=INK, width=8)

        # ground + hatch marks
        d.line([(0, gy), (W, gy)], fill=INK, width=10)
        for i in range(-2, 26):
            x = i * 48 + 14
            d.line([(x, gy + 22), (x + 26, gy + 58)], fill=MUTED, width=5)

    # ------------------------------------------------------------ text blocks
    def _wrap(self, d, text, fnt, max_w):
        words, lines, cur = text.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if d.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def _header(self, d, title, counter, progress):
        y = 96
        if title:
            f = font(58)
            for line in self._wrap(d, title.upper(), f, 900)[:2]:
                w = d.textlength(line, font=f)
                d.text(((W - w) / 2, y), line, font=f, fill=INK)
                y += 68
        if counter:
            f = font(46)
            txt = progress_counter(counter, progress).upper()
            tw = d.textlength(txt, font=f)
            padx, pady = 46, 20
            w, h = tw + padx * 2, 84
            x = (W - w) / 2
            y += 20
            d.rounded_rectangle((x, y, x + w, y + h), radius=42, fill=INK)
            d.text((x + padx, y + (h - 46) / 2 - 4), txt, font=f, fill=YELLOW)
            y += h + 30
            # progress track
            x0, x1, bh = 150, W - 150, 14
            d.rounded_rectangle((x0, y, x1, y + bh), radius=7, fill=MUTED)
            fill_w = max(bh, (x1 - x0) * max(0.0, min(progress, 1.0)))
            d.rounded_rectangle((x0, y, x0 + fill_w, y + bh), radius=7, fill=INK)

    # ------------------------------------------------------------ frame
    def frame(self, t: float, pose: str, duration: float,
              title: str = "", counter: str = "", progress: float | None = None) -> Image.Image:
        # walk in from the left during the first 0.9s
        if t < 0.9:
            k = t / 0.9
            k = 1 - (1 - k) ** 2
            self.cx = int(-140 + (W // 2 + 140) * k)
            pose = "walk"
        else:
            self.cx = W // 2
        if progress is None:
            progress = t / max(duration, 0.01)
        img = self._base(self._bucket(progress)).copy()
        d = ImageDraw.Draw(img)
        self._header(d, title, counter, progress)
        self._stickman(d, pose, t)
        return img
