#!/usr/bin/env python3
"""Draw THE WORLD IN ONE DAY - Friday 27 November 2026 (v5).

A dense newspaper broadsheet (1024x1024) summing up 27 November 2026:
23 stories, 6 regions, 12 drawn scenes, full-world map, UTC strip,
right-column THE DAY IN NUMBERS panel, DATE CHECK box. All artwork is
drawn in code with Pillow - no photos, no fetched assets.
Deterministic: same input, same bytes.
Run:  python3 draw.py [variant] [out.png]

v5 vs v4: stats moved from a thin top strip into a right-column
dark-navy numbers panel beside the 3 heroes (top-1 pattern); the map
is redrawn as a TRUE full-world equirectangular map with lon/lat pins
and ocean labels; the ALSO list is 2 columns at 11px; the Marseille
mid is bright daylight, not night; the Black Friday hero is ONE
storefront with ONE big $149 price. Story #9 fixed to JORDIE Barrett
(audit 2026-11-27: Scott Barrett had captained before).

DATE RULE (Sidik, hard order): every story here happened or was first
reported on Friday 27 November 2026, verified from a primary source
(Reuters / AAP / USGS / Bangkok Post / Consumer NZ / ver.di / UNI /
rugby.com.au / TradingView). Nothing from 26 November is in this
edition - those stories live in news-26 v5 and are listed in DATE CHECK.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (164, 31, 34)
DARKRED = (122, 20, 24)
RULE = (60, 60, 60)
GREY = (110, 108, 100)
LIGHT = (238, 232, 216)
SKY = (214, 228, 238)

FD = "/usr/share/fonts/truetype"
SERIFB = f"{FD}/liberation/LiberationSerif-Bold.ttf"
SERIF = f"{FD}/liberation/LiberationSerif-Regular.ttf"
SERIFI = f"{FD}/noto/NotoSerif-Italic.ttf"
SANS = f"{FD}/liberation/LiberationSans-Regular.ttf"
SANSB = f"{FD}/liberation/LiberationSans-Bold.ttf"

_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def wrap(text, font, width):
    """Greedy word wrap to pixel width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, font, fill, width, lh=None, max_lines=None):
    """Draw wrapped paragraph; return y after last line."""
    lh = lh or int(font.size * 1.18)
    lines = wrap(text, font, width)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def tracked(d, x, y, text, font, fill, spacing=2):
    """Draw text with manual letter tracking; return width used."""
    cx = x
    for ch in text:
        d.text((cx, y), ch, font=font, fill=fill)
        cx += font.getlength(ch) + spacing
    return cx - x - spacing


def tag(d, x, y, text, bg, fg=(255, 255, 255), size=9, pad=4, h=14):
    """Filled pill tag; returns width."""
    f = F(SANSB, size)
    w = int(f.getlength(text)) + pad * 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    d.text((x + pad, y + (h - size) // 2 - 1), text, font=f, fill=fg)
    return w


def num_badge(d, x, y, n, size=17, r=11, bg=RED, fg=(255, 255, 255)):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=bg, outline=(255, 255, 255), width=1)
    f = F(SANSB, size)
    t = str(n)
    d.text((x + r - f.getlength(t) / 2, y + r - size / 2 - 1), t, font=f, fill=fg)


def vgrad(d, box, top, bottom):
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / h
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def starburst(d, cx, cy, r1, r2, n, fill):
    import math
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)


def clip_scene(img, x, y, w, h, fn):
    """Draw fn into a temp buffer and paste it: NOTHING can cross the frame.

    Hard lesson (news-26 v4, Sidik 13:07 WIB): every drawn element must stay
    fully inside its card frame. Drawing into a buffer of exactly the frame
    size guarantees it, whatever the scene function does.
    """
    buf = Image.new("RGB", (w, h), PAPER)
    bd = ImageDraw.Draw(buf)
    fn(bd, 0, 0, w, h)
    img.paste(buf, (x, y))


