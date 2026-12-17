#!/usr/bin/env python3
"""Channel brand kit for Geeky Dork Tech — profile picture + banner.

Matches the stickman/whiteboard video look: warm paper texture, thick ink
stickman, bold title lettering, yellow accent, pastel tech props.

Outputs (assets/brand/):
  profile.png   1024x1024 PNG  (YouTube needs >=98x98 PNG/GIF, <=4 MB)
  banner.png    2560x1440 PNG  (YouTube needs >=2048x1152, <=6 MB)
  banner_preview.jpg, profile_preview.jpg  (small previews for chat)

Banner keeps every important element inside YouTube's centre safe area
(1546x423 on 2560x1440) so nothing gets cut off on phones/TVs.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from stickman import (  # noqa: E402
    CARD_FILL, CORAL, GOLD, INK, LEAF, LILAC, MINT, MUTED, PAPER,
    PROP_INK, RED_SOFT, SHADOW, SKY, SKY_DARK, SUN, TEXT_LINE, font,
)

OUT = ROOT / "assets" / "brand"
NAME = "Geeky Dork Tech"
TAGLINE = "PC & AI QUICK WINS"


# ---------------------------------------------------------------- helpers
def paper(w: int, h: int) -> Image.Image:
    """Same warm paper texture as the videos, scaled to any canvas."""
    base = Image.new("RGB", (w, h), PAPER)
    grain = Image.effect_noise((w, h), 16).convert("L").point(lambda v: v // 9)
    return ImageChops.add(base, Image.merge("RGB", (grain, grain, grain)))


def pt(p, ang_deg, length):
    a = math.radians(ang_deg)
    return (p[0] + length * math.sin(a), p[1] + length * math.cos(a))


def draw_prop_window(d, x, y, s, outline=PROP_INK, fill=CARD_FILL):
    w, h = 310 * s, 215 * s
    d.rounded_rectangle((x, y, x + w, y + h), radius=20 * s, fill=fill)
    d.rounded_rectangle((x, y, x + w, y + 62 * s), radius=20 * s, fill=SKY)
    d.rectangle((x, y + 36 * s, x + w, y + 62 * s), fill=SKY)
    d.line((x, y + 62 * s, x + w, y + 62 * s), fill=outline, width=max(3, int(6 * s)))
    d.rounded_rectangle((x, y, x + w, y + h), radius=20 * s, outline=outline, width=max(3, int(6 * s)))
    for cx, col in ((34, RED_SOFT), (60, GOLD), (86, LEAF)):
        d.ellipse((x + (cx - 9) * s, y + 24 * s, x + (cx + 9) * s, y + 42 * s), fill=col)
    d.line((x + 268 * s, y + 21 * s, x + 292 * s, y + 45 * s), fill=RED_SOFT, width=max(3, int(8 * s)))
    d.line((x + 292 * s, y + 21 * s, x + 268 * s, y + 45 * s), fill=RED_SOFT, width=max(3, int(8 * s)))
    for box in ((34, 96, 224, 112), (34, 132, 256, 148), (34, 168, 176, 184)):
        d.rounded_rectangle((x + box[0] * s, y + box[1] * s, x + box[2] * s, y + box[3] * s),
                            radius=8 * s, fill=TEXT_LINE)
    d.rounded_rectangle((x + 228 * s, y + 158 * s, x + 284 * s, y + 194 * s), radius=14 * s,
                        fill=SUN, outline=outline, width=max(3, int(5 * s)))


def draw_prop_warning(d, cx, cy, s, outline=PROP_INK):
    pts = [(cx, cy - 118 * s), (cx + 112 * s, cy + 96 * s), (cx - 112 * s, cy + 96 * s)]
    d.polygon(pts, fill=SUN)
    lw = max(3, int(7 * s))
    d.line(pts + [pts[0]], fill=outline, width=lw, joint="curve")
    for x, y in pts:
        r = 3.5 * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=outline)
    dark = (64, 56, 46)
    d.rounded_rectangle((cx - 9 * s, cy - 40 * s, cx + 9 * s, cy + 38 * s), radius=9 * s, fill=dark)
    d.ellipse((cx - 11 * s, cy + 58 * s, cx + 11 * s, cy + 80 * s), fill=dark)


def draw_prop_gear(d, cx, cy, s, fill=LILAC, outline=PROP_INK):
    pts = []
    for i in range(8):
        a = i * 45.0
        for da, rad in ((-20.0, 84.0), (-11.0, 108.0), (11.0, 108.0), (20.0, 84.0)):
            t = math.radians(a + da)
            pts.append((cx + rad * s * math.sin(t), cy - rad * s * math.cos(t)))
    d.polygon(pts, fill=fill)
    lw = max(3, int(6 * s))
    d.line(pts + [pts[0]], fill=outline, width=lw, joint="curve")
    d.ellipse((cx - 58 * s, cy - 58 * s, cx + 58 * s, cy + 58 * s), outline=(176, 166, 204), width=max(2, int(5 * s)))
    d.ellipse((cx - 36 * s, cy - 36 * s, cx + 36 * s, cy + 36 * s), fill=PAPER, outline=outline, width=lw)


def draw_prop_wifi(d, cx, cy, s, color=SKY_DARK):
    lw = max(3, int(15 * s))
    base_y = cy + 52 * s
    for rad in (48, 88, 128):
        r = rad * s
        d.arc((cx - r, base_y - r, cx + r, base_y + r), 225, 315, fill=color, width=lw)
    rr = 18 * s
    d.ellipse((cx - rr, base_y - rr, cx + rr, base_y + rr), fill=color)


def draw_prop_robot(d, cx, cy, s, outline=PROP_INK):
    """Friendly robot head centred at (cx, cy), height ~ 252*s."""
    def R(x0, y0, x1, y1, radius, fill, width=6):
        d.rounded_rectangle((cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s),
                            radius=radius * s, fill=fill, outline=outline, width=max(2, int(width * s)))
    # coords from the video prop (220x252, top-left origin) -> centred
    ox, oy = cx - 110 * s, cy - 126 * s
    def C(x0, y0, x1, y1, radius, fill, width=6):
        d.rounded_rectangle((ox + x0 * s, oy + y0 * s, ox + x1 * s, oy + y1 * s),
                            radius=radius * s, fill=fill, outline=outline, width=max(2, int(width * s)))
    d.line((ox + 110 * s, oy + 58 * s, ox + 110 * s, oy + 26 * s), fill=outline, width=max(2, int(7 * s)))
    d.ellipse((ox + 98 * s, oy + 8 * s, ox + 122 * s, oy + 32 * s), fill=RED_SOFT, outline=outline,
              width=max(2, int(5 * s)))
    C(4, 108, 36, 168, 12, SUN)
    C(184, 108, 216, 168, 12, SUN)
    C(62, 184, 158, 250, 20, SKY, 6)
    C(84, 204, 148, 252, 9, CARD_FILL, 4)
    C(26, 56, 194, 186, 36, MINT, 7)
    for ex, px in ((76, 80), (144, 140)):
        d.ellipse((ox + (ex - 20) * s, oy + 96 * s, ox + (ex + 20) * s, oy + 136 * s), fill=CARD_FILL,
                  outline=outline, width=max(2, int(5 * s)))
        d.ellipse((ox + (px - 9) * s, oy + 108 * s, ox + (px + 9) * s, oy + 126 * s), fill=INK)
    d.rounded_rectangle((ox + 84 * s, oy + 148 * s, ox + 136 * s, oy + 164 * s), radius=8 * s, fill=(64, 56, 46))


def draw_stickman(d, cx, ground_y, scale, pose="point", t=0.0, lw=14):
    """Same ink stickman as the videos. `scale` 1.0 = video size (~600px tall)."""
    s = scale
    w = max(2, int(lw * s))

    def P(x, y):
        return (cx + x * s, ground_y + y * s)

    hip_y = -258 * s
    bob = 5.0 * s * math.sin(t * 2.2)
    hip = (cx, ground_y + hip_y + bob)
    shoulder = pt(hip, 180, 212 * s)
    head = pt(shoulder, 180, 96 * s)
    r = 74 * s

    # ground shadow
    d.ellipse((hip[0] - 132 * s, ground_y - 14 * s, hip[0] + 132 * s, ground_y + 32 * s), fill=SHADOW)

    # legs
    for side, (a1, a2) in zip((-1, 1), ((-13, -5), (13, 5))):
        knee = pt(hip, a1, 132 * s)
        foot = pt(knee, a2, 132 * s)
        d.line([hip, knee, foot], fill=INK, width=w, joint="curve")
        d.ellipse((knee[0] - 7 * s, knee[1] - 7 * s, knee[0] + 7 * s, knee[1] + 7 * s), fill=INK)
        d.line([foot, (foot[0] + side * 46 * s, foot[1] + 4 * s)], fill=INK, width=w)

    # torso
    d.line([hip, shoulder], fill=INK, width=w, joint="curve")
    d.ellipse((hip[0] - 8 * s, hip[1] - 8 * s, hip[0] + 8 * s, hip[1] + 8 * s), fill=INK)

    # arms
    if pose == "point":
        (la, lf), (ra, rf) = ((-22, -14), (118, 138))
    elif pose == "cheer":
        (la, lf), (ra, rf) = ((-150, -166), (150, 166))
    elif pose == "explain":
        (la, lf), (ra, rf) = ((-28, -58), (66, 102))
    elif pose == "open":
        (la, lf), (ra, rf) = ((-82, -112), (82, 112))
    elif pose == "shrug":
        (la, lf), (ra, rf) = ((-72, -152), (72, 152))
    else:
        (la, lf), (ra, rf) = ((-16, -8), (16, 8))
    hands = {}
    forearms = {}
    for side, up, fore in ((-1, la, lf), (1, ra, rf)):
        elbow = pt(shoulder, up, 108 * s)
        hand = pt(elbow, fore, 98 * s)
        d.line([shoulder, elbow, hand], fill=INK, width=w, joint="curve")
        d.ellipse((elbow[0] - 7 * s, elbow[1] - 7 * s, elbow[0] + 7 * s, elbow[1] + 7 * s), fill=INK)
        d.ellipse((hand[0] - 11 * s, hand[1] - 11 * s, hand[0] + 11 * s, hand[1] + 11 * s), fill=INK)
        hands[side] = hand
        forearms[side] = fore

    if pose in ("point", "cheer"):
        raised = (1,) if pose == "point" else (-1, 1)
        for side in raised:
            hx_p, hy_p = hands[side]
            for k, off in enumerate((-26, 0, 26)):
                a = math.radians(forearms[side] + off)
                ux, uy = math.sin(a), math.cos(a)
                r0 = 52 * s
                r1 = r0 + 26 * s
                d.line([(hx_p + ux * r0, hy_p + uy * r0), (hx_p + ux * r1, hy_p + uy * r1)],
                       fill=INK, width=max(2, int(9 * s)))

    # head
    hx, hy = head
    d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=PAPER, outline=INK, width=w)
    # determined brows + eyes
    for ex in (-27, 27):
        d.ellipse((hx + ex * s - 7 * s, hy - 12 * s, hx + ex * s + 7 * s, hy + 2 * s), fill=INK)
    d.line([(hx - 48 * s, hy - 34 * s), (hx - 10 * s, hy - 24 * s)], fill=INK, width=max(2, int(9 * s)))
    d.line([(hx + 48 * s, hy - 34 * s), (hx + 10 * s, hy - 24 * s)], fill=INK, width=max(2, int(9 * s)))
    # open talking mouth with a hint of grin
    mw, mh = 20 * s, 12 * s
    d.ellipse((hx - mw, hy + 26 * s, hx + mw, hy + 26 * s + 2 * mh), fill=INK)
    d.arc((hx - mw * 0.65, hy + 28 * s, hx + mw * 0.65, hy + 56 * s), 10, 170, fill=PAPER,
          width=max(1, int(4 * s)))


def ground_line(d, y, x0, x1, lw=10):
    d.line([(x0, y), (x1, y)], fill=INK, width=lw)
    x = x0 + 14
    while x < x1 - 20:
        d.line([(x, y + 22), (x + 26, y + 58)], fill=MUTED, width=max(2, int(lw * 0.5)))
        x += 48


def fit_text(d, text, max_w, start_size, min_size=12):
    size = start_size
    while size > min_size:
        f = font(size)
        if d.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return font(min_size)


# ---------------------------------------------------------------- profile
def make_profile(path: Path):
    S = 1024
    img = paper(S, S)
    d = ImageDraw.Draw(img)
    cx = S // 2

    # thick ink ring (stays inside the circular YouTube crop)
    d.ellipse((44, 44, S - 44, S - 44), outline=INK, width=26)
    d.ellipse((84, 84, S - 84, S - 84), outline=PAPER, width=0)

    # pastel backdrop disc so the face pops in both light/dark UI
    d.ellipse((132, 132, S - 132, S - 132), fill=(250, 246, 236))
    # dotted halftone dots in the corners inside the ring
    for i in range(18):
        for j in range(4):
            x = 150 + j * 44 + (i % 2) * 22
            y = 150 + i * 44
            if (x - cx) ** 2 + (y - cx) ** 2 > 330 ** 2:
                continue
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=TEXT_LINE)
            d.ellipse((S - x - 7, y - 7, S - x + 7, y + 7), fill=TEXT_LINE)

    # small props peeking behind
    draw_prop_gear(d, 250, 268, 0.62)
    draw_prop_warning(d, 790, 250, 0.60)
    draw_prop_wifi(d, 800, 760, 0.55)
    draw_prop_window(d, 140, 690, 0.62)

    # ---- big stickman bust (head + shoulders + pointing hand)
    ink_w = 34
    head_c = (cx, 452)
    r = 196
    # shoulders / torso stub
    shoulder_y = 700
    d.line([(cx - 172, 905), (cx - 120, 742), (cx, 700), (cx + 120, 742), (cx + 172, 905)],
           fill=INK, width=ink_w, joint="curve")
    d.line([(cx, 700), (cx, 880)], fill=INK, width=ink_w)
    # raised pointing arm (right side of viewer)
    d.line([(cx + 120, 760), (cx + 245, 640), (cx + 330, 452)], fill=INK, width=ink_w, joint="curve")
    d.ellipse((cx + 245 - 17, 640 - 17, cx + 245 + 17, 640 + 17), fill=INK)
    d.ellipse((cx + 330 - 26, 452 - 26, cx + 330 + 26, 452 + 26), fill=INK)
    # left arm on hip-ish
    d.line([(cx - 120, 760), (cx - 225, 820), (cx - 230, 905)], fill=INK, width=ink_w, joint="curve")
    d.ellipse((cx - 225 - 17, 820 - 17, cx - 225 + 17, 820 + 17), fill=INK)
    # head
    d.ellipse((head_c[0] - r, head_c[1] - r, head_c[0] + r, head_c[1] + r),
              fill=PAPER, outline=INK, width=ink_w)
    # determined eyes + eyebrows
    for ex in (-72, 72):
        d.ellipse((cx + ex - 20, 438, cx + ex + 20, 486), fill=INK)
    d.line([(cx - 128, 384), (cx - 34, 412)], fill=INK, width=22)
    d.line([(cx + 128, 384), (cx + 34, 412)], fill=INK, width=22)
    # big open grin/talk mouth
    d.ellipse((cx - 62, 520, cx + 62, 602), fill=INK)
    d.arc((cx - 44, 530, cx + 44, 590), 10, 170, fill=PAPER, width=12)
    # cheek accent
    d.ellipse((cx - 150, 500, cx - 118, 530), fill=CORAL)
    d.ellipse((cx + 118, 500, cx + 150, 530), fill=CORAL)

    # tiny yellow corner spark
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        r0, r1 = 16, 34
        d.line([(cx + 336 + math.cos(a) * r0, 396 + math.sin(a) * r0),
                (cx + 336 + math.cos(a) * r1, 396 + math.sin(a) * r1)], fill=GOLD, width=9)

    img.save(path, "PNG", optimize=True)

    # preview cropped to a circle on dark background
    prev = Image.new("RGB", (420, 420), (18, 18, 22))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((64, 64, S - 64, S - 64), fill=255)
    small = img.resize((360, 360), Image.Resampling.LANCZOS)
    m2 = mask.resize((360, 360), Image.Resampling.LANCZOS)
    prev.paste(small, (30, 30), m2)
    prev.save(OUT / "profile_preview.jpg", "JPEG", quality=90)


# ---------------------------------------------------------------- banner
def make_banner(path: Path):
    W, H = 2560, 1440
    img = paper(W, H)
    d = ImageDraw.Draw(img)

    # subtle blueprint-style dot grid across the whole banner
    for y in range(40, H, 64):
        for x in range(40, W, 64):
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(232, 225, 210))

    # decorative pastel blobs far left/right (only visible on desktop/TV)
    d.ellipse((-160, 980, 320, 1460), fill=(238, 231, 216))
    d.ellipse((2260, -80, 2760, 420), fill=(238, 231, 216))
    draw_prop_window(d, 150, 210, 1.0)
    draw_prop_robot(d, 2240, 1160, 1.35)
    draw_prop_gear(d, 330, 1150, 0.9)
    draw_prop_wifi(d, 2180, 190, 0.85)
    draw_prop_warning(d, 120, 880, 0.8)
    draw_prop_window(d, 2140, 800, 0.75)

    # ---------- safe-area composition (x 507..2053, y 508..932)
    ground_y = 900
    sx = 760  # stickman centre
    ground_line(d, ground_y, 560, 2040)

    # stickman pointing at the name
    draw_stickman(d, sx, ground_y, scale=0.92, pose="point", t=0.0, lw=14)

    # title
    tx = 1010
    title = NAME
    f_big = fit_text(d, title, 1020, 210)
    bbox = d.textbbox((tx, 600), title, font=f_big)
    title_w = bbox[2] - bbox[0]
    d.rounded_rectangle((tx - 26, 580, tx + title_w + 26, 600 + 196), radius=34, fill=INK)
    d.text((tx, 586), title, font=f_big, fill=PAPER)

    # small sticker pill above the title, still inside the safe band
    sticker = "NEW SHORTS DAILY"
    f_st = font(40)
    sw = d.textlength(sticker, font=f_st)
    rx = 2040 - sw - 48
    d.rounded_rectangle((rx, 512, 2040, 574), radius=31, fill=(255, 255, 255), outline=INK, width=7)
    d.text((rx + 24, 522), sticker, font=f_st, fill=INK)

    # tagline row: yellow pill under the title
    ty = 852
    f_tag = font(60)
    tag = TAGLINE
    tw = d.textlength(tag, font=f_tag)
    d.rounded_rectangle((tx - 6, ty - 14, tx + tw + 54, ty + 76), radius=42, fill=YELLOW_PILL)
    d.text((tx + 24, ty - 2), tag, font=f_tag, fill=INK)

    # speech/arrow marks between stickman hand and title
    for k in range(3):
        yy = 500 + k * 34
        d.line([(sx + 140, yy), (sx + 205, yy - 14)], fill=GOLD, width=14)
    # spark star beside the tagline (outside safe band, decorative)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([(2095 + math.cos(a) * 20, 868 + math.sin(a) * 20),
                (2095 + math.cos(a) * 50, 868 + math.sin(a) * 50)], fill=CORAL, width=14)

    img.save(path, "PNG", optimize=True)

    # previews: full + safe-area crop
    img.resize((1280, 720), Image.Resampling.LANCZOS).save(OUT / "banner_preview.jpg", "JPEG", quality=88)
    img.crop((507, 508, 507 + 1546, 508 + 423)).save(OUT / "banner_safe_preview.jpg", "JPEG", quality=88)
    img.resize((1546, 870), Image.Resampling.LANCZOS).crop((0, 150, 1546, 150 + 423)).save(
        OUT / "banner_mobile_preview.jpg", "JPEG", quality=88)


YELLOW_PILL = (255, 216, 96)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    make_profile(OUT / "profile.png")
    make_banner(OUT / "banner.png")
    for name in ("profile.png", "banner.png"):
        p = OUT / name
        im = Image.open(p)
        print(f"{name}: {im.size[0]}x{im.size[1]} {p.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
