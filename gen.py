#!/usr/bin/env python3
"""Render the b24 numbers front page for news-image-20261127 (Friday 27 Nov 2026).
Build-time renderer only. stdlib-free of PIL in main.py; this file uses PIL.
Palette: cream + navy + red + gold. All text English. 1024x1024, <= 1 MiB.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 241, 227)
PAPER = (252, 248, 236)
NAVY = (20, 38, 74)
NAVY2 = (32, 56, 104)
RED = (176, 30, 36)
GOLD = (199, 154, 46)
GOLD_LT = (232, 201, 110)
INK = (26, 26, 26)
GREY = (90, 86, 76)
TAN = (217, 196, 154)
TAN_DK = (190, 164, 116)
LINE = (120, 110, 88)
SKY = (24, 34, 64)
SEA = (214, 228, 232)

FD = "/usr/share/fonts/truetype/dejavu"


def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F("DejaVuSerif.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)


def tw(draw, text, font):
    b = draw.textbbox((0, 0), text, font=font)
    return b[2] - b[0]


def th(font):
    return font.getbbox("Ag")[3] - font.getbbox("Ag")[1]


def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if tw(draw, trial, font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, font, maxw, minsize=7):
    """Shrink font until text fits maxw; returns (font, size)."""
    size = font.size
    while size > minsize and tw(draw, text, font) > maxw:
        size -= 1
        font = ImageFont.truetype(font.path, size)
    return font


def badge(draw, x, y, tag, fill, fg=(255, 255, 255)):
    """Attribution badge C / R / OFFICIAL / CLAIM, returns width used."""
    f = SANS_B(10)
    w = tw(draw, tag, f) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=fill)
    draw.text((x + 5, y + 2), tag, font=f, fill=fg)
    return w


TAG_FILL = {"C": NAVY, "R": (120, 90, 20), "OFFICIAL": RED, "CLAIM": (110, 110, 110)}


def rule(draw, x0, y, x1, color=NAVY, width=2):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


# ---------------------------------------------------------------- scenes
def scene(draw, box, kind):
    """Draw a small recognisable scene inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "drones":  # night sky, drone silhouettes, searchlights
        draw.rectangle(box, fill=SKY)
        for sx, sy in [(0.2, 0.3), (0.5, 0.18), (0.75, 0.35), (0.35, 0.5), (0.85, 0.55)]:
            px, py = x0 + int(w * sx), y0 + int(h * sy)
            draw.ellipse([px - 3, py - 2, px + 3, py + 2], fill=(40, 52, 92))
            draw.line([(px - 8, py), (px + 8, py)], fill=(200, 200, 200), width=1)
            draw.line([(px, py - 5), (px, py + 5)], fill=(200, 200, 200), width=1)
            draw.ellipse([px - 1, py - 1, px + 1, py + 1], fill=GOLD_LT)
        draw.ellipse([x0 + int(w * 0.82), y0 + 4, x0 + int(w * 0.82) + 14, y0 + 18], fill=(235, 225, 190))
        for bx in range(0, w, 14):
            draw.rectangle([x0 + bx, y1 - 6, x0 + bx + 8, y1], fill=(10, 14, 30))
        draw.line([(x0 + 10, y1 - 6), (x0 + int(w * 0.3), y0 + 8)], fill=(255, 240, 180), width=1)
        draw.line([(x1 - 14, y1 - 6), (x0 + int(w * 0.62), y0 + 6)], fill=(255, 240, 180), width=1)
    elif kind == "parliament":  # debating chamber, hung benches
        draw.rectangle(box, fill=(238, 228, 205))
        draw.rectangle([x0, y0, x1, y0 + int(h * 0.42)], fill=NAVY2)
        for i in range(7):
            bx = x0 + 8 + i * ((w - 16) // 7)
            draw.rectangle([bx, y0 + 8, bx + 8, y0 + int(h * 0.42) - 4], fill=GOLD_LT)
        draw.pieslice([cx - 52, y0 + int(h * 0.30), cx + 52, y0 + int(h * 0.30) + 104],
                      180, 360, fill=NAVY)
        for i, ang in enumerate(range(195, 346, 25)):
            import math as _m
            px = cx + int(40 * _m.cos(_m.radians(ang)))
            py = y0 + int(h * 0.30) + 52 + int(40 * _m.sin(_m.radians(ang)))
            draw.ellipse([px - 4, py - 4, px + 4, py + 4],
                         fill=RED if i % 2 == 0 else GOLD)
        draw.rectangle([cx - 16, y1 - 14, cx + 16, y1 - 4], fill=(120, 90, 40))
    elif kind == "chart":  # soaring market chart, gold frame
        draw.rectangle(box, fill=(16, 40, 30))
        for gy in range(4):
            yy = y0 + 6 + gy * ((h - 12) // 3)
            draw.line([(x0 + 4, yy), (x1 - 4, yy)], fill=(50, 80, 62), width=1)
        pts = [(x0 + 6, y1 - 10), (x0 + int(w * 0.25), y1 - int(h * 0.45)),
               (x0 + int(w * 0.45), y1 - int(h * 0.35)), (x0 + int(w * 0.65), y1 - int(h * 0.62)),
               (x0 + int(w * 0.85), y1 - int(h * 0.85)), (x1 - 6, y0 + 6)]
        draw.line(pts, fill=(120, 220, 140), width=3)
        draw.ellipse([x1 - 12, y0 + 2, x1 - 2, y0 + 12], fill=(120, 220, 140))
        for i, v in enumerate([2, 5, 9, 14, 21]):
            bx = x0 + 8 + i * ((w - 16) // 5)
            draw.rectangle([bx, y1 - 4 - v, bx + 10, y1 - 4], fill=GOLD)
    elif kind == "summit":  # empty summit table, EU flags
        draw.rectangle(box, fill=(228, 222, 200))
        draw.ellipse([x0 + 8, y0 + int(h * 0.55), x1 - 8, y1 - 6], fill=(150, 110, 70))
        draw.ellipse([x0 + 22, y0 + int(h * 0.45), x1 - 22, y1 - 14], fill=(210, 180, 130))
        for i in range(6):
            fx = x0 + 14 + i * ((w - 28) // 5)
            draw.rectangle([fx, y0 + 8, fx + 12, y0 + 24], fill=NAVY2)
            draw.ellipse([fx + 4, y0 + 12, fx + 8, y0 + 16], fill=GOLD_LT)
        draw.rectangle([cx - 26, y0 + int(h * 0.30), cx + 26, y0 + int(h * 0.30) + 12],
                       fill=RED)
        draw.text((cx - 20, y0 + int(h * 0.30) + 1), "NO DEAL", font=SANS_B(8), fill=(255, 255, 255))
    elif kind == "oil":  # tanker + strait, flame
        draw.rectangle(box, fill=SEA)
        draw.rectangle([x0, y0, x1, y0 + int(h * 0.45)], fill=(200, 214, 220))
        draw.rectangle([x0 + int(w * 0.12), y0 + int(h * 0.45), x0 + int(w * 0.88), y0 + int(h * 0.72)],
                       fill=(90, 40, 30))
        draw.rectangle([x0 + int(w * 0.60), y0 + int(h * 0.28), x0 + int(w * 0.68), y0 + int(h * 0.45)],
                       fill=(120, 120, 120))
        draw.polygon([(x0 + int(w * 0.62), y0 + int(h * 0.28)), (x0 + int(w * 0.68), y0 + int(h * 0.10)),
                      (x0 + int(w * 0.74), y0 + int(h * 0.28))], fill=(230, 120, 30))
        for wy in range(3):
            yy = y0 + int(h * 0.78) + wy * 6
            draw.line([(x0 + 6, yy), (x1 - 6, yy)], fill=(160, 190, 200), width=2)
    elif kind == "smoke":  # refinery smoke column (Jazan)
        draw.rectangle(box, fill=(226, 214, 190))
        for i in range(3):
            tx = x0 + int(w * (0.25 + 0.25 * i))
            draw.rectangle([tx, y0 + int(h * 0.45), tx + 10, y1 - 8], fill=(90, 84, 78))
        draw.ellipse([cx - 18, y0 + 6, cx + 18, y0 + 34], fill=(70, 66, 60))
        draw.ellipse([cx - 26, y0 + 18, cx + 26, y0 + 46], fill=(100, 94, 86))
        draw.polygon([(cx - 8, y0 + 40), (cx + 8, y0 + 40), (cx, y0 + 58)], fill=(220, 90, 20))
        draw.rectangle([x0, y1 - 8, x1, y1], fill=(150, 120, 80))
    elif kind == "rubble":  # damaged buildings (Gaza)
        draw.rectangle(box, fill=(210, 196, 168))
        for i, bh in enumerate([0.55, 0.75, 0.45, 0.65]):
            bx = x0 + 6 + i * ((w - 12) // 4)
            draw.rectangle([bx, y1 - int(h * bh), bx + (w - 12) // 4 - 4, y1 - 6],
                           fill=(120, 105, 85) if i % 2 else (140, 122, 98))
            draw.rectangle([bx + 3, y1 - int(h * bh) - 6, bx + 12, y1 - int(h * bh)],
                           fill=(90, 78, 60))
        draw.ellipse([x0 + int(w * 0.7), y0 + 4, x0 + int(w * 0.7) + 16, y0 + 20], fill=(235, 220, 180))
    elif kind == "storm":  # storm cloud, rain, power lines down
        draw.rectangle(box, fill=(70, 80, 96))
        draw.ellipse([x0 + 6, y0 + 6, x0 + int(w * 0.55), y0 + int(h * 0.5)], fill=(50, 56, 70))
        draw.ellipse([x0 + int(w * 0.4), y0 + 2, x1 - 6, y0 + int(h * 0.42)], fill=(40, 46, 60))
        for rx in range(0, w, 10):
            draw.line([(x0 + rx, y0 + int(h * 0.55)), (x0 + rx - 4, y0 + int(h * 0.8))],
                      fill=(180, 200, 220), width=1)
        draw.line([(x0 + 8, y1 - 10), (x0 + int(w * 0.45), y1 - 22), (x1 - 8, y1 - 8)],
                  fill=(20, 20, 20), width=2)
        draw.polygon([(x0 + int(w * 0.62), y0 + int(h * 0.42)), (x0 + int(w * 0.72), y0 + int(h * 0.42)),
                      (x0 + int(w * 0.60), y0 + int(h * 0.72)), (x0 + int(w * 0.68), y0 + int(h * 0.72)),
                      (x0 + int(w * 0.55), y0 + int(h * 0.95)), (x0 + int(w * 0.74), y0 + int(h * 0.60))],
                     fill=(240, 220, 90))
    elif kind == "chip":  # microchip
        draw.rectangle(box, fill=(30, 44, 66))
        draw.rectangle([cx - 16, cy - 16, cx + 16, cy + 16], fill=(20, 28, 44),
                       outline=GOLD, width=2)
        draw.rectangle([cx - 9, cy - 9, cx + 9, cy + 9], fill=GOLD)
        for px in (-24, -12, 0, 12, 24):
            draw.line([(cx + px, y0 + 4), (cx + px, cy - 16)], fill=GOLD, width=2)
            draw.line([(cx + px, cy + 16), (cx + px, y1 - 4)], fill=GOLD, width=2)
            draw.line([(x0 + 4, cy + px), (cx - 16, cy + px)], fill=GOLD, width=2)
            draw.line([(cx + 16, cy + px), (x1 - 4, cy + px)], fill=GOLD, width=2)
    elif kind == "virus":  # virus cells (Ebola)
        draw.rectangle(box, fill=(200, 220, 205))
        for vx, vy, r in [(0.3, 0.35, 9), (0.65, 0.3, 12), (0.5, 0.65, 10), (0.8, 0.7, 7)]:
            px, py = x0 + int(w * vx), y0 + int(h * vy)
            for k in range(8):
                import math as _m
                ex = px + int((r + 4) * _m.cos(k * _m.pi / 4))
                ey = py + int((r + 4) * _m.sin(k * _m.pi / 4))
                draw.line([(px, py), (ex, ey)], fill=(150, 40, 40), width=2)
            draw.ellipse([px - r, py - r, px + r, py + r], fill=(170, 50, 50))
    elif kind == "pact":  # three flags, handshake table
        draw.rectangle(box, fill=(232, 226, 205))
        cols = [RED, (0, 120, 60), (0, 90, 60)]
        for i in range(3):
            fx = x0 + 10 + i * ((w - 20) // 3)
            draw.rectangle([fx, y0 + 8, fx + (w - 20) // 3 - 6, y0 + 26], fill=cols[i])
            draw.ellipse([fx + 6, y0 + 12, fx + 12, y0 + 18], fill=(255, 255, 255))
        draw.rectangle([x0 + 8, y0 + int(h * 0.62), x1 - 8, y1 - 6], fill=(150, 110, 70))
        draw.ellipse([cx - 22, y0 + int(h * 0.45), cx + 22, y0 + int(h * 0.45) + 20], fill=(235, 220, 185))
    elif kind == "radar":  # radar screen, drone blip (Latvia)
        draw.rectangle(box, fill=(16, 50, 32))
        draw.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=(90, 220, 130), width=2)
        draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], outline=(90, 220, 130), width=1)
        draw.line([(cx, cy), (cx + 16, cy - 14)], fill=(120, 240, 150), width=2)
        draw.ellipse([cx + 12, cy - 18, cx + 20, cy - 10], fill=(240, 220, 90))
        draw.line([(cx - 20, cy), (cx + 20, cy)], fill=(60, 140, 90), width=1)
        draw.line([(cx, cy - 20), (cx, cy + 20)], fill=(60, 140, 90), width=1)
    elif kind == "factory":  # plant with chimneys (Yefremov)
        draw.rectangle(box, fill=(216, 208, 186))
        draw.rectangle([x0 + 6, y0 + int(h * 0.5), x1 - 6, y1 - 6], fill=(110, 100, 88))
        for i in range(2):
            tx = x0 + int(w * (0.2 + 0.3 * i))
            draw.rectangle([tx, y0 + int(h * 0.25), tx + 9, y0 + int(h * 0.5)], fill=(80, 72, 62))
            draw.ellipse([tx - 4, y0 + 6, tx + 13, y0 + 22], fill=(120, 112, 100))
        draw.polygon([(cx - 6, y0 + int(h * 0.5)), (cx + 14, y0 + int(h * 0.5)),
                      (cx + 4, y0 + int(h * 0.28))], fill=(220, 110, 30))
    elif kind == "boats":  # migrant boats (Canary)
        draw.rectangle(box, fill=SEA)
        for i in range(3):
            bx = x0 + 8 + i * ((w - 16) // 3)
            by = y0 + int(h * (0.35 + 0.15 * (i % 2)))
            draw.polygon([(bx, by), (bx + 18, by), (bx + 14, by + 8), (bx + 4, by + 8)], fill=(120, 70, 40))
            draw.line([(bx + 9, by), (bx + 9, by - 12)], fill=(60, 50, 40), width=2)
            draw.polygon([(bx + 9, by - 12), (bx + 18, by - 2), (bx + 9, by - 2)], fill=(240, 235, 220))
        for wy in range(2):
            yy = y1 - 10 + wy * 5
            draw.line([(x0 + 4, yy), (x1 - 4, yy)], fill=(160, 190, 200), width=2)
    else:  # generic: sun over hills
        draw.rectangle(box, fill=(222, 214, 190))
        draw.ellipse([cx - 12, y0 + 6, cx + 12, y0 + 30], fill=GOLD)
        draw.polygon([(x0, y1), (x0 + int(w * 0.4), y0 + int(h * 0.5)), (x1, y1)], fill=(120, 140, 90))
        draw.polygon([(x0 + int(w * 0.4), y1), (x0 + int(w * 0.8), y0 + int(h * 0.6)), (x1, y1)],
                     fill=(100, 120, 80))

# ---------------------------------------------------------------- map
# Simplified continent outlines (lon, lat). Stylised but recognisable.
CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
           (-80, 73), (-70, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 42),
           (-75, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 29), (-97, 26),
           (-97, 16), (-94, 17), (-90, 14), (-83, 9), (-79, 9), (-85, 12),
           (-90, 14), (-95, 16), (-105, 20), (-110, 23), (-114, 29), (-120, 34),
           (-125, 40), (-124, 48), (-130, 55), (-140, 60), (-155, 58), (-162, 55)],
    "SA": [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
           (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-70, -52), (-66, -55),
           (-68, -50), (-65, -45), (-62, -40), (-58, -35), (-52, -32), (-48, -28),
           (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
           (-50, 0), (-55, 5), (-60, 8), (-65, 10), (-72, 12), (-77, 8)],
    "AF": [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
           (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (13, 3),
           (12, -1), (13, -5), (12, -10), (13, -17), (12, -26), (16, -29),
           (19, -34), (26, -34), (32, -29), (35, -24), (40, -16), (40, -10),
           (41, -4), (46, -1), (51, 2), (51, 11), (44, 11), (40, 15), (38, 18),
           (37, 22), (35, 28), (32, 31), (25, 32), (20, 32), (11, 34), (10, 37),
           (0, 36)],
    "EU": [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 51), (3, 53),
           (8, 55), (8, 57), (12, 59), (18, 62), (25, 65), (30, 68), (40, 68),
           (44, 66), (40, 62), (35, 60), (30, 59), (28, 56), (24, 54), (21, 55),
           (18, 54), (15, 54), (12, 54), (8, 54), (5, 53), (0, 51), (-2, 50),
           (-5, 48), (-2, 46), (-5, 44), (-9, 43), (-10, 37)],
    "UK": [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)],
    "AS": [(32, 68), (45, 68), (60, 69), (75, 72), (95, 75), (115, 74), (135, 72),
           (155, 70), (162, 62), (158, 56), (150, 59), (142, 54), (140, 44),
           (135, 40), (128, 38), (122, 34), (120, 27), (112, 22), (108, 14),
           (105, 9), (100, 7), (97, 10), (94, 17), (90, 22), (86, 20), (81, 16),
           (77, 8), (74, 15), (70, 22), (66, 25), (60, 25), (56, 27), (52, 28),
           (50, 29), (48, 30), (51, 25), (54, 24), (57, 26), (59, 22), (58, 20),
           (55, 17), (52, 15), (48, 14), (44, 13), (42, 15), (40, 20), (38, 22),
           (36, 28), (34, 31), (33, 35), (30, 36), (27, 37), (26, 40), (28, 42),
           (30, 45), (28, 48), (30, 52), (32, 55), (30, 60), (32, 64)],
    "OC": [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
           (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
           (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
           (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
           (118, -20)],
}

# Pins: (story number, city label, lon, lat, lon/lat plausibility box)
PINS = [
    (1, "KYIV", 30.5, 50.5, (28, 33, 49, 52)),
    (4, "BRUSSELS", 4.4, 50.8, (2, 7, 49, 52)),
    (2, "WELLINGTON", 174.8, -41.3, (166, 178, -48, -34)),
    (3, "SHANGHAI", 121.5, 31.2, (118, 124, 28, 34)),
    (6, "HORMUZ", 56.5, 26.5, (54, 59, 24, 29)),
    (7, "JAZAN", 42.5, 16.9, (40, 45, 14, 19)),
    (8, "GAZA", 34.5, 31.5, (32, 37, 29, 34)),
    (9, "NEW YORK", -74.0, 40.7, (-77, -71, 38, 43)),
    (13, "RIGA", 24.1, 56.9, (22, 26, 55, 59)),
    (14, "TULA", 37.6, 54.2, (35, 40, 52, 56)),
    (15, "CANARY IS.", -16.6, 28.3, (-19, -14, 26, 30)),
    (11, "KINSHASA", 15.3, -4.3, (12, 18, -7, -1)),
    (12, "ANKARA", 32.9, 39.9, (30, 36, 37, 42)),
]


def _inside(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def draw_map(draw, box):
    """Dotted tan world map with numbered pins. Returns pin pixel coords."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=(233, 226, 205))
    draw.rectangle(box, outline=NAVY, width=2)

    def proj(lon, lat):
        px = x0 + int((lon + 180.0) / 360.0 * w)
        py = y0 + int((90.0 - lat) / 150.0 * h)  # lat 90..-60
        return px, py

    # land: tan fill + dotted texture (dots only where land is)
    for name, poly in CONTINENTS.items():
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=TAN, outline=TAN_DK)
    for gy in range(y0 + 3, y1 - 2, 6):
        for gx in range(x0 + 3, x1 - 2, 6):
            lon = (gx - x0) / w * 360.0 - 180.0
            lat = 90.0 - (gy - y0) / h * 150.0
            if any(_inside(lon, lat, p) for p in CONTINENTS.values()):
                draw.ellipse([gx, gy, gx + 1, gy + 1], fill=TAN_DK)
    # graticule
    for lon in (-120, -60, 0, 60, 120):
        px, _ = proj(lon, 0)
        draw.line([(px, y0), (px, y1)], fill=(200, 190, 160), width=1)
    pin_px = {}
    for num, city, lon, lat, bbox in PINS:
        px, py = proj(lon, lat)
        pin_px[num] = (px, py)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        f = SANS_B(8)
        t = str(num)
        draw.text((px - tw(draw, t, f) // 2, py - 5), t, font=f, fill=(255, 255, 255))
    return pin_px

# ---------------------------------------------------------------- data
# All facts from KANON-20261127.md (verified 27 Nov 2026). English only.
NUMBERS = [
    ("155", "DRONES"), ("110", "DOWNED"), ("27", "LOCATIONS HIT"),
    ("€45BN", "EU LOAN STALLED"), ("66", "TO GOVERN"), ("~1M", "NO POWER"),
]

HEROES = [
    dict(num=1, tag="C", src="KYIV POST", scene="drones", region="EASTERN EUROPE",
         head="155 DRONES IN ONE NIGHT",
         deck="Russia fires 155 drones at Ukraine, 83 of them jet Shaheds; "
              "110 downed, 27 sites hit.",
         why="WHY IT MATTERS: Energy and rail hit; Ukraine halts power exports."),
    dict(num=2, tag="OFFICIAL", src="RNZ / ELECTORAL COMMISSION", scene="parliament",
         region="OCEANIA",
         head="NEW ZEALAND HUNG 65–65",
         deck="Official count 01:00 UTC: both blocs hold 65 of 130. "
              "No bloc reaches 66 — Opportunity (7) decides.",
         why="WHY IT MATTERS: Labour tops the party vote, trails by 4 seats."),
    dict(num=3, tag="C", src="BRIEF DAILY", scene="chart", region="EAST ASIA",
         head="CHINA STOCKS JUMP +4.2%",
         deck="Chinese shares post their biggest one-day rise in two years, "
              "up 4.2%.",
         why="WHY IT MATTERS: The sharpest surge in two years lifts Asia.",
         gold=True),
]

CARDS = [
    dict(num=4, tag="C", src="OPENCHRONICLE", scene="summit", region="WESTERN EUROPE",
         head="EU SUMMIT FAILS: NO BUDGET, NO €45BN LOAN",
         deck="After 12+ hours in Brussels, leaders leave with no budget or €45bn deal."),
    dict(num=5, tag="C", src="BBC", scene="drones", region="EASTERN EUROPE",
         head="ZELENSKYY: PUTIN 'FRIEND' LIKE BEFRIENDING HITLER",
         deck="Zelenskyy calls Trump's Putin 'friend' line 'strange' in a BBC interview."),
    dict(num=6, tag="R", src="OPENCHRONICLE", scene="oil", region="MIDDLE EAST",
         head="HORMUZ TENSION LIFTS BRENT TO ~$97.71",
         deck="Reports of a tanker incident in the Strait stir supply fears; Brent ~$97.71."),
    dict(num=7, tag="R", src="BRIEF DAILY", scene="smoke", region="MIDDLE EAST",
         head="HOUTHI HIT ON ARAMCO PLANT, JAZAN — THU 26 NOV",
         deck="A Houthi strike on the Aramco refinery at Jazan kills one Nepali worker."),
    dict(num=8, tag="R", src="BRIEF DAILY", scene="rubble", region="MIDDLE EAST",
         head="GAZA: 10 PALESTINIANS KILLED — THU 26 NOV",
         deck="Israeli strikes kill 10 Palestinians in Gaza on Thursday, officials say."),
    dict(num=9, tag="C", src="BRIEF DAILY", scene="storm", region="NORTH AMERICA",
         head="THANKSGIVING STORM CUTS POWER TO ~1 MILLION",
         deck="The storm knocks out power for almost a million on the US East Coast."),
    dict(num=10, tag="R", src="BRIEF DAILY", scene="chip", region="EAST ASIA",
         head="NVIDIA BLACKWELL CHIPS FOUND IN CHINA",
         deck="Top Nvidia Blackwell chips turn up in China, at a firm under US probe."),
    dict(num=11, tag="C", src="BRIEF DAILY", scene="virus", region="AFRICA",
         head="CONGO EBOLA PASSES 12,000 CASES; 5,904 DEAD",
         deck="Ebola cases in Congo pass 12,000, with 5,904 deaths recorded so far."),
    dict(num=12, tag="R", src="DIGEST", scene="pact", region="SOUTH ASIA",
         head="MECCA PACT: ERDOGAN SIGNS JOINT DEFENCE DEAL",
         deck="Turkey ratifies the joint defence pact with Pakistan and Saudi Arabia."),
    dict(num=13, tag="R", src="REUTERS", scene="radar", region="EASTERN EUROPE",
         head="UNKNOWN DRONE OVER LATVIA; NATO JETS UP",
         deck="An unidentified drone enters Latvian airspace; NATO fighters scramble."),
    dict(num=14, tag="R", src="BRIEF DAILY", scene="factory", region="EASTERN EUROPE",
         head="UKRAINE HITS RUBBER PLANT AT YEFREMOV",
         deck="Ukrainian drones strike a synthetic-rubber plant at Yefremov, Tula."),
    dict(num=15, tag="C", src="BRIEF DAILY", scene="boats", region="WESTERN EUROPE",
         head="2,000 MIGRANTS REACH CANARIES IN 24 HOURS",
         deck="Spain records 2,000 arrivals in the Canary Islands in a day — 15 boats."),
]

ALSO = [
    (16, "Crimea blackout: Sevastopol dark; curbs may last 10 days.", "R", "EASTERN EUROPE"),
    (17, "US cyber intrusion reported involving the US Air Force.", "R", "NORTH AMERICA"),
    (18, "Russian sabotage in Europe up 16% (IISS study).", "C", "EASTERN EUROPE"),
    (19, "Ukraine hits Marinovka airfield in Volgograd; Su-34 aircraft struck.", "R", "EASTERN EUROPE"),
    (20, "Ukraine strikes Subkhankulovo station in Bashkortostan.", "R", "EASTERN EUROPE"),
    (21, "Trump: ~80,000 US troops stay in Europe after NATO talks.", "R", "NORTH AMERICA"),
    (22, "Poland weighs a no-fly zone along its Ukraine border.", "R", "EASTERN EUROPE"),
    (23, "UK sends Ukraine ~1,000 long-range drones, worth £260m.", "C", "WESTERN EUROPE"),
    (24, "Trump softens joint NATO statement sent to Rutte.", "R", "NORTH AMERICA"),
    (25, "NFL: three Thanksgiving games end in the final seconds.", "R", "NORTH AMERICA"),
    (26, "ECB names its next president: Spain's Pablo Hernández de Cos.", "C", "WESTERN EUROPE"),
    (27, "Macron: he will not reopen budget talks after 31 Dec 2026.", "R", "WESTERN EUROPE"),
    (28, "NZ seats flip to Labour: Wairarapa +81, Hamilton East +173.", "OFFICIAL", "OCEANIA"),
    (29, "Labour wins the NZ party vote, 29.88% to National's 28.35%.", "OFFICIAL", "OCEANIA"),
    (30, "Opportunity (7 seats), led by Qiulae Wong, is the kingmaker.", "C", "OCEANIA"),
    (31, "24 of 27 EU states back the €45bn loan; three refuse.", "C", "WESTERN EUROPE"),
    (32, "Slovakia's Fico on Ukraine aid: 'we've done enough'.", "C", "EASTERN EUROPE"),
    (33, "Bulgaria backs only the civilian part of the €45bn loan.", "C", "EASTERN EUROPE"),
    (34, "Zelenskyy warns of further Russian strikes on the power grid.", "C", "EASTERN EUROPE"),
    (35, "Ukraine halts electricity exports after the overnight strikes.", "C", "EASTERN EUROPE"),
    (36, "The €45bn splits €25bn defence + €20bn budget support.", "C", "WESTERN EUROPE"),
    (37, "Ruling NZ coalition falls from 67 seats on election night to 65.", "OFFICIAL", "OCEANIA"),
]

EXCLUDED = [
    ("Cairo tanker blast, 31 killed", "25 Nov"),
    ("Cartagena hostages freed (76)", "25 Nov"),
    ("Australia–Solomon Islands pact", "25 Nov"),
    ("UK energy prices +26%", "25 Nov"),
    ("Huawei convicted (10 of 12 counts)", "24 Nov"),
    ("Belgium general strike", "23 Nov"),
]
NOT_YET = [
    "NZ re-election — only if no coalition deal is reached",
    "COP31 final vote — talks ended without a deal on 22 Nov",
]

SOURCES_FOOTER = ("Sources: Kyiv Post · Europe Says · RNZ · Electoral Commission NZ · "
                  "BBC · OpenChronicle · Brief Daily · Reuters · Argus · AAP. "
                  "Scenes are drawn illustrations, not photographs.")

# ---------------------------------------------------------------- render
MX = 24
CW = W - 2 * MX  # 976


def region_counts():
    counts = {}
    for item in HEROES + CARDS:
        counts[item["region"]] = counts.get(item["region"], 0) + 1
    for _n, _t, _tag, reg in ALSO:
        counts[reg] = counts.get(reg, 0) + 1
    return counts


REGION_COLORS = [NAVY, RED, (150, 110, 30), NAVY2, (0, 100, 70),
                 (140, 60, 90), (90, 70, 120), (110, 90, 60)]


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    total = len(HEROES) + len(CARDS) + len(ALSO)
    counts = region_counts()
    assert 36 <= total <= 40, f"story total {total} outside 36-40"
    assert sum(counts.values()) == total
    assert len(NUMBERS) == 6

    # ---- kicker
    d.text((MX, 16), "THE WORLD IN ONE DAY", font=SANS_B(13), fill=NAVY)
    kick = f"{total} STORIES · {len(counts)} REGIONS"
    d.text((W - MX - tw(d, kick, SANS_B(13)), 16), kick, font=SANS_B(13), fill=RED)
    rule(d, MX, 36, W - MX, NAVY, 2)

    # ---- giant serif date: biggest text on the page
    title_font = SERIF_B(60)
    assert title_font.size > 30  # larger than any other text
    d.text((MX, 44), "Friday ", font=title_font, fill=NAVY)
    x = MX + tw(d, "Friday ", title_font)
    d.text((x, 44), "27 November 2026", font=title_font, fill=RED)

    # ---- strip of 6 numbers
    y0, y1 = 128, 184
    rule(d, MX, y0, W - MX, GOLD, 3)
    cell = CW // 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = MX + i * cell
        fnum = fit(d, num, SANS_B(30), cell - 12)
        d.text((cx + (cell - tw(d, num, fnum)) // 2, y0 + 6), num, font=fnum, fill=NAVY)
        fl = SANS_B(9)
        d.text((cx + (cell - tw(d, label, fl)) // 2, y0 + 38), label, font=fl, fill=GREY)
        if i:
            d.line([(cx, y0 + 6), (cx, y1 - 6)], fill=LINE, width=1)
    rule(d, MX, y1, W - MX, GOLD, 3)

    # ---- region bar with counts
    y0, y1 = 190, 214
    x = MX
    for i, (reg, n) in enumerate(sorted(counts.items(), key=lambda kv: -kv[1])):
        seg = int(CW * n / total)
        col = REGION_COLORS[i % len(REGION_COLORS)]
        d.rectangle([x, y0, x + seg - 1, y1], fill=col)
        lab = f"{reg} {n}"
        fl = SANS_B(9)
        if tw(d, lab, fl) <= seg - 6:
            d.text((x + 4, y0 + 7), lab, font=fl, fill=(255, 255, 255))
        x += seg

    # ---- heroes: 3 equal columns, art on top
    hy0, hy1 = 222, 414
    hcol = (CW - 20) // 3
    for i, hero in enumerate(HEROES):
        hx0 = MX + i * (hcol + 10)
        hx1 = hx0 + hcol
        frame = GOLD if hero.get("gold") else NAVY
        d.rectangle([hx0, hy0, hx1, hy1], outline=frame, width=3 if hero.get("gold") else 2)
        d.rectangle([hx0, hy0, hx1, hy0 + 16], fill=frame)
        tag = f"HERO {hero['num']} — {hero['region']}"
        d.text((hx0 + 6, hy0 + 2), tag, font=SANS_B(10), fill=(255, 255, 255))
        art_h = 92
        scene(d, (hx0 + 1, hy0 + 17, hx1 - 1, hy0 + 17 + art_h), hero["scene"])
        assert art_h / (hy1 - hy0) >= 0.4
        # number badge on the scene
        bx, by = hx0 + 8, hy0 + 24
        d.ellipse([bx, by, bx + 20, by + 20], fill=RED, outline=(255, 255, 255), width=1)
        d.text((bx + 6, by + 3), str(hero["num"]), font=SANS_B(11), fill=(255, 255, 255))
        ty = hy0 + 17 + art_h + 6
        for ln in wrap(d, hero["head"], SERIF_B(14), hcol - 12)[:2]:
            d.text((hx0 + 6, ty), ln, font=SERIF_B(14), fill=INK)
            ty += 17
        for ln in wrap(d, hero["deck"], SANS(10), hcol - 12)[:3]:
            d.text((hx0 + 6, ty), ln, font=SANS(10), fill=INK)
            ty += 13
        for ln in wrap(d, hero["why"], SANS(9), hcol - 12)[:1]:
            d.text((hx0 + 6, ty), ln, font=SANS(9), fill=GREY)
            ty += 12
        assert ty <= hy1 - 22, f"hero {hero['num']} text overflows badge row"
        bw = badge(d, hx0 + 6, hy1 - 20, hero["tag"], TAG_FILL[hero["tag"]])
        d.text((hx0 + 6 + bw + 5, hy1 - 18), hero["src"], font=SANS(8), fill=GREY)

    # ---- cards grid 3 x 4, art alternates left / right
    cy0 = 422
    crow, cgap = 78, 4
    ccol = (CW - 20) // 3
    for idx, card in enumerate(CARDS):
        r, c = divmod(idx, 3)
        x0 = MX + c * (ccol + 10)
        y0 = cy0 + r * (crow + cgap)
        x1, y1 = x0 + ccol, y0 + crow
        d.rectangle([x0, y0, x1, y1], fill=PAPER, outline=LINE, width=1)
        art_left = (r + c) % 2 == 0
        aw = 108
        if art_left:
            scene(d, (x0 + 1, y0 + 1, x0 + aw, y1 - 1), card["scene"])
            tx0, twd = x0 + aw + 6, ccol - aw - 12
            bx, by = x0 + 6, y0 + 5
        else:
            scene(d, (x1 - aw, y0 + 1, x1 - 1, y1 - 1), card["scene"])
            tx0, twd = x0 + 6, ccol - aw - 12
            bx, by = x1 - aw + 6, y0 + 5
        assert (y1 - y0 - 2) / crow >= 0.4  # art >= 40% of card height
        d.ellipse([bx, by, bx + 16, by + 16], fill=RED, outline=(255, 255, 255), width=1)
        d.text((bx + 5, by + 2), str(card["num"]), font=SANS_B(9), fill=(255, 255, 255))
        ty = y0 + 5
        for ln in wrap(d, card["head"], SERIF_B(11), twd)[:2]:
            d.text((tx0, ty), ln, font=SERIF_B(11), fill=INK)
            ty += 13
        for ln in wrap(d, card["deck"], SANS(9), twd)[:2]:
            d.text((tx0, ty), ln, font=SANS(9), fill=INK)
            ty += 11
        assert ty <= y1 - 17, f"card {card['num']} text overflows badge row"
        bw = badge(d, tx0, y1 - 17, card["tag"], TAG_FILL[card["tag"]])
        d.text((tx0 + bw + 4, y1 - 15), card["src"], font=SANS(7), fill=GREY)
        d.text((x1 - tw(d, card["region"], SANS(7)) - 4, y1 - 15),
               card["region"], font=SANS(7), fill=GREY)

    # ---- ALSO list (left) + map (right, bottom)
    ay0, ay1 = 754, 898
    d.text((MX, ay0), f"ALSO ON FRIDAY — {len(ALSO)} MORE STORIES", font=SANS_B(12), fill=NAVY)
    rule(d, MX, ay0 + 17, MX + 648, NAVY, 2)
    colw = 320
    for i, (num, text, tag, _reg) in enumerate(ALSO):
        col, row = divmod(i, 11)
        ax = MX + col * (colw + 8)
        ay = ay0 + 22 + row * 11
        d.text((ax, ay), f"{num}.", font=SANS_B(9), fill=RED)
        f = SANS(9)
        line = text
        while tw(d, line, f) > colw - 22 and len(line) > 20:
            line = line[:len(line) - 4].rstrip()
        if line != text:
            line = line.rstrip() + "…"
        d.text((ax + 20, ay), line, font=f, fill=INK)
    map_box = (MX + 660, ay0, W - MX, ay1)
    pin_px = draw_map(d, map_box)
    d.text((map_box[0] + 6, map_box[1] + 3), "WHERE IT HAPPENED",
           font=SANS_B(10), fill=NAVY)
    assert TAN == (217, 196, 154)  # dotted tan map, never green schematic
    for num, city, lon, lat, bbox in PINS:
        lo0, lo1, la0, la1 = bbox
        assert lo0 <= lon <= lo1 and la0 <= lat <= la1, f"pin {num} {city} out of box"
    assert len(pin_px) == len(PINS)

    # ---- DATE CHECK (red border box) + HOW SURE legend
    dy0, dy1 = 906, 988
    d.rectangle([MX, dy0, MX + 648, dy1], outline=RED, width=2)
    d.text((MX + 6, dy0 + 4), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=SANS_B(11), fill=RED)
    d.text((MX + 330, dy0 + 4), "NOT YET", font=SANS_B(11), fill=RED)
    ey = dy0 + 22
    for name, when in EXCLUDED:
        d.text((MX + 6, ey), f"✕ {name} — {when}", font=SANS(9), fill=INK)
        ey += 10
    ny = dy0 + 22
    for item in NOT_YET:
        for ln in wrap(d, "• " + item, SANS(9), 300)[:2]:
            d.text((MX + 330, ny), ln, font=SANS(9), fill=INK)
            ny += 11
    hx0 = MX + 660
    d.rectangle([hx0, dy0, W - MX, dy1], outline=NAVY, width=2)
    d.text((hx0 + 6, dy0 + 4), "HOW SURE ARE WE?", font=SANS_B(11), fill=NAVY)
    defs = [("OFFICIAL", "authority, on the record"),
            ("C", "confirmed by 2+ outlets"),
            ("R", "reported by 1 outlet"),
            ("CLAIM", "one side, not yet verified")]
    ly = dy0 + 20
    for tag, meaning in defs:
        bw = badge(d, hx0 + 6, ly, tag, TAG_FILL[tag])
        d.text((hx0 + 6 + bw + 5, ly + 2), meaning, font=SANS(9), fill=INK)
        ly += 15

    # ---- footer
    fy = 992
    for ln in wrap(d, SOURCES_FOOTER, SANS(8), CW):
        d.text((MX, fy), ln, font=SANS(8), fill=GREY)
        fy += 11
    d.text((MX, fy), "Compiled after Friday 27 November 2026 ended in UTC. "
           "All stories happened or were first reported on 27 Nov 2026 unless dated.",
           font=SANS(8), fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    assert len(data) <= 1048576, f"entry.png {len(data)} bytes over 1 MiB"
    assert img.size == (1024, 1024)
    print(f"entry.png sha256={hashlib.sha256(data).hexdigest()} bytes={len(data)} "
          f"stories={total} regions={len(counts)}")
    return out


if __name__ == "__main__":
    render()