# ---------------------------------------------------------------- scenes
def s_blackfriday(d, x, y, w, h):
    """ONE clear storefront: pale blue sky, sun, a single big shop with a
    red-and-white SALE awning, one big legible $149 price sign in the
    window, gift boxes by the door, shoppers with bags on the street."""
    vgrad(d, (x, y, x + w, y + h), (208, 230, 244), (246, 238, 220))
    d.ellipse([x + int(w * 0.86) - 11, y + 5, x + int(w * 0.86) + 11, y + 27],
              fill=(255, 216, 110))
    # red banner across the top
    d.rectangle([x, y + int(h * 0.05), x + w, y + int(h * 0.05) + 16],
                fill=(164, 31, 34))
    bf = F(SANSB, 12)
    lab = "BLACK FRIDAY"
    d.text(((w - bf.getlength(lab)) / 2, y + int(h * 0.05) + 2), lab, font=bf,
           fill=(255, 255, 255))
    # one big storefront, centred
    sx0 = x + int(w * 0.10)
    sx1 = x + int(w * 0.90)
    sy0 = y + int(h * 0.26)
    sy1 = y + int(h * 0.76)
    d.rectangle([sx0, sy0, sx1, sy1], fill=(250, 246, 236),
                outline=(150, 140, 120), width=1)
    # red-and-white striped awning
    for i in range(6):
        ax0 = sx0 + i * (sx1 - sx0) // 6
        ax1 = sx0 + (i + 1) * (sx1 - sx0) // 6
        d.polygon([(ax0, sy0), (ax1, sy0), (ax1 - 4, sy0 + 14), (ax0 + 4, sy0 + 14)],
                  fill=(200, 40, 50) if i % 2 == 0 else (250, 246, 236))
    d.text((sx0 + 8, sy0 + 2), "SALE", font=F(SANSB, 10), fill=(255, 255, 255))
    # big shop window with gifts inside
    wx0, wx1 = sx0 + 10, sx1 - 10
    wy0, wy1 = sy0 + 22, sy1 - 8
    d.rectangle([wx0, wy0, wx1, wy1], fill=(170, 200, 230))
    d.line([(wx0 + (wx1 - wx0) // 2, wy0), (wx0 + (wx1 - wx0) // 2, wy1)],
           fill=(120, 150, 180), width=1)
    # gift boxes in the window, left half
    for (gx, gy, col) in [(0.18, 0.58, (200, 40, 50)), (0.30, 0.62, (30, 90, 160)),
                          (0.24, 0.48, (240, 180, 30))]:
        px, py = x + int(w * gx), y + int(h * gy)
        d.rectangle([px, py, px + 16, py + 12], fill=col,
                    outline=(255, 255, 255), width=1)
        d.line([(px + 8, py), (px + 8, py + 12)], fill=(255, 255, 255), width=1)
    # ONE big price sign, right half of the window
    pf = F(SANSB, 22)
    price = "$149"
    px0 = wx1 - int(pf.getlength(price)) - 14
    py0 = wy0 + 8
    d.rectangle([px0 - 6, py0 - 4, px0 + int(pf.getlength(price)) + 6, py0 + 26],
                fill=(255, 255, 255), outline=(164, 31, 34), width=2)
    d.text((px0, py0), price, font=pf, fill=(164, 31, 34))
    d.text((px0, py0 + 26), "AirPods Pro 3", font=F(SANSB, 8), fill=(60, 60, 60))
    # street + shoppers with bags
    sty0 = y + int(h * 0.76)
    d.rectangle([x, sty0, x + w, y + h], fill=(120, 116, 108))
    for (ux, col, bag) in [(0.16, (40, 40, 48), (200, 40, 50)),
                           (0.38, (120, 30, 30), (240, 180, 30)),
                           (0.62, (30, 70, 120), (30, 130, 70)),
                           (0.84, (40, 40, 48), (200, 40, 50))]:
        px = x + int(w * ux)
        py = sty0 + int(h * 0.07)
        d.ellipse([px - 4, py - 12, px + 4, py - 4], fill=(60, 45, 35))
        d.rectangle([px - 4, py - 4, px + 4, py + 8], fill=col)
        d.rectangle([px + 5, py + 2, px + 11, py + 9], fill=bag)


def s_hunger(d, x, y, w, h):
    """BRIGHT wheat field: blue sky, sun, golden wheat rows, grain sacks,
    UN-blue flag, wooden sign with the hotspot count."""
    vgrad(d, (x, y, x + w, y + h), (195, 222, 240), (250, 236, 200))
    d.ellipse([x + int(w * 0.12) - 11, y + 5, x + int(w * 0.12) + 11, y + 27],
              fill=(255, 216, 110))
    # distant hills
    d.polygon([(x, y + int(h * 0.55)), (x + int(w * 0.3), y + int(h * 0.42)),
               (x + int(w * 0.6), y + int(h * 0.55))], fill=(140, 170, 110))
    d.polygon([(x + int(w * 0.5), y + int(h * 0.55)), (x + int(w * 0.8),
               y + int(h * 0.44)), (x + w, y + int(h * 0.55))], fill=(120, 150, 95))
    # golden wheat field
    gy = y + int(h * 0.55)
    d.rectangle([x, gy, x + w, y + h], fill=(210, 170, 80))
    import random
    rnd = random.Random(3)
    for _ in range(46):
        wx = x + rnd.randint(4, w - 4)
        wy = gy + rnd.randint(2, int(h * 0.42))
        d.line([(wx, wy), (wx, wy - 10)], fill=(150, 110, 40), width=1)
        d.ellipse([wx - 2, wy - 13, wx + 2, wy - 7], fill=(240, 200, 90))
    # grain sacks, foreground
    for (sx, sw) in [(0.06, 0.20), (0.28, 0.16)]:
        px = x + int(w * sx)
        d.ellipse([px, y + int(h * 0.78), px + int(w * sw), y + h - 2],
                  fill=(235, 220, 180), outline=(150, 130, 90), width=1)
        d.line([(px + 4, y + int(h * 0.82)), (px + int(w * sw) - 4, y + int(h * 0.82))],
               fill=(150, 130, 90), width=1)
    # UN-blue flag on a pole, right
    fx = x + int(w * 0.86)
    d.line([(fx, y + int(h * 0.30)), (fx, y + int(h * 0.80))], fill=(60, 50, 40), width=2)
    d.rectangle([fx + 2, y + int(h * 0.30), fx + 34, y + int(h * 0.30) + 18],
                fill=(40, 90, 180))
    d.ellipse([fx + 14, y + int(h * 0.30) + 5, fx + 22, y + int(h * 0.30) + 13],
              fill=(255, 255, 255))
    # wooden sign: 16 HOTSPOTS
    sx0, sy0 = x + int(w * 0.52), y + int(h * 0.62)
    d.rectangle([sx0, sy0, sx0 + 62, sy0 + 16], fill=(120, 80, 40),
                outline=(80, 55, 25), width=1)
    d.text((sx0 + 4, sy0 + 3), "16 HOTSPOTS", font=F(SANSB, 9), fill=(255, 240, 200))


def s_latvia(d, x, y, w, h):
    """BRIGHT sky over Latvia: pale blue sky, white clouds, two NATO jets
    with roundels, one small drone, green pine forest below."""
    vgrad(d, (x, y, x + w, y + h), (185, 214, 236), (232, 240, 246))
    for (cx, cy, cr) in [(0.16, 0.16, 18), (0.30, 0.12, 14), (0.68, 0.10, 20),
                         (0.86, 0.18, 14)]:
        d.ellipse([x + int(w * cx) - cr, y + int(h * cy) - cr // 2,
                   x + int(w * cx) + cr, y + int(h * cy) + cr // 2],
                  fill=(248, 250, 252))
    # sun, top left
    d.ellipse([x + 6, y + 5, x + 26, y + 25], fill=(255, 220, 120))
    # two NATO jets, grey, flying right
    for (jx, jy, sc) in [(0.30, 0.34, 1.0), (0.58, 0.24, 0.85)]:
        cx, cy = x + int(w * jx), y + int(h * jy)
        s = sc
        d.polygon([(cx - int(26 * s), cy), (cx + int(30 * s), cy - int(4 * s)),
                   (cx + int(34 * s), cy), (cx + int(30 * s), cy + int(4 * s))],
                  fill=(120, 125, 135))
        d.polygon([(cx - int(6 * s), cy - int(3 * s)), (cx + int(6 * s), cy - int(16 * s)),
                   (cx + int(12 * s), cy - int(3 * s))], fill=(100, 105, 115))
        d.polygon([(cx - int(6 * s), cy + int(3 * s)), (cx + int(6 * s), cy + int(14 * s)),
                   (cx + int(12 * s), cy + int(3 * s))], fill=(100, 105, 115))
        d.ellipse([cx + int(8 * s) - 3, cy - 3, cx + int(8 * s) + 3, cy + 3],
                  fill=(30, 60, 120), outline=(255, 255, 255), width=1)
        d.line([(cx - int(26 * s), cy), (cx - int(40 * s), cy)], fill=(255, 160, 60),
               width=2)
    # small dark drone with rotors, upper right
    dx, dy = x + int(w * 0.82), y + int(h * 0.42)
    d.ellipse([dx - 12, dy - 3, dx + 12, dy + 3], fill=(20, 20, 24))
    d.ellipse([dx - 16, dy - 7, dx - 8, dy - 4], fill=(90, 90, 96))
    d.ellipse([dx + 8, dy - 7, dx + 16, dy - 4], fill=(90, 90, 96))
    d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(255, 60, 40))
    # pine forest strip at the bottom
    fy0 = y + int(h * 0.72)
    d.rectangle([x, fy0, x + w, y + h], fill=(60, 110, 70))
    for i in range(9):
        tx = x + int(w * (0.03 + i * 0.11))
        th = int(h * (0.10 + 0.05 * ((i * 37) % 3)))
        d.polygon([(tx - 8, fy0 + 2), (tx + 8, fy0 + 2), (tx, fy0 - th)],
                  fill=(30, 80, 45))
        d.rectangle([tx - 1, fy0 + 2, tx + 1, fy0 + 8], fill=(90, 60, 30))


def s_pact(d, x, y, w, h):
    """Signing ceremony: cream hall, three flags (Turkey / Pakistan /
    Saudi), long table with white cloth, signed document, red seal."""
    vgrad(d, (x, y, x + w, y + h), (248, 240, 220), (232, 214, 180))
    # three flags on poles
    flags = [(0.12, (200, 30, 40), "TR"), (0.44, (20, 90, 60), "PK"),
             (0.76, (0, 110, 60), "SA")]
    for (fx, col, lab) in flags:
        px = x + int(w * fx)
        d.line([(px, y + int(h * 0.08)), (px, y + int(h * 0.55))], fill=(60, 50, 40),
               width=2)
        d.rectangle([px + 2, y + int(h * 0.08), px + 34, y + int(h * 0.08) + 20],
                    fill=col, outline=(150, 150, 150), width=1)
        if lab == "TR":
            d.ellipse([px + 10, y + int(h * 0.08) + 5, px + 20, y + int(h * 0.08) + 15],
                      fill=(255, 255, 255))
        else:
            d.rectangle([px + 4, y + int(h * 0.08) + 2, px + 8, y + int(h * 0.08) + 18],
                        fill=(255, 255, 255))
    # long table with white cloth
    tx0, tx1 = x + int(w * 0.08), x + int(w * 0.92)
    ty0 = y + int(h * 0.60)
    d.rectangle([tx0, ty0, tx1, y + h - 4], fill=(245, 242, 232),
                outline=(160, 150, 130), width=1)
    d.rectangle([tx0, ty0, tx1, ty0 + 5], fill=(212, 175, 55))
    # signed document + pen on the table
    dx0, dy0 = x + int(w * 0.42), ty0 + 8
    d.rectangle([dx0, dy0, dx0 + 34, dy0 + 20], fill=(255, 255, 255),
                outline=(120, 120, 120), width=1)
    for i in range(3):
        d.line([(dx0 + 4, dy0 + 5 + i * 5), (dx0 + 30, dy0 + 5 + i * 5)],
               fill=(120, 120, 120), width=1)
    d.ellipse([dx0 + 26, dy0 + 15, dx0 + 32, dy0 + 21], fill=(164, 31, 34))
    d.line([(dx0 + 40, dy0 + 12), (dx0 + 52, dy0 + 18)], fill=(30, 30, 40), width=2)
    # two seated figures behind the table
    for (ux, col) in [(0.24, (30, 30, 40)), (0.72, (40, 40, 55))]:
        px = x + int(w * ux)
        py = ty0 - 2
        d.ellipse([px - 6, py - 16, px + 6, py - 4], fill=(60, 45, 35))
        d.rectangle([px - 8, py - 4, px + 8, py + 2], fill=col)


def s_summit(d, x, y, w, h):
    """EU summit: grey-blue Berlaymont-style facade, circle of gold stars
    on blue, round table with empty chairs - no deal reached."""
    vgrad(d, (x, y, x + w, y + h), (210, 222, 236), (180, 195, 215))
    # facade
    bx0, bx1 = x + int(w * 0.08), x + int(w * 0.92)
    by0 = y + int(h * 0.14)
    d.rectangle([bx0, by0, bx1, y + int(h * 0.66)], fill=(150, 165, 185))
    for wy in range(by0 + 8, int(h * 0.62), 12):
        for wx in range(bx0 + 6, bx1 - 8, 14):
            d.rectangle([x + wx, y + wy, x + wx + 8, y + wy + 7], fill=(220, 230, 240))
    # EU flag panel: blue with circle of gold stars
    px0, py0 = x + int(w * 0.30), y + int(h * 0.02)
    d.rectangle([px0, py0, px0 + int(w * 0.40), py0 + 14], fill=(30, 60, 120))
    import math
    cx, cy = px0 + int(w * 0.20), py0 + 7
    for k in range(12):
        a = 2 * math.pi * k / 12
        sx, sy = cx + 16 * math.cos(a), cy + 5 * math.sin(a)
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 215, 0))
    # round table + empty chairs, foreground
    ty = y + int(h * 0.72)
    d.ellipse([x + int(w * 0.30), ty, x + int(w * 0.70), ty + 12], fill=(90, 60, 40))
    d.rectangle([x + int(w * 0.30), ty + 6, x + int(w * 0.70), ty + 12],
                fill=(70, 45, 30))
    for (cxp, col) in [(0.22, (60, 60, 70)), (0.38, (60, 60, 70)),
                       (0.62, (60, 60, 70)), (0.78, (60, 60, 70))]:
        px = x + int(w * cxp)
        d.rectangle([px - 5, ty - 8, px + 5, ty + 8], fill=col)
    # "NO DEAL" placard on the table
    nx0, ny0 = x + int(w * 0.40), ty - 4
    d.rectangle([nx0, ny0, nx0 + 44, ny0 + 10], fill=(255, 255, 255),
                outline=(164, 31, 34), width=1)
    d.text((nx0 + 3, ny0 + 1), "NO DEAL", font=F(SANSB, 8), fill=(164, 31, 34))


