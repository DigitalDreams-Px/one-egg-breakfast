#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — make.fun entry.

Writes one image to /output/entry.png: a plated breakfast built around a
single fried egg, drawn procedurally with the Python standard library only
(struct + zlib for the PNG encoder, math/random for the scene).

Gate: whole PNG, <= 1 MiB, <= 1024x1024 px. Output is 1024x1024.
"""
import math
import os
import random
import struct
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

rng = random.Random(20261206)

# ---------------------------------------------------------------- pixel buffer
buf = bytearray(W * H * 3)


def put(x, y, r, g, b):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b


def blend(x, y, r, g, b, a):
    """Blend colour over existing pixel, a in 0..1."""
    if 0 <= x < W and 0 <= y < H and a > 0:
        i = (y * W + x) * 3
        if a >= 1:
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b
        else:
            buf[i] = int(buf[i] * (1 - a) + r * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + g * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + b * a)


def clamp(v, lo=0, hi=255):
    return lo if v < lo else hi if v > hi else int(v)


# ---------------------------------------------------------------- background
# Warm wooden table: vertical gradient + horizontal plank bands + grain noise.
for y in range(H):
    t = y / H
    base_r = int(146 - 34 * t)
    base_g = int(102 - 26 * t)
    base_b = int(62 - 16 * t)
    row = (y * W) * 3
    for x in range(W):
        grain = rng.randint(-7, 7)
        plank = 6 if (y // 128) % 2 == 0 else -4
        buf[row + x * 3] = clamp(base_r + grain + plank)
        buf[row + x * 3 + 1] = clamp(base_g + grain + plank)
        buf[row + x * 3 + 2] = clamp(base_b + grain + plank)
# plank seams
for y in range(128, H, 128):
    for x in range(W):
        blend(x, y, 60, 38, 20, 0.55)
        blend(x, y + 1, 60, 38, 20, 0.25)

# ---------------------------------------------------------------- helpers
def disc(cx, cy, r, col, shade=0.0, edge_dark=0):
    """Filled disc with slight radial shading (darker toward edge)."""
    r0, g0, b0 = col
    x0, x1 = max(0, int(cx - r)), min(W, int(cx + r) + 1)
    y0, y1 = max(0, int(cy - r)), min(H, int(cy + r) + 1)
    for y in range(y0, y1):
        dy = (y - cy) / r
        for x in range(x0, x1):
            dx = (x - cx) / r
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                s = 1.0 - shade * d2
                put(x, y, clamp(r0 * s), clamp(g0 * s), clamp(b0 * s))


def ellipse(cx, cy, rx, ry, col, a=1.0):
    r0, g0, b0 = col
    x0, x1 = max(0, int(cx - rx)), min(W, int(cx + rx) + 1)
    y0, y1 = max(0, int(cy - ry)), min(H, int(cy + ry) + 1)
    for y in range(y0, y1):
        dy = (y - cy) / ry
        for x in range(x0, x1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                blend(x, y, r0, g0, b0, a)


def wobbly_blob(cx, cy, r, col, wobble=0.12, seed=1):
    """Irregular fried-egg-white style blob, smoothly wobbled edge."""
    rr = random.Random(seed)
    p1, p2, p3 = rr.uniform(0, 6.28), rr.uniform(0, 6.28), rr.uniform(0, 6.28)
    a1, a2, a3 = 0.09, 0.06, 0.035
    r0, g0, b0 = col
    x0, x1 = max(0, int(cx - r * 1.25)), min(W, int(cx + r * 1.25) + 1)
    y0, y1 = max(0, int(cy - r * 1.25)), min(H, int(cy + r * 1.25) + 1)
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d < 1:
                continue
            ang = math.atan2(dy, dx)
            rr_ = r * (1 + a1 * math.sin(3 * ang + p1)
                       + a2 * math.sin(5 * ang + p2)
                       + a3 * math.sin(8 * ang + p3))
            if d <= rr_:
                edge = d / rr_
                s = 1.0 - 0.10 * edge * edge
                put(x, y, clamp(r0 * s), clamp(g0 * s), clamp(b0 * s))
                # lightly browned crispy rim on the white's outer edge
                if edge > 0.93:
                    blend(x, y, 226, 178, 96, 0.35 * (edge - 0.93) / 0.07)


def rounded_rect(cx, cy, w, h, rad, col, angle_deg=0):
    """Filled rounded rectangle, optionally rotated."""
    th = math.radians(angle_deg)
    ct, st = math.cos(th), math.sin(th)
    r0, g0, b0 = col
    hw, hh = w / 2, h / 2
    x0, x1 = max(0, int(cx - hw - hh)), min(W, int(cx + hw + hh) + 1)
    y0, y1 = max(0, int(cy - hw - hh)), min(H, int(cy + hw + hh) + 1)
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx, dy = x - cx, y - cy
            lx = dx * ct + dy * st
            ly = -dx * st + dy * ct
            qx = max(abs(lx) - (hw - rad), 0)
            qy = max(abs(ly) - (hh - rad), 0)
            if qx * qx + qy * qy <= rad * rad and abs(lx) <= hw and abs(ly) <= hh:
                put(x, y, r0, g0, b0)


def wavy_strip(points, half_w, col_hi, col_lo):
    """Draw a thick wavy strip (bacon) through control points."""
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        steps = int(math.hypot(x2 - x1, y2 - y1)) + 1
        for s in range(steps + 1):
            t = s / steps
            cx = x1 + (x2 - x1) * t
            cy = y1 + (y2 - y1) * t + 6 * math.sin(t * math.pi * 2 + i)
            for k in range(-half_w, half_w + 1):
                tt = abs(k) / half_w
                col = col_hi if tt < 0.55 else col_lo
                blend(int(cx) + k, int(cy), col[0], col[1], col[2], 0.95)


# ---------------------------------------------------------------- plate shadow + plate
ellipse(512, 600, 380, 330, (40, 24, 12), 0.35)
disc(512, 540, 330, (250, 248, 244), shade=0.10)
disc(512, 540, 330, (255, 255, 255), shade=0.0)  # bright face (overwrites)
# smooth rim ring + inner well shading (annulus blends, no dotted artefacts)
for y in range(210, 870):
    for x in range(182, 842):
        dx, dy = (x - 512) / 330.0, (y - 540) / 310.0
        d = math.hypot(dx, dy)
        if 0.90 <= d <= 0.945:
            blend(x, y, 214, 210, 205, 0.5)
        elif 0.73 <= d <= 0.78:
            blend(x, y, 226, 222, 216, 0.35)

# ---------------------------------------------------------------- toast (two slices, behind the egg)
rounded_rect(400, 430, 250, 190, 34, (214, 158, 74), angle_deg=-14)
rounded_rect(400, 430, 228, 168, 28, (238, 196, 116), angle_deg=-14)
rounded_rect(640, 420, 250, 190, 34, (208, 150, 68), angle_deg=12)
rounded_rect(640, 420, 228, 168, 28, (236, 192, 110), angle_deg=12)
# toast crust speckle
for _ in range(260):
    x = int(rng.gauss(520, 190))
    y = int(rng.gauss(425, 90))
    if 300 < x < 740 and 320 < y < 540:
        blend(x, y, 170, 110, 40, 0.5)

# ---------------------------------------------------------------- bacon
# Two thick rashers draped across the lower plate, clearly visible.
wavy_strip([(285, 690), (420, 668), (560, 692), (710, 668)],
           24, (178, 62, 40), (122, 38, 26))
wavy_strip([(300, 730), (440, 712), (580, 734), (700, 716)],
           22, (186, 70, 44), (128, 42, 28))

# ---------------------------------------------------------------- tomato halves
disc(330, 560, 52, (214, 52, 38), shade=0.15)
disc(330, 560, 38, (232, 96, 66), shade=0.05)
disc(700, 560, 52, (214, 52, 38), shade=0.15)
disc(700, 560, 38, (232, 96, 66), shade=0.05)
for _ in range(40):
    a = rng.uniform(0, 2 * math.pi)
    d = rng.uniform(0, 30)
    blend(int(330 + d * math.cos(a)), int(560 + d * math.sin(a)), 250, 150, 110, 0.6)
    blend(int(700 + d * math.cos(a)), int(560 + d * math.sin(a)), 250, 150, 110, 0.6)

# ---------------------------------------------------------------- the egg (hero)
wobbly_blob(512, 540, 150, (252, 250, 244), wobble=0.14, seed=7)
# yolk: glossy radial gradient
for y in range(440, 640):
    for x in range(412, 612):
        dx, dy = x - 512, y - 540
        d = math.hypot(dx, dy)
        if d <= 88:
            t = d / 88
            r = int(255 - 55 * t)
            g = int(196 - 90 * t)
            b = int(30 + 10 * t)
            put(x, y, r, g, b)
# yolk highlight (gloss)
ellipse(482, 505, 34, 22, (255, 244, 190), 0.85)
ellipse(488, 512, 16, 10, (255, 252, 225), 0.9)
# egg-white sheen
ellipse(430, 470, 42, 18, (255, 255, 255), 0.35)

# ---------------------------------------------------------------- avocado + herbs
for cx, cy, ang in [(390, 640, -20), (415, 655, -5), (640, 645, 15)]:
    rounded_rect(cx, cy, 66, 26, 12, (126, 168, 70), angle_deg=ang)
    rounded_rect(cx, cy, 46, 16, 8, (178, 205, 110), angle_deg=ang)
for _ in range(90):
    x = int(rng.gauss(512, 150))
    y = int(rng.gauss(560, 90))
    if 260 < x < 770 and 380 < y < 760:
        blend(x, y, 46, 130, 52, 0.85)

# ---------------------------------------------------------------- steam (soft white wisps above the plate)
for sx in (440, 512, 584):
    for yy in range(180, 360):
        t = (yy - 180) / 180
        x = sx + int(26 * math.sin(yy / 34.0 + sx))
        wdt = int(14 * (1 - t) + 4)
        for k in range(-wdt, wdt + 1):
            blend(x + k, yy, 255, 255, 255, 0.17 * (1 - t))

# ---------------------------------------------------------------- caption (5x7 font, judge-readable)
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
}


def draw_text(text, cx, y, scale=4, col=(52, 34, 18)):
    total = sum(6 for _ in text) - 1
    x = cx - total * scale // 2
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    for sy in range(scale):
                        for sx in range(scale):
                            put(x + gx * scale + sx, y + gy * scale + sy,
                                col[0], col[1], col[2])
        x += 6 * scale


draw_text("ONE EGG. ONE LEGENDARY BREAKFAST.", 512, 950, scale=4)

# ---------------------------------------------------------------- PNG encode
def write_png(path, width, height, rgb):
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter: none
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


os.makedirs("/output", exist_ok=True)
n = write_png(OUT, W, H, buf)
print(f"wrote {OUT}: {n} bytes, {W}x{H}")
