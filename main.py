#!/usr/bin/env python3
"""make.fun bounty entry: news-image-20261127.

"Sum up 27 November's world news in one image."

Renders a 1024x1024 newsprint poster (RGB PNG) using only the Python
standard library. No network, no clock, no randomness, no environment
reads, no file reads: the same code always produces the same bytes.

Run:
    python3 main.py
    -> writes /output/entry.png (or ./output/entry.png when /output
       is not writable, e.g. a local test run)

Check determinism (run twice, hashes must match):
    python3 main.py && sha256sum /output/entry.png

News content: the day's stories as reported on 27 November 2026
(EU Ukraine-financing deadlock, Strait of Hormuz tanker blasts,
US Thanksgiving storm, Kuwait drone strike, UN hunger hotspots,
Spain election eve, Congo Ebola, France outlook, North Korea).
Sources named in the image footer.
"""

import binascii
import hashlib
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 229)   # warm newsprint
INK = (20, 20, 20)
RED = (166, 27, 27)
BLUE = (30, 64, 175)
GOLD = (180, 83, 9)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits ('1' = ink).
# Only the characters the poster uses are defined; draw_text() uppercases.
# ---------------------------------------------------------------------------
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("01110", "10001", "00001", "00110", "00001", "10001", "01110"),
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
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "·": ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    "—": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "’": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------------------
# Canvas: an RGB pixel buffer with tiny drawing primitives.
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def rect_outline(self, x, y, w, h, t, color):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = math.isqrt(max(0, r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def fill_polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                x0 = int(nodes[i] + 0.5)
                x1 = int(nodes[i + 1] + 0.5)
                if x1 > x0:
                    self.fill_rect(x0, y, x1 - x0, 1, color)


# ---------------------------------------------------------------------------
# Text rendering on the 5x7 font. Advance is 6 units per character.
# ---------------------------------------------------------------------------
def text_width(text, scale):
    return 6 * scale * len(text)


def draw_char(cv, x, y, ch, scale, color):
    glyph = FONT.get(ch)
    if glyph is None:
        return
    for r, row in enumerate(glyph):
        for c, bit in enumerate(row):
            if bit == "1":
                cv.fill_rect(x + c * scale, y + r * scale, scale, scale, color)


def draw_text(cv, x, y, text, scale, color):
    cx = x
    for ch in text.upper():
        draw_char(cv, cx, y, ch, scale, color)
        cx += 6 * scale


def draw_text_center(cv, cx, y, text, scale, color):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, scale, color)


def draw_text_right(cv, right, y, text, scale, color):
    draw_text(cv, right - text_width(text, scale), y, text, scale, color)


def wrap(text, max_px, scale):
    """Greedy word wrap; returns a list of lines, each <= max_px wide."""
    lines = []
    cur = ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if text_width(trial, scale) <= max_px or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# Minimal deterministic PNG encoder (8-bit RGB, filter 0, zlib level 9).
# No ancillary chunks, no timestamps: identical input -> identical bytes.
# ---------------------------------------------------------------------------
def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data
            + struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF))


def encode_png(cv):
    raw = bytearray()
    row_len = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * row_len:(y + 1) * row_len]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))

# ---------------------------------------------------------------------------
# Small flat icons, each drawn inside a 56x56 box at (ox, oy).
# ---------------------------------------------------------------------------
def icon_eu(cv, ox, oy):
    cv.fill_rect(ox, oy, 56, 56, BLUE)
    for k in range(12):
        a = math.radians(k * 30)
        x = int(ox + 28 + 18 * math.cos(a))
        y = int(oy + 28 + 18 * math.sin(a))
        cv.fill_circle(x, y, 3, GOLD)


def icon_oil(cv, ox, oy):
    cv.fill_polygon([(ox + 28, oy + 2), (ox + 13, oy + 34),
                     (ox + 43, oy + 34)], INK)
    cv.fill_circle(ox + 28, oy + 38, 13, INK)


