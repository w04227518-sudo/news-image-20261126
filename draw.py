#!/usr/bin/env python3
"""Draw the news-image-20261126 front page: one 1024x1024 PNG summing up
Thursday 26 November 2026 (UTC). Deterministic, no network, no timestamps."""

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = Path(__file__).resolve().parent / "entry.png"

PAPER = (247, 243, 232)
INK = (26, 26, 26)
GRAY = (90, 86, 76)
RED = (178, 34, 34)
CARD_BG = (255, 253, 245)
BORDER = (201, 191, 165)
MAP_BG = (236, 229, 207)
LAND = (216, 196, 154)
LAND_EDGE = (184, 166, 126)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)

BADGE_COLORS = {
    "C": (46, 125, 50),
    "R": (141, 110, 47),
    "O": (21, 101, 192),
    "CL": (198, 40, 40),
}


def wrap(d, text, f, max_w):
    """Greedy word wrap, returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def one_line(d, text, f, max_w):
    """Truncate a single line with an ellipsis if it overflows."""
    if d.textlength(text, font=f) <= max_w:
        return text
    while text and d.textlength(text + "\u2026", font=f) > max_w:
        text = text[:-1]
    return text + "\u2026"


def badge(d, cx, cy, code, r=8):
    """Filled circle with a white badge letter (or CL) centered."""
    color = BADGE_COLORS[code]
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=(255, 255, 255), width=1)
    f = SANS_B(9 if code == "CL" else 10)
    d.text((cx, cy), code, font=f, fill=(255, 255, 255), anchor="mm")


# ---------------------------------------------------------------- data

REGIONS = [
    ("N AMERICA 9", (176, 58, 46)),
    ("EUROPE 9", (31, 78, 121)),
    ("MID EAST 6", (125, 102, 8)),
    ("ASIA-PAC 5", (17, 122, 101)),
    ("AFRICA 4", (108, 52, 131)),
    ("BUSINESS 5", (46, 64, 83)),
    ("TECH 2", (26, 82, 118)),
    ("SPORT 5", (123, 36, 28)),
    ("LATIN AM 1", (147, 81, 22)),
]

TIMELINE = [
    ("01:19", "Kim urges tactical nuclear use"),
    ("08:13", "Gaza strikes reported, 8 dead"),
    ("12:58", "EU summit split on budget"),
    ("13:25", "UK migration 77,000, lowest since 1997"),
    ("16:15", "Nvidia halts SE Asia shipments"),
    ("21:20", "Trump calls GDP figures 'fake'"),
]

NUMBERS = [
    ("77,000", "UK net migration, lowest since 1997"),
    ("$49bn", "EU loan for Ukraine weighed"),
    ("4.3%", "Q3 GDP revised up from 3.4%"),
    ("10", "killed in Gaza strikes"),
    ("3.5bn", "passwords exposed in leak"),
    ("1,700", "Indians deported by US in 2026"),
    ("12,000", "DR Congo Ebola cases"),
    ("39-35", "Bears beat Lions on Thanksgiving"),
]

BIG3 = [
    {
        "kind": "trump",
        "badge": "C",
        "headline": "Trump calls GDP figures 'fake', demands probe",
        "body": "Trump demands an immediate probe of his own Commerce Department after Q3 growth was revised up to 4.3% from 3.4%.",
        "why": "A president vs his own data.",
        "sources": "Reuters \u00b7 AP \u00b7 Al Jazeera",
        "chip": "21:20 UTC POSTED",
    },
    {
        "kind": "gaza",
        "badge": "C",
        "headline": "Israeli strikes kill 10 in Gaza; drones kill 2 in Kuwait",
        "body": "Overnight strikes kill 10 in Gaza, including a Hamas education official; Iranian drones shot down over Kuwait kill two Italians.",
        "why": "Two fronts, one day.",
        "sources": "AP \u00b7 The Week \u00b7 Al Jazeera",
        "chip": None,
    },
    {
        "kind": "storm",
        "badge": "C",
        "headline": "Nor'easter batters the East Coast on Thanksgiving",
        "body": "A Thanksgiving storm brings gusts to 65 mph, coastal flooding and travel chaos; a FedEx plane overshoots a Miami runway.",
        "why": "A 65 mph Thanksgiving storm.",
        "sources": "NWS \u00b7 USA Today \u00b7 Al Jazeera",
        "chip": None,
    },
]

CARDS = [
    ("EU leaders split over $49bn Ukraine loan", "$49BN", (31, 78, 121), "stars", "C"),
    ("Kim urges wider tactical nuclear use", "TACTICAL NUKES", (123, 36, 28), "missile", "C"),
    ("Nvidia halts chip shipments to SE Asia", "4 COUNTRIES", (30, 122, 52), "chip", "C"),
    ("UK net migration falls to 77,000", "77,000", (26, 58, 92), "bars", "C"),
    ("Bears stun Lions 39-35 on Thanksgiving", "39-35", (198, 93, 33), "ball", "C"),
    ("Depardieu to stand trial for 2018 rape", "TRIAL", (110, 74, 31), "gavel", "C"),
    ("Bournemouth stay perfect in Europa", "2-1", (169, 50, 38), "ball", "C"),
    ("Milan rally from 2-0 down at Olympiacos", "4-2", (90, 30, 30), "ball", "C"),
    ("Egypt detains driver over Cairo fire", "31 DEAD", (176, 58, 30), "flame", "C"),
    ("China-Mongolia-Russia rail restarts", "6 YEARS", (93, 109, 126), "rails", "C"),
    ("Jolie and Pitt settle winery fight", "10 YEARS", (108, 52, 131), "glass", "C"),
    ("Andy Taylor, Duran Duran guitarist, dies at 65", "65", (46, 64, 83), "guitar", "C"),
]

ALSO = [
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

DATE_CHECK = [
    "25 Nov  Macy's parade postponed (announced Wed)",
    "25 Nov  US proposes tariffs on 14 partners",
    "25 Nov  Cairo tanker fire kills 30",
    "25 Nov  Ukraine hits Savasleyka airbase",
]
NOT_YET = [
    "Macy's parade rescheduled Sat 28",
    "Cowboys-Eagles final (ends Fri 27 UTC)",
    "Black Friday Fri 27",
]

# Rough continent outlines in (lon, lat); drawn as flat silhouettes.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-65, 44), (-75, 35), (-80, 26), (-90, 20), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 70), (-55, 75), (-65, 70)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-75, -20), (-80, -5)],
    [(-10, 36), (-5, 44), (0, 46), (5, 53), (8, 57), (18, 56), (21, 60),
     (25, 65), (30, 70), (40, 68), (45, 60), (40, 50), (30, 45), (28, 40),
     (23, 36), (18, 40), (12, 44), (8, 44), (3, 42), (-2, 37), (-9, 38)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (30, -30), (20, -35),
     (15, -28), (12, -18), (8, -2), (9, 4), (-8, 5), (-15, 11)],
    [(40, 70), (60, 70), (80, 73), (110, 75), (140, 72), (170, 66), (178, 65),
     (160, 60), (140, 50), (130, 42), (127, 38), (120, 30), (110, 20),
     (105, 10), (100, 8), (95, 15), (90, 22), (80, 15), (75, 10), (70, 20),
     (60, 25), (55, 28), (50, 30), (45, 30), (40, 35)],
    [(113, -22), (120, -15), (130, -12), (140, -17), (150, -22), (153, -28),
     (150, -37), (140, -38), (130, -32), (120, -34), (113, -30)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51)],
]

PINS = [  # (lon, lat, number) for stories 1-15
    (-77, 39, 1), (35.5, 31.5, 2), (-74, 40.7, 3), (4.4, 50.8, 4),
    (125.7, 39, 5), (103.8, 1.35, 6), (-0.1, 51.5, 7), (-83, 42.3, 8),
    (2.35, 48.85, 9), (-1.9, 50.7, 10), (23.7, 38, 11), (31.2, 30, 12),
    (106.9, 47.9, 13), (6, 43.5, 14), (-1.9, 52.5, 15),
]

DOTS = [  # (lon, lat) for briefs 16-46
    (-80.2, 25.8), (-93.6, 41.9), (-77, 38.9), (6, 51.5), (77.2, 28.6),
    (-75.2, 40), (30.5, 50.4), (38, 51), (-2.2, 53.5), (9, 52),
    (-0.5, 51.2), (45, 15), (47, 24.6), (55.3, 25.2), (34.8, 32.1),
    (35, 31.3), (139.7, 35.7), (104.5, 1.2), (-77.5, 38.5), (23, -3),
    (15.3, -4.3), (30, 11), (-101.7, 21.1), (-77.4, 37.5), (-114, 51),
    (-1, 51.8), (-0.3, 51.3), (8.7, 50.1), (20, 45), (-88, 44.5),
    (0.5, 50.3),
]


# ---------------------------------------------------------------- scenes

def scene_trump(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(31, 56, 100))
    base = y + h - 12
    # two bars: 3.4% and 4.3%
    bw, gap = 34, 16
    bx = x + 16
    h1 = int(34 * 1.4)
    h2 = int(43 * 1.4)
    d.rectangle([bx, base - h1, bx + bw, base], fill=(120, 140, 170))
    d.rectangle([bx + bw + gap, base - h2, bx + 2 * bw + gap, base], fill=(240, 200, 60))
    d.text((bx + bw / 2, base - h1 - 8), "3.4%", font=SANS_B(11), fill=(255, 255, 255), anchor="mb")
    d.text((bx + bw + gap + bw / 2, base - h2 - 8), "4.3%", font=SANS_B(11), fill=(240, 200, 60), anchor="mb")
    d.line([x + 8, base, x + w - 8, base], fill=(255, 255, 255), width=2)
    d.text((x + w - 36, y + 16), "FAKE?", font=SANS_B(19), fill=(255, 255, 255), anchor="ra")
    d.text((x + w - 36, y + 40), "TRUMP DEMANDS", font=SANS_B(13), fill=(255, 255, 255), anchor="ra")


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(138, 125, 107))
    d.rectangle([x, y, x + w, y + 26], fill=(176, 160, 138))
    # building silhouettes
    ground = y + h
    builds = [(0, 52, 34, 40), (36, 40, 30, 52), (68, 58, 36, 34), (106, 44, 30, 48),
              (138, 60, 34, 32), (174, 46, 30, 46), (206, 56, 34, 36), (242, 42, 30, 50),
              (274, 58, 34, 34)]
    for bx, bh, bw, _ in builds:
        d.rectangle([x + bx, ground - bh, x + bx + bw, ground], fill=(58, 54, 50))
    # a few lit windows
    for wx, wy in [(10, ground - 40), (46, ground - 30), (116, ground - 34),
                   (184, ground - 36), (252, ground - 32), (284, ground - 44)]:
        d.rectangle([x + wx, wy, x + wx + 4, wy + 5], fill=(240, 200, 90))
    d.text((x + 12, y + 8), "10 KILLED", font=SANS_B(15), fill=(198, 40, 40), anchor="la")


def scene_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 73, 94))
    d.ellipse([x + 10, y + 6, x + 150, y + 46], fill=(120, 132, 148))
    d.ellipse([x + 90, y + 2, x + 230, y + 44], fill=(100, 112, 128))
    for i in range(9):
        rx = x + 18 + i * 30
        d.line([rx, y + 52, rx - 8, y + 76], fill=(180, 200, 220), width=2)
    d.text((x + w - 36, y + 10), "GUSTS 65 MPH", font=SANS_B(13), fill=(255, 255, 255), anchor="ra")
    d.text((x + w - 36, y + 30), "THANKSGIVING STORM", font=SANS_B(10), fill=(220, 230, 240), anchor="ra")


SCENES = {"trump": scene_trump, "gaza": scene_gaza, "storm": scene_storm}


def mini_scene(d, x, y, w, h, color, kind, label):
    d.rectangle([x, y, x + w, y + h], fill=color)
    cx, cy = x + w / 2, y + h / 2
    if kind == "stars":
        for i in range(6):
            sx = x + 14 + i * 22
            d.ellipse([sx - 2, cy - 10, sx + 2, cy - 6], fill=(240, 200, 60))
        d.ellipse([cx - 12, cy - 4, cx + 12, cy + 12], outline=(240, 200, 60), width=2)
    elif kind == "missile":
        d.polygon([(cx - 26, cy + 8), (cx + 18, cy + 8), (cx + 30, cy), (cx + 18, cy - 8),
                   (cx - 26, cy - 8)], fill=(220, 220, 210))
        d.polygon([(cx - 26, cy - 8), (cx - 34, cy), (cx - 26, cy + 8)], fill=(200, 60, 40))
    elif kind == "chip":
        d.rectangle([cx - 16, cy - 10, cx + 16, cy + 10], fill=(20, 40, 25), outline=(200, 220, 200), width=1)
        for i in range(3):
            d.line([cx - 10 + i * 10, cy - 6, cx - 10 + i * 10, cy + 6], fill=(120, 200, 120), width=2)
    elif kind == "bars":
        for i, bh in enumerate((8, 14, 20)):
            d.rectangle([cx - 20 + i * 14, cy + 10 - bh, cx - 8 + i * 14, cy + 10], fill=(220, 225, 235))
    elif kind == "ball":
        d.ellipse([cx - 13, cy - 9, cx + 13, cy + 9], fill=(245, 245, 240))
        d.line([cx - 13, cy, cx + 13, cy], fill=color, width=1)
        d.line([cx, cy - 9, cx, cy + 9], fill=color, width=1)
    elif kind == "gavel":
        d.rectangle([cx - 18, cy - 6, cx + 6, cy + 2], fill=(230, 220, 200))
        d.line([cx + 2, cy + 2, cx + 20, cy + 10], fill=(230, 220, 200), width=3)
    elif kind == "flame":
        d.polygon([(cx, cy - 12), (cx + 9, cy + 2), (cx + 4, cy + 10), (cx - 4, cy + 10),
                   (cx - 9, cy + 2)], fill=(255, 170, 40))
    elif kind == "rails":
        d.line([x + 6, cy + 8, x + w - 6, cy - 8], fill=(230, 230, 230), width=2)
        d.line([x + 6, cy - 8, x + w - 6, cy + 8], fill=(230, 230, 230), width=2)
    elif kind == "glass":
        d.polygon([(cx - 8, cy - 10), (cx + 8, cy - 10), (cx + 5, cy + 2), (cx - 5, cy + 2)],
                  fill=(230, 220, 240))
        d.line([cx, cy + 2, cx, cy + 11], fill=(230, 220, 240), width=2)
    elif kind == "guitar":
        d.ellipse([cx - 12, cy - 2, cx + 2, cy + 12], fill=(210, 180, 120))
        d.line([cx - 2, cy - 2, cx + 16, cy - 12], fill=(210, 180, 120), width=3)
    # dark chip with the data label, centered on the strip
    lf = SANS_B(10)
    tw = d.textlength(label, font=lf)
    pad = 6
    chip_w = tw + pad * 2
    chip_x0 = cx - chip_w / 2
    d.rounded_rectangle([chip_x0, y + 4, chip_x0 + chip_w, y + 20], radius=4, fill=(20, 20, 20))
    d.text((cx, y + 12), label, font=lf, fill=(255, 255, 255), anchor="mm")


# ---------------------------------------------------------------- draw

def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, W - 6, H - 6], outline=RED, width=3)

    # 1. top line
    d.text((14, 13), "ONE DAY OF WORLD NEWS", font=SANS_B(13), fill=RED)
    d.text((1010, 14), "46 STORIES \u00b7 9 REGIONS \u00b7 20 FIELDS \u00b7 EVERY ONE FROM THURSDAY 26 NOVEMBER 2026",
           font=SANS(11), fill=INK, anchor="ra")

    # 2. masthead
    d.text((512, 28), "Thursday 26 November 2026", font=SERIF_B(54), fill=INK, anchor="ma")

    # 3. sub-headline
    d.text((512, 90), "Trump calls GDP 'fake' \u00b7 Israeli strikes kill 10 in Gaza \u00b7 Nor'easter batters the East Coast on Thanksgiving",
           font=SANS(13), fill=GRAY, anchor="ma")

    # 4. region strip
    y0, strip_h = 106, 20
    total = 996
    widths = [111, 111, 111, 111, 111, 110, 110, 110, 111]
    x = 14
    for (name, color), wseg in zip(REGIONS, widths):
        d.rectangle([x, y0, x + wseg, y0 + strip_h], fill=color)
        d.text((x + wseg / 2, y0 + strip_h / 2), name, font=SANS_B(10), fill=(255, 255, 255), anchor="mm")
        x += wseg

    # 5. UTC timeline
    d.text((14, 130), "THE DAY IN UTC", font=SANS_B(12), fill=RED)
    tl_x0, tl_x1 = 180, 940
    d.line([tl_x0, 152, tl_x1, 152], fill=(190, 180, 160), width=1)
    centers = [tl_x0 + i * (tl_x1 - tl_x0) / 5 for i in range(6)]
    for (t, cap), cx in zip(TIMELINE, centers):
        d.text((cx, 132), t, font=SANS_B(12), fill=RED, anchor="ma")
        d.ellipse([cx - 4, 148, cx + 4, 156], fill=RED)
        for j, line in enumerate(wrap(d, cap, SANS(9), 138)):
            d.text((cx, 160 + j * 11), line, font=SANS(9), fill=INK, anchor="ma")

    # 6. numbers strip
    d.text((14, 196), "THE DAY IN", font=SANS_B(11), fill=RED)
    d.text((14, 209), "NUMBERS", font=SANS_B(11), fill=RED)
    num_x0, num_w = 124, 108
    for i, (num, cap) in enumerate(NUMBERS):
        cx = num_x0 + i * num_w + num_w / 2
        d.text((cx, 192), num, font=SANS_B(19), fill=INK, anchor="ma")
        for j, line in enumerate(wrap(d, cap, SANS(9), num_w - 8)):
            d.text((cx, 214 + j * 11), line, font=SANS(9), fill=GRAY, anchor="ma")

    # 7. black ticker
    d.rectangle([14, 240, 1010, 260], fill=(12, 12, 12))
    d.text((512, 250), "26 NOV  |  Trump: GDP 'fake', probe demanded  \u00b7  GAZA 10 killed  \u00b7  KUWAIT 2 Italians killed  \u00b7  EU Summit split  \u00b7  UK Migration 77,000  \u00b7  NFL Bears 39-35",
           font=SANS_B(11), fill=(255, 255, 255), anchor="mm")

    # 8. big three
    card_w, card_h = 320, 210
    for i, story in enumerate(BIG3):
        cx0 = 14 + i * (card_w + 18)
        cy0 = 266
        d.rectangle([cx0, cy0, cx0 + card_w, cy0 + card_h], fill=CARD_BG, outline=BORDER, width=1)
        SCENES[story["kind"]](d, cx0 + 1, cy0 + 1, card_w - 2, 86)
        badge(d, cx0 + card_w - 14, cy0 + 16, story["badge"], r=9)
        if story["chip"]:
            cf = SANS_B(9)
            tw = d.textlength(story["chip"], font=cf)
            d.rectangle([cx0 + 8, cy0 + 70, cx0 + 16 + tw, cy0 + 84], fill=(12, 12, 12))
            d.text((cx0 + 12, cy0 + 77), story["chip"], font=cf, fill=(255, 255, 255), anchor="lm")
        ty = cy0 + 94
        for line in wrap(d, story["headline"], SANS_B(15), card_w - 16):
            d.text((cx0 + 8, ty), line, font=SANS_B(15), fill=INK)
            ty += 18
        ty += 2
        for line in wrap(d, story["body"], SANS(11), card_w - 16)[:3]:
            d.text((cx0 + 8, ty), line, font=SANS(11), fill=INK)
            ty += 13
        ty += 2
        d.text((cx0 + 8, ty), "WHY IT MATTERS: " + story["why"], font=SANS_B(10), fill=RED)
        ty += 14
        d.text((cx0 + 8, ty), "Sources: " + story["sources"], font=SANS(9), fill=GRAY)

    # 9. twelve small cards, 6 x 2
    sw, sh, gap = 160, 70, 7
    for idx, (head, label, color, kind, bcode) in enumerate(CARDS):
        col, row = idx % 6, idx // 6
        sx0 = 14 + col * (sw + gap)
        sy0 = 482 + row * (sh + 6)
        d.rectangle([sx0, sy0, sx0 + sw, sy0 + sh], fill=CARD_BG, outline=BORDER, width=1)
        mini_scene(d, sx0 + 1, sy0 + 1, sw - 2, 26, color, kind, label)
        ty = sy0 + 30
        for line in wrap(d, head, SANS_B(10), sw - 12)[:3]:
            d.text((sx0 + 6, ty), line, font=SANS_B(10), fill=INK)
            ty += 12
        badge(d, sx0 + sw - 11, sy0 + sh - 11, bcode, r=7)

    # 10. ALSO list
    d.text((14, 634), "ALSO ON THURSDAY 26 NOVEMBER  \u00b7  31 MORE, BY REGION",
           font=SANS_B(12), fill=INK)
    col_w = 320
    for pos, (num, head, bcode) in enumerate(ALSO):
        col = pos // 11
        row = pos % 11
        ax0 = 14 + col * (col_w + 18)
        ay = 654 + row * 17
        d.text((ax0, ay), f"{num}.", font=SANS_B(10), fill=INK)
        txt = one_line(d, head, SANS(10), col_w - 30 - 20)
        d.text((ax0 + 26, ay), txt, font=SANS(10), fill=INK)
        badge(d, ax0 + col_w - 9, ay + 6, bcode, r=7)

    # 11 + 12. map and DATE CHECK
    map_x0, map_y0, map_w, map_h = 14, 862, 586, 114
    d.text((14, 846), "WHERE IT HAPPENED  \u00b7  PINS 1-15, DOTS = BRIEFS",
           font=SANS_B(11), fill=INK)
    d.rectangle([map_x0, map_y0, map_x0 + map_w, map_y0 + map_h], fill=MAP_BG, outline=BORDER, width=1)

    def project(lon, lat):
        px = map_x0 + (lon + 170) / 350 * map_w
        py = map_y0 + (78 - lat) / 136 * map_h
        return px, py

    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for lon, lat in DOTS:
        px, py = project(lon, lat)
        d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=(21, 101, 192))
    for lon, lat, num in PINS:
        px, py = project(lon, lat)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(198, 40, 40), outline=(255, 255, 255), width=1)
        d.text((px, py), str(num), font=SANS_B(8), fill=(255, 255, 255), anchor="mm")

    bx0, by0, bw, bh = 612, 846, 398, 130
    d.rectangle([bx0, by0, bx0 + bw, by0 + bh], fill=CARD_BG, outline=RED, width=2)
    d.text((bx0 + 10, by0 + 6), "DATE CHECK \u2014 HELD BACK ON PURPOSE", font=SANS_B(12), fill=RED)
    ly = by0 + 22
    for line in DATE_CHECK:
        d.text((bx0 + 10, ly), line, font=SANS(10), fill=INK)
        ly += 11
    d.text((bx0 + 10, ly + 2), "NOT YET:", font=SANS_B(10), fill=INK)
    ly += 13
    for line in NOT_YET:
        d.text((bx0 + 10, ly), line, font=SANS(10), fill=INK)
        ly += 11
    d.text((bx0 + 10, by0 + bh - 18),
           "Every story happened or was first reported Thu 26 Nov 2026 (UTC).",
           font=SANS(8), fill=GRAY)
    d.text((bx0 + 10, by0 + bh - 9),
           "A story dated before today cannot win today.",
           font=SANS(8), fill=GRAY)

    # 13. badge legend
    d.text((512, 982),
           "BADGES:  C = CONFIRMED (2+ outlets)  \u00b7  R = REPORTED (single outlet)  \u00b7  O = OFFICIAL (govt/company statement or official data)  \u00b7  CL = CLAIM (one side's statement, not independently verified).  No ONGOING level.",
           font=SANS(9), fill=INK, anchor="ma")

    # 14. footer
    d.text((512, 994), "All stories occurred or were first reported on 26 November 2026 (UTC). Illustrations are original drawings, not photographs.",
           font=SANS(10), fill=INK, anchor="ma")
    d.text((512, 1006), "Compiled from wire and press reports  \u00b7  news-image-20261126",
           font=SANS(9), fill=GRAY, anchor="ma")

    img.save(OUT, format="PNG")
    return OUT


if __name__ == "__main__":
    path = draw_page()
    data = path.read_bytes()
    print(f"wrote {path}  {len(data)} bytes  sha256 {hashlib.sha256(data).hexdigest()}")
