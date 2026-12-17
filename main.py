#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Draws one funny, caption-free picture with the Python standard library only
(zlib + struct PNG encoder, no Pillow): a frantic red twin-bell alarm clock
shouting through a megaphone at an impossibly sleepy orange cat who wears a
sleep mask and refuses to wake up. Writes /output/entry.png (800x800).
"""
import math
import os
import struct
import zlib

W, H = 800, 800

# ---------------------------------------------------------------- palette
WALL = (38, 53, 94)
WALL_DARK = (30, 43, 78)
FLOOR = (122, 82, 48)
FLOOR_LINE = (100, 64, 36)
SKY = (18, 28, 58)
CREAM = (253, 246, 227)
WHITE = (245, 240, 230)
MOON = (250, 240, 190)
GOLD = (242, 183, 5)
RED = (217, 56, 43)
RED_DARK = (178, 38, 28)
ORANGE = (242, 140, 40)
ORANGE_DARK = (214, 108, 20)
PINK = (240, 140, 150)
NAVY = (32, 48, 96)
BLANKET = (201, 79, 79)
BLANKET_DARK = (168, 58, 58)
WOOD = (138, 90, 51)
WOOD_DARK = (110, 70, 38)
BLACK = (30, 30, 34)
GREY = (150, 150, 158)
YELLOW = (255, 214, 64)

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            px(x, y, c)


def disc(cx, cy, r, c):
    r = int(r)
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(x, y, c)


def line(x0, y0, x1, y1, w, c):
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1)) + 1
    r = max(1, w // 2)
    for i in range(n + 1):
        t = i / n
        disc(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), r, c)


def poly(points, c):
    # scanline fill of a simple polygon
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                px(x, y, c)


def arc(cx, cy, r, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        disc(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), max(1, w // 2), c)


def star(cx, cy, r_out, r_in, points, c):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / points
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    poly(pts, c)


def ring(cx, cy, r, w, c):
    for k in range(w):
        arc(cx, cy, r - k // 2, 0, 2 * math.pi, 1, c)


# ---------------------------------------------------------------- scene
# wall + floor
rect(0, 0, W, 560, WALL)
rect(0, 560, W, H, FLOOR)
for y in (620, 690, 755):
    line(0, y, W, y, 3, FLOOR_LINE)
rect(0, 548, W, 562, WOOD_DARK)

# window with crescent moon
rect(58, 58, 262, 262, CREAM)
rect(70, 70, 250, 250, SKY)
line(160, 70, 160, 250, 5, CREAM)
line(70, 160, 250, 160, 5, CREAM)
disc(120, 115, 26, MOON)
disc(132, 108, 23, SKY)
for sx, sy, sr in ((205, 100, 4), (225, 140, 3), (195, 205, 4), (110, 200, 3), (230, 215, 3)):
    star(sx, sy, sr + 3, sr, 4, MOON)

# bed: headboard, mattress, blanket, pillow
rect(48, 430, 752, 560, WOOD)
rect(48, 430, 752, 448, WOOD_DARK)
rect(48, 500, 752, 600, WHITE)
rect(48, 540, 752, 660, BLANKET)
for x in range(90, 740, 90):
    line(x, 540, x, 660, 6, BLANKET_DARK)
# pillow (right side, cat's bed)
ellipse(610, 505, 118, 42, WHITE)
ellipse(610, 500, 118, 40, (255, 252, 244))
ellipse(610, 498, 100, 30, WHITE)

# ---- the cat: orange loaf, fast asleep on the pillow ----
# tail curled around the body
for t in range(0, 101):
    a = math.pi * (0.15 + 0.85 * t / 100)
    tx = int(500 + 150 * math.cos(a) * 0.9)
    ty = int(560 - 95 * math.sin(a))
    disc(tx, ty, 16 - t // 12, ORANGE)
disc(648, 470, 10, ORANGE_DARK)  # tail tip
# body (loaf)
ellipse(585, 545, 135, 62, ORANGE)
ellipse(585, 535, 135, 55, ORANGE)
# stripes on the back
for sx, sy in ((500, 505), (540, 492), (585, 488), (630, 496), (668, 512)):
    line(sx, sy - 14, sx + 8, sy + 14, 7, ORANGE_DARK)
# head (raised so the face clears the megaphone)
disc(548, 452, 58, ORANGE)
# ears
poly([(506, 412), (494, 370), (536, 394)], ORANGE)
poly([(590, 412), (602, 370), (560, 394)], ORANGE)
poly([(508, 406), (500, 380), (526, 394)], PINK)
poly([(588, 406), (596, 380), (570, 394)], PINK)
# sleep mask: dark band across the eyes, tied at the side
ellipse(548, 444, 56, 16, NAVY)
line(604, 444, 648, 430, 5, NAVY)   # strap
line(604, 444, 648, 458, 5, NAVY)
disc(648, 430, 4, NAVY)
disc(648, 458, 4, NAVY)
# nose + mouth (blissful)
poly([(548, 468), (536, 480), (560, 480)], PINK)
arc(548, 482, 12, 0.15 * math.pi, 0.85 * math.pi, 4, ORANGE_DARK)
# whiskers
for wy in (470, 478, 486):
    line(508, wy, 470, wy - 8, 2, CREAM)
    line(588, wy, 626, wy - 8, 2, CREAM)
# front paw tucked under chin, one paw over the ear
ellipse(500, 520, 26, 15, ORANGE)
ellipse(596, 512, 24, 13, ORANGE)
disc(513, 402, 14, ORANGE)  # paw flopped over the ear
# sleep puffs above the cat (no text, just clouds)
for cx, cy, r in ((600, 368, 13), (626, 354, 17), (652, 368, 12)):
    disc(cx, cy, r, (235, 238, 248))
for cx, cy, r in ((630, 322, 10), (652, 312, 13), (672, 324, 9)):
    disc(cx, cy, r, (225, 229, 242))

# ---- the alarm clock: tiny, red, furious, on the bed at the cat's feet ----
# tilt the whole clock a little toward the cat
CX, CY = 300, 455
# legs
line(CX - 34, CY + 62, CX - 48, CY + 92, 10, RED_DARK)
line(CX + 34, CY + 62, CX + 48, CY + 92, 10, RED_DARK)
# bells (twin domes, ringing)
disc(CX - 48, CY - 62, 30, GOLD)
disc(CX + 48, CY - 62, 30, GOLD)
rect(CX - 78, CY - 62, CX - 18, CY - 52, GOLD)
rect(CX + 18, CY - 62, CX + 78, CY - 52, GOLD)
# hammer between the bells
line(CX, CY - 88, CX, CY - 66, 8, RED_DARK)
disc(CX, CY - 90, 9, RED_DARK)
# ringing motion lines around the bells
for bx, by in ((CX - 48, CY - 62), (CX + 48, CY - 62)):
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        x0 = int(bx + 38 * math.cos(a))
        y0 = int(by + 38 * math.sin(a))
        x1 = int(bx + 54 * math.cos(a))
        y1 = int(by + 54 * math.sin(a))
        line(x0, y0, x1, y1, 5, YELLOW)
# body
disc(CX, CY, 78, RED)
disc(CX, CY, 72, RED)
# face
disc(CX, CY, 60, CREAM)
ring(CX, CY, 60, 3, RED_DARK)
# panicked eyes, wide open, staring at the cat
disc(CX - 22, CY - 16, 13, WHITE)
disc(CX + 22, CY - 16, 13, WHITE)
disc(CX - 17, CY - 16, 6, BLACK)
disc(CX + 27, CY - 16, 6, BLACK)
# eyebrows shot up
line(CX - 36, CY - 38, CX - 10, CY - 46, 5, BLACK)
line(CX + 10, CY - 46, CX + 36, CY - 38, 5, BLACK)
# open shouting mouth
ellipse(CX, CY + 24, 15, 11, BLACK)
ellipse(CX, CY + 27, 9, 6, (120, 30, 30))
# clock hands pointing at three o'clock (far too late)
line(CX, CY, CX, CY - 40, 5, BLACK)
line(CX, CY, CX + 38, CY + 4, 5, BLACK)
disc(CX, CY, 6, BLACK)
# little arm waving + arm holding the megaphone
line(CX - 70, CY + 10, CX - 108, CY - 28, 8, RED)
disc(CX - 110, CY - 30, 8, RED)
line(CX + 70, CY + 18, CX + 104, CY + 6, 8, RED)
# megaphone cone aimed at the cat's ear (short, so it never covers the face)
poly([(CX + 100, CY - 12), (CX + 152, CY - 34), (CX + 152, CY + 26), (CX + 100, CY + 24)], (190, 60, 50))
poly([(CX + 144, CY - 34), (CX + 152, CY - 34), (CX + 152, CY + 26), (CX + 144, CY + 26)], GOLD)
# shout waves from the megaphone toward the cat (bouncing off the mask)
for r, w in ((168, 6), (194, 5), (220, 4)):
    arc(CX + 152, CY - 4, r, -0.9, 0.9, w, YELLOW)
# shake lines around the clock body
for ang in (200, 230, 310, 340):
    a = math.radians(ang)
    x0 = int(CX + 84 * math.cos(a))
    y0 = int(CY + 84 * math.sin(a))
    x1 = int(CX + 102 * math.cos(a))
    y1 = int(CY + 102 * math.sin(a))
    line(x0, y0, x1, y1, 5, YELLOW)
# impact star where the clock stomps
star(300, 585, 16, 6, 8, YELLOW)
star(388, 590, 12, 5, 8, YELLOW)

# ---------------------------------------------------------------- PNG write
def write_png(path, width, height, data):
    def chunk(typ, payload):
        c = struct.pack(">I", len(payload)) + typ + payload
        return c + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw += data[y * width * 3:(y + 1) * width * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    out = os.environ.get("ENTRY_PNG", "/output/entry.png")
    size = write_png(out, W, H, buf)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))
