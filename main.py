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

W = 1024
H = 1024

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


class Sheet:
    """A 1024x1024 RGB sheet plus the drawing verbs the page needs."""

    def __init__(self):
        self.buf = bytearray(bytes(PAPER) * (W * H))

    def _at(self, x, y):
        return (y * W + x) * 3

    def dot(self, x, y, rgb):
        if 0 <= x < W and 0 <= y < H:
            pos = self._at(x, y)
            self.buf[pos:pos + 3] = bytes(rgb)

    def box(self, x, y, w, h, rgb):
        left = x if x > 0 else 0
        top = y if y > 0 else 0
        right = x + w if x + w < W else W
        bottom = y + h if y + h < H else H
        if right <= left or bottom <= top:
            return
        stripe = bytes(rgb) * (right - left)
        for yy in range(top, bottom):
            pos = self._at(left, yy)
            self.buf[pos:pos + len(stripe)] = stripe

    def rule_h(self, x, y, w, rgb):
        self.box(x, y, w, 1, rgb)

    def rule_v(self, x, y, h, rgb):
        self.box(x, y, 1, h, rgb)

    def stroke(self, x0, y0, x1, y1, rgb):
        """A straight line walked with DDA steps."""
        steps = max(abs(x1 - x0), abs(y1 - y0))
        if steps == 0:
            self.dot(x0, y0, rgb)
            return
        dx = (x1 - x0) / steps
        dy = (y1 - y0) / steps
        for n in range(steps + 1):
            self.dot(round(x0 + dx * n), round(y0 + dy * n), rgb)

    def blob(self, cx, cy, r, rgb, solid=True):
        """A disc drawn row by row from the circle equation."""
        for dy in range(-r, r + 1):
            half = int(math.sqrt(max(0, r * r - dy * dy)))
            if solid:
                self.box(cx - half, cy + dy, half * 2 + 1, 1, rgb)
            else:
                self.dot(cx - half, cy + dy, rgb)
                self.dot(cx + half, cy + dy, rgb)

    def tri(self, ax, ay, bx, by, cx, cy, rgb):
        """A filled triangle walked scanline by scanline."""
        pts = sorted(((ax, ay), (bx, by), (cx, cy)), key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        for yy in range(y0, y2 + 1):
            edges = []
            for (px, py), (qx, qy) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x0, y0), (x2, y2))):
                if py == qy:
                    continue
                lo, hi = (py, qy) if py < qy else (qy, py)
                if lo <= yy <= hi:
                    t = (yy - py) / (qy - py)
                    edges.append(px + t * (qx - px))
            if len(edges) >= 2:
                xa, xb = int(min(edges)), int(max(edges))
                self.box(xa, yy, xb - xa + 1, 1, rgb)

    def stamp(self, x, y, ch, scale, rgb):
        glyph = FONT.get(ch, FONT[" "])
        for row_no in range(7):
            row = glyph[row_no]
            for col_no in range(5):
                if row[col_no] == "X":
                    self.box(x + col_no * scale, y + row_no * scale,
                             scale, scale, rgb)

    def write(self, x, y, s, scale, rgb):
        cursor = x
        for ch in s.upper():
            self.stamp(cursor, y, ch, scale, rgb)
            cursor += 6 * scale
        return cursor

    def measure(self, s, scale):
        return len(s) * 6 * scale

    def wrap(self, s, scale, max_w):
        """Greedy word wrap, built with an index loop."""
        words = s.split(" ")
        lines = []
        current = ""
        for i in range(len(words)):
            word = words[i]
            trial = word if current == "" else current + " " + word
            if self.measure(trial, scale) <= max_w:
                current = trial
            else:
                if current != "":
                    lines.append(current)
                current = word
        if current != "":
            lines.append(current)
        return lines

    def paragraph(self, x, y, s, scale, rgb, max_w, limit=None, gap=2):
        lines = self.wrap(s, scale, max_w)
        if limit is not None:
            lines = lines[:limit]
        step = 7 * scale + gap
        for n in range(len(lines)):
            self.write(x, y + n * step, lines[n], scale, rgb)
        return y + len(lines) * step


def _chunk(tag, payload):
    head = struct.pack(">I", len(payload)) + tag + payload
    tail = struct.pack(">I", binascii.crc32(tag + payload) & 0xFFFFFFFF)
    return head + tail


