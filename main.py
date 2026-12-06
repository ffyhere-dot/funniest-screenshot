"""Funniest Screenshot On Your Phone - make.fun entry.

An original fictional lock-screen screenshot: 8:57 on the morning of
a job interview, told entirely through the notification stack. The
alarm was snoozed nine times, Mom says wear the blue shirt, the
bank says the shirt cost more than the balance, breakfast went to
the wrong house, the interview is in 14 minutes and 47 minutes
away - and then the boss moves it to tomorrow. Mom is typing...

No real app branding: generic icons, generic labels. Python 3
standard library only: hand-written PNG encoder (zlib + struct),
hand-drawn shapes, and an authored 5x7 bitmap font. Deterministic,
no network. Writes /output/entry.png when the sandbox output
directory is writable, else ./output/entry.png. 1024x1024.
"""

from __future__ import annotations

import math
import os
import struct
import sys
import zlib

W = H = 1024

# ---------------------------------------------------------------- font
# Authored 5x7 bitmap font. Each glyph: 7 rows of 5 pixels, '/'-joined.
_G = {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#",
    "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".####/#..../#..../#..../#..../#..../.####",
    "D": "###../#..#./#...#/#...#/#...#/#..#./###..",
    "E": "#####/#..../#..../####./#..../#..../#####",
    "F": "#####/#..../#..../####./#..../#..../#....",
    "G": ".####/#..../#..../#.###/#...#/#...#/.###.",
    "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": ".###./..#../..#../..#../..#../..#../.###.",
    "J": "..###/...#./...#./...#./...#./#..#./.##..",
    "K": "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    "L": "#..../#..../#..../#..../#..../#..../#####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    "N": "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    "P": "####./#...#/#...#/####./#..../#..../#....",
    "Q": ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
    "R": "####./#...#/#...#/####./#.#../#..#./#...#",
    "S": ".####/#..../#..../.###./....#/....#/####.",
    "T": "#####/..#../..#../..#../..#../..#../..#..",
    "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
    "V": "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    "X": "#...#/.#.#./..#../..#../..#../.#.#./#...#",
    "Y": "#...#/#...#/.#.#./..#../..#../..#../..#..",
    "Z": "#####/....#/...#./..#../.#.../#..../#####",
    "a": "...../...../.####/....#/.####/#...#/.####",
    "b": "#..../#..../####./#...#/#...#/#...#/####.",
    "c": "...../...../.####/#..../#..../#..../.####",
    "d": "....#/....#/.####/#...#/#...#/#...#/.####",
    "e": "...../...../.###./#...#/#####/#..../.###.",
    "f": "..##./.#.../.#.../####./.#.../.#.../.#...",
    "g": "...../.####/#...#/#...#/.####/....#/.###.",
    "h": "#..../#..../####./#...#/#...#/#...#/#...#",
    "i": "..#../...../.##../..#../..#../..#../.###.",
    "j": "...#./...../..##./...#./...#./#..#./.##..",
    "k": "#..../#..../#..#./#.#../##.../#.#../#..#.",
    "l": ".##../..#../..#../..#../..#../..#../.###.",
    "m": "...../...../##.#./#.#.#/#.#.#/#...#/#...#",
    "n": "...../...../####./#...#/#...#/#...#/#...#",
    "o": "...../...../.###./#...#/#...#/#...#/.###.",
    "p": "...../####./#...#/#...#/####./#..../#....",
    "q": "...../.####/#...#/#...#/.####/....#/....#",
    "r": "...../...../#.##./##..#/#..../#..../#....",
    "s": "...../...../.####/#..../.###./....#/####.",
    "t": ".#.../.#.../####./.#.../.#.../.#..#/..##.",
    "u": "...../...../#...#/#...#/#...#/#..##/.##.#",
    "v": "...../...../#...#/#...#/#...#/.#.#./..#..",
    "w": "...../...../#...#/#...#/#.#.#/#.#.#/.#.#.",
    "x": "...../...../#...#/.#.#./..#../.#.#./#...#",
    "y": "...../...../#...#/#...#/#...#/.####/....#",
    "z": "...../...../#####/...#./..#../.#.../#####",
    "0": ".###./#..##/#.#.#/##..#/#...#/#...#/.###.",
    "1": "..#../.##../..#../..#../..#../..#../.###.",
    "2": ".###./#...#/....#/...#./..#../.#.../#####",
    "3": "#####/...#./..#../...#./....#/#...#/.###.",
    "4": "...#./..##./.#.#./#..#./#####/...#./...#.",
    "5": "#####/#..../####./....#/....#/#...#/.###.",
    "6": "..#../.#.../#..../####./#...#/#...#/.###.",
    "7": "#####/....#/...#./..#../.#.../.#.../.#...",
    "8": ".###./#...#/#...#/.###./#...#/#...#/.###.",
    "9": ".###./#...#/#...#/.####/....#/...#./..#..",
    " ": "...../...../...../...../...../...../.....",
    ".": "...../...../...../...../...../.##../.##..",
    ",": "...../...../...../...../.##../.##../.#...",
    ":": "...../.##../.##../...../.##../.##../.....",
    ";": "...../.##../.##../...../.##../.##../.#...",
    "'": "..#../..#../.#.../...../...../...../.....",
    '"': ".#.#./.#.#./.#.#./...../...../...../.....",
    "-": "...../...../...../#####/...../...../.....",
    "!": "..#../..#../..#../..#../..#../...../..#..",
    "?": ".###./#...#/....#/...#./..#../...../..#..",
    "$": "..#../.####/#.#../.###./..#.#/####./..#..",
    "%": "##..#/##.#./....#/...#./..#../.#.../#..##",
    "(": "...#./..#../.#.../.#.../.#.../..#../...#.",
    ")": ".#.../..#../...#./...#./...#./..#../.#...",
    "/": "....#/....#/...#./..#../.#.../#..../#....",
    "&": ".##../#..#./#.#../.#.../#.#.#/#..#./.##.#",
    "+": "...../..#../..#../#####/..#../..#../.....",
    "@": ".###./#...#/#.###/#.#.#/#.##./#..../.###.",
    "#": ".#.#./.#.#./#####/.#.#./#####/.#.#./.#.#.",
    "*": "...../#.#.#/.###./#####/.###./#.#.#/.....",
    "=": "...../...../#####/...../#####/...../.....",
    "<": "...#./..#../.#.../#..../.#.../..#../...#.",
    ">": ".#.../..#../...#./....#/...#./..#../.#...",
    "_": "...../...../...../...../...../...../#####",
    "·": "...../...../...../.##../.##../...../.....",
}
FONT = {ch: rows.split("/") for ch, rows in _G.items()}
ADV = 5.55


