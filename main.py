#!/usr/bin/env python3
"""news-image-20261206: one image summing up the world's news of
Sunday 6 December 2026. Draws a 1024x1024 news poster with Pillow and
writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Deterministic: no network, no clock, no randomness. Running it twice
produces byte-identical output.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

PAPER = (246, 241, 227)
INK = (22, 35, 59)
RED = (179, 38, 30)
TEAL = (14, 110, 106)
GOLD = (201, 154, 43)
NAVY = (31, 58, 95)
SKY = (174, 214, 241)
PANEL = (255, 252, 244)
LINE = (22, 35, 59)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


# ---------------------------------------------------------------- data
# (headline <= 30 chars, field code, region)
STORIES = [
    ("China satellite missile test", "CON", "East Asia"),
    ("F-16 down near Hormuz; probe", "CON", "Middle East"),
    ("Saudi coalition hits Houthis", "CON", "Middle East"),
    ("Reko Diq mine attack kills 8", "CON", "South Asia"),
    ("600,000 Russian troops killed", "CON", "Europe"),
    ("Papua unrest toll reaches 62", "CON", "Southeast Asia"),
    ("UN: likely Israeli war crimes", "DIP", "Middle East"),
    ("Israel unity talks fail", "POL", "Middle East"),
    ("Barrow leads Gambia count, 49%", "POL", "Africa"),
    ("Ethiopia adopts new charter", "POL", "Africa"),
    ("Taiwan premier defies cabinet", "POL", "East Asia"),
    ("Democrats press Iran-war lever", "POL", "North America"),
    ("India court weighs poll chiefs", "POL", "South Asia"),
    ("Nvidia delays quarterly filing", "MKT", "North America"),
    ("Bitcoin slides below $42,000", "MKT", "Global"),
    ("US stocks go 23-hour trading", "MKT", "North America"),
    ("US payrolls fall 6,000 in Nov", "ECO", "North America"),
    ("Trump warns of 300% tariffs", "ECO", "North America"),
    ("Amazon closes $13B bond sale", "ECO", "North America"),
    ("Mercedes plans \u20ac7B German site", "ECO", "Europe"),
    ("Coupang pushes into Taiwan", "ECO", "East Asia"),
    ("Mehndi joins UNESCO heritage", "CUL", "South Asia"),
    ("TSMC breaks ground in Arizona", "TEC", "North America"),
    ("AI finds flaws in web crypto", "TEC", "Global"),
    ("Alibaba releases Qwen4 model", "TEC", "East Asia"),
    ("SK hynix unit drops $45B plant", "TEC", "North America"),
    ("Truck of Nvidia chips vanishes", "TEC", "North America"),
    ("Court revives OpenAI copyright", "TEC", "North America"),
    ("UK funds 11 quantum firms", "TEC", "Europe"),
    ("OneWeb launches 32 satellites", "SPA", "Europe"),
    ("SpaceX launches spy satellite", "SPA", "North America"),
    ("Puerto Rico test runs on ISS", "SPA", "Latin America"),
    ("Tianwen-2 samples an asteroid", "SPA", "East Asia"),
    ("Ship sails for Antarctica", "SCI", "Oceania"),
    ("Kilauea vents glow steady", "SCI", "North America"),
    ("Supernova brightens once more", "SCI", "Global"),
    ("China tunnel fire kills 26", "TRA", "East Asia"),
    ("Exercise reverses memory loss", "HEA", "Global"),
    ("Wolbachia cuts dengue by 76%", "HEA", "Southeast Asia"),
    ("NZ withholds clinic review", "HEA", "Oceania"),
    ("UN complaint over AI emissions", "CLI", "Europe"),
    ("Trump signs energy permits law", "ENG", "North America"),
    ("Java market collapse kills 3", "SOC", "Southeast Asia"),
    ("Man Utd end winless run, 3-1", "SPO", "Europe"),
    ("Chelsea hammer Liverpool 3-0", "SPO", "Europe"),
    ("Hadjar takes maiden F1 pole", "SPO", "Middle East"),
    ("Narang takes over IOA helm", "SPO", "South Asia"),
]

FIELDS = {
    "POL": ("Politics", (123, 45, 139)),
    "ECO": ("Economy", (31, 111, 59)),
    "MKT": ("Markets", (176, 125, 0)),
    "TEC": ("Technology", (11, 95, 165)),
    "SCI": ("Science", (106, 76, 147)),
    "HEA": ("Health", (192, 57, 43)),
    "CLI": ("Climate", (14, 124, 102)),
    "ENG": ("Energy", (211, 84, 0)),
    "SPO": ("Sports", (30, 132, 73)),
    "CUL": ("Culture", (142, 68, 173)),
    "CON": ("Conflict", (146, 43, 33)),
    "DIP": ("Diplomacy", (46, 134, 193)),
    "SPA": ("Space", (40, 55, 71)),
    "TRA": ("Transport", (125, 102, 8)),
    "SOC": ("Society", (93, 109, 126)),
}

REGIONS = [
    ("North America", 13), ("Europe", 7), ("East Asia", 6),
    ("Middle East", 5), ("South Asia", 4), ("Global", 4),
    ("Southeast Asia", 3), ("Africa", 2), ("Oceania", 2),
    ("Latin America", 1),
]

# 10 places for the map: (label, lon, lat, label dx, label dy)
PLACES = [
    ("Washington", -77.0, 38.9, -8, -16),
    ("London", -0.1, 51.5, 4, -14),
    ("Banjul", -16.6, 13.5, 4, 2),
    ("Abu Dhabi", 54.4, 24.5, -66, -14),
    ("Islamabad", 73.1, 33.7, -4, -16),
    ("New Delhi", 77.2, 28.6, 6, 8),
    ("Taipei", 121.6, 25.0, 4, 2),
    ("Beijing", 116.4, 39.9, -2, -16),
    ("Jakarta", 106.8, -6.2, 4, 2),
    ("Canberra", 149.1, -35.3, -58, 2),
]

# Rough continent outlines in (lon, lat), schematic equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-117, 33), (-125, 40), (-124, 48), (-140, 60), (-165, 60)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -54), (-73, -37), (-70, -20), (-77, -12)],
    [(-17, 15), (-10, 31), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -18), (32, -29),
     (20, -35), (12, -18), (9, 4), (-8, 5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (30, 60), (28, 71), (18, 70), (12, 66),
     (5, 60), (5, 58), (-5, 50), (-10, 44)],
    [(30, 71), (60, 73), (90, 76), (120, 77), (150, 72), (170, 67),
     (180, 66), (162, 60), (158, 52), (142, 50), (140, 40), (130, 35),
     (127, 38), (122, 31), (120, 22), (110, 20), (105, 9), (100, 8),
     (98, 16), (92, 21), (88, 22), (80, 15), (76, 8), (72, 20),
     (66, 25), (60, 25), (56, 26), (52, 28), (48, 30), (43, 29),
     (40, 32), (36, 36), (30, 36), (30, 42), (28, 45), (30, 50), (30, 60)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (137, -35), (140, -38), (147, -39), (150, -37), (153, -27),
     (153, -22), (146, -19), (142, -11), (136, -12), (132, -11),
     (126, -14), (122, -17), (118, -20)],
]

# UTC timeline markers: (hour, label)
TIMELINE = [
    (2.0, "02:00  US stocks go 23-hour"),
    (3.0, "03:00  Gambia count: Barrow 49%"),
    (15.9, "15:54  OneWeb launch, 32 sats"),
]
DAYPARTS = [
    (0, 6, "NIGHT", (38, 48, 84)),
    (6, 12, "MORNING", (232, 190, 90)),
    (12, 18, "AFTERNOON", (230, 145, 70)),
    (18, 24, "EVENING", (110, 90, 160)),
]


# ---------------------------------------------------------------- helpers
def text(d, xy, s, font, fill=INK, anchor="la"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


def center(d, cx, y, s, font, fill=INK):
    d.text((cx, y), s, font=font, fill=fill, anchor="ma")


def wrap(d, s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def panel(d, x, y, w, h, fill=PANEL, outline=INK, width=2):
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=fill,
                        outline=outline, width=width)


# ---------------------------------------------------------------- scenes
def scene_satellite(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 56))
    for sx, sy in [(8, 10), (30, 26), (70, 8), (88, 30), (50, 44), (20, 52)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill="white")
    d.arc([x + 6, y + 30, x + w - 6, y + h + 30], 200, 340, fill=GOLD, width=2)
    d.rectangle([x + w // 2 - 14, y + 34, x + w // 2 + 14, y + 52], fill=(200, 200, 210))
    d.rectangle([x + w // 2 - 34, y + 38, x + w // 2 - 15, y + 48], fill=(90, 130, 200))
    d.rectangle([x + w // 2 + 15, y + 38, x + w // 2 + 34, y + 48], fill=(90, 130, 200))
    d.ellipse([x + w - 26, y + 12, x + w - 14, y + 24], fill=(255, 120, 60))
    d.line([x + w - 20, y + 24, x + w // 2 + 14, y + 40], fill=(255, 120, 60), width=2)


def scene_marbles(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 235, 200))
    d.ellipse([x + 22, y + 18, x + 74, y + 34], fill=(120, 70, 40))
    d.rectangle([x + 22, y + 26, x + 74, y + 62], fill=(150, 90, 50))
    d.ellipse([x + 22, y + 54, x + 74, y + 70], fill=(90, 50, 30))
    for i, (mx, my, c) in enumerate([(30, 12, RED), (44, 6, TEAL),
                                    (58, 12, GOLD), (66, 4, (40, 60, 160))]):
        d.ellipse([x + mx, y + my, x + mx + 9, y + my + 9], fill=c,
                  outline=INK, width=1)
    d.ellipse([x + 14, y + 66, x + 22, y + 74], fill=RED)
    d.ellipse([x + 80, y + 68, x + 88, y + 76], fill=TEAL)


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 32, 48))
    cx, cy, r = x + w // 2, y + h // 2 - 4, 30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 147, 26),
              outline=(255, 210, 120), width=2)
    d.text((cx, cy - 1), "B", font=f(30, bold=True), fill="white", anchor="mm")
    pts = [(x + 6, y + h - 14), (x + 26, y + h - 30), (x + 46, y + h - 22),
           (x + 66, y + h - 40), (x + 88, y + h - 26)]
    d.line(pts, fill=(255, 90, 70), width=3, joint="curve")
    d.polygon([(x + 88, y + h - 26), (x + 80, y + h - 26), (x + 88, y + h - 16)],
              fill=(255, 90, 70))


def scene_jet(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(40, 110, 160))
    d.polygon([(x + 14, y + 34), (x + 78, y + 26), (x + 88, y + 32),
               (x + 60, y + 40), (x + 30, y + 44)], fill=(70, 80, 95))
    d.polygon([(x + 52, y + 26), (x + 62, y + 12), (x + 66, y + 28)],
              fill=(70, 80, 95))
    d.polygon([(x + 30, y + 40), (x + 38, y + 52), (x + 44, y + 40)],
              fill=(70, 80, 95))
    for i in range(3):
        d.ellipse([x + 16 + i * 6, y + 62 + i * 3, x + 22 + i * 6, y + 68 + i * 3],
                  fill="white")


def scene_fire(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 36, 34))
    d.pieslice([x + 8, y + 8, x + w - 8, y + h + 30], 180, 360, fill=(20, 18, 18))
    for fx, fy, fr, c in [(30, 52, 16, (255, 120, 30)), (48, 58, 20, (255, 80, 20)),
                          (66, 52, 14, (255, 180, 40)), (40, 66, 10, (255, 220, 90))]:
        d.ellipse([x + fx - fr, y + fy - fr, x + fx + fr, y + fy + fr], fill=c)
    d.polygon([(x + 30, y + 30), (x + 40, y + 52), (x + 50, y + 30)], fill=(255, 140, 40))
    d.polygon([(x + 56, y + 34), (x + 64, y + 52), (x + 72, y + 34)], fill=(255, 200, 80))


def scene_rocket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 32, 64))
    for sx, sy in [(10, 8), (26, 20), (80, 10), (70, 28), (44, 6)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill="white")
    cx = x + w // 2
    d.polygon([(cx, y + 8), (cx - 9, y + 30), (cx + 9, y + 30)], fill=RED)
    d.rectangle([cx - 9, y + 28, cx + 9, y + 56], fill=(230, 230, 235))
    d.polygon([(cx - 9, y + 48), (cx - 18, y + 60), (cx - 9, y + 56)], fill=RED)
    d.polygon([(cx + 9, y + 48), (cx + 18, y + 60), (cx + 9, y + 56)], fill=RED)
    d.polygon([(cx - 6, y + 56), (cx, y + 74), (cx + 6, y + 56)], fill=(255, 170, 40))
    for i in range(4):
        d.ellipse([x + 10 + i * 20, y + h - 10, x + 16 + i * 20, y + h - 4],
                  fill=(160, 200, 240))


def scene_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 225, 245))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(50, 130, 190))
    d.polygon([(x + 12, y + 46), (x + 84, y + 46), (x + 76, y + 62),
               (x + 20, y + 62)], fill=RED)
    d.rectangle([x + 38, y + 30, x + 58, y + 46], fill="white")
    d.line([x + 48, y + 14, x + 48, y + 30], fill=INK, width=2)
    d.polygon([(x + 48, y + 14), (x + 62, y + 20), (x + 48, y + 24)], fill=GOLD)
    d.polygon([(x + 6, y + 62), (x + 16, y + 50), (x + 26, y + 62)], fill="white")
    d.polygon([(x + 72, y + 62), (x + 82, y + 52), (x + 90, y + 62)], fill="white")


def scene_volcano(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 225, 190))
    d.polygon([(x + 8, y + h - 8), (x + 48, y + 12), (x + 88, y + h - 8)],
              fill=(90, 60, 50))
    d.polygon([(x + 40, y + 24), (x + 48, y + 12), (x + 56, y + 24),
               (x + 52, y + 32), (x + 44, y + 32)], fill=(255, 90, 30))
    d.ellipse([x + 42, y + 32, x + 46, y + 52], fill=(255, 140, 50))
    d.ellipse([x + 20, y + 8, x + 34, y + 18], fill=(200, 200, 200))
    d.ellipse([x + 58, y + 4, x + 76, y + 16], fill=(200, 200, 200))


def scene_supernova(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 14, 34))
    cx, cy = x + w // 2, y + h // 2
    for ang in range(0, 360, 30):
        import math
        r1, r2 = 10, 34
        a = math.radians(ang)
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + r2 * math.cos(a), cy + r2 * math.sin(a)],
               fill=(255, 220, 130), width=2)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill="white")
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 220, 130))
    for sx, sy in [(10, 12), (80, 16), (18, 64), (84, 66)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill="white")


def scene_f1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 34, 44))
    d.line([(x + 4, y + 18), (x + 30, y + 18)], fill="white", width=2)
    d.line([(x + 4, y + 26), (x + 22, y + 26)], fill="white", width=2)
    d.polygon([(x + 18, y + 44), (x + 78, y + 40), (x + 86, y + 50),
               (x + 20, y + 54)], fill=RED)
    d.polygon([(x + 52, y + 30), (x + 62, y + 30), (x + 66, y + 42),
               (x + 54, y + 42)], fill=RED)
    d.rectangle([x + 12, y + 40, x + 20, y + 52], fill=INK)
    for wx in (28, 68):
        d.ellipse([x + wx, y + 48, x + wx + 14, y + 62], fill=(20, 20, 20),
                  outline=(180, 180, 180), width=2)
    d.text((x + 76, y + 6), "1", font=f(16, bold=True), fill=GOLD)


def scene_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 139, 87))
    d.line([(x, y + h - 22), (x + w, y + h - 22)], fill="white", width=2)
    d.rectangle([x + 8, y + 16, x + 26, y + 34], outline="white", width=2)
    cx, cy = x + 58, y + 52
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill="white", outline=INK)
    d.polygon([(cx, cy - 6), (cx + 6, cy - 2), (cx + 4, cy + 5),
               (cx - 4, cy + 5), (cx - 6, cy - 2)], fill=INK)
    d.text((x + 34, y + 60), "3-1", font=f(13, bold=True), fill="white")


def scene_mehndi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 235, 210))
    d.rounded_rectangle([x + 30, y + 26, x + 66, y + 70], radius=10,
                        fill=(222, 170, 120), outline=(150, 90, 50), width=1)
    for fx in (34, 42, 50, 58):
        d.rounded_rectangle([x + fx, y + 10, x + fx + 6, y + 30], radius=3,
                            fill=(222, 170, 120), outline=(150, 90, 50), width=1)
    d.ellipse([x + 42, y + 40, x + 54, y + 52], outline=(120, 40, 20), width=2)
    d.arc([x + 36, y + 54, x + 60, y + 68], 0, 180, fill=(120, 40, 20), width=2)
    for dx, dy in [(34, 34), (58, 34), (48, 60)]:
        d.ellipse([x + dx, y + dy, x + dx + 3, y + dy + 3], fill=(120, 40, 20))


def scene_truck(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 232, 240))
    d.rectangle([x + 8, y + 30, x + 62, y + 56], fill=(200, 210, 220),
                outline=INK, width=2)
    d.rectangle([x + 62, y + 38, x + 80, y + 56], fill=TEAL, outline=INK, width=2)
    d.rectangle([x + 24, y + 38, x + 46, y + 52], fill=(30, 40, 60))
    for i in range(3):
        for j in range(2):
            d.rectangle([x + 26 + i * 6, y + 40 + j * 6, x + 30 + i * 6,
                         y + 44 + j * 6], fill=GOLD)
    for wx in (20, 66):
        d.ellipse([x + wx, y + 54, x + wx + 12, y + 66], fill=(20, 20, 20),
                  outline=(180, 180, 180), width=2)
    d.text((x + 78, y + 8), "?", font=f(18, bold=True), fill=RED)


SCENES = [
    (scene_jet, "F-16 down off Oman"),
    (scene_fire, "Tunnel fire kills 26"),
    (scene_rocket, "OneWeb: 32 sats up"),
    (scene_ship, "Ship sails for Antarctica"),
    (scene_volcano, "Kilauea vents glow"),
    (scene_supernova, "Supernova brightens"),
    (scene_f1, "Hadjar's maiden F1 pole"),
    (scene_football, "Man Utd win 3-1"),
    (scene_mehndi, "Mehndi joins UNESCO"),
    (scene_truck, "Nvidia chips vanish"),
]

HEROES = [
    (scene_satellite, "CONFLICT", "China tests a satellite\nmissile intercept"),
    (scene_marbles, "POLITICS", "Gambia votes by marble\nas Barrow leads count"),
    (scene_bitcoin, "MARKETS", "Bitcoin slides below\n$42,000 in sell-off"),
]


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # header
    d.rectangle([0, 0, W, 84], fill=NAVY)
    center(d, W // 2, 6, "THE WORLD IN ONE DAY", f(38, bold=True), "white")
    center(d, W // 2, 52, "SUNDAY  6  DECEMBER  2026", f(19, bold=True), (255, 200, 90))
    d.line([8, 84, W - 8, 84], fill=RED, width=3)

    # hero panels
    hy, hh, hw = 92, 168, 328
    for i, (fn, kicker, head) in enumerate(HEROES):
        x = 8 + i * (hw + 8)
        panel(d, x, hy, hw, hh, fill=PANEL)
        d.rectangle([x + 2, hy + 2, x + hw - 2, hy + 104], fill=(20, 30, 55))
        fn(d, x + 2, hy + 2, hw - 4, 102)
        d.rectangle([x + 2, hy + 104, x + hw - 2, hy + 104], fill=RED)
        d.rectangle([x + 10, hy + 112, x + 96, hy + 130], fill=RED)
        d.text((x + 14, hy + 114), kicker, font=f(11, bold=True), fill="white")
        yy = hy + 134
        for ln in head.split("\n"):
            d.text((x + 10, yy), ln, font=f(15, bold=True), fill=INK)
            yy += 17

    # scene strip
    sy, sh = 268, 116
    tw = 95
    gap = 6
    total = 10 * tw + 9 * gap
    sx0 = (W - total) // 2
    center(d, W // 2, sy - 2, "", f(10))
    for i, (fn, cap) in enumerate(SCENES):
        x = sx0 + i * (tw + gap)
        panel(d, x, sy, tw, sh, fill=PANEL)
        fn(d, x + 2, sy + 2, tw - 4, 76)
        lines = wrap(d, cap, f(9), tw - 8)
        yy = sy + 82
        for ln in lines[:2]:
            center(d, x + tw // 2, yy, ln, f(9, bold=True))
            yy += 11

    # story grid
    gy = 392
    d.text((8, gy), "ALL 47 STORIES", font=f(16, bold=True), fill=INK)
    d.text((W - 8, gy), "FIELD KEY:  POL Politics   ECO Economy   MKT Markets   "
           "TEC Technology   SCI Science   HEA Health",
           font=f(10), fill=(90, 90, 90), anchor="ra")
    d.line([8, gy + 22, W - 8, gy + 22], fill=INK, width=2)
    colw = 328
    rowh = 25
    top = gy + 30
    for idx, (head, code, region) in enumerate(STORIES):
        col = idx // 16
        row = idx % 16
        x = 8 + col * (colw + 8)
        y = top + row * rowh
        if row % 2 == 0:
            d.rectangle([x, y, x + colw, y + rowh - 2], fill=(238, 232, 214))
        name, color = FIELDS[code]
        d.text((x + 2, y + 4), "%02d" % (idx + 1), font=f(12, bold=True),
               fill=color)
        font = f(13, bold=True)
        if d.textlength(head, font=font) > 252:
            font = f(12, bold=True)
        d.text((x + 30, y + 4), head, font=font, fill=INK)
        pw = 34
        d.rounded_rectangle([x + colw - pw, y + 3, x + colw - 2, y + 21],
                            radius=4, fill=color)
        center(d, x + colw - pw // 2 - 1, y + 5, code, f(10, bold=True), "white")
    grid_bottom = top + 16 * rowh

    # legend line: remaining fields + region tally
    ly = grid_bottom + 2
    d.text((8, ly), "CLI Climate   ENG Energy   SPO Sports   CUL Culture   "
           "CON Conflict   DIP Diplomacy   SPA Space   TRA Transport   "
           "SOC Society", font=f(10), fill=(90, 90, 90))
    d.line([8, ly + 16, W - 8, ly + 16], fill=INK, width=1)

    # bottom band: map + timeline
    by = ly + 22
    bh = 984 - by
    panel(d, 8, by, 592, bh, fill=PANEL)
    d.text((20, by + 6), "WHERE IT HAPPENED  \u2014  10 PLACES",
           font=f(13, bold=True), fill=INK)
    mx0, my0, mw, mh = 20, by + 26, 568, bh - 34
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=(198, 224, 240),
                outline=INK, width=1)

    def proj(lon, lat):
        px = mx0 + (lon + 180.0) / 360.0 * mw
        py = my0 + (85.0 - lat) / 145.0 * mh
        return (px, py)

    for poly in CONTINENTS:
        d.polygon([proj(lo, la) for lo, la in poly], fill=(226, 214, 178),
                  outline=(120, 110, 90))
    for i, (label, lon, lat, dx, dy) in enumerate(PLACES):
        px, py = proj(lon, lat)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED, outline="white",
                  width=2)
        d.text((px - 3, py - 3), str(i + 1), font=f(8, bold=True), fill="white",
               anchor="mm")
        d.text((px + dx, py + dy), label, font=f(10, bold=True), fill=INK)

    tx0 = 608
    panel(d, tx0, by, W - 8 - tx0, bh, fill=PANEL)
    d.text((tx0 + 12, by + 6), "THE DAY IN UTC", font=f(13, bold=True), fill=INK)
    tlx, tly, tlw = tx0 + 12, by + 30, W - 8 - tx0 - 24
    tlh = 24
    for h0, h1, label, color in DAYPARTS:
        x0 = tlx + h0 / 24.0 * tlw
        x1 = tlx + h1 / 24.0 * tlw
        d.rectangle([x0, tly, x1, tly + tlh], fill=color)
        center(d, (x0 + x1) / 2, tly + 5, label, f(10, bold=True), "white")
    for h in range(0, 25, 6):
        x = tlx + h / 24.0 * tlw
        d.line([x, tly + tlh, x, tly + tlh + 4], fill=INK, width=1)
        center(d, x, tly + tlh + 5, "%02d:00" % h, f(9))
    for hour, label in TIMELINE:
        x = tlx + hour / 24.0 * tlw
        d.line([x, tly + tlh, x, tly + tlh + 10], fill=RED, width=2)
        d.ellipse([x - 3, tly + tlh + 10, x + 3, tly + tlh + 16], fill=RED)
    ly2 = tly + tlh + 22
    for hour, label in TIMELINE:
        d.rectangle([tx0 + 12, ly2 + 3, tx0 + 20, ly2 + 11], fill=RED)
        d.text((tx0 + 24, ly2), label, font=f(10, bold=True), fill=INK)
        ly2 += 15
    d.text((tx0 + 12, ly2 + 2),
           "All events first reported 6 Dec 2026.",
           font=f(9), fill=(90, 90, 90))

    # footer
    fy = 990
    d.line([8, fy, W - 8, fy], fill=RED, width=2)
    center(d, W // 2, fy + 4,
           "47 STORIES  \u00b7  10 REGIONS  \u00b7  15 FIELDS  \u00b7  13 SCENES",
           f(14, bold=True), INK)
    tally = "  \u00b7  ".join("%s %d" % (r, n) for r, n in REGIONS)
    center(d, W // 2, fy + 20, tally, f(9), (90, 90, 90))

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    img.save(path, format="PNG")
    return path


def self_check():
    assert len(STORIES) == 47, len(STORIES)
    assert len({c for _, c, _ in STORIES}) == 15
    assert len({r for _, _, r in STORIES}) == 10
    assert all(len(h) <= 30 for h, _, _ in STORIES), \
        [h for h, _, _ in STORIES if len(h) > 30]
    assert len(SCENES) == 10 and len(HEROES) == 3
    assert len(PLACES) == 10 and len(REGIONS) == 10
    assert sum(n for _, n in REGIONS) == 47


if __name__ == "__main__":
    self_check()
    print("self-check OK: 47 stories, 15 fields, 10 regions, 13 scenes")
    print("wrote", build())