def encode_png(sheet, path):
    rows = b"".join(
        b"\x00" + bytes(sheet.buf[yy * W * 3:(yy + 1) * W * 3])
        for yy in range(H))
    packed = zlib.compress(rows, 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", packed)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(png)
    return len(png)


# ---- small scene illustrations (one per column) ----

def art_gaza(s, x, y, w, h):
    """Night skyline over Gaza: a blast, smoke, dark rooftops."""
    s.box(x, y, w, h, NIGHT)
    for sx, sy in ((14, 8), (w - 18, 10), (52, 22), (w - 54, 26)):
        s.write(x + sx, y + sy, "*", 1, AMBER)
    s.blob(x + w - 30, y + 20, 11, PALE)
    s.blob(x + w - 26, y + 16, 9, NIGHT)
    bx, by = x + w // 2, y + h // 2 - 8
    for r, shade in ((21, EMBER), (15, AMBER), (9, WHITE)):
        s.blob(bx, by, r, shade)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        ex = bx + int(27 * math.cos(rad))
        ey = by + int(27 * math.sin(rad))
        s.stroke(bx, by, ex, ey, AMBER)
    # smoke puffs hugging the blast, not drifting loose
    for dx, dy, r in ((-52, -14, 8), (-44, -30, 10), (48, -18, 8),
                      (56, -34, 10)):
        s.blob(bx + dx, by + dy, r, (96, 92, 106))
    for n, bw in enumerate((44, 36, 52, 38, 46)):
        rx = x + 6 + n * (w // 5)
        rh = 14 + (n % 3) * 6
        s.box(rx, y + h - rh, bw, rh, INK)
    s.box(x, y + h - 5, w, 5, INK)


def art_drone(s, x, y, w, h):
    """A drone over a radar dish in the desert dusk."""
    s.box(x, y, w, h, (232, 214, 180))
    s.blob(x + 28, y + 12, 8, AMBER)
    dx, dy = x + 64, y + 12
    s.box(dx - 14, dy, 28, 6, INK)
    s.box(dx - 4, dy + 6, 8, 5, INK)
    for rx in (dx - 22, dx + 12):
        s.rule_h(rx, dy - 2, 12, INK)
        s.blob(rx + 6, dy - 2, 2, INK)
    s.stroke(dx - 10, dy + 11, dx - 17, dy + 21, INK)
    s.stroke(dx + 10, dy + 11, dx + 17, dy + 21, INK)
    # radar dish, bottom right
    s.stroke(x + w - 24, y + h - 6, x + w - 38, y + h - 26, INK)
    s.tri(x + w - 38, y + h - 26, x + w - 56, y + h - 30,
          x + w - 44, y + h - 12, OCEAN)
    s.box(x, y + h - 6, w, 6, SAND)
    s.write(x + w - 56, y + 4, "2 KILLED", 1, CRIMSON)


def art_plant(s, x, y, w, h):
    """Cooling towers and a power line under a pale sky."""
    s.box(x, y, w, h, SKYBLUE)
    for tx in (x + w - 150, x + w - 60):
        s.tri(tx, y + h - 6, tx + 44, y + h - 6, tx + 38, y + 8, WHITE)
        s.tri(tx + 44, y + h - 6, tx + 38, y + 8, tx + 6, y + 8, WHITE)
        s.box(tx + 4, y + 6, 36, 4, OCEAN)
    bx, by = x + 26, y + 4
    s.stroke(bx, by, bx + 8, by + 12, AMBER)
    s.stroke(bx + 8, by + 12, bx + 2, by + 12, AMBER)
    s.stroke(bx + 2, by + 12, bx + 10, by + 24, AMBER)
    s.box(x, y + h - 6, w, 6, LEAF)
    s.write(x + 8, y + h - 14, "NO POWER", 1, NAVY)


def art_refinery(s, x, y, w, h):
    """Refinery towers with a flame under a dusk sky."""
    s.box(x, y, w, h, (240, 190, 130))
    for n, th in enumerate((18, 28, 22, 14)):
        tx = x + 20 + n * 62
        s.box(tx, y + h - 8 - th, 16, th, (90, 70, 60))
        s.box(tx - 3, y + h - 8 - th, 22, 3, INK)
    fx = x + 20 + 62 + 8
    top = y + h - 8 - 28
    s.tri(fx - 8, top, fx + 8, top, fx, top - 10, EMBER)
    s.tri(fx - 4, top, fx + 4, top, fx, top - 8, AMBER)
    s.rule_h(x + 8, y + h - 12, w - 16, INK)
    s.rule_h(x + 8, y + h - 16, w - 16, (140, 110, 90))
    s.box(x, y + h - 6, w, 6, (70, 54, 46))
    s.write(x + 8, y + 4, "1 KILLED", 1, CRIMSON)


def art_flags(s, x, y, w, h):
    """Two flags on poles above a small globe."""
    s.box(x, y, w, h, (226, 234, 240))
    gx = x + w - 96
    s.rule_v(gx, y + 6, h - 14, INK)
    for n in range(5):
        shade = CRIMSON if n % 2 == 0 else WHITE
        s.box(gx + 2, y + 6 + n * 5, 52, 3, shade)
    s.box(gx + 2, y + 6, 22, 12, NAVY)
    s.write(gx + 6, y + 8, "*", 1, WHITE)
    fx = x + 30
    s.rule_v(fx, y + 6, h - 14, INK)
    s.box(fx + 2, y + 6, 52, 8, WHITE)
    s.box(fx + 2, y + 14, 52, 8, AZURE)
    s.box(fx + 2, y + 22, 52, 8, CRIMSON)
    cx = x + w // 2
    s.blob(cx, y + h - 12, 9, OCEAN, solid=False)
    s.rule_h(cx - 9, y + h - 12, 18, OCEAN)
    s.rule_v(cx, y + h - 21, 18, OCEAN)


def art_court(s, x, y, w, h):
    """A courthouse front and a gavel."""
    s.box(x, y, w, h, PALE)
    cx = x + w // 2
    s.tri(cx - 60, y + 8, cx + 60, y + 8, cx, y + 24, NAVY)
    s.box(x + 40, y + 24, w - 80, 3, NAVY)
    for n in range(4):
        px = x + 52 + n * 52
        s.box(px, y + 27, 9, h - 34, NAVY)
    s.box(x + 40, y + h - 7, w - 80, 3, NAVY)
    gx, gy = x + 22, y + h - 14
    s.box(gx, gy - 6, 16, 6, (120, 80, 40))
    s.stroke(gx + 16, gy - 3, gx + 30, gy - 10, (120, 80, 40))


def art_atom(s, x, y, w, h):
    """An atom: nucleus, orbits and electrons."""
    s.box(x, y, w, h, (226, 232, 240))
    cx, cy = x + w // 2, y + h // 2
    for tilt in (0, 60, 120):
        tr = math.radians(tilt)
        for deg in range(0, 360, 10):
            ar = math.radians(deg)
            ex = cx + int(34 * math.cos(ar) * math.cos(tr)
                          - 11 * math.sin(ar) * math.sin(tr))
            ey = cy + int((11 * math.sin(ar) * math.cos(tr)
                           + 34 * math.cos(ar) * math.sin(tr)) / 3)
            s.dot(ex, ey, AZURE)
    s.blob(cx, cy, 7, CRIMSON)
    s.blob(cx, cy, 3, WHITE)
    for ex, ey in ((cx + 34, cy), (cx - 17, cy - 10), (cx - 17, cy + 10)):
        s.blob(ex, ey, 3, AMBER)


def mark_globe(s, x, y):
    s.blob(x + 8, y + 8, 8, AZURE, solid=False)
    s.rule_h(x, y + 8, 16, AZURE)
    s.rule_v(x + 8, y, 16, AZURE)
    s.blob(x + 5, y + 5, 2, LEAF)
    s.blob(x + 11, y + 11, 2, LEAF)


def mark_pillars(s, x, y):
    for n in range(3):
        s.box(x + 1 + n * 5, y + 4, 3, 9, NAVY)
    s.box(x, y + 2, 16, 2, NAVY)
    s.box(x, y + 13, 16, 2, NAVY)


def mark_sun(s, x, y):
    s.blob(x + 8, y + 8, 5, AMBER)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        s.stroke(x + 8, y + 8,
                 x + 8 + int(9 * math.cos(rad)),
                 y + 8 + int(9 * math.sin(rad)), AMBER)


def mark_star(s, x, y):
    s.write(x + 2, y + 2, "*", 2, CRIMSON)


def mark_flask(s, x, y):
    s.box(x + 7, y + 1, 2, 5, TEAL)
    s.tri(x + 8, y + 5, x + 2, y + 15, x + 14, y + 15, TEAL)
    s.box(x + 5, y + 11, 6, 3, WHITE)


def mark_coin(s, x, y):
    s.blob(x + 8, y + 8, 7, AMBER)
    s.write(x + 5, y + 5, "$", 1, NAVY)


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


def _masthead(s):
    s.box(0, 0, W, 92, NAVY)
    title = "THE WORLD IN ONE DAY"
    s.write((W - s.measure(title, 4)) // 2, 12, title, 4, WHITE)
    s.box(16, 52, W - 32, 2, AMBER)
    date = "FRIDAY, 27 NOVEMBER 2026"
    s.write((W - s.measure(date, 2)) // 2, 60, date, 2, AMBER)
    sub = "THE DAY'S WORLD NEWS IN ONE IMAGE"
    s.write((W - s.measure(sub, 1)) // 2, 80, sub, 1, (200, 205, 215))


def _lead(s):
    ly, lh = 100, 196
    art_gaza(s, 16, ly, 360, lh)
    tx = 392
    s.write(tx, ly + 6, "LEAD - GAZA", 2, CRIMSON)
    s.write(tx, ly + 30, "GAZA STRIKES KILL 10", 3, INK)
    s.write(tx, ly + 58, "SENIOR HAMAS OFFICIAL AMONG THE DEAD", 2, NAVY)
    s.paragraph(tx, ly + 88,
                "Israeli strikes killed ten Palestinians across Gaza, "
                "including senior Hamas official Khaled Abu Nada and his "
                "wife, in a third straight night of attacks despite the "
                "year-old ceasefire. Hamas says it will discuss a response "
                "with other factions.",
                1, INK, 600, limit=6)
    s.write(tx, ly + 168, "AP / REUTERS - FRIDAY, 27 NOVEMBER", 1, ASH)


def _features(s):
    s.write(16, 306, "THE BIG STORIES", 2, INK)
    s.rule_h(16, 326, W - 32, INK)
    for n in range(len(FEATURES)):
        kick, head, body, art, col = FEATURES[n]
        fx = 16 + (n % 3) * (322 + 13)
        fy = 334 + (n // 3) * 128
        s.box(fx, fy, 322, 120, CARD)
        s.box(fx, fy, 322, 3, col)
        art(s, fx + 4, fy + 8, 314, 40)
        s.write(fx + 8, fy + 52, kick, 1, col)
        s.write(fx + 8, fy + 64, head, 2, INK)
        s.paragraph(fx + 8, fy + 88, body, 1, INK, 306, limit=2)


def _briefs(s):
    by = 604
    s.write(16, by, "THE DAY IN BRIEF", 2, INK)
    tag = "35 STORIES - 8 REGIONS"
    s.write(W - 16 - s.measure(tag, 1), by + 4, tag, 1, ASH)
    s.rule_h(16, by + 22, W - 32, INK)
    for n in range(len(BRIEFS)):
        region, icon, col, items = BRIEFS[n]
        gx = 16 + (n % 3) * (322 + 13)
        gy = by + 30 + (n // 3) * 160
        s.box(gx, gy, 322, 152, CARD)
        s.box(gx, gy, 322, 3, col)
        icon(s, gx + 8, gy + 10)
        s.write(gx + 28, gy + 12, region, 2, col)
        iy = gy + 34
        for item in items:
            iy = s.paragraph(gx + 10, iy, "- " + item, 1, INK, 302,
                             limit=2, gap=1)
            iy += 5


def _footer(s):
    fy = 948
    s.rule_h(16, fy, W - 32, INK)
    for n in range(len(FOOTER)):
        fx = 16 + n * (242 + 13)
        s.paragraph(fx, fy + 8, FOOTER[n], 1, INK, 236, limit=3, gap=1)
    s.write(16, 1002, "SOURCES: REUTERS - AP - BBC - NYT - CNN - AFP",
            1, ASH)


def compose():
    sheet = Sheet()
    _masthead(sheet)
    _lead(sheet)
    _features(sheet)
    _briefs(sheet)
    _footer(sheet)
    return sheet


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = encode_png(compose(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