def s_port(d, x, y, w, h):
    """Container port: light sky, crane, stacked colourful containers,
    ship hull, dock."""
    vgrad(d, (x, y, x + w, y + h), (200, 224, 240), (230, 238, 244))
    # sun
    d.ellipse([x + int(w * 0.88) - 9, y + 5, x + int(w * 0.88) + 9, y + 23],
              fill=(255, 220, 120))
    # sea strip
    sy0 = y + int(h * 0.52)
    d.rectangle([x, sy0, x + w, y + int(h * 0.66)], fill=(70, 130, 180))
    # ship hull with containers
    hx0, hx1 = x + int(w * 0.42), x + int(w * 0.96)
    d.polygon([(hx0, sy0 + 4), (hx1, sy0 + 4), (hx1 - 8, sy0 + 16),
               (hx0 + 8, sy0 + 16)], fill=(30, 35, 45))
    cols = [(200, 40, 50), (30, 90, 160), (240, 170, 30), (30, 130, 70)]
    for i, col in enumerate(cols):
        cx0 = x + int(w * (0.44 + i * 0.13))
        d.rectangle([cx0, sy0 - 14, cx0 + int(w * 0.11), sy0 + 4], fill=col,
                    outline=(255, 255, 255), width=1)
    # crane, left
    cx = x + int(w * 0.20)
    d.rectangle([cx - 3, y + int(h * 0.10), cx + 3, y + int(h * 0.66)],
                fill=(230, 170, 40))
    d.rectangle([cx - 3, y + int(h * 0.10), cx + int(w * 0.22), y + int(h * 0.10) + 6],
                fill=(230, 170, 40))
    d.line([(cx + int(w * 0.18), y + int(h * 0.10) + 6), (cx + int(w * 0.18),
             y + int(h * 0.30))], fill=(60, 60, 60), width=1)
    d.rectangle([cx + int(w * 0.18) - 5, y + int(h * 0.30), cx + int(w * 0.18) + 5,
                 y + int(h * 0.30) + 6], fill=(120, 120, 120))
    # dock + stacked containers
    dy0 = y + int(h * 0.66)
    d.rectangle([x, dy0, x + w, y + h], fill=(140, 132, 120))
    for (cx0, cy0, col) in [(0.04, 0.70, (200, 40, 50)), (0.18, 0.70, (30, 90, 160)),
                            (0.04, 0.82, (240, 170, 30)), (0.18, 0.82, (30, 130, 70)),
                            (0.32, 0.82, (200, 40, 50))]:
        d.rectangle([x + int(w * cx0), y + int(h * cy0), x + int(w * cx0) + int(w * 0.12),
                     y + int(h * cy0) + int(h * 0.10)], fill=col,
                    outline=(255, 255, 255), width=1)