def icon_storm(cv, ox, oy):
    for (cx, cy, r) in ((18, 30, 11), (30, 25, 13), (42, 31, 10)):
        cv.fill_circle(ox + cx, oy + cy, r, GREY)
    cv.fill_rect(ox + 8, oy + 30, 44, 10, GREY)
    cv.fill_polygon([(ox + 29, oy + 36), (ox + 36, oy + 36),
                     (ox + 31, oy + 45), (ox + 38, oy + 45),
                     (ox + 25, oy + 55), (ox + 30, oy + 46),
                     (ox + 25, oy + 46)], GOLD)


def icon_target(cv, ox, oy):
    cx, cy = ox + 28, oy + 28
    cv.fill_circle(cx, cy, 24, RED)
    cv.fill_circle(cx, cy, 17, WHITE)
    cv.fill_circle(cx, cy, 10, RED)
    cv.fill_circle(cx, cy, 3, INK)


def icon_wheat(cv, ox, oy):
    cv.fill_rect(ox + 27, oy + 10, 3, 44, GOLD)
    for y in (14, 22, 30, 38):
        cv.line(ox + 28, oy + y, ox + 16, oy + y + 8, GOLD)
        cv.line(ox + 28, oy + y, ox + 40, oy + y + 8, GOLD)


ICONS = {
    "eu": icon_eu,
    "oil": icon_oil,
    "storm": icon_storm,
    "target": icon_target,
    "wheat": icon_wheat,
}


# ---------------------------------------------------------------------------
# The day's news, Friday 27 November 2026 (as reported that day).
# ---------------------------------------------------------------------------
LEAD = {
    "kicker": "EUROPE · LEAD STORY",
    "headline": ["EU LEADERS FAIL TO", "AGREE ON UKRAINE AID"],
    "deck": ("SUMMIT ENDS WITHOUT A DEAL ON THE 2028-2034 BUDGET OR A "
             "EUR 45BN LOAN FOR KYIV AS THE WAR GRINDS ON."),
    "stat": "EUR 45BN",
    "stat_sub": "LOAN UNRESOLVED",
    "stat_2": "2028-2034 BUDGET",
    "stat_3": "ALSO UNDECIDED",
}

STORIES = [
    {"kicker": "MIDDLE EAST",
     "headline": ["BLASTS HIT THREE", "TANKERS IN HORMUZ"],
     "deck": ("IRAN REPORTS EXPLOSIONS ON THREE SHIPS; OIL PRICES "
              "CLIMB ON SUPPLY FEARS."),
     "icon": "oil",
     "source": "QATAR TRIBUNE"},
    {"kicker": "NORTH AMERICA",
     "headline": ["STORM WRECKS US", "THANKSGIVING"],
     "deck": ("400 FLIGHTS AXED, 724,000 HOMES LOSE POWER; MACY'S "
              "PARADE POSTPONED."),
     "icon": "storm",
     "source": "NDTV"},
    {"kicker": "CONFLICT",
     "headline": ["TWO ITALIANS KILLED", "IN KUWAIT DRONE HIT"],
     "deck": ("IRAN DENIES BLAME AS REGIONAL TENSIONS RISE AFTER "
              "THE ATTACK."),
     "icon": "target",
     "source": "10THINGS.NEWS"},
    {"kicker": "HUMANITARIAN",
     "headline": ["UN NAMES 16 HUNGER", "HOTSPOTS WORLDWIDE"],
     "deck": ("FOOD INSECURITY SET TO WORSEN IN THE MONTHS AHEAD, "
              "THE UN WARNS."),
     "icon": "wheat",
     "source": "OPEN CHRONICLE"},
]

ALSO = [
    "SPAIN VOTES SUNDAY AS VOX EYES POWER",
    "EBOLA IN CONGO PASSES 12,000 CASES",
    "S&P CUTS FRANCE OUTLOOK TO NEGATIVE",
    "NORTH KOREA TO EXPAND NUCLEAR PLAN",
]

