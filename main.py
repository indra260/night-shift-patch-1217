#!/usr/bin/env python3
"""Night Shift Operator mission patch, drawn from scratch in pure stdlib.

One 1024x1024 PNG: a navy mission patch on a warm cream card, a giant gold
crescent cradling a cream robot operator with orange comms ear-caps, teal
visor eyes, stitched rings, and bold screen-print lettering.
Rendered at 2x and box-downsampled for clean edges; fully deterministic.
"""
import math
import os
import struct
import zlib

SS = 2            # supersample factor
W = 1024 * SS
H = 1024 * SS

CREAM = (246, 231, 196)
CARD = (238, 220, 182)
NAVY = (11, 27, 56)
NAVY_RAY = (17, 44, 78)
DARK = (7, 13, 27)
ORANGE = (244, 112, 36)
GOLD = (250, 184, 64)
TEAL = (32, 196, 190)
TEAL_DARK = (14, 122, 128)

buf = bytearray(W * H * 3)


def put_row(y, x0, x1, colour):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    start = (y * W + x0) * 3
    buf[start:start + (x1 - x0 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, colour):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        put_row(y, int(x0 * SS), int(x1 * SS), colour)


def circle(cx, cy, r, colour):
    cyi, ri = int(cy * SS), int(r * SS)
    for dy in range(-ri, ri + 1):
        half = int(math.sqrt(max(0, ri * ri - dy * dy)))
        put_row(cyi + dy, int(cx * SS) - half, int(cx * SS) + half, colour)


def ellipse(cx, cy, rx, ry, colour):
    cyi, ryi = int(cy * SS), int(ry * SS)
    for dy in range(-ryi, ryi + 1):
        half = int(rx * SS * math.sqrt(max(0.0, 1.0 - (dy / ryi) ** 2))) if ryi else 0
        put_row(cyi + dy, int(cx * SS) - half, int(cx * SS) + half, colour)


def ring(cx, cy, r_out, r_in, colour):
    cyi, ro, ri = int(cy * SS), int(r_out * SS), int(r_in * SS)
    for dy in range(-ro, ro + 1):
        half_o = int(math.sqrt(max(0, ro * ro - dy * dy)))
        if abs(dy) < ri:
            half_i = int(math.sqrt(max(0, ri * ri - dy * dy)))
            put_row(cyi + dy, int(cx * SS) - half_o, int(cx * SS) - half_i, colour)
            put_row(cyi + dy, int(cx * SS) + half_i, int(cx * SS) + half_o, colour)
        else:
            put_row(cyi + dy, int(cx * SS) - half_o, int(cx * SS) + half_o, colour)


def polygon(points, colour, clip_circle=None):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            x0, x1 = int(nodes[i]), int(nodes[i + 1])
            if clip_circle is not None:
                ccx, ccy, cr = clip_circle
                dy = y - ccy * SS
                if abs(dy) > cr * SS:
                    continue
                half = int(math.sqrt((cr * SS) ** 2 - dy * dy))
                x0 = max(x0, int(ccx * SS) - half)
                x1 = min(x1, int(ccx * SS) + half)
            put_row(y, x0, x1, colour)


def rounded_rect(x0, y0, x1, y1, r, colour):
    rect(x0 + r, y0, x1 - r, y1, colour)
    rect(x0, y0 + r, x1, y1 - r, colour)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, colour)


def thick_line(x0, y0, x1, y1, width, colour):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, colour)


def sparkle(cx, cy, r, colour):
    polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
             (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
             (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
             (cx - r * 0.22, cy - r * 0.22)], colour)


# 5x7 bitmap glyphs, written for this patch (only the letters it needs).
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    " ": ("00000",) * 7,
}


def text(cx, y, s, scale, colour):
    width = (len(s) * 6 - 1) * scale
    x = cx - width / 2
    for ch in s:
        glyph = GLYPHS[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale,
                         colour)
        x += 6 * scale
    return width


