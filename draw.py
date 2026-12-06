#!/usr/bin/env python3
"""Render the 5 December 2026 news-image entry: one 1024 x 1024 PNG.

This file rebuilds the front page from scratch. It keeps the winning
shape of the 3 December winner -- masthead, figures strip, three feature
stories, ten pictured stories, a world map with thirteen pins, sixteen
briefs and an exclusion strip -- but every helper, painter and layout
routine here was written anew for this edition. The twenty-nine stories
are the same verified 5 December items as before: three leads, ten
medium stories with drawn scenes and sixteen briefs.

The picture is deterministic: fixed coordinates, no clock, no network
and no randomness, so repeated runs paint identical pixels.
"""

from math import cos, pi, radians, sin

from PIL import Image
from PIL import ImageDraw, ImageFont

PAGE = (1024, 1024)
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

PAL = {
    "navy": (14, 36, 64),
    "gold": (217, 164, 65),
    "red": (200, 16, 46),
    "ink": (26, 26, 26),
    "grey": (96, 96, 96),
    "pale": (216, 216, 216),
    "edge": (208, 208, 208),
    "green": (30, 125, 50),
    "blue": (21, 101, 192),
    "orange": (230, 81, 0),
    "maroon": (150, 24, 34),
    "land": (232, 223, 200),
    "coast": (201, 191, 165),
    "paper": (255, 255, 255),
    "soft": (60, 60, 60),
    "faint": (90, 90, 90),
}

STATUS = {
    "CONFIRMED": "green",
    "OFFICIAL": "blue",
    "REPORTED": "orange",
    "CLAIM": "maroon",
}

_FONT_FILES = {
    "serif-bold": "DejaVuSerif-Bold.ttf",
    "sans": "DejaVuSans.ttf",
    "sans-bold": "DejaVuSans-Bold.ttf",
}
_FONT_CACHE = {}


def typeface(style, size):
    """Load (and cache) one DejaVu face at the requested size."""
    key = (style, size)
    if key not in _FONT_CACHE:
        path = FONT_DIR + "/" + _FONT_FILES[style]
        _FONT_CACHE[key] = ImageFont.truetype(path, size)
    return _FONT_CACHE[key]


def status_fill(kind):
    """Fill colour for a verification badge."""
    return PAL[STATUS[kind]]


def box(cv, x0, y0, x1, y1, fill=None, line=None, lw=1, rounded=0):
    """Filled / outlined rectangle, optionally with rounded corners."""
    if rounded:
        cv.rounded_rectangle([x0, y0, x1, y1], radius=rounded,
                             fill=fill, outline=line, width=lw)
    else:
        cv.rectangle([x0, y0, x1, y1], fill=fill, outline=line, width=lw)


def oval(cv, x0, y0, x1, y1, fill=None, line=None, lw=1):
    """Ellipse inside the given bounding box."""
    cv.ellipse([x0, y0, x1, y1], fill=fill, outline=line, width=lw)


def disc(cv, cx, cy, r, fill=None, line=None, lw=1):
    """Circle centred on (cx, cy)."""
    cv.ellipse([cx - r, cy - r, cx + r, cy + r],
               fill=fill, outline=line, width=lw)


def seg(cv, points, color, width=1):
    """Polyline through the given points."""
    cv.line(points, fill=color, width=width)


def poly(cv, points, fill=None, line=None):
    """Filled polygon, optionally outlined."""
    cv.polygon(points, fill=fill, outline=line)


def label(cv, xy, text, style, size, color, anchor="la"):
    """One line of text at xy, in the named face."""
    cv.text(xy, text, font=typeface(style, size), fill=color, anchor=anchor)


def fit_words(text, fnt, width, limit=None):
    """Greedy word wrap to pixel width; overflow is cut with ' ...'."""
    words = text.split()
    lines, current = [], []
    for word in words:
        joined = " ".join(current + [word])
        if fnt.getlength(joined) <= width:
            current.append(word)
        elif current:
            lines.append(" ".join(current))
            current = [word]
        else:
            current = [word]
    if current:
        lines.append(" ".join(current))
    if limit is not None and len(lines) > limit:
        lines = lines[:limit]
        last = lines[-1]
        while last and fnt.getlength(last + " ...") > width:
            last = last[:-1]
        lines[-1] = last.rstrip() + " ..."
    return lines


def stack(cv, lines, x, y, style, size, color, leading):
    """Draw wrapped lines top to bottom; returns the next free y."""
    fnt = typeface(style, size)
    for line in lines:
        cv.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def chip(cv, right, top, text, bg, size=9):
    """Small right-anchored badge; returns its left edge."""
    fnt = typeface("sans-bold", size)
    w = int(fnt.getlength(text)) + 12
    box(cv, right - w, top, right, top + 16, fill=bg, rounded=3)
    cv.text((right - w + 6, top + 3), text, font=fnt, fill=PAL["paper"])
    return right - w


def starburst(cv, cx, cy, inner, outer, color, thick=5):
    """Twelve rays fanning out from a centre point."""
    for deg in range(0, 360, 30):
        ang = radians(deg)
        cv.line([cx + inner * cos(ang), cy + inner * sin(ang),
                 cx + outer * cos(ang), cy + outer * sin(ang)],
                fill=color, width=thick)


def shorten(text, fnt, width):
    """Cut text to fit width, marking the cut with an ellipsis."""
    out = text
    while out and fnt.getlength(out) > width:
        out = out[:-1]
    if out != text:
        out = out.rstrip() + "…"
    return out


# ---------------------------------------------------------------- scenes
# Each painter receives the canvas plus the top-left corner, width and
# height of its scene box, and draws an editorial illustration inside it.


