#!/usr/bin/env python3
"""NEON -- synthwave night / retrowave theme renderer.

1980s sunset: gradient dusk sky, striped neon sun on the horizon, perspective
neon grid floor, glowing cut-corner photo frame (chromatic split + scanlines),
neon-outline stickman and a neon-tube title sign.

Only stdlib + Pillow. Everything expensive (sky/sun/stars/mountains/grid base,
frame glow, tinted photos, title tile) is cached per palette + scene.
"""
from __future__ import annotations

import colorsys
import math
import random
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

try:  # imported as ``themes.neon`` by the pipeline
    from . import (W, H, ACCENT_HEX, CYCLE, POSES, accent, font, hex_rgb, mix,
                   photo_tinted, progress_counter, wrap_lines)
except ImportError:  # pragma: no cover - direct import
    from themes import (W, H, ACCENT_HEX, CYCLE, POSES, accent, font, hex_rgb, mix,
                        photo_tinted, progress_counter, wrap_lines)

NAME = "neon"


def _accent(meta: dict, default: str = "magenta"):
    """Local resolver: ``themes.hex_rgb`` chokes on the uppercase ACCENT_HEX
    values (named palette lookup returns '#FF4FD8' after lowercasing), so
    resolve the table here and hand hex_rgb an already-lowercase string."""
    for k in ("palette", "accent", "color"):
        v = str((meta or {}).get(k, "") or "").strip()
        if not v:
            continue
        key = v.lower()
        if key in ACCENT_HEX:
            return hex_rgb(ACCENT_HEX[key].lower())
        if re.fullmatch(r"#?[0-9a-fA-F]{6}", v):
            return hex_rgb(v.lower())
    return hex_rgb(ACCENT_HEX.get(default, "#FF4FD8").lower())


INK = (9, 6, 20)          # deep purple body fill
DEEP = (6, 3, 14)         # darkest sky/floor
WHITE = (255, 255, 255)

# per-scene composition: horizon, sun (cx, cy, r), photo box, stickman x
SCENES = {
    "1": {"horizon": 985, "sun": (186, 906, 238), "photo": (330, 438, 990, 812), "stick": 548},
    "2": {"horizon": 985, "sun": (894, 906, 238), "photo": (90, 438, 750, 812), "stick": 540},
    "3": {"horizon": 862, "sun": (540, 782, 256), "photo": (40, 930, 700, 1200), "stick": 846},
}

_PROBE = ImageDraw.Draw(Image.new("RGB", (4, 4)))


# --------------------------------------------------------------------- colour
def _hsv(h: float, s: float, v: float):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0.0, min(1.0, s)), max(0.0, min(1.0, v)))
    return (int(r * 255), int(g * 255), int(b * 255))