def lerp(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)

    def px(self, x, y, color, alpha=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 1.0:
                self.buf[i:i + 3] = bytes(color)
            elif alpha > 0.0:
                for k in range(3):
                    self.buf[i + k] = round(
                        self.buf[i + k] * (1 - alpha) + color[k] * alpha)

    def rect(self, x, y, w, h, color, alpha=1.0):
        x0, y0 = max(0, round(x)), max(0, round(y))
        x1, y1 = min(self.w, round(x + w)), min(self.h, round(y + h))
        if alpha >= 1.0:
            row = bytes(color) * max(0, x1 - x0)
            for yy in range(y0, y1):
                i = (yy * self.w + x0) * 3
                self.buf[i:i + len(row)] = row
        else:
            for yy in range(y0, y1):
                for xx in range(x0, x1):
                    self.px(xx, yy, color, alpha)

    def rrect(self, x, y, w, h, r, color, alpha=1.0):
        # scanline spans with rounded-corner inset per row
        r = min(r, w / 2, h / 2)
        for yy in range(max(0, round(y)), min(self.h, round(y + h))):
            inset = 0.0
            for edge in (y + r - yy, yy - (y + h - r - 1)):
                if edge > 0:
                    inset = max(inset,
                                r - math.sqrt(max(0.0, r * r - edge * edge)))
            self.rect(x + inset, yy, w - 2 * inset, 1, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for yy in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            dy = (yy - cy) / ry
            if abs(dy) > 1.0:
                continue
            hw = rx * math.sqrt(1.0 - dy * dy)
            x0, x1 = round(cx - hw), round(cx + hw)
            self.rect(x0, yy, x1 - x0, 1, color, alpha)
            self.px(x0 - 1, yy, color, alpha * 0.45)
            self.px(x1, yy, color, alpha * 0.45)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def line(self, x1, y1, x2, y2, width, color, alpha=1.0):
        pad = width / 2 + 1
        dx, dy = x2 - x1, y2 - y1
        ln2 = dx * dx + dy * dy or 1.0
        for yy in range(max(0, int(min(y1, y2) - pad)),
                        min(self.h, int(max(y1, y2) + pad + 1))):
            for xx in range(max(0, int(min(x1, x2) - pad)),
                            min(self.w, int(max(x1, x2) + pad + 1))):
                t = min(1.0, max(0.0, ((xx - x1) * dx + (yy - y1) * dy) / ln2))
                d = math.hypot(xx - (x1 + t * dx), yy - (y1 + t * dy))
                cov = min(1.0, max(0.0, width / 2 + 0.5 - d))
                if cov > 0:
                    self.px(xx, yy, color, alpha * cov)

    def poly(self, pts, color, alpha=1.0):
        ys = [p[1] for p in pts]
        n = len(pts)
        for yy in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            nodes = []
            j = n - 1
            for i in range(n):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > yy) != (yj > yy):
                    nodes.append((xj - xi) * (yy - yi) / (yj - yi) + xi)
                j = i
            nodes.sort()
            for k in range(0, len(nodes) - 1, 2):
                x0 = max(0, round(nodes[k]))
                x1 = min(self.w, round(nodes[k + 1]))
                if x1 > x0:
                    self.rect(x0, yy, x1 - x0, 1, color, alpha)

    def text_w(self, s, scale):
        return max(0.0, (len(s) * ADV - (ADV - 5)) * scale)

    def text(self, x, y, s, scale, color, bold=False, alpha=1.0):
        offs = [(0, 0)]
        if bold:
            offs += [(max(1, round(scale * 0.24)), 0)]
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch, FONT["?"])
            gx = x + ci * ADV * scale
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "#":
                        for ox, oy in offs:
                            x0 = round(gx + col * scale) + ox
                            x1 = round(gx + (col + 1) * scale) + ox
                            y0 = round(y + row * scale) + oy
                            y1 = round(y + (row + 1) * scale) + oy
                            self.rect(x0, y0, x1 - x0, y1 - y0, color, alpha)
        return self.text_w(s, scale)

    def text_c(self, cx, y, s, scale, color, bold=False):
        return self.text(cx - self.text_w(s, scale) / 2, y, s, scale, color, bold)

    def wrap(self, s, max_w, scale):
        lines, cur = [], ""
        for word in s.split():
            trial = (cur + " " + word).strip()
            if cur and self.text_w(trial, scale) > max_w:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        if cur:
            lines.append(cur)
        return lines

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)
            raw += self.buf[yy * stride:(yy + 1) * stride]

        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)
        return len(png)


