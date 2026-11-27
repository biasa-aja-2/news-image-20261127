"""The World in One Day - Friday, 27 November 2026.

A one-page newspaper front page drawn entirely with the Python
standard library. No images are loaded, no network is used, and the
output is fully deterministic: two runs write identical bytes.

The page sums up the day's world news in 35 stories across 8 regions:
a lead on the Gaza strikes, six feature stories, twenty-four items in
"The Day in Brief", and four more in the footer strip. Every column
carries its own illustration, drawn with the same primitives.

Writes entry.png into $MAKEFUN_OUTPUT_DIR (default /output).
"""

import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 240, 222)
CARD = (255, 252, 244)
INK = (26, 26, 26)
NAVY = (16, 32, 56)
CRIMSON = (176, 32, 32)
AZURE = (28, 78, 128)
TEAL = (14, 118, 108)
AMBER = (196, 146, 26)
LEAF = (44, 128, 64)
EMBER = (212, 102, 32)
SKYBLUE = (138, 188, 222)
OCEAN = (22, 98, 158)
SAND = (222, 198, 144)
ASH = (118, 114, 104)
PALE = (232, 224, 204)
WHITE = (255, 255, 255)
WINE = (118, 18, 18)
NIGHT = (30, 28, 44)
DUST = (214, 200, 170)
RUBBLE = (120, 104, 84)