def s_stadium(d, x, y, w, h):
    """Stadium in bright daylight: pale blue sky, white floodlight towers,
    light-grey tiered stands full of bright crowd dots, green pitch,
    orange flare smoke. No dark-on-dark: every band is light."""
    vgrad(d, (x, y, x + w, y + h), (150, 180, 218), (210, 224, 238))
    # sun, top centre
    d.ellipse([x + int(w * 0.50) - 10, y + 4, x + int(w * 0.50) + 10, y + 24],
              fill=(255, 220, 120))
    # floodlight towers, white with bright lamps
    for (tx, ) in [(0.08,), (0.92,)]:
        px = x + int(w * tx)
        d.rectangle([px - 2, y + int(h * 0.10), px + 2, y + int(h * 0.42)],
                    fill=(240, 240, 240), outline=(180, 180, 180), width=1)
        d.rectangle([px - 10, y + int(h * 0.06), px + 10, y + int(h * 0.06) + 8],
                    fill=(255, 255, 255), outline=(180, 180, 180), width=1)
        for i in range(3):
            d.ellipse([px - 8 + i * 6, y + int(h * 0.06) + 1,
                       px - 4 + i * 6, y + int(h * 0.06) + 7], fill=(255, 240, 160))
    # tiered stands, LIGHT grey with bright crowd dots
    import random
    rnd = random.Random(9)
    for (sy, sh) in [(0.42, 0.12), (0.54, 0.12)]:
        d.rectangle([x, y + int(h * sy), x + w, y + int(h * (sy + sh))],
                    fill=(150, 155, 170))
        for _ in range(34):
            cx = x + rnd.randint(3, w - 3)
            cy = y + int(h * sy) + rnd.randint(2, int(h * sh) - 2)
            d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1],
                      fill=rnd.choice([(255, 255, 255), (200, 40, 50),
                                       (30, 90, 160), (240, 180, 30),
                                       (30, 130, 70)]))
    # flare smoke, orange, rising from the stands
    for (fx, fy, fr) in [(0.30, 0.44, 10), (0.68, 0.46, 12), (0.50, 0.40, 8)]:
        d.ellipse([x + int(w * fx) - fr, y + int(h * fy) - fr // 2,
                   x + int(w * fx) + fr, y + int(h * fy) + fr // 2],
                  fill=(255, 140, 40))
    # bright green pitch at the bottom
    py0 = y + int(h * 0.68)
    d.rectangle([x, py0, x + w, y + h], fill=(70, 170, 90))
    d.line([(x, py0 + int(h * 0.14)), (x + w, py0 + int(h * 0.14))],
           fill=(255, 255, 255), width=2)
    d.ellipse([x + int(w * 0.5) - 10, py0 + int(h * 0.14) - 6,
               x + int(w * 0.5) + 10, py0 + int(h * 0.14) + 6],
              outline=(255, 255, 255), width=1)


def s_boat(d, x, y, w, h):
    """Fishing boat on a bright sea: pale sky, sun, white boat with cabin
    and mast, wave arcs, gulls."""
    vgrad(d, (x, y, x + w, y + h), (190, 218, 238), (150, 195, 225))
    d.ellipse([x + int(w * 0.85) - 10, y + 5, x + int(w * 0.85) + 10, y + 25],
              fill=(255, 220, 120))
    # gulls
    for (gx, gy) in [(0.16, 0.14), (0.28, 0.10), (0.70, 0.16)]:
        px, py = x + int(w * gx), y + int(h * gy)
        d.arc([px - 6, py - 3, px, py + 3], 200, 340, fill=(60, 60, 60), width=1)
        d.arc([px, py - 3, px + 6, py + 3], 200, 340, fill=(60, 60, 60), width=1)
    # sea
    sy0 = y + int(h * 0.48)
    vgrad(d, (x, sy0, x + w, y + h), (70, 130, 180), (40, 95, 150))
    for wy in (0.56, 0.70, 0.86):
        for k in range(4):
            wx0 = x + int(w * (k * 0.26 - 0.06))
            d.arc([wx0, y + int(h * wy) - 6, wx0 + int(w * 0.20), y + int(h * wy) + 6],
                  200, 340, fill=(220, 238, 248), width=2)
    # white fishing boat, centre
    bx, by = x + int(w * 0.28), y + int(h * 0.52)
    bw = int(w * 0.44)
    d.polygon([(bx, by), (bx + bw, by), (bx + bw - 10, by + int(h * 0.14)),
               (bx + 10, by + int(h * 0.14))], fill=(245, 245, 240),
              outline=(120, 120, 120), width=1)
    d.rectangle([bx + int(bw * 0.30), by - int(h * 0.16), bx + int(bw * 0.62), by],
                fill=(255, 255, 255), outline=(120, 120, 120), width=1)
    d.rectangle([bx + int(bw * 0.38), by - int(h * 0.12), bx + int(bw * 0.54),
                 by - int(h * 0.04)], fill=(90, 160, 220))
    d.line([(bx + int(bw * 0.50), by - int(h * 0.16)), (bx + int(bw * 0.50),
             by - int(h * 0.34))], fill=(60, 60, 60), width=2)
    d.polygon([(bx + int(bw * 0.50), by - int(h * 0.34)),
               (bx + int(bw * 0.50) + 14, by - int(h * 0.24)),
               (bx + int(bw * 0.50), by - int(h * 0.24))], fill=(200, 40, 50))
    # two figures on deck
    for (fx, col) in [(0.40, (30, 30, 40)), (0.55, (120, 30, 30))]:
        px = x + int(w * fx)
        d.ellipse([px - 3, by - 12, px + 3, by - 6], fill=(60, 45, 35))
        d.rectangle([px - 3, by - 6, px + 3, by], fill=col)


def s_rugby(d, x, y, w, h):
    """Rugby pitch: crowd strip at the top, green field, white yard lines,
    H-shaped goal posts, brown ball, players in black and white."""
    # crowd strip
    d.rectangle([x, y, x + w, y + int(h * 0.22)], fill=(40, 45, 60))
    import random
    rnd = random.Random(21)
    for _ in range(40):
        cx = x + rnd.randint(3, w - 3)
        cy = y + rnd.randint(3, int(h * 0.22) - 3)
        d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1],
                  fill=rnd.choice([(240, 240, 240), (200, 40, 50),
                                   (30, 90, 160), (240, 180, 30)]))
    # green pitch
    py0 = y + int(h * 0.22)
    vgrad(d, (x, py0, x + w, y + h), (60, 150, 80), (40, 120, 60))
    for i in range(4):
        lx = x + int(w * (0.20 + i * 0.20))
        d.line([(lx, py0), (lx, y + h)], fill=(255, 255, 255), width=1)
    # H-shaped goal posts, centre
    gx = x + int(w * 0.50)
    gy0 = py0 + int(h * 0.08)
    d.rectangle([gx - 14, gy0, gx - 12, y + h - int(h * 0.10)], fill=(255, 255, 255))
    d.rectangle([gx + 12, gy0, gx + 14, y + h - int(h * 0.10)], fill=(255, 255, 255))
    d.rectangle([gx - 14, gy0 + int(h * 0.22), gx + 14, gy0 + int(h * 0.22) + 3],
                fill=(255, 255, 255))
    # rugby ball on the grass
    bx, by = x + int(w * 0.30), y + int(h * 0.72)
    d.ellipse([bx - 12, by - 6, bx + 12, by + 6], fill=(120, 70, 30))
    d.line([(bx - 8, by - 3), (bx + 8, by + 3)], fill=(240, 240, 240), width=1)
    # players: black jerseys vs white jerseys
    for (ux, col) in [(0.62, (20, 20, 24)), (0.74, (245, 245, 240)),
                      (0.84, (20, 20, 24)), (0.20, (245, 245, 240))]:
        px = x + int(w * ux)
        py = y + int(h * 0.62)
        d.ellipse([px - 4, py - 12, px + 4, py - 4], fill=(60, 45, 35))
        d.rectangle([px - 4, py - 4, px + 4, py + 10], fill=col)
        d.rectangle([px - 3, py + 10, px - 1, py + 18], fill=(30, 30, 30))
        d.rectangle([px + 1, py + 10, px + 3, py + 18], fill=(30, 30, 30))


