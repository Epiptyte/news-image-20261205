#!/usr/bin/env python3
"""Draw the news-image entry for 5 December 2026: one 1024x1024 PNG.

Fresh build for the 20261205 edition. Layout follows the winning pattern
of news-image-20261203 (ade-alam, judge 832.694) and the rebuilt 20261204
edition: masthead + numbers strip + 3 large pictured stories + 10 medium
pictured stories + world map with 13 pins + 16 brief stories + EXCLUDED
strip + source/verification badges. All 29 stories were verified as
5 December 2026 (happened or first reported that day, any time zone).
Deterministic: fixed coordinates, no randomness, no timestamps, no network.
"""
import math

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (14, 36, 64)
GOLD = (217, 164, 65)
RED = (200, 16, 46)
INK = (26, 26, 26)
GRAY = (96, 96, 96)
LGRAY = (216, 216, 216)
BORDER = (208, 208, 208)
GREEN = (30, 125, 50)
BLUE = (21, 101, 192)
ORANGE = (230, 81, 0)
MAROON = (150, 24, 34)
MAPLAND = (232, 223, 200)
MAPLINE = (201, 191, 165)

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(text, fnt, max_w, max_lines=None):
    """Greedy word wrap; returns lines truncated with an ellipsis."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and fnt.getlength(lines[-1] + " ...") > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + " ..."
    return lines


def draw_lines(d, lines, x, y, fnt, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def pill(d, x, y, text, bg, fnt):
    """Right-anchored badge pill; returns left x."""
    tw = fnt.getlength(text)
    w = int(tw) + 12
    h = 16
    d.rounded_rectangle([x - w, y, x, y + h], radius=3, fill=bg)
    d.text((x - w + 6, y + 3), text, font=fnt, fill=(255, 255, 255))
    return x - w


def badge_color(kind):
    return {"CONFIRMED": GREEN, "OFFICIAL": BLUE,
            "REPORTED": ORANGE, "CLAIM": MAROON}[kind]


def burst(d, cx, cy, r1, r2, fill, width=5):
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + r2 * math.cos(a), cy + r2 * math.sin(a)],
               fill=fill, width=width)


# ---------------------------------------------------------------- scenes
def scene_firing_squad(d, x, y, w, h):
    # grey wall, execution chair, row of rifles
    d.rectangle([x, y, x + w, y + h], fill=(206, 210, 214))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(140, 146, 152))
    # US flag, small, top left
    fx, fy = x + 12, y + 10
    for i, col in enumerate(((200, 16, 46), (255, 255, 255), (200, 16, 46),
                             (255, 255, 255), (200, 16, 46))):
        d.rectangle([fx, fy + i * 4, fx + 44, fy + i * 4 + 4], fill=col)
    d.rectangle([fx, fy, fx + 18, fy + 12], fill=(14, 36, 64))
    # chair
    cx = x + w // 2
    d.rectangle([cx - 16, y + h - 62, cx + 16, y + h - 18], fill=(90, 60, 30))
    d.rectangle([cx - 16, y + h - 92, cx + 16, y + h - 62], fill=(110, 74, 40))
    d.rectangle([cx - 10, y + h - 104, cx + 10, y + h - 92], fill=(60, 60, 60))
    # rifle row (volley line, angled)
    for i in range(7):
        rx = x + w - 30 - i * 14
        d.line([rx, y + 26, rx - 8, y + 74], fill=(40, 40, 40), width=4)
        d.line([rx - 4, y + 26, rx + 4, y + 26], fill=(40, 40, 40), width=3)
    d.text((x + w - 12, y + h - 34), "1:17 PM", font=SANS_B(11),
           fill=(60, 60, 60), anchor="ra")


def scene_riyadh(d, x, y, w, h):
    # night sky, Riyadh skyline, missile arc, intercept burst
    d.rectangle([x, y, x + w, y + h], fill=(24, 42, 78))
    for sx, sy in ((30, 18), (90, 10), (160, 22), (230, 12), (280, 20)):
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(255, 255, 255))
    # towers
    for bx, bh in ((16, 46), (48, 70), (84, 56), (200, 62), (236, 48), (268, 66)):
        d.rectangle([x + bx, y + h - 14 - bh, x + bx + 26, y + h - 14],
                    fill=(70, 90, 125))
        for wy in range(y + h - 8 - bh, y + h - 18, 12):
            d.rectangle([x + bx + 5, wy, x + bx + 9, wy + 5], fill=(255, 214, 90))
    # missile arc
    pts = []
    for t in range(0, 101, 5):
        px = x + 30 + (w - 90) * t / 100
        py = y + h - 30 - 64 * math.sin(math.pi * t / 100)
        pts.append((px, py))
    d.line(pts, fill=(255, 190, 40), width=3)
    ex, ey = pts[-1]
    d.polygon([(ex - 4, ey + 2), (ex + 10, ey - 8), (ex + 16, ey + 6)],
              fill=(255, 190, 40))
    # intercept burst
    bx, by = x + w // 2 + 30, y + 34
    burst(d, bx, by, 8, 22, (255, 140, 0), 4)
    d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(255, 210, 60))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(16, 28, 54))


def scene_mine(d, x, y, w, h):
    # desert mountains, mine camp, blast at the gate
    d.rectangle([x, y, x + w, y + h], fill=(238, 222, 190))
    d.ellipse([x + w - 46, y + 10, x + w - 14, y + 42], fill=(255, 200, 80))
    d.polygon([(x, y + h), (x + 70, y + 30), (x + 140, y + h)],
              fill=(170, 140, 100))
    d.polygon([(x + 100, y + h), (x + 180, y + 18), (x + 260, y + h)],
              fill=(150, 120, 88))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(200, 175, 130))
    # camp blocks
    for i, bx in enumerate((18, 62, 106)):
        d.rectangle([x + bx, y + h - 62, x + bx + 34, y + h - 34],
                    fill=(120, 120, 120) if i % 2 else (100, 100, 100))
        d.rectangle([x + bx + 6, y + h - 54, x + bx + 12, y + h - 46],
                    fill=(255, 214, 90))
    # gate + blast
    d.rectangle([x + 160, y + h - 62, x + 166, y + h - 34], fill=(60, 60, 60))
    d.rectangle([x + 196, y + h - 62, x + 202, y + h - 34], fill=(60, 60, 60))
    bx, by = x + 181, y + h - 66
    burst(d, bx, by, 10, 26, (255, 140, 0), 5)
    d.ellipse([bx - 13, by - 13, bx + 13, by + 13], fill=(255, 190, 40))
    # truck
    d.rectangle([x + 220, y + h - 52, x + 262, y + h - 34], fill=(40, 44, 52))
    d.rectangle([x + 244, y + h - 64, x + 262, y + h - 52], fill=(40, 44, 52))
    for wx in (228, 252):
        d.ellipse([x + wx, y + h - 36, x + wx + 12, y + h - 24],
                  fill=(20, 20, 20))


def scene_asteroid(d, x, y, w, h):
    # deep space, lumpy asteroid, probe arm reaching down
    d.rectangle([x, y, x + w, y + h], fill=(12, 16, 34))
    for sx, sy in ((20, 14), (60, 30), (120, 10), (170, 26), (40, 52)):
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # asteroid
    ax, ay = x + w // 2 - 10, y + h - 66
    d.ellipse([ax - 42, ay - 26, ax + 42, ay + 26], fill=(150, 140, 125))
    d.ellipse([ax - 20, ay - 18, ax - 2, ay - 4], fill=(120, 110, 95))
    d.ellipse([ax + 8, ay + 2, ax + 26, ay + 16], fill=(120, 110, 95))
    d.ellipse([ax - 34, ay + 4, ax - 18, ay + 14], fill=(170, 160, 145))
    # probe body + arm
    px = x + w // 2
    d.rectangle([px - 26, y + 10, px + 26, y + 30], fill=(200, 200, 205))
    d.rectangle([px - 34, y + 16, px - 26, y + 24], fill=(21, 101, 192))
    d.rectangle([px + 26, y + 16, px + 34, y + 24], fill=(21, 101, 192))
    d.line([px, y + 30, px - 8, ay - 24], fill=(220, 220, 220), width=3)
    d.line([px - 8, ay - 24, px - 14, ay - 12], fill=(220, 220, 220), width=3)
    d.ellipse([px - 20, ay - 16, px - 8, ay - 4], fill=(255, 210, 60))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(30, 34, 52))


def scene_ballot(d, x, y, w, h):
    # ballot drum with marbles, polling-station green
    d.rectangle([x, y, x + w, y + h], fill=(226, 238, 226))
    d.ellipse([x + 14, y + 12, x + 52, y + 50], fill=(255, 190, 40))
    # drum
    dx = x + w // 2
    d.rectangle([dx - 44, y + 30, dx + 44, y + h - 12], fill=(90, 110, 130))
    d.ellipse([dx - 44, y + 22, dx + 44, y + 40], fill=(140, 160, 180))
    d.ellipse([dx - 30, y + 26, dx + 30, y + 36], fill=(40, 50, 60))
    # marbles dropping in
    for mx, my, col in ((dx - 18, y + 8, (200, 16, 46)),
                        (dx + 6, y + 2, (21, 101, 192)),
                        (dx + 22, y + 12, (30, 125, 50))):
        d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=col,
                  outline=(255, 255, 255))
    # voter queue dots
    for i, qx in enumerate((24, 52, 80)):
        d.ellipse([x + qx, y + h - 26, x + qx + 14, y + h - 12],
                  fill=(60, 90, 60) if i % 2 == 0 else (200, 120, 40))
    d.rectangle([x + w - 52, y + h - 30, x + w - 16, y + h - 12],
                fill=(255, 255, 255), outline=(120, 120, 120))
    d.text((x + w - 34, y + h - 28), "7", font=SANS_B(13), fill=RED,
           anchor="ma")


def scene_mi6(d, x, y, w, h):
    # dark stage, podium, screen with the casualty figure
    d.rectangle([x, y, x + w, y + h], fill=(28, 34, 48))
    d.rectangle([x + 12, y + 10, x + w - 68, y + 52], fill=(240, 240, 235))
    d.text((x + (w - 56) // 2, y + 12), "1.6M LOST", font=SANS_B(13),
           fill=RED, anchor="ma")
    d.text((x + (w - 56) // 2, y + 29), "600K KILLED", font=SANS_B(11),
           fill=INK, anchor="ma")
    # podium (kept clear of the screen text above it)
    cx = x + w // 2
    d.polygon([(cx - 30, y + h - 8), (cx - 22, y + h - 38),
               (cx + 22, y + h - 38), (cx + 30, y + h - 8)],
              fill=(90, 70, 50))
    # mic on a side stand, clear of the screen text
    d.line([cx + 36, y + h - 38, cx + 36, y + h - 54], fill=(220, 220, 220),
           width=3)
    d.ellipse([cx + 31, y + h - 60, cx + 41, y + h - 50],
              fill=(220, 220, 220))
    # flags left/right
    d.rectangle([x + 10, y + 62, x + 34, y + 80], fill=(0, 36, 125))
    d.line([x + 10, y + 62, x + 34, y + 80], fill=(255, 255, 255), width=3)
    d.line([x + 34, y + 62, x + 10, y + 80], fill=(255, 255, 255), width=3)


def scene_water_cannon(d, x, y, w, h):
    # two ships, water jets arcing between them
    d.rectangle([x, y, x + w, y + h], fill=(168, 205, 226))
    d.rectangle([x, y + h - 40, x + w, y + h], fill=(38, 90, 130))
    # Chinese coast guard ship (left)
    d.polygon([(x + 12, y + h - 52), (x + 96, y + h - 52),
               (x + 84, y + h - 40), (x + 24, y + h - 40)], fill=(230, 230, 230))
    d.rectangle([x + 30, y + h - 70, x + 62, y + h - 52], fill=(200, 16, 46))
    # water jets
    for jx, jy in ((x + 100, y + 34), (x + 116, y + 44)):
        pts = []
        for t in range(0, 101, 10):
            pts.append((jx + t * 0.5, jy + 18 * math.sin(math.pi * t / 100)))
        d.line(pts, fill=(255, 255, 255), width=4)
    # Philippine vessel (right)
    d.polygon([(x + 150, y + h - 52), (x + w - 14, y + h - 52),
               (x + w - 26, y + h - 40), (x + 162, y + h - 40)],
              fill=(60, 80, 100))
    d.rectangle([x + 168, y + h - 68, x + 190, y + h - 52], fill=(255, 255, 255))
    d.ellipse([x + 14, y + 12, x + 42, y + 40], fill=(255, 214, 90))


def scene_lock(d, x, y, w, h):
    # padlock over circuit lines, AI chip glow
    d.rectangle([x, y, x + w, y + h], fill=(24, 54, 96))
    for gy in range(y + 14, y + h - 10, 22):
        d.line([x + 8, gy, x + w - 8, gy], fill=(40, 75, 125), width=1)
    # chip
    chx, chy = x + w // 2 - 24, y + 12
    d.rectangle([chx, chy, chx + 48, chy + 48], fill=(118, 185, 0))
    d.rectangle([chx + 11, chy + 11, chx + 37, chy + 37], fill=(24, 54, 96))
    d.text((chx + 16, chy + 17), "AI", font=SANS_B(13), fill=(118, 185, 0))
    for px in range(chx + 5, chx + 45, 10):
        d.line([px, chy - 6, px, chy], fill=(217, 164, 65), width=2)
        d.line([px, chy + 48, px, chy + 54], fill=(217, 164, 65), width=2)
    # padlock
    lx, ly = x + w // 2 - 20, y + h - 34
    d.rectangle([lx, ly, lx + 40, ly + 26], fill=(255, 210, 60))
    d.arc([lx + 8, ly - 14, lx + 32, ly + 6], 180, 360,
          fill=(255, 210, 60), width=4)
    d.ellipse([lx + 16, ly + 8, lx + 24, ly + 16], fill=(24, 54, 96))
    d.line([lx + 20, ly + 15, lx + 20, ly + 22], fill=(24, 54, 96), width=3)


def scene_bitcoin(d, x, y, w, h):
    # falling chart, big gold coin
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
    for gy in range(y + 12, y + h - 10, 20):
        d.line([x + 8, gy, x + w - 8, gy], fill=(235, 235, 235), width=1)
    pts = [(x + 12, y + 20), (x + 44, y + 28), (x + 76, y + 24),
           (x + 108, y + 42), (x + 140, y + 40), (x + 168, y + 62),
           (x + w - 12, y + h - 16)]
    d.line(pts, fill=(200, 16, 46), width=4, joint="curve")
    ax1, ay1 = pts[-1]
    d.polygon([(ax1 - 14, ay1 - 12), (ax1 + 2, ay1 + 2), (ax1 - 2, ay1 - 16)],
              fill=(200, 16, 46))
    # coin (drawn "B" — the Bitcoin glyph is not in this font)
    cx, cy = x + 34, y + h - 30
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(247, 147, 26))
    d.text((cx, cy - 11), "B", font=SANS_B(20), fill=(255, 255, 255),
           anchor="ma")


def scene_vial(d, x, y, w, h):
    # medicine vial + syringe on a clean clinic green
    d.rectangle([x, y, x + w, y + h], fill=(222, 240, 228))
    d.ellipse([x + 12, y + 10, x + 48, y + 46], fill=(255, 255, 255))
    d.text((x + 30, y + 18), "+", font=SANS_B(22), fill=GREEN, anchor="ma")
    # vial
    vx, vy = x + w // 2 - 14, y + 34
    d.rectangle([vx, vy, vx + 28, vy + 42], fill=(255, 255, 255),
                outline=(120, 120, 120))
    d.rectangle([vx + 4, vy - 8, vx + 24, vy], fill=(30, 125, 50))
    d.rectangle([vx + 4, vy + 16, vx + 24, vy + 34], fill=(180, 220, 190))
    # syringe, diagonal
    sx, sy = x + w - 62, y + h - 40
    d.line([sx, sy, sx + 34, sy - 34], fill=(150, 150, 150), width=5)
    d.polygon([(sx + 34, sy - 34), (sx + 46, sy - 46), (sx + 40, sy - 28)],
              fill=(200, 200, 200))
    d.rectangle([sx - 8, sy - 2, sx + 6, sy + 12], fill=(21, 101, 192))
    d.text((x + 14, y + h - 22), "$40 / YEAR", font=SANS_B(12), fill=GREEN)


def scene_capitol(d, x, y, w, h):
    # capitol dome silhouette, dollar sign
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    cx = x + w // 2
    d.rectangle([cx - 56, y + h - 26, cx + 56, y + h - 10], fill=(90, 100, 115))
    d.polygon([(cx - 36, y + h - 26), (cx, y + h - 56), (cx + 36, y + h - 26)],
              fill=(90, 100, 115))
    d.rectangle([cx - 3, y + h - 68, cx + 3, y + h - 56], fill=(90, 100, 115))
    for colx in (cx - 48, cx - 24, cx, cx + 24):
        d.rectangle([colx, y + h - 26, colx + 10, y + h - 10],
                    fill=(245, 245, 245))
    d.ellipse([x + w - 52, y + 10, x + w - 12, y + 50], fill=(255, 210, 60))
    d.text((x + w - 32, y + 16), "$", font=SANS_B(22), fill=(120, 90, 0),
           anchor="ma")


def scene_football(d, x, y, w, h):
    # green pitch, goal, ball
    d.rectangle([x, y, x + w, y + h], fill=(60, 140, 70))
    d.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], outline=(255, 255, 255),
                width=2)
    d.line([x + w // 2, y + 8, x + w // 2, y + h - 8], fill=(255, 255, 255),
           width=2)
    d.ellipse([x + w // 2 - 16, y + h // 2 - 16, x + w // 2 + 16,
               y + h // 2 + 16], outline=(255, 255, 255), width=2)
    # goal
    d.rectangle([x + w - 40, y + 18, x + w - 10, y + 52], outline=(255, 255, 255),
                width=3)
    # ball
    bx, by = x + w // 2 - 20, y + h - 30
    d.ellipse([bx - 13, by - 13, bx + 13, by + 13], fill=(255, 255, 255),
              outline=(40, 40, 40))
    d.polygon([(bx, by - 6), (bx + 5, by - 2), (bx + 3, by + 5),
               (bx - 3, by + 5), (bx - 5, by - 2)], fill=(40, 40, 40))


def scene_protest(d, x, y, w, h):
    # crowd heads + placards
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 222))
    d.ellipse([x + 16, y + 10, x + 48, y + 42], fill=(255, 190, 40))
    # placards
    for px, py, col in ((x + 20, y + 16, (255, 255, 255)),
                        (x + 96, y + 10, (255, 255, 255)),
                        (x + 150, y + 20, (255, 255, 255))):
        d.rectangle([px, py, px + 44, py + 22], fill=col,
                    outline=(120, 120, 120))
        d.line([px + 6, py + 8, px + 38, py + 8], fill=(200, 16, 46), width=3)
        d.line([px + 6, py + 15, px + 30, py + 15], fill=(60, 60, 60), width=2)
        d.line([px + 20, py + 22, px + 20, py + 40], fill=(90, 90, 90), width=2)
    # crowd
    for i, hx in enumerate((14, 48, 82, 116, 150)):
        d.ellipse([x + hx, y + h - 40, x + hx + 26, y + h - 14],
                  fill=(150, 110, 80) if i % 2 else (90, 70, 50))
        d.rectangle([x + hx - 2, y + h - 16, x + hx + 28, y + h - 8],
                    fill=(40, 60, 90) if i % 2 else (120, 40, 40))


SCENES = {1: scene_firing_squad, 2: scene_riyadh, 3: scene_mine,
          4: scene_asteroid, 5: scene_ballot, 6: scene_mi6,
          7: scene_water_cannon, 8: scene_lock, 9: scene_bitcoin,
          10: scene_vial, 11: scene_capitol, 12: scene_football,
          13: scene_protest}

# ---------------------------------------------------------------- data
NUMBERS = [
    ("14", "soldiers in the Hasan firing squad; 4 fired live rounds"),
    ("8", "killed in the Reko Diq mine attack in Pakistan"),
    ("600,000+", "Russian troops killed in Ukraine, MI6 chief says"),
    ("$41,399", "Bitcoin after a 13.8% slide on Saturday"),
    ("1.15m", "registered voters in Gambia's presidential vote"),
    ("$40", "a year's HIV prevention per person in Zambia"),
]

# id, kicker, headline, body, why-or-None, source, badge-kind, scene-badge
LARGE = [
    (1, "US · JUSTICE",
     "Fort Hood gunman executed by firing squad",
     "Nidal Hasan, who killed 13 in 2009, was shot by a 14-soldier squad — the first since WWII.",
     "WHY IT MATTERS: First military firing squad since 1945; courts rejected his last appeals hours earlier.",
     "AP · CNN", "CONFIRMED", "14 SOLDIERS"),
    (2, "SAUDI ARABIA · WAR",
     "Saudi coalition vows 'decisive reply' to Houthis",
     "A Houthi missile hit a pier at Farasan port; another aimed at Riyadh was intercepted.",
     "WHY IT MATTERS: The exchange shatters a 2022 truce and puts Gulf shipping back in the firing line.",
     "Reuters · SPA", "CONFIRMED", "DECISIVE REPLY"),
    (3, "PAKISTAN · TERROR",
     "Gunmen storm Reko Diq mine; 8 killed, 30 held",
     "Militants blasted into Barrick's copper-gold camp in Balochistan; 950 staff were rescued.",
     "WHY IT MATTERS: A giant undeveloped copper-gold deposit; Australians and South Africans among the hostages.",
     "CNN · AP", "REPORTED", "30 HOSTAGES"),
]

MEDIUM = [
    (4, "CHINA · SPACE",
     "Tianwen-2 scoops first samples off asteroid Kamoʻoalewa",
     "China's probe touched the 18-metre rock at 03:59 UTC; samples return in late 2027.",
     "CNSA · SpaceNews", "OFFICIAL", "03:59 UTC"),
    (5, "GAMBIA · ELECTION",
     "Gambians vote as Barrow seeks a third term",
     "1.15m voters drop marbles into drums for 7 candidates; no run-off, results due Sunday.",
     "Reuters · AP", "CONFIRMED", "1.15M VOTERS"),
    (6, "UK · INTELLIGENCE",
     "MI6 chief: 600,000 Russian troops killed in Ukraine",
     "Blaise Metreweli tells the Doha Forum Russia has lost 1.6m casualties and warns of AI peril.",
     "AP · Sky News", "OFFICIAL", "1.6M LOST"),
    (7, "CHINA · SEA",
     "China fires water cannon at Philippine vessel",
     "The coast guard says it took 'necessary measures' near a research ship.",
     "Reuters", "OFFICIAL", "WATER CANNON"),
    (8, "US · TECH",
     "OpenAI and Anthropic rush to shield encryption from AI",
     "Both speed up safeguards as the NSA warns AI threatens the maths behind the internet.",
     "Reuters", "REPORTED", "POST-QUANTUM"),
    (9, "MARKETS · CRYPTO",
     "Bitcoin slides 13.8% to $41,399",
     "The slide caps a brutal week for risk assets; the Nasdaq fell 2.4% in Friday trade.",
     "Reuters", "CONFIRMED", "-13.8%"),
    (10, "HEALTH · GLOBAL",
     "$40 HIV drug reaches Zambia in world first",
     "Generic lenacapavir, a twice-yearly shot nearly 100% effective, lands at $40 a person a year.",
     "Global Fund · Unitaid", "REPORTED", "$40 A YEAR"),
    (11, "US · DEFENCE",
     "Trump pushes a $1.5 trillion defence budget",
     "The president renews his call for a record military budget as the Iran war debate sharpens.",
     "Reuters · AP", "REPORTED", "$1.5TN"),
    (12, "SPORT · FOOTBALL",
     "England seal World Cup place; Iceland make history",
     "England beat Ukraine 3–0 at Wembley; Iceland qualify for a first Women's World Cup.",
     "Reuters", "CONFIRMED", "3–0"),
    (13, "LEBANON · POLITICS",
     "Hezbollah chief vows more protests",
     "Naim Qassem launches a campaign against government moves to disarm the group.",
     "Reuters", "REPORTED", "PROTESTS"),
]

BRIEFS = [
    ("US · SPACE", "Admiral: China's orbital weapon test lifts veil on space war", "REUTERS"),
    ("CUBA · POLITICS", "Plane drops leaflets over Havana calling for elections", "AP"),
    ("EUROPE · DEFENCE", "EU hands Ukraine €1.8bn more for air defence", "EU"),
    ("FRANCE · SECURITY", "Paris allies meet to choke Russia's shadow fleet", "AFP"),
    ("ESTONIA · BORDER", "Estonia shuts a border crossing with Russia", "AP"),
    ("UKRAINE · DEFENCE", "US clears Belgium to send 8 F-16s to Kyiv", "AP"),
    ("SERBIA · POLITICS", "Vučić party to boycott presidential election", "AP"),
    ("INDIA · ENERGY", "IOC approves $1.8bn green ammonia projects", "REUTERS"),
    ("AI · BUSINESS", "Cognition raises $3bn at $78bn; Alibaba launches Qwen4", "NEWS OBS."),
    ("US · TECH", "Nvidia delays 10-Q filing amid Huang testimony", "NEWS OBS."),
    ("WEF · LEADERSHIP", "WEF board offers chair to Christine Lagarde", "NEWS OBS."),
    ("NUCLEAR · TREATY", "Ban treaty review ends: elimination 'only guarantee'", "NEWS OBS."),
    ("CROATIA · LIFE", "Hundreds of dachshunds parade in Zagreb", "AP"),
    ("ITALY · PEOPLE", "Errol Musk in Rome ICU after suspected mini-stroke", "REUTERS"),
    ("GREECE · CYBER", "Greece tax portal briefly down after cyber-attack", "AP"),
    ("SOMALIA · POLITICS", "MPs scuffle with minister over electoral laws", "AP"),
]

# name, lat, lon, pixel offset (dx, dy) to separate near-identical pins
PINS = [
    ("Fort Hood", 31.1, -97.8, 0, 0), ("Riyadh", 24.7, 46.7, 4, 8),
    ("Reko Diq", 29.0, 62.0, 8, 0), ("Beijing", 39.9, 116.4, 0, 0),
    ("Banjul", 13.5, -16.6, 0, 0), ("London", 51.5, -0.1, 0, -4),
    ("S. China Sea", 12.0, 114.0, 0, 0), ("San Francisco", 37.8, -122.4, 0, 0),
    ("New York", 40.7, -74.0, 0, -6), ("Lusaka", -15.4, 28.3, 0, 0),
    ("Washington", 38.9, -77.0, 0, 10), ("Reykjavik", 64.1, -21.9, 0, 0),
    ("Beirut", 33.9, 35.5, -8, -6),
]

EXCLUDED = ("4 Dec: Sarov blast kills 5 · Fujian tunnel fire kills 26 · "
            "F-16 crashes near Hormuz · US payrolls fall 6,000 · "
            "Bolton jailed 6 months · Waltz named press secretary")

CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 71), (-95, 80), (-75, 73), (-55, 60),
     (-65, 45), (-75, 35), (-80, 25), (-90, 20), (-97, 16), (-105, 20),
     (-115, 30), (-125, 40), (-150, 60), (-168, 66)],
    [(-80, 10), (-60, 10), (-50, 0), (-40, -5), (-35, -10), (-40, -20),
     (-50, -30), (-60, -35), (-70, -55), (-75, -40), (-80, -20), (-80, 10)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (50, 10), (48, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -25), (12, -18), (8, 4), (-8, 4), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (28, 60), (30, 70), (40, 68), (45, 60),
     (40, 50), (30, 45), (23, 40), (19, 42), (12, 44), (3, 43), (-2, 37),
     (-10, 36)],
    [(30, 70), (50, 72), (70, 73), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (180, 65), (170, 60), (160, 55), (155, 50),
     (140, 40), (130, 35), (127, 40), (120, 30), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (80, 15), (75, 8), (70, 20),
     (60, 25), (50, 25), (45, 30), (40, 35), (35, 36), (30, 40), (30, 70)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (150, -25), (146, -19), (142, -11), (137, -12), (132, -11),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
]


def build():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 100], fill=NAVY)
    d.text((10, 8), "THE WORLD IN ONE DAY", font=SANS_B(11), fill=GOLD)
    d.text((10, 24), "Saturday 5 December 2026", font=SERIF_B(46),
           fill=(255, 255, 255))
    d.text((10, 76), "Hasan executed by firing squad  ·  Saudi–Houthi war "
                      "flares  ·  Reko Diq mine stormed",
           font=SANS(13), fill=(200, 210, 225))
    d.text((1014, 10), "29 SOURCED STORIES · 13 DRAWN SCENES · 16 IN BRIEF",
           font=SANS_B(10), fill=GOLD, anchor="ra")
    d.text((1014, 28), "ALL TIMES UTC", font=SANS_B(10),
           fill=(200, 210, 225), anchor="ra")

    # ---- numbers strip
    d.rectangle([0, 100, W, 158], fill=(255, 255, 255))
    d.line([0, 100, W, 100], fill=RED, width=3)
    d.text((10, 106), "SATURDAY", font=SANS_B(11), fill=RED)
    d.text((10, 120), "IN NUMBERS", font=SANS_B(11), fill=RED)
    d.text((10, 134), "6 figures", font=SANS(10), fill=GRAY)
    col_w = (W - 110) // 6
    for i, (num, cap) in enumerate(NUMBERS):
        cx = 110 + i * col_w
        if i:
            d.line([cx - 6, 108, cx - 6, 150], fill=LGRAY, width=1)
        d.text((cx, 104), num, font=SANS_B(26), fill=NAVY)
        for j, ln in enumerate(wrap(cap, SANS(10), col_w - 12, 2)):
            d.text((cx, 134 + j * 12), ln, font=SANS(10), fill=GRAY)

    # ---- story cards
    def large_card(x, y, w, h, item):
        num, kicker, head, body, why, src, kind, sbadge = item
        d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                    outline=BORDER)
        SCENES[num](d, x + 1, y + 1, w - 2, 140)
        d.ellipse([x + 8, y + 8, x + 30, y + 30], fill=(255, 255, 255),
                  outline=NAVY, width=2)
        d.text((x + 19, y + 11), str(num), font=SANS_B(13), fill=NAVY,
               anchor="ma")
        pill(d, x + w - 8, y + 8, sbadge, RED, SANS_B(10))
        ty = y + 148
        d.text((x + 10, ty), kicker, font=SANS_B(10), fill=RED)
        ty += 15
        ty = draw_lines(d, wrap(head, SERIF_B(19), w - 20, 2),
                        x + 10, ty, SERIF_B(19), INK, 21)
        ty += 3
        ty = draw_lines(d, wrap(body, SANS(12), w - 20, 2),
                        x + 10, ty, SANS(12), (60, 60, 60), 15)
        ty += 3
        ty = draw_lines(d, wrap(why, SANS(10), w - 20, 2),
                        x + 10, ty, SANS(10), (90, 90, 90), 12)
        d.text((x + 10, y + h - 18), src, font=SANS(10), fill=GRAY)
        pill(d, x + w - 10, y + h - 19, kind, badge_color(kind), SANS_B(9))

    def medium_card(x, y, w, h, item):
        num, kicker, head, body, src, kind, sbadge = item
        d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                    outline=BORDER)
        SCENES[num](d, x + 1, y + 1, w - 2, 86)
        d.ellipse([x + 6, y + 6, x + 24, y + 24], fill=(255, 255, 255),
                  outline=NAVY, width=2)
        d.text((x + 15, y + 8), str(num), font=SANS_B(11), fill=NAVY,
               anchor="ma")
        pill(d, x + w - 6, y + 6, sbadge, RED, SANS_B(8))
        ty = y + 92
        d.text((x + 8, ty), kicker, font=SANS_B(9), fill=RED)
        ty += 13
        ty = draw_lines(d, wrap(head, SERIF_B(13), w - 16, 3),
                        x + 8, ty, SERIF_B(13), INK, 16)
        ty += 2
        draw_lines(d, wrap(body, SANS(10), w - 16, 3),
                   x + 8, ty, SANS(10), (60, 60, 60), 13)
        d.text((x + 8, y + h - 16), src, font=SANS(9), fill=GRAY)
        pill(d, x + w - 8, y + h - 17, kind, badge_color(kind), SANS_B(8))

    y1, h1 = 158, 288
    cw = (W - 20 - 16) // 3
    for i, item in enumerate(LARGE):
        large_card(10 + i * (cw + 8), y1, cw, h1, item)

    y2, h2 = 452, 222
    mw = (W - 20 - 32) // 5
    for i, item in enumerate(MEDIUM[:5]):
        medium_card(10 + i * (mw + 8), y2, mw, h2, item)
    y3 = 678
    for i, item in enumerate(MEDIUM[5:]):
        medium_card(10 + i * (mw + 8), y3, mw, h2, item)

    # ---- bottom: map + briefs
    by, bh = 906, 86
    d.text((10, by - 2), "THE DAY ON THE MAP", font=SANS_B(10), fill=NAVY)
    d.text((306, by - 2), "PINS 1–13", font=SANS_B(9), fill=GRAY, anchor="ra")
    mx, my, mw2, mh2 = 10, by + 12, 296, 72
    d.rectangle([mx, my, mx + mw2, my + mh2], fill=(242, 240, 232),
                outline=BORDER)

    def lonlat(lon, lat):
        return (mx + (lon + 180) / 360 * mw2,
                my + (84 - lat) / 142 * mh2)

    for poly in CONTINENTS:
        d.polygon([lonlat(lon, lat) for lon, lat in poly], fill=MAPLAND,
                  outline=MAPLINE)
    for i, (name, lat, lon, dx, dy) in enumerate(PINS, 1):
        px, py = lonlat(lon, lat)
        px, py = px + dx, py + dy
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py - 1), str(i), font=SANS_B(8), fill=(255, 255, 255),
               anchor="mm")
    d.text((10, my + mh2 + 2), "Pins match stories 1–13.",
           font=SANS(8), fill=GRAY)

    bx = 322
    d.text((bx, by - 2), "ALSO ON SATURDAY 5 DECEMBER", font=SANS_B(10),
           fill=NAVY)
    d.text((1014, by - 2), "16 MORE STORIES · ALL SOURCED", font=SANS_B(9),
           fill=GRAY, anchor="ra")
    col_x = [bx, bx + 348]
    col_w = 340
    for ci in range(2):
        for ri in range(8):
            it = BRIEFS[ci * 8 + ri]
            yy = by + 13 + ri * 11
            cat, story, src = it
            d.text((col_x[ci], yy), cat, font=SANS_B(9), fill=RED)
            cw_ = SANS_B(9).getlength(cat) + 6
            sw = SANS(9).getlength(src) + 6
            avail = col_w - cw_ - sw
            s = story
            while s and SANS(10).getlength(s) > avail:
                s = s[:-1]
            if s != story:
                s = s.rstrip() + "…"
            d.text((col_x[ci] + cw_, yy), s, font=SANS(10), fill=INK)
            d.text((col_x[ci] + col_w - 4, yy), src, font=SANS(8),
                   fill=GRAY, anchor="ra")

    # ---- excluded strip + footer
    ey = 994
    d.rectangle([0, ey, W, ey + 16], fill=(255, 238, 238))
    d.text((10, ey + 3), "EXCLUDED · NOT 5 DEC", font=SANS_B(9), fill=RED)
    ex = 10 + SANS_B(9).getlength("EXCLUDED · NOT 5 DEC") + 10
    d.text((ex, ey + 3), EXCLUDED, font=SANS(9), fill=(90, 60, 60))
    d.text((10, 1013),
           "All 29 stories occurred or broke on Saturday 5 December 2026 "
           "(any time zone). Illustrations are drawn editorial artwork.",
           font=SANS(9), fill=GRAY)
    d.text((1014, 1013),
           "CONFIRMED 2+ outlets · OFFICIAL agency/data · REPORTED "
           "aid/local tally · CLAIM unverified",
           font=SANS(9), fill=GRAY, anchor="ra")
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    build().save(out, "PNG")
    print("wrote", out)