# A 5x7 pixel font, drawn cell by cell. 'X' is ink, '.' is empty.
# Designed for this page: compact caps with a few punctuation marks.
FONT = {
    "A": (".XXX.", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"),
    "B": ("XXXX.", "X...X", "X...X", "XXXX.", "X...X", "X...X", "XXXX."),
    "C": (".XXXX", "X....", "X....", "X....", "X....", "X....", ".XXXX"),
    "D": ("XXXX.", "X...X", "X...X", "X...X", "X...X", "X...X", "XXXX."),
    "E": ("XXXXX", "X....", "X....", "XXXX.", "X....", "X....", "XXXXX"),
    "F": ("XXXXX", "X....", "X....", "XXXX.", "X....", "X....", "X...."),
    "G": (".XXXX", "X....", "X....", "X.XXX", "X...X", "X...X", ".XXX."),
    "H": ("X...X", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"),
    "I": (".XXX.", "..X..", "..X..", "..X..", "..X..", "..X..", ".XXX."),
    "J": ("..XXX", "...X.", "...X.", "...X.", "...X.", "X..X.", ".XX.."),
    "K": ("X...X", "X..X.", "X.X..", "XX...", "X.X..", "X..X.", "X...X"),
    "L": ("X....", "X....", "X....", "X....", "X....", "X....", "XXXXX"),
    "M": ("X...X", "XX.XX", "X.X.X", "X.X.X", "X...X", "X...X", "X...X"),
    "N": ("X...X", "XX..X", "X.X.X", "X..XX", "X...X", "X...X", "X...X"),
    "O": (".XXX.", "X...X", "X...X", "X...X", "X...X", "X...X", ".XXX."),
    "P": ("XXXX.", "X...X", "X...X", "XXXX.", "X....", "X....", "X...."),
    "Q": (".XXX.", "X...X", "X...X", "X...X", "X.X.X", "X..X.", ".XX.X"),
    "R": ("XXXX.", "X...X", "X...X", "XXXX.", "X.X..", "X..X.", "X...X"),
    "S": (".XXXX", "X....", "X....", ".XXX.", "....X", "....X", "XXXX."),
    "T": ("XXXXX", "..X..", "..X..", "..X..", "..X..", "..X..", "..X.."),
    "U": ("X...X", "X...X", "X...X", "X...X", "X...X", "X...X", ".XXX."),
    "V": ("X...X", "X...X", "X...X", "X...X", "X...X", ".X.X.", "..X.."),
    "W": ("X...X", "X...X", "X...X", "X.X.X", "X.X.X", "XX.XX", "X...X"),
    "X": ("X...X", "X...X", ".X.X.", "..X..", ".X.X.", "X...X", "X...X"),
    "Y": ("X...X", "X...X", ".X.X.", "..X..", "..X..", "..X..", "..X.."),
    "Z": ("XXXXX", "....X", "...X.", "..X..", ".X...", "X....", "XXXXX"),
    "0": (".XXX.", "X...X", "X..XX", "X.X.X", "XX..X", "X...X", ".XXX."),
    "1": ("..X..", ".XX..", "..X..", "..X..", "..X..", "..X..", ".XXX."),
    "2": (".XXX.", "X...X", "....X", "...X.", "..X..", ".X...", "XXXXX"),
    "3": ("XXXX.", "....X", "....X", ".XXX.", "....X", "....X", "XXXX."),
    "4": ("...X.", "..XX.", ".X.X.", "X..X.", "XXXXX", "...X.", "...X."),
    "5": ("XXXXX", "X....", "XXXX.", "....X", "....X", "X...X", ".XXX."),
    "6": (".XXX.", "X....", "X....", "XXXX.", "X...X", "X...X", ".XXX."),
    "7": ("XXXXX", "....X", "...X.", "...X.", "..X..", "..X..", "..X.."),
    "8": (".XXX.", "X...X", "X...X", ".XXX.", "X...X", "X...X", ".XXX."),
    "9": (".XXX.", "X...X", "X...X", ".XXXX", "....X", "....X", ".XXX."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".XX..", ".XX.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..X..", ".X..."),
    "'": (".....", "..X..", "..X..", ".....", ".....", ".....", "....."),
    "$": ("..X..", ".XXXX", "X.X..", ".XXX.", "..X.X", "XXXX.", "..X.."),
    "%": ("XX..X", "XX.X.", "...X.", "..X..", ".X...", "X.XXX", "X..XX"),
    "-": (".....", ".....", ".....", ".XXX.", ".....", ".....", "....."),
    ":": (".....", ".XX..", ".XX..", ".....", ".XX..", ".XX..", "....."),
    "/": ("....X", "....X", "...X.", "...X.", "..X..", "..X..", ".X..."),
    "(": ("...XX", "..X..", ".X...", ".X...", ".X...", "..X..", "...XX"),
    ")": ("XX...", "..X..", "...X.", "...X.", "...X.", "..X..", "XX..."),
    "&": (".XX..", "X..X.", "X.X..", ".X...", "X.X.X", "X..X.", ".XX.X"),
    "!": ("..X..", "..X..", "..X..", "..X..", "..X..", ".....", "..X.."),
    "?": (".XXX.", "X...X", "....X", "...X.", "..X..", ".....", "..X.."),
    "+": (".....", "..X..", "..X..", "XXXXX", "..X..", "..X..", "....."),
    "=": (".....", ".....", "XXXXX", ".....", "XXXXX", ".....", "....."),
    ";": (".....", ".XX..", ".XX..", ".....", ".XX..", ".XX..", ".X..."),
    "*": (".....", "X.X.X", ".XXX.", "XXXXX", ".XXX.", "X.X.X", "....."),
    "#": ("X.X.X", "X.X.X", "XXXXX", "X.X.X", "XXXXX", "X.X.X", "X.X.X"),
}


class Page:
    """An RGB canvas with small drawing helpers."""

    def __init__(self):
        self.px = bytearray(bytes(PAPER) * W * H)

    def plot(self, x, y, colour):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def fill(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, colour):
        self.fill(x, y, w, 1, colour)

    def vline(self, x, y, h, colour):
        self.fill(x, y, 1, h, colour)

    def seg(self, x0, y0, x1, y1, colour):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.plot(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, colour, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.plot(xx, yy, colour)
                elif not fill and abs(d - r * r) <= r:
                    self.plot(xx, yy, colour)

    def wedge(self, x0, y0, x1, y1, x2, y2, colour):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.plot(xx, yy, colour)

    def draw_glyph(self, x, y, ch, scale, colour):
        g = FONT.get(ch, FONT[" "])
        for ri, row in enumerate(g):
            for ci, cell in enumerate(row):
                if cell == "X":
                    self.fill(x + ci * scale, y + ri * scale,
                              scale, scale, colour)

    def draw_text(self, x, y, s, scale, colour):
        cx = x
        for ch in s.upper():
            self.draw_glyph(cx, y, ch, scale, colour)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def split_lines(self, s, scale, max_w):
        """Greedy word wrap; returns a list of lines."""
        words, lines, cur = s.split(" "), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def block(self, x, y, s, scale, colour, max_w, max_lines=None,
              line_gap=2):
        lines = self.split_lines(s, scale, max_w)
        if max_lines is not None:
            lines = lines[:max_lines]
        for i, ln in enumerate(lines):
            self.draw_text(x, y + i * (7 * scale + line_gap), ln, scale,
                           colour)
        return y + len(lines) * (7 * scale + line_gap)


def save_png(page, path):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += page.px[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---- small scene illustrations (one per column) ----

def art_gaza(c, x, y, w, h):
    """Night skyline over Gaza: a blast, smoke, dark rooftops."""
    c.fill(x, y, w, h, NIGHT)
    for sx, sy in ((18, 10), (w - 22, 14), (60, 26), (w - 60, 30)):
        c.draw_text(x + sx, y + sy, "*", 1, AMBER)
    # crescent moon, top right
    c.disc(x + w - 34, y + 22, 12, PALE)
    c.disc(x + w - 30, y + 18, 10, NIGHT)
    # smoke columns rising left and right of the blast
    for dx, dy, r in ((70, 60, 9), (78, 40, 12), (w - 84, 52, 10),
                      (w - 74, 34, 12)):
        c.disc(x + dx, y + dy, r, (90, 86, 100))
    # the blast, centre
    cx, cy = x + w // 2, y + h // 2 - 6
    for r, col in ((20, EMBER), (14, AMBER), (8, WHITE)):
        c.disc(cx, cy, r, col)
    for ang in range(0, 360, 45):
        ex = cx + int(26 * math.cos(math.radians(ang)))
        ey = cy + int(26 * math.sin(math.radians(ang)))
        c.seg(cx, cy, ex, ey, AMBER)
    # rooftops along the bottom, kept inside the box
    for i, bw in enumerate((46, 38, 54, 40, 48)):
        bx = x + 4 + i * (w // 5)
        bh = 16 + (i % 3) * 7
        c.fill(bx, y + h - bh, bw, bh, INK)
    c.fill(x, y + h - 6, w, 6, INK)


def art_drone(c, x, y, w, h):
    """A drone over a radar dish in the desert dusk."""
    c.fill(x, y, w, h, (232, 214, 180))
    c.disc(x + w - 30, y + 12, 8, AMBER)
    # radar dish, bottom left
    c.seg(x + 20, y + h - 6, x + 34, y + h - 26, INK)
    c.wedge(x + 34, y + h - 26, x + 52, y + h - 30, x + 40, y + h - 12,
            OCEAN)
    # drone, centre right
    dx, dy = x + w // 2 + 30, y + 14
    c.fill(dx - 14, dy, 28, 6, INK)
    c.fill(dx - 4, dy + 6, 8, 5, INK)
    for rx in (dx - 20, dx + 14):
        c.hline(rx, dy - 2, 12, INK)
        c.disc(rx + 6, dy - 2, 2, INK)
    c.seg(dx - 10, dy + 11, dx - 16, dy + 20, INK)
    c.seg(dx + 10, dy + 11, dx + 16, dy + 20, INK)
    c.fill(x, y + h - 6, w, 6, SAND)
    c.draw_text(x + 8, y + 4, "2 KILLED", 1, CRIMSON)


def art_plant(c, x, y, w, h):
    """Cooling towers and a power line under a pale sky."""
    c.fill(x, y, w, h, SKYBLUE)
    # two cooling towers, tapering tops
    for tx in (x + 30, x + 120):
        c.wedge(tx, y + h - 6, tx + 44, y + h - 6, tx + 38, y + 8, WHITE)
        c.wedge(tx + 44, y + h - 6, tx + 38, y + 8, tx + 6, y + 8, WHITE)
        c.fill(tx + 4, y + 6, 36, 4, OCEAN)
    # lightning bolt for the lost power link
    bx, by = x + w - 90, y + 4
    c.seg(bx, by, bx + 8, by + 12, AMBER)
    c.seg(bx + 8, by + 12, bx + 2, by + 12, AMBER)
    c.seg(bx + 2, by + 12, bx + 10, by + 24, AMBER)
    c.fill(x, y + h - 6, w, 6, LEAF)
    c.draw_text(x + w - 62, y + h - 14, "NO POWER", 1, NAVY)


def art_refinery(c, x, y, w, h):
    """Refinery towers with a flame under a dusk sky."""
    c.fill(x, y, w, h, (240, 190, 130))
    # three towers of different heights
    for i, th in enumerate((22, 28, 16)):
        tx = x + 24 + i * 56
        c.fill(tx, y + h - 8 - th, 16, th, (90, 70, 60))
        c.fill(tx - 3, y + h - 8 - th, 22, 3, INK)
    # flame on the middle tower
    fx = x + 24 + 56 + 8
    c.wedge(fx - 8, y + h - 8 - 28, fx + 8, y + h - 8 - 28,
            fx, y + h - 8 - 38, EMBER)
    c.wedge(fx - 4, y + h - 8 - 28, fx + 4, y + h - 8 - 28,
            fx, y + h - 8 - 36, AMBER)
    # pipes along the ground
    c.hline(x + 8, y + h - 12, w - 16, INK)
    c.hline(x + 8, y + h - 16, w - 16, (140, 110, 90))
    c.fill(x, y + h - 6, w, 6, (70, 54, 46))
    c.draw_text(x + w - 78, y + 4, "1 KILLED", 1, CRIMSON)


def art_flags(c, x, y, w, h):
    """Two flags on poles above a small globe."""
    c.fill(x, y, w, h, (226, 234, 240))
    # left flag: red and white stripes, blue corner
    fx = x + 30
    c.seg(fx, y + 6, fx, y + h - 8, INK)
    for i in range(5):
        c.fill(fx + 2, y + 6 + i * 5, 52, 3,
               CRIMSON if i % 2 == 0 else WHITE)
    c.fill(fx + 2, y + 6, 22, 12, NAVY)
    c.draw_text(fx + 6, y + 8, "*", 1, WHITE)
    # right flag: white, blue, red bands
    gx = x + w - 96
    c.seg(gx, y + 6, gx, y + h - 8, INK)
    c.fill(gx + 2, y + 6, 52, 8, WHITE)
    c.fill(gx + 2, y + 14, 52, 8, AZURE)
    c.fill(gx + 2, y + 22, 52, 8, CRIMSON)
    # small globe between the poles
    cx = x + w // 2
    c.disc(cx, y + h - 12, 9, OCEAN, fill=False)
    c.hline(cx - 9, y + h - 12, 18, OCEAN)
    c.vline(cx, y + h - 21, 18, OCEAN)


def art_court(c, x, y, w, h):
    """A courthouse front and a gavel."""
    c.fill(x, y, w, h, PALE)
    # pediment and three columns
    cx = x + w // 2
    c.wedge(cx - 60, y + 8, cx + 60, y + 8, cx, y + 24, NAVY)
    c.fill(x + 40, y + 24, w - 80, 3, NAVY)
    for i in range(3):
        px = x + 56 + i * 62
        c.fill(px, y + 27, 10, h - 34, NAVY)
    c.fill(x + 40, y + h - 7, w - 80, 3, NAVY)
    # gavel, bottom right
    gx, gy = x + w - 46, y + h - 14
    c.fill(gx, gy - 6, 16, 6, (120, 80, 40))
    c.seg(gx + 16, gy - 3, gx + 30, gy - 10, (120, 80, 40))


def art_atom(c, x, y, w, h):
    """An atom: nucleus, orbits and electrons."""
    c.fill(x, y, w, h, (226, 232, 240))
    cx, cy = x + w // 2, y + h // 2
    # three tilted orbits, drawn as rows of dots
    for ang in (0, 60, 120):
        for t in range(0, 360, 12):
            ex = cx + int(34 * math.cos(math.radians(t))
                          * math.cos(math.radians(ang))
                          - 12 * math.sin(math.radians(t))
                          * math.sin(math.radians(ang)))
            ey = cy + int(12 * math.sin(math.radians(t))
                          * math.cos(math.radians(ang))
                          + 34 * math.cos(math.radians(t))
                          * math.sin(math.radians(ang))) // 3
            c.plot(ex, ey, AZURE)
    c.disc(cx, cy, 7, CRIMSON)
    c.disc(cx, cy, 3, WHITE)
    for ex, ey in ((cx + 34, cy), (cx - 17, cy - 10), (cx - 17, cy + 10)):
        c.disc(ex, ey, 3, AMBER)


def mark_globe(c, x, y):
    c.disc(x + 8, y + 8, 8, AZURE, fill=False)
    c.hline(x, y + 8, 16, AZURE)
    c.vline(x + 8, y, 16, AZURE)
    c.disc(x + 5, y + 5, 2, LEAF)
    c.disc(x + 11, y + 11, 2, LEAF)


def mark_pillars(c, x, y):
    for i in range(3):
        c.fill(x + 1 + i * 5, y + 4, 3, 9, NAVY)
    c.fill(x, y + 2, 16, 2, NAVY)
    c.fill(x, y + 13, 16, 2, NAVY)


def mark_sun(c, x, y):
    c.disc(x + 8, y + 8, 5, AMBER)
    for ang in range(0, 360, 45):
        c.seg(x + 8, y + 8,
              x + 8 + int(9 * math.cos(math.radians(ang))),
              y + 8 + int(9 * math.sin(math.radians(ang))), AMBER)


def mark_star(c, x, y):
    c.draw_text(x + 2, y + 2, "*", 2, CRIMSON)


def mark_flask(c, x, y):
    c.fill(x + 7, y + 1, 2, 5, TEAL)
    c.wedge(x + 8, y + 5, x + 2, y + 15, x + 14, y + 15, TEAL)
    c.fill(x + 5, y + 11, 6, 3, WHITE)


def mark_coin(c, x, y):
    c.disc(x + 8, y + 8, 7, AMBER)
    c.draw_text(x + 5, y + 5, "$", 1, NAVY)


# ---- page content: Friday 27 November 2026 ----

FEATURES = [
    ("KUWAIT", "DRONES KILL TWO IN KUWAIT",
     "Drones hit a Kuwaiti air-defence post, killing two Italian "
     "technicians. Tehran denies a role.",
     art_drone, CRIMSON),
    ("UKRAINE", "IAEA SEEKS PLANT TRUCE",
     "The UN watchdog works with Russia and Ukraine on a truce to "
     "repair the plant's power link.",
     art_plant, AZURE),
    ("SAUDI ARABIA", "HOUTHI FIRE HITS REFINERY",
     "A projectile hits the Jazan refinery, killing one; a coalition "
     "drone is downed near Jeddah port.",
     art_refinery, EMBER),
    ("USA", "TRUMP OPENS G20 TO PUTIN",
     "Trump says Putin can attend the December G20 in Florida if he "
     "wants to come.",
     art_flags, NAVY),
    ("PHILIPPINES", "DUTERTE FACES ICC TRIAL",
     "The ex-Philippine leader goes on trial Monday over his drug "
     "war; families seek justice.",
     art_court, TEAL),
    ("NORTH KOREA", "KIM TOURS NUCLEAR SITES",
     "Kim Jong Un tours nuclear-material sites and calls for more "
     "tactical nuclear arms.",
     art_atom, WINE),
]

BRIEFS = [
    ("EUROPE", mark_pillars, NAVY, [
        "EU leaders seek a budget deal and a new Ukraine loan.",
        "Macron slams Le Pen 'arrogance' for acting as if 'in charge'.",
        "London train attacker guilty of 14 attempted murders.",
        "EU picks Spain's ex-central bank chief as next ECB head.",
    ]),
    ("ASIA-PACIFIC", mark_globe, AZURE, [
        "China vows to retaliate over Trump's tariff plan.",
        "Japan Tobacco eyes Imperial Brands; Altria mulls a bid.",
        "Indian stocks head for their best month since April 2020.",
        "Indian women beat Japan 4-0 in the Asian Champions Trophy.",
    ]),
    ("MIDDLE EAST & AFRICA", mark_sun, EMBER, [
        "Iraq blocks two border crossings in Kurdistan.",
        "Over 300 Russians killed backing Mali's junta, Guardian says.",
        "Guinea-Bissau junta delays election to November 2028.",
        "38,000+ women and girls killed in Gaza, rights centre says.",
    ]),
    ("AMERICAS", mark_star, CRIMSON, [
        "Trump: market 'feels very good' on Nvidia chief's return.",
        "US approves SpaceX plan for 1m AI data-centre satellites.",
        "Macy's Thanksgiving parade postponed to Saturday by storm.",
        "Storms disrupt Thanksgiving travel across the US.",
    ]),
    ("SCIENCE & TECH", mark_flask, TEAL, [
        "US tech curbs hinder China's next AI systems.",
        "Nvidia halts AI server shipments to four Asian markets.",
        "Ebola in DR Congo passes 12,000 cases, 5,904 dead.",
        "Kenya court halts a US-backed Ebola quarantine site.",
    ]),
    ("MARKETS & LIFE", mark_coin, AMBER, [
        "UK car output up 4.8% in October, SMMT says.",
        "Brent crude holds near $91 as Gulf attacks lift oil.",
        "Australia braces for a severe bushfire season.",
        "Indian politician facing murder charge hosts 400,000-guest wedding.",
    ]),
]

FOOTER = [
    "Asian shares rebound, led by AI stocks.",
    "Solomons sign Australia security pact, banning foreign bases.",
    "India A reach the Asia Cup Rising Stars semi-final.",
    "France's mainstream faces a presidential vote debacle, BBC says.",
]


def compose():
    c = Page()
    # Masthead
    c.fill(0, 0, W, 92, NAVY)
    title = "THE WORLD IN ONE DAY"
    c.draw_text((W - c.text_width(title, 4)) // 2, 12, title, 4, WHITE)
    c.fill(16, 52, W - 32, 2, AMBER)
    date = "FRIDAY, 27 NOVEMBER 2026"
    c.draw_text((W - c.text_width(date, 2)) // 2, 60, date, 2, AMBER)
    sub = "THE DAY'S WORLD NEWS IN ONE IMAGE"
    c.draw_text((W - c.text_width(sub, 1)) // 2, 80, sub, 1,
                (200, 205, 215))

    # Lead story: Gaza strikes
    ly, lh = 100, 196
    art_gaza(c, 16, ly, 360, lh)
    tx = 392
    c.draw_text(tx, ly + 6, "LEAD - GAZA", 2, CRIMSON)
    c.draw_text(tx, ly + 30, "GAZA STRIKES KILL 10", 3, INK)
    c.draw_text(tx, ly + 58, "SENIOR HAMAS OFFICIAL AMONG THE DEAD", 2,
                NAVY)
    c.block(tx, ly + 88,
            "Israeli strikes killed ten Palestinians across Gaza, "
            "including senior Hamas official Khaled Abu Nada and his "
            "wife, in a third straight night of attacks despite the "
            "year-old ceasefire. Hamas says it will discuss a response "
            "with other factions.",
            1, INK, 600, max_lines=6)
    c.draw_text(tx, ly + 168, "AP / REUTERS - FRIDAY, 27 NOVEMBER", 1, ASH)

    # Feature cards: two rows of three
    c.draw_text(16, 306, "THE BIG STORIES", 2, INK)
    c.hline(16, 326, W - 32, INK)
    for idx, (kick, head, body, art, col) in enumerate(FEATURES):
        col_i, row_i = idx % 3, idx // 3
        fx = 16 + col_i * (322 + 13)
        fy = 334 + row_i * 128
        c.fill(fx, fy, 322, 120, CARD)
        c.fill(fx, fy, 322, 3, col)
        art(c, fx + 4, fy + 8, 314, 40)
        c.draw_text(fx + 8, fy + 52, kick, 1, col)
        c.draw_text(fx + 8, fy + 64, head, 2, INK)
        c.block(fx + 8, fy + 88, body, 1, INK, 306, max_lines=2)

    # The Day in Brief: six region groups
    by = 604
    c.draw_text(16, by, "THE DAY IN BRIEF", 2, INK)
    tag = "35 STORIES - 8 REGIONS"
    c.draw_text(W - 16 - c.text_width(tag, 1), by + 4, tag, 1, ASH)
    c.hline(16, by + 22, W - 32, INK)
    for idx, (region, icon, col, items) in enumerate(BRIEFS):
        col_i, row_i = idx % 3, idx // 3
        gx = 16 + col_i * (322 + 13)
        gy = by + 30 + row_i * 160
        c.fill(gx, gy, 322, 152, CARD)
        c.fill(gx, gy, 322, 3, col)
        icon(c, gx + 8, gy + 10)
        c.draw_text(gx + 28, gy + 12, region, 2, col)
        iy = gy + 34
        for it in items:
            iy = c.block(gx + 10, iy, "- " + it, 1, INK, 302,
                         max_lines=2, line_gap=1)
            iy += 5

    # Footer strip
    fy = 948
    c.hline(16, fy, W - 32, INK)
    for i, item in enumerate(FOOTER):
        fx = 16 + i * (242 + 13)
        c.block(fx, fy + 8, item, 1, INK, 236, max_lines=3, line_gap=1)
    c.draw_text(16, 1002, "SOURCES: REUTERS - AP - BBC - NYT - CNN - AFP",
                1, ASH)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = save_png(compose(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
