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
def s_drone(d, x, y, w, h):
    """Bright dusk over Kuwait: towers, drone, explosion, work-site lamps."""
    vgrad(d, (x, y, x + w, y + h), (44, 64, 112), (198, 132, 88))
    import random
    rnd = random.Random(7)
    for _ in range(22):
        sx, sy = x + rnd.randint(2, w - 2), y + rnd.randint(2, h // 3)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 240, 200))
    # warm horizon band behind the towers
    gy = y + int(h * 0.78)
    d.rectangle([x, gy - 6, x + w, gy], fill=(255, 192, 112))
    # work-site ground
    gy = y + int(h * 0.78)
    d.rectangle([x, gy, x + w, y + h], fill=(74, 62, 54))
    d.rectangle([x, gy, x + w, gy + 3], fill=(120, 104, 90))
    # Kuwait Towers: three pale spires against the dusk
    for (tx, th, tr) in [(0.18, 0.62, 9), (0.42, 0.78, 11), (0.68, 0.58, 8)]:
        bx = x + int(w * tx)
        d.rectangle([bx - 3, gy - int(h * th), bx + 3, gy], fill=(228, 231, 236))
        d.ellipse([bx - tr, gy - int(h * th) - tr, bx + tr, gy - int(h * th) + tr],
                  fill=(172, 206, 230))
    # work-site lamp posts with warm glow (small, so they read as lamps)
    for lx in (0.08, 0.88):
        px = x + int(w * lx)
        d.ellipse([px - 7, gy - 20, px + 7, gy - 6], fill=(255, 222, 132))
        d.line([(px, gy - 14), (px, gy)], fill=(30, 30, 34), width=3)
        d.ellipse([px - 3, gy - 18, px + 3, gy - 12], fill=(255, 246, 200))
    # drone silhouette, larger and clearly visible
    dx, dy = x + int(w * 0.72), y + int(h * 0.28)
    d.ellipse([dx - 22, dy - 4, dx + 22, dy + 4], fill=(10, 10, 14))
    d.line([(dx - 30, dy - 8), (dx - 18, dy)], fill=(10, 10, 14), width=3)
    d.line([(dx + 18, dy), (dx + 30, dy - 8)], fill=(10, 10, 14), width=3)
    d.ellipse([dx - 34, dy - 12, dx - 26, dy - 4], fill=(10, 10, 14))
    d.ellipse([dx + 26, dy - 12, dx + 34, dy - 4], fill=(10, 10, 14))
    d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(255, 60, 40))
    # explosion: soft fireball, not a star
    ex, ey = x + int(w * 0.30), y + int(h * 0.42)
    d.ellipse([ex - 20, ey - 16, ex + 20, ey + 16], fill=(255, 170, 40))
    d.ellipse([ex - 12, ey - 10, ex + 12, ey + 10], fill=(255, 230, 120))
    starburst(d, ex, ey, 18, 9, 8, (255, 140, 30))
    for (sx, sy, sr) in [(0.22, 0.62, 14), (0.38, 0.68, 18), (0.30, 0.80, 12)]:
        d.ellipse([x + int(w * sx) - sr, y + int(h * sy) - sr // 2,
                   x + int(w * sx) + sr, y + int(h * sy) + sr // 2], fill=(150, 142, 134))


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
    """Rain-soaked NYC avenue: storm clouds, umbrella crowds, tethered balloon.

    The balloon is a plain round red balloon with a gold "100" band and
    tether ropes to handlers - NO face, NO smiley. Travel cue: a grounded
    departure board and a parked plane tail.
    """
    vgrad(d, (x, y, x + w, y + h), (104, 118, 146), (168, 176, 190))
    # storm clouds, layered, all inside the frame
    for (cx, cy, cr, col) in [(0.20, 0.13, 30, (56, 64, 84)),
                              (0.30, 0.10, 24, (72, 80, 100)),
                              (0.52, 0.09, 34, (56, 64, 84)),
                              (0.80, 0.13, 28, (72, 80, 100)),
                              (0.90, 0.09, 20, (56, 64, 84))]:
        d.ellipse([x + int(w * cx) - cr, y + int(h * cy) - cr // 2,
                   x + int(w * cx) + cr, y + int(h * cy) + cr // 2], fill=col)
    # rain slashes
    import random
    rnd = random.Random(11)
    for _ in range(26):
        rx = x + rnd.randint(4, w - 4)
        ry = y + rnd.randint(4, h - 4)
        d.line([(rx, ry), (rx - 4, ry + 10)], fill=(190, 205, 222), width=1)
    # avenue buildings left + right, lit windows
    for (bx0, bx1, bh) in [(0.00, 0.20, 0.52), (0.80, 1.00, 0.46)]:
        d.rectangle([x + int(w * bx0), y + int(h * (1 - bh)),
                     x + int(w * bx1), y + int(h * 0.82)], fill=(44, 50, 66))
        for wy in range(int(h * (1 - bh)) + 8, int(h * 0.78), 12):
            for wx in range(int(w * bx0) + 5, int(w * bx1) - 6, 12):
                d.rectangle([x + wx, y + wy, x + wx + 5, y + wy + 6],
                            fill=(255, 210, 90))
    # wet street with reflection streaks
    sy0 = y + int(h * 0.82)
    d.rectangle([x, sy0, x + w, y + h], fill=(58, 64, 78))
    for (rx, rw) in [(0.24, 30), (0.46, 44), (0.66, 26)]:
        d.rectangle([x + int(w * rx), sy0 + 5, x + int(w * rx) + rw, sy0 + 8],
                    fill=(150, 165, 185))
    # grounded departure board (travel cue) at lower left
    bx0, by0 = x + int(w * 0.03), y + int(h * 0.62)
    d.rectangle([bx0, by0, bx0 + 62, by0 + 18], fill=(20, 24, 34),
                outline=(200, 200, 200), width=1)
    d.text((bx0 + 4, by0 + 4), "FLIGHTS HELD", font=F(SANSB, 8), fill=(255, 120, 90))
    # big round balloon, tethered low, gold "100" band
    cx, cy, r = x + int(w * 0.60), y + int(h * 0.40), int(min(w, h) * 0.30)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(198, 38, 48),
              outline=(120, 20, 28), width=2)
    d.ellipse([cx - r // 2, cy - r // 2 - 4, cx - r // 5, cy - r // 5],
              fill=(240, 120, 125))
    d.rectangle([cx - r, cy - 8, cx + r, cy + 8], fill=(212, 175, 55))
    d.text((cx - 13, cy - 7), "100", font=F(SANSB, 12), fill=(90, 60, 0))
    # tether ropes down to handlers
    d.line([(cx - r // 2, cy + r - 2), (cx - r // 2 - 8, y + int(h * 0.80))],
           fill=(40, 40, 40), width=2)
    d.line([(cx + r // 2, cy + r - 2), (cx + r // 2 + 8, y + int(h * 0.80))],
           fill=(40, 40, 40), width=2)
    # umbrella crowd along the avenue
    for (ux, col) in [(0.26, (200, 40, 50)), (0.36, (240, 180, 30)),
                      (0.74, (40, 90, 180)), (0.86, (30, 140, 80))]:
        px = x + int(w * ux)
        py = y + int(h * 0.80)
        d.pieslice([px - 13, py - 16, px + 13, py + 4], 180, 360, fill=col)
        d.line([(px, py - 16), (px, py - 22)], fill=(40, 40, 40), width=1)
        d.rectangle([px - 3, py, px + 3, py + 12], fill=(30, 30, 36))


def s_gaza(d, x, y, w, h):
    """Damaged Gaza street in daylight: grey concrete blocks, rubble, aid truck."""
    vgrad(d, (x, y, x + w, y + h), (202, 212, 222), (180, 188, 198))
    # sun
    d.ellipse([x + int(w * 0.84) - 12, y + 6, x + int(w * 0.84) + 12, y + 30],
              fill=(255, 226, 140))
    # smoke columns, pale grey (radii scale with height)
    for (sx, sy, sr) in [(0.22, 0.20, 0.14), (0.55, 0.14, 0.16), (0.76, 0.24, 0.12)]:
        r = int(h * sr)
        d.ellipse([x + int(w * sx) - r, y + int(h * sy) - r,
                   x + int(w * sx) + r, y + int(h * sy) + r], fill=(168, 160, 148))
    # back row: damaged apartment blocks, flat tops with small broken corners
    for i, (bx0, bx1, bh, jag) in enumerate([(0.02, 0.30, 0.55, 3),
                                             (0.34, 0.62, 0.66, 4),
                                             (0.66, 0.98, 0.50, 3)]):
        x0, x1 = x + int(w * bx0), x + int(w * bx1)
        top = y + int(h * (1 - bh))
        d.polygon([(x0, y + int(h * 0.72)), (x0, top + jag), (x0 + (x1 - x0) // 3, top),
                   (x0 + (x1 - x0) // 2, top + jag), (x0 + 2 * (x1 - x0) // 3, top - 1),
                   (x1, top + jag), (x1, y + int(h * 0.72))], fill=(128, 124, 116))
        for wy in range(top + 10, y + int(h * 0.68), 12):
            for wx in range(x0 + 5, x1 - 7, 13):
                d.rectangle([wx, wy, wx + 7, wy + 8], fill=(40, 34, 30))
    # street
    sy0 = y + int(h * 0.72)
    d.rectangle([x, sy0, x + w, y + h], fill=(112, 106, 98))
    # rubble piles, low and wide (not pyramids)
    for (rx, rw, rh) in [(0.04, 0.24, 0.05), (0.82, 0.16, 0.04)]:
        px = x + int(w * rx)
        d.polygon([(px, sy0 + int(h * 0.26)), (px + int(w * rw) // 2, sy0 - int(h * rh)),
                   (px + int(w * rw), sy0 + int(h * 0.26))], fill=(96, 92, 86))
        d.polygon([(px + 4, sy0 + int(h * 0.26)), (px + int(w * rw) // 2, sy0 - int(h * rh) + 3),
                   (px + int(w * rw) - 4, sy0 + int(h * 0.26))], fill=(122, 116, 108))
    # aid truck: white bed + green cab, LARGE across the street
    tx = x + int(w * 0.26)
    ty = sy0 + int(h * 0.02)
    bh = max(9, int(h * 0.18))
    d.rectangle([tx, ty, tx + int(w * 0.32), ty + bh], fill=(235, 232, 222),
                outline=(120, 115, 105), width=1)
    d.rectangle([tx + int(w * 0.32), ty + 2, tx + int(w * 0.46), ty + bh],
                fill=(40, 90, 60))
    d.rectangle([tx + int(w * 0.32) + 4, ty + 4, tx + int(w * 0.46) - 4,
                 ty + max(8, int(h * 0.07))], fill=(180, 220, 235))
    d.ellipse([tx + 6, ty + bh, tx + 16, ty + bh + 6], fill=(30, 30, 34))
    d.ellipse([tx + int(w * 0.36), ty + bh, tx + int(w * 0.36) + 10,
               ty + bh + 6], fill=(30, 30, 34))
    # aid crates on the truck bed
    d.rectangle([tx + 4, ty - int(h * 0.07), tx + 18, ty], fill=(190, 150, 90),
                outline=(120, 90, 40), width=1)
    d.rectangle([tx + 20, ty - int(h * 0.07), tx + 34, ty], fill=(170, 130, 80),
                outline=(120, 90, 40), width=1)
    # two figures carrying a crate, right of the truck
    for fx in (0.78, 0.84):
        px = x + int(w * fx)
        py = sy0 + int(h * 0.14)
        d.ellipse([px - 4, py - 16, px + 4, py - 8], fill=(52, 40, 34))
        d.rectangle([px - 4, py - 8, px + 4, py + 8], fill=(70, 70, 90))
    d.rectangle([x + int(w * 0.78) - 2, sy0 + int(h * 0.14) - 4,
                 x + int(w * 0.84) + 6, sy0 + int(h * 0.14) + 2], fill=(190, 150, 90),
                outline=(120, 90, 40), width=1)


def s_tanker(d, x, y, w, h):
    """Capsized diesel tanker, BIG hull, rescue boat, waves, coast."""
    vgrad(d, (x, y, x + w, y + h), (168, 206, 232), (120, 170, 210))
    # coast + lighthouse on the horizon, right
    d.rectangle([x + int(w * 0.78), y + int(h * 0.30), x + w, y + int(h * 0.48)],
                fill=(150, 130, 100))
    d.rectangle([x + int(w * 0.86), y + int(h * 0.16), x + int(w * 0.86) + 8,
                 y + int(h * 0.32)], fill=(240, 240, 235))
    d.polygon([(x + int(w * 0.86) - 2, y + int(h * 0.16)),
               (x + int(w * 0.86) + 10, y + int(h * 0.16)),
               (x + int(w * 0.86) + 4, y + int(h * 0.10))], fill=(200, 40, 40))
    d.ellipse([x + int(w * 0.86) + 1, y + int(h * 0.20),
               x + int(w * 0.86) + 7, y + int(h * 0.20) + 6], fill=(255, 220, 100))
    # sea
    sy0 = y + int(h * 0.48)
    vgrad(d, (x, sy0, x + w, y + h), (70, 130, 180), (40, 95, 150))
    # wave arcs
    for wy in (0.56, 0.68, 0.82, 0.94):
        for k in range(4):
            wx0 = x + int(w * (k * 0.26 - 0.06))
            d.arc([wx0, y + int(h * wy) - 8, wx0 + int(w * 0.22), y + int(h * wy) + 8],
                  200, 340, fill=(220, 238, 248), width=2)
    # capsized hull, LARGE, keel up, centre-left
    hx0, hx1 = x + int(w * 0.08), x + int(w * 0.62)
    hy = y + int(h * 0.52)
    d.polygon([(hx0, hy + int(h * 0.16)), (hx1, hy + int(h * 0.16)),
               (hx1 - int(w * 0.06), hy), (hx0 + int(w * 0.06), hy)],
              fill=(28, 33, 40))
    d.polygon([(hx0, hy + int(h * 0.16)), (hx1, hy + int(h * 0.16)),
               (hx1 - int(w * 0.03), hy + int(h * 0.22)),
               (hx0 + int(w * 0.03), hy + int(h * 0.22))], fill=(150, 30, 30))
    d.rectangle([x + int(w * 0.30), hy - int(h * 0.10), x + int(w * 0.40), hy],
                fill=(60, 60, 66))
    # oil slick under the hull
    d.ellipse([x + int(w * 0.06), y + int(h * 0.70), x + int(w * 0.66),
               y + int(h * 0.82)], fill=(14, 14, 20))
    # rescue boat with crew, right of the hull
    bx, by = x + int(w * 0.68), y + int(h * 0.62)
    d.polygon([(bx, by), (bx + int(w * 0.20), by),
               (bx + int(w * 0.17), by + int(h * 0.09)),
               (bx + int(w * 0.03), by + int(h * 0.09))], fill=(230, 90, 20))
    d.rectangle([bx + int(w * 0.07), by - int(h * 0.10), bx + int(w * 0.13), by],
                fill=(255, 255, 255))
    for cx in (0.09, 0.14):
        px = bx + int(w * cx)
        d.ellipse([px - 3, by - int(h * 0.16), px + 3, by - int(h * 0.10)],
                  fill=(255, 200, 120))
        d.rectangle([px - 3, by - int(h * 0.10), px + 3, by - 2], fill=(240, 240, 240))
    # rope from boat to hull
    d.line([(bx, by + 2), (hx1 - 4, hy + int(h * 0.10))], fill=(240, 240, 230), width=1)
    d.text((x + 6, y + 4), "7,000 TONNES", font=F(SANSB, 10), fill=(255, 255, 255))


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
    """Rocket ON THE PAD: launch tower, flame, crowd, ticker strip."""
    vgrad(d, (x, y, x + w, y + h), (140, 190, 235), (205, 228, 244))
    # clouds FIRST so they never paint over the ticker strip
    for (cx, cy, cr) in [(0.16, 0.34, 18), (0.86, 0.32, 20), (0.90, 0.50, 14)]:
        d.ellipse([x + int(w * cx) - cr, y + int(h * cy) - cr // 2,
                   x + int(w * cx) + cr, y + int(h * cy) + cr // 2],
                  fill=(245, 248, 250))
    # ticker strip across the top
    d.rectangle([x, y, x + w, y + int(h * 0.20)], fill=(16, 28, 52))
    d.text((x + 6, y + 2), "SPACEX  ▲ 2.4%   ·   2 SHARES",
           font=F(SANSB, 9), fill=(255, 220, 100))
    # ground
    gy = y + int(h * 0.86)
    d.rectangle([x, gy, x + w, y + h], fill=(120, 118, 108))
    # launch tower, left of the rocket
    tx0 = x + int(w * 0.30)
    d.rectangle([tx0, y + int(h * 0.20), tx0 + 14, gy], fill=(90, 95, 105))
    for wy in range(int(h * 0.24), int(h * 0.82), 12):
        d.line([(tx0, y + wy), (tx0 + 14, y + wy + 8)], fill=(60, 64, 74), width=2)
        d.line([(tx0 + 14, y + wy), (tx0, y + wy + 8)], fill=(60, 64, 74), width=2)
    # rocket on the pad, centre-right
    rx = x + int(w * 0.56)
    ry = y + int(h * 0.22)
    rh = int(h * 0.56)
    fin = max(5, int(h * 0.10))
    d.polygon([(rx, ry), (rx + 12, ry + 18), (rx - 12, ry + 18)], fill=(200, 40, 40))
    d.rectangle([rx - 12, ry + 18, rx + 12, ry + rh], fill=(242, 242, 236))
    d.ellipse([rx - 6, ry + int(rh * 0.42), rx + 6, ry + int(rh * 0.42) + 12],
              fill=(90, 160, 220))
    d.polygon([(rx - 12, ry + rh), (rx - 24, ry + rh + fin), (rx - 12, ry + rh + 6)],
              fill=(200, 40, 40))
    d.polygon([(rx + 12, ry + rh), (rx + 24, ry + rh + fin), (rx + 12, ry + rh + 6)],
              fill=(200, 40, 40))
    # flame + smoke at the base (scaled to the frame)
    fr = max(6, int(h * 0.12))
    starburst(d, rx, gy - 2, fr, max(3, fr // 2), 7, (255, 180, 60))
    starburst(d, rx, gy - 1, max(4, fr // 2), 3, 7, (255, 230, 120))
    d.ellipse([rx - 34, gy - 2, rx - 14, gy + 6], fill=(230, 230, 225))
    d.ellipse([rx + 14, gy - 2, rx + 34, gy + 6], fill=(230, 230, 225))
    # share certificates, lower left
    for (cx, cy) in [(0.05, 0.64), (0.05, 0.76)]:
        px, py = x + int(w * cx), y + int(h * cy)
        d.rectangle([px, py, px + 40, py + 12], fill=(250, 246, 225),
                    outline=(180, 150, 60), width=1)
        d.text((px + 4, py + 2), "SHARE x2", font=F(SANSB, 8), fill=(120, 90, 20))
    # crowd silhouettes along the bottom, right
    for (cx, col) in [(0.74, (30, 30, 40)), (0.80, (40, 40, 55)),
                      (0.86, (30, 30, 40)), (0.92, (50, 50, 65))]:
        px = x + int(w * cx)
        d.ellipse([px - 4, gy, px + 4, gy + 7], fill=col)
        d.rectangle([px - 4, gy + 7, px + 4, y + h - 1], fill=col)


def s_court(d, x, y, w, h):
    """Courtroom interior: wood wall, columns, judge bench, scales, flags."""
    vgrad(d, (x, y, x + w, y + h), (214, 192, 152), (186, 158, 116))
    # floor, perspective trapezoid
    d.polygon([(x, y + h), (x + w, y + h), (x + int(w * 0.86), y + int(h * 0.74)),
               (x + int(w * 0.14), y + int(h * 0.74))], fill=(146, 112, 74))
    d.line([(x + int(w * 0.14), y + int(h * 0.74)), (x, y + h)], fill=(120, 90, 58), width=1)
    d.line([(x + int(w * 0.86), y + int(h * 0.74)), (x + w, y + h)], fill=(120, 90, 58), width=1)
    # columns, left + right
    for cx in (0.07, 0.93):
        px = x + int(w * cx)
        d.rectangle([px - 9, y + int(h * 0.10), px + 9, y + int(h * 0.74)],
                    fill=(244, 240, 228), outline=(170, 158, 134), width=1)
        d.rectangle([px - 12, y + int(h * 0.10), px + 12, y + int(h * 0.10) + 7],
                    fill=(210, 198, 172))
        d.rectangle([px - 12, y + int(h * 0.74) - 7, px + 12, y + int(h * 0.74)],
                    fill=(210, 198, 172))
    # flags behind the bench
    for (fx, cols) in [(0.20, [(255, 153, 51), (255, 255, 255), (19, 136, 8)]),
                       (0.80, [(255, 153, 51), (255, 255, 255), (19, 136, 8)])]:
        px = x + int(w * fx)
        d.line([(px, y + int(h * 0.14)), (px, y + int(h * 0.52))], fill=(60, 50, 40), width=2)
        for i, col in enumerate(cols):
            d.rectangle([px + 2, y + int(h * 0.14) + i * 8, px + 26,
                         y + int(h * 0.14) + (i + 1) * 8], fill=col)
    # judge bench, dark wood, centre
    bx0, bx1 = x + int(w * 0.30), x + int(w * 0.70)
    by0, by1 = y + int(h * 0.46), y + int(h * 0.74)
    d.rectangle([bx0, by0, bx1, by1], fill=(96, 62, 32))
    d.rectangle([bx0, by0, bx1, by0 + 6], fill=(120, 80, 44))
    for i in range(4):
        d.line([(bx0 + 8 + i * ((bx1 - bx0 - 16) // 3), by0 + 8),
                (bx0 + 8 + i * ((bx1 - bx0 - 16) // 3), by1 - 4)],
               fill=(70, 44, 22), width=1)
    # seated judge: robe + white collar + head, sitting just behind the bench
    jx = x + int(w * 0.50)
    jy = y + int(h * 0.46)
    hr = max(6, int(h * 0.07))
    d.ellipse([jx - hr, jy - 18, jx + hr, jy - 2], fill=(42, 32, 26))
    d.polygon([(jx - 14, jy - 2), (jx + 14, jy - 2), (jx + 18, jy + 6),
               (jx - 18, jy + 6)], fill=(20, 20, 24))
    d.polygon([(jx - 5, jy - 8), (jx + 5, jy - 8), (jx, jy - 1)],
              fill=(245, 245, 240))
    # scales of justice on the bench, left corner
    sx = x + int(w * 0.36)
    sy = y + int(h * 0.46) - 2
    d.line([(sx, sy - 16), (sx, sy)], fill=(212, 175, 55), width=2)
    d.line([(sx - 10, sy - 16), (sx + 10, sy - 16)], fill=(212, 175, 55), width=2)
    d.polygon([(sx - 14, sy - 4), (sx - 6, sy - 4), (sx - 10, sy - 10)], fill=(212, 175, 55))
    d.polygon([(sx + 6, sy - 4), (sx + 14, sy - 4), (sx + 10, sy - 10)], fill=(212, 175, 55))
    # gavel on the bench, right corner
    gx = x + int(w * 0.63)
    d.rectangle([gx, by0 - 8, gx + 16, by0 - 2], fill=(120, 70, 30))
    d.rectangle([gx + 7, by0 - 2, gx + 10, by0 + 8], fill=(90, 55, 25))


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
    """Sunlit cinema street: lit marquee, posters, red carpet, photographers."""
    vgrad(d, (x, y, x + w, y + h), (250, 224, 168), (240, 196, 138))
    # cinema facade, cream stone
    d.rectangle([x, y + int(h * 0.18), x + w, y + int(h * 0.72)], fill=(238, 228, 205))
    d.rectangle([x, y + int(h * 0.18), x + w, y + int(h * 0.18) + 5], fill=(180, 160, 120))
    # lit marquee with gold bulbs
    mx0, my0 = x + int(w * 0.14), y + int(h * 0.24)
    mw, mh = int(w * 0.72), int(h * 0.24)
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=(24, 22, 34),
                outline=(212, 175, 55), width=2)
    for i in range(8):
        bx = mx0 + 5 + i * (mw - 10) // 7
        d.ellipse([bx, my0 + 3, bx + 4, my0 + 7], fill=(255, 220, 100))
        d.ellipse([bx, my0 + mh - 7, bx + 4, my0 + mh - 3], fill=(255, 220, 100))
    mfs = 13 if h >= 80 else 10
    d.text((mx0 + 10, my0 + (mh - mfs) // 2), "CINEMA", font=F(SANSB, mfs),
           fill=(245, 235, 205))
    # poster frames on the facade
    for (px, col, lab) in [(0.06, (164, 31, 34), "★"), (0.84, (31, 78, 121), "★")]:
        d.rectangle([x + int(w * px), y + int(h * 0.52),
                     x + int(w * px) + int(w * 0.10), y + int(h * 0.70)],
                    fill=col, outline=(212, 175, 55), width=1)
        d.text((x + int(w * px) + 4, y + int(h * 0.56)), lab, font=F(SANSB, 9),
               fill=(255, 220, 100))
    # entrance doors under the marquee
    d.rectangle([x + int(w * 0.42), y + int(h * 0.52), x + int(w * 0.58),
                 y + int(h * 0.72)], fill=(60, 45, 60))
    d.line([(x + int(w * 0.50), y + int(h * 0.52)), (x + int(w * 0.50),
             y + int(h * 0.72))], fill=(212, 175, 55), width=2)
    # street + red carpet
    sy0 = y + int(h * 0.72)
    d.rectangle([x, sy0, x + w, y + h], fill=(110, 104, 96))
    d.polygon([(x + int(w * 0.40), y + h), (x + int(w * 0.60), y + h),
               (x + int(w * 0.56), sy0), (x + int(w * 0.44), sy0)],
              fill=(164, 31, 34))
    # rope barriers
    for rx in (0.34, 0.66):
        px = x + int(w * rx)
        d.ellipse([px - 3, sy0 + 2, px + 3, sy0 + 8], fill=(212, 175, 55))
        d.line([(px, sy0 + 8), (px, sy0 + int(h * 0.20))], fill=(212, 175, 55), width=2)
    # photographers with cameras + flashes, street level
    for (fx, fy) in [(0.12, 0.84), (0.88, 0.82)]:
        px, py = x + int(w * fx), y + int(h * fy)
        d.ellipse([px - 4, py - 10, px + 4, py - 2], fill=(40, 40, 48))
        d.rectangle([px - 4, py - 2, px + 4, min(py + 10, y + h - 1)], fill=(40, 40, 48))
        d.rectangle([px + 4, py - 6, px + 12, py], fill=(30, 30, 36))
        starburst(d, px + 16, py - 8, 8, 3, 6, (255, 255, 220))
    # trees at the edges
    for tx in (0.02, 0.97):
        px = x + int(w * tx)
        d.ellipse([px - 8, y + int(h * 0.52), px + 8, y + int(h * 0.52) + 16],
                  fill=(60, 130, 70))


def s_ebola(d, x, y, w, h):
    """Daylight clinic: white tent, PPE responders, village huts, chart board."""
    vgrad(d, (x, y, x + w, y + h), (186, 224, 240), (232, 240, 228))
    # sun
    d.ellipse([x + int(w * 0.10) - 10, y + 6, x + int(w * 0.10) + 10, y + 26],
              fill=(255, 226, 140))
    # green ground
    gy = y + int(h * 0.66)
    d.rectangle([x, gy, x + w, y + h], fill=(120, 170, 100))
    d.rectangle([x, gy, x + w, gy + 3], fill=(90, 140, 80))
    # village huts, right
    for (hx, hr) in [(0.82, 16), (0.93, 12)]:
        px = x + int(w * hx)
        d.rectangle([px - hr, gy - 12, px + hr, gy + 2], fill=(170, 130, 90))
        d.polygon([(px - hr - 3, gy - 12), (px + hr + 3, gy - 12), (px, gy - 30)],
                  fill=(120, 88, 50))
    # tree, left
    tx = x + int(w * 0.06)
    d.rectangle([tx - 2, gy - 18, tx + 2, gy], fill=(110, 80, 50))
    d.ellipse([tx - 10, gy - 30, tx + 10, gy - 12], fill=(70, 140, 80))
    # big white clinic tent: rectangular walls + peaked roof (a tent, not a pyramid)
    tx0, ty0 = x + int(w * 0.20), y + int(h * 0.28)
    tw, th = int(w * 0.36), int(h * 0.38)
    d.polygon([(tx0, ty0 + th // 2), (tx0 + tw // 2, ty0),
               (tx0 + tw, ty0 + th // 2)], fill=(248, 248, 244),
              outline=(140, 140, 130), width=2)
    d.rectangle([tx0, ty0 + th // 2, tx0 + tw, ty0 + th], fill=(248, 248, 244),
                outline=(140, 140, 130), width=2)
    d.polygon([(tx0 + tw // 2 - 8, ty0 + th), (tx0 + tw // 2 + 8, ty0 + th),
               (tx0 + tw // 2, ty0 + th - 16)], fill=(60, 70, 80))
    d.rectangle([tx0 + tw // 2 - 9, ty0 + int(th * 0.55), tx0 + tw // 2 + 9,
                 ty0 + int(th * 0.55) + 6], fill=(200, 30, 40))
    d.rectangle([tx0 + tw // 2 - 3, ty0 + int(th * 0.55) - 6, tx0 + tw // 2 + 3,
                 ty0 + int(th * 0.55) + 12], fill=(200, 30, 40))
    # PPE responders in white suits, right of the tent (height scales)
    for (rx, suit) in [(0.62, (245, 245, 240)), (0.72, (230, 235, 245))]:
        px = x + int(w * rx)
        py = gy - 2
        hh = max(18, int(h * 0.40))
        d.ellipse([px - 6, py - hh, px + 6, py - hh + 12], fill=suit,
                  outline=(150, 150, 150), width=1)
        d.rectangle([px - 4, py - hh + 8, px + 4, py - hh + 10], fill=(120, 180, 220))
        d.rectangle([px - 7, py - hh + 12, px + 7, py], fill=suit,
                    outline=(150, 150, 150), width=1)
        d.line([(px - 7, py - 2), (px - 7, py + 6)], fill=(60, 60, 60), width=2)
        d.line([(px + 7, py - 2), (px + 7, py + 6)], fill=(60, 60, 60), width=2)
    # chart board on a stand: real data, not a bare shape
    bx0, by0 = x + int(w * 0.70), y + int(h * 0.08)
    d.rectangle([bx0, by0, bx0 + 56, by0 + 22], fill=(255, 255, 255),
                outline=(120, 120, 110), width=1)
    d.line([(bx0 + 28, by0 + 22), (bx0 + 28, by0 + 30)], fill=(80, 80, 80), width=2)
    d.text((bx0 + 4, by0 + 3), "12,000+", font=F(SANSB, 10), fill=(140, 30, 30))
    d.text((bx0 + 4, by0 + 13), "CASES", font=F(SANSB, 8), fill=(80, 80, 80))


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
# Regions: (name, colour, count) - counts must sum to 42.
REGIONS = [
    ("MIDDLE EAST", (179, 49, 42), 5),
    ("EUROPE", (31, 78, 121), 12),
    ("SOUTH ASIA", (197, 90, 17), 7),
    ("EAST ASIA", (46, 125, 107), 3),
    ("N. AMERICA", (46, 125, 50), 5),
    ("AFRICA", (123, 90, 42), 2),
    ("OCEANIA", (106, 74, 143), 3),
    ("WORLD", (85, 85, 85), 3),
    ("SPORT", (138, 42, 90), 1),
    ("LATIN AMERICA", (16, 120, 90), 1),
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
    (14, "EAST ASIA", "China's drones are reshaping Asia's militaries", "Mint", "DEFENCE"),
    (15, "SOUTH ASIA", "Nepal begins declaring 4,000 missing landslide victims dead", "AP", "DISASTER"),
    (16, "SOUTH ASIA", "Bihar: court quashes early release of ex-MP Anand Mohan", "TOI", "JUSTICE"),
    (17, "SOUTH ASIA", "Bangladesh Speaker: India weakened Pak in 1971", "India Today", "POLITICS"),
    (18, "WORLD", "Anthropic's Claude now turns artifacts into apps", "Mashable", "TECH"),
    (19, "WORLD", "New evidence raises possibility of a giant planet beyond Neptune", "AP", "SPACE"),
    (20, "OCEANIA", "NZ final election results out this afternoon; coalition 67/131", "Newstalk ZB", "ELECTIONS"),
    (21, "OCEANIA", "Black Friday: one in three retailers upping sales", "Consumer NZ", "RETAIL"),
    (22, "EUROPE", "Ferrari boss sets Hamilton/Leclerc target after latest clash", "RacingNews365", "SPORT"),
    (23, "EUROPE", "Eurozone picks de Cos as next ECB president", "Reuters", "ECONOMY"),
    (24, "MIDDLE EAST", "Saudi Arabia intercepts two Houthi missiles toward Riyadh", "Dunya", "WAR"),
    (25, "SOUTH ASIA", "Karachi building collapse kills 4, leaves 17 missing", "Dunya", "DISASTER"),
    (26, "OCEANIA", "Barrett to captain All Blacks for first time vs England", "Newstalk ZB", "SPORT"),
    (27, "N. AMERICA", "US grounds flights to DCA over severe weather", "AP", "WEATHER"),
    (28, "EUROPE", "65 terror suspects held in Mediterranean border operation", "AP", "SECURITY"),
    (29, "EAST ASIA", "Kim Jong Un vows permanent nuclear armament", "AP", "DEFENCE"),
    (30, "EUROPE", "French navy intercepts suspected drug-smuggling vessel", "AP", "SECURITY"),
    (31, "EUROPE", "MEPs urge EU action over Turkey-Libya maritime deal", "AP", "POLITICS"),
    (32, "EAST ASIA", "Thailand, Myanmar agree to oversee border rivers", "AP", "ENVIRONMENT"),
    (33, "MIDDLE EAST", "Gaza mother builds school desks from cardboard", "AP", "WAR"),
    (34, "MIDDLE EAST", "Houthi attack hits oil refinery in south-west Saudi Arabia", "AP", "WAR"),
    (35, "SOUTH ASIA", "GST cancellations go automatic from 1 December", "Mint", "ECONOMY"),
    (36, "AFRICA", "300+ Russians killed as Moscow backs Mali's junta", "The Guardian", "WAR"),
    (37, "EUROPE", "US approves $621.9m F-16 support package for Ukraine", "AP", "DEFENCE"),
    (38, "N. AMERICA", "FAA suspends Miami flights after FedEx jet leaves runway", "AP", "TRANSPORT"),
    (39, "EUROPE", "BBC appeals ruling in Trump $10bn defamation suit", "BBC", "MEDIA"),
    (40, "WORLD", "US clears SpaceX plan for 1,000,000 data satellites", "Reuters", "SPACE"),
    (41, "LATIN AMERICA", "Brazil taps Bradesco chief Trabuco as finance minister", "Reuters", "ECONOMY"),
    (42, "EUROPE", "UK signs £8bn submarine contract to boost readiness", "Reuters", "DEFENCE"),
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
    ("00:03", "Ebola passes 12,000"),
    ("00:22", "UK migration lowest"),
    ("01:03", "Kuwait drone strike"),
    ("02:11", "Depardieu trial"),
    ("02:26", "Hamas weighs reply"),
    ("03:31", "Tanker capsizes"),
    ("04:50", "China tariff vow"),
]

DATECHECK = [
    ("US tariffs on 14 economies", "proposed 26 Nov"),
    ("Macy's parade postponement announced", "26 Nov"),
    ("India marks 18 years since 26/11", "26 Nov"),
    ("Cairo tanker fire", "26 Nov"),
    ("Kyiv shopping-centre strike", "26 Nov"),
    ("Bangkok refinery fire", "26 Nov"),
    ("West Java mine flood", "26 Nov"),
    ("DR Congo Ebola 12,021 figure", "26 Nov"),
    ("Bank of Korea rate hike", "26 Nov"),
]
NOTYET = ("Not yet: Macy's 100th parade (Sat 28 Nov) · Gukesh–Sindarov Game 3 "
          "started 26 Nov — only its draw was reported 27 Nov")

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


# Map pins: story n -> (fx, fy, label, label dx, label dy). fx/fy are fractions
# of the map area, placed near the true location but spaced for legibility
# (London/Paris/Brussels/Geneva sit within a few degrees of each other).
MAP_PINS = {
    1: (0.60, 0.39, "Kuwait", 10, -12),
    2: (0.445, 0.17, "London", -42, -12),
    3: (0.26, 0.285, "New York", 10, -4),
    4: (0.55, 0.37, "Gaza", 10, 2),
    5: (0.435, 0.36, "Ibiza", -38, 10),
    6: (0.51, 0.27, "Geneva", 10, -2),
    7: (0.18, 0.34, "U.S.", -10, 12),
    8: (0.68, 0.395, "New Delhi", 10, -12),
    9: (0.70, 0.45, "", 0, 0),
    10: (0.29, 0.30, "Washington", 10, 8),
    11: (0.465, 0.24, "Paris", -10, 10),
    12: (0.53, 0.67, "DR Congo", 10, 2),
    13: (0.49, 0.17, "Brussels", 10, -12),
}


def draw_map(img, x, y, w, h, pins):
    """Full-width story locator: continents, numbered pins, place labels.

    Drawn into a temp buffer (clipped to the frame) so the cropped lat band
    (72..-38, which fills the strip with land instead of a flat sliver)
    cannot spill over the header above it.
    """
    buf = Image.new("RGB", (w, h), (198, 214, 226))
    d = ImageDraw.Draw(buf)
    # graticule dots
    for gx in range(8, w - 4, 12):
        for gy in range(6, h - 4, 12):
            d.ellipse([gx, gy, gx + 1, gy + 1], fill=(170, 190, 205))
    def px(lon, lat):
        return (6 + (lon + 170) / 360.0 * (w - 12),
                6 + (72 - lat) / 110.0 * (h - 12))
    for poly in CONTINENTS:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=(225, 222, 205),
                  outline=(160, 155, 140))
    # pins + labels (labels drawn AFTER pins, text after art)
    lf = F(SANSB, 8)
    for n, (fx, fy, label, ldx, ldy) in pins:
        cx = int(fx * w)
        cy = int(fy * h)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = F(SANSB, 9)
        t = str(n)
        d.text((cx - f.getlength(t) / 2, cy - 5), t, font=f, fill=(255, 255, 255))
        if label:
            lx = cx + ldx
            ly = cy + ldy
            lx = max(2, min(lx, w - int(lf.getlength(label)) - 2))
            d.line([(cx, cy), (lx + (4 if ldx >= 0 else lf.getlength(label) - 4), ly + 4)],
                   fill=(90, 90, 90), width=1)
            d.text((lx, ly), label, font=lf, fill=(122, 20, 24))
    d.text((w - 132, h - 10), "PINS SPACED FOR LEGIBILITY",
           font=F(SANS, 7), fill=(90, 90, 90))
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
    rt = "42 STORIES  ·  10 REGIONS  ·  20 FIELDS  ·  FIRST REPORTED FRI 27 NOV 2026"
    d.text((W - M - rf.getlength(rt), y + 2), rt, font=rf, fill=RED)
    y += 26
    d.line([(M, y), (W - M, y)], fill=INK, width=3)
    y += 8
    df = F(SERIFB, 44)
    date = "Friday 27 November 2026"
    d.text(((W - df.getlength(date)) / 2, y), date, font=df, fill=INK)
    y += 54
    deck = ("Iranian drone kills two in Kuwait  ·  UK migration lowest since 1997  ·  "
            "Storms ground Thanksgiving travel")
    d.text(((W - F(SERIFI, 15).getlength(deck)) / 2, y), deck,
           font=F(SERIFI, 15), fill=(50, 50, 50))
    y += 18
    d.line([(M, y), (W - M, y)], fill=INK, width=2)

    # ---- stat strip
    y += 6
    stat_h = 44
    bw = CW // 6
    for i, (num, lab) in enumerate(STATS):
        bx = M + i * bw
        if i:
            d.line([(bx, y), (bx, y + stat_h)], fill=(200, 195, 180), width=1)
        nf = F(SERIFB, 27)
        d.text((bx + 8, y + 1), num, font=nf, fill=RED)
        para(d, bx + 8, y + 28, lab, F(SANS, 9), (60, 60, 60), bw - 14,
             lh=9, max_lines=2)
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
    y += 11

    # ---- 3 leads
    lead_scene_h = 100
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
        clip_scene(img, lx, sy, colw, lead_scene_h, SCENES[s["scene"]])
        d.rectangle([lx, sy, lx + colw, sy + lead_scene_h], outline=(120, 115, 105), width=1)
        hy = sy + lead_scene_h + 6
        hy = para(d, lx, hy, s["head"], F(SERIFB, 20), INK, colw, lh=20, max_lines=2)
        hy = para(d, lx, hy + 2, s["body"], F(SANS, 11), (45, 45, 45), colw,
                  lh=13, max_lines=2)
        hy = para(d, lx, hy + 3, "WHY IT MATTERS - " + s["why"],
                  F(SANSB, 10), (90, 30, 30), colw, lh=13, max_lines=1)
        d.text((lx, hy + 3), "SOURCE: " + s["source"], font=F(SANS, 9), fill=GREY)
        lead_bottom = max(lead_bottom, hy + 16)
    y = lead_bottom
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- mid grid: 10 stories, 5 cols x 2 rows
    # Fixed mids (4,5,7,8,11,12) use the full redrawn scenes; 6/9/10/13 keep
    # their mini banners. ALL scenes go through clip_scene: nothing may
    # cross the card frame (KELUAR KOTAK rule).
    y += 6
    mid_scene_h = 52
    MID_SCENE = {4: "gaza", 5: "tanker", 7: "spacex", 8: "court",
                 11: "depardieu", 12: "ebola"}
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
            if s["n"] in MID_SCENE:
                clip_scene(img, mx, sy, mcw, mid_scene_h, SCENES[MID_SCENE[s["n"]]])
            else:
                k = MID_KIND[s["n"]]
                clip_scene(img, mx, sy, mcw, mid_scene_h,
                           lambda dd, xx, yy, ww, hh, kk=k: mini(dd, xx, yy, ww, hh, kk))
            d.rectangle([mx, sy, mx + mcw, sy + mid_scene_h],
                        outline=(120, 115, 105), width=1)
            hy = sy + mid_scene_h + 4
            hy = para(d, mx, hy, s["head"], F(SERIFB, 12), INK, mcw, lh=14, max_lines=2)
            hy = para(d, mx, hy + 1, s["body"], F(SANS, 9), (45, 45, 45), mcw,
                      lh=11, max_lines=2)
            d.text((mx, hy + 1), "SOURCE: " + s["source"], font=F(SANS, 8), fill=GREY)
    y = y + 2 * mrow_h + 8 + 2
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- full-width map + ALSO list (3 columns)
    y += 6
    d.text((M, y), "WHERE IT HAPPENED  —  STORY LOCATOR, STORIES 1–13",
           font=F(SANSB, 11), fill=INK)
    d.text((W - M - F(SANSB, 11).getlength("ALSO ON FRIDAY — 29 MORE STORIES"), y),
           "ALSO ON FRIDAY — 29 MORE STORIES",
           font=F(SANSB, 11), fill=INK)
    y += 16
    map_h = 92
    pins = [(s["n"], MAP_PINS[s["n"]]) for s in LEADS + MIDS]
    draw_map(img, M, y, CW, map_h, pins)
    d.rectangle([M, y, M + CW, y + map_h], outline=(120, 115, 105), width=1)
    y += map_h + 3
    ncols = 3
    colw_a = CW // ncols
    per_col = (len(ALSO) + ncols - 1) // ncols
    for ci in range(ncols):
        cx = M + ci * colw_a
        cwid = colw_a - 8
        for j, (n, region, head, src, field) in enumerate(
                ALSO[ci * per_col:(ci + 1) * per_col]):
            ly = y + j * 9
            sf = F(SANS, 8)
            sw = sf.getlength(src)
            hf = F(SANS, 9)
            htxt = head
            while hf.getlength(htxt) > cwid - 24 - sw - 8 and len(htxt) > 4:
                htxt = htxt[:-2]
            if hf.getlength(head) > cwid - 24 - sw - 8:
                htxt = htxt + "…"
            d.text((cx, ly), f"{n}.", font=F(SANSB, 9), fill=RCOL[region])
            d.text((cx + 20, ly), htxt, font=hf, fill=INK)
            d.text((cx + cwid - sw, ly), src, font=sf, fill=GREY)
    y += per_col * 9 + 4
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # ---- UTC timeline, one line
    y += 4
    items = "   ·   ".join(f"{t}  {ev}" for t, ev in TIMELINE)
    tf = F(SANS, 9)
    while tf.getlength(items) > CW - 100 and len(items) > 4:
        items = items[:-2]
    if tf.getlength("   ·   ".join(f"{t}  {ev}" for t, ev in TIMELINE)) > CW - 100:
        items = items + "…"
    d.text((M, y), "THE DAY IN UTC", font=F(SANSB, 10), fill=INK)
    d.text((M + 96, y), items, font=tf, fill=INK)
    y += 11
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
        cy = y + (i // 3) * 10
        d.text((cx, cy), "x  " + ev, font=F(SANS, 10), fill=(70, 70, 70))
        d.text((cx + CW // 3 - 92, cy), "- " + when, font=F(SANS, 10), fill=RED)
    y += ((len(DATECHECK) + 2) // 3) * 10 + 4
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