def draw():
    rect(0, 0, 1023, 1023, CARD)
    # faint card border, screen-print plate feel
    ring(512, 512, 505, 498, ORANGE)

    # patch disc
    circle(512, 512, 472, NAVY)

    # retro sunburst rays, clipped to the disc, low contrast
    for i in range(24):
        if i % 2:
            continue
        a0 = i * math.pi / 12
        a1 = a0 + math.pi / 12
        polygon([(560, 540),
                 (560 + 560 * math.cos(a0), 540 + 560 * math.sin(a0)),
                 (560 + 560 * math.cos(a1), 540 + 560 * math.sin(a1))],
                NAVY_RAY, clip_circle=(512, 512, 470))

    # giant gold crescent cradling the operator from the left
    circle(320, 535, 312, GOLD)
    circle(438, 478, 278, NAVY)
    ring(512, 512, 580, 472, CARD)  # clip crescent to the patch disc
    # repaint rays lost under the crescent cut is unnecessary: navy is fine

    # stars on the open right side
    sparkle(862, 300, 30, CREAM)
    sparkle(905, 470, 20, TEAL)
    sparkle(838, 660, 24, CREAM)
    circle(790, 205, 8, CREAM)
    circle(915, 600, 7, GOLD)

    # shoulders / flight suit behind the banner
    polygon([(360, 855), (415, 705), (705, 705), (760, 855)], TEAL_DARK)
    polygon([(505, 855), (560, 745), (615, 855)], ORANGE)
    circle(560, 800, 17, GOLD)

    # comms ear-caps
    rounded_rect(300, 470, 365, 645, 30, ORANGE)
    rounded_rect(755, 470, 820, 645, 30, ORANGE)
    circle(332, 557, 17, DARK)
    circle(787, 557, 17, DARK)

    # robot head: one bold cream silhouette
    rounded_rect(345, 320, 775, 730, 150, CREAM)
    # visor
    rounded_rect(395, 435, 725, 615, 90, DARK)
    # glowing eyes
    ellipse(490, 525, 42, 52, TEAL)
    ellipse(630, 525, 42, 52, TEAL)
    circle(476, 503, 13, CREAM)
    circle(616, 503, 13, CREAM)
    # mouth grille
    for i in range(3):
        rounded_rect(495, 648 + i * 24, 625, 662 + i * 24, 7, NAVY)

    # antenna + beacon
    thick_line(560, 330, 560, 252, 16, CREAM)
    circle(560, 232, 30, ORANGE)
    circle(560, 232, 13, GOLD)

    # stitched patch rings
    ring(512, 512, 472, 452, CREAM)
    for i in range(72):
        a = i * math.pi / 36
        circle(512 + 440 * math.cos(a), 512 + 440 * math.sin(a), 6, ORANGE)

    # lettering: straight, huge, inside the chord
    text(512, 142, "NIGHT SHIFT", 8, CREAM)
    # small shift-clock numerals flanking the beacon line
    text(828, 728, "03:00", 4, TEAL)
    # sparkles in the crescent's navy hollow + screen-print corner ticks
    sparkle(262, 368, 24, CREAM)
    sparkle(218, 585, 17, TEAL)
    for cx, cy, sx, sy in ((52, 52, 1, 1), (972, 52, -1, 1),
                           (52, 972, 1, -1), (972, 972, -1, -1)):
        thick_line(cx, cy, cx + 44 * sx, cy, 7, ORANGE)
        thick_line(cx, cy, cx, cy + 44 * sy, 7, ORANGE)
    # chest insignia dots on the flight suit
    circle(455, 792, 11, GOLD)
    circle(665, 792, 11, GOLD)

    # OPERATOR banner sewn across the patch foot
    rounded_rect(232, 838, 792, 938, 26, ORANGE)
    ring(512, 512, 472, 452, CREAM)  # keep ring crisp above banner overlap sides
    rounded_rect(232, 838, 792, 938, 26, ORANGE)
    text(512, 856, "OPERATOR", 9, DARK)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        src0 = (2 * y) * W * 3
        src1 = (2 * y + 1) * W * 3
        dst = y * 1024 * 3
        for x in range(1024):
            s0 = src0 + 6 * x
            s1 = src1 + 6 * x
            d = dst + 3 * x
            out[d] = (buf[s0] + buf[s0 + 3] + buf[s1] + buf[s1 + 3]) // 4
            out[d + 1] = (buf[s0 + 1] + buf[s0 + 4] + buf[s1 + 1] + buf[s1 + 4]) // 4
            out[d + 2] = (buf[s0 + 2] + buf[s0 + 5] + buf[s1 + 2] + buf[s1 + 5]) // 4
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * 3072:(y + 1) * 3072] for y in range(1024))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    path = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    write_png(path, downsample())


if __name__ == "__main__":
    main()
