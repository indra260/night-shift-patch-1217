"""Night Shift Operator: retro-futuristic mission patch.

Draws one 1024x1024 PNG to /output/entry.png with a hand-written
stdlib PNG encoder: a cream robot operator head with a glowing
teal visor inside a navy mission patch, crescent moon, sparkle
stars, an orange orbit ring, and crisp NIGHT SHIFT / OPERATOR
lettering from a small built-in bitmap font. Deterministic.
"""
import binascii
import math
import os
import struct
import zlib

W = H = 1024
NAVY = (11, 16, 38)
PATCH = (16, 27, 60)
CREAM = (246, 234, 205)
ORANGE = (244, 124, 32)
TEAL = (45, 212, 191)
DARK = (8, 12, 30)

px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, c)


def circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                put(x, y, c)


def ring(cx, cy, r, thick, c):
    for y in range(cy - r - thick, cy + r + thick + 1):
        for x in range(cx - r - thick, cx + r + thick + 1):
            d = math.hypot(x - cx, y - cy)
            if r - thick / 2 <= d <= r + thick / 2:
                put(x, y, c)


def rrect(x0, y0, x1, y1, rad, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            qx = min(max(x, x0 + rad), x1 - rad)
            qy = min(max(y, y0 + rad), y1 - rad)
            if (x - qx) ** 2 + (y - qy) ** 2 <= rad * rad or \
                    (x0 + rad <= x < x1 - rad) or (y0 + rad <= y < y1 - rad):
                if x0 <= x < x1 and y0 <= y < y1:
                    put(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if y0 == y1:
                continue
            if min(y0, y1) <= y < max(y0, y1):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(round(xs[i]), y, round(xs[i + 1]) + 1, y + 1, c)


def line(x0, y0, x1, y1, thick, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = round(x0 + (x1 - x0) * s / steps)
        y = round(y0 + (y1 - y0) * s / steps)
        circle(x, y, thick // 2, c)


def sparkle(cx, cy, r, c):
    for d in range(-r, r + 1):
        wdt = max(1, int(6 * (1 - abs(d) / r)))
        rect(cx - wdt // 2, cy + d, cx + wdt // 2 + 1, cy + d + 1, c)
        rect(cx + d, cy - wdt // 2, cx + d + 1, cy + wdt // 2 + 1, c)


FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    " ": ["00000"] * 7,
}


def text(s, cx, y, scale, c):
    width = len(s) * 6 * scale - scale
    x = cx - width // 2
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale


def draw():
    rect(0, 0, W, H, NAVY)
    # patch body: cream rim, orange pinstripe, navy field
    circle(512, 512, 472, CREAM)
    circle(512, 512, 448, ORANGE)
    circle(512, 512, 432, PATCH)
    # stitched dashed ring just inside the rim
    for a in range(0, 360, 6):
        rad = math.radians(a)
        x = round(512 + 414 * math.cos(rad))
        y = round(512 + 414 * math.sin(rad))
        circle(x, y, 4, CREAM)
    # crescent moon, top left
    circle(268, 300, 72, CREAM)
    circle(300, 278, 64, PATCH)
    # sparkle stars
    sparkle(770, 262, 34, CREAM)
    sparkle(830, 400, 22, TEAL)
    sparkle(196, 520, 24, ORANGE)
    sparkle(742, 640, 18, CREAM)
    for (x, y) in [(700, 180), (330, 180), (160, 380), (880, 540),
                   (240, 680), (820, 700)]:
        circle(x, y, 5, CREAM)
    # orbit ring behind the head, tilted
    for a in range(0, 3600):
        rad = math.radians(a / 10)
        ex, ey = 360 * math.cos(rad), 120 * math.sin(rad)
        tilt = math.radians(-14)
        x = round(512 + ex * math.cos(tilt) - ey * math.sin(tilt))
        y = round(520 + ex * math.sin(tilt) + ey * math.cos(tilt))
        circle(x, y, 7, ORANGE)
    circle(838, 428, 20, TEAL)   # satellite dot on the orbit
    circle(838, 428, 9, CREAM)
    # antenna + beacon
    line(512, 330, 512, 252, 14, CREAM)
    ring(512, 232, 34, 7, ORANGE)
    circle(512, 232, 20, ORANGE)
    circle(512, 232, 9, CREAM)
    # ears
    rrect(288, 452, 336, 566, 18, ORANGE)
    rrect(688, 452, 736, 566, 18, ORANGE)
    circle(312, 509, 13, NAVY)
    circle(712, 509, 13, NAVY)
    # head
    rrect(326, 326, 698, 656, 92, CREAM)
    # visor
    rrect(368, 402, 656, 552, 70, DARK)
    # glowing eyes: two teal pills with cream cores
    rrect(420, 452, 486, 502, 25, TEAL)
    rrect(538, 452, 604, 502, 25, TEAL)
    circle(453, 477, 11, CREAM)
    circle(571, 477, 11, CREAM)
    # mouth: three operator status dots
    for i, c in enumerate((ORANGE, TEAL, ORANGE)):
        circle(472 + i * 40, 596, 10, c)
    # neck + shoulders / uniform with an orange collar V
    rect(472, 656, 552, 692, ORANGE)
    for y in range(688, 768):
        half = 120 + (y - 688) * 2
        rect(512 - half, y, 512 + half, y + 1, TEAL)
    poly([(452, 688), (572, 688), (512, 748)], ORANGE)
    poly([(476, 688), (548, 688), (512, 728)], NAVY)
    circle(512, 752, 14, CREAM)
    circle(512, 752, 7, ORANGE)
    # lettering, sized to clear the orange pinstripe
    text("NIGHT SHIFT", 512, 140, 7, CREAM)
    rrect(222, 782, 802, 878, 26, ORANGE)
    text("OPERATOR", 512, 800, 8, NAVY)
    text("03:00", 512, 902, 5, TEAL)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", binascii.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1024 * 1024, len(png)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path} {len(png)} bytes {W}x{H}")


def main():
    draw()
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    write_png(out)


if __name__ == "__main__":
    main()