WHITE = (255, 255, 255)
INK = (24, 24, 30)
GREY = (110, 112, 122)

# app label, time, icon kind, icon colour, message
NOTIFS = [
    ("ALARM", "7:00", "clock", (242, 140, 40),
     "Snoozed 9 times. A personal best."),
    ("MOM", "7:12", "heart", (232, 76, 110),
     "Good luck today. Wear the blue shirt."),
    ("BANK", "7:20", "bank", (38, 132, 96),
     "Balance: $6.42. The shirt was $60."),
    ("DELIVERY", "7:31", "box", (196, 110, 44),
     "Your breakfast is at the wrong house."),
    ("MAPS", "8:46", "pin", (52, 120, 216),
     "Interview in 14 min. You are 47 min away."),
    ("BOSS", "now", "case", (96, 84, 180),
     "No rush! We moved it to tomorrow."),
]


def icon(c, kind, cx, cy, s):
    """Generic white glyph centred at (cx, cy), roughly s px across."""
    u = s / 2
    if kind == "clock":
        c.circle(cx, cy + 2, u * 0.78, WHITE)
        c.line(cx, cy + 2, cx, cy - u * 0.48, 4.4, (242, 140, 40))
        c.line(cx, cy + 2, cx + u * 0.42, cy + u * 0.2, 4.4, (242, 140, 40))
        c.line(cx - u * 0.72, cy - u * 0.62, cx - u * 0.4, cy - u * 0.34,
               5, WHITE)
        c.line(cx + u * 0.72, cy - u * 0.62, cx + u * 0.4, cy - u * 0.34,
               5, WHITE)
    elif kind == "heart":
        c.circle(cx - u * 0.38, cy - u * 0.3, u * 0.42, WHITE)
        c.circle(cx + u * 0.38, cy - u * 0.3, u * 0.42, WHITE)
        c.poly([(cx - u * 0.78, cy - u * 0.12), (cx + u * 0.78, cy - u * 0.12),
                (cx, cy + u * 0.85)], WHITE)
    elif kind == "bank":
        c.poly([(cx - u * 0.85, cy - u * 0.35), (cx, cy - u * 0.85),
                (cx + u * 0.85, cy - u * 0.35)], WHITE)
        for ox in (-0.58, -0.2, 0.2, 0.58):
            c.rect(cx + ox * u - 3, cy - u * 0.18, 6, u * 0.72, WHITE)
        c.rect(cx - u * 0.85, cy + u * 0.62, u * 1.7, 6, WHITE)
    elif kind == "box":
        c.poly([(cx - u * 0.8, cy - u * 0.3), (cx, cy - u * 0.72),
                (cx + u * 0.8, cy - u * 0.3), (cx + u * 0.8, cy + u * 0.55),
                (cx, cy + u * 0.9), (cx - u * 0.8, cy + u * 0.55)], WHITE)
        c.line(cx - u * 0.8, cy - u * 0.3, cx, cy + u * 0.08, 4, (196, 110, 44))
        c.line(cx + u * 0.8, cy - u * 0.3, cx, cy + u * 0.08, 4, (196, 110, 44))
        c.line(cx, cy + u * 0.08, cx, cy + u * 0.9, 4, (196, 110, 44))
    elif kind == "pin":
        c.circle(cx, cy - u * 0.22, u * 0.62, WHITE)
        c.poly([(cx - u * 0.5, cy + u * 0.18), (cx + u * 0.5, cy + u * 0.18),
                (cx, cy + u * 0.95)], WHITE)
        c.circle(cx, cy - u * 0.22, u * 0.27, (52, 120, 216))
    elif kind == "case":
        c.rrect(cx - u * 0.85, cy - u * 0.38, u * 1.7, u * 1.15, 7, WHITE)
        c.rrect(cx - u * 0.34, cy - u * 0.78, u * 0.68, u * 0.44, 6, WHITE)
        c.rrect(cx - u * 0.2, cy - u * 0.66, u * 0.4, u * 0.3, 4, (96, 84, 180))
        c.rect(cx - u * 0.85, cy + u * 0.08, u * 1.7, 5, (96, 84, 180))
        c.rrect(cx - 8, cy - 2, 16, 13, 3, (96, 84, 180))


