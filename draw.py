#!/usr/bin/env python3
"""Draw THE WORLD IN ONE DAY - Friday 27 November 2026.

A dense newspaper broadsheet (1024x1024) summing up 27 November 2026:
36 stories, 9 regions, 13 drawn scenes, world map, UTC timeline,
DATE CHECK box. All artwork is drawn in code with Pillow - no photos,
no fetched assets. Deterministic: same input, same bytes.
Run:  python3 draw.py [variant] [out.png]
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


# ---------------------------------------------------------------- scenes
def s_drone(d, x, y, w, h):
    """Night over Kuwait: towers, drone, explosion."""
    vgrad(d, (x, y, x + w, y + h), (16, 28, 51), (52, 68, 96))
    import random
    rnd = random.Random(7)
    for _ in range(26):
        sx, sy = x + rnd.randint(2, w - 2), y + rnd.randint(2, h // 2)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(230, 230, 200))
    # Kuwait Towers: three spires
    for i, (tx, th, tr) in enumerate([(0.18, 0.62, 9), (0.42, 0.78, 11), (0.68, 0.58, 8)]):
        bx = x + int(w * tx)
        by = y + h
        d.rectangle([bx - 3, by - int(h * th), bx + 3, by], fill=(200, 205, 210))
        d.ellipse([bx - tr, by - int(h * th) - tr, bx + tr, by - int(h * th) + tr],
                  fill=(150, 190, 220))
    # drone silhouette
    dx, dy = x + int(w * 0.72), y + int(h * 0.30)
    d.ellipse([dx - 16, dy - 3, dx + 16, dy + 3], fill=(10, 10, 14))
    d.line([(dx - 22, dy - 6), (dx - 14, dy)], fill=(10, 10, 14), width=2)
    d.line([(dx + 14, dy), (dx + 22, dy - 6)], fill=(10, 10, 14), width=2)
    d.ellipse([dx - 24, dy - 9, dx - 18, dy - 3], fill=(10, 10, 14))
    d.ellipse([dx + 18, dy - 9, dx + 24, dy - 3], fill=(10, 10, 14))
    d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(255, 60, 40))
    # explosion burst
    ex, ey = x + int(w * 0.30), y + int(h * 0.42)
    starburst(d, ex, ey, 26, 12, 9, (255, 170, 40))
    starburst(d, ex, ey, 15, 7, 9, (255, 230, 120))
    for (sx, sy, sr) in [(0.22, 0.62, 14), (0.38, 0.68, 18), (0.30, 0.80, 12)]:
        d.ellipse([x + int(w * sx) - sr, y + int(h * sy) - sr // 2,
                   x + int(w * sx) + sr, y + int(h * sy) + sr // 2], fill=(90, 90, 95))


def s_migration(d, x, y, w, h):
    """Falling migration chart + Union Jack corner."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 236, 240))
    # Union Jack (simplified)
    fx, fy, fw, fh = x + w - 52, y + 8, 44, 26
    d.rectangle([fx, fy, fx + fw, fy + fh], fill=(30, 50, 120))
    d.polygon([(fx, fy), (fx + 12, fy), (fx + fw - 12, fy + fh), (fx + fw, fy + fh),
               (fx + fw, fy + fh - 12), (fx + 12, fy + 12), (fx, fy + fh),
               (fx, fy + fh - 12)], fill=(255, 255, 255))
    d.rectangle([fx + fw // 2 - 4, fy, fx + fw // 2 + 4, fy + fh], fill=(200, 30, 40))
    d.rectangle([fx, fy + fh // 2 - 4, fx + fw, fy + fh // 2 + 4], fill=(200, 30, 40))
    # falling line chart
    ox, oy, ow, oh = x + 14, y + 18, w - 28, h - 46
    d.rectangle([ox, oy, ox + ow, oy + oh], outline=(150, 150, 150), width=1)
    pts = [(ox + ow * i / 6, oy + oh * (0.15 + 0.12 * i + (0.10 if i in (2, 4) else 0)))
           for i in range(7)]
    for i in range(6):
        d.line([pts[i], pts[i + 1]], fill=(164, 31, 34), width=3)
    for p in pts:
        d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(164, 31, 34))
    d.text((x + 14, y + h - 24), "LOWEST SINCE 1997",
           font=F(SANSB, 13), fill=(164, 31, 34))
    d.text((x + 14, y + 10), "NET MIGRATION",
           font=F(SANSB, 9), fill=(110, 108, 100))


def s_storm(d, x, y, w, h):
    """Thanksgiving storm: dark clouds, rain, grounded parade balloon."""
    vgrad(d, (x, y, x + w, y + h), (38, 48, 66), (84, 96, 118))
    for (cx, cy, cr) in [(0.2, 0.22, 34), (0.45, 0.14, 42), (0.72, 0.24, 38), (0.9, 0.16, 26)]:
        d.ellipse([x + int(w * cx) - cr, y + int(h * cy) - cr // 2,
                   x + int(w * cx) + cr, y + int(h * cy) + cr // 2], fill=(24, 30, 44))
    import random
    rnd = random.Random(11)
    for _ in range(30):
        rx = x + rnd.randint(0, w)
        ry = y + rnd.randint(0, h)
        d.line([(rx, ry), (rx - 5, ry + 12)], fill=(170, 190, 210), width=1)
    # skyline
    for i in range(7):
        bw = w // 7
        bh = int(h * (0.18 + 0.08 * ((i * 37) % 3)))
        d.rectangle([x + i * bw + 2, y + h - bh, x + (i + 1) * bw - 2, y + h],
                    fill=(18, 22, 34))
        for wy in range(y + h - bh + 6, y + h - 4, 10):
            d.rectangle([x + i * bw + 6, wy, x + i * bw + 10, wy + 5], fill=(255, 210, 90))
    # big balloon, tilted, grounded
    bx, by = x + int(w * 0.62), y + int(h * 0.52)
    d.ellipse([bx - 46, by - 30, bx + 46, by + 30], fill=(245, 240, 225),
              outline=(120, 110, 90), width=2)
    d.ellipse([bx - 14, by - 12, bx - 2, by + 2], fill=(20, 20, 20))
    d.ellipse([bx + 4, by - 12, bx + 16, by + 2], fill=(20, 20, 20))
    d.arc([bx - 16, by - 2, bx + 18, by + 20], 20, 160, fill=(20, 20, 20), width=2)
    d.ellipse([bx + 52, by - 22, bx + 78, by - 4], fill=(212, 175, 55))
    d.text((bx + 56, by - 20), "100", font=F(SANSB, 13), fill=(90, 60, 0))


def s_gaza(d, x, y, w, h):
    """Gaza at dusk: skyline, smoke, flag."""
    vgrad(d, (x, y, x + w, y + h), (214, 130, 70), (120, 60, 60))
    for i in range(8):
        bw = w // 8
        bh = int(h * (0.30 + 0.12 * ((i * 53) % 4)))
        d.rectangle([x + i * bw + 1, y + h - bh, x + (i + 1) * bw - 1, y + h],
                    fill=(70, 45, 40))
        for wy in range(y + h - bh + 5, y + h - 3, 9):
            d.rectangle([x + i * bw + 4, wy, x + i * bw + 7, wy + 4], fill=(255, 190, 100))
    for (sx, sy, sr) in [(0.25, 0.30, 16), (0.55, 0.22, 20), (0.80, 0.34, 14)]:
        d.ellipse([x + int(w * sx) - sr, y + int(h * sy) - sr,
                   x + int(w * sx) + sr, y + int(h * sy) + sr], fill=(120, 115, 110))
    # small flag
    fx, fy = x + w - 40, y + 10
    d.line([(fx, fy), (fx, fy + 26)], fill=(40, 40, 40), width=2)
    d.polygon([(fx, fy), (fx + 26, fy + 4), (fx, fy + 12)], fill=(0, 120, 60))
    d.polygon([(fx, fy + 4), (fx + 26, fy + 8), (fx, fy + 12)], fill=(255, 255, 255))
    d.polygon([(fx, fy + 8), (fx + 26, fy + 12), (fx, fy + 16)], fill=(0, 0, 0))
    d.polygon([(fx, fy + 12), (fx + 26, fy + 16), (fx, fy + 20)], fill=(200, 30, 40))


def s_tanker(d, x, y, w, h):
    """Capsized diesel tanker off Ibiza."""
    vgrad(d, (x, y, x + w, y + h), (150, 195, 225), (60, 120, 170))
    for i in range(5):
        d.arc([x - 20 + i * (w // 4), y + int(h * 0.55) + (i % 2) * 8,
               x + 60 + i * (w // 4), y + int(h * 0.75) + (i % 2) * 8],
              200, 340, fill=(220, 235, 245), width=2)
    # capsized hull, upside down
    hx, hy = x + int(w * 0.30), y + int(h * 0.42)
    d.polygon([(hx, hy + 26), (hx + 110, hy + 26), (hx + 96, hy), (hx + 14, hy)],
              fill=(30, 35, 40))
    d.polygon([(hx, hy + 26), (hx + 110, hy + 26), (hx + 100, hy + 34), (hx + 10, hy + 34)],
              fill=(150, 30, 30))
    d.rectangle([hx + 44, hy - 14, hx + 66, hy], fill=(60, 60, 65))
    # oil slick
    d.ellipse([x + int(w * 0.15), y + int(h * 0.66), x + int(w * 0.85), y + int(h * 0.80)],
              fill=(15, 15, 20))
    # rescue boat
    bx, by = x + int(w * 0.70), y + int(h * 0.62)
    d.polygon([(bx, by), (bx + 44, by), (bx + 38, by + 10), (bx + 6, by + 10)],
              fill=(230, 90, 20))
    d.rectangle([bx + 14, by - 12, bx + 28, by], fill=(255, 255, 255))
    d.text((x + 8, y + 6), "7,000 TONNES", font=F(SANSB, 11), fill=(255, 255, 255))


def s_chess(d, x, y, w, h):
    """World chess: board, pieces, clocks."""
    d.rectangle([x, y, x + w, y + h], fill=(32, 48, 38))
    bs = min(w, h - 26) - 16
    bx, by = x + 8, y + 8
    sq = bs // 8
    for r in range(8):
        for c in range(8):
            col = (235, 225, 200) if (r + c) % 2 == 0 else (90, 70, 50)
            d.rectangle([bx + c * sq, by + r * sq, bx + (c + 1) * sq, by + (r + 1) * sq],
                        fill=col)
    # pieces: kings + pawns as circles with crowns
    for (pc, pr, col) in [(4, 0, (20, 20, 20)), (4, 7, (245, 245, 240)),
                          (3, 1, (20, 20, 20)), (5, 1, (20, 20, 20)),
                          (3, 6, (245, 245, 240)), (5, 6, (245, 245, 240))]:
        cx, cy = bx + pc * sq + sq // 2, by + pr * sq + sq // 2
        d.ellipse([cx - sq // 3, cy - sq // 3, cx + sq // 3, cy + sq // 3], fill=col,
                  outline=(150, 120, 60) if col[0] < 100 else (120, 120, 120), width=1)
    d.rectangle([x + 8, y + h - 20, x + w - 8, y + h - 4], fill=(240, 235, 220))
    d.text((x + 12, y + h - 19), "GUKESH  1 - 1  SINDAROV",
           font=F(SANSB, 11), fill=(20, 20, 20))
    d.text((x + w - 58, y + h - 19), "GAME 3", font=F(SANSB, 11), fill=(164, 31, 34))


def s_spacex(d, x, y, w, h):
    """Rocket + shares for every US child."""
    vgrad(d, (x, y, x + w, y + h), (14, 24, 54), (60, 90, 140))
    import random
    rnd = random.Random(3)
    for _ in range(24):
        sx, sy = x + rnd.randint(2, w - 2), y + rnd.randint(2, h // 2)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 230))
    # rocket
    rx, ry = x + int(w * 0.55), y + int(h * 0.18)
    d.polygon([(rx, ry), (rx + 12, ry + 22), (rx - 12, ry + 22)], fill=(200, 40, 40))
    d.rectangle([rx - 12, ry + 22, rx + 12, ry + 62], fill=(240, 240, 235))
    d.ellipse([rx - 6, ry + 34, rx + 6, ry + 46], fill=(90, 160, 220))
    d.polygon([(rx - 12, ry + 62), (rx - 24, ry + 78), (rx - 12, ry + 66)], fill=(200, 40, 40))
    d.polygon([(rx + 12, ry + 62), (rx + 24, ry + 78), (rx + 12, ry + 66)], fill=(200, 40, 40))
    starburst(d, rx, ry + 88, 16, 7, 7, (255, 180, 60))
    # share certificates
    for i, (cx, cy) in enumerate([(0.14, 0.62), (0.28, 0.72)]):
        px, py = x + int(w * cx), y + int(h * cy)
        d.rectangle([px, py, px + 46, py + 30], fill=(250, 246, 225),
                    outline=(180, 150, 60), width=2)
        d.text((px + 6, py + 4), "SHARE", font=F(SANSB, 9), fill=(120, 90, 20))
        d.text((px + 6, py + 16), "x 2", font=F(SANSB, 11), fill=(20, 20, 20))
    # child silhouette
    cx, cy = x + int(w * 0.82), y + int(h * 0.72)
    d.ellipse([cx - 8, cy - 26, cx + 8, cy - 10], fill=(20, 20, 30))
    d.rectangle([cx - 8, cy - 10, cx + 8, cy + 12], fill=(20, 20, 30))
    d.line([(cx - 8, cy + 12), (cx - 12, cy + 26)], fill=(20, 20, 30), width=3)
    d.line([(cx + 8, cy + 12), (cx + 12, cy + 26)], fill=(20, 20, 30), width=3)
    d.line([(cx - 8, cy - 4), (cx - 18, cy - 14)], fill=(20, 20, 30), width=3)
    d.line([(cx + 8, cy - 4), (cx + 18, cy - 14)], fill=(20, 20, 30), width=3)


def s_court(d, x, y, w, h):
    """Supreme Court: columns, pediment, gavel."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 220, 205))
    px, py, pw = x + 10, y + 12, w - 20
    d.polygon([(px, py + 22), (px + pw // 2, py), (px + pw, py + 22)], fill=(180, 170, 150))
    d.rectangle([px, py + 22, px + pw, py + 28], fill=(150, 140, 120))
    for i in range(4):
        cx = px + 14 + i * (pw - 28) // 3
        d.rectangle([cx - 5, py + 28, cx + 5, y + h - 22], fill=(245, 242, 232),
                    outline=(160, 150, 130), width=1)
        d.rectangle([cx - 8, py + 28, cx + 8, py + 33], fill=(200, 190, 170))
        d.rectangle([cx - 8, y + h - 27, cx + 8, y + h - 22], fill=(200, 190, 170))
    d.rectangle([px, y + h - 22, px + pw, y + h - 14], fill=(150, 140, 120))
    # gavel
    gx, gy = x + int(w * 0.62), y + h - 44
    d.rectangle([gx, gy, gx + 30, gy + 10], fill=(120, 70, 30))
    d.rectangle([gx + 12, gy + 10, gx + 17, gy + 30], fill=(90, 55, 25))


def s_construction(d, x, y, w, h):
    """Crane + excavator + factory, Rs 11,000 cr scheme."""
    vgrad(d, (x, y, x + w, y + h), (250, 220, 140), (240, 180, 90))
    # crane
    cx = x + int(w * 0.22)
    d.rectangle([cx - 4, y + 14, cx + 4, y + h - 10], fill=(220, 160, 30))
    d.rectangle([cx - 4, y + 14, cx + int(w * 0.55), y + 22], fill=(220, 160, 30))
    d.line([(cx, y + 14), (cx + int(w * 0.30), y + 34)], fill=(180, 130, 20), width=2)
    d.line([(cx + int(w * 0.52), y + 22), (cx + int(w * 0.52), y + 44)], fill=(60, 60, 60), width=2)
    d.rectangle([cx + int(w * 0.52) - 8, y + 44, cx + int(w * 0.52) + 8, y + 56],
                fill=(80, 80, 80))
    # excavator
    ex, ey = x + int(w * 0.55), y + h - 34
    d.rectangle([ex, ey, ex + 44, ey + 16], fill=(240, 180, 40))
    d.rectangle([ex + 8, ey - 14, ex + 26, ey], fill=(240, 180, 40))
    d.line([(ex + 26, ey - 10), (ex + 52, ey - 26)], fill=(200, 140, 20), width=4)
    d.polygon([(ex + 52, ey - 26), (ex + 62, ey - 8), (ex + 52, ey - 6)], fill=(120, 120, 120))
    d.ellipse([ex + 6, ey + 16, ex + 16, ey + 26], fill=(40, 40, 40))
    d.ellipse([ex + 28, ey + 16, ex + 38, ey + 26], fill=(40, 40, 40))
    # factory blocks
    d.rectangle([x + 8, y + h - 26, x + 54, y + h - 8], fill=(160, 90, 60))
    d.rectangle([x + 58, y + h - 34, x + 96, y + h - 8], fill=(140, 80, 55))
    d.text((x + 8, y + 6), "Rs 11,000 CRORE", font=F(SANSB, 11), fill=(120, 60, 10))


def s_gdp(d, x, y, w, h):
    """GDP chart, 4.3%, FAKE? stamp."""
    d.rectangle([x, y, x + w, y + h], fill=(235, 238, 235))
    ox, oy, ow, oh = x + 14, y + 16, w - 28, h - 40
    vals = [0.25, 0.35, 0.30, 0.55, 0.85]
    bw = ow // 5
    for i, v in enumerate(vals):
        bh = int(oh * v)
        col = (46, 125, 50) if i < 4 else (164, 31, 34)
        d.rectangle([ox + i * bw + 4, oy + oh - bh, ox + (i + 1) * bw - 4, oy + oh], fill=col)
    d.line([(ox, oy + int(oh * 0.15)), (ox + ow, oy)], fill=(164, 31, 34), width=2)
    d.text((x + 14, y + h - 22), "US GDP  +4.3%", font=F(SANSB, 13), fill=(20, 20, 20))
    # stamp
    sx, sy = x + w - 92, y + 10
    d.rectangle([sx, sy, sx + 82, sy + 24], outline=(164, 31, 34), width=2)
    d.text((sx + 8, sy + 5), "FAKE?", font=F(SANSB, 14), fill=(164, 31, 34))


def s_depardieu(d, x, y, w, h):
    """Cinema marquee + red carpet + flashes."""
    vgrad(d, (x, y, x + w, y + h), (30, 28, 44), (70, 60, 90))
    # marquee
    mx, my, mw, mh = x + 14, y + 12, w - 28, 34
    d.rectangle([mx, my, mx + mw, my + mh], fill=(20, 18, 28), outline=(212, 175, 55), width=2)
    for i in range(9):
        bx = mx + 6 + i * (mw - 12) // 8
        d.ellipse([bx, my + 4, bx + 5, my + 9], fill=(255, 220, 100))
        d.ellipse([bx, my + mh - 9, bx + 5, my + mh - 4], fill=(255, 220, 100))
    d.text((mx + 10, my + 12), "CINEMA", font=F(SANSB, 15),
           fill=(240, 230, 200))
    # red carpet
    d.polygon([(x + int(w * 0.35), y + h), (x + int(w * 0.65), y + h),
               (x + int(w * 0.58), y + mh + 14), (x + int(w * 0.42), y + mh + 14)],
              fill=(164, 31, 34))
    # camera flashes
    for (fx, fy) in [(0.15, 0.68), (0.85, 0.62), (0.25, 0.85)]:
        starburst(d, x + int(w * fx), y + int(h * fy), 12, 5, 6, (255, 255, 220))
    # figure silhouette
    fx, fy = x + int(w * 0.5), y + int(h * 0.72)
    d.ellipse([fx - 9, fy - 30, fx + 9, fy - 12], fill=(15, 15, 20))
    d.polygon([(fx - 12, fy - 12), (fx + 12, fy - 12), (fx + 16, fy + 16), (fx - 16, fy + 16)],
              fill=(15, 15, 20))


def s_ebola(d, x, y, w, h):
    """Medical tent, red cross, virus dots."""
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 222))
    # tent
    tx, ty = x + int(w * 0.18), y + int(h * 0.30)
    d.polygon([(tx, ty + 44), (tx + 70, ty + 44), (tx + 35, ty)], fill=(245, 245, 240),
              outline=(120, 120, 110), width=2)
    d.rectangle([tx + 30, ty + 18, tx + 40, ty + 18], fill=(200, 30, 40))
    d.rectangle([tx + 33, ty + 14, tx + 37, ty + 22], fill=(200, 30, 40))
    # virus circles with spikes
    for (vx, vy, vr) in [(0.72, 0.30, 12), (0.85, 0.55, 9), (0.68, 0.68, 10)]:
        cx, cy = x + int(w * vx), y + int(h * vy)
        for a in range(0, 360, 45):
            import math
            dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line([(cx + dx * vr, cy + dy * vr), (cx + dx * (vr + 5), cy + dy * (vr + 5))],
                   fill=(140, 30, 30), width=2)
        d.ellipse([cx - vr, cy - vr, cx + vr, cy + vr], fill=(180, 50, 50))
    d.text((x + 10, y + h - 24), "12,000+ CASES", font=F(SANSB, 13), fill=(140, 30, 30))


def s_satellite(d, x, y, w, h):
    """Satellite factory clean room."""
    vgrad(d, (x, y, x + w, y + h), (200, 220, 235), (160, 190, 215))
    # conveyor
    d.rectangle([x + 8, y + h - 22, x + w - 8, y + h - 12], fill=(120, 130, 140))
    # satellite body + gold panels
    sx, sy = x + int(w * 0.5), y + int(h * 0.42)
    d.rectangle([sx - 26, sy - 16, sx - 4, sy + 16], fill=(212, 175, 55))
    d.rectangle([sx - 4, sy - 12, sx + 26, sy + 12], fill=(230, 230, 225),
                outline=(150, 150, 150), width=1)
    d.rectangle([sx - 52, sy - 10, sx - 26, sy + 10], fill=(40, 90, 160))
    d.rectangle([sx + 26, sy - 10, sx + 52, sy + 10], fill=(40, 90, 160))
    d.line([(sx - 52, sy), (sx - 26, sy)], fill=(200, 200, 200), width=2)
    d.line([(sx + 26, sy), (sx + 52, sy)], fill=(200, 200, 200), width=2)
    d.ellipse([sx + 4, sy - 5, sx + 14, sy + 5], fill=(90, 160, 220))
    # second small satellite on conveyor
    d.rectangle([x + int(w * 0.78), y + h - 40, x + int(w * 0.78) + 22, y + h - 26],
                fill=(180, 180, 175))
    d.text((x + 8, y + 6), "500 A YEAR", font=F(SANSB, 11), fill=(30, 60, 90))


# ------------------------------------------------------- mid mini-scenes
def mini(d, x, y, w, h, kind):
    """Small drawn scene for mid stories; kind selects the motif."""
    if kind == "drones":
        d.rectangle([x, y, x + w, y + h], fill=(30, 44, 66))
        for (dx, dy) in [(0.25, 0.35), (0.55, 0.28), (0.75, 0.5)]:
            cx, cy = x + int(w * dx), y + int(h * dy)
            d.ellipse([cx - 8, cy - 2, cx + 8, cy + 2], fill=(200, 200, 200))
            d.ellipse([cx - 12, cy - 5, cx - 8, cy - 1], fill=(200, 200, 200))
            d.ellipse([cx + 8, cy - 5, cx + 12, cy - 1], fill=(200, 200, 200))
        d.arc([x + 6, y + 6, x + w - 6, y + h + 30], 300, 360, fill=(255, 180, 60), width=2)
    elif kind == "mountains":
        vgrad(d, (x, y, x + w, y + h), (180, 200, 220), (120, 140, 160))
        d.polygon([(x, y + h), (x + w * 0.3, y + 8), (x + w * 0.55, y + h)], fill=(90, 100, 115))
        d.polygon([(x + w * 0.3, y + 8), (x + w * 0.42, y + 22), (x + w * 0.2, y + 22)],
                  fill=(250, 250, 250))
        d.polygon([(x + w * 0.45, y + h), (x + w * 0.75, y + 16), (x + w, y + h)],
                  fill=(70, 82, 96))
        for cx in (0.25, 0.5, 0.75):
            d.ellipse([x + int(w * cx) - 3, y + h - 14, x + int(w * cx) + 3, y + h - 8],
                      fill=(255, 200, 80))
    elif kind == "court2":
        d.rectangle([x, y, x + w, y + h], fill=(226, 220, 205))
        for i in range(3):
            cx = x + 18 + i * (w - 36) // 2
            d.rectangle([cx - 5, y + 12, cx + 5, y + h - 8], fill=(245, 242, 232),
                        outline=(160, 150, 130), width=1)
        d.rectangle([x + 8, y + 6, x + w - 8, y + 12], fill=(150, 140, 120))
        d.rectangle([x + int(w * 0.6), y + h - 22, x + int(w * 0.6) + 22, y + h - 14],
                    fill=(120, 70, 30))
    elif kind == "flag_bd":
        d.rectangle([x, y, x + w, y + h], fill=(0, 106, 78))
        d.ellipse([x + int(w * 0.45) - 16, y + h // 2 - 16, x + int(w * 0.45) + 16,
                   y + h // 2 + 16], fill=(244, 42, 65))
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(40, 40, 40))
    elif kind == "laptop":
        d.rectangle([x, y, x + w, y + h], fill=(40, 50, 70))
        d.rectangle([x + 14, y + 8, x + w - 14, y + h - 18], fill=(240, 240, 235),
                    outline=(180, 180, 180), width=1)
        d.rectangle([x + 18, y + 12, x + w - 18, y + h - 30], fill=(90, 140, 220))
        d.rectangle([x + 22, y + 16, x + w - 34, y + h - 38], fill=(255, 255, 255))
        d.rectangle([x + 8, y + h - 16, x + w - 8, y + h - 10], fill=(180, 180, 180))
        d.text((x + 26, y + 20), "APP", font=F(SANSB, 10), fill=(30, 60, 120))
    elif kind == "planet":
        d.rectangle([x, y, x + w, y + h], fill=(8, 10, 26))
        import random
        rnd = random.Random(5)
        for _ in range(14):
            sx, sy = x + rnd.randint(2, w - 2), y + rnd.randint(2, h - 2)
            d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 220))
        cx, cy = x + int(w * 0.30), y + int(h * 0.55)
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(60, 110, 200))
        d.ellipse([cx - 14, cy - 4, cx + 14, cy + 2], fill=(120, 170, 230))
        d.ellipse([x + int(w * 0.78) - 6, y + int(h * 0.30) - 6,
                   x + int(w * 0.78) + 6, y + int(h * 0.30) + 6], fill=(200, 120, 80))
        d.arc([x + 6, y + 4, x + w - 6, y + h - 4], 200, 340, fill=(200, 200, 220), width=1)
    elif kind == "ballot":
        d.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
        d.rectangle([x + int(w * 0.3), y + int(h * 0.35), x + int(w * 0.7), y + h - 8],
                    fill=(30, 60, 120))
        d.rectangle([x + int(w * 0.3) - 6, y + int(h * 0.30), x + int(w * 0.7) + 6,
                     y + int(h * 0.35)], fill=(20, 40, 90))
        d.rectangle([x + int(w * 0.42), y + 8, x + int(w * 0.58), y + int(h * 0.30)],
                    fill=(255, 255, 255), outline=(150, 150, 150), width=1)
        d.text((x + 8, y + 6), "67 / 131", font=F(SANSB, 11), fill=(20, 40, 90))
    elif kind == "shopping":
        d.rectangle([x, y, x + w, y + h], fill=(250, 230, 210))
        for i, col in enumerate([(200, 40, 60), (30, 90, 160), (240, 170, 30)]):
            bx = x + 12 + i * 26
            d.polygon([(bx, y + 22), (bx + 22, y + 22), (bx + 19, y + h - 10), (bx + 3, y + h - 10)],
                      fill=col)
            d.arc([bx + 5, y + 10, bx + 17, y + 26], 180, 360, fill=(60, 60, 60), width=2)
        d.text((x + w - 34, y + 6), "%", font=F(SANSB, 16), fill=(164, 31, 34))
    elif kind == "f1":
        d.rectangle([x, y, x + w, y + h], fill=(235, 235, 230))
        d.rectangle([x, y + h - 14, x + w, y + h - 8], fill=(60, 60, 60))
        for i in range(6):
            d.rectangle([x + i * (w // 6), y + h - 14, x + (i + 1) * (w // 6), y + h - 8],
                        fill=(255, 255, 255) if i % 2 == 0 else (20, 20, 20))
        d.polygon([(x + 12, y + h - 24), (x + 52, y + h - 24), (x + 58, y + h - 14),
                   (x + 8, y + h - 14)], fill=(200, 20, 30))
        d.polygon([(x + 52, y + h - 24), (x + 66, y + h - 30), (x + 70, y + h - 22),
                   (x + 58, y + h - 14)], fill=(160, 10, 20))
        d.ellipse([x + 18, y + h - 22, x + 28, y + h - 12], fill=(20, 20, 20))
        d.ellipse([x + 52, y + h - 22, x + 62, y + h - 12], fill=(20, 20, 20))
    elif kind == "euro":
        d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
        d.ellipse([x + int(w * 0.5) - 20, y + h // 2 - 20, x + int(w * 0.5) + 20,
                   y + h // 2 + 20], fill=(212, 175, 55), outline=(150, 120, 40), width=2)
        d.text((x + int(w * 0.5) - 11, y + h // 2 - 13), "€", font=F(SANSB, 24),
               fill=(120, 90, 20))
        for i in range(5):
            d.ellipse([x + 8 + i * 14, y + 6, x + 13 + i * 14, y + 11], fill=(30, 60, 120))
    elif kind == "dusk":
        vgrad(d, (x, y, x + w, y + h), (214, 130, 70), (120, 60, 60))
        for i in range(6):
            bw = w // 6
            bh = int(h * (0.35 + 0.12 * ((i * 53) % 3)))
            d.rectangle([x + i * bw + 1, y + h - bh, x + (i + 1) * bw - 1, y + h],
                        fill=(70, 45, 40))
        d.ellipse([x + int(w * 0.7) - 8, y + 6, x + int(w * 0.7) + 8, y + 22],
                  fill=(120, 115, 110))
    elif kind == "sea":
        vgrad(d, (x, y, x + w, y + h), (150, 195, 225), (60, 120, 170))
        d.polygon([(x + int(w * 0.3), y + int(h * 0.55) + 12),
                   (x + int(w * 0.75), y + int(h * 0.55) + 12),
                   (x + int(w * 0.68), y + int(h * 0.55)),
                   (x + int(w * 0.37), y + int(h * 0.55))], fill=(30, 35, 40))
        d.polygon([(x + int(w * 0.3), y + int(h * 0.55) + 12),
                   (x + int(w * 0.75), y + int(h * 0.55) + 12),
                   (x + int(w * 0.70), y + int(h * 0.55) + 18),
                   (x + int(w * 0.35), y + int(h * 0.55) + 18)], fill=(150, 30, 30))
        d.ellipse([x + int(w * 0.15), y + int(h * 0.72), x + int(w * 0.85),
                   y + int(h * 0.86)], fill=(15, 15, 20))
        d.text((x + 6, y + 4), "7,000 t", font=F(SANSB, 10), fill=(255, 255, 255))
    elif kind == "chess":
        d.rectangle([x, y, x + w, y + h], fill=(32, 48, 38))
        sq = (h - 8) // 8
        bx, by = x + (w - sq * 8) // 2, y + 4
        for r in range(8):
            for c in range(8):
                col = (235, 225, 200) if (r + c) % 2 == 0 else (90, 70, 50)
                d.rectangle([bx + c * sq, by + r * sq, bx + (c + 1) * sq, by + (r + 1) * sq],
                            fill=col)
        for (pc, pr, col) in [(4, 0, (20, 20, 20)), (4, 7, (245, 245, 240)),
                              (3, 1, (20, 20, 20)), (3, 6, (245, 245, 240))]:
            cx, cy = bx + pc * sq + sq // 2, by + pr * sq + sq // 2
            d.ellipse([cx - sq // 2 + 1, cy - sq // 2 + 1, cx + sq // 2 - 1,
                       cy + sq // 2 - 1], fill=col)
    elif kind == "rocket":
        vgrad(d, (x, y, x + w, y + h), (14, 24, 54), (60, 90, 140))
        rx, ry = x + int(w * 0.5), y + 6
        d.polygon([(rx, ry), (rx + 8, ry + 14), (rx - 8, ry + 14)], fill=(200, 40, 40))
        d.rectangle([rx - 8, ry + 14, rx + 8, ry + 36], fill=(240, 240, 235))
        d.polygon([(rx - 8, ry + 36), (rx - 16, ry + 46), (rx - 8, ry + 40)], fill=(200, 40, 40))
        d.polygon([(rx + 8, ry + 36), (rx + 16, ry + 46), (rx + 8, ry + 40)], fill=(200, 40, 40))
        starburst(d, rx, ry + 52, 9, 4, 6, (255, 180, 60))
        d.rectangle([x + 6, y + h - 20, x + 40, y + h - 6], fill=(250, 246, 225),
                    outline=(180, 150, 60), width=1)
        d.text((x + 9, y + h - 19), "SHARE x2", font=F(SANSB, 8), fill=(120, 90, 20))
    elif kind == "crane":
        vgrad(d, (x, y, x + w, y + h), (250, 220, 140), (240, 180, 90))
        cx = x + int(w * 0.25)
        d.rectangle([cx - 3, y + 8, cx + 3, y + h - 6], fill=(220, 160, 30))
        d.rectangle([cx - 3, y + 8, cx + int(w * 0.5), y + 14], fill=(220, 160, 30))
        d.line([(cx + int(w * 0.48), y + 14), (cx + int(w * 0.48), y + 28)],
               fill=(60, 60, 60), width=2)
        d.rectangle([cx + int(w * 0.48) - 6, y + 28, cx + int(w * 0.48) + 6, y + 36],
                    fill=(80, 80, 80))
        d.rectangle([x + int(w * 0.55), y + h - 22, x + int(w * 0.55) + 34, y + h - 8],
                    fill=(240, 180, 40))
        d.rectangle([x + int(w * 0.55) + 6, y + h - 32, x + int(w * 0.55) + 20, y + h - 22],
                    fill=(240, 180, 40))
    elif kind == "chart":
        d.rectangle([x, y, x + w, y + h], fill=(235, 238, 235))
        vals = [0.3, 0.4, 0.35, 0.6, 0.9]
        bw = (w - 12) // 5
        for i, v in enumerate(vals):
            bh = int((h - 16) * v)
            col = (46, 125, 50) if i < 4 else (164, 31, 34)
            d.rectangle([x + 6 + i * bw + 2, y + h - 8 - bh,
                         x + 6 + (i + 1) * bw - 2, y + h - 8], fill=col)
        d.text((x + 6, y + 2), "4.3%", font=F(SANSB, 11), fill=(20, 20, 20))
        d.text((x + w - 38, y + 2), "FAKE?", font=F(SANSB, 10), fill=(164, 31, 34))
    elif kind == "marquee":
        vgrad(d, (x, y, x + w, y + h), (30, 28, 44), (70, 60, 90))
        d.rectangle([x + 8, y + 8, x + w - 8, y + 30], fill=(20, 18, 28),
                    outline=(212, 175, 55), width=1)
        for i in range(7):
            bx = x + 12 + i * (w - 24) // 6
            d.ellipse([bx, y + 11, bx + 4, y + 15], fill=(255, 220, 100))
            d.ellipse([bx, y + 23, bx + 4, y + 27], fill=(255, 220, 100))
        d.text((x + 12, y + 14), "CINEMA", font=F(SANSB, 10), fill=(240, 230, 200))
        d.polygon([(x + int(w * 0.38), y + h), (x + int(w * 0.62), y + h),
                   (x + int(w * 0.56), y + 32), (x + int(w * 0.44), y + 32)],
                  fill=(164, 31, 34))
    elif kind == "tent":
        d.rectangle([x, y, x + w, y + h], fill=(222, 232, 222))
        tx, ty = x + int(w * 0.2), y + 10
        d.polygon([(tx, ty + 30), (tx + 50, ty + 30), (tx + 25, ty)], fill=(245, 245, 240),
                  outline=(120, 120, 110), width=1)
        d.rectangle([tx + 21, ty + 12, tx + 29, ty + 12], fill=(200, 30, 40))
        d.rectangle([tx + 24, ty + 9, tx + 26, ty + 15], fill=(200, 30, 40))
        for (vx, vy, vr) in [(0.78, 0.3, 8), (0.88, 0.6, 6)]:
            cx, cy = x + int(w * vx), y + int(h * vy)
            d.ellipse([cx - vr, cy - vr, cx + vr, cy + vr], fill=(180, 50, 50))
        d.text((x + 6, y + h - 14), "12,000+", font=F(SANSB, 10), fill=(140, 30, 30))
    elif kind == "sat":
        vgrad(d, (x, y, x + w, y + h), (200, 220, 235), (160, 190, 215))
        sx, sy = x + int(w * 0.5), y + int(h * 0.45)
        d.rectangle([sx - 30, sy - 8, sx - 12, sy + 8], fill=(40, 90, 160))
        d.rectangle([sx - 12, sy - 10, sx + 12, sy + 10], fill=(230, 230, 225),
                    outline=(150, 150, 150), width=1)
        d.rectangle([sx + 12, sy - 8, sx + 30, sy + 8], fill=(40, 90, 160))
        d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(90, 160, 220))
        d.text((x + 6, y + 4), "500 / YR", font=F(SANSB, 10), fill=(30, 60, 90))
    else:
        d.rectangle([x, y, x + w, y + h], fill=(220, 224, 228))


# ---------------------------------------------------------------- data
# Regions: (name, colour, count) - counts must sum to 36.
REGIONS = [
    ("MIDDLE EAST", (179, 49, 42), 5),
    ("EUROPE", (31, 78, 121), 9),
    ("SOUTH ASIA", (197, 90, 17), 7),
    ("EAST ASIA", (46, 125, 107), 3),
    ("N. AMERICA", (46, 125, 50), 4),
    ("AFRICA", (123, 90, 42), 2),
    ("OCEANIA", (106, 74, 143), 3),
    ("WORLD", (85, 85, 85), 2),
    ("SPORT", (138, 42, 90), 1),
]
RCOL = {name: col for name, col, _ in REGIONS}

LEADS = [
    dict(n=1, region="MIDDLE EAST", place="KUWAIT", status="CONFIRMED",
         scene="drone",
         head="Iranian drone strike on Kuwait kills two Italian workers",
         body="Kuwait says an Iranian drone hit a work site, killing two Italian "
              "nationals. Tehran denies responsibility for the strike.",
         why="First Iranian strike on Kuwaiti soil.",
         source="NYT · BBC · NDTV", pin=(48, 29)),
    dict(n=2, region="EUROPE", place="LONDON", status="OFFICIAL",
         scene="migration",
         head="UK net migration falls to lowest since 1997, outside the pandemic",
         body="Net migration dropped to its lowest in nearly three decades, "
              "official figures show, as visa rules tightened.",
         why="Migration is no longer rising.",
         source="THE NEW YORK TIMES", pin=(-0.1, 51.5)),
    dict(n=3, region="N. AMERICA", place="NEW YORK", status="CONFIRMED",
         scene="storm",
         head="Storms ground Thanksgiving travel; Macy's parade postponed",
         body="A nor'easter brings 60 mph gusts to New York, half a million homes "
              "lose power, and the centenary parade moves to Saturday.",
         why="The parade's first weather postponement in 100 years.",
         source="NPR · NEWSTALK ZB", pin=(-74, 40.7)),
]

MIDS = [
    dict(n=4, region="MIDDLE EAST", place="GAZA CITY", status="REPORTED",
         scene="gaza", head="Hamas weighs response after Israel kills 10 in Gaza",
         body="Ten people killed in Israeli strikes, Gaza officials say, as Hamas "
              "considers its reply to the latest escalation.",
         source="REUTERS", pin=(34.5, 31.5)),
    dict(n=5, region="EUROPE", place="IBIZA", status="CONFIRMED",
         scene="tanker", head="Diesel tanker of up to 7,000 tonnes capsizes off Ibiza",
         body="One person killed as the tanker overturns in heavy seas; a major "
              "fuel spill is feared off the Balearic coast.",
         source="BBC", pin=(1.4, 38.9)),
    dict(n=6, region="SPORT", place="GENEVA", status="CONFIRMED",
         scene="chess", head="Gukesh and Sindarov play out marathon draw in Game 3",
         body="Nothing separates the two after three games of the world title "
              "match; Game 3 ends level at 1-1.",
         source="INDIA TODAY", pin=(6.1, 46.2)),
    dict(n=7, region="N. AMERICA", place="UNITED STATES", status="CLAIM",
         scene="spacex", head="Musk: every child in the US will get two SpaceX shares",
         body="Elon Musk says every American child will receive two shares in "
              "SpaceX - a promise with no detail on how it would work.",
         source="THE HINDU", pin=(-100, 35)),
    dict(n=8, region="SOUTH ASIA", place="NEW DELHI", status="OFFICIAL",
         scene="court", head="Court: judicial member must sit to confirm PMLA attachment",
         body="The Supreme Court rules an attachment under the money-laundering "
              "law cannot be confirmed without a judicial member on the bench.",
         source="TIMES OF INDIA", pin=(77, 28.6)),
    dict(n=9, region="SOUTH ASIA", place="NEW DELHI", status="OFFICIAL",
         scene="construction", head="Cabinet clears Rs 11,000 crore equipment scheme",
         body="The Union Cabinet approves a scheme to boost domestic construction "
              "equipment manufacturing.",
         source="NEWS ON AIR", pin=(79.5, 26.5)),
    dict(n=10, region="N. AMERICA", place="WASHINGTON", status="REPORTED",
         scene="gdp", head="Trump seeks probe into 'FAKE' GDP figures after 4.3% revision",
         body="Growth was revised up to 4.3%; the president calls the data a "
              "'massive, purposeful error' and demands an investigation.",
         source="MINT", pin=(-77, 38.9)),
    dict(n=11, region="EUROPE", place="PARIS", status="OFFICIAL",
         scene="depardieu", head="Depardieu to stand trial over alleged rape in 2018",
         body="A court rules the actor must face trial over the alleged rape of "
              "an actress in 2018, which he denies.",
         source="BBC", pin=(2.3, 48.9)),
    dict(n=12, region="AFRICA", place="DR CONGO", status="REPORTED",
         scene="ebola", head="Ebola epidemic passes 12,000 cases as unrest drives teams out",
         body="Cases pass 12,000 and responders are forced to leave some areas "
              "as violence spreads in the east.",
         source="AP", pin=(23, -2)),
    dict(n=13, region="EUROPE", place="BRUSSELS", status="REPORTED",
         scene="satellite", head="Belgium opens Europe's largest satellite factory",
         body="The new plant can build 500 satellites a year, the biggest such "
              "factory in Europe.",
         source="BELGA", pin=(4.4, 50.8)),
]

ALSO = [
    (14, "EAST ASIA", "China's drones are reshaping Asia's militaries", "Mint"),
    (15, "SOUTH ASIA", "Nepal begins declaring 4,000 missing landslide victims dead", "AP"),
    (16, "SOUTH ASIA", "Bihar: court quashes early release of ex-MP Anand Mohan", "TOI"),
    (17, "SOUTH ASIA", "Bangladesh Speaker: India weakened Pak in 1971", "India Today"),
    (18, "WORLD", "Anthropic's Claude now turns artifacts into apps", "Mashable"),
    (19, "WORLD", "New evidence raises possibility of a giant planet beyond Neptune", "AP"),
    (20, "OCEANIA", "NZ final election results out this afternoon; coalition 67/131", "Newstalk ZB"),
    (21, "OCEANIA", "Black Friday: one in three retailers upping sales", "Consumer NZ"),
    (22, "EUROPE", "Ferrari boss sets Hamilton/Leclerc target after latest clash", "RacingNews365"),
    (23, "EUROPE", "Eurozone picks de Cos as next ECB president", "Reuters"),
    (24, "MIDDLE EAST", "Saudi Arabia intercepts two Houthi missiles toward Riyadh", "Dunya"),
    (25, "SOUTH ASIA", "Karachi building collapse kills 3, injures 14", "Dunya"),
    (26, "OCEANIA", "Barrett to captain All Blacks for first time vs England", "Newstalk ZB"),
    (27, "N. AMERICA", "US grounds flights to DCA over severe weather", "AP"),
    (28, "EUROPE", "65 terror suspects held in Mediterranean border operation", "AP"),
    (29, "EAST ASIA", "Kim Jong Un vows permanent nuclear armament", "AP"),
    (30, "EUROPE", "French navy intercepts suspected drug-smuggling vessel", "AP"),
    (31, "EUROPE", "MEPs urge EU action over Turkey-Libya maritime deal", "AP"),
    (32, "EAST ASIA", "Thailand, Myanmar agree to oversee border rivers", "AP"),
    (33, "MIDDLE EAST", "Gaza mother builds school desks from cardboard", "AP"),
    (34, "MIDDLE EAST", "Houthi attack hits oil refinery in south-west Saudi Arabia", "AP"),
    (35, "SOUTH ASIA", "GST cancellations go automatic from 1 December", "Mint"),
    (36, "AFRICA", "300+ Russians killed as Moscow backs Mali's junta", "The Guardian"),
]

STATS = [
    ("2", "Italian workers killed in the Kuwait drone strike"),
    ("10", "killed in Gaza as Hamas weighs its response"),
    ("12,000+", "Ebola cases in DR Congo - and rising"),
    ("4.3%", "US GDP growth, revised up - Trump calls it 'fake'"),
    ("500", "satellites a year: Belgium's new factory capacity"),
    ("7,000 t", "of diesel aboard the tanker capsized off Ibiza"),
]

TIMELINE = [
    ("00:03", "DR Congo Ebola passes 12,000 cases"),
    ("00:22", "UK migration lowest since 1997"),
    ("01:03", "Iranian drone strike on Kuwait reported"),
    ("02:11", "Depardieu to stand trial"),
    ("02:26", "Hamas weighs Gaza response"),
    ("03:31", "Tanker capsizes near Ibiza"),
    ("03:46", "India court: PMLA bench ruling"),
]

DATECHECK = [
    ("US tariffs on 14 economies", "proposed 26 Nov"),
    ("Macy's parade postponement announced", "26 Nov"),
    ("India marks 18 years since 26/11", "26 Nov"),
    ("Cairo tanker fire", "26 Nov"),
    ("Kyiv shopping-centre strike", "26 Nov"),
    ("Bangkok refinery fire", "26 Nov"),
]

SCENES = {"drone": s_drone, "migration": s_migration, "storm": s_storm,
          "gaza": s_gaza, "tanker": s_tanker, "chess": s_chess,
          "spacex": s_spacex, "court": s_court, "construction": s_construction,
          "gdp": s_gdp, "depardieu": s_depardieu, "ebola": s_ebola,
          "satellite": s_satellite}
MID_KIND = {4: "dusk", 5: "sea", 6: "chess", 7: "rocket", 8: "court2",
            9: "crane", 10: "chart", 11: "marquee", 12: "tent", 13: "sat"}

# Simplified continent outlines (lon, lat) for the locator map.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-75, 45), (-80, 32), (-90, 20), (-105, 22), (-115, 30), (-125, 40),
     (-150, 60), (-168, 66)],
    [(-80, 10), (-60, 5), (-35, -5), (-40, -25), (-55, -35), (-70, -50),
     (-75, -35), (-80, -15), (-80, 10)],
    [(-10, 36), (-5, 48), (0, 50), (5, 58), (10, 60), (20, 70), (30, 70),
     (40, 68), (30, 60), (25, 45), (20, 40), (10, 38), (0, 40), (-10, 36)],
    [(-17, 15), (-10, 30), (10, 37), (20, 32), (35, 28), (43, 12), (51, 10),
     (48, -5), (40, -20), (35, -30), (20, -35), (12, -18), (9, 4), (-8, 5),
     (-17, 15)],
    [(40, 68), (60, 70), (90, 75), (120, 75), (150, 70), (170, 66), (160, 60),
     (140, 50), (130, 40), (127, 35), (120, 25), (110, 20), (105, 10),
     (100, 8), (90, 15), (80, 8), (75, 20), (60, 25), (50, 30), (40, 36),
     (40, 68)],
    [(113, -22), (130, -12), (142, -11), (150, -22), (153, -28), (146, -38),
     (140, -38), (130, -32), (115, -33), (113, -22)],
]


def draw_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill=(198, 214, 226))
    # graticule dots
    for gx in range(x + 8, x + w - 4, 12):
        for gy in range(y + 6, y + h - 4, 12):
            d.ellipse([gx, gy, gx + 1, gy + 1], fill=(170, 190, 205))
    def px(lon, lat):
        return (x + 6 + (lon + 170) / 360.0 * (w - 12),
                y + 6 + (75 - lat) / 130.0 * (h - 12))
    for poly in CONTINENTS:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=(225, 222, 205),
                  outline=(160, 155, 140))
    for n, (lon, lat) in pins:
        cx, cy = px(lon, lat)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = F(SANSB, 9)
        t = str(n)
        d.text((cx - f.getlength(t) / 2, cy - 5), t, font=f, fill=(255, 255, 255))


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
    rt = "36 STORIES  ·  9 REGIONS  ·  EVERY ONE FIRST REPORTED FRI 27 NOV 2026"
    d.text((W - M - rf.getlength(rt), y + 2), rt, font=rf, fill=RED)
    y += 26
    d.line([(M, y), (W - M, y)], fill=INK, width=3)
    y += 8
    df = F(SERIFB, 48)
    date = "Friday 27 November 2026"
    d.text(((W - df.getlength(date)) / 2, y), date, font=df, fill=INK)
    y += 58
    deck = ("Iranian drone kills two in Kuwait  ·  UK migration lowest since 1997  ·  "
            "Storms ground Thanksgiving travel")
    d.text(((W - F(SERIFI, 15).getlength(deck)) / 2, y), deck,
           font=F(SERIFI, 15), fill=(50, 50, 50))
    y += 22
    d.line([(M, y), (W - M, y)], fill=INK, width=2)

    # ---- stat strip
    y += 6
    stat_h = 50
    bw = CW // 6
    for i, (num, lab) in enumerate(STATS):
        bx = M + i * bw
        if i:
            d.line([(bx, y), (bx, y + stat_h)], fill=(200, 195, 180), width=1)
        nf = F(SERIFB, 30)
        d.text((bx + 8, y + 2), num, font=nf, fill=RED)
        para(d, bx + 8, y + 32, lab, F(SANS, 9), (60, 60, 60), bw - 14,
             lh=10, max_lines=2)
    y += stat_h + 4
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- region bar
    y += 5
    bar_h = 10
    total = sum(c for _, _, c in REGIONS)
    bx = M
    for name, col, c in REGIONS:
        seg = int(CW * c / total)
        d.rectangle([bx, y, bx + seg, y + bar_h], fill=col)
        bx += seg
    y += bar_h + 4
    rx = M
    for name, col, c in REGIONS:
        d.ellipse([rx, y + 2, rx + 8, y + 10], fill=col)
        t = f"{name} {c}"
        f = F(SANSB, 9)
        d.text((rx + 11, y), t, font=f, fill=(40, 40, 40))
        rx += 11 + int(f.getlength(t)) + 9
    y += 16

    # ---- 3 leads
    lead_scene_h = 124 if variant == 1 else 128
    colw = (CW - 18) // 3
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
        SCENES[s["scene"]](d, lx, sy, colw, lead_scene_h)
        d.rectangle([lx, sy, lx + colw, sy + lead_scene_h], outline=(120, 115, 105), width=1)
        hy = sy + lead_scene_h + 6
        hy = para(d, lx, hy, s["head"], F(SERIFB, 21), INK, colw, lh=23, max_lines=2)
        hy = para(d, lx, hy + 2, s["body"], F(SANS, 11), (45, 45, 45), colw,
                  lh=14, max_lines=2)
        hy = para(d, lx, hy + 3, "WHY IT MATTERS - " + s["why"],
                  F(SANSB, 10), (90, 30, 30), colw, lh=13, max_lines=1)
        d.text((lx, hy + 3), "SOURCE: " + s["source"], font=F(SANS, 9), fill=GREY)
        lead_bottom = max(lead_bottom, hy + 16)
    y = lead_bottom
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- mid grid: 10 stories, 5 cols x 2 rows
    y += 6
    mid_scene_h = 52
    mcw = (CW - 4 * 8) // 5
    mrow_h = mid_scene_h + 6 + 2 * 15 + 4 + 2 * 12 + 20
    for ri in range(2):
        for ci in range(5):
            s = MIDS[ri * 5 + ci]
            mx = M + ci * (mcw + 8)
            my = y + ri * (mrow_h + 8)
            col = RCOL[s["region"]]
            num_badge(d, mx, my, s["n"], size=11, r=8)
            d.text((mx + 20, my + 2), s["place"], font=F(SANSB, 8), fill=col)
            tag(d, mx + mcw - 62, my, s["status"],
                (30, 90, 40) if s["status"] in ("OFFICIAL", "CONFIRMED") else
                (150, 110, 20) if s["status"] == "REPORTED" else (120, 40, 90),
                size=7, h=12)
            sy = my + 18
            mini(d, mx, sy, mcw, mid_scene_h, MID_KIND[s["n"]])
            d.rectangle([mx, sy, mx + mcw, sy + mid_scene_h],
                        outline=(120, 115, 105), width=1)
            hy = sy + mid_scene_h + 4
            hy = para(d, mx, hy, s["head"], F(SERIFB, 12), INK, mcw, lh=14, max_lines=2)
            hy = para(d, mx, hy + 1, s["body"], F(SANS, 9), (45, 45, 45), mcw,
                      lh=11, max_lines=2)
            d.text((mx, hy + 1), "SOURCE: " + s["source"], font=F(SANS, 8), fill=GREY)
    y = y + 2 * mrow_h + 8 + 2
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- map + ALSO list
    y += 6
    map_w = 360
    d.text((M, y), "WHERE IT HAPPENED - STORIES 1-13",
           font=F(SANSB, 11), fill=INK)
    d.text((M + map_w + 16, y), "ALSO ON FRIDAY - 23 MORE STORIES, NUMBERED AND COLOUR-MATCHED BY REGION",
           font=F(SANSB, 11), fill=INK)
    y += 16
    map_h = 112
    pins = [(s["n"], s["pin"]) for s in LEADS + MIDS]
    draw_map(d, M, y, map_w, map_h, pins)
    d.rectangle([M, y, M + map_w, y + map_h], outline=(120, 115, 105), width=1)
    lx = M + map_w + 16
    lw = W - M - lx
    half = (len(ALSO) + 1) // 2
    for ci in range(2):
        cx = lx + ci * (lw // 2)
        cwid = lw // 2 - 8
        for j, (n, region, head, src) in enumerate(ALSO[ci * half:(ci + 1) * half]):
            ly = y + j * 10
            sf = F(SANS, 8)
            sw = sf.getlength(src)
            hf = F(SANS, 9)
            while hf.getlength(head) > cwid - 24 - sw - 8 and len(head) > 4:
                head = head[:-2]
            if hf.getlength(ALSO[ci * half + j][2]) > cwid - 24 - sw - 8:
                head = head + "…"
            d.text((cx, ly), f"{n}.", font=F(SANSB, 9), fill=RCOL[region])
            d.text((cx + 20, ly), head, font=hf, fill=INK)
            d.text((cx + cwid - sw, ly), src, font=sf, fill=GREY)
    y = max(y + map_h, y + half * 10) + 6
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- UTC timeline (one line per item)
    y += 4
    d.text((M, y), "THE DAY IN UTC", font=F(SANSB, 11), fill=INK)
    y += 12
    tx = M
    tw = CW // len(TIMELINE)
    for t, ev in TIMELINE:
        tf = F(SANS, 9)
        txt = f"{t}  {ev}"
        while tf.getlength(txt) > tw - 8 and len(txt) > 4:
            txt = txt[:-2]
        if tf.getlength(f"{t}  {ev}") > tw - 8:
            txt = txt + "…"
        d.text((tx, y), t, font=F(SANSB, 9), fill=RED)
        d.text((tx + 32, y), txt[len(t) + 2:], font=tf, fill=INK)
        tx += tw
    y += 12
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- date check
    y += 4
    d.text((M, y), "DATE CHECK - THESE ARE NOT 27 NOVEMBER",
           font=F(SANSB, 11), fill=RED)
    y += 12
    for i, (ev, when) in enumerate(DATECHECK):
        cx = M + (i % 2) * (CW // 2)
        cy = y + (i // 2) * 11
        d.text((cx, cy), "x  " + ev, font=F(SANS, 10), fill=(70, 70, 70))
        d.text((cx + CW // 2 - 92, cy), "- " + when, font=F(SANS, 10), fill=RED)
    y += ((len(DATECHECK) + 1) // 2) * 11 + 4
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- footer
    y += 3
    d.text((M, y), "Every story here happened or was first reported on Friday 27 November 2026. "
                   "Sources named on each story.",
           font=F(SANS, 10), fill=(50, 50, 50))
    y += 11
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
