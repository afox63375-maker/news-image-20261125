#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Wednesday 25 November 2026.

One-page news front page drawn entirely with the Python standard library.
No Pillow, no external packages: the PNG is encoded by hand (zlib + struct)
and every letter is drawn from a small 5x7 bitmap font defined below.

Run:  python3 main.py        -> writes entry.png (1024x1024) into $MAKEFUN_OUTPUT_DIR (default /output)
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
CREAM = (246, 241, 229)
PAPER = (250, 247, 238)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
NAVY2 = (38, 58, 96)
RED = (179, 35, 42)
RED_DK = (140, 22, 30)
GOLD = (201, 162, 39)
GREY = (110, 108, 100)
LGREY = (200, 196, 184)
WHITE = (255, 255, 255)
SKY = (126, 178, 214)
SKY_DK = (70, 120, 165)
SEA = (46, 90, 130)
SAND = (214, 196, 150)
GREEN = (46, 125, 70)
ORANGE = (224, 122, 40)
YELLOW = (240, 200, 60)
DARK = (30, 32, 40)
BROWN = (120, 84, 50)

# ---------------------------------------------------------------- PNG writer
def write_png(path, pix, w, h):
    """pix: bytearray of RGB triples, w*h*3 bytes. Writes a plain PNG."""
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)  # filter: none
        raw += pix[y * stride:(y + 1) * stride]
    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        c += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return c
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += chunk(b"IHDR", ihdr)
    blob += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    blob += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(blob)

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.pix = bytearray(bg * (w * h))

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i:i + 3] = bytes(c)

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.pix[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def hline(self, x0, x1, y, c):
        if x1 < x0:
            x0, x1 = x1, x0
        self.fill(x0, y, x1 - x0 + 1, 1, c)

    def vline(self, x, y0, y1, c):
        if y1 < y0:
            y0, y1 = y1, y0
        self.fill(x, y0, 1, y1 - y0 + 1, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.hline(cx - dx, cx + dx, yy, c)

    def ring(self, cx, cy, r, c, t=1):
        for k in range(t):
            rr = r - k
            for a in range(360):
                import math
                x = cx + int(rr * math.cos(math.radians(a)))
                y = cy + int(rr * math.sin(math.radians(a)))
                self.px(x, y, c)

    def poly(self, pts, c):
        """Scanline fill for a simple polygon [(x,y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(xs[i], xs[i + 1], y, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        self.poly([(x0, y0), (x1, y1), (x2, y2)], c)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 cells; '#' = ink. Written from scratch.
FONT = {
"A": ("01110","10001","10001","11111","10001","10001","10001"),
"B": ("11110","10001","10001","11110","10001","10001","11110"),
"C": ("01110","10001","10000","10000","10000","10001","01110"),
"D": ("11110","10001","10001","10001","10001","10001","11110"),
"E": ("11111","10000","10000","11110","10000","10000","11111"),
"F": ("11111","10000","10000","11110","10000","10000","10000"),
"G": ("01110","10001","10000","10111","10001","10001","01111"),
"H": ("10001","10001","10001","11111","10001","10001","10001"),
"I": ("01110","00100","00100","00100","00100","00100","01110"),
"J": ("00111","00010","00010","00010","00010","10010","01100"),
"K": ("10001","10010","10100","11000","10100","10010","10001"),
"L": ("10000","10000","10000","10000","10000","10000","11111"),
"M": ("10001","11011","10101","10101","10001","10001","10001"),
"N": ("10001","11001","10101","10011","10001","10001","10001"),
"O": ("01110","10001","10001","10001","10001","10001","01110"),
"P": ("11110","10001","10001","11110","10000","10000","10000"),
"Q": ("01110","10001","10001","10001","10101","10010","01101"),
"R": ("11110","10001","10001","11110","10100","10010","10001"),
"S": ("01111","10000","10000","01110","00001","00001","11110"),
"T": ("11111","00100","00100","00100","00100","00100","00100"),
"U": ("10001","10001","10001","10001","10001","10001","01110"),
"V": ("10001","10001","10001","10001","10001","01010","00100"),
"W": ("10001","10001","10001","10101","10101","10101","01010"),
"X": ("10001","10001","01010","00100","01010","10001","10001"),
"Y": ("10001","10001","01010","00100","00100","00100","00100"),
"Z": ("11111","00001","00010","00100","01000","10000","11111"),
"0": ("01110","10001","10011","10101","11001","10001","01110"),
"1": ("00100","01100","00100","00100","00100","00100","01110"),
"2": ("01110","10001","00001","00110","01000","10000","11111"),
"3": ("11111","00010","00100","00010","00001","10001","01110"),
"4": ("00010","00110","01010","10010","11111","00010","00010"),
"5": ("11111","10000","11110","00001","00001","10001","01110"),
"6": ("00110","01000","10000","11110","10001","10001","01110"),
"7": ("11111","00001","00010","00100","01000","01000","01000"),
"8": ("01110","10001","10001","01110","10001","10001","01110"),
"9": ("01110","10001","10001","01111","00001","00010","01100"),
"a": ("00000","00000","01110","00001","01111","10001","01111"),
"b": ("10000","10000","11110","10001","10001","10001","11110"),
"c": ("00000","00000","01110","10001","10000","10001","01110"),
"d": ("00001","00001","01111","10001","10001","10001","01111"),
"e": ("00000","00000","01110","10001","11111","10000","01110"),
"f": ("00110","01001","01000","11110","01000","01000","01000"),
"g": ("00000","01111","10001","10001","01111","00001","01110"),
"h": ("10000","10000","11110","10001","10001","10001","10001"),
"i": ("00100","00000","01100","00100","00100","00100","01110"),
"j": ("00010","00000","00110","00010","00010","10010","01100"),
"k": ("10000","10000","10010","10100","11000","10100","10010"),
"l": ("01100","00100","00100","00100","00100","00100","01110"),
"m": ("00000","00000","11010","10101","10101","10101","10101"),
"n": ("00000","00000","11110","10001","10001","10001","10001"),
"o": ("00000","00000","01110","10001","10001","10001","01110"),
"p": ("00000","11110","10001","10001","11110","10000","10000"),
"q": ("00000","01111","10001","10001","01111","00001","00001"),
"r": ("00000","00000","10110","11001","10000","10000","10000"),
"s": ("00000","00000","01111","10000","01110","00001","11110"),
"t": ("01000","01000","11100","01000","01000","01001","00110"),
"u": ("00000","00000","10001","10001","10001","10011","01101"),
"v": ("00000","00000","10001","10001","10001","01010","00100"),
"w": ("00000","00000","10001","10101","10101","10101","01010"),
"x": ("00000","00000","10001","01010","00100","01010","10001"),
"y": ("00000","00000","10001","10001","01111","00001","01110"),
"z": ("00000","00000","11111","00010","00100","01000","11111"),
" ": ("00000","00000","00000","00000","00000","00000","00000"),
".": ("00000","00000","00000","00000","00000","01100","01100"),
",": ("00000","00000","00000","00000","01100","00100","01000"),
":": ("00000","01100","01100","00000","01100","01100","00000"),
";": ("00000","01100","01100","00000","01100","00100","01000"),
"!": ("00100","00100","00100","00100","00100","00000","00100"),
"?": ("01110","10001","00001","00010","00100","00000","00100"),
"'": ("00100","00100","01000","00000","00000","00000","00000"),
'"': ("01010","01010","01010","00000","00000","00000","00000"),
"-": ("00000","00000","00000","01110","00000","00000","00000"),
"/": ("00001","00010","00010","00100","01000","01000","10000"),
"(": ("00010","00100","01000","01000","01000","00100","00010"),
")": ("01000","00100","00010","00010","00010","00100","01000"),
"&": ("01100","10010","10100","01000","10101","10010","01101"),
"%": ("11001","11010","00010","00100","01000","01011","10011"),
"+": ("00000","00100","00100","11111","00100","00100","00000"),
"$": ("00100","01111","10100","01110","00101","11110","00100"),
"#": ("01010","01010","11111","01010","11111","01010","01010"),
"=": ("00000","00000","11111","00000","11111","00000","00000"),
"_": ("00000","00000","00000","00000","00000","00000","11111"),
"~": ("00000","00000","01001","10110","00000","00000","00000"),
"\u00b0": ("01100","10010","10010","01100","00000","00000","00000"),  # degree
"\u2022": ("00000","00000","01100","01100","01100","00000","00000"),  # bullet
"\u2013": ("00000","00000","00000","11111","00000","00000","00000"),  # en dash
"\u2014": ("00000","00000","00000","11111","00000","00000","00000"),  # em dash
"\u00e9": ("00010","00100","01110","10001","11111","10000","01110"),  # e-acute
"\u00fc": ("00000","10101","10001","10001","10001","10011","01101"),  # u-umlaut
"\u00f6": ("00000","10101","01110","10001","10001","10001","01110"),  # o-umlaut
"\u00e0": ("00100","00010","01110","00001","01111","10001","01111"),  # a-grave
"\u00ed": ("00010","00100","01100","00100","00100","00100","01110"),  # i-acute
"\u00e7": ("00000","00000","01110","10001","10000","10001","01110"),  # c-cedilla (approx)
"\u00f1": ("00000","01010","10101","11110","10001","10001","10001"),  # n-tilde
"\u2019": ("00100","00100","01000","00000","00000","00000","00000"),  # right quote
"\u201c": ("01010","01010","00100","00000","00000","00000","00000"),
"\u201d": ("01010","01010","00100","00000","00000","00000","00000"),
"\u2018": ("00100","00100","01000","00000","00000","00000","00000"),
}

def text_w(s, sc=1):
    return len(s) * 6 * sc - sc

def draw_text(cv, x, y, s, color, sc=1, align="left"):
    if align == "center":
        x -= text_w(s, sc) // 2
    elif align == "right":
        x -= text_w(s, sc)
    for ch in s:
        g = FONT.get(ch, FONT["?"])
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == "1":
                    if sc == 1:
                        cv.px(x + c, y + r, color)
                    else:
                        cv.fill(x + c * sc, y + r * sc, sc, sc, color)
        x += 6 * sc
    return x

def wrap_lines(s, max_w, sc=1):
    """Greedy word wrap to pixel width max_w."""
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(trial, sc) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_para(cv, x, y, w, s, color, sc=1, leading=None, max_lines=None):
    ld = leading if leading is not None else 7 * sc + 3
    lines = wrap_lines(s, w, sc)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw_text(cv, x, y, ln, color, sc)
        y += ld
    return y

# ---------------------------------------------------------------- extra glyph
FONT["\u00a3"] = ("00110", "01000", "01000", "11110", "01000", "01000", "01110")  # pound sign

# ---------------------------------------------------------------- story data
# n, region, place, headline, body, source, lon, lat, pin dx, pin dy, scene
STORIES = [
(1, "AMERICAS", "WASHINGTON", "US tariffs up to 20% hit 14 economies",
 "Washington lifts duties on goods from 14 economies in its widest tariff move yet; exporters brace for retaliation.",
 "Reuters", -74, 41, -5, 0, "tariffs"),
(2, "ASIA-PACIFIC", "JIUQUAN", "Shenzhou-24 docks at Tiangong",
 "China's Shenzhou-24 docks with the Tiangong station; Pakistani pilot Muhammad Zeeshan Ali is the first foreign astronaut aboard.",
 "Reuters", 100, 41, 0, 0, "space"),
(3, "MIDDLE EAST", "RIYADH", "Houthi strike hits Riyadh's tallest tower",
 "A Houthi strike hits Riyadh's tallest tower; 11 people are wounded, including two Indians.",
 "Reuters, MEA", 47, 25, 0, 0, "tower"),
(4, "EUROPE", "LONDON", "UK energy cap up 26% to \u00a32,166",
 "Ofgem lifts the price cap from January; household bills rise sharply into winter.", "Reuters", -0.1, 51.5, -8, 0, "ofgem"),
(5, "ASIA-PACIFIC", "BOGOR", "9 dead, 17 trapped in flooded Java gold mine",
 "A gold mine floods near Bogor, West Java; nine miners are dead and 17 are believed trapped.", "AP", 107, -6.5, 0, 0, "mine"),
(6, "ASIA-PACIFIC", "SEOUL", "Kospi slides 6.2% on AI doubts",
 "Seoul's Kospi falls 6.2% to 4,697.51; Samsung drops 9.9% and SK Hynix 11.1%.", "AP", 127, 37.5, 6, 0, "kospi"),
(7, "ASIA-PACIFIC", "DHAKA", "Dhaka raises garment wage 36%",
 "Bangladesh lifts the garment minimum wage 36% to 17,000 taka, about $139 a month.", "Reuters", 90, 24, 0, 0, "wage"),
(8, "ASIA-PACIFIC", "SHENZHEN", "Huawei convicted on trade secrets",
 "A US jury convicts Huawei of trade-secret theft and sanctions breaches; racketeering charges fail.", "Reuters", 114, 22, -7, 0, "huawei"),
(9, "AFRICA", "CAIRO", "30 killed in Cairo ring-road fuel fire",
 "A fuel fire on Cairo's ring road kills 30 people.", "Reuters", 31, 30, -6, 0, "cairo"),
(10, "MIDDLE EAST", "GAZA", "Israeli strike kills senior Hamas official",
 "An Israeli strike in Gaza kills a senior Hamas security official and his family.", "Reuters", 34, 31, 6, 0, "gaza"),
(11, "AFRICA", "BLUE NILE", "RSF drones kill 19 in Blue Nile",
 "RSF drone strikes kill 19 people in Sudan's Blue Nile state.", "Reuters", 34, 11, 0, 0, "sudan"),
(12, "MIDDLE EAST", "JERUSALEM", "Drop of Netanyahu bribery case urged",
 "Prosecutors are urged to drop the bribery case against Benjamin Netanyahu.", "Reuters", 35, 32, -6, 0, "court"),
(13, "EUROPE", "POLAND", "Poland sets no-fly zone by Ukraine border",
 "Poland declares a no-fly zone near its border with Ukraine.", "Reuters", 23, 52, 0, 0, "poland"),
(14, "AMERICAS", "CARTAGENA", "Colombia: hostage rescue in Cartagena", "", "Reuters", -75, 10, 0, 0, ""),
(15, "AMERICAS", "VILLAVICENCIO", "Colombia: car bomb injures 23", "", "Reuters", -73, 4, 0, 0, ""),
(16, "ASIA-PACIFIC", "PYONGYANG", "North Korea expels Swiss diplomat", "", "Reuters", 126, 39, -6, 0, ""),
(17, "AMERICAS", "IOWA", "US Army detonates lead-azide stockpile", "", "Reuters", -93, 42, 0, 0, ""),
(18, "ASIA-PACIFIC", "SHANGHAI", "China probes party chief Chen Jining", "", "Reuters", 121, 31, 0, 0, ""),
(19, "EUROPE", "KYIV", "Ukraine needs 115bn euros for 2027", "", "Reuters", 31, 50, 0, 0, ""),
(20, "EUROPE", "MOSCOW", "Leak counts 490,334 Russian soldiers dead", "", "Reuters", 37, 56, 0, 0, ""),
(21, "AMERICAS", "WASHINGTON", "DOJ charges 800+ in 400 anti-scam cases", "", "Reuters", -77, 39, 0, 7, ""),
(22, "AMERICAS", "MISSISSIPPI", "Cessna crash off Mississippi kills 6", "", "Reuters", -89, 30, 0, 0, ""),
(23, "ASIA-PACIFIC", "HONIARA", "Australia signs Solomons security treaty", "", "Reuters", 160, -9, 0, 0, ""),
(24, "AFRICA", "DAKAR", "CAS reinstates Senegal as AFCON champions", "", "Reuters", -17, 15, 0, 0, ""),
(25, "ASIA-PACIFIC", "HONG KONG", "Hong Kong fire disaster, one year on", "", "Reuters", 114, 22, 7, 0, ""),
(26, "AMERICAS", "WASHINGTON", "Trump: Iran war funding to January", "", "Reuters", -77, 39, 0, -9, ""),
(27, "WORLD", "LONDON", "UK watchdog warns on AI; Meta adapts Muse", "", "Reuters", -0.1, 51.5, 8, 0, ""),
(28, "WORLD", "SANTA CLARA", "Nvidia: Jensen Huang apologises", "", "Reuters", -122, 37, -6, 0, ""),
(29, "AFRICA", "BUNIA", "Lubanga rebels halt advance on Bunia", "", "Reuters", 30, 2, 0, 0, ""),
(30, "AFRICA", "BENGHAZI", "Ukraine hits ship; two Libyan officers die", "", "Reuters", 20, 32, 0, 0, ""),
(31, "EUROPE", "POLAND-LATVIA", "ECHR calls pushbacks inhumane", "", "ECHR", 24, 56, 0, 0, ""),
(32, "WORLD", "GENEVA", "HIV funding falls 18%", "", "UNAIDS", 6, 46, -6, 0, ""),
(33, "AFRICA", "KOLWEZI", "Congo cobalt export halt from 30 Nov", "", "Reuters", 25, -10, 0, 0, ""),
(34, "EUROPE", "TURIN", "Tennis: Sinner has knee surgery", "", "Reuters", 8, 45, 6, 0, ""),
(35, "AMERICAS", "LOS ANGELES", "NBA: Lakers beat Jazz; Doncic scores 28", "", "Reuters", -118, 34, 6, 0, ""),
(36, "MIDDLE EAST", "HORMUZ", "Iran claims downing of US MQ-9 drone", "", "Reuters", 57, 26, 0, 0, ""),
(37, "MIDDLE EAST", "TEHRAN", "US tells citizens to leave Iran", "", "Reuters", 51, 36, 0, 0, ""),
(38, "EUROPE", "BAGHDAD", "Iraq court puts federal troops at borders", "", "Reuters", 44, 33, 0, 0, ""),
]

REGION_COLORS = {
    "EUROPE": (52, 96, 160), "MIDDLE EAST": (179, 35, 42),
    "AMERICAS": (46, 125, 70), "ASIA-PACIFIC": (196, 138, 20),
    "AFRICA": (128, 84, 160), "WORLD": (70, 70, 70),
}
REGION_COUNTS = [("EUROPE", 6), ("MIDDLE EAST", 7), ("AMERICAS", 7),
                 ("ASIA-PACIFIC", 9), ("AFRICA", 6), ("WORLD", 3)]

# ---------------------------------------------------------------- scene painters
def _stars(cv, x, y, w, h, n=26, seed=7):
    import random
    rnd = random.Random(seed)
    for _ in range(n):
        cv.px(x + rnd.randrange(w), y + rnd.randrange(h), WHITE)

def _flame(cv, x, y, s):
    cv.tri(x, y, x - s, y + 2 * s, x + s, y + 2 * s, ORANGE)
    cv.tri(x, y + s, x - s // 2, y + 2 * s, x + s // 2, y + 2 * s, YELLOW)

def scene_tariffs(cv, x, y, w, h):
    cv.fill(x, y, w, h, (214, 226, 232))
    cv.fill(x, y + h - 26, w, 26, SEA)
    cv.fill(x, y + h - 30, w, 4, (30, 40, 55))
    # container ship
    sx, sy = x + 18, y + h - 52
    cv.fill(sx, sy + 12, 150, 14, (30, 40, 55))
    for i, c in enumerate([(179, 35, 42), (52, 96, 160), (240, 200, 60), (46, 125, 70)]):
        cv.fill(sx + 8 + i * 34, sy, 30, 12, c)
    cv.fill(sx + 142, sy - 8, 4, 20, (30, 40, 55))
    # rising tariff bars
    bx = x + w - 118
    vals = [14, 26, 40, 58, 82]
    for i, v in enumerate(vals):
        bh = v * 52 // 100
        cv.fill(bx + i * 22, y + h - 34 - bh, 16, bh, RED if i == 4 else NAVY2)
    draw_text(cv, bx + 66, y + 8, "20%", RED, 3)
    draw_text(cv, x + 14, y + 8, "TARIFFS", INK, 2)

def scene_space(cv, x, y, w, h):
    cv.fill(x, y, w, h, (12, 18, 38))
    _stars(cv, x, y, w, h - 30, 30, 11)
    # Earth disc, kept fully inside the panel (centre y+78, r=24: spans
    # y+54..y+102 of a 104px panel) so it never covers the headline/body
    # below the panel or the mini-card row underneath.
    cv.disc(x + w // 2, y + 78, 24, (52, 96, 160))
    cv.disc(x + w // 2, y + 78, 18, (70, 120, 165))
    # station: core + modules + panels
    cy = y + 44
    cv.fill(x + 40, cy - 8, 150, 16, (200, 204, 210))
    cv.fill(x + 40, cy - 8, 26, 16, (150, 156, 164))
    cv.fill(x + 190, cy - 12, 46, 24, (220, 224, 230))
    cv.fill(x + 236, cy - 5, 30, 10, (220, 224, 230))
    cv.fill(x + 60, cy - 30, 90, 8, (52, 96, 160))
    cv.fill(x + 60, cy + 22, 90, 8, (52, 96, 160))
    cv.fill(x + 150, cy - 30, 14, 8, (240, 200, 60))
    # approaching capsule
    cx = x + w - 52
    cv.tri(cx, cy + 4, cx + 26, cy + 12, cx, cy + 20, (230, 232, 236))
    cv.fill(cx - 4, cy + 4, 6, 16, (179, 35, 42))
    draw_text(cv, x + 14, y + 6, "TIANGONG", WHITE, 2)

def scene_tower(cv, x, y, w, h):
    cv.fill(x, y, w, h, (64, 34, 26))
    cv.fill(x, y + h - 34, w, 34, (24, 20, 22))
    for i in range(6):
        bx = x + 12 + i * 52
        bh = 26 + (i * 13) % 40
        cv.fill(bx, y + h - 34 - bh, 34, bh, (40, 32, 34))
        for wy in range(3):
            cv.fill(bx + 6 + wy * 10, y + h - 30 - bh + 6, 4, 5, YELLOW)
    # tallest tower centre
    tx = x + w // 2 - 16
    cv.fill(tx, y + 18, 32, h - 52, (58, 46, 48))
    cv.fill(tx - 4, y + 10, 40, 10, (70, 56, 58))
    cv.tri(tx + 16, y + 2, tx + 8, y + 12, tx + 24, y + 12, (90, 76, 78))
    _flame(cv, tx + 6, y + 26, 7)
    _flame(cv, tx + 26, y + 34, 6)
    cv.disc(tx + 16, y + 22, 12, (120, 120, 120))
    draw_text(cv, x + 14, y + 6, "RIYADH", WHITE, 2)

def scene_ofgem(cv, x, y, w, h):
    cv.fill(x, y, w, h, (232, 222, 196))
    cv.tri(x + 30, y + 8, x + 8, y + 30, x + 52, y + 30, BROWN)
    cv.fill(x + 14, y + 30, 32, 22, (250, 247, 238))
    cv.fill(x + 26, y + 40, 8, 12, NAVY)
    cv.tri(x + 66, y + 12, x + 56, y + 30, x + 66, y + 30, YELLOW)
    cv.tri(x + 62, y + 26, x + 72, y + 26, x + 62, y + 44, YELLOW)
    cv.disc(x + w - 30, y + h - 20, 14, WHITE)
    cv.ring(x + w - 30, y + h - 20, 14, INK)
    cv.line(x + w - 30, y + h - 20, x + w - 21, y + h - 28, RED)
    draw_text(cv, x + w - 48, y + 4, "\u00a32,166", RED, 1)

def scene_mine(cv, x, y, w, h):
    cv.fill(x, y, w, h, (196, 178, 138))
    cv.poly([(x, y + h), (x, y + 26), (x + w // 2, y + 6), (x + w, y + 26), (x + w, y + h)], (110, 140, 80))
    cv.fill(x + w // 2 - 18, y + h - 34, 36, 34, (30, 26, 24))
    cv.tri(x + w // 2 - 18, y + h - 34, x + w // 2 + 18, y + h - 34, x + w // 2, y + h - 48, (60, 48, 38))
    cv.fill(x, y + h - 14, w, 14, (70, 120, 165))
    cv.fill(x, y + h - 18, w, 3, (126, 178, 214))
    cv.disc(x + 26, y + h - 26, 7, YELLOW)
    cv.fill(x + 22, y + h - 20, 8, 3, YELLOW)

def scene_kospi(cv, x, y, w, h):
    cv.fill(x, y, w, h, (24, 26, 34))
    pts = [(x + 10, y + 14), (x + 50, y + 22), (x + 90, y + 18), (x + 130, y + 38), (x + 170, y + h - 14)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED)
        cv.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0], pts[i + 1][1] + 1, RED)
    cv.tri(pts[-1][0] - 4, pts[-1][1] - 8, pts[-1][0] + 6, pts[-1][1] - 2, pts[-1][0] - 4, pts[-1][1] + 2, RED)
    cv.fill(x + w - 46, y + 8, 38, 26, (52, 96, 160))
    for k in range(4):
        cv.fill(x + w - 46, y + 12 + k * 6, 4, 2, (200, 204, 210))
        cv.fill(x + w - 12, y + 12 + k * 6, 4, 2, (200, 204, 210))
    draw_text(cv, x + 24, y + 6, "-6.2%", RED, 2)

def scene_wage(cv, x, y, w, h):
    cv.fill(x, y, w, h, (222, 210, 180))
    cv.fill(x + 8, y + 22, w - 16, h - 26, (180, 170, 150))
    for i in range(4):
        cv.tri(x + 14 + i * 44, y + 22, x + 36 + i * 44, y + 22, x + 25 + i * 44, y + 10, (120, 110, 92))
    cv.fill(x + 20, y + 40, 40, 12, GREEN)
    draw_text(cv, x + 22, y + 42, "17,000", WHITE, 1)
    cv.fill(x + w - 70, y + 34, 52, 16, (240, 238, 230))
    cv.fill(x + w - 66, y + 38, 20, 3, INK)
    cv.fill(x + w - 66, y + 44, 30, 3, INK)
    draw_text(cv, x + 24, y + 4, "+36%", RED, 2)

def scene_huawei(cv, x, y, w, h):
    cv.fill(x, y, w, h, (36, 40, 52))
    cv.fill(x + w // 2 - 26, y + 8, 52, h - 16, (16, 18, 24))
    cv.fill(x + w // 2 - 20, y + 14, 40, h - 28, (70, 120, 165))
    cv.disc(x + w // 2, y + h // 2, 9, WHITE)
    cv.disc(x + w // 2, y + h // 2, 5, RED)
    cv.fill(x + 12, y + h - 16, 44, 5, BROWN)
    cv.fill(x + 30, y + h - 30, 8, 14, BROWN)
    cv.fill(x + 24, y + h - 36, 20, 8, BROWN)
    draw_text(cv, x + w - 74, y + 4, "GUILTY", RED, 2)

def scene_cairo(cv, x, y, w, h):
    cv.fill(x, y, w, h, (30, 28, 34))
    cv.fill(x, y + h - 18, w, 18, (52, 50, 54))
    cv.fill(x, y + h - 12, w, 2, YELLOW)
    cv.fill(x + 20, y + h - 40, 90, 18, (120, 124, 130))
    cv.disc(x + 65, y + h - 40, 10, (140, 144, 150))
    cv.fill(x + 112, y + h - 44, 34, 22, (179, 35, 42))
    cv.disc(x + 34, y + h - 18, 7, INK)
    cv.disc(x + 128, y + h - 18, 7, INK)
    _flame(cv, x + 60, y + h - 58, 9)
    _flame(cv, x + 84, y + h - 52, 7)
    cv.disc(x + 72, y + 12, 14, (120, 120, 120))

def scene_gaza(cv, x, y, w, h):
    cv.fill(x, y, w, h, (216, 178, 130))
    for i, bh in enumerate([30, 44, 26, 38]):
        cv.fill(x + 10 + i * 46, y + h - 20 - bh, 34, bh, (90, 76, 66))
    cv.disc(x + w - 40, y + 18, 16, (110, 110, 110))
    cv.disc(x + w - 30, y + 30, 20, (120, 120, 120))
    cv.fill(x, y + h - 20, w, 20, (60, 54, 50))
    cv.fill(x + 14, y + h - 32, 40, 12, WHITE)
    cv.fill(x + 26, y + h - 30, 4, 8, RED)
    cv.fill(x + 22, y + h - 28, 12, 4, RED)

def scene_sudan(cv, x, y, w, h):
    cv.fill(x, y, w, h, (224, 196, 140))
    cv.disc(x + w - 30, y + 16, 12, (240, 200, 60))
    cv.fill(x, y + h - 16, w, 16, (196, 164, 110))
    cx, cy = x + w // 2, y + h // 2 - 4
    cv.fill(cx - 16, cy - 4, 32, 8, (40, 42, 48))
    for dx in (-18, 18):
        cv.fill(cx + dx - 8, cy - 8, 16, 3, (40, 42, 48))
        cv.disc(cx + dx, cy - 6, 3, (40, 42, 48))
    cv.fill(cx - 3, cy + 4, 6, 8, (40, 42, 48))

def scene_court(cv, x, y, w, h):
    cv.fill(x, y, w, h, (226, 220, 204))
    cv.tri(x + 20, y + 8, x + 8, y + 24, x + w - 20, y + 24, (180, 172, 150))
    cv.fill(x + 8, y + 24, w - 16, 4, (160, 152, 130))
    for i in range(4):
        cv.fill(x + 16 + i * 42, y + 28, 10, h - 40, (240, 238, 230))
    cv.fill(x + 8, y + h - 12, w - 16, 6, (160, 152, 130))
    cv.fill(x + w - 46, y + h - 22, 34, 4, BROWN)
    cv.fill(x + w - 32, y + h - 32, 6, 10, BROWN)
    cv.fill(x + w - 38, y + h - 38, 18, 7, BROWN)

def scene_poland(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    cv.fill(x, y + h - 20, w, 20, (110, 140, 80))
    for i in range(8):
        cv.fill(x + 8 + i * 24, y + h - 34, 3, 16, (90, 90, 90))
    cv.line(x, y + h - 30, x + w, y + h - 30, (90, 90, 90))
    cx, cy = x + w // 2, y + 22
    cv.tri(cx - 34, cy, cx + 30, cy - 6, cx + 30, cy + 6, (120, 124, 130))
    cv.tri(cx + 28, cy - 10, cx + 40, cy - 4, cx + 28, cy + 2, (120, 124, 130))
    cv.tri(cx - 10, cy + 4, cx + 6, cy + 12, cx + 2, cy + 2, (120, 124, 130))
    cv.fill(x + 10, y + 8, 66, 16, RED)
    draw_text(cv, x + 13, y + 11, "NO-FLY", WHITE, 1)

SCENES = {"tariffs": scene_tariffs, "space": scene_space, "tower": scene_tower,
          "ofgem": scene_ofgem, "mine": scene_mine, "kospi": scene_kospi,
          "wage": scene_wage, "huawei": scene_huawei, "cairo": scene_cairo,
          "gaza": scene_gaza, "sudan": scene_sudan, "court": scene_court,
          "poland": scene_poland}

# ---------------------------------------------------------------- dotted world map
LAND_BOXES = [
    (-168, 15, -95, 70), (-95, 40, -55, 70), (-125, 30, -95, 49),
    (-100, 22, -80, 36), (-85, 15, -78, 23), (-55, 60, -20, 80),
    (-78, 10, -50, -5), (-70, -5, -40, -35), (-72, -35, -55, -55),
    (-11, 36, 30, 70), (30, 45, 45, 70), (20, 58, 32, 70),
    (-18, 15, 35, 35), (-18, -35, 35, 15), (35, 0, 51, 15),
    (35, 12, 60, 42), (60, 25, 90, 50), (68, 8, 89, 35),
    (95, 5, 105, 28), (90, 20, 122, 53), (45, 50, 180, 75),
    (122, 40, 180, 65), (95, -10, 141, 5), (130, 31, 145, 45),
    (113, -40, 154, -11), (166, -47, 178, -34),
]

def on_land(lon, lat):
    for a, b, c, d in LAND_BOXES:
        if a <= lon <= c and b <= lat <= d:
            return True
    return False

def draw_map(cv, x, y, w, h):
    lon0, lon1, lat0, lat1 = -180, 180, 78, -58
    lon = lon0
    while lon <= lon1:
        lat = lat0
        while lat >= lat1:
            if on_land(lon, lat):
                px = x + int((lon - lon0) / (lon1 - lon0) * w)
                py = y + int((lat0 - lat) / (lat0 - lat1) * h)
                cv.fill(px - 1, py - 1, 2, 2, (176, 150, 100))
            lat -= 2.5
        lon += 3.0
    for s in STORIES:
        _, _, _, _, _, _, slon, slat, dx, dy, _ = s
        px = x + int((slon - lon0) / (lon1 - lon0) * w) + dx
        py = y + int((lat0 - slat) / (lat0 - lat1) * h) + dy
        cv.disc(px, py, 7, RED)
        cv.ring(px, py, 7, WHITE)
        draw_text(cv, px, py - 3, str(s[0]), WHITE, 1, align="center")

# ---------------------------------------------------------------- page build
def build():
    cv = Canvas(W, H, CREAM)
    mx = 14
    cw = W - 2 * mx  # 996

    # top bar
    cv.fill(0, 0, W, 24, NAVY)
    draw_text(cv, mx, 8, "THE WORLD IN ONE DAY", GOLD, 1)
    draw_text(cv, W - mx, 8, "38 STORIES  \u2022  6 REGIONS  \u2022  EVERY ONE DATED WEDNESDAY 25 NOVEMBER 2026", WHITE, 1, align="right")

    # giant date
    draw_text(cv, W // 2, 30, "Wednesday 25 November 2026", INK, 6, align="center")
    draw_text(cv, W // 2, 82, "US tariffs up to 20% on 14 economies  \u2022  Shenzhou-24 docks  \u2022  Houthi strike on Riyadh tower", RED, 1, align="center")

    # stat strip
    stats = [("\u00a32,166", "new UK energy price cap"), ("490,334", "Russian soldiers dead, leaked data"),
             ("+36%", "Dhaka garment wage rise"), ("-6.2%", "Kospi fall on AI doubts"),
             ("800+", "in US anti-scam sweep"), ("17", "miners trapped in Bogor")]
    sx, sw = mx, cw // 6
    for i, (big, small) in enumerate(stats):
        x0 = sx + i * sw
        draw_text(cv, x0 + 4, 100, big, RED, 3)
        draw_para(cv, x0 + 4, 126, sw - 8, small, INK, 1, leading=10, max_lines=2)
        if i:
            cv.vline(x0, 100, 138, LGREY)
    cv.hline(mx, W - mx, 144, INK)

    # regional count bar
    bx, bw = mx, cw // 6
    for i, (name, n) in enumerate(REGION_COUNTS):
        x0 = bx + i * bw
        cv.fill(x0, 148, bw - 2, 16, REGION_COLORS[name])
        draw_text(cv, x0 + bw // 2, 152, "%s %d" % (name, n), WHITE, 1, align="center")

    # weather strip
    wy = 168
    draw_text(cv, mx, wy + 3, "WEDNESDAY WEATHER", INK, 1)
    cities = [("BEIJING", "3/10\u00b0C", "fine"), ("CAIRO", "16/25\u00b0C", "fine"),
              ("LONDON", "2/6\u00b0C", "cloudy"), ("RIYADH", "17/28\u00b0C", "clear"),
              ("DHAKA", "18/29\u00b0C", "sunny")]
    cx = mx + 150
    for name, tmp, cond in cities:
        draw_text(cv, cx, wy + 3, name, INK, 1)
        draw_text(cv, cx + 62, wy + 3, tmp, RED, 1)
        draw_text(cv, cx + 118, wy + 3, cond, GREY, 1)
        cx += 168
    cv.hline(mx, W - mx, 186, INK)

    # three lead panels
    lw = (cw - 16) // 3
    ly = 192
    for i, s in enumerate(STORIES[:3]):
        x0 = mx + i * (lw + 8)
        tag = "%s: %s" % (s[2], s[10].upper()) if s[10] else s[2]
        SCENES[s[10]](cv, x0, ly, lw, 104)
        cv.fill(x0, ly, 10, 104, RED)
        draw_text(cv, x0 + 2, ly + 2, str(s[0]), WHITE, 1)
        yy = ly + 110
        draw_text(cv, x0, yy, "%d  %s \u2022 %s" % (s[0], s[2], s[1]), RED, 1)
        yy = draw_para(cv, x0, yy + 12, lw, s[3], INK, 2, leading=17, max_lines=3)
        draw_para(cv, x0, yy + 2, lw, s[4] + " (%s)" % s[5], INK, 1, leading=10, max_lines=3)
    cv.hline(mx, W - mx, 372, INK)

    # ten mini cards, two rows of five
    mw2 = (cw - 4 * 8) // 5
    for row in range(2):
        for col in range(5):
            s = STORIES[3 + row * 5 + col]
            x0 = mx + col * (mw2 + 8)
            y0 = 380 + row * 122
            SCENES[s[10]](cv, x0, y0, mw2, 58)
            cv.fill(x0, y0, 18, 12, RED)
            draw_text(cv, x0 + 2, y0 + 2, str(s[0]), WHITE, 1)
            yy = y0 + 62
            draw_text(cv, x0, yy, "%s \u2022 %s" % (s[2], s[1]), RED, 1)
            yy = draw_para(cv, x0, yy + 11, mw2, s[3], INK, 1, leading=10, max_lines=2)
            draw_para(cv, x0, yy + 1, mw2, s[4] + " (%s)" % s[5], GREY, 1, leading=9, max_lines=2)
    cv.hline(mx, W - mx, 624, INK)

    # map + index
    draw_text(cv, mx, 632, "WHERE IT HAPPENED", INK, 2)
    draw_text(cv, mx + 250, 634, "pins match story numbers", GREY, 1)
    draw_text(cv, 458, 632, "ALSO ON WEDNESDAY 25 NOVEMBER \u2014 25 MORE STORIES", INK, 2)
    draw_map(cv, mx, 656, 434, 276)
    col_x = [458, 736]
    for k, s in enumerate(STORIES[13:]):
        cxi = col_x[k // 13]
        yy = 656 + (k % 13) * 21
        draw_text(cv, cxi, yy, str(s[0]), RED, 1)
        draw_text(cv, cxi + 20, yy, s[3], INK, 1)
        draw_text(cv, cxi + 20, yy + 9, "(%s)" % s[5], GREY, 1)
    cv.hline(mx, W - mx, 938, INK)

    # date check
    cv.frame(mx, 944, cw, 40, RED, 2)
    draw_text(cv, mx + 8, 950, "DATE CHECK", RED, 1)
    draw_para(cv, mx + 96, 949, cw - 104,
              "Wires read up to 07:30 UTC, Thursday 26 November 2026; every story here was reported or still developing on Wednesday 25 November in at least one time zone. Left out as other days' news: the COP31 talks (22 Nov), the Peru quake (20 Nov) and the Shenzhen summit (19 Nov).",
              INK, 1, leading=10, max_lines=3)

    # sources + footer
    draw_text(cv, mx, 990, "Sources: Reuters, AP, MEA, UNAIDS, ECHR, CAS. Every story names its outlet. Pictures and map: original, drawn in code.", GREY, 1)
    cv.fill(0, 1002, W, 22, NAVY)
    draw_text(cv, mx, 1009, "THE WORLD IN ONE DAY", GOLD, 1)
    draw_text(cv, W - mx, 1009, "WEDNESDAY 25 NOVEMBER 2026  \u2022  ONE PAGE", WHITE, 1, align="right")
    return cv

def main():
    cv = build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = os.path.join(out_dir, "entry.png")
    write_png(out, cv.pix, W, H)
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))

if __name__ == "__main__":
    main()