def wallpaper(c, x, y, w, h, r):
    """Dusk gradient with moon, stars and hills, clipped to rounded screen."""
    stops = [(24, 28, 72), (52, 62, 128), (36, 110, 140), (238, 156, 92)]
    for yy in range(round(y), round(y + h)):
        t = (yy - y) / h
        if t < 0.45:
            col = lerp(stops[0], stops[1], t / 0.45)
        elif t < 0.78:
            col = lerp(stops[1], stops[2], (t - 0.45) / 0.33)
        else:
            col = lerp(stops[2], stops[3], (t - 0.78) / 0.22)
        # rounded-corner inset for this row
        inset = 0
        for edge in (y + r - yy, yy - (y + h - r - 1)):
            if edge > 0:
                inset = max(inset, r - math.sqrt(max(0.0, r * r - edge * edge)))
        c.rect(x + inset, yy, w - 2 * inset, 1, col)
    # stars
    v = 1234567
    for _ in range(90):
        v = (v * 1103515245 + 12345) % 2147483648
        sx = x + 24 + (v % int(w - 48))
        v = (v * 1103515245 + 12345) % 2147483648
        sy = y + 30 + (v % int(h * 0.42))
        c.circle(sx, sy, 1.8, WHITE, 0.75)
    # moon
    c.circle(x + w - 108, y + 128, 34, (250, 240, 214), 0.95)
    c.circle(x + w - 124, y + 116, 30, (44, 54, 116), 0.9)
    # hills silhouette along the bottom
    pts = [(x, y + h)]
    for i in range(25):
        t = i / 24
        pts.append((x + t * w,
                    y + h - 66 - 52 * math.sin(t * 5.4 + 0.8)
                    - 26 * math.sin(t * 11.0)))
    pts.append((x + w, y + h))
    c.poly(pts, (18, 30, 52), 0.88)


