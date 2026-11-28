# SPDX-License-Identifier: MIT
"""Render entry.png: Saturday 28 November 2026 world news in one image.

Deterministic, offline, Pillow only. Draws a broadsheet front page:
masthead, key numbers, three lead panels, ten story cards, a world
map with numbered pins, a UTC timeline, a date-check box, and 25
briefs. The story set follows the official 28 November 2026 edition
(32 stories) plus six verified extras; every story is dated to the
day and carries a named source; one-sided accounts are labelled
CLAIM.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (24, 26, 31)
TEAL = (13, 84, 92)
TEAL_D = (9, 58, 66)
AMBER = (217, 144, 32)
RED = (178, 34, 34)
GREY = (96, 100, 108)
RULE = (24, 26, 31)
CARD_BG = (255, 253, 248)
MAP_BG = (226, 232, 228)
LAND = (168, 178, 168)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FDIR + name, size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def wrap(text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(x, y, text, fnt, max_w, fill, leading=None, max_lines=9):
    lines = wrap(text, fnt, max_w)[:max_lines]
    lh = leading or int(fnt.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def tag(x, y, label):
    fnt = font(SANS_B, 11)
    w = int(d.textlength(label, font=fnt)) + 12
    if label == "CONFIRMED":
        d.rectangle([x, y, x + w, y + 17], fill=INK)
        d.text((x + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    elif label == "CLAIM":
        d.rectangle([x, y, x + w, y + 17], fill=RED)
        d.text((x + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    elif label == "OFFICIAL":
        d.rectangle([x, y, x + w, y + 17], fill=TEAL)
        d.text((x + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    else:
        d.rectangle([x, y, x + w, y + 17], outline=INK, width=1)
        d.text((x + 6, y + 2), label, font=fnt, fill=INK)
    return w


def pin(cx, cy, n, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    fnt = font(SANS_B, 12 if n < 10 else 10)
    tw = d.textlength(str(n), font=fnt)
    d.text((cx - tw / 2, cy - 7), str(n), font=fnt, fill=(255, 255, 255))


# ---------- pictograms (simple flat drawings, no photos) ----------
def pic_blast(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 44, 54))
    d.polygon([(x + 8, y + h), (x + w * 0.30, y + h * 0.35), (x + w * 0.52, y + h)], fill=(90, 98, 108))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.68, y + h * 0.45), (x + w * 0.88, y + h)], fill=(90, 98, 108))
    sx, sy = x + w * 0.62, y + h * 0.62
    d.rectangle([sx, sy, sx + w * 0.30, sy + h * 0.34], fill=(240, 238, 230))
    d.polygon([(sx - 4, sy), (sx + w * 0.15, sy - h * 0.16), (sx + w * 0.30 + 4, sy)], fill=(240, 238, 230))
    for i in range(3):
        d.rectangle([sx + 8 + i * 22, sy + 8, sx + 20 + i * 22, sy + 20], fill=TEAL)
    cx, cy = x + w * 0.34, y + h * 0.42
    pts = []
    import math
    for i in range(16):
        r = min(26, w * 0.30) if i % 2 == 0 else min(11, w * 0.13)
        a = i * math.pi / 8
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=(232, 84, 40))
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(250, 200, 60))


def pic_drones(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(22, 26, 38))
    for bx, bh in [(0.06, 0.5), (0.22, 0.68), (0.42, 0.55), (0.62, 0.72), (0.82, 0.5)]:
        d.rectangle([x + w * bx, y + h * (1 - bh), x + w * (bx + 0.13), y + h], fill=(52, 60, 76))
    for cx, cy, s in [(0.25, 0.30, 13), (0.52, 0.20, 16), (0.78, 0.34, 12), (0.40, 0.48, 10), (0.66, 0.52, 9)]:
        px, py = x + w * cx, y + h * cy
        d.line([px - s, py - s, px + s, py + s], fill=(240, 240, 240), width=3)
        d.line([px - s, py + s, px + s, py - s], fill=(240, 240, 240), width=3)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)


def pic_ballot(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 52, 66))
    bx, by = x + w * 0.34, y + h * 0.52
    d.rectangle([bx, by, bx + w * 0.32, by + h * 0.40], fill=(240, 238, 230))
    d.rectangle([bx + w * 0.10, by - 4, bx + w * 0.22, by + 2], fill=INK)
    px, py = x + w * 0.44, y + h * 0.20
    d.rectangle([px, py, px + w * 0.12, py + h * 0.34], fill=(255, 255, 255))
    d.line([px + 4, py + h * 0.16, px + w * 0.06, py + h * 0.26], fill=TEAL, width=3)
    d.line([px + w * 0.06, py + h * 0.26, px + w * 0.11, py + h * 0.08], fill=TEAL, width=3)
    for i, c in enumerate([(46, 140, 90), (220, 220, 220), (46, 140, 90)]):
        fx = x + w * (0.10 + i * 0.30)
        d.line([fx, y + h * 0.18, fx, y + h * 0.55], fill=(200, 200, 200), width=2)
        d.rectangle([fx, y + h * 0.18, fx + min(26, w * 0.18), y + h * 0.32], fill=c)


def pic_parliament(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 40, 64))
    cx = x + w / 2
    d.rectangle([x + 14, y + h * 0.62, x + w - 14, y + h - 8], fill=(196, 164, 110))
    dr = min(26, w * 0.42)
    d.pieslice([cx - dr, y + h * 0.18, cx + dr, y + h * 0.62], 180, 360, fill=(90, 160, 140))
    d.line([cx, y + h * 0.10, cx, y + h * 0.20], fill=(240, 240, 240), width=2)
    for i in range(5):
        wx = x + 24 + i * ((w - 48) / 4)
        d.rectangle([wx, y + h * 0.70, wx + 8, y + h * 0.88], fill=(255, 220, 130))
    d.rectangle([x + w * 0.66, y + h * 0.30, x + w * 0.66 + min(20, w * 0.2), y + h * 0.44], fill=(40, 90, 160))


def pic_rings(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 40, 58))
    cx, cy = x + w / 2, y + h * 0.55
    d.ellipse([cx - 26, cy - 14, cx - 2, cy + 14], outline=(250, 205, 80), width=4)
    d.ellipse([cx + 2, cy - 14, cx + 26, cy + 14], outline=(250, 205, 80), width=4)
    d.line([cx - 4, cy - 16, cx + 4, cy + 16], fill=(232, 84, 40), width=4)
    d.ellipse([cx - 6, cy - 30, cx + 6, cy - 18], fill=(160, 200, 230))


def pic_oil(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 54, 72))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(46, 110, 140))
    rx = x + w * 0.55
    d.line([rx, y + h * 0.72, rx + 16, y + h * 0.25], fill=(230, 230, 230), width=3)
    d.line([rx + 34, y + h * 0.72, rx + 16, y + h * 0.25], fill=(230, 230, 230), width=3)
    d.line([rx + 4, y + h * 0.55, rx + 30, y + h * 0.55], fill=(230, 230, 230), width=2)
    d.rectangle([rx - 8, y + h * 0.70, rx + 44, y + h * 0.76], fill=(200, 120, 40))
    gx, gy = x + w * 0.22, y + h * 0.30
    d.rectangle([gx - 16, gy - 6, gx + 16, gy + 6], fill=(240, 238, 230))
    d.line([gx, gy + 4, gx + 10, gy + 26], fill=(240, 238, 230), width=4)


def pic_missile(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(36, 36, 52))
    step = max((w - 20) / 5, 7)
    for i, bh in enumerate([0.35, 0.55, 0.42, 0.62, 0.38]):
        bx = x + 10 + i * step
        d.rectangle([bx, y + h * (1 - bh), bx + step - 3, y + h], fill=(70, 76, 92))
    d.arc([x + w * 0.15, y + h * 0.05, x + w * 0.85, y + h * 0.75], 200, 340, fill=(250, 205, 80), width=3)
    cx, cy = x + w * 0.52, y + h * 0.22
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(232, 84, 40))
    d.line([cx - 14, cy - 14, cx + 14, cy + 14], fill=(240, 240, 240), width=2)
    d.line([cx - 14, cy + 14, cx + 14, cy - 14], fill=(240, 240, 240), width=2)


def pic_rotation(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(44, 52, 66))
    cx, cy = x + w / 2, y + h / 2
    d.arc([cx - 24, cy - 20, cx + 24, cy + 20], 30, 300, fill=(250, 205, 80), width=4)
    d.polygon([(cx + 22, cy - 16), (cx + 30, cy - 4), (cx + 16, cy - 4)], fill=(250, 205, 80))
    d.polygon([(cx - 22, cy + 16), (cx - 30, cy + 4), (cx - 16, cy + 4)], fill=(250, 205, 80))
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(240, 240, 240))


def pic_boat(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 64, 84))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(46, 120, 150))
    bx, by = x + w * 0.30, y + h * 0.52
    d.polygon([(bx, by), (bx + w * 0.40, by), (bx + w * 0.33, by + h * 0.16), (bx + w * 0.07, by + h * 0.16)], fill=(220, 120, 50))
    for i in range(4):
        d.ellipse([bx + 8 + i * 16, by - 10, bx + 18 + i * 16, by], fill=(240, 238, 230))
    d.ellipse([x + w * 0.66, y + h * 0.16, x + w * 0.66 + 14, y + h * 0.16 + 14], outline=(240, 120, 60), width=4)


def pic_quake(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 24, 28))
    pts = []
    import math
    for i in range(41):
        px = x + 8 + i * (w - 16) / 40
        amp = 16 * math.exp(-abs(i - 20) / 7.0)
        py = y + h / 2 + (amp if i % 2 == 0 else -amp)
        pts.append((px, py))
    d.line(pts, fill=(250, 205, 80), width=3)
    d.line([x + 8, y + h / 2, x + w - 8, y + h / 2], fill=(90, 90, 90), width=1)


PICS = {
    "blast": pic_blast, "drones": pic_drones, "ballot": pic_ballot,
    "parliament": pic_parliament, "rings": pic_rings, "oil": pic_oil,
    "missile": pic_missile, "rotation": pic_rotation, "boat": pic_boat,
    "quake": pic_quake,
}

# ---------- masthead ----------
d.text((14, 8), "SATURDAY 28 NOVEMBER 2026", font=font(SERIF_B, 47), fill=INK)
d.rectangle([14, 62, 1010, 65], fill=TEAL)
d.text((14, 69), "38 STORIES  ·  7 REGIONS  ·  EVERY ITEM DATED TO THE DAY  ·  SOURCES NAMED",
       font=font(SANS_B, 15), fill=TEAL_D)
d.rectangle([14, 90, 1010, 93], fill=INK)

# ---------- number strip ----------
stats = [
    ("10", "killed at a Kunar school"),
    ("30+", "dead in Myanmar school strike"),
    ("1,246", "drones Moscow claims downed"),
    ("$13.1bn", "record Black Friday online spend"),
]
sx = 14
for i, (num, lab) in enumerate(stats):
    d.text((sx, 98), num, font=font(SERIF_B, 30), fill=RED)
    d.text((sx, 132), lab, font=font(SANS, 12), fill=INK)
    sx += 252
    if i < 3:
        d.line([sx - 12, 100, sx - 12, 148], fill=GREY, width=1)
d.rectangle([14, 152, 1010, 154], fill=INK)

# ---------- leads ----------
leads = [
    (1, "blast", "Blast beside Kunar school kills 10",
     "110 wounded as a mining explosives depot blew up by an Asadabad school; most victims children",
     "BBC · NPR", "CONFIRMED"),
    (2, "blast", "Airstrike on Myanmar school kills at least 30",
     "Four 500lb bombs hit a school and monastery in Magway during a ceremony, opposition says",
     "Reuters", "REPORTED"),
    (3, "drones", "Moscow claims 1,246 drones downed overnight",
     "Kyiv says it stopped 141 of 162 Russian drones; 462 headed for the capital region",
     "Reuters", "CLAIM"),
]
lx, ly, lw, lh = 14, 160, 324, 196
for i, (n, pic, head, fact, src, tg) in enumerate(leads):
    x = lx + i * (lw + 10)
    d.rectangle([x, ly, x + lw, ly + lh], fill=CARD_BG, outline=INK, width=2)
    PICS[pic](x + 2, ly + 2, lw - 4, 62)
    pin(x + 16, ly + 16, n)
    y = text_block(x + 10, ly + 70, head, font(SERIF_B, 21), lw - 20, INK, leading=24, max_lines=3)
    y = text_block(x + 10, y + 2, fact, font(SANS, 13), lw - 20, (52, 56, 64), leading=16, max_lines=3)
    d.text((x + 10, ly + lh - 24), src, font=font(SANS, 12), fill=GREY)
    tw = int(d.textlength(tg, font=font(SANS_B, 11))) + 12
    tag(x + lw - tw - 8, ly + lh - 25, tg)

# ---------- cards ----------
cards = [
    (4, "ballot", "DPP gains; KMT holds Taipei", "DPP wins 9+ cities; Taichung retaken", "Guardian", "CONFIRMED"),
    (5, "parliament", "Labor out after 12 years", "Coalition wins Victoria; Carroll loses seat", "Guardian", "CONFIRMED"),
    (6, "blast", "Funerals for two MSF guards", "Killed in Israeli strike on Gaza clinic", "AP", "REPORTED"),
    (7, "missile", "Missile bound for Riyadh shot down", "Houthi missile intercepted, coalition says", "AP", "OFFICIAL"),
    (8, "ballot", "Black Friday spend hits $13.1bn", "Record US online total, up 11%: Adobe", "Reuters", "CONFIRMED"),
    (9, "rings", "Africa's first mRNA Ebola trial", "Uganda starts Moderna vaccine study", "Al Jazeera", "CONFIRMED"),
    (10, "oil", "Sea court rejects oil halt bid", "18–3: sovereignty, outside the treaty", "Reuters", "CONFIRMED"),
    (11, "boat", "1,000 rescued off Crete in a day", "Two bodies at Gavdos; 41 rescued", "Reuters", "CONFIRMED"),
    (12, "rotation", "100th Macy's parade marches late", "Storm delayed it two days, a first", "AP", "CONFIRMED"),
    (13, "drones", "Peru helicopter crash kills eight", "Rescue mission in coca region; pilot lived", "BBC", "REPORTED"),
]
cx0, cy0, cw, ch = 14, 364, 192, 96
for i, (n, pic, head, fact, src, tg) in enumerate(cards):
    x = cx0 + (i % 5) * (cw + 8)
    y = cy0 + (i // 5) * (ch + 8)
    d.rectangle([x, y, x + cw, y + ch], fill=CARD_BG, outline=INK, width=1)
    PICS[pic](x + 2, y + 2, 44, ch - 4)
    pin(x + 13, y + 13, n, r=10)
    ty = text_block(x + 50, y + 5, head, font(SANS_B, 12), cw - 56, INK, leading=14, max_lines=3)
    ty = text_block(x + 50, ty + 1, fact, font(SANS, 10), cw - 56, (52, 56, 64), leading=12, max_lines=3)
    d.text((x + 50, y + ch - 17), src, font=font(SANS, 10), fill=GREY)
    tw = int(d.textlength(tg, font=font(SANS_B, 11))) + 12
    tag(x + cw - tw - 5, y + ch - 22, tg)

# ---------- map + timeline + date check ----------
mx, my, mw, mh = 14, 572, 548, 150
d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_BG, outline=INK, width=1)
# rough continent blobs in lon/lat space
blobs = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-65, 50), (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-114, 30), (-124, 40), (-130, 55), (-152, 60)],
    [(-78, 7), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -52), (-74, -40), (-70, -20), (-75, -10), (-80, -3)],
    [(-10, 36), (0, 44), (-2, 49), (5, 53), (10, 57), (18, 56), (24, 59), (30, 60), (28, 66), (18, 69), (8, 63), (5, 60), (0, 52), (-5, 48), (-9, 43)],
    [(-17, 15), (-10, 30), (10, 37), (20, 32), (32, 31), (35, 24), (43, 12), (48, 11), (40, -5), (36, -18), (28, -28), (20, -35), (17, -22), (12, -15), (13, -2), (9, 4), (-8, 5)],
    [(30, 36), (48, 30), (60, 25), (66, 25), (72, 20), (77, 8), (80, 13), (88, 22), (92, 16), (98, 10), (103, 2), (108, 12), (114, 22), (122, 30), (127, 40), (135, 45), (142, 50), (150, 60), (160, 66), (178, 66), (170, 60), (155, 52), (140, 40), (130, 33), (120, 25), (105, 20), (95, 28), (85, 35), (70, 38), (55, 38), (42, 38)],
    [(113, -22), (122, -17), (132, -11), (142, -11), (146, -19), (150, -22), (153, -27), (150, -37), (147, -38), (140, -38), (135, -35), (129, -32), (124, -33), (115, -34)],
]


def proj(lon, lat):
    px = mx + (lon + 180) / 360 * mw
    py = my + (78 - lat) / 135 * mh
    return px, py


for blob in blobs:
    d.polygon([proj(lon, lat) for lon, lat in blob], fill=LAND)
pins = {1: (71.15, 34.87), 2: (94.93, 20.15), 3: (30.52, 50.45), 4: (121.56, 25.03),
        5: (144.96, -37.81), 6: (34.47, 31.5), 7: (46.67, 24.71), 8: (-74.01, 40.71),
        9: (32.46, 0.05), 10: (-59.0, -51.8), 11: (24.81, 35.24), 12: (-62.0, 33.0),
        13: (-75.02, -9.19)}
for n, (lon, lat) in pins.items():
    px, py = proj(lon, lat)
    pin(px, py, n, r=9)
d.text((mx + 6, my + 5), "Pins 1–13 match the pictured stories", font=font(SANS, 11), fill=GREY)

tx = 574
d.rectangle([tx, 572, 1010, 644], fill=CARD_BG, outline=INK, width=1)
d.text((tx + 8, 576), "THE DAY IN UTC", font=font(SANS_B, 13), fill=TEAL_D)
timeline = [
    ("05:30", "Blast beside a Kunar school"),
    ("07:00", "Polls close in Victoria"),
    ("17:30", "M5.0 quake off Los Angeles"),
    ("18:41", "Netanyahu rotation offer"),
]
ty = 592
for t, s in timeline:
    d.text((tx + 8, ty), t, font=font(SANS_B, 12), fill=RED)
    d.text((tx + 52, ty), s, font=font(SANS, 12), fill=INK)
    ty += 12

d.rectangle([tx, 650, 1010, 722], fill=CARD_BG, outline=INK, width=1)
d.text((tx + 8, 654), "DATE CHECK — LEFT OUT, WRONG DAY", font=font(SANS_B, 12), fill=RED)
checks = [
    ("MSF clinic strike (funerals Sat)", "Fri 27 Nov"),
    ("Indonesia M7.7 quake", "Fri 27 Nov"),
    ("OPEC+ output decision", "Sun 29 Nov"),
    ("SpaceX USSF-380 launch", "Sun 29 Nov"),
]
ty = 670
for s, dt in checks:
    d.text((tx + 8, ty), s, font=font(SANS, 12), fill=INK)
    tw = d.textlength(dt, font=font(SANS_B, 12))
    d.text((1010 - 8 - tw, ty), dt, font=font(SANS_B, 12), fill=RED)
    ty += 12

# ---------- briefs ----------
d.text((14, 728), "ALSO ON SATURDAY — 25 MORE STORIES", font=font(SANS_B, 15), fill=TEAL_D)
d.rectangle([14, 748, 1010, 750], fill=INK)
briefs = [
    ("US", "Storms leave 700,000 homes without power", "BBC"),
    ("US", "OpenAI counter-sues Apple over trade secrets", "BBC"),
    ("VE", "Venezuela to repeal law banning opposition figures", "Al Jazeera"),
    ("MX", "At least 29 killed as landslides hit Mexico", "AP"),
    ("AR", "Senate bans gambling ads in 72-vote law", "MercoPress"),
    ("FR", "44,500 march as protest turns fatal in France", "Reuters"),
    ("AL", "Student-led protest turns violent in Albania", "Reuters"),
    ("EU", "EU summit ends with no budget deal", "CNBC"),
    ("GB", "Energy bills to rise 26% in January", "BBC"),
    ("FR", "S&P cuts France outlook to negative", "France 24"),
    ("KW", "Iran and Kuwait blame US for drone deaths", "AP"),
    ("IQ", "Iran urges Iraq to reject US sanctions pressure", "AP"),
    ("PS", "Eight nations urge Palestinian elections", "Reuters"),
    ("UG", "Uganda to pull troops from eastern DR Congo", "AfricaNews"),
    ("NA", "Namibia delays elections to 2028", "Al Jazeera"),
    ("IN", "Karthigai Deepam under court receivers", "PTI"),
    ("TH", "Thailand to ban chemical exports for Myanmar mining", "Reuters"),
    ("JP", "Births rise for first time in 11 years", "Japan Times"),
    ("GL", "Telescope images black hole jet in detail", "Phys.org"),
    ("US", "M5.0 quake shakes Los Angeles at 17:30 UTC", "USGS"),
    ("IL", "Netanyahu offers rival first turn as PM", "CNN"),
    ("DZ", "Algerians elect local councils; 21.9% turnout", "APS"),
    ("PE", "El Niño floods: Piura under water; 400 rescued", "AP"),
    ("GB", "Wales thrash Japan 40–10 in Nations Championship", "Reuters"),
    ("US", "CENTCOM targets vessel breaching Iran blockade", "Reuters"),
]
col_w = 494
for i, (code, text, src) in enumerate(briefs):
    col, row = i // 14, i % 14
    x = 14 + col * (col_w + 8)
    y = 756 + row * 14
    d.text((x, y), code, font=font(SANS_B, 11), fill=RED)
    d.text((x + 24, y), text, font=font(SANS, 11), fill=INK)
    sw = d.textlength(src, font=font(SANS, 10))
    d.text((x + col_w - sw, y), src, font=font(SANS, 10), fill=GREY)

# ---------- footer ----------
d.rectangle([14, 958, 1010, 960], fill=INK)
fy = 964
x = 14
for lab, expl in [("CONFIRMED", "two or more independent outlets"), ("OFFICIAL", "stated by the authority itself"),
                  ("REPORTED", "one named outlet"), ("CLAIM", "one side's account, unverified")]:
    w = tag(x, fy, lab)
    d.text((x + w + 5, fy + 2), expl, font=font(SANS, 11), fill=INK)
    x += w + 5 + int(d.textlength(expl, font=font(SANS, 11))) + 14
d.text((14, 986), "Source policy: named outlets only; every item dated to Saturday 28 November 2026; claims labelled, never merged. Pictures are drawings, not photos.",
       font=font(SANS, 11), fill=GREY)

img.save("entry.png", format="PNG", optimize=True)
print("entry.png written", img.size)
