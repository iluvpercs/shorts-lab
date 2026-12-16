#!/usr/bin/env python3
"""Stickman / whiteboard-frame renderer.

Draws a paper-textured 1080x1920 frame with a hand-drawn stickman, bold title,
optional counter pill and progress bar. No assets, no AI image service, no browser.
"""
import math
import os
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

W, H = 1080, 1920
PAPER = (243, 238, 226)
INK = (28, 24, 20)
MUTED = (214, 207, 192)
YELLOW = (255, 196, 46)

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


def _paper() -> Image.Image:
    base = Image.new("RGB", (W, H), PAPER)
    grain = Image.effect_noise((W, H), 16).convert("L").point(lambda v: v // 9)
    grain_rgb = Image.merge("RGB", (grain, grain, grain))
    return ImageChops.add(base, grain_rgb)


class StickmanRenderer:
    def __init__(self, seed: int = 7):
        self.paper = _paper()
        self.seed = seed
        self.ground = 1320
        self.cx = W // 2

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
        for side, up, fore in ((-1, la, lf), (1, ra, rf)):
            elbow = _pt(shoulder, up, 108)
            hand = _pt(elbow, fore + wob * side, 98)
            d.line([shoulder, elbow, hand], fill=INK, width=lw, joint="curve")
            d.ellipse((elbow[0] - 7, elbow[1] - 7, elbow[0] + 7, elbow[1] + 7), fill=INK)
            d.ellipse((hand[0] - 11, hand[1] - 11, hand[0] + 11, hand[1] + 11), fill=INK)

        # head
        d.ellipse((head[0] - r, head[1] - r, head[0] + r, head[1] + r),
                  fill=PAPER, outline=INK, width=lw)
        # eyes
        for ex in (-27, 27):
            d.ellipse((head[0] + ex - 7, head[1] - 12, head[0] + ex + 7, head[1] + 2), fill=INK)
        # determined eyebrows
        d.line([(head[0] - 48, head[1] - 34), (head[0] - 8, head[1] - 24)], fill=INK, width=9)
        d.line([(head[0] + 48, head[1] - 34), (head[0] + 8, head[1] - 24)], fill=INK, width=9)
        # mouth: small talk oscillation
        mw = 18 + 6 * math.sin(t * 11)
        d.line([(head[0] - mw, head[1] + 36), (head[0] + mw, head[1] + 36)], fill=INK, width=8)

        # ground + hatch marks
        gy = self.ground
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
            txt = counter.upper()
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
        img = self.paper.copy()
        d = ImageDraw.Draw(img)
        # walk in from the left during the first 0.9s
        if t < 0.9:
            k = t / 0.9
            k = 1 - (1 - k) ** 2
            self.cx = int(-140 + (W // 2 + 140) * k)
            pose = "walk"
        else:
            self.cx = W // 2
        self._header(d, title, counter, progress if progress is not None else t / max(duration, 0.01))
        self._stickman(d, pose, t)
        return img