def paint_firing_squad(cv, ox, oy, w, h):
    """Grey wall, execution chair, a row of rifles, small US flag."""
    box(cv, ox, oy, ox + w, oy + h, fill=(206, 210, 214))
    box(cv, ox, oy + h - 18, ox + w, oy + h, fill=(140, 146, 152))
    fx, fy = ox + 12, oy + 10
    bands = [(200, 16, 46), PAL["paper"], (200, 16, 46),
             PAL["paper"], (200, 16, 46)]
    for i, band in enumerate(bands):
        box(cv, fx, fy + i * 4, fx + 44, fy + i * 4 + 4, fill=band)
    box(cv, fx, fy, fx + 18, fy + 12, fill=PAL["navy"])
    cx = ox + w // 2
    box(cv, cx - 16, oy + h - 62, cx + 16, oy + h - 18, fill=(90, 60, 30))
    box(cv, cx - 16, oy + h - 92, cx + 16, oy + h - 62, fill=(110, 74, 40))
    box(cv, cx - 10, oy + h - 104, cx + 10, oy + h - 92, fill=(60, 60, 60))
    for shot in range(7):
        rx = ox + w - 30 - shot * 14
        seg(cv, [(rx, oy + 26), (rx - 8, oy + 74)], (40, 40, 40), width=4)
        seg(cv, [(rx - 4, oy + 26), (rx + 4, oy + 26)], (40, 40, 40), width=3)
    label(cv, (ox + w - 12, oy + h - 34), "1:17 PM", "sans-bold", 11,
          (60, 60, 60), anchor="ra")


def paint_riyadh(cv, ox, oy, w, h):
    """Night sky over Riyadh, missile arc, intercept burst."""
    box(cv, ox, oy, ox + w, oy + h, fill=(24, 42, 78))
    for star_x, star_y in ((30, 18), (90, 10), (160, 22), (230, 12), (280, 20)):
        disc(cv, ox + star_x + 1, oy + star_y + 1, 2, fill=PAL["paper"])
    for tx, th in ((16, 46), (48, 70), (84, 56), (200, 62), (236, 48), (268, 66)):
        box(cv, ox + tx, oy + h - 14 - th, ox + tx + 26, oy + h - 14,
            fill=(70, 90, 125))
        wy = oy + h - 8 - th
        while wy < oy + h - 18:
            box(cv, ox + tx + 5, wy, ox + tx + 9, wy + 5, fill=(255, 214, 90))
            wy += 12
    arc = []
    for step in range(0, 101, 5):
        arc.append((ox + 30 + (w - 90) * step / 100,
                    oy + h - 30 - 64 * sin(pi * step / 100)))
    seg(cv, arc, (255, 190, 40), width=3)
    ex, ey = arc[-1]
    poly(cv, [(ex - 4, ey + 2), (ex + 10, ey - 8), (ex + 16, ey + 6)],
         fill=(255, 190, 40))
    bx, by = ox + w // 2 + 30, oy + 34
    starburst(cv, bx, by, 8, 22, (255, 140, 0), thick=4)
    disc(cv, bx, by, 9, fill=(255, 210, 60))
    box(cv, ox, oy + h - 14, ox + w, oy + h, fill=(16, 28, 54))


def paint_mine(cv, ox, oy, w, h):
    """Desert mountains, mine camp, blast at the gate, truck."""
    box(cv, ox, oy, ox + w, oy + h, fill=(238, 222, 190))
    disc(cv, ox + w - 30, oy + 26, 16, fill=(255, 200, 80))
    poly(cv, [(ox, oy + h), (ox + 70, oy + 30), (ox + 140, oy + h)],
         fill=(170, 140, 100))
    poly(cv, [(ox + 100, oy + h), (ox + 180, oy + 18), (ox + 260, oy + h)],
         fill=(150, 120, 88))
    box(cv, ox, oy + h - 34, ox + w, oy + h, fill=(200, 175, 130))
    for i, bx in enumerate([18, 62, 106]):
        shade = (120, 120, 120) if i % 2 else (100, 100, 100)
        box(cv, ox + bx, oy + h - 62, ox + bx + 34, oy + h - 34, fill=shade)
        box(cv, ox + bx + 6, oy + h - 54, ox + bx + 12, oy + h - 46,
            fill=(255, 214, 90))
    box(cv, ox + 160, oy + h - 62, ox + 166, oy + h - 34, fill=(60, 60, 60))
    box(cv, ox + 196, oy + h - 62, ox + 202, oy + h - 34, fill=(60, 60, 60))
    gx, gy = ox + 181, oy + h - 66
    starburst(cv, gx, gy, 10, 26, (255, 140, 0), thick=5)
    disc(cv, gx, gy, 13, fill=(255, 190, 40))
    box(cv, ox + 220, oy + h - 52, ox + 262, oy + h - 34, fill=(40, 44, 52))
    box(cv, ox + 244, oy + h - 64, ox + 262, oy + h - 52, fill=(40, 44, 52))
    for wx in (228, 252):
        disc(cv, ox + wx + 6, oy + h - 30, 6, fill=(20, 20, 20))