def s_ballot(d, x, y, w, h):
    """Ballot box + parliament: light sky, grey parliament building with
    columns, big dark-blue ballot box, paper going in, 65 / 130 board."""
    vgrad(d, (x, y, x + w, y + h), (214, 226, 238), (238, 236, 228))
    # parliament building, top
    bx0, bx1 = x + int(w * 0.10), x + int(w * 0.90)
    by0 = y + int(h * 0.10)
    d.rectangle([bx0, by0, bx1, y + int(h * 0.42)], fill=(200, 195, 180))
    d.polygon([(bx0, by0), (x + w // 2, y + int(h * 0.02)), (bx1, by0)],
              fill=(170, 162, 145))
    for cx in (0.22, 0.38, 0.54, 0.70, 0.84):
        px = x + int(w * cx)
        d.rectangle([px - 3, by0 + 4, px + 3, y + int(h * 0.42)], fill=(245, 242, 232))
    # ballot box, centre-front
    kx0, ky0 = x + int(w * 0.30), y + int(h * 0.48)
    kw, kh = int(w * 0.40), int(h * 0.34)
    d.rectangle([kx0, ky0, kx0 + kw, ky0 + kh], fill=(30, 60, 120))
    d.rectangle([kx0 - 4, ky0 - 6, kx0 + kw + 4, ky0], fill=(20, 40, 90))
    d.rectangle([kx0 + kw // 2 - 12, ky0 - 4, kx0 + kw // 2 + 12, ky0 - 1],
                fill=(10, 20, 50))
    # paper sliding into the slot
    d.polygon([(kx0 + kw // 2 - 8, ky0 - 20), (kx0 + kw // 2 + 8, ky0 - 20),
               (kx0 + kw // 2 + 6, ky0 - 4), (kx0 + kw // 2 - 6, ky0 - 4)],
              fill=(255, 255, 255), outline=(150, 150, 150))
    d.line([(kx0 + kw // 2 - 5, ky0 - 16), (kx0 + kw // 2 + 5, ky0 - 16)],
           fill=(120, 120, 120), width=1)
    # result board: 65 / 130
    rx0, ry0 = x + int(w * 0.72), y + int(h * 0.56)
    d.rectangle([rx0, ry0, rx0 + 52, ry0 + 18], fill=(255, 255, 255),
                outline=(30, 60, 120), width=2)
    d.text((rx0 + 4, ry0 + 4), "65 / 130", font=F(SANSB, 11), fill=(30, 60, 120))


def s_warehouse(d, x, y, w, h):
    """Amazon warehouse strike: grey warehouse with dock doors, workers
    with picket signs, stacked boxes."""
    vgrad(d, (x, y, x + w, y + h), (220, 224, 228), (200, 205, 210))
    # warehouse block
    bx0, bx1 = x + int(w * 0.06), x + int(w * 0.94)
    by0 = y + int(h * 0.16)
    d.rectangle([bx0, by0, bx1, y + int(h * 0.58)], fill=(150, 155, 160))
    d.polygon([(bx0, by0), (bx1, by0), (bx1 - 10, by0 - 10), (bx0 + 10, by0 - 10)],
              fill=(110, 115, 120))
    for i in range(3):
        dx0 = bx0 + 8 + i * int(w * 0.30)
        d.rectangle([dx0, y + int(h * 0.34), dx0 + int(w * 0.22), y + int(h * 0.58)],
                    fill=(90, 95, 100), outline=(60, 60, 60), width=1)
        for j in range(3):
            d.line([(dx0 + 4, y + int(h * (0.38 + j * 0.07))),
                    (dx0 + int(w * 0.22) - 4, y + int(h * (0.38 + j * 0.07)))],
                   fill=(60, 60, 60), width=1)
    # No brand text on the warehouse: the picket signs occupy the same
    # band and would cover it (proven in the first render). The card
    # headline already names Amazon.
    # ground + stacked boxes
    gy0 = y + int(h * 0.58)
    d.rectangle([x, gy0, x + w, y + h], fill=(120, 116, 108))
    for (cx0, cy0, col) in [(0.78, 0.60, (200, 150, 80)), (0.86, 0.60, (180, 130, 70)),
                            (0.82, 0.68, (200, 150, 80))]:
        d.rectangle([x + int(w * cx0), y + int(h * cy0), x + int(w * cx0) + 14,
                     y + int(h * cy0) + 10], fill=col, outline=(120, 90, 40), width=1)
    # picketers with signs
    for (ux, sign) in [(0.16, "STRIKE"), (0.38, "PAY"), (0.60, "STRIKE")]:
        px = x + int(w * ux)
        py = gy0 + int(h * 0.16)
        d.line([(px, py - 22), (px, py - 4)], fill=(60, 50, 40), width=2)
        sf = F(SANSB, 8)
        sw = int(sf.getlength(sign)) + 8
        d.rectangle([px - sw // 2, py - 34, px + sw // 2, py - 22],
                    fill=(255, 255, 255), outline=(164, 31, 34), width=1)
        d.text((px - sw // 2 + 4, py - 33), sign, font=sf, fill=(164, 31, 34))
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(60, 45, 35))
        d.rectangle([px - 4, py + 4, px + 4, py + 16], fill=(40, 40, 48))


def s_gas(d, x, y, w, h):
    """Gas plant: pale sky, silver storage tanks, pipe runs, flare stack
    with orange flame, small 20% board."""
    vgrad(d, (x, y, x + w, y + h), (214, 226, 238), (240, 236, 224))
    d.ellipse([x + int(w * 0.12) - 10, y + 5, x + int(w * 0.12) + 10, y + 25],
              fill=(255, 220, 120))
    # ground
    gy0 = y + int(h * 0.66)
    d.rectangle([x, gy0, x + w, y + h], fill=(140, 135, 125))
    # storage tanks
    for (tx, tw) in [(0.08, 0.22), (0.34, 0.18)]:
        px = x + int(w * tx)
        pw = int(w * tw)
        d.rectangle([px, y + int(h * 0.42), px + pw, gy0], fill=(200, 205, 210),
                    outline=(140, 145, 150), width=1)
        d.ellipse([px, y + int(h * 0.42) - 8, px + pw, y + int(h * 0.42) + 8],
                  fill=(220, 225, 230), outline=(140, 145, 150), width=1)
        d.line([(px + 4, y + int(h * 0.48)), (px + pw - 4, y + int(h * 0.48))],
               fill=(160, 165, 170), width=1)
    # pipe runs
    d.rectangle([x + int(w * 0.56), y + int(h * 0.52), x + int(w * 0.88),
                 y + int(h * 0.52) + 6], fill=(120, 125, 130))
    d.rectangle([x + int(w * 0.56), y + int(h * 0.58), x + int(w * 0.88),
                 y + int(h * 0.58) + 5], fill=(140, 145, 150))
    # flare stack with flame
    fx = x + int(w * 0.86)
    d.rectangle([fx - 4, y + int(h * 0.14), fx + 4, gy0], fill=(90, 95, 100))
    starburst(d, fx, y + int(h * 0.12), 12, 5, 7, (255, 180, 60))
    starburst(d, fx, y + int(h * 0.12), 6, 3, 7, (255, 230, 120))
    d.ellipse([fx - 14, y + int(h * 0.06) - 4, fx - 4, y + int(h * 0.06) + 4],
              fill=(200, 200, 195))
    # 20% board
    bx0, by0 = x + int(w * 0.56), y + int(h * 0.30)
    d.rectangle([bx0, by0, bx0 + 44, by0 + 14], fill=(255, 255, 255),
                outline=(30, 90, 40), width=1)
    d.text((bx0 + 4, by0 + 2), "UP TO 20%", font=F(SANSB, 9), fill=(30, 90, 40))

# ---------------------------------------------------------------- data
# Regions: (name, colour, count) - counts must sum to 23.
REGIONS = [
    ("ASIA-PACIFIC", (46, 125, 107), 12),
    ("EUROPE", (31, 78, 121), 6),
    ("MIDDLE EAST", (179, 49, 42), 2),
    ("N. AMERICA", (46, 125, 50), 1),
    ("AFRICA", (123, 90, 42), 1),
    ("GLOBAL", (85, 85, 85), 1),
]
RCOL = {name: col for name, col, _ in REGIONS}

LEADS = [
    dict(n=1, region="N. AMERICA", place="NEW YORK", status="CONFIRMED",
         scene="blackfriday",
         head="Black Friday 2026 is live: AirPods Pro 3 at $149",
         body="Black Friday opens with 148 deals tracked: 65-inch TVs from "
              "$228, MacBook Air M5 at $1,049.",
         why="First read on holiday spending.",
         source="TRADINGVIEW · CNN", pin=(-74, 40.7)),
    dict(n=2, region="AFRICA", place="SUDAN", status="OFFICIAL",
         scene="hunger",
         head="UN: famine risk rising in 16 hunger hotspots",
         body="FAO and WFP warn Sudan, South Sudan, Somalia, N. Nigeria "
              "and Yemen face the worst outlook.",
         why="Sharpest fall in the UN list.",
         source="REUTERS · FAO/WFP", pin=(30, 13)),
    dict(n=3, region="EUROPE", place="LUDZA, LATVIA", status="OFFICIAL",
         scene="latvia",
         head="Drone briefly violates Latvian airspace; NATO jets scramble",
         body="A drone enters Latvian airspace near Ludza; NATO jets and an "
              "interceptor drone respond.",
         why="Latest NATO flank incursion.",
         source="REUTERS", pin=(27.7, 56.5)),
]

MIDS = [
    dict(n=4, region="MIDDLE EAST", place="ANKARA", status="OFFICIAL",
         scene="pact",
         head="Erdogan completes ratification of Mecca defence pact",
         body="Turkey completes the pact with Pakistan and Saudi Arabia, "
              "signed in Mecca.",
         source="REUTERS", pin=(32.9, 39.9)),
    dict(n=5, region="EUROPE", place="BRUSSELS", status="REPORTED",
         scene="summit",
         head="EU summit ends with no deal on budget or Ukraine loan",
         body="Leaders leave budget and Ukraine loan undecided; 24 of 27 "
              "backed the loan plan.",
         source="EURONEWS · DW", pin=(4.35, 50.85)),
    dict(n=6, region="ASIA-PACIFIC", place="HANOI", status="OFFICIAL",
         scene="port",
         head="CPTPP opens talks with UAE, Indonesia, Philippines",
         body="Trade pact starts talks with three applicants in Hanoi - its "
              "biggest expansion yet.",
         source="REUTERS", pin=(105.85, 21.03)),
    dict(n=7, region="EUROPE", place="MARSEILLE", status="CONFIRMED",
         scene="stadium",
         head="France, Bulgaria condemn Marseille fan violence",
         body="Clashes before Marseille-Levski leave 11 injured; Macron and "
              "Radev condemn the violence.",
         source="REUTERS", pin=(5.37, 43.3)),
    dict(n=8, region="ASIA-PACIFIC", place="EAST SEA", status="OFFICIAL",
         scene="boat",
         head="South Korea repatriates six North Koreans",
         body="Six crew found drifting on 3 November are sent home by sea; "
              "a seventh chose to stay.",
         source="REUTERS", pin=(129.5, 38)),
    dict(n=9, region="EUROPE", place="LONDON", status="OFFICIAL",
         scene="rugby",
         head="Jordie Barrett to captain All Blacks for first time vs England",
         body="Jordie Barrett leads New Zealand at Twickenham on Saturday - "
              "the third Barrett brother to captain the side; Scott starts "
              "in the second row, Beauden on the bench.",
         source="RUGBY.COM.AU", pin=(-0.1, 51.5)),
    dict(n=10, region="ASIA-PACIFIC", place="WELLINGTON", status="OFFICIAL",
         scene="ballot",
         head="NZ final results: coalition holds 65 of 130 seats",
         body="National 40, ACT 13, NZ First 12; Labour 36, Greens 17, "
              "Opportunity 7, Maori 5.",
         source="ELECTORAL COMMISSION", pin=(174.8, -41.3)),
    dict(n=11, region="EUROPE", place="GERMANY", status="REPORTED",
         scene="warehouse",
         head="Amazon workers strike at 11 German sites",
         body="Ver.di calls the walkout as 'Make Amazon Pay' runs in 20-plus "
              "countries to Cyber Monday.",
         source="VER.DI · UNI GLOBAL", pin=(7.5, 51.5)),
    dict(n=12, region="ASIA-PACIFIC", place="CANBERRA", status="OFFICIAL",
         scene="gas",
         head="Australia passes first national gas reservation scheme",
         body="LNG exporters must reserve up to 20% for the home market "
              "from 2028; WA is exempt.",
         source="REUTERS", pin=(149.1, -35.3)),
]

ALSO = [
    (13, "MIDDLE EAST", "Iran warns on foreign military in Gulf", "Reuters", "DEFENCE"),
    (14, "GLOBAL", "Shares steady; dollar eyes monthly gain", "Reuters", "MARKETS"),
    (15, "ASIA-PACIFIC", "Flinders Island fire burns 15,300 ha", "AAP", "FIRE"),
    (16, "ASIA-PACIFIC", "Indonesia M4.6 quake off Tobelo", "USGS", "QUAKE"),
    (17, "ASIA-PACIFIC", "Thailand floods: 650,000 await relief", "Bangkok Post", "FLOODS"),
    (18, "ASIA-PACIFIC", "Consumer NZ: most deals genuine", "Consumer NZ", "RETAIL"),
    (19, "ASIA-PACIFIC", "Thailand, Myanmar unveil river plan", "The Nation", "ENVIRONMENT"),
    (20, "ASIA-PACIFIC", "Brands shift $254m orders to India", "Reuters", "TRADE"),
    (21, "ASIA-PACIFIC", "West Java mine: 13 bodies identified", "CNN Indonesia", "DISASTER"),
    (22, "ASIA-PACIFIC", "S Korea exports seen fastest in 50+ yrs", "Reuters", "ECONOMY"),
    (23, "EUROPE", "Spain pitches pledges before vote", "Reuters", "ELECTIONS"),
]

STATS = [
    ("16", "hunger hotspots at famine risk"),
    ("$254m", "orders shifted Bangladesh to India"),
    ("65/130", "seats for NZ's coalition"),
    ("15,300 ha", "burned in Flinders Island fire"),
    ("6", "North Koreans repatriated"),
    ("$149", "AirPods Pro 3, Black Friday"),
]

TIMELINE = [
    ("01:00", "NZ results: coalition 65/130"),
    ("04:17", "M4.6 quake off Tobelo"),
    ("04:44", "Seoul repatriates six North Koreans"),
    ("05:34", "Black Friday deals go live"),
    ("07:51", "Marseille violence condemned"),
    ("09:25", "CPTPP talks open in Hanoi"),
]

DATECHECK = [
    ("Kuwait drone strike", "26 Nov"),
    ("UK migration 77,000", "26 Nov"),
    ("Gukesh Game 3 draw", "26 Nov"),
    ("Macy's postponement announced", "25 Nov"),
    ("Ebola 12,021 cases", "26 Nov"),
    ("Riyadh missile intercepts", "26 Nov"),
    ("Trump GDP probe", "26 Nov"),
    ("ECB de Cos pick", "26 Nov"),
    ("INTERPOL operation", "26 Nov"),
    ("DCA flight groundings", "26 Nov"),
    ("Kim nuclear vow", "26 Nov"),
    ("Iraq border crossings closed", "26 Nov"),
]
NOTYET = ("Not yet: Macy's 100th parade (Sat 28 Nov) · Canada Bill 21 ruling "
          "(09:45 ET Fri) · Barrett's first match as captain (Sat 28 Nov) · "
          "Spain votes (Sun 29 Nov)")

SCENES = {"blackfriday": s_blackfriday, "hunger": s_hunger, "latvia": s_latvia,
          "pact": s_pact, "summit": s_summit, "port": s_port,
          "stadium": s_stadium, "boat": s_boat, "rugby": s_rugby,
          "ballot": s_ballot, "warehouse": s_warehouse, "gas": s_gas}

# Simplified continent outlines (lon, lat), equirectangular. Drawn with a
# true lon/lat -> x/y transform (lon -170..190, lat 75..-55) so the map is
# a FULL WORLD map: every continent visible at the right relative size,
# never a Europe zoom. v4's map squished Asia/Australia at the right edge.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54),
     (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
     (-97, 16), (-92, 15), (-86, 12), (-83, 9), (-79, 9), (-81, 13),
     (-84, 16), (-87, 21), (-90, 21), (-91, 19), (-96, 19), (-97, 26),
     (-93, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32), (-76, 35),
     (-74, 40), (-70, 42), (-68, 45), (-65, 44), (-60, 47), (-55, 47),
     (-60, 52), (-65, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66),
     (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71),
     (-165, 68), (-168, 66)],
    # Greenland
    [(-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-25, 76),
     (-35, 76), (-45, 74), (-55, 70), (-58, 64), (-53, 60), (-45, 60)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50),
     (-70, -54), (-66, -55), (-68, -50), (-65, -45), (-62, -41),
     (-58, -34), (-52, -32), (-48, -28), (-41, -23), (-39, -17),
     (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-55, 5),
     (-60, 8), (-65, 10), (-70, 11), (-75, 10), (-79, 9)],
    # Europe (mainland)
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-1, 49),
     (2, 51), (5, 53), (8, 57), (8, 58), (12, 56), (18, 56), (21, 55),
     (21, 58), (24, 59), (24, 62), (28, 66), (30, 70), (40, 68), (44, 68),
     (48, 66), (44, 60), (40, 55), (38, 50), (35, 45), (30, 45), (28, 44),
     (23, 40), (19, 42), (16, 44), (12, 44), (8, 44), (3, 43), (0, 40),
     (-2, 37), (-6, 36), (-10, 36)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-5, 50)],
    # Africa
    [(-17, 15), (-16, 20), (-15, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (25, 32), (30, 31), (32, 31), (34, 28),
     (35, 23), (37, 18), (39, 15), (43, 11), (48, 11), (51, 12), (51, 10),
     (48, 5), (42, -1), (40, -10), (40, -15), (36, -18), (35, -22),
     (32, -26), (28, -33), (20, -35), (17, -32), (14, -22), (12, -18),
     (12, -10), (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 15)],
    # Asia: north coast east, Pacific coast south, south coast west,
    # up through the Caucasus back to the north coast.
    [(40, 68), (48, 66), (55, 68), (65, 69), (75, 72), (90, 75), (105, 77),
     (120, 73), (135, 72), (150, 70), (162, 66), (170, 66), (178, 65),
     (170, 60), (162, 58), (158, 52), (150, 59), (142, 55), (140, 50),
     (135, 45), (130, 42), (127, 40), (126, 38), (122, 38), (120, 32),
     (118, 25), (110, 20), (108, 15), (105, 10), (103, 8), (100, 7),
     (98, 10), (95, 16), (92, 21), (89, 22), (86, 20), (80, 15), (80, 8),
     (77, 8), (75, 15), (72, 20), (68, 23), (66, 25), (61, 25), (57, 26),
     (54, 26), (52, 28), (50, 29), (48, 30), (44, 29), (40, 30), (38, 33),
     (35, 36), (30, 36), (30, 42), (28, 45), (30, 48), (32, 52), (35, 55),
     (38, 60), (40, 68)],
    # Australia
    [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
     (118, -20), (113, -22)],
]

# Map pins: story n -> (lon, lat, label, label dx, label dy). Positions
# are TRUE lon/lat except three nudges, marked *: Brussels is raised
# and Dortmund shifted east/down so the six Europe pins (London,
# Brussels, Dortmund, Marseille, Ludza, Ankara) do not merge into one
# blob on a world map - each circle stays readable. All pin numbers are
# drawn AFTER all pin circles so no number is ever covered, and labels
# fan out in different directions with leader lines.
MAP_PINS = {
    1: (-74.0, 40.7, "New York", 10, -12),
    2: (30.0, 13.0, "Sudan", 10, 2),
    3: (27.7, 56.5, "Ludza", 10, -12),
    4: (32.9, 39.9, "Ankara", 10, 6),
    5: (4.35, 55.5, "Brussels", -20, -22),  # * nudged north (true 50.85)
    6: (105.85, 21.03, "Hanoi", 10, -12),
    7: (5.37, 41.0, "Marseille", -58, 8),   # * nudged south (true 43.3)
    8: (129.5, 38.0, "East Sea", 10, -12),
    9: (-0.1, 51.5, "London", -46, -12),
    10: (174.8, -41.3, "Wellington", -62, 2),
    11: (11.0, 48.0, "Dortmund", 10, 2),    # * nudged east (true 7.5, 51.5)
    12: (149.1, -35.3, "Canberra", 10, -13),
}

# Small dots for ALSO stories 13-23 (lon, lat).
ALSO_DOTS = {
    13: (51.5, 26.5), 14: (139.7, 35.7), 15: (148, -40.1), 16: (128, 1.7),
    17: (100.5, 13.75), 18: (174.8, -41.3), 19: (100.5, 13.75),
    20: (90.4, 23.8), 21: (106.8, -6.6), 22: (127, 37.5), 23: (-3.7, 40.4),
}


def draw_map(img, x, y, w, h, pins, dots=None):
    """Full-world story locator on a DARK navy ocean (top-1 pattern):
    subtle grid + dots, pale continents in TRUE equirectangular
    positions (lon -170..190, lat 75..-55), numbered pins 1-12 at true
    lon/lat, small dots for stories 13-23, ocean labels. All pin
    circles are drawn first, then ALL numbers, then labels, so a
    crowded Europe cluster never covers a number. Drawn into a temp
    buffer clipped to the frame."""
    buf = Image.new("RGB", (w, h), (16, 38, 64))
    d = ImageDraw.Draw(buf)
    # subtle graticule: grid lines + dots
    for gx in range(0, w, 41):
        d.line([(gx, 0), (gx, h)], fill=(30, 60, 100), width=1)
    for gy in range(0, h, 23):
        d.line([(0, gy), (w, gy)], fill=(30, 60, 100), width=1)
    for gx in range(8, w - 4, 12):
        for gy in range(6, h - 4, 12):
            d.ellipse([gx, gy, gx + 1, gy + 1], fill=(70, 110, 160))
    def px(lon, lat):
        return ((lon + 170) / 360.0 * w,
                (75 - lat) / 130.0 * h)
    for poly in CONTINENTS:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=(232, 226, 200),
                  outline=(160, 155, 140))
    # ocean labels
    of = F(SANSB, 9)
    for lab, (lon, lat) in (("ATLANTIC", (-38, 2)), ("PACIFIC", (-152, -18)),
                            ("INDIAN", (82, -32))):
        lx, ly = px(lon, lat)
        for hx, hy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            d.text((lx + hx, ly + hy), lab, font=of, fill=(16, 38, 64))
        d.text((lx, ly), lab, font=of, fill=(140, 170, 205))
    # small dots for ALSO stories 13-23 (drawn first, under the pins)
    if dots:
        for n, (lon, lat) in dots.items():
            cx, cy = px(lon, lat)
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(164, 31, 34),
                      outline=(255, 255, 255), width=1)
    # pins: circles first (all of them), then numbers, then labels.
    lf = F(SANSB, 8)
    centres = {}
    for n, (lon, lat, label, ldx, ldy) in pins:
        cx, cy = px(lon, lat)
        centres[n] = (int(cx), int(cy), label, ldx, ldy)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED,
                  outline=(255, 255, 255), width=1)
    for n, (cx, cy, label, ldx, ldy) in centres.items():
        f = F(SANSB, 8)
        t = str(n)
        d.text((cx - f.getlength(t) / 2, cy - 4), t, font=f, fill=(255, 255, 255))
    for n, (cx, cy, label, ldx, ldy) in centres.items():
        if label:
            lx = cx + ldx
            ly = cy + ldy
            lx = max(2, min(lx, w - int(lf.getlength(label)) - 2))
            ly = max(1, min(ly, h - 10))
            d.line([(cx, cy), (lx + (4 if ldx >= 0 else lf.getlength(label) - 4), ly + 4)],
                   fill=(200, 210, 220), width=1)
            # navy halo, then pale text: legible over ocean AND land
            for hx, hy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                d.text((lx + hx, ly + hy), label, font=lf, fill=(16, 38, 64))
            d.text((lx, ly), label, font=lf, fill=(255, 240, 200))
    img.paste(buf, (x, y))


# ---------------------------------------------------------------- layout
def build(variant=1):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 14
    CW = W - 2 * M

    # ---- masthead
    y = 10
    top = "THE WORLD IN ONE DAY"
    tf = F(SANSB, 17)
    tw = tracked(d, M, y, top, tf, INK, spacing=3)
    rf = F(SANSB, 13)
    rt = "23 STORIES  ·  6 REGIONS  ·  FIRST REPORTED FRI 27 NOV 2026"
    d.text((W - M - rf.getlength(rt), y + 2), rt, font=rf, fill=RED)
    y += 26
    d.line([(M, y), (W - M, y)], fill=INK, width=3)
    y += 8
    df = F(SERIFB, 44)
    date = "Friday 27 November 2026"
    d.text(((W - df.getlength(date)) / 2, y), date, font=df, fill=INK)
    y += 54
    deck = ("Black Friday is live  ·  UN warns of famine in 16 hotspots  ·  "
            "Drone violates Latvian airspace")
    d.text(((W - F(SERIFI, 15).getlength(deck)) / 2, y), deck,
           font=F(SERIFI, 15), fill=(50, 50, 50))
    y += 18
    d.line([(M, y), (W - M, y)], fill=INK, width=2)

    # ---- region pills (top-1 pattern: pill per region with its count)
    y += 6
    pill_h = 18
    px = M
    for name, col, c in REGIONS:
        t = f"{name} {c}"
        f = F(SANSB, 9)
        pw = int(f.getlength(t)) + 16
        d.rounded_rectangle([px, y, px + pw, y + pill_h], radius=9, fill=col)
        d.text((px + 8, y + 4), t, font=f, fill=(255, 255, 255))
        px += pw + 7
    y += pill_h + 6

    # ---- UTC strip: dark navy bar, 5 time beats (top-1 pattern)
    utc_h = 20
    d.rectangle([M, y, W - M, y + utc_h], fill=(16, 38, 64))
    d.text((M + 8, y + 4), "THE DAY IN UTC", font=F(SANSB, 10), fill=(255, 210, 90))
    ux = M + 118
    for t, ev in TIMELINE[:5]:
        tf = F(SANSB, 9)
        d.text((ux, y + 4), t, font=tf, fill=(255, 210, 90))
        ux += int(tf.getlength(t)) + 5
        ef = F(SANS, 9)
        d.text((ux, y + 4), ev, font=ef, fill=(235, 240, 245))
        ux += int(ef.getlength(ev)) + 16
    y += utc_h + 8

    # ---- 3 leads + right-column THE DAY IN NUMBERS panel (top-1 pattern)
    lead_scene_h = 108
    num_w = 190
    heroes_w = CW - num_w - 10
    colw = (heroes_w - 18) // 3
    lead_top = y
    lead_bottom = y
    for i, s in enumerate(LEADS):
        lx = M + i * (colw + 9)
        col = RCOL[s["region"]]
        num_badge(d, lx, y + 2, s["n"])
        d.text((lx + 26, y + 4), f"{s['place']}  ·  {s['region']}",
               font=F(SANSB, 10), fill=col)
        tag(d, lx + colw - 78, y + 2, s["status"],
            (30, 90, 40) if s["status"] in ("OFFICIAL", "CONFIRMED") else
            (150, 110, 20) if s["status"] == "REPORTED" else (120, 40, 90))
        sy = y + 26
        clip_scene(img, lx, sy, colw, lead_scene_h, SCENES[s["scene"]])
        d.rectangle([lx, sy, lx + colw, sy + lead_scene_h], outline=(120, 115, 105), width=1)
        hy = sy + lead_scene_h + 6
        hy = para(d, lx, hy, s["head"], F(SERIFB, 19), INK, colw, lh=20, max_lines=3)
        hy = para(d, lx, hy + 2, s["body"], F(SANS, 11), (45, 45, 45), colw,
                  lh=13, max_lines=2)
        hy = para(d, lx, hy + 3, "WHY IT MATTERS - " + s["why"],
                  F(SANSB, 10), (90, 30, 30), colw, lh=13, max_lines=1)
        d.text((lx, hy + 3), "SOURCE: " + s["source"], font=F(SANS, 9), fill=GREY)
        lead_bottom = max(lead_bottom, hy + 16)
    # numbers panel: dark navy, gold heading, 6 big white numerals.
    # Stats are spread over EVEN slots inside the panel height, so all
    # six always fit (v5 first render overflowed stats 5-6 off the panel).
    nx0 = M + heroes_w + 10
    d.rectangle([nx0, lead_top, nx0 + num_w, lead_bottom], fill=(16, 38, 64))
    d.text((nx0 + 10, lead_top + 8), "THE DAY IN NUMBERS",
           font=F(SANSB, 11), fill=(255, 210, 90))
    slot = (lead_bottom - lead_top - 30) / 6
    for i, (num, lab) in enumerate(STATS):
        sy = lead_top + 30 + i * slot
        d.text((nx0 + 10, sy), num, font=F(SERIFB, 18), fill=(255, 255, 255))
        d.text((nx0 + 10, sy + 21), lab, font=F(SANS, 9), fill=(210, 220, 230))
        if i < 5:
            d.line([(nx0 + 10, sy + slot - 2), (nx0 + num_w - 10, sy + slot - 2)],
                   fill=(60, 90, 130), width=1)
    y = lead_bottom
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- mid grid: 9 stories, 5 cols x 2 rows; 10th cell is HOW WE CHECKED
    y += 6
    mid_scene_h = 56
    mcw = (CW - 4 * 8) // 5
    mrow_h = 142
    for ri in range(2):
        for ci in range(5):
            mx = M + ci * (mcw + 8)
            my = y + ri * (mrow_h + 8)
            if ri == 1 and ci == 4:
                # HOW WE CHECKED panel fills the 10th cell
                d.rectangle([mx, my, mx + mcw, my + mrow_h],
                            outline=(120, 115, 105), width=1)
                d.rectangle([mx, my, mx + mcw, my + 16], fill=RED)
                d.text((mx + 6, my + 3), "HOW WE CHECKED", font=F(SANSB, 10),
                       fill=(255, 255, 255))
                para(d, mx + 6, my + 22,
                     "Every story in this edition was first reported on Friday "
                     "27 November 2026, from primary sources only - Reuters, "
                     "AAP, USGS, Bangkok Post, Consumer NZ, ver.di, "
                     "rugby.com.au, TradingView. 26 November stories were "
                     "left out; see DATE CHECK below.",
                     F(SANS, 9), (45, 45, 45), mcw - 12, lh=11)
                continue
            s = MIDS[ri * 5 + ci]
            col = RCOL[s["region"]]
            num_badge(d, mx, my, s["n"], size=11, r=8)
            d.text((mx + 20, my + 2), s["place"], font=F(SANSB, 8), fill=col)
            tag(d, mx + mcw - 62, my, s["status"],
                (30, 90, 40) if s["status"] in ("OFFICIAL", "CONFIRMED") else
                (150, 110, 20) if s["status"] == "REPORTED" else (120, 40, 90),
                size=7, h=12)
            sy = my + 18
            clip_scene(img, mx, sy, mcw, mid_scene_h, SCENES[s["scene"]])
            d.rectangle([mx, sy, mx + mcw, sy + mid_scene_h],
                        outline=(120, 115, 105), width=1)
            hy = sy + mid_scene_h + 4
            hy = para(d, mx, hy, s["head"], F(SERIFB, 13), INK, mcw, lh=15, max_lines=2)
            hy = para(d, mx, hy + 1, s["body"], F(SANS, 9), (45, 45, 45), mcw,
                      lh=12, max_lines=2)
            d.text((mx, hy + 1), "SOURCE: " + s["source"], font=F(SANS, 8), fill=GREY)
    y = y + 2 * mrow_h + 8 + 2
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- bottom split: ALSO list (left, 2 cols, legible type) + full-world
    # map (right) — top-1 pattern. Map height 160 keeps the true
    # equirectangular aspect (468 wide x 160 tall ~ 360:130 lon/lat).
    y += 6
    also_w = 520
    map_w = CW - also_w - 8
    map_h = 168
    d.text((M, y), "ALSO ON FRIDAY — 11 MORE STORIES",
           font=F(SANSB, 11), fill=INK)
    d.text((M + also_w + 8, y), "WHERE IT HAPPENED  —  1–12 PINNED · 13–23 DOTTED",
           font=F(SANSB, 11), fill=INK)
    y += 16
    bot_top = y
    pins = [(s["n"], MAP_PINS[s["n"]]) for s in LEADS + MIDS]
    draw_map(img, M + also_w + 8, y, map_w, map_h, pins, dots=ALSO_DOTS)
    d.rectangle([M + also_w + 8, y, M + also_w + 8 + map_w, y + map_h],
                outline=(120, 115, 105), width=1)
    # ALSO list: 2 columns, 6 rows, 26px pitch. Each item is TWO lines:
    # 11px headline (full width, no truncation at this length) + 8px
    # grey source underneath, so the list stays legible AND sourced.
    ncols = 2
    colw_a = also_w // ncols
    per_col = (len(ALSO) + ncols - 1) // ncols
    for ci in range(ncols):
        cx = M + ci * colw_a
        cwid = colw_a - 10
        for j, (n, region, head, src, field) in enumerate(
                ALSO[ci * per_col:(ci + 1) * per_col]):
            ly = y + 4 + j * 26
            hf = F(SANSB, 11)
            htxt = head
            while hf.getlength(htxt) > cwid - 22 and len(htxt) > 4:
                htxt = htxt[:-2]
            if hf.getlength(head) > cwid - 22:
                htxt = htxt + "…"
            d.text((cx, ly), f"{n}.", font=F(SANSB, 11), fill=RCOL[region])
            d.text((cx + 20, ly), htxt, font=hf, fill=INK)
            d.text((cx + 20, ly + 12), src, font=F(SANS, 8), fill=GREY)
    y = bot_top + map_h + 4
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- date check, 3 columns
    y += 4
    d.text((M, y), "DATE CHECK — THESE ARE NOT 27 NOVEMBER",
           font=F(SANSB, 11), fill=RED)
    d.text((W - M - F(SANS, 9).getlength(NOTYET), y), NOTYET,
           font=F(SANS, 9), fill=(90, 30, 30))
    y += 12
    for i, (ev, when) in enumerate(DATECHECK):
        cx = M + (i % 3) * (CW // 3)
        cy = y + (i // 3) * 11
        d.text((cx, cy), "x  " + ev, font=F(SANS, 10), fill=(70, 70, 70))
        d.text((cx + CW // 3 - 92, cy), "- " + when, font=F(SANS, 10), fill=RED)
    y += ((len(DATECHECK) + 2) // 3) * 11 + 4
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- footer
    y += 1
    d.text((M, y), "Every story here happened or was first reported on Friday 27 November 2026. "
                   "Sources named on each story.",
           font=F(SANS, 10), fill=(50, 50, 50))
    y += 9
    d.text((M, y), "HOW SURE:  OFFICIAL = the authority's own word  ·  CONFIRMED = two or more "
                   "major outlets  ·  REPORTED = one outlet  ·  CLAIM = one side's account, unverified",
           font=F(SANS, 9), fill=GREY)
    print("DEBUG final y:", y + 11, "canvas:", H)
    return img


def main():
    variant = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    out = sys.argv[2] if len(sys.argv) > 2 else f"entry-v{variant}.png"
    img = build(variant)
    img.save(out, optimize=True)
    print(f"wrote {out}: {img.size}, {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
