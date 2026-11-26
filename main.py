#!/usr/bin/env python3
"""news-image-20261126: one image summing up Thursday 26 November 2026.

Pure-stdlib renderer: draws the whole front page in code (no image files,
no network) and writes entry.png. Single-image concept: one big hero scene
of the day's biggest story, a big readable date, a limited palette, six
dated story rows, a UTC timeline strip and a DATE CHECK strip that names
what was left out on purpose.

News pool (all first reported 26 Nov 2026 UTC, verified 26 Nov ~10:00 UTC):
  hero  - Houthi missile/drone attacks on Saudi Arabia; coalition intercepts
          missiles aimed at Riyadh; blast hits Sanaa (first reported 00:00 UTC)
  rows  - US proposes new tariffs on 14 partners incl. China, EU, Japan, India
        - US tells citizens to leave Iran as war fears grow
        - Ukraine hits Savasleyka airbase: 3 MiG-31, 2 Su-34 damaged
        - Kim orders wider deployment of tactical nuclear weapons (KCNA)
        - EU leaders clash over a 45bn euro loan for Ukraine in Brussels
        - Houthi strikes target Saudi ports and Ras Tanura refinery (REPORTED)
  also  - 13 miners trapped in flooded Bogor mine; Puerto Rico axes Luma 5-4;
          FCC clears SpaceX 1m satellites; 76 hostages freed in Colombia;
          Andy Taylor dies at 65
  left out on purpose (DATE CHECK): Cairo tanker fire, 31 killed, happened
  Wed 25 Nov evening; Iran strikes on US bases in Bahrain, Sat 21 Nov;
  Spain votes Sun 29 Nov.
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 241, 227)
INK = (16, 24, 38)
NAVY = (11, 22, 38)
NAVY2 = (30, 52, 82)
SKY_TOP = (8, 16, 30)
RED = (179, 39, 30)
AMBER = (232, 163, 61)
GOLD = (240, 196, 90)
TEAL = (31, 111, 107)
TEAL_DARK = (13, 42, 48)
CREAM = (247, 241, 227)
MUTED = (168, 176, 186)
GREY_LINE = (203, 196, 178)
DARK_SIL = (16, 28, 44)
SMOKE = (52, 58, 66)
PALE = (235, 230, 200)

# Hero scene: Gulf night (variant B, tariffs ship, was compared and rejected:
# the Gulf missile escalation is the day's most consequential story and
# reads instantly as breaking news; tariffs still lead story row 1).

# ---------------------------------------------------------------- 5x7 font
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "\u00b7": ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        base = (yy * W + x) * 3
        for xx in range(w):
            i = base + xx * 3
            buf[i] = c[0]
            buf[i + 1] = c[1]
            buf[i + 2] = c[2]


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5) if abs(yy - cy) <= r else 0
        for xx in range(cx - dx, cx + dx + 1):
            px(xx, yy, c)


def ring(cx, cy, r, c):
    for a in range(360):
        import math
        px(int(cx + r * math.cos(math.radians(a))),
           int(cy + r * math.sin(math.radians(a))), c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def thick_line(x0, y0, x1, y1, c, w=2):
    for k in range(-(w // 2), w // 2 + 1):
        line(x0 + k, y0, x1 + k, y1, c)


def poly(points, c):
    # scanline fill for a simple polygon
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                px(x, y, c)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def text(s, x, y, scale, c):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                if g[row][col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx - x


def text_w(s, scale):
    return len(s) * 6 * scale


def center_text(s, y, scale, c):
    text(s, (W - text_w(s, scale)) // 2, y, scale, c)


# ---------------------------------------------------------------- hero A: Gulf
def draw_hero_gulf():
    # night sky, banded gradient
    for y in range(124, 446, 4):
        t = (y - 124) / 322.0
        rect(0, y, W, 4, lerp(SKY_TOP, NAVY2, t))
    # stars: fixed LCG, deterministic
    s = 12345
    for _ in range(110):
        s = (s * 1103515245 + 12345) & 0x7FFFFFFF
        sx = 30 + s % 964
        s = (s * 1103515245 + 12345) & 0x7FFFFFFF
        sy = 132 + s % 250
        px(sx, sy, PALE)
        if s % 5 == 0:
            px(sx + 1, sy, PALE)
    # moon
    circle(878, 182, 34, PALE)
    ring(878, 182, 40, (120, 128, 140))
    # searchlight beams
    line(150, 445, 118, 200, (150, 160, 175))
    line(152, 445, 122, 200, (150, 160, 175))
    line(905, 445, 928, 210, (150, 160, 175))
    line(907, 445, 932, 210, (150, 160, 175))
    # refinery / port skyline silhouettes
    rect(0, 440, W, 8, DARK_SIL)
    # storage tanks with domes
    for (tx, tw, th) in [(110, 76, 46), (205, 86, 56), (700, 92, 50), (812, 64, 40)]:
        rect(tx, 445 - th, tw, th, DARK_SIL)
        circle(tx + tw // 2, 445 - th, tw // 2, DARK_SIL)
    # towers
    rect(322, 352, 14, 93, DARK_SIL)
    rect(352, 372, 10, 73, DARK_SIL)
    rect(318, 380, 48, 5, DARK_SIL)
    rect(620, 356, 16, 89, DARK_SIL)
    rect(662, 382, 10, 63, DARK_SIL)
    rect(616, 384, 58, 5, DARK_SIL)
    # flare stack + flame
    rect(560, 330, 10, 115, DARK_SIL)
    circle(565, 322, 10, AMBER)
    circle(565, 326, 6, GOLD)
    # crane
    rect(880, 362, 8, 83, DARK_SIL)
    rect(852, 360, 128, 6, DARK_SIL)
    line(950, 366, 950, 400, DARK_SIL)
    rect(944, 400, 12, 10, DARK_SIL)
    # lit windows
    for (wx, wy) in [(140, 420), (160, 420), (240, 415), (730, 420), (760, 420), (830, 425)]:
        rect(wx, wy, 4, 5, AMBER)
    # smoke over the blasts
    circle(292, 378, 26, SMOKE)
    circle(322, 358, 20, SMOKE)
    circle(648, 372, 24, SMOKE)
    circle(676, 354, 16, SMOKE)
    # missile trails (dashed arcs) + warheads
    def arc(x0, y0, x1, y1, lift, c):
        steps = 60
        for i in range(steps):
            t = i / steps
            x = int(x0 + (x1 - x0) * t)
            y = int(y0 + (y1 - y0) * t - lift * 4 * t * (1 - t))
            if i % 3 == 0:
                circle(x, y, 2, c)
        circle(x1, y1, 4, GOLD)
    arc(60, 150, 300, 408, 90, AMBER)
    arc(210, 132, 500, 414, 70, RED)
    arc(430, 146, 648, 400, 80, AMBER)
    # interceptor streaks rising
    thick_line(300, 445, 332, 300, PALE, 2)
    circle(332, 300, 3, PALE)
    thick_line(700, 445, 682, 318, PALE, 2)
    circle(682, 318, 3, PALE)
    # explosions at the skyline
    for (ex, ey) in [(300, 428), (648, 420)]:
        circle(ex, ey, 22, RED)
        circle(ex, ey, 15, AMBER)
        circle(ex, ey, 8, GOLD)
        for k in range(8):
            import math
            a = math.radians(k * 45)
            line(ex, ey, int(ex + 30 * math.cos(a)), int(ey + 30 * math.sin(a)), GOLD)
    # sea with reflections
    for y in range(448, 500, 4):
        rect(0, y, W, 4, TEAL_DARK)
    for rx in (270, 300, 330, 620, 650, 680):
        rect(rx, 456, 26, 3, AMBER)
        rect(rx + 8, 470, 18, 3, GOLD)
        rect(rx + 4, 484, 22, 3, AMBER)


HERO = {
    "headline": "MISSILES OVER THE GULF",
    "sub1": "SAUDI-LED COALITION INTERCEPTS HOUTHI MISSILES AIMED AT RIYADH",
    "sub2": "BLAST HITS SANAA \u00b7 FIRST REPORTED 26 NOV 2026, 00:00 UTC \u00b7 CONFIRMED",
}

ROWS = [
    ("US PROPOSES NEW TARIFFS ON 14 PARTNERS, INCL. CHINA AND EU \u00b7 REUTERS", RED, 0),
    ("US TELLS CITIZENS TO LEAVE IRAN AS WAR FEARS GROW \u00b7 REUTERS", TEAL, 1),
    ("UKRAINE HITS SAVASLEYKA AIRBASE; 3 MIG-31, 2 SU-34 DAMAGED \u00b7 REUTERS", AMBER, 2),
    ("KIM ORDERS WIDER DEPLOYMENT OF TACTICAL NUCLEAR WEAPONS \u00b7 KCNA", RED, 3),
    ("EU LEADERS CLASH OVER 45BN EURO LOAN FOR UKRAINE \u00b7 REUTERS", TEAL, 4),
    ("HOUTHI STRIKES TARGET SAUDI PORTS AND RAS TANURA \u00b7 REPORTED", AMBER, 5),
]


def draw_icon(kind, x, y, c):
    if kind == 0:  # ship
        poly([(x, y + 16), (x + 26, y + 16), (x + 22, y + 24), (x + 4, y + 24)], c)
        rect(x + 4, y + 4, 8, 10, c)
        rect(x + 13, y + 4, 8, 10, AMBER)
        rect(x + 4, y + 16, 20, 2, PAPER)
    elif kind == 1:  # exit arrow
        rect(x + 2, y + 12, 18, 4, c)
        poly([(x + 18, y + 6), (x + 26, y + 14), (x + 18, y + 22)], c)
        rect(x + 22, y + 2, 3, 24, c)
    elif kind == 2:  # jet
        poly([(x + 2, y + 14), (x + 24, y + 14), (x + 14, y + 18), (x + 6, y + 18)], c)
        poly([(x + 12, y + 6), (x + 16, y + 6), (x + 14, y + 22)], c)
        rect(x + 8, y + 10, 12, 3, c)
    elif kind == 3:  # rocket
        rect(x + 11, y + 2, 6, 16, c)
        poly([(x + 11, y + 2), (x + 17, y + 2), (x + 14, y - 4)], c)
        poly([(x + 8, y + 18), (x + 11, y + 18), (x + 9, y + 26)], AMBER)
        poly([(x + 17, y + 18), (x + 20, y + 18), (x + 19, y + 26)], AMBER)
    elif kind == 4:  # coins
        circle(x + 9, y + 16, 8, c)
        circle(x + 19, y + 10, 8, AMBER)
        circle(x + 9, y + 16, 4, PAPER)
        circle(x + 19, y + 10, 4, PAPER)
    else:  # missile arc
        for i in range(0, 24, 4):
            px(x + i, y + 22 - i, c)
            px(x + i + 1, y + 22 - i, c)
        circle(x + 24, y + 2, 3, c)


def build():
    rect(0, 0, W, H, PAPER)
    # masthead
    center_text("THE WORLD IN ONE DAY", 16, 3, INK)
    rect(28, 48, W - 56, 3, INK)
    rect(28, 54, W - 56, 1, INK)
    center_text("THURSDAY 26 NOVEMBER 2026", 64, 6, INK)
    rect(28, 116, W - 56, 2, INK)
    # hero scene
    draw_hero_gulf()
    # headline band
    rect(0, 500, W, 100, INK)
    hero = HERO
    center_text(hero["headline"], 512, 5, CREAM)
    center_text(hero["sub1"], 556, 2, CREAM)
    center_text(hero["sub2"], 576, 2, GOLD)
    # story rows
    y = 608
    for (lead, accent, kind) in ROWS:
        rect(28, y, 8, 42, accent)
        draw_icon(kind, 50, y + 7, accent)
        text(lead, 96, y + 14, 2, INK)
        rect(28, y + 41, W - 56, 1, GREY_LINE)
        y += 42
    # also today
    center_text("ALSO TODAY: 13 MINERS TRAPPED IN BOGOR FLOOD \u00b7 PUERTO RICO AXES LUMA DEAL 5-4",
                866, 2, INK)
    center_text("FCC CLEARS SPACEX 1M SATELLITES \u00b7 76 HOSTAGES FREED \u00b7 ANDY TAYLOR DIES AT 65",
                886, 2, INK)
    # UTC timeline strip
    rect(0, 906, W, 42, TEAL_DARK)
    center_text("THE DAY IN UTC - 00:00 SANAA BLAST \u00b7 00:41 HASAKAH ATTACK \u00b7 01:00 LUMA DEAL AXED",
                912, 2, CREAM)
    center_text("01:39 AIRBASE HIT \u00b7 02:03 KIM NUKES \u00b7 05:14 MINERS TRAPPED \u00b7 05:44 EU LOAN TALKS",
                930, 2, GOLD)
    # date check band
    rect(0, 952, W, 72, NAVY)
    center_text("DATE CHECK - LEFT OUT ON PURPOSE: CAIRO TANKER FIRE, 31 KILLED (25 NOV)",
                960, 2, CREAM)
    center_text("IRAN STRIKES ON US BASES IN BAHRAIN (SAT 21 NOV) \u00b7 SPAIN VOTES SUN 29 NOV",
                978, 2, CREAM)
    center_text("ALL STORIES 26 NOV 2026 \u00b7 SOURCES: REUTERS \u00b7 KCNA \u00b7 DAILY SUMMARY",
                998, 2, MUTED)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        return (struct.pack(">I", len(data)) + typ + data +
                struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(outdir, exist_ok=True)
    build()
    path = os.path.join(outdir, "entry.png")
    size = write_png(path)
    print("wrote %s %d bytes" % (path, size))


if __name__ == "__main__":
    main()