def paint_asteroid(cv, ox, oy, w, h):
    """Deep space, lumpy asteroid, probe arm reaching down."""
    box(cv, ox, oy, ox + w, oy + h, fill=(12, 16, 34))
    for star_x, star_y in ((20, 14), (60, 30), (120, 10), (170, 26), (40, 52)):
        disc(cv, ox + star_x + 1, oy + star_y + 1, 1, fill=PAL["paper"])
    ax, ay = ox + w // 2 - 10, oy + h - 66
    oval(cv, ax - 42, ay - 26, ax + 42, ay + 26, fill=(150, 140, 125))
    oval(cv, ax - 20, ay - 18, ax - 2, ay - 4, fill=(120, 110, 95))
    oval(cv, ax + 8, ay + 2, ax + 26, ay + 16, fill=(120, 110, 95))
    oval(cv, ax - 34, ay + 4, ax - 18, ay + 14, fill=(170, 160, 145))
    px = ox + w // 2
    box(cv, px - 26, oy + 10, px + 26, oy + 30, fill=(200, 200, 205))
    box(cv, px - 34, oy + 16, px - 26, oy + 24, fill=PAL["blue"])
    box(cv, px + 26, oy + 16, px + 34, oy + 24, fill=PAL["blue"])
    seg(cv, [(px, oy + 30), (px - 8, ay - 24)], (220, 220, 220), width=3)
    seg(cv, [(px - 8, ay - 24), (px - 14, ay - 12)], (220, 220, 220), width=3)
    disc(cv, px - 14, ay - 10, 6, fill=(255, 210, 60))
    box(cv, ox, oy + h - 8, ox + w, oy + h, fill=(30, 34, 52))


def paint_ballot(cv, ox, oy, w, h):
    """Ballot drum with marbles, polling-station green."""
    box(cv, ox, oy, ox + w, oy + h, fill=(226, 238, 226))
    disc(cv, ox + 33, oy + 31, 19, fill=(255, 190, 40))
    dx = ox + w // 2
    box(cv, dx - 44, oy + 30, dx + 44, oy + h - 12, fill=(90, 110, 130))
    oval(cv, dx - 44, oy + 22, dx + 44, oy + 40, fill=(140, 160, 180))
    oval(cv, dx - 30, oy + 26, dx + 30, oy + 36, fill=(40, 50, 60))
    marbles = ((dx - 18, oy + 8, (200, 16, 46)),
               (dx + 6, oy + 2, (21, 101, 192)),
               (dx + 22, oy + 12, (30, 125, 50)))
    for mx, my, col in marbles:
        disc(cv, mx, my, 6, fill=col, line=PAL["paper"])
    for i, qx in enumerate([24, 52, 80]):
        tone = (60, 90, 60) if i % 2 == 0 else (200, 120, 40)
        disc(cv, ox + qx + 7, oy + h - 19, 7, fill=tone)
    box(cv, ox + w - 52, oy + h - 30, ox + w - 16, oy + h - 12,
        fill=PAL["paper"], line=(120, 120, 120))
    label(cv, (ox + w - 34, oy + h - 28), "7", "sans-bold", 13, PAL["red"],
          anchor="ma")


def paint_mi6(cv, ox, oy, w, h):
    """Dark stage, podium, screen with the casualty figure.

    The screen text stays fully readable: the podium and the microphone
    stand clear of it, the microphone on a side stand to the right.
    """
    box(cv, ox, oy, ox + w, oy + h, fill=(28, 34, 48))
    box(cv, ox + 12, oy + 10, ox + w - 68, oy + 52, fill=(240, 240, 235))
    mid = ox + (w - 56) // 2
    label(cv, (mid, oy + 12), "1.6M LOST", "sans-bold", 13, PAL["red"],
          anchor="ma")
    label(cv, (mid, oy + 29), "600K KILLED", "sans-bold", 11, PAL["ink"],
          anchor="ma")
    cx = ox + w // 2
    poly(cv, [(cx - 30, oy + h - 8), (cx - 22, oy + h - 38),
              (cx + 22, oy + h - 38), (cx + 30, oy + h - 8)],
         fill=(90, 70, 50))
    seg(cv, [(cx + 36, oy + h - 38), (cx + 36, oy + h - 54)],
        (220, 220, 220), width=3)
    disc(cv, cx + 36, oy + h - 55, 5, fill=(220, 220, 220))
    box(cv, ox + 10, oy + 62, ox + 34, oy + 80, fill=(0, 36, 125))
    seg(cv, [(ox + 10, oy + 62), (ox + 34, oy + 80)], PAL["paper"], width=3)
    seg(cv, [(ox + 34, oy + 62), (ox + 10, oy + 80)], PAL["paper"], width=3)


def paint_water_cannon(cv, ox, oy, w, h):
    """Two ships, water jets arcing between them."""
    box(cv, ox, oy, ox + w, oy + h, fill=(168, 205, 226))
    box(cv, ox, oy + h - 40, ox + w, oy + h, fill=(38, 90, 130))
    poly(cv, [(ox + 12, oy + h - 52), (ox + 96, oy + h - 52),
              (ox + 84, oy + h - 40), (ox + 24, oy + h - 40)],
         fill=(230, 230, 230))
    box(cv, ox + 30, oy + h - 70, ox + 62, oy + h - 52, fill=(200, 16, 46))
    for jx, jy in ((ox + 100, oy + 34), (ox + 116, oy + 44)):
        jet = [(jx + t * 0.5, jy + 18 * sin(pi * t / 100))
               for t in range(0, 101, 10)]
        seg(cv, jet, PAL["paper"], width=4)
    poly(cv, [(ox + 150, oy + h - 52), (ox + w - 14, oy + h - 52),
              (ox + w - 26, oy + h - 40), (ox + 162, oy + h - 40)],
         fill=(60, 80, 100))
    box(cv, ox + 168, oy + h - 68, ox + 190, oy + h - 52, fill=PAL["paper"])
    disc(cv, ox + 28, oy + 26, 14, fill=(255, 214, 90))


