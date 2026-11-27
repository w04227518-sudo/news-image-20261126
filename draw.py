#!/usr/bin/env python3
"""news-image-20261126 v3 — draws the 1024x1024 front page for Thursday 26 November 2026.

Everything is drawn in code with PIL (standard library + Pillow). No network,
no external images, no randomness: two runs write byte-identical entry.png.
All 46 stories come from verification.md; nothing was added, dropped or moved
in date. Two stories (Jolie/Pitt, Andy Taylor) moved from the small-card grid
into the ALSO list; the data-visual card uses the verified UK migration story
(77,000, lowest since 1997) — the Bank of Korea rate story is NOT in the
verified 46, so it is not used.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- palette ----
CREAM = (247, 241, 222)
PAPER = (252, 248, 236)
INK = (26, 26, 26)
RED = (179, 49, 42)
DARKRED = (138, 30, 30)
NAVY = (30, 58, 95)
BLACK = (16, 16, 16)
GRAY = (90, 90, 86)
LIGHTGRAY = (200, 196, 182)
TAN = (201, 185, 138)
GREEN = (46, 125, 50)
BLUE = (21, 101, 192)
AMBER = (178, 106, 0)
WHITE = (255, 255, 255)

REGION_COLORS = [
    ("N AMERICA 9", (31, 111, 107)),
    ("EUROPE 9", (46, 90, 136)),
    ("MID EAST 6", (138, 125, 31)),
    ("ASIA-PAC 5", (78, 122, 58)),
    ("AFRICA 4", (106, 74, 138)),
    ("LATIN AM 1", (138, 90, 46)),
    ("BUSINESS 5", (138, 46, 46)),
    ("TECH 2", (62, 124, 166)),
    ("SPORT 5", (192, 90, 30)),
]

STATUS_COLORS = {
    "OFFICIAL": (46, 125, 50),
    "CONFIRMED": (21, 101, 192),
    "REPORTED": (178, 106, 0),
    "CLAIM": (179, 49, 42),
}

# ---- fonts ----
FD = "/usr/share/fonts/truetype/dejavu"
FL = "/usr/share/fonts/truetype/liberation"


def font(path, size):
    return ImageFont.truetype(path, size)


SERIF_B = lambda s: font(f"{FL}/LiberationSerif-Bold.ttf", s)
SERIF = lambda s: font(f"{FL}/LiberationSerif-Regular.ttf", s)
SERIF_I = lambda s: font(f"{FL}/LiberationSerif-Italic.ttf", s)
SANS_B = lambda s: font(f"{FL}/LiberationSans-Bold.ttf", s)
SANS = lambda s: font(f"{FL}/LiberationSans-Regular.ttf", s)
SANS_I = lambda s: font(f"{FL}/LiberationSans-Italic.ttf", s)


def text_w(draw, x, y, s, f, fill, anchor="la"):
    draw.text((x, y), s, font=f, fill=fill, anchor=anchor)


def text_wrapped(draw, x, y, s, f, fill, max_w, leading=None):
    """Draw s wrapped to max_w, left aligned. Returns lines used."""
    if leading is None:
        leading = int(f.size * 1.15)
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    for i, ln in enumerate(lines):
        draw.text((x, y + i * leading), ln, font=f, fill=fill)
    return len(lines)


def wrap_lines(draw, s, f, max_w):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def center_text(draw, cx, y, s, f, fill):
    draw.text((cx, y), s, font=f, fill=fill, anchor="ma")


def pill(draw, x, y, s, f, bg, fg=WHITE, pad_x=5, pad_y=2):
    w = int(draw.textlength(s, font=f)) + pad_x * 2
    h = int(f.size) + pad_y * 2
    x, y = int(x), int(y)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    draw.text((x + pad_x, y + pad_y), s, font=f, fill=fg)
    return w


def num_badge(draw, cx, cy, n, r=11):
    cx, cy = int(cx), int(cy)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    draw.text((cx, cy), str(n), font=SANS_B(11), fill=WHITE, anchor="mm")


# ---- world map (dotted, stylised; spans are (row, [(col0, col1), ...])) ----
# grid: 64 cols x 32 rows, lon -180..180, lat 75..-55
LAND = [
    (0, [(11, 18), (39, 63)]),
    (1, [(2, 7), (10, 20), (22, 28), (35, 37), (38, 63)]),
    (2, [(2, 7), (10, 21), (22, 28), (33, 63)]),
    (3, [(3, 7), (10, 22), (28, 29), (33, 63)]),
    (4, [(4, 7), (10, 21), (31, 32), (34, 35), (37, 63)]),
    (5, [(10, 22), (30, 56)]),
    (6, [(10, 20), (30, 57)]),
    (7, [(10, 20), (30, 57)]),
    (8, [(10, 20), (32, 57)]),
    (9, [(10, 19), (31, 43), (45, 56)]),
    (10, [(11, 18), (31, 43), (44, 54)]),
    (11, [(13, 18), (31, 42), (44, 54)]),
    (12, [(13, 17), (31, 42), (44, 51)]),
    (13, [(13, 17), (30, 42), (45, 51)]),
    (14, [(16, 18), (29, 41), (46, 46), (49, 51)]),
    (15, [(16, 18), (29, 34), (38, 41), (49, 51)]),
    (16, [(19, 23), (30, 31), (33, 35), (38, 40), (49, 50)]),
    (17, [(18, 23), (31, 40), (49, 53)]),
    (18, [(18, 23), (31, 40), (49, 54)]),
    (19, [(18, 23), (33, 40), (50, 55)]),
    (20, [(18, 24), (34, 39), (51, 55)]),
    (21, [(18, 25), (34, 39), (52, 57)]),
    (22, [(19, 25), (34, 39), (52, 57)]),
    (23, [(19, 25), (34, 38), (52, 57)]),
    (24, [(20, 25), (34, 38), (52, 57)]),
    (25, [(20, 23), (35, 38), (52, 57)]),
    (26, [(19, 23), (52, 57)]),
    (27, [(19, 22), (53, 57), (62, 63)]),
    (28, [(19, 21), (62, 63)]),
    (29, [(19, 21)]),
    (30, [(19, 20)]),
    (31, [(19, 20)]),
]


def draw_map(draw, ox, oy, mw, mh):
    """Dotted world map inside (ox, oy, mw, mh). Drawn on a 2x grid so the
    dots read as land, not stripes. Returns a lon/lat -> xy mapper."""
    land = set()
    for row, spans in LAND:
        for c0, c1 in spans:
            for c in range(c0, c1 + 1):
                land.add((row, c))
    cw, ch = mw / 128.0, mh / 64.0
    for r2 in range(64):
        for c2 in range(128):
            if (r2 // 2, c2 // 2) in land:
                x = ox + c2 * cw + cw / 2
                y = oy + r2 * ch + ch / 2
                draw.ellipse([int(x - 1.9), int(y - 1.1), int(x + 1.9), int(y + 1.1)],
                             fill=TAN)

    def lonlat(lon, lat):
        return (ox + (lon + 180.0) / 360.0 * mw,
                oy + (75.0 - lat) / 130.0 * mh)

    return lonlat


# ---- data ----
NUMBERS = [
    ("77,000", "UK net migration,\nlowest since 1997"),
    ("$49bn", "EU loan for Ukraine\nweighed"),
    ("4.3%", "Q3 GDP revised\nup from 3.4%"),
    ("10", "killed in\nGaza strikes"),
    ("3.5bn", "passwords exposed\nin leak"),
    ("1,700", "Indians deported\nby US in 2026"),
    ("12,000", "DR Congo\nEbola cases"),
    ("39-35", "Bears beat Lions\non Thanksgiving"),
]

TIMELINE = [
    ("01:19", "Kim urges wider use"),
    ("08:13", "Gaza strikes, 8 dead"),
    ("12:58", "EU summit split"),
    ("13:25", "UK migration 77,000"),
    ("16:15", "Nvidia halts shipments"),
    ("21:20", "Trump: GDP 'fake'"),
]

BIG = [
    {
        "n": 1, "region": "WASHINGTON · N. AMERICA", "status": "CONFIRMED",
        "strip": "4.3% · GDP REVISED UP",
        "head": "Trump calls GDP figures 'fake', demands probe",
        "sum": "Trump demands an immediate probe of his own Commerce Department after Q3 growth was revised up to 4.3% from 3.4%.",
        "why": "A president vs his own data.",
        "src": "Sources: Reuters · dpa",
    },
    {
        "n": 2, "region": "GAZA · MID EAST", "status": "REPORTED",
        "strip": "10 KILLED IN GAZA · 2 DEAD IN KUWAIT",
        "head": "Israeli strikes kill 10 in Gaza; drones kill 2 in Kuwait",
        "sum": "Overnight strikes kill 10 in Gaza. Iranian drones shot down over Kuwait kill two Italians.",
        "why": "Two fronts, one day.",
        "src": "Sources: AP · The Week",
    },
    {
        "n": 3, "region": "NEW YORK · N. AMERICA · WEATHER", "status": "CONFIRMED",
        "strip": "GUSTS 65 MPH · THANKSGIVING STORM",
        "head": "Nor'easter batters the East Coast on Thanksgiving",
        "sum": "A Thanksgiving storm brings gusts to 65 mph, coastal flooding and travel chaos; a FedEx jet overshoots in Miami.",
        "why": "A 65 mph Thanksgiving storm.",
        "src": "Sources: Al Jazeera · weather.com · NWS",
    },
]

# small cards 4-13; card 7 is the data visual (UK migration, verified)
CARDS = [
    {"n": 4, "region": "BRUSSELS · EUROPE", "status": "REPORTED",
     "head": "EU leaders split over $49bn Ukraine loan",
     "sum": "Leaders divided over budget spending as they weigh a $49bn loan to Ukraine. AP",
     "scene": "eu"},
    {"n": 5, "region": "PYONGYANG · EAST ASIA", "status": "CLAIM",
     "head": "Kim urges wider tactical nuclear use",
     "sum": "Kim toured a facility and urged wider deployment of tactical nuclear weapons, KCNA says.",
     "scene": "missile"},
    {"n": 6, "region": "SE ASIA · TECH", "status": "CONFIRMED",
     "head": "Nvidia halts chip shipments to SE Asia",
     "sum": "Nvidia told partners to pause shipments to four SE Asian nations. Reuters",
     "scene": "chip"},
    {"n": 7, "region": "LONDON · EUROPE", "status": "OFFICIAL",
     "head": "UK net migration falls to 77,000",
     "sum": "Official data showed on Thursday; the lowest annual total since 1997. Reuters",
     "scene": "data"},
    {"n": 8, "region": "DETROIT · SPORT", "status": "REPORTED",
     "head": "Bears stun Lions 39-35 on Thanksgiving",
     "sum": "Chicago win the Thanksgiving game 39-35 in Detroit. Sportradar",
     "scene": "football"},
    {"n": 9, "region": "PARIS · EUROPE", "status": "REPORTED",
     "head": "Depardieu to stand trial for 2018 rape",
     "sum": "A Paris appeals court ruled on Thursday that the actor will stand trial. SCMP",
     "scene": "court"},
    {"n": 10, "region": "BOURNEMOUTH · SPORT", "status": "REPORTED",
     "head": "Bournemouth stay perfect in Europa",
     "sum": "Bournemouth complete another comeback on Europa League matchday 5. Reuters",
     "scene": "soccer"},
    {"n": 11, "region": "PIRAEUS · SPORT", "status": "REPORTED",
     "head": "Milan rally from 2-0 down at Olympiacos",
     "sum": "Milan complete a comeback in Piraeus on Europa League matchday 5. Reuters",
     "scene": "stadium"},
    {"n": 12, "region": "CAIRO · AFRICA", "status": "REPORTED",
     "head": "Egypt detains driver over Cairo fire",
     "sum": "Authorities detained the driver after a tanker fire killed at least 30. AP",
     "scene": "tanker"},
    {"n": 13, "region": "MONGOLIA · ASIA-PAC", "status": "REPORTED",
     "head": "China-Mongolia-Russia rail restarts",
     "sum": "The cross-border rail link restarts after years idle. SCMP",
     "scene": "rail"},
]

# ALSO briefs 14-46, three columns; badge: C confirmed, R reported, O official, CL claim
ALSO = [
    (14, "Jolie and Pitt settle winery fight", "R"),
    (15, "Andy Taylor, Duran Duran guitarist, dies at 65", "R"),
    (16, "FedEx plane overshoots Miami runway", "R"),
    (17, "US Army detonates 5 tons of explosives in Iowa", "R"),
    (18, "Second judge blocks birthright citizenship order", "R"),
    (19, "Trump and NATO chief urge Russia to avoid widening war", "O"),
    (20, "US deports 1,700 Indians this year", "R"),
    (21, "Philadelphia Thanksgiving parade cancelled", "R"),
    (22, "Zelenskyy warns of imminent major attack on power grid", "C"),
    (23, "Russia and Ukraine trade overnight strikes", "R"),
    (24, "Burnham: UK migration now under control", "O"),
    (25, "German woman wins $600,000 from Catholic Church", "R"),
    (26, "Pair stole from home of British royals", "R"),
    (27, "Houthis say they hit two Saudi ports", "CL"),
    (28, "Saudi strike kills Nepalese refinery worker", "R"),
    (29, "Tanker hit by projectile near Dubai", "O"),
    (30, "FlyDubai resumes Israel-Dubai ticket sales", "O"),
    (31, "Gaza journalist wins Rory Peck Prize", "R"),
    (32, "Japan protests new US tariff rate", "R"),
    (33, "Singapore rebuts US tariffs logic", "R"),
    (34, "US finds no evidence China told Alice Huang to spy", "R"),
    (35, "DR Congo Ebola cases top 12,000", "O"),
    (36, "DR Congo clashes force civilian flight", "R"),
    (37, "Sudan army downs drone in South Kordofan", "CL"),
    (38, "Mexico probes H5N1 exposure at zoo", "R"),
    (39, "Altria eyes Imperial Brands takeover", "R"),
    (40, "Enbridge in talks over C$1.5bn pipeline stake", "R"),
    (41, "Babcock signs record $11.4bn submarine deal", "R"),
    (42, "Bank of England proposes bank capital cut", "R"),
    (43, "UniCredit seeks Commerzbank chair role", "R"),
    (44, "3.5bn passwords exposed in massive leak", "R"),
    (45, "Rams beat Packers 26-13 in Thanksgiving Eve game", "R"),
    (46, "Brighton hit four in Conference League", "R"),
]

BADGE_FILL = {"C": (46, 125, 50), "R": (178, 138, 0), "O": (21, 101, 192), "CL": (179, 49, 42)}

# map pins 1-13 (lon, lat) and blue dots for ALSO briefs
PINS = [
    (1, -77.0, 38.9), (2, 34.5, 31.5), (3, -70.0, 43.0), (4, 4.4, 50.8),
    (5, 125.8, 39.0), (6, 103.8, 1.35), (7, -0.1, 51.5), (8, -87.6, 41.9),
    (9, 2.35, 48.9), (10, -1.9, 50.7), (11, 23.7, 37.9), (12, 31.2, 30.0),
    (13, 106.9, 47.9),
]
DOTS = [
    (-80.2, 25.8), (-93.6, 41.9), (77.2, 28.6), (30.5, 50.4), (37.6, 55.7),
    (12.5, 41.9), (44.2, 15.4), (46.7, 24.7), (139.7, 35.7), (15.3, -4.3),
    (32.5, 15.6), (-101.7, 21.1), (116.4, 39.9), (21.0, 52.2),
    (106.8, -6.2), (100.5, 13.7),
]


# ---- big scenes (panels ~330 x 140) ----
def scene_gdp(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # faint stars
    for sx, sy in [(28, 18), (70, 10), (120, 22), (180, 12), (240, 20), (300, 14)]:
        draw.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill=(120, 140, 170))
    base = y + h - 26
    # bars: 3.4% grey, 4.3% gold
    draw.rectangle([x + 22, base - 52, x + 62, base], fill=(150, 155, 165))
    draw.rectangle([x + 74, base - 68, x + 114, base], fill=(232, 176, 44))
    draw.text((x + 26, base - 68), "3.4%", font=SANS_B(11), fill=WHITE)
    draw.text((x + 78, base - 84), "4.3%", font=SANS_B(11), fill=(232, 176, 44))
    draw.line([x + 14, base, x + 126, base], fill=WHITE, width=2)
    draw.text((x + 140, y + 18), "FAKE?", font=SERIF_B(46), fill=WHITE)
    draw.text((x + 142, y + 68), "TRUMP DEMANDS", font=SANS_B(17), fill=(232, 176, 44))
    draw.text((x + 142, y + 92), "AN IMMEDIATE PROBE", font=SANS_B(13), fill=WHITE)
    # (no stamp: keeps the FAKE? text clean)


def scene_gaza(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(32, 34, 46))
    # moon
    draw.ellipse([x + w - 52, y + 10, x + w - 26, y + 36], fill=(235, 225, 190))
    # skyline
    import random
    rnd = random.Random(26)
    bx = x + 8
    while bx < x + w - 30:
        bw = rnd.randint(26, 44)
        bh = rnd.randint(38, 82)
        draw.rectangle([bx, y + h - 26 - bh, bx + bw, y + h - 26], fill=(12, 12, 18))
        for wy in range(y + h - 22 - bh, y + h - 30, 12):
            for wx in range(bx + 5, bx + bw - 6, 11):
                if rnd.random() < 0.55:
                    draw.rectangle([wx, wy, wx + 4, wy + 5], fill=(240, 200, 90))
        bx += bw + 6
    # smoke plume over the middle building
    for i, (sx, sy, sr) in enumerate([(150, 46, 12), (162, 34, 16), (176, 22, 19), (192, 12, 15)]):
        draw.ellipse([x + sx - sr, y + sy - sr, x + sx + sr, y + sy + sr],
                     fill=(120, 118, 112))
    # drone silhouette
    dx, dy = x + 250, y + 22
    draw.line([dx - 16, dy, dx + 16, dy], fill=(10, 10, 12), width=3)
    draw.line([dx, dy - 6, dx, dy + 6], fill=(10, 10, 12), width=3)
    draw.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(10, 10, 12))
    draw.rectangle([x, y + h - 26, x + w, y + h], fill=(12, 12, 18))


def scene_storm(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(31, 58, 95))
    # clouds
    for cx, cy, cw in [(40, 16, 90), (150, 8, 110), (260, 18, 90)]:
        draw.ellipse([x + cx, y + cy, x + cx + cw, y + cy + 26], fill=(90, 110, 140))
        draw.ellipse([x + cx + 20, y + cy - 8, x + cx + cw - 16, y + cy + 18], fill=(110, 130, 160))
    # lightning
    draw.polygon([(x + 250, y + 8), (x + 262, y + 8), (x + 252, y + 34), (x + 264, y + 34),
                  (x + 244, y + 62), (x + 252, y + 36), (x + 242, y + 36)], fill=(250, 220, 90))
    # rain streaks
    for i in range(26):
        rx = x + 12 + i * 12
        ry = y + 52 + (i % 4) * 8
        draw.line([rx, ry, rx - 6, ry + 16], fill=(170, 200, 230), width=2)
    # ground
    draw.rectangle([x, y + h - 30, x + w, y + h], fill=(24, 46, 70))
    # leaning tree
    draw.polygon([(x + 52, y + h - 30), (x + 60, y + h - 30), (x + 74, y + h - 78),
                  (x + 68, y + h - 78)], fill=(90, 60, 30))
    draw.ellipse([x + 56, y + h - 104, x + 104, y + h - 66], fill=(46, 110, 60))
    # house
    draw.rectangle([x + 220, y + h - 62, x + 288, y + h - 30], fill=(200, 190, 160))
    draw.polygon([(x + 214, y + h - 62), (x + 254, y + h - 84), (x + 294, y + h - 62)],
                 fill=(140, 40, 35))
    draw.rectangle([x + 246, y + h - 48, x + 262, y + h - 30], fill=(60, 40, 25))
    draw.rectangle([x + 228, y + h - 56, x + 240, y + h - 44], fill=(250, 220, 110))
    draw.rectangle([x + 268, y + h - 56, x + 280, y + h - 44], fill=(250, 220, 110))


BIG_SCENES = {1: scene_gdp, 2: scene_gaza, 3: scene_storm}


# ---- small scenes (panels ~197 x 52) ----
def sc_eu(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(46, 90, 136))
    cx, cy = x + 34, y + h // 2
    import math
    for i in range(9):
        a = 2 * math.pi * i / 9 - math.pi / 2
        sx, sy = cx + 15 * math.cos(a), cy + 15 * math.sin(a)
        draw.ellipse([sx - 2.5, sy - 2.5, sx + 2.5, sy + 2.5], fill=(250, 210, 60))
    draw.text((x + 62, y + 12), "€49bn", font=SERIF_B(24), fill=WHITE)
    draw.text((x + 62, y + 36), "UKRAINE LOAN", font=SANS_B(9), fill=(200, 215, 235))


def sc_missile(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(58, 46, 46))
    # launcher base
    draw.rectangle([x + 14, y + h - 12, x + 150, y + h - 6], fill=(30, 28, 28))
    # missile body, diagonal
    draw.polygon([(x + 30, y + 40), (x + 150, y + 12), (x + 158, y + 18),
                  (x + 38, y + 46)], fill=(190, 195, 200))
    draw.polygon([(x + 150, y + 12), (x + 168, y + 16), (x + 158, y + 18)], fill=(220, 60, 50))
    # flame
    draw.polygon([(x + 26, y + 38), (x + 12, y + 46), (x + 28, y + 48)], fill=(250, 180, 60))
    # red star (drawn, no glyph dependency)
    sx, sy = x + w - 24, y + 12
    import math as _m
    pts = []
    for i in range(10):
        ang = -_m.pi / 2 + i * _m.pi / 5
        rr = 9 if i % 2 == 0 else 4
        pts.append((sx + rr * _m.cos(ang), sy + rr * _m.sin(ang)))
    draw.polygon(pts, fill=(220, 60, 50))


def sc_chip(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(20, 83, 45))
    # circuit traces
    for ty in (10, 20, 30, 42):
        draw.line([x + 8, y + ty, x + 40, y + ty], fill=(90, 180, 120), width=1)
        draw.line([x + w - 8, y + ty, x + w - 40, y + ty], fill=(90, 180, 120), width=1)
    # chip
    draw.rectangle([x + 52, y + 8, x + 92, y + h - 8], fill=(12, 40, 24),
                   outline=(160, 210, 170), width=2)
    draw.rectangle([x + 62, y + 16, x + 82, y + h - 16], fill=(30, 110, 60))
    for px in (56, 64, 72, 80, 88):
        draw.line([x + px, y + 2, x + px, y + 8], fill=(160, 210, 170), width=2)
        draw.line([x + px, y + h - 8, x + px, y + h - 2], fill=(160, 210, 170), width=2)
    draw.text((x + 104, y + 10), "4 COUNTRIES", font=SANS_B(11), fill=WHITE)
    draw.text((x + 104, y + 28), "PAUSED", font=SANS_B(9), fill=(170, 220, 180))


def sc_data(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=WHITE, outline=(180, 175, 160), width=1)
    draw.text((x + 10, y + 3), "77,000", font=SERIF_B(26), fill=NAVY)
    # down arrow (drawn)
    ax = x + 116
    draw.polygon([(ax, y + 8), (ax + 13, y + 8), (ax + 13, y + 20), (ax + 19, y + 20),
                  (ax + 6, y + 34), (ax - 7, y + 20), (ax, y + 20)], fill=RED)
    draw.text((x + 142, y + 10), "DOWN", font=SANS_B(10), fill=RED)
    draw.text((x + 10, y + 34), "LOWEST SINCE 1997", font=SANS_B(9), fill=INK)
    draw.line([x + 12, y + h - 6, x + w - 12, y + h - 6], fill=LIGHTGRAY, width=1)


def sc_football(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(46, 125, 50))
    for lx in (40, 90, 140, 190):
        draw.line([x + lx, y, x + lx, y + h], fill=(220, 235, 220), width=1)
    # goalpost
    draw.line([x + 150, y + 8, x + 150, y + 30], fill=(250, 220, 90), width=3)
    draw.line([x + 150, y + 8, x + 178, y + 8], fill=(250, 220, 90), width=3)
    draw.line([x + 178, y + 8, x + 178, y + 30], fill=(250, 220, 90), width=3)
    # ball
    draw.ellipse([x + 22, y + 14, x + 52, y + 38], fill=(120, 72, 32))
    draw.line([x + 30, y + 26, x + 44, y + 26], fill=WHITE, width=2)
    draw.text((x + 66, y + 12), "39–35", font=SERIF_B(24), fill=WHITE)
    draw.text((x + 66, y + 38), "THANKSGIVING", font=SANS_B(9), fill=(220, 240, 220))


def sc_court(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(232, 220, 200))
    # pediment
    draw.polygon([(x + 20, y + 6), (x + 98, y + 6), (x + 59, y + 1)], fill=(150, 140, 120))
    draw.polygon([(x + 24, y + 6), (x + 94, y + 6), (x + 59, y + 3)], fill=(170, 160, 140))
    for cx in (34, 59, 84):
        draw.rectangle([x + cx - 4, y + 10, x + cx + 4, y + h - 8], fill=(250, 246, 235))
        draw.rectangle([x + cx - 7, y + 8, x + cx + 7, y + 12], fill=(250, 246, 235))
        draw.rectangle([x + cx - 7, y + h - 12, x + cx + 7, y + h - 8], fill=(250, 246, 235))
    draw.rectangle([x + 14, y + h - 8, x + 104, y + h - 4], fill=(150, 140, 120))
    draw.text((x + 126, y + 10), "TRIAL", font=SERIF_B(22), fill=(90, 70, 50))
    draw.text((x + 126, y + 36), "PARIS COURT", font=SANS_B(9), fill=(120, 100, 80))


def sc_soccer(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(46, 125, 50))
    # ball
    bx, by, br = x + 44, y + h // 2, 17
    draw.ellipse([bx - br, by - br, bx + br, by + br], fill=WHITE, outline=(60, 60, 60), width=1)
    draw.polygon([(bx, by - 7), (bx + 7, by - 2), (bx + 4, by + 7), (bx - 4, by + 7),
                  (bx - 7, by - 2)], fill=(40, 40, 40))
    draw.text((x + 78, y + 8), "2–1", font=SERIF_B(24), fill=WHITE)
    draw.text((x + 78, y + 36), "STAY PERFECT", font=SANS_B(9), fill=(220, 240, 220))


def sc_stadium(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(31, 42, 68))
    # floodlights
    for fx in (20, 70, 130, 180):
        draw.line([x + fx, y + 6, x + fx, y + 20], fill=(150, 160, 180), width=2)
        draw.ellipse([x + fx - 5, y + 2, x + fx + 5, y + 12], fill=(250, 240, 180))
    # stands
    draw.rectangle([x, y + 22, x + w, y + 36], fill=(70, 80, 110))
    for sx in range(10, w - 6, 14):
        draw.ellipse([x + sx, y + 26, x + sx + 5, y + 31], fill=(200, 205, 215))
    # pitch
    draw.rectangle([x, y + 36, x + w, y + h], fill=(46, 125, 50))
    draw.ellipse([x + 84, y + 40, x + 112, y + h - 4], fill=(220, 235, 220), outline=WHITE)
    draw.text((x + 122, y + 6), "4–2", font=SERIF_B(16), fill=WHITE)


def sc_tanker(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(201, 106, 46))
    # flame
    draw.polygon([(x + 150, y + 6), (x + 162, y + 22), (x + 172, y + 8), (x + 182, y + 24),
                  (x + 168, y + 30), (x + 156, y + 30)], fill=(250, 200, 60))
    draw.polygon([(x + 156, y + 16), (x + 164, y + 28), (x + 172, y + 18), (x + 176, y + 28),
                  (x + 164, y + 32)], fill=(230, 80, 30))
    draw.text((x + 62, y + 4), "31 DEAD", font=SANS_B(12), fill=WHITE)
    # smoke
    for sx, sy, sr in [(140, 12, 6), (132, 6, 8), (122, 10, 5)]:
        draw.ellipse([x + sx - sr, y + sy - sr, x + sx + sr, y + sy + sr], fill=(90, 85, 80))
    # truck
    draw.rectangle([x + 16, y + 26, x + 130, y + 42], fill=(60, 58, 55))
    draw.rectangle([x + 132, y + 30, x + 156, y + 42], fill=(80, 76, 70))
    draw.rectangle([x + 140, y + 32, x + 152, y + 38], fill=(170, 210, 230))
    for wx in (36, 66, 96, 122, 146):
        draw.ellipse([x + wx - 6, y + 40, x + wx + 6, y + h - 4], fill=(20, 20, 20))
        draw.ellipse([x + wx - 2, y + 44, x + wx + 2, y + 48], fill=(150, 150, 150))


def sc_rail(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(168, 200, 224))
    # sun
    draw.ellipse([x + w - 30, y + 4, x + w - 10, y + 24], fill=(250, 210, 90))
    # hills (kept inside the scene rect)
    draw.ellipse([x, y + 26, x + 90, y + 52], fill=(120, 160, 110))
    draw.ellipse([x + 90, y + 30, x + w, y + 52], fill=(100, 145, 100))
    # track
    draw.line([x, y + 44, x + w, y + 38], fill=(70, 65, 60), width=3)
    draw.line([x, y + 50, x + w, y + 44], fill=(70, 65, 60), width=3)
    for tx in range(6, w, 16):
        draw.line([x + tx, y + 44, x + tx, y + 50], fill=(70, 65, 60), width=2)
    # train
    draw.rectangle([x + 56, y + 16, x + 150, y + 44], fill=(30, 58, 95))
    draw.rectangle([x + 56, y + 16, x + 84, y + 44], fill=(20, 42, 70))
    for wx in range(62, 148, 14):
        draw.rectangle([x + wx, y + 22, x + wx + 8, y + 32], fill=(170, 210, 230))


SMALL_SCENES = {
    "eu": sc_eu, "missile": sc_missile, "chip": sc_chip, "data": sc_data,
    "football": sc_football, "court": sc_court, "soccer": sc_soccer,
    "stadium": sc_stadium, "tanker": sc_tanker, "rail": sc_rail,
}


# ---- layout ----
def draw_page():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, W - 5, H - 5], outline=RED, width=3)

    # masthead strip
    text_w(d, 8, 10, "THE WORLD IN ONE DAY", SANS_B(13), RED)
    rt = "46 STORIES · 9 REGIONS · 20 FIELDS · EVERY ONE FROM THURSDAY 26 NOVEMBER 2026"
    text_w(d, 1016, 11, rt, SANS_B(11), INK, anchor="ra")

    # headline
    text_w(d, 12, 28, "Thursday 26 November 2026", SERIF_B(56), INK)
    center_text(d, W // 2, 88,
                "Trump calls GDP 'fake' · Israeli strikes kill 10 in Gaza · "
                "Nor'easter batters the East Coast on Thanksgiving",
                SERIF_B(15), RED)

    # region strip
    x = 6
    seg_w = [112, 113, 112, 113, 112, 113, 112, 113, 112]
    for (label, col), wdt in zip(REGION_COLORS, seg_w):
        d.rectangle([x, 106, x + wdt, 126], fill=col)
        center_text(d, x + wdt // 2, 110, label, SANS_B(11), WHITE)
        x += wdt

    # UTC timeline (single-line labels)
    d.rectangle([6, 128, 106, 160], fill=NAVY)
    text_w(d, 12, 132, "THE DAY", SANS_B(11), WHITE)
    text_w(d, 12, 145, "IN UTC", SANS_B(11), WHITE)
    d.line([112, 142, 1012, 142], fill=INK, width=2)
    for i, (tm, lab) in enumerate(TIMELINE):
        px = 160 + i * 164
        d.ellipse([px - 4, 138, px + 4, 146], fill=RED, outline=WHITE, width=1)
        center_text(d, px, 128, tm, SANS_B(11), RED)
        # centre the label on its dot, clamped so it never runs under the
        # navy box (left) or off the right edge
        lw = d.textlength(lab, font=SANS(8.5))
        ccx = min(max(px, 112 + lw / 2), 1012 - lw / 2)
        center_text(d, ccx, 150, lab, SANS(8.5), INK)

    # numbers strip
    text_w(d, 8, 168, "THE DAY IN", SANS_B(11), RED)
    text_w(d, 8, 182, "NUMBERS", SANS_B(11), RED)
    cx = 104
    for num, cap in NUMBERS:
        center_text(d, cx + 57, 164, num, SERIF_B(21), INK)
        for j, ln in enumerate(cap.split("\n")):
            center_text(d, cx + 57, 188 + j * 9, ln, SANS(8.5), GRAY)
        cx += 114
    d.line([6, 200, 1018, 200], fill=LIGHTGRAY, width=1)

    # black ticker
    d.rectangle([6, 202, 1018, 218], fill=BLACK)
    center_text(d, W // 2, 206,
                "26 NOV  |  Trump: GDP 'fake', probe demanded  ·  GAZA 10 killed  ·  "
                "KUWAIT 2 Italians killed  ·  EU Summit split  ·  UK Migration 77,000  ·  "
                "NFL Bears 39-35",
                SANS_B(11), WHITE)

    # ---- big 3 ----
    bx = [6, 345, 684]
    for col, story in zip(bx, BIG):
        BIG_SCENES[story["n"]](d, col, 222, 333, 136)
        # caption strip at the bottom of the scene
        d.rectangle([col, 342, col + 333, 358], fill=(16, 16, 16))
        center_text(d, col + 166, 346, story["strip"], SANS_B(10), WHITE)
        num_badge(d, col + 16, 238, story["n"])
        # region + status
        text_w(d, col, 364, story["region"], SANS_B(8.5), (60, 80, 110))
        pw = pill(d, col + 333 - 78, 362, story["status"], SANS_B(8),
                  STATUS_COLORS[story["status"]])
        # headline, 2 lines
        lines = wrap_lines(d, story["head"], SERIF_B(19), 333)
        for j, ln in enumerate(lines[:2]):
            text_w(d, col, 380 + j * 21, ln, SERIF_B(19), INK)
        # summary, 2 lines
        slines = wrap_lines(d, story["sum"], SANS(10), 333)
        for j, ln in enumerate(slines[:2]):
            text_w(d, col, 426 + j * 12, ln, SANS(10), INK)
        # why it matters + sources
        text_w(d, col, 452, "WHY IT MATTERS: " + story["why"], SANS_B(10), RED)
        text_w(d, col, 464, story["src"], SANS(8.5), GRAY)

    # ---- small cards 4-13: 5 across x 2 rows ----
    card_w, card_h, gap = 197, 112, 6
    for idx, card in enumerate(CARDS):
        row, col_i = divmod(idx, 5)
        cx0 = 6 + col_i * (card_w + gap)
        cy0 = 474 + row * (card_h + gap)
        # scene
        SMALL_SCENES[card["scene"]](d, cx0, cy0, card_w, 52)
        num_badge(d, cx0 + 13, cy0 + 13, card["n"], r=10)
        # region + status
        text_w(d, cx0, cy0 + 56, card["region"], SANS_B(8), (60, 80, 110))
        pill(d, cx0 + card_w - 62, cy0 + 54, card["status"], SANS_B(7.5),
             STATUS_COLORS[card["status"]])
        # headline
        hlines = wrap_lines(d, card["head"], SERIF_B(12), card_w)
        for j, ln in enumerate(hlines[:2]):
            text_w(d, cx0, cy0 + 68 + j * 13, ln, SERIF_B(12), INK)
        # summary
        slines = wrap_lines(d, card["sum"], SANS(8), card_w)
        for j, ln in enumerate(slines[:2]):
            text_w(d, cx0, cy0 + 94 + j * 9, ln, SANS(8), GRAY)

    # ---- ALSO: 3 columns x 11 rows ----
    text_w(d, 8, 708, "ALSO ON THURSDAY 26 NOVEMBER · 33 MORE, BY REGION",
           SANS_B(11), INK)
    col_x = [6, 346, 686]
    for ci in range(3):
        for ri in range(11):
            n, txt, badge = ALSO[ci * 11 + ri]
            yy = 724 + ri * 11
            text_w(d, col_x[ci], yy, f"{n}. {txt}", SANS(9), INK)
            bx0 = col_x[ci] + 318
            draw_badge(d, bx0, yy - 1, badge)

    # ---- map + date check ----
    text_w(d, 8, 848, "WHERE IT HAPPENED · PINS 1–13, DOTS = BRIEFS",
           SANS_B(10), INK)
    lonlat = draw_map(d, 8, 862, 652, 106)
    nudges = {3: (12, -4), 4: (7, 3), 7: (-7, -4), 9: (-9, 8),
              10: (-16, 7), 12: (14, 12)}
    for n, lon, lat in PINS:
        px, py = lonlat(lon, lat)
        dx, dy = nudges.get(n, (0, 0))
        num_badge(d, int(px + dx), int(py + dy), n, r=6)
    for lon, lat in DOTS:
        px, py = lonlat(lon, lat)
        d.ellipse([int(px - 2.5), int(py - 2.5), int(px + 2.5), int(py + 2.5)],
                  fill=(21, 101, 192))

    # date check box
    d.rectangle([668, 846, 1018, 968], fill=(253, 240, 236), outline=RED, width=2)
    text_w(d, 676, 850, "DATE CHECK — HELD BACK ON PURPOSE", SANS_B(11), RED)
    excl = [
        "25 Nov  Macy's parade postponed (announced Wed)",
        "25 Nov  US proposes tariffs on 14 partners",
        "25 Nov  Cairo tanker fire kills 30",
        "25 Nov  Ukraine hits Savasleyka airbase",
    ]
    for j, ln in enumerate(excl):
        text_w(d, 676, 864 + j * 11, ln, SANS(9.5), INK)
    text_w(d, 676, 910, "NOT YET:", SANS_B(9.5), RED)
    for j, ln in enumerate([
            "Macy's parade rescheduled Sat 28 Nov",
            "Cowboys-Eagles final (ends Fri 27 UTC)",
            "Black Friday Fri 27 Nov"]):
        text_w(d, 676, 921 + j * 11, ln, SANS(9.5), INK)
    text_w(d, 676, 954,
           "Every story happened or was first reported Thu 26 Nov 2026 (UTC).",
           SANS_I(8.5), GRAY)

    # ---- footer ----
    center_text(d, W // 2, 974,
                "BADGES:  C = CONFIRMED (2+ outlets) · R = REPORTED (single outlet) · "
                "O = OFFICIAL (govt/company statement or official data) · "
                "CL = CLAIM (one side's statement, not independently verified).",
                SANS(9), INK)
    center_text(d, W // 2, 988,
                "All stories occurred or were first reported on 26 November 2026 (UTC). "
                "Illustrations are original drawings, not photographs.",
                SANS(9), INK)
    center_text(d, W // 2, 1002,
                "Compiled from wire and press reports · news-image-20261126",
                SANS(8.5), GRAY)
    return img


def draw_badge(draw, x, y, badge):
    r = 6
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=BADGE_FILL[badge])
    f = SANS_B(7) if badge != "CL" else SANS_B(6)
    draw.text((x + r, y + r), badge, font=f, fill=WHITE, anchor="mm")


def main():
    img = draw_page()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG")
    print(f"wrote {out} {img.size} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