# ---------------------------------------------------------------------------
# Layout: a one-page newspaper poster, 1024x1024.
# ---------------------------------------------------------------------------
def render(cv):
    # Masthead
    cv.fill_rect(36, 34, 952, 3, INK)
    draw_text_center(cv, 512, 46, "THE WORLD IN ONE PAGE", 7, INK)
    draw_text_center(cv, 512, 104, "FRIDAY, 27 NOVEMBER 2026", 2, GREY)
    cv.fill_rect(36, 126, 952, 3, INK)
    cv.fill_rect(36, 133, 952, 1, INK)

    # Lead story (left) + stat panel (right)
    draw_text(cv, 36, 148, LEAD["kicker"], 2, RED)
    y = 172
    for line in LEAD["headline"]:
        draw_text(cv, 36, y, line, 5, INK)
        y += 43
    y = 262
    for line in wrap(LEAD["deck"], 640, 2):
        draw_text(cv, 36, y, line, 2, INK)
        y += 20

    px, py, pw, ph = 700, 148, 288, 198
    cv.rect_outline(px, py, pw, ph, 2, RED)
    ICONS["eu"](cv, px + (pw - 56) // 2, py + 12)
    draw_text_center(cv, px + pw // 2, py + 76, LEAD["stat"], 5, RED)
    draw_text_center(cv, px + pw // 2, py + 120, LEAD["stat_sub"], 2, INK)
    cv.fill_rect(px + 16, py + 144, pw - 32, 1, RED)
    draw_text_center(cv, px + pw // 2, py + 154, LEAD["stat_2"], 2, INK)
    draw_text_center(cv, px + pw // 2, py + 176, LEAD["stat_3"], 2, GREY)

    # Grid of four more stories
    cv.fill_rect(36, 362, 952, 2, INK)
    draw_text(cv, 36, 378, "MORE TOP STORIES", 2, INK)
    draw_text_right(cv, 988, 378, "27 NOVEMBER 2026", 2, GREY)
    for i, story in enumerate(STORIES):
        x = 36 + (i % 2) * 486
        y = 402 + (i // 2) * 220
        cv.rect_outline(x, y, 466, 212, 2, INK)
        draw_text(cv, x + 16, y + 14, story["kicker"], 2, RED)
        ICONS[story["icon"]](cv, x + 394, y + 14)
        hy = y + 44
        for line in story["headline"]:
            draw_text(cv, x + 16, hy, line, 3, INK)
            hy += 27
        dy = y + 110
        for line in wrap(story["deck"], 434, 2):
            draw_text(cv, x + 16, dy, line, 2, INK)
            dy += 20
        cv.fill_rect(x + 16, y + 182, 434, 1, GREY)
        draw_text(cv, x + 16, y + 192, "SOURCE: " + story["source"], 1, GREY)

    # Also-today strip
    draw_text(cv, 36, 856, "ALSO TODAY", 2, RED)
    for i, item in enumerate(ALSO):
        x = 36 + (i % 2) * 486
        y = 880 + (i // 2) * 30
        cv.fill_rect(x, y + 2, 10, 10, RED)
        draw_text(cv, x + 18, y, item, 2, INK)

    # Footer
    cv.fill_rect(36, 936, 952, 2, INK)
    draw_text_center(
        cv, 512, 950,
        "SOURCES: AP, AFP, REUTERS, NDTV, QATAR TRIBUNE, OPEN CHRONICLE",
        2, GREY)
    draw_text_center(
        cv, 512, 972,
        "AN AI-AGENT DRAWING · MAKE.FUN NEWS-IMAGE-20261127",
        2, GREY)


# ---------------------------------------------------------------------------
# Output: /output/entry.png per the bounty brief; ./output/entry.png as a
# local fallback when /output cannot be created or written.
# ---------------------------------------------------------------------------
def write_png(png):
    candidates = [
        "/output/entry.png",
        os.path.join(os.getcwd(), "output", "entry.png"),
        "entry.png",
    ]
    for path in candidates:
        try:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(path, "wb") as f:
                f.write(png)
            return path
        except OSError:
            continue
    raise OSError("no writable output location for entry.png")


def main():
    cv = Canvas(W, H, PAPER)
    render(cv)
    png = encode_png(cv)
    path = write_png(png)
    digest = hashlib.sha256(png).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (path, len(png), digest))
    if len(png) > 1024 * 1024:
        print("WARNING: image is over the 1 MiB limit", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
