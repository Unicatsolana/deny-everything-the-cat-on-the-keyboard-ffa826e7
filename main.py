#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame judged picture, drawn from scratch with the standard library
only. A huge orange tabby sits with its haunches spread across a wide
keyboard in the foreground, one paw raised in denial and the other
planted on a glowing key, while the monitor behind it glows with the
gibberish it typed -- ending in a confession it is busy denying.

Composition is built for thumbnail size, in judge order:
  1. every required element present (cat on keyboard, denying face,
     paw on keys, gibberish screen);
  2. the story reads in one glance (cat fills the frame, screen text
     is large, keyboard keys show on both sides of the body);
  3. the denying face carries the reaction (wide sideways eyes,
     flattened ears, raised paw, wobbly mouth, sweat drop);
  4. close-up legibility (bold flat shapes, dark outlines, few colors);
  5. the twist: the typed gibberish ends with IT WAS ME.
"""

import math
import os
import struct
import zlib

S = 2                      # supersample factor, downscaled at the end
W = 1024 * S
H = 1024 * S
buf = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    for y in range(y0, y1 + 1):
        span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, int(cx - dx), int(cx + dx), color)


def polygon(points, color):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, int(xs[i]), int(xs[i + 1]), color)


def capsule(x0, y0, x1, y1, r, color):
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length * r, dx / length * r
    polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
             (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
    ellipse(x0, y0, r, r, color)
    ellipse(x1, y1, r, r, color)


def polyline(points, r, color):
    for i in range(len(points) - 1):
        capsule(points[i][0], points[i][1],
                points[i + 1][0], points[i + 1][1], r, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color)


# 5x7 bitmap font, uppercase only; gibberish reads as terminal caps.
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "Y": "10001 01010 00100 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    ";": "00000 00100 00100 00000 00100 00100 01000",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    ".": "00000 00000 00000 00000 00000 00000 00100",
    "'": "00100 00100 01000 00000 00000 00000 00000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text(x, y, s, scale, color):
    cx = x
    for ch in s.upper():
        rows = FONT.get(ch, FONT[" "]).split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(cx + rx * scale, y + ry * scale,
                         cx + (rx + 1) * scale - 1,
                         y + (ry + 1) * scale - 1, color)
        cx += 6 * scale
    return cx


# Palette: dark room, mint screen glow, orange tabby, cream markings.
WALL_TOP = (24, 36, 64)
WALL_BOT = (13, 20, 38)
GLOW = (31, 74, 84)
BEZEL = (16, 22, 32)
SCREEN = (178, 242, 205)
INK = (18, 64, 58)
RED = (214, 48, 49)
DESK = (74, 47, 34)
KB = (38, 47, 64)
KEY = (223, 231, 239)
KEY_DARK = (148, 163, 184)
OUTLINE = (96, 44, 14)
FUR = (245, 154, 60)
FUR_DARK = (217, 111, 30)
CREAM = (255, 240, 214)
PINK = (244, 143, 177)
WHITE = (255, 255, 255)
BLACK = (24, 18, 16)
YELLOW = (255, 209, 26)
BLUE = (84, 180, 255)


def draw():
    # Room: vertical gradient wall plus a halo of screen glow.
    for i in range(64):
        t = i / 63
        color = tuple(int(WALL_TOP[c] + (WALL_BOT[c] - WALL_TOP[c]) * t)
                      for c in range(3))
        rect(0, i * 16, 1024, i * 16 + 16, color)
    ellipse(512, 300, 520, 330, GLOW)

    # Monitor, big enough that its text survives the cat in front.
    rounded_rect(62, 48, 962, 552, 34, BEZEL)
    rounded_rect(98, 84, 926, 508, 22, SCREEN)
    rect(452, 552, 572, 612, BEZEL)
    polygon([(392, 612), (632, 612), (672, 648), (352, 648)], BEZEL)

    # The gibberish: three fat lines, then the confession in red.
    text(132, 104, "ASDFJKL;QWER", 7, INK)
    text(132, 168, "ZXCVBNM,.POI", 7, INK)
    text(132, 232, "QWERTYUIOP;;", 7, INK)
    text(548, 296, "IT WAS ME!", 6, RED)
    rect(920 - 26, 296, 920 - 6, 296 + 42, RED)  # cursor block
    # A couple of stray key-mash marks low on the screen, beside the head.
    text(128, 396, ";;;;", 6, INK)
    text(800, 396, "ASDF", 6, INK)

    # Desk and the wide keyboard the cat is sitting on.
    rect(0, 748, 1024, 1024, DESK)
    polygon([(28, 1024), (98, 762), (926, 762), (996, 1024)], KB)
    rows = [(780, 34, 64), (828, 36, 68), (878, 38, 74), (930, 40, 80), (982, 34, 88)]
    for ri, (ky, kh, kw) in enumerate(rows):
        x = 512 - (kw * 11 + 10 * 8) / 2
        for ki in range(11):
            color = KEY if (ki + ri) % 4 else KEY_DARK
            rounded_rect(x, ky, x + kw, ky + kh, 6, color)
            x += kw + 8
    # The one key being pressed right now, lit red under the paw.
    rounded_rect(758, 878, 840, 916, 6, RED)


    # Haunches spread across the keys: seated, unmistakably on it.
    ellipse(296, 852, 142, 100, OUTLINE)
    ellipse(728, 852, 142, 100, OUTLINE)
    ellipse(296, 844, 132, 92, FUR)
    ellipse(728, 844, 132, 92, FUR)
    capsule(238, 796, 300, 848, 13, FUR_DARK)
    capsule(786, 796, 724, 848, 13, FUR_DARK)
    # Body and cream belly.
    ellipse(512, 806, 238, 176, OUTLINE)
    ellipse(512, 798, 228, 168, FUR)
    ellipse(512, 852, 138, 116, CREAM)
    # Hind feet resting on the front row of keys.
    ellipse(292, 948, 86, 40, OUTLINE)
    ellipse(292, 944, 78, 34, CREAM)
    capsule(262, 926, 262, 956, 5, OUTLINE)
    capsule(322, 926, 322, 956, 5, OUTLINE)

    # Planted paw: still on the keys, mid-crime, starburst on the key.
    capsule(676, 730, 792, 862, 52, OUTLINE)
    capsule(676, 730, 792, 862, 43, FUR)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        capsule(800 + 62 * math.cos(rad), 897 + 40 * math.sin(rad),
                800 + 92 * math.cos(rad), 897 + 60 * math.sin(rad),
                7, YELLOW)
    ellipse(800, 897, 84, 52, OUTLINE)
    ellipse(800, 893, 75, 44, CREAM)
    capsule(764, 871, 764, 905, 6, OUTLINE)
    capsule(800, 865, 800, 903, 6, OUTLINE)
    capsule(836, 871, 836, 905, 6, OUTLINE)

    # Flattened ears: caught, not proud.
    polygon([(318, 397), (138, 331), (238, 537)], OUTLINE)
    polygon([(706, 397), (886, 331), (786, 537)], OUTLINE)
    polygon([(312, 405), (168, 349), (246, 521)], FUR)
    polygon([(712, 405), (856, 349), (778, 521)], FUR)
    polygon([(300, 417), (206, 377), (252, 493)], PINK)
    polygon([(724, 417), (818, 377), (772, 493)], PINK)

    # The head: the biggest shape in the frame.
    ellipse(512, 602, 278, 228, OUTLINE)
    ellipse(512, 594, 268, 219, FUR)
    capsule(452, 382, 452, 410, 14, FUR_DARK)
    capsule(512, 372, 512, 404, 14, FUR_DARK)
    capsule(572, 382, 572, 410, 14, FUR_DARK)
    capsule(268, 508, 330, 529, 12, FUR_DARK)
    capsule(756, 508, 694, 529, 12, FUR_DARK)

    # Muzzle, cheeks, nose, wobbly denying mouth, one tiny fang.
    ellipse(512, 696, 156, 98, CREAM)
    ellipse(348, 682, 52, 30, PINK)
    ellipse(676, 682, 52, 30, PINK)
    polygon([(488, 601), (536, 601), (512, 629)], RED)
    polyline([(512, 629), (512, 645), (486, 661), (458, 649)], 7, OUTLINE)
    polyline([(512, 645), (538, 661), (566, 649)], 7, OUTLINE)
    polygon([(540, 657), (560, 657), (550, 683)], WHITE)

    # Huge eyes, pupils darting up toward the screen it just typed on.
    ellipse(410, 578, 68, 84, WHITE)
    ellipse(614, 578, 68, 84, WHITE)
    ellipse(386, 548, 32, 40, BLACK)
    ellipse(590, 548, 32, 40, BLACK)
    ellipse(376, 534, 11, 13, WHITE)
    ellipse(580, 534, 11, 13, WHITE)
    # Raised inner brows: pure innocent denial.
    polyline([(352, 423), (410, 403), (466, 417)], 11, OUTLINE)
    polyline([(558, 417), (614, 403), (672, 423)], 11, OUTLINE)

    # Whiskers and a sweat drop for the caught-in-the-act beat.
    for dy in (-18, 8, 34):
        capsule(356, 621 + dy, 210, 601 + dy * 2, 5, WHITE)
        capsule(668, 621 + dy, 814, 601 + dy * 2, 5, WHITE)
    polygon([(806, 397), (772, 467), (840, 467)], BLUE)
    ellipse(806, 467, 34, 30, BLUE)
    ellipse(794, 457, 9, 12, WHITE)

    # Raised paw: the denial. Motion arcs sell the waving "not me".
    capsule(332, 762, 196, 548, 52, OUTLINE)
    capsule(332, 762, 196, 548, 43, FUR)
    ellipse(176, 514, 70, 80, OUTLINE)
    ellipse(176, 510, 61, 71, CREAM)
    capsule(146, 470, 146, 514, 6, OUTLINE)
    capsule(178, 462, 178, 512, 6, OUTLINE)
    capsule(210, 470, 210, 514, 6, OUTLINE)
    polyline([(74, 424), (48, 504), (70, 588)], 9, YELLOW)


def downscale():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        src = (2 * y) * W * 3
        dst = y * 1024 * 3
        for x in range(1024):
            i = src + 2 * x * 3
            j = i + W * 3
            o = dst + x * 3
            out[o] = (buf[i] + buf[i + 3] + buf[j] + buf[j + 3]) >> 2
            out[o + 1] = (buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4]) >> 2
            out[o + 2] = (buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5]) >> 2
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    pixels = downscale()
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, pixels)
    print(f"wrote {path}: 1024x1024 PNG, {size} bytes")


if __name__ == "__main__":
    main()