def partner_colour(acc):
    """Classic retrowave partner hue for an accent (two-tone neon look)."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255.0 for c in acc))
    if h >= 0.80 or h <= 0.03:      # magenta / red      -> cyan
        ph = 0.52
    elif h < 0.16:                  # orange / amber     -> teal-cyan
        ph = 0.47
    elif h < 0.28:                  # yellow / lime      -> violet-pink
        ph = 0.78
    elif h < 0.45:                  # green              -> magenta
        ph = 0.87
    elif h < 0.62:                  # cyan / teal        -> magenta
        ph = 0.88
    elif h < 0.78:                  # blue               -> warm gold
        ph = 0.07
    else:                           # violet / purple    -> gold
        ph = 0.09
    return _hsv(ph, 0.88, 1.0)


def _pt(p, ang_deg, length):
    """Angle 0 = straight down, positive rotates toward +x."""
    a = math.radians(ang_deg)
    return (p[0] + length * math.sin(a), p[1] + length * math.cos(a))


def _cut_poly(x, y, w, h, cut):
    return [(x + cut, y), (x + w - cut, y), (x + w, y + cut), (x + w, y + h - cut),
            (x + w - cut, y + h), (x + cut, y + h), (x, y + h - cut), (x, y + cut)]


def _cut_mask(w, h, cut):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon(_cut_poly(0, 0, w, h, cut), fill=255)
    return m


# ------------------------------------------------------------------ base build
def _vgrad(w, h, stops):
    """Tiny vertical gradient (1px column upscaled) from [(k, rgb), ...]."""
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        k = y / max(1, h - 1)
        c = stops[-1][1]
        for i in range(len(stops) - 1):
            k0, c0 = stops[i]
            k1, c1 = stops[i + 1]
            if k0 <= k <= k1:
                c = mix(c0, c1, (k - k0) / max(1e-6, k1 - k0))
                break
            if k < k0:
                c = c0
                break
        px[0, y] = c
    return col.resize((w, h), Image.Resampling.BILINEAR)


def _build_base(acc, partner, scene):
    geo = SCENES[scene]
    horizon = geo["horizon"]
    sun_x, sun_y, sun_r = geo["sun"]

    top = mix((7, 4, 20), acc, 0.06)
    mid = mix((26, 8, 50), mix(acc, partner, 0.5), 0.28)
    low = mix(mix(acc, (255, 158, 122), 0.34), (22, 6, 36), 0.22)

    img = Image.new("RGB", (W, H), DEEP)
    img.paste(_vgrad(W, horizon, [(0.0, top), (0.60, mid), (1.0, low)]), (0, 0))

    # ---- sun halo (quarter res blur, cheap)
    gw, gh = W // 4, horizon // 4
    halo = Image.new("RGB", (gw, gh), (0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse((sun_x // 4 - 86, sun_y // 4 - 86, sun_x // 4 + 86, sun_y // 4 + 86),
               fill=mix(acc, WHITE, 0.15))
    halo = halo.filter(ImageFilter.GaussianBlur(30)).resize((W, horizon), Image.Resampling.BILINEAR)
    img.paste(ImageChops.add(img.crop((0, 0, W, horizon)),
                             halo.point(lambda v: int(v * 0.55))), (0, 0))

    # ---- stars
    rnd = random.Random(1013)
    d = ImageDraw.Draw(img)
    for _ in range(90):
        x = rnd.randint(8, W - 8)
        y = rnd.randint(20, max(40, horizon - 150))
        b = rnd.uniform(0.18, 0.85)
        c = mix((40, 30, 72), WHITE, b)
        r = 1 if b < 0.6 else 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    # ---- striped sun
    dia = sun_r * 2
    sun = _vgrad(dia, dia, [(0.0, mix(acc, WHITE, 0.10)),
                            (0.55, mix(acc, (255, 150, 120), 0.30)),
                            (1.0, mix((255, 214, 140), acc, 0.35))])
    mask = Image.new("L", (dia, dia), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((0, 0, dia - 1, dia - 1), fill=255)
    y = int(dia * 0.34)
    gap = 6
    step = 9
    while y < dia:
        md.rectangle((0, y, dia, y + gap), fill=0)
        y += gap + step
        gap = int(gap * 1.26) + 1
        step = int(step * 1.14) + 1
    img.paste(sun, (sun_x - sun_r, sun_y - sun_r), mask)

    # ---- floor
    fh = H - horizon
    ftop = mix((12, 6, 26), mix(acc, partner, 0.35), 0.30)
    img.paste(_vgrad(W, fh, [(0.0, ftop), (0.45, (16, 9, 30)), (1.0, (7, 4, 15))]),
              (0, horizon))

    # sun reflection streak on the floor
    refl = Image.new("RGBA", (W, fh), (0, 0, 0, 0))
    rd = ImageDraw.Draw(refl)
    rd.ellipse((sun_x - 150, horizon - 40, sun_x + 150, horizon + 230),
               fill=mix(acc, (255, 170, 140), 0.4) + (64,))
    refl = refl.filter(ImageFilter.GaussianBlur(26))
    img.paste(refl, (0, horizon), refl.getchannel("A"))

    # ---- vertical grid lines (static)
    vp_x = W // 2
    dim_c = mix((30, 18, 46), acc, 0.34)
    hot_c = mix((40, 24, 60), acc, 0.62)
    for i in range(-8, 9):
        xb = vp_x + i * 132
        y1 = horizon + 8
        x1 = vp_x + (xb - vp_x) * (8.0 / fh)
        ym = horizon + int(fh * 0.34)
        xm = vp_x + (xb - vp_x) * 0.34
        d.line([(x1, y1), (xm, ym)], fill=dim_c, width=2)
        d.line([(xm, ym), (xb, H + 4)], fill=hot_c, width=2)

    # ---- mountains silhouettes on the horizon
    ridge_col = mix((5, 3, 12), partner, 0.10)
    rim_col = mix(acc, (0, 0, 0), 0.45)
    for seed, hmax, off in ((77, 108, 0), (31, 64, 90)):
        rr = random.Random(seed)
        pts = [(-30, horizon + 6)]
        x = -30 + off
        while x < W + 40:
            x += rr.randint(78, 168)
            pts.append((min(W + 30, x), horizon - rr.randint(18, hmax)))
        pts.append((W + 30, horizon + 6))
        d.polygon(pts, fill=ridge_col)
        d.line(pts, fill=rim_col, width=2, joint="curve")

    # ---- horizon glow
    band = Image.new("RGBA", (W, 90), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rectangle((0, 40, W, 52), fill=mix(acc, WHITE, 0.30) + (150,))
    band = band.filter(ImageFilter.GaussianBlur(15))
    img.paste(band, (0, horizon - 45), band.getchannel("A"))
    d.line([(0, horizon), (W, horizon)], fill=mix(acc, WHITE, 0.55), width=2)

    # ---- caption scrim (keeps burned-in captions readable)
    col = Image.new("L", (1, 560))
    for y in range(560):
        if y < 70:
            a = int(96 * (y / 70.0))
        elif y < 400:
            a = 96
        else:
            a = max(18, int(96 * (1 - (y - 400) / 160.0)))
        col.putpixel((0, y), a)
    img.paste((0, 0, 0), (0, 1258), col.resize((W, 560)))

    # ---- vignette + scanlines (baked once)
    vig = Image.radial_gradient("L").resize((W, H)).point(lambda v: max(0, int((v - 132) * 0.55)))
    img = ImageChops.subtract(img, Image.merge("RGB", (vig, vig, vig)))
    sc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sc)
    for y in range(0, H, 4):
        sd.line((0, y, W, y), fill=(0, 0, 0, 30))
    img = Image.alpha_composite(img.convert("RGBA"), sc).convert("RGB")

    # film grain to kill 8-bit banding in the dark gradient
    n = Image.effect_noise((W, H), 9).convert("L").point(lambda v: v // 12)
    img = ImageChops.add(img, Image.merge("RGB", (n, n, n)))
    return img


# ----------------------------------------------------------------------- photo
def _rgb_split(im, dx=3):
    r, g, b = im.split()
    return Image.merge("RGB", (ImageChops.offset(r, dx, 0), g, ImageChops.offset(b, -dx, 0)))


def _scan_over(im, alpha=46):
    w, h = im.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(0, h, 4):
        d.line((0, y, w, y), fill=(0, 0, 0, alpha))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")


def _synth_photo(w, h, acc, partner, idx):
    """Generated synthwave panel used when no stock photos exist."""
    im = _vgrad(w, h, [(0.0, mix((16, 8, 34), acc, 0.12)),
                       (0.62, mix(acc, partner, 0.45)),
                       (1.0, mix(acc, (255, 170, 130), 0.35))])
    d = ImageDraw.Draw(im)
    cx, cy, r = int(w * 0.5), int(h * 0.62), int(min(w, h) * 0.30)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=mix((255, 220, 150), acc, 0.3))
    for i in range(4):
        yy = cy + int(r * (0.1 + i * 0.22))
        d.rectangle((cx - r, yy, cx + r, yy + 3 + i * 2), fill=mix(acc, (20, 6, 30), 0.35))
    d.rectangle((0, cy + r, w, h), fill=mix((14, 7, 28), acc, 0.08))
    for i in range(-4, 6):
        d.line([(cx, cy + r), (cx + i * (w // 6), h)], fill=mix((20, 12, 34), acc, 0.5), width=2)
    for i in range(1, 5):
        yy = cy + r + int((h - cy - r) * (i / 5.0) ** 2.0)
        d.line((0, yy, w, yy), fill=mix((20, 12, 34), acc, 0.45), width=2)
    f = font(max(22, int(h * 0.10)), "mono")
    txt = "NO SIGNAL"
    tw = _PROBE.textlength(txt, font=f)
    d.text(((w - tw) / 2, h * 0.12), txt, font=f, fill=(255, 255, 255))
    return im


# ----------------------------------------------------------------------- title
def _title_tile(title, acc, max_w=936, max_h=268):
    """Neon tube sign: blurred glow behind a white-hot accent core."""
    txt = " ".join((title or "").upper().split())
    if not txt:
        return None
    fnt, lines, size = None, [], 0
    for size in range(102, 44, -4):
        f = font(size, "display")
        ls = wrap_lines(_PROBE, txt, f, max_w)
        if len(ls) <= 3 and len(ls) * int(size * 1.10) <= max_h:
            fnt, lines = f, ls
            break
    if fnt is None:
        size = 52
        fnt = font(size, "display")
        lines = wrap_lines(_PROBE, txt, fnt, max_w)[:3]
    lh = int(size * 1.10)
    th = lh * len(lines)
    tile_h = th + 26

    glow = Image.new("RGBA", (W, tile_h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    y = 0
    for line in lines:
        lw = _PROBE.textlength(line, font=fnt)
        gd.text(((W - lw) / 2, y), line, font=fnt, fill=acc + (255,),
                stroke_width=10, stroke_fill=acc + (255,))
        y += lh
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    glow.putalpha(glow.getchannel("A").point(lambda v: min(255, int(v * 1.9))))

    crisp = Image.new("RGBA", (W, tile_h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(crisp)
    y = 0
    for line in lines:
        lw = _PROBE.textlength(line, font=fnt)
        cd.text(((W - lw) / 2, y), line, font=fnt,
                fill=mix(acc, WHITE, 0.88) + (255,), stroke_width=3, stroke_fill=acc + (255,))
        y += lh
    # neon tube underline
    uy = th + 14
    cd.line((176, uy, W - 176, uy), fill=acc + (255,), width=6)
    cd.line((176, uy, W - 176, uy), fill=mix(acc, WHITE, 0.72) + (255,), width=2)
    return Image.alpha_composite(glow, crisp)


def _pill_tile(text, acc, partner):
    fnt = font(34, "mono")
    tw = int(_PROBE.textlength(text, font=fnt))
    w, h, pad = tw + 62, 62, 26
    glow = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((pad, pad, pad + w, pad + h), radius=h // 2,
                         outline=partner + (255,), width=4)
    glow = glow.filter(ImageFilter.GaussianBlur(8))
    tile = Image.new("RGBA", glow.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=h // 2,
                        fill=(12, 7, 26, 200), outline=partner + (255,), width=2)
    d.text((pad + 31, pad + h // 2 - 1), text, font=fnt,
           fill=mix(acc, WHITE, 0.35) + (255,), anchor="lm")
    return Image.alpha_composite(glow, tile)


# -------------------------------------------------------------------- stickman
def _figure_geo(cx, ground, pose, t):
    bob = 4.0 * math.sin(t * 2.1)
    shift = 13.0 * math.sin(t * 0.85)
    hip = (cx + shift, ground - 206 + bob)
    lean = 3.5 * math.sin(t * 1.25)
    shoulder = _pt(hip, 180 + lean, 156)
    head = _pt(shoulder, 180 + lean, 62)
    r = 54.0
    segs, joints, hands = [], [], []

    if pose == "walk":
        sw = 26.0 * math.sin(t * 10.0)
        legs = ((-14 + sw, -8 + sw * 0.4), (14 - sw, 8 - sw * 0.4))
    else:
        legs = ((-15, -6), (15, 7))
    for side, (a1, a2) in zip((-1, 1), legs):
        knee = _pt(hip, a1, 101)
        foot = _pt(knee, a2, 101)
        segs.append([hip, knee, foot])
        joints.append((knee, 7.0))
        segs.append([foot, (foot[0] + side * 42, foot[1] + 2)])
    segs.append([hip, shoulder])
    joints.append((hip, 8.0))

    (la, lf), (ra, rf) = POSES.get(pose, POSES["idle"])
    wob = 5.0 * math.sin(t * 7.0)
    forearms = []
    for side, up, fore in ((-1, la, lf), (1, ra, rf)):
        elbow = _pt(shoulder, up, 92)
        hand = _pt(elbow, fore + wob * side, 86)
        segs.append([shoulder, elbow, hand])
        joints.append((elbow, 7.0))
        hands.append(hand)
        forearms.append(fore + wob * side)

    sparks = []
    if pose in ("point", "cheer"):
        idxs = (1,) if pose == "point" else (-1, 1)
        for side in idxs:
            hx, hy = hands[side]
            a = math.radians(forearms[side])
            ux, uy = math.sin(a), math.cos(a)
            for k, off in enumerate((-24, 0, 24)):
                aa = math.radians(forearms[side] + off)
                r0 = 50.0 + 4.0 * math.sin(t * 9.0 + k)
                r1 = r0 + 22.0
                sparks.append([(hx + math.sin(aa) * r0, hy + math.cos(aa) * r0),
                               (hx + math.sin(aa) * r1, hy + math.cos(aa) * r1)])

    xs = [p[0] for s in segs for p in s] + [head[0] - r, head[0] + r]
    ys = [p[1] for s in segs for p in s] + [head[1] - r, head[1] + r]
    pad = 58
    return {"segs": segs, "joints": joints, "head": head, "r": r, "sparks": sparks,
            "pose": pose, "t": t,
            "box": (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)}


def _draw_stickman(frame, geo, acc):
    """Neon wireframe: dark tube + accent stroke + white-hot core, with a
    stacked translucent halo (no Gaussian blur -- blur on this box costs
    ~13 ms, stacked strokes cost < 1 ms and look the same at video size)."""
    x0, y0, x1, y1 = (int(v) for v in geo["box"])
    bw, bh = x1 - x0, y1 - y0
    if bw < 8 or bh < 8:
        return
    hx, hy = geo["head"]
    r = geo["r"]
    core = mix(acc, WHITE, 0.82)
    ink = mix(acc, (2, 1, 8), 0.88)

    segs = [[(p[0] - x0, p[1] - y0) for p in s] for s in geo["segs"]]
    hb = (hx - r - x0, hy - r - y0, hx + r - x0, hy + r - y0)

    # halo layer
    glow = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for wd, al in ((40, 44), (26, 86)):
        c = acc + (al,)
        for s in segs:
            gd.line(s, fill=c, width=wd, joint="curve")
        gd.ellipse(hb, outline=c, width=wd // 2 + 5)
    frame.paste(glow, (x0, y0), glow.getchannel("A"))

    # body layer
    main = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    md = ImageDraw.Draw(main)
    inkc, accc, corec = ink + (255,), acc + (255,), core + (255,)
    for s in segs:
        md.line(s, fill=inkc, width=19, joint="curve")
    for (jx, jy), jr in geo["joints"]:
        md.ellipse((jx - jr - x0, jy - jr - y0, jx + jr - x0, jy + jr - y0), fill=inkc)
    md.ellipse(hb, fill=inkc)
    for s in segs:
        md.line(s, fill=accc, width=9, joint="curve")
    for (jx, jy), jr in geo["joints"]:
        md.ellipse((jx - jr - x0, jy - jr - y0, jx + jr - x0, jy + jr - y0), fill=accc)
    md.ellipse(hb, outline=accc, width=7)
    for s in segs:
        md.line(s, fill=corec, width=3, joint="curve")
    md.ellipse(hb, outline=corec, width=2)
    for s in geo["sparks"]:
        md.line([(p[0] - x0, p[1] - y0) for p in s], fill=corec, width=4)

    # face (bright wireframe features)
    def E(cx_, cy_, rr, fill):
        md.ellipse((cx_ - rr - x0, cy_ - rr - y0, cx_ + rr - x0, cy_ + rr - y0),
                   fill=fill + (255,))

    def L(p0, p1, w=7, col=None):
        md.line([(p0[0] - x0, p0[1] - y0), (p1[0] - x0, p1[1] - y0)],
                fill=(col or core) + (255,), width=w)

    pose = geo.get("pose", "")
    if pose in ("cheer", "shrug"):
        for ex in (-27, 27):
            E(hx + ex, hy - 8, 11, core)
            E(hx + ex, hy - 10, 5, ink)
        L((hx - 48, hy - 36), (hx - 12, hy - 45), 6)
        L((hx + 48, hy - 36), (hx + 12, hy - 45), 6)
        md.ellipse((hx - 16 - x0, hy + 22 - y0, hx + 16 - x0, hy + 52 - y0),
                   outline=core + (255,), width=5)
    elif pose == "think":
        for ex in (-27, 27):
            E(hx + ex, hy - 6, 10, core)
            E(hx + ex, hy - 14, 5, ink)
        L((hx - 48, hy - 40), (hx - 12, hy - 46), 6)
        L((hx + 46, hy - 26), (hx + 12, hy - 36), 6)
        L((hx - 14, hy + 34), (hx + 14, hy + 34), 6)
    else:
        for ex in (-27, 27):
            E(hx + ex, hy - 6, 7, core)
        L((hx - 48, hy - 32), (hx - 10, hy - 23), 7)
        L((hx + 48, hy - 32), (hx + 10, hy - 23), 7)
        mw = 16 + 6 * math.sin(geo["t"] * 11.0)
        L((hx - mw, hy + 32), (hx + mw, hy + 32), 7)

    frame.paste(main, (x0, y0), main.getchannel("A"))


# --------------------------------------------------------------------- renderer
class Renderer:
    def __init__(self, meta: dict, root: Path):
        self.meta = dict(meta or {})
        self.root = Path(root)
        self.acc = _accent(self.meta, "magenta")
        self.partner = partner_colour(self.acc)
        sc = str(self.meta.get("scene", "1")).strip()
        self.scene = sc if sc in SCENES else "1"
        self.geo = SCENES[self.scene]
        self._base = None
        self._titles = {}
        self._pills = {}
        self._photos = {}
        self._mask = self._glow = self._border = None
        rnd = random.Random(4242)
        hor = self.geo["horizon"]
        self._stars = [(rnd.randint(20, W - 20), rnd.randint(30, max(60, hor - 160)),
                        rnd.uniform(0, 6.28), rnd.choice((1, 1, 2))) for _ in range(14)]
        self._parts = [(rnd.uniform(20, W - 20), rnd.uniform(240, max(300, hor - 80)),
                        rnd.uniform(5, 12), rnd.uniform(7, 20), rnd.uniform(0, 6.28),
                        rnd.choice((0, 1))) for _ in range(9)]

    # -------------------------------------------------------------- cached bits
    def base(self):
        if self._base is None:
            self._base = _build_base(self.acc, self.partner, self.scene)
        return self._base

    def _frame_layers(self):
        if self._mask is not None:
            return
        x0, y0, x1, y1 = self.geo["photo"]
        w, h = x1 - x0, y1 - y0
        cut = 34
        pad = 48
        self._mask = _cut_mask(w, h, cut)
        poly = _cut_poly(pad, pad, w, h, cut)

        halo = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        hd.line(poly + [poly[0]], fill=self.partner + (255,), width=6, joint="curve")
        halo = halo.filter(ImageFilter.GaussianBlur(26))
        glow = Image.new("RGBA", halo.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.line(poly + [poly[0]], fill=self.acc + (255,), width=12, joint="curve")
        glow = glow.filter(ImageFilter.GaussianBlur(15))
        self._glow = Image.alpha_composite(halo, glow)

        b = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        p = _cut_poly(0, 0, w, h, cut)
        bd.line(p + [p[0]], fill=self.acc + (255,), width=7, joint="curve")
        bd.line(p + [p[0]], fill=mix(self.acc, WHITE, 0.8) + (255,), width=2, joint="curve")
        p2 = _cut_poly(10, 10, w - 20, h - 20, cut - 7)
        bd.line(p2 + [p2[0]], fill=self.partner + (170,), width=1, joint="curve")
        self._border = b

    def _photo(self, idx: int):
        im = self._photos.get(idx)
        if im is None:
            x0, y0, x1, y1 = self.geo["photo"]
            w, h = x1 - x0, y1 - y0
            im = photo_tinted(self.meta, self.root, idx, w, h, rgb=self.acc, amount=0.34)
            if im is None:
                im = _synth_photo(w, h, self.acc, self.partner, idx)
            im = _scan_over(_rgb_split(im))
            self._photos[idx] = im
        return im

    def _title(self, title):
        t = self._titles.get(title)
        if t is None:
            t = _title_tile(title, self.acc)
            self._titles[title] = t
        return t

    def _pill(self, text):
        p = self._pills.get(text)
        if p is None:
            p = _pill_tile(text, self.acc, self.partner)
            self._pills[text] = p
        return p

    # ------------------------------------------------------------- moving parts
    def _grid(self, d, t):
        hor = self.geo["horizon"]
        fh = H - hor
        phase = (t * 0.55) % 1.0
        n = 16
        for i in range(n):
            u = (i + phase) / n
            if u < 0.04:
                continue
            y = hor + int(fh * (u ** 2.35))
            if y > H - 2:
                continue
            f = 0.34 + 0.52 * u
            if y > 1256:
                f *= 0.42
            d.line((0, y, W, y), fill=mix((22, 13, 38), self.acc, min(1.0, f * 0.42)),
                   width=3 + int(3 * u))
            d.line((0, y, W, y), fill=mix((22, 13, 38), self.acc, min(1.0, f)),
                   width=1 + int(2 * u))

    def _specks(self, d, t):
        for x, y, ph, sz in self._stars:
            b = 0.5 + 0.5 * math.sin(t * 2.4 + ph)
            if b < 0.45:
                continue
            c = mix((50, 38, 88), WHITE, 0.35 + 0.6 * b)
            d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=c)
        hor = self.geo["horizon"]
        span = max(160, hor - 200)
        for x, y0, sz, spd, ph, ci in self._parts:
            y = 200 + (y0 - 200 - t * spd) % span
            x += 14 * math.sin(t * 0.6 + ph)
            c = mix(self.acc if ci == 0 else self.partner, WHITE, 0.25)
            d.polygon([(x, y - sz), (x + sz * 0.8, y + sz * 0.7), (x - sz * 0.8, y + sz * 0.7)],
                      fill=c)

    def _bar(self, d, p):
        y, x0, x1, hh = 1250, 156, 924, 12
        p = max(0.0, min(1.0, p))
        d.rounded_rectangle((x0, y, x1, y + hh), radius=hh // 2,
                            fill=(15, 8, 28), outline=mix(self.partner, (0, 0, 0), 0.45), width=1)
        fw = max(hh, int((x1 - x0) * p))
        d.rounded_rectangle((x0 - 5, y - 6, x0 + fw + 5, y + hh + 6), radius=(hh + 12) // 2,
                            fill=mix(self.acc, (0, 0, 0), 0.62))
        d.rounded_rectangle((x0, y, x0 + fw, y + hh), radius=hh // 2, fill=self.acc)
        if fw > 18:
            d.line((x0 + 7, y + hh // 2, x0 + fw - 7, y + hh // 2),
                   fill=mix(self.acc, WHITE, 0.8), width=3)
        tx = x0 + fw
        d.ellipse((tx - 12, y + hh // 2 - 12, tx + 12, y + hh // 2 + 12),
                  fill=mix(self.acc, (0, 0, 0), 0.45))
        d.ellipse((tx - 6, y + hh // 2 - 6, tx + 6, y + hh // 2 + 6), fill=WHITE)

    def _photo_block(self, img, idx, p):
        self._frame_layers()
        x0, y0, x1, y1 = self.geo["photo"]
        w, h = x1 - x0, y1 - y0
        img.paste(self._glow, (x0 - 48, y0 - 48), self._glow.getchannel("A"))

        photo = self._photo(idx)
        k = -1.0
        for th in (0.35, 0.70):
            if 0.0 <= p - th < 0.024:
                k = (p - th) / 0.024
                break
        if k >= 0.0 and idx > 0:
            old = self._photo(idx - 1)
            img.paste(old, (x0, y0), self._mask)
            xs = int(w * (0.12 + 0.88 * k))
            if xs > 0:
                img.paste(photo.crop((0, 0, xs, h)), (x0, y0), self._mask.crop((0, 0, xs, h)))
            bx = x0 + xs
            d = ImageDraw.Draw(img)
            d.line((bx, y0 + 4, bx, y1 - 4), fill=mix(self.acc, (0, 0, 0), 0.4), width=14)
            d.line((bx, y0 + 4, bx, y1 - 4), fill=self.acc, width=7)
            d.line((bx, y0 + 4, bx, y1 - 4), fill=mix(self.acc, WHITE, 0.85), width=2)
        else:
            img.paste(photo, (x0, y0), self._mask)
        img.paste(self._border, (x0, y0), self._border.getchannel("A"))

    # -------------------------------------------------------------------- frame
    def frame(self, t: float, pose: str, duration: float, title: str = "",
              counter: str = "", progress: float | None = None) -> Image.Image:
        if progress is None:
            progress = t / max(float(duration or 1.0), 0.01)
        p = max(0.0, min(1.0, float(progress)))
        img = self.base().copy()
        d = ImageDraw.Draw(img)

        self._grid(d, t)
        self._specks(d, t)

        idx = 0 if p < 0.35 else (1 if p < 0.7 else 2)
        self._photo_block(img, idx, p)

        # walk-in from the left during the first 0.9 s
        gx = self.geo["stick"]
        if t < 0.9:
            k = t / 0.9
            k = 1 - (1 - k) ** 2
            gx = -240 + (self.geo["stick"] + 240) * k
            pose = "walk"
        ground = 1306

        # neon reflection on the grid under the feet
        ref = Image.new("RGBA", (300, 74), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ref)
        rd.ellipse((16, 22, 284, 66), fill=self.acc + (70,))
        rd.ellipse((72, 34, 228, 58), fill=mix(self.acc, WHITE, 0.4) + (60,))
        ref = ref.filter(ImageFilter.GaussianBlur(9))
        img.paste(ref, (int(gx) - 150, ground - 22), ref.getchannel("A"))

        geo = _figure_geo(gx, ground, pose, t)
        _draw_stickman(img, geo, self.acc)

        # header: counter pill + neon title sign
        d = ImageDraw.Draw(img)
        txt_title = title or self.meta.get("title", "")
        txt_counter = progress_counter(counter or self.meta.get("counter", ""), p)
        if txt_counter:
            pill = self._pill(txt_counter.upper())
            img.paste(pill, ((W - pill.width) // 2, 72), pill.getchannel("A"))
        tile = self._title(txt_title)
        if tile is not None:
            dim = (math.sin(t * 17.0) > 0.945) or (math.sin(t * 5.3 + 2.0) > 0.986)
            if dim:
                tile = tile.copy()
                tile.putalpha(tile.getchannel("A").point(lambda v: int(v * 0.55)))
            img.paste(tile, (0, 160), tile.getchannel("A"))
            d = ImageDraw.Draw(img)

        self._bar(d, p)
        return img


def build(meta: dict, root: Path) -> Renderer:
    return Renderer(meta, root)