def paint_lock(cv, ox, oy, w, h):
    """Padlock over circuit lines, AI chip glow."""
    box(cv, ox, oy, ox + w, oy + h, fill=(24, 54, 96))
    gy = oy + 14
    while gy < oy + h - 10:
        seg(cv, [(ox + 8, gy), (ox + w - 8, gy)], (40, 75, 125), width=1)
        gy += 22
    chx, chy = ox + w // 2 - 24, oy + 12
    box(cv, chx, chy, chx + 48, chy + 48, fill=(118, 185, 0))
    box(cv, chx + 11, chy + 11, chx + 37, chy + 37, fill=(24, 54, 96))
    label(cv, (chx + 16, chy + 17), "AI", "sans-bold", 13, (118, 185, 0))
    for pin_x in range(chx + 5, chx + 45, 10):
        seg(cv, [(pin_x, chy - 6), (pin_x, chy)], PAL["gold"], width=2)
        seg(cv, [(pin_x, chy + 48), (pin_x, chy + 54)], PAL["gold"], width=2)
    lx, ly = ox + w // 2 - 20, oy + h - 34
    box(cv, lx, ly, lx + 40, ly + 26, fill=(255, 210, 60))
    cv.arc([lx + 8, ly - 14, lx + 32, ly + 6], 180, 360,
           fill=(255, 210, 60), width=4)
    disc(cv, lx + 20, ly + 12, 4, fill=(24, 54, 96))
    seg(cv, [(lx + 20, ly + 15), (lx + 20, ly + 22)], (24, 54, 96), width=3)


def paint_bitcoin(cv, ox, oy, w, h):
    """Falling chart, big gold coin."""
    box(cv, ox, oy, ox + w, oy + h, fill=PAL["paper"])
    gy = oy + 12
    while gy < oy + h - 10:
        seg(cv, [(ox + 8, gy), (ox + w - 8, gy)], (235, 235, 235), width=1)
        gy += 20
    pts = [(ox + 12, oy + 20), (ox + 44, oy + 28), (ox + 76, oy + 24),
           (ox + 108, oy + 42), (ox + 140, oy + 40), (ox + 168, oy + 62),
           (ox + w - 12, oy + h - 16)]
    cv.line(pts, fill=(200, 16, 46), width=4, joint="curve")
    tip_x, tip_y = pts[-1]
    poly(cv, [(tip_x - 14, tip_y - 12), (tip_x + 2, tip_y + 2),
              (tip_x - 2, tip_y - 16)], fill=(200, 16, 46))
    cx, cy = ox + 34, oy + h - 30
    disc(cv, cx, cy, 18, fill=(247, 147, 26))
    # Plain "B": the Bitcoin glyph is not in this font.
    label(cv, (cx, cy - 11), "B", "sans-bold", 20, PAL["paper"], anchor="ma")


def paint_vial(cv, ox, oy, w, h):
    """Medicine vial and syringe on a clean clinic green."""
    box(cv, ox, oy, ox + w, oy + h, fill=(222, 240, 228))
    disc(cv, ox + 30, oy + 28, 18, fill=PAL["paper"])
    label(cv, (ox + 30, oy + 18), "+", "sans-bold", 22, PAL["green"],
          anchor="ma")
    vx, vy = ox + w // 2 - 14, oy + 34
    box(cv, vx, vy, vx + 28, vy + 42, fill=PAL["paper"], line=(120, 120, 120))
    box(cv, vx + 4, vy - 8, vx + 24, vy, fill=PAL["green"])
    box(cv, vx + 4, vy + 16, vx + 24, vy + 34, fill=(180, 220, 190))
    sx, sy = ox + w - 62, oy + h - 40
    seg(cv, [(sx, sy), (sx + 34, sy - 34)], (150, 150, 150), width=5)
    poly(cv, [(sx + 34, sy - 34), (sx + 46, sy - 46), (sx + 40, sy - 28)],
         fill=(200, 200, 200))
    box(cv, sx - 8, sy - 2, sx + 6, sy + 12, fill=PAL["blue"])
    label(cv, (ox + 14, oy + h - 22), "$40 / YEAR", "sans-bold", 12,
          PAL["green"])


def paint_capitol(cv, ox, oy, w, h):
    """Capitol dome silhouette, dollar sign."""
    box(cv, ox, oy, ox + w, oy + h, fill=(226, 232, 240))
    cx = ox + w // 2
    box(cv, cx - 56, oy + h - 26, cx + 56, oy + h - 10, fill=(90, 100, 115))
    poly(cv, [(cx - 36, oy + h - 26), (cx, oy + h - 56),
              (cx + 36, oy + h - 26)], fill=(90, 100, 115))
    box(cv, cx - 3, oy + h - 68, cx + 3, oy + h - 56, fill=(90, 100, 115))
    for pillar in (cx - 48, cx - 24, cx, cx + 24):
        box(cv, pillar, oy + h - 26, pillar + 10, oy + h - 10,
            fill=(245, 245, 245))
    disc(cv, ox + w - 32, oy + 30, 20, fill=(255, 210, 60))
    label(cv, (ox + w - 32, oy + 16), "$", "sans-bold", 22, (120, 90, 0),
          anchor="ma")