def draw():
    c = Canvas()
    # backdrop: deep, quiet, so the phone screen is the whole joke
    for yy in range(H):
        c.rect(0, yy, W, 1, lerp((26, 26, 38), (10, 10, 16), yy / H))
    # (no backdrop glow: a clean dark surround reads more like a photo
    # of a phone screen than a staged graphic)

    px, py, pw, ph = 150, 24, 724, 976
    c.rrect(px + 10, py + 18, pw, ph, 58, (0, 0, 0), 0.55)   # shadow
    c.rect(px - 4, py + 210, 5, 92, (52, 52, 60))             # side buttons
    c.rect(px - 4, py + 322, 5, 58, (52, 52, 60))
    c.rect(px + pw - 1, py + 252, 5, 120, (52, 52, 60))
    c.rrect(px, py, pw, ph, 58, (16, 16, 20))                 # frame
    sx, sy, sw, sh = px + 13, py + 13, pw - 26, ph - 26
    wallpaper(c, sx, sy, sw, sh, 46)

    # status bar
    c.text(sx + 34, sy + 20, "8:57", 2.7, WHITE, bold=True)
    bx = sx + sw - 168
    for i in range(4):                                        # signal bars
        c.rrect(bx + i * 11, sy + 38 - i * 6, 7, 8 + i * 6, 2, WHITE)
    for rr in (16, 10):                                       # wifi arcs
        for i in range(13):
            a = math.pi * (1.18 + i / 12 * 0.64)
            c.circle(bx + 74 + rr * math.cos(a), sy + 40 + rr * math.sin(a),
                     2.6, WHITE)
    c.circle(bx + 74, sy + 40, 3, WHITE)
    c.rrect(bx + 102, sy + 22, 46, 22, 6, WHITE, 0.45)        # battery
    c.rrect(bx + 105, sy + 25, 30, 16, 4, (248, 196, 72))
    c.rrect(bx + 150, sy + 28, 4, 10, 2, WHITE, 0.6)
    c.rrect(512 - 74, sy + 16, 148, 34, 17, (8, 8, 12))       # island
    c.circle(512 + 48, sy + 33, 7, (30, 36, 54))

    # lock + date + big time
    c.rrect(512 - 13, sy + 68, 26, 20, 5, WHITE, 0.92)
    for i in range(13):
        a = math.pi * (1 - i / 12)
        c.circle(512 + 10 * math.cos(a), sy + 68 - 10 * math.sin(a), 3.2, WHITE)
    c.text_c(512, sy + 100, "Sunday, 6 December", 3.0, WHITE, bold=True)
    c.text_c(512, sy + 130, "8:57", 11.0, WHITE, bold=True)

    # notification stack
    cx0, cw, chh, gap = sx + 24, sw - 48, 96, 10
    cy0 = sy + 222
    for i, (app, when, kind, colour, msg) in enumerate(NOTIFS):
        y = cy0 + i * (chh + gap)
        c.rrect(cx0 + 2, y + 4, cw, chh, 24, (10, 14, 34), 0.35)
        c.rrect(cx0, y, cw, chh, 24, WHITE, 0.94)
        c.rrect(cx0 + 18, y + 19, 58, 58, 15, colour)
        icon(c, kind, cx0 + 47, y + 48, 44)
        tx = cx0 + 96
        c.text(tx, y + 12, app, 2.45, GREY, bold=True)
        c.text(cx0 + cw - 24 - c.text_w(when, 2.3), y + 13, when, 2.3, GREY)
        if when == "now":
            c.circle(cx0 + cw - 24 - c.text_w(when, 2.3) - 18, y + 21, 7,
                     (232, 52, 52))
        ly = y + 34
        for ln in c.wrap(msg, cw - 120, 4.05)[:2]:
            c.text(tx, ly, ln, 4.05, INK, bold=True)
            ly += 30

    # typing indicator punchline pill
    ty = cy0 + 6 * (chh + gap) + 2
    pill_w = 430
    c.rrect(512 - pill_w / 2 + 2, ty + 4, pill_w, 54, 27, (10, 14, 34), 0.35)
    c.rrect(512 - pill_w / 2, ty, pill_w, 54, 27, WHITE, 0.94)
    c.rrect(512 - pill_w / 2 + 14, ty + 9, 38, 38, 11, (232, 76, 110))
    icon(c, "heart", 512 - pill_w / 2 + 33, ty + 28, 28)
    label = "Mom is typing"
    lx = 512 - pill_w / 2 + 66
    c.text(lx, ty + 14, label, 3.4, INK, bold=True)
    dx = lx + c.text_w(label, 3.4) + 22
    for i, rr in enumerate((6, 7.5, 6)):
        c.circle(dx + i * 24, ty + 30, rr, (150, 152, 164))

    # flashlight / camera + home bar
    for bx2, kind in ((sx + 64, "torch"), (sx + sw - 64, "cam")):
        c.circle(bx2, sy + sh - 58, 27, (16, 20, 38), 0.55)
        if kind == "torch":
            c.poly([(bx2 - 7, sy + sh - 72), (bx2 + 7, sy + sh - 72),
                    (bx2 + 4, sy + sh - 58), (bx2 - 4, sy + sh - 58)], WHITE)
            c.rrect(bx2 - 4, sy + sh - 58, 8, 16, 3, WHITE)
        else:
            c.rrect(bx2 - 15, sy + sh - 70, 30, 23, 6, WHITE)
            c.circle(bx2, sy + sh - 58, 7.5, (16, 20, 38), 0.85)
            c.circle(bx2, sy + sh - 58, 3.4, WHITE)
    c.rrect(512 - 84, sy + sh - 22, 168, 7, 3.5, WHITE, 0.92)
    return c


def main():
    canvas = draw()
    candidates = ["/output/entry.png",
                  os.path.join(os.getcwd(), "output", "entry.png")]
    last_err = None
    for path in candidates:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            size = canvas.save_png(path)
        except OSError as exc:
            last_err = exc
            continue
        try:
            os.chmod(path, 0o644)
        except OSError:
            pass
        print(f"wrote {path} ({W}x{H}, {size} bytes)")
        return 0
    print(f"error: could not write entry.png: {last_err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