def paint_football(cv, ox, oy, w, h):
    """Green pitch, goal, ball."""
    box(cv, ox, oy, ox + w, oy + h, fill=(60, 140, 70))
    box(cv, ox + 8, oy + 8, ox + w - 8, oy + h - 8, line=PAL["paper"], lw=2)
    seg(cv, [(ox + w // 2, oy + 8), (ox + w // 2, oy + h - 8)],
        PAL["paper"], width=2)
    disc(cv, ox + w // 2, oy + h // 2, 16, line=PAL["paper"], lw=2)
    box(cv, ox + w - 40, oy + 18, ox + w - 10, oy + 52,
        line=PAL["paper"], lw=3)
    bx, by = ox + w // 2 - 20, oy + h - 30
    disc(cv, bx, by, 13, fill=PAL["paper"], line=(40, 40, 40))
    poly(cv, [(bx, by - 6), (bx + 5, by - 2), (bx + 3, by + 5),
              (bx - 3, by + 5), (bx - 5, by - 2)], fill=(40, 40, 40))


def paint_protest(cv, ox, oy, w, h):
    """Crowd heads and placards."""
    box(cv, ox, oy, ox + w, oy + h, fill=(238, 232, 222))
    disc(cv, ox + 32, oy + 26, 16, fill=(255, 190, 40))
    for px, py in ((ox + 20, oy + 16), (ox + 96, oy + 10), (ox + 150, oy + 20)):
        box(cv, px, py, px + 44, py + 22, fill=PAL["paper"],
            line=(120, 120, 120))
        seg(cv, [(px + 6, py + 8), (px + 38, py + 8)], PAL["red"], width=3)
        seg(cv, [(px + 6, py + 15), (px + 30, py + 15)], (60, 60, 60), width=2)
        seg(cv, [(px + 20, py + 22), (px + 20, py + 40)], (90, 90, 90), width=2)
    for i, hx in enumerate([14, 48, 82, 116, 150]):
        skin = (150, 110, 80) if i % 2 else (90, 70, 50)
        shirt = (40, 60, 90) if i % 2 else (120, 40, 40)
        disc(cv, ox + hx + 13, oy + h - 27, 13, fill=skin)
        box(cv, ox + hx - 2, oy + h - 16, ox + hx + 28, oy + h - 8, fill=shirt)


PAINTERS = {
    1: paint_firing_squad,
    2: paint_riyadh,
    3: paint_mine,
    4: paint_asteroid,
    5: paint_ballot,
    6: paint_mi6,
    7: paint_water_cannon,
    8: paint_lock,
    9: paint_bitcoin,
    10: paint_vial,
    11: paint_capitol,
    12: paint_football,
    13: paint_protest,
}


# ---------------------------------------------------------------- data
# Story text (titles, decks, notes, sources, badges) is kept exactly as
# verified: every item happened or first broke on 5 December 2026.

FIGURES = [
    {"num": "14", "cap": "soldiers in the Hasan firing squad; 4 fired live rounds"},
    {"num": "8", "cap": "killed in the Reko Diq mine attack in Pakistan"},
    {"num": "600,000+", "cap": "Russian troops killed in Ukraine, MI6 chief says"},
    {"num": "$41,399", "cap": "Bitcoin after a 13.8% slide on Saturday"},
    {"num": "1.15m", "cap": "registered voters in Gambia's presidential vote"},
    {"num": "$40", "cap": "a year's HIV prevention per person in Zambia"},
]

FEATURES = [
    {
        "n": 1,
        "section": "US · JUSTICE",
        "title": "Fort Hood gunman executed by firing squad",
        "deck": "Nidal Hasan, who killed 13 in 2009, was shot by a 14-soldier squad — the first since WWII.",
        "note": "WHY IT MATTERS: First military firing squad since 1945; courts rejected his last appeals hours earlier.",
        "src": "AP · CNN",
        "status": "CONFIRMED",
        "tag": "14 SOLDIERS",
    },
    {
        "n": 2,
        "section": "SAUDI ARABIA · WAR",
        "title": "Saudi coalition vows 'decisive reply' to Houthis",
        "deck": "A Houthi missile hit a pier at Farasan port; another aimed at Riyadh was intercepted.",
        "note": "WHY IT MATTERS: The exchange shatters a 2022 truce and puts Gulf shipping back in the firing line.",
        "src": "Reuters · SPA",
        "status": "CONFIRMED",
        "tag": "DECISIVE REPLY",
    },
    {
        "n": 3,
        "section": "PAKISTAN · TERROR",
        "title": "Gunmen storm Reko Diq mine; 8 killed, 30 held",
        "deck": "Militants blasted into Barrick's copper-gold camp in Balochistan; 950 staff were rescued.",
        "note": "WHY IT MATTERS: A giant undeveloped copper-gold deposit; Australians and South Africans among the hostages.",
        "src": "CNN · AP",
        "status": "REPORTED",
        "tag": "30 HOSTAGES",
    },
]


MEDIUM = [
    {
        "n": 4,
        "section": "CHINA · SPACE",
        "title": "Tianwen-2 scoops first samples off asteroid Kamoʻoalewa",
        "deck": "China's probe touched the 18-metre rock at 03:59 UTC; samples return in late 2027.",
        "src": "CNSA · SpaceNews",
        "status": "OFFICIAL",
        "tag": "03:59 UTC",
    },
    {
        "n": 5,
        "section": "GAMBIA · ELECTION",
        "title": "Gambians vote as Barrow seeks a third term",
        "deck": "1.15m voters drop marbles into drums for 7 candidates; no run-off, results due Sunday.",
        "src": "Reuters · AP",
        "status": "CONFIRMED",
        "tag": "1.15M VOTERS",
    },
    {
        "n": 6,
        "section": "UK · INTELLIGENCE",
        "title": "MI6 chief: 600,000 Russian troops killed in Ukraine",
        "deck": "Blaise Metreweli tells the Doha Forum Russia has lost 1.6m casualties and warns of AI peril.",
        "src": "AP · Sky News",
        "status": "OFFICIAL",
        "tag": "1.6M LOST",
    },
    {
        "n": 7,
        "section": "CHINA · SEA",
        "title": "China fires water cannon at Philippine vessel",
        "deck": "The coast guard says it took 'necessary measures' near a research ship.",
        "src": "Reuters",
        "status": "OFFICIAL",
        "tag": "WATER CANNON",
    },
    {
        "n": 8,
        "section": "US · TECH",
        "title": "OpenAI and Anthropic rush to shield encryption from AI",
        "deck": "Both speed up safeguards as the NSA warns AI threatens the maths behind the internet.",
        "src": "Reuters",
        "status": "REPORTED",
        "tag": "POST-QUANTUM",
    },
    {
        "n": 9,
        "section": "MARKETS · CRYPTO",
        "title": "Bitcoin slides 13.8% to $41,399",
        "deck": "The slide caps a brutal week for risk assets; the Nasdaq fell 2.4% in Friday trade.",
        "src": "Reuters",
        "status": "CONFIRMED",
        "tag": "-13.8%",
    },
    {
        "n": 10,
        "section": "HEALTH · GLOBAL",
        "title": "$40 HIV drug reaches Zambia in world first",
        "deck": "Generic lenacapavir, a twice-yearly shot nearly 100% effective, lands at $40 a person a year.",
        "src": "Global Fund · Unitaid",
        "status": "REPORTED",
        "tag": "$40 A YEAR",
    },
    {
        "n": 11,
        "section": "US · DEFENCE",
        "title": "Trump pushes a $1.5 trillion defence budget",
        "deck": "The president renews his call for a record military budget as the Iran war debate sharpens.",
        "src": "Reuters · AP",
        "status": "REPORTED",
        "tag": "$1.5TN",
    },
    {
        "n": 12,
        "section": "SPORT · FOOTBALL",
        "title": "England seal World Cup place; Iceland make history",
        "deck": "England beat Ukraine 3–0 at Wembley; Iceland qualify for a first Women's World Cup.",
        "src": "Reuters",
        "status": "CONFIRMED",
        "tag": "3–0",
    },
    {
        "n": 13,
        "section": "LEBANON · POLITICS",
        "title": "Hezbollah chief vows more protests",
        "deck": "Naim Qassem launches a campaign against government moves to disarm the group.",
        "src": "Reuters",
        "status": "REPORTED",
        "tag": "PROTESTS",
    },
]

BRIEFS = [
    {"section": "US · SPACE", "line": "Admiral: China's orbital weapon test lifts veil on space war", "src": "REUTERS"},
    {"section": "CUBA · POLITICS", "line": "Plane drops leaflets over Havana calling for elections", "src": "AP"},
    {"section": "EUROPE · DEFENCE", "line": "EU hands Ukraine €1.8bn more for air defence", "src": "EU"},
    {"section": "FRANCE · SECURITY", "line": "Paris allies meet to choke Russia's shadow fleet", "src": "AFP"},
    {"section": "ESTONIA · BORDER", "line": "Estonia shuts a border crossing with Russia", "src": "AP"},
    {"section": "UKRAINE · DEFENCE", "line": "US clears Belgium to send 8 F-16s to Kyiv", "src": "AP"},
    {"section": "SERBIA · POLITICS", "line": "Vučić party to boycott presidential election", "src": "AP"},
    {"section": "INDIA · ENERGY", "line": "IOC approves $1.8bn green ammonia projects", "src": "REUTERS"},
    {"section": "AI · BUSINESS", "line": "Cognition raises $3bn at $78bn; Alibaba launches Qwen4", "src": "NEWS OBS."},
    {"section": "US · TECH", "line": "Nvidia delays 10-Q filing amid Huang testimony", "src": "NEWS OBS."},
    {"section": "WEF · LEADERSHIP", "line": "WEF board offers chair to Christine Lagarde", "src": "NEWS OBS."},
    {"section": "NUCLEAR · TREATY", "line": "Ban treaty review ends: elimination 'only guarantee'", "src": "NEWS OBS."},
    {"section": "CROATIA · LIFE", "line": "Hundreds of dachshunds parade in Zagreb", "src": "AP"},
    {"section": "ITALY · PEOPLE", "line": "Errol Musk in Rome ICU after suspected mini-stroke", "src": "REUTERS"},
    {"section": "GREECE · CYBER", "line": "Greece tax portal briefly down after cyber-attack", "src": "AP"},
    {"section": "SOMALIA · POLITICS", "line": "MPs scuffle with minister over electoral laws", "src": "AP"},
]

# Map pins: name, latitude, longitude, then a small pixel nudge (dx, dy)
# so pins that would sit on top of each other stay readable.
PINS = [
    {"name": "Fort Hood", "lat": 31.1, "lon": -97.8, "dx": 0, "dy": 0},
    {"name": "Riyadh", "lat": 24.7, "lon": 46.7, "dx": 4, "dy": 8},
    {"name": "Reko Diq", "lat": 29.0, "lon": 62.0, "dx": 8, "dy": 0},
    {"name": "Beijing", "lat": 39.9, "lon": 116.4, "dx": 0, "dy": 0},
    {"name": "Banjul", "lat": 13.5, "lon": -16.6, "dx": 0, "dy": 0},
    {"name": "London", "lat": 51.5, "lon": -0.1, "dx": 0, "dy": -4},
    {"name": "S. China Sea", "lat": 12.0, "lon": 114.0, "dx": 0, "dy": 0},
    {"name": "San Francisco", "lat": 37.8, "lon": -122.4, "dx": 0, "dy": 0},
    {"name": "New York", "lat": 40.7, "lon": -74.0, "dx": 0, "dy": -6},
    {"name": "Lusaka", "lat": -15.4, "lon": 28.3, "dx": 0, "dy": 0},
    {"name": "Washington", "lat": 38.9, "lon": -77.0, "dx": 0, "dy": 10},
    {"name": "Reykjavik", "lat": 64.1, "lon": -21.9, "dx": 0, "dy": 0},
    {"name": "Beirut", "lat": 33.9, "lon": 35.5, "dx": -8, "dy": -6},
]


# Simplified continent outlines as (longitude, latitude) pairs.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 71), (-95, 80),
     (-75, 73), (-55, 60), (-65, 45), (-75, 35),
     (-80, 25), (-90, 20), (-97, 16), (-105, 20),
     (-115, 30), (-125, 40), (-150, 60), (-168, 66)],
    [(-80, 10), (-60, 10), (-50, 0), (-40, -5),
     (-35, -10), (-40, -20), (-50, -30), (-60, -35),
     (-70, -55), (-75, -40), (-80, -20), (-80, 10)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37),
     (20, 32), (30, 31), (35, 28), (40, 15),
     (50, 10), (48, 0), (40, -10), (35, -20),
     (30, -30), (20, -35), (15, -25), (12, -18),
     (8, 4), (-8, 4), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50),
     (5, 53), (8, 57), (10, 59), (18, 56),
     (21, 55), (28, 60), (30, 70), (40, 68),
     (45, 60), (40, 50), (30, 45), (23, 40),
     (19, 42), (12, 44), (3, 43), (-2, 37), (-10, 36)],
    [(30, 70), (50, 72), (70, 73), (90, 75),
     (110, 76), (130, 72), (150, 70), (170, 66),
     (180, 65), (170, 60), (160, 55), (155, 50),
     (140, 40), (130, 35), (127, 40), (120, 30),
     (110, 20), (105, 10), (100, 8), (95, 15),
     (90, 22), (80, 15), (75, 8), (70, 20),
     (60, 25), (50, 25), (45, 30), (40, 35),
     (35, 36), (30, 40), (30, 70)],
    [(113, -22), (114, -30), (115, -35), (120, -34),
     (125, -32), (130, -32), (135, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (150, -25),
     (146, -19), (142, -11), (137, -12), (132, -11),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
]

EXCLUDED = "4 Dec: Sarov blast kills 5 · Fujian tunnel fire kills 26 · F-16 crashes near Hormuz · US payrolls fall 6,000 · Bolton jailed 6 months · Waltz named press secretary"


# ---------------------------------------------------------------- cards


def feature_card(cv, x, y, w, h, item):
    """One of the three lead stories: scene, kicker, title, deck, note."""
    box(cv, x, y, x + w, y + h, fill=PAL["paper"], line=PAL["edge"])
    PAINTERS[item["n"]](cv, x + 1, y + 1, w - 2, 140)
    disc(cv, x + 19, y + 19, 11, fill=PAL["paper"], line=PAL["navy"], lw=2)
    label(cv, (x + 19, y + 11), str(item["n"]), "sans-bold", 13, PAL["navy"],
          anchor="ma")
    chip(cv, x + w - 8, y + 8, item["tag"], PAL["red"], size=10)
    ty = y + 148
    label(cv, (x + 10, ty), item["section"], "sans-bold", 10, PAL["red"])
    ty += 15
    ty = stack(cv, fit_words(item["title"], typeface("serif-bold", 19),
                             w - 20, limit=2),
               x + 10, ty, "serif-bold", 19, PAL["ink"], 21)
    ty += 3
    ty = stack(cv, fit_words(item["deck"], typeface("sans", 12),
                             w - 20, limit=2),
               x + 10, ty, "sans", 12, PAL["soft"], 15)
    ty += 3
    stack(cv, fit_words(item["note"], typeface("sans", 10), w - 20, limit=2),
          x + 10, ty, "sans", 10, PAL["faint"], 12)
    label(cv, (x + 10, y + h - 18), item["src"], "sans", 10, PAL["grey"])
    chip(cv, x + w - 10, y + h - 19, item["status"],
         status_fill(item["status"]), size=9)


def standard_card(cv, x, y, w, h, item):
    """One of the ten medium stories: smaller scene, title, deck."""
    box(cv, x, y, x + w, y + h, fill=PAL["paper"], line=PAL["edge"])
    PAINTERS[item["n"]](cv, x + 1, y + 1, w - 2, 86)
    disc(cv, x + 15, y + 15, 9, fill=PAL["paper"], line=PAL["navy"], lw=2)
    label(cv, (x + 15, y + 8), str(item["n"]), "sans-bold", 11, PAL["navy"],
          anchor="ma")
    chip(cv, x + w - 6, y + 6, item["tag"], PAL["red"], size=8)
    ty = y + 92
    label(cv, (x + 8, ty), item["section"], "sans-bold", 9, PAL["red"])
    ty += 13
    ty = stack(cv, fit_words(item["title"], typeface("serif-bold", 13),
                             w - 16, limit=3),
               x + 8, ty, "serif-bold", 13, PAL["ink"], 16)
    ty += 2
    stack(cv, fit_words(item["deck"], typeface("sans", 10), w - 16, limit=3),
          x + 8, ty, "sans", 10, PAL["soft"], 13)
    label(cv, (x + 8, y + h - 16), item["src"], "sans", 9, PAL["grey"])
    chip(cv, x + w - 8, y + h - 17, item["status"],
         status_fill(item["status"]), size=8)


# ---------------------------------------------------------------- page


def render():
    """Compose the whole front page and return the image."""
    img = Image.new("RGB", PAGE, PAL["paper"])
    cv = ImageDraw.Draw(img)

    # ---- masthead
    mast_h = 100
    box(cv, 0, 0, PAGE[0], mast_h, fill=PAL["navy"])
    label(cv, (10, 8), "THE WORLD IN ONE DAY", "sans-bold", 11, PAL["gold"])
    label(cv, (10, 24), "Saturday 5 December 2026", "serif-bold", 46,
          PAL["paper"])
    label(cv, (10, 76),
          "Hasan executed by firing squad  ·  Saudi–Houthi war "
          "flares  ·  Reko Diq mine stormed",
          "sans", 13, (200, 210, 225))
    label(cv, (1014, 10), "29 SOURCED STORIES · 13 DRAWN SCENES · 16 IN BRIEF",
          "sans-bold", 10, PAL["gold"], anchor="ra")
    label(cv, (1014, 28), "ALL TIMES UTC", "sans-bold", 10, (200, 210, 225),
          anchor="ra")

    # ---- figures strip
    strip_y, strip_h = 100, 58
    box(cv, 0, strip_y, PAGE[0], strip_y + strip_h, fill=PAL["paper"])
    seg(cv, [(0, strip_y), (PAGE[0], strip_y)], PAL["red"], width=3)
    label(cv, (10, 106), "SATURDAY", "sans-bold", 11, PAL["red"])
    label(cv, (10, 120), "IN NUMBERS", "sans-bold", 11, PAL["red"])
    label(cv, (10, 134), "6 figures", "sans", 10, PAL["grey"])
    span = (PAGE[0] - 110) // 6
    for i, fig in enumerate(FIGURES):
        cx = 110 + i * span
        if i:
            seg(cv, [(cx - 6, 108), (cx - 6, 150)], PAL["pale"], width=1)
        label(cv, (cx, 104), fig["num"], "sans-bold", 26, PAL["navy"])
        cap = fit_words(fig["cap"], typeface("sans", 10), span - 12, limit=2)
        stack(cv, cap, cx, 134, "sans", 10, PAL["grey"], 12)

    # ---- story cards
    margin, gap = 10, 8
    feat_w = (PAGE[0] - 2 * margin - 2 * gap) // 3
    feat_y, feat_h = 158, 288
    for i, item in enumerate(FEATURES):
        feature_card(cv, margin + i * (feat_w + gap), feat_y, feat_w, feat_h,
                     item)
    std_w = (PAGE[0] - 2 * margin - 4 * gap) // 5
    std_h = 222
    for i, item in enumerate(MEDIUM[0:5]):
        standard_card(cv, margin + i * (std_w + gap), 452, std_w, std_h, item)
    for i, item in enumerate(MEDIUM[5:10]):
        standard_card(cv, margin + i * (std_w + gap), 678, std_w, std_h, item)

    # ---- bottom: map and briefs
    map_top, map_h = 906, 86
    label(cv, (10, map_top - 2), "THE DAY ON THE MAP", "sans-bold", 10,
          PAL["navy"])
    label(cv, (306, map_top - 2), "PINS 1–13", "sans-bold", 9, PAL["grey"],
          anchor="ra")
    map_x, map_y, map_w = 10, map_top + 12, 296
    map_h_px = map_h - 14
    box(cv, map_x, map_y, map_x + map_w, map_y + map_h_px,
        fill=(242, 240, 232), line=PAL["edge"])

    def project(lon, lat):
        px = map_x + (lon + 180) / 360 * map_w
        py = map_y + (84 - lat) / 142 * map_h_px
        return (px, py)

    for land in CONTINENTS:
        poly(cv, [project(lon, lat) for lon, lat in land],
             fill=PAL["land"], line=PAL["coast"])
    for i, pin in enumerate(PINS, 1):
        px, py = project(pin["lon"], pin["lat"])
        px += pin["dx"]
        py += pin["dy"]
        disc(cv, px, py, 7, fill=PAL["red"], line=PAL["paper"], lw=1)
        label(cv, (px, py - 1), str(i), "sans-bold", 8, PAL["paper"],
              anchor="mm")
    label(cv, (10, map_y + map_h - 12), "Pins match stories 1–13.",
          "sans", 8, PAL["grey"])

    brief_x = 322
    label(cv, (brief_x, map_top - 2), "ALSO ON SATURDAY 5 DECEMBER",
          "sans-bold", 10, PAL["navy"])
    label(cv, (1014, map_top - 2), "16 MORE STORIES · ALL SOURCED",
          "sans-bold", 9, PAL["grey"], anchor="ra")
    col_w = 340
    for col in range(2):
        base_x = brief_x + col * 348
        for row in range(8):
            item = BRIEFS[col * 8 + row]
            yy = map_top + 13 + row * 11
            label(cv, (base_x, yy), item["section"], "sans-bold", 9, PAL["red"])
            cat_w = typeface("sans-bold", 9).getlength(item["section"]) + 6
            src_w = typeface("sans", 9).getlength(item["src"]) + 6
            room = col_w - cat_w - src_w
            text = shorten(item["line"], typeface("sans", 10), room)
            label(cv, (base_x + cat_w, yy), text, "sans", 10, PAL["ink"])
            label(cv, (base_x + col_w - 4, yy), item["src"], "sans", 8,
                  PAL["grey"], anchor="ra")

    # ---- excluded strip and footer
    ex_y = 994
    box(cv, 0, ex_y, PAGE[0], ex_y + 16, fill=(255, 238, 238))
    label(cv, (10, ex_y + 3), "EXCLUDED · NOT 5 DEC", "sans-bold", 9, PAL["red"])
    head_w = typeface("sans-bold", 9).getlength("EXCLUDED · NOT 5 DEC") + 10
    label(cv, (10 + head_w, ex_y + 3), EXCLUDED, "sans", 9, (90, 60, 60))
    label(cv, (10, 1013),
          "All 29 stories occurred or broke on Saturday 5 December 2026 "
          "(any time zone). Illustrations are drawn editorial artwork.",
          "sans", 9, PAL["grey"])
    label(cv, (1014, 1013),
          "CONFIRMED 2+ outlets · OFFICIAL agency/data · REPORTED "
          "aid/local tally · CLAIM unverified",
          "sans", 9, PAL["grey"], anchor="ra")
    return img


if __name__ == "__main__":
    import sys as _sys
    target = _sys.argv[1] if len(_sys.argv) > 1 else "entry.png"
    render().save(target, format="PNG")
    print("wrote", target)
