"""Tiny pixel-art drawing helpers used by make_placeholder_art.py.

Everything here draws straight into Pillow RGBA images, one pixel at a time
or with simple shapes. No anti-aliasing anywhere, so the result stays crisp.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

TIMES = ["morning", "midday", "evening", "night"]


# ---------------------------------------------------------------- colours ---

def hexc(s, a=255):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (a[3] if len(a) > 3 else 255,)


def shade(c, f):
    """Multiply a colour (f < 1 darker, f > 1 lighter)."""
    return tuple(max(0, min(255, int(round(c[i] * f)))) for i in range(3)) + (c[3] if len(c) > 3 else 255,)


def new(w, h, fill=(0, 0, 0, 0)):
    return Image.new("RGBA", (w, h), fill)


# ----------------------------------------------------------------- shapes ---

def px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), c)


def rect(img, x, y, w, h, c):
    if w <= 0 or h <= 0:
        return
    ImageDraw.Draw(img).rectangle([x, y, x + w - 1, y + h - 1], fill=c)


def orect(img, x, y, w, h, fill, line):
    """Filled rectangle with a 1px outline."""
    rect(img, x, y, w, h, line)
    rect(img, x + 1, y + 1, w - 2, h - 2, fill)


def line(img, x0, y0, x1, y1, c):
    ImageDraw.Draw(img).line([x0, y0, x1, y1], fill=c)


def poly(img, pts, fill, outline=None):
    ImageDraw.Draw(img).polygon([tuple(p) for p in pts], fill=fill, outline=outline)


def disc(img, cx, cy, r, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                px(img, x, y, c)


def ellipse(img, cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                px(img, x, y, c)


BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def vgradient(img, x, y, w, h, stops, bands=8):
    """Vertical gradient through colour stops, quantised into bands with
    ordered dithering between them (classic pixel-art sky)."""
    for j in range(h):
        t = j / max(1, h - 1)
        for i in range(w):
            tq = t * bands + BAYER4[(y + j) % 4, (x + i) % 4] - 0.5
            tq = max(0.0, min(1.0, round(tq) / bands))
            px(img, x + i, y + j, sample_stops(stops, tq))


def sample_stops(stops, t):
    """stops = [(0.0, colour), (0.5, colour), (1.0, colour)]"""
    for k in range(len(stops) - 1):
        t0, c0 = stops[k]
        t1, c1 = stops[k + 1]
        if t <= t1:
            return mix(c0, c1, (t - t0) / max(1e-6, t1 - t0))
    return stops[-1][1]


def dither_fill(img, x, y, w, h, c1, c2, amount=0.5):
    """Checker-ish mix of two colours (amount = share of c2)."""
    for j in range(h):
        for i in range(w):
            px(img, x + i, y + j, c2 if BAYER4[(y + j) % 4, (x + i) % 4] < amount else c1)


def noise_speckle(img, x, y, w, h, colours, density, rng, mask=None):
    for j in range(h):
        for i in range(w):
            if rng.random() < density:
                xx, yy = x + i, y + j
                if mask is not None and not mask(xx, yy):
                    continue
                if 0 <= xx < img.width and 0 <= yy < img.height and img.getpixel((xx, yy))[3] > 0:
                    px(img, xx, yy, rng.choice(colours))


# ---------------------------------------------------------- time grading ---

# How the daytime art is re-coloured for each time of day.
#   mult = multiply every pixel, haze = colour far-away things fade towards.
GRADE = {
    "morning": dict(mult=(1.03, 0.96, 0.90), haze=hexc("#f6d2bd"), haze_k=0.55),
    "midday": dict(mult=(1.00, 1.00, 1.00), haze=hexc("#bfdcef"), haze_k=0.50),
    "evening": dict(mult=(0.98, 0.74, 0.70), haze=hexc("#d98479"), haze_k=0.50),
    "night": dict(mult=(0.30, 0.34, 0.52), haze=hexc("#252850"), haze_k=0.45),
}
# How strongly lit windows / lamps show at each time.
EMIT = {"morning": 0.0, "midday": 0.0, "evening": 0.75, "night": 1.0}


def grade(img, time, depth=0.0):
    """Re-colour an RGBA image for a time of day. depth 0 = close, 1 = far."""
    g = GRADE[time]
    a = np.asarray(img).astype(np.float32)
    rgb = a[..., :3] * np.array(g["mult"], dtype=np.float32)
    k = depth * g["haze_k"]
    rgb = rgb * (1 - k) + np.array(g["haze"][:3], dtype=np.float32) * k
    a[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def with_emission(base, emis, time, depth=0.0):
    """Grade the base art, then paste lit windows on top for evening/night."""
    out = grade(base, time, depth)
    s = EMIT[time]
    if emis is not None and s > 0:
        e = np.asarray(emis).astype(np.float32)
        e[..., 3] *= s
        out = Image.alpha_composite(out, Image.fromarray(e.astype(np.uint8), "RGBA"))
    return out


# ------------------------------------------------------------- sky + sun ---

SKY = {
    "morning": [(0.0, hexc("#7fa9cf")), (0.55, hexc("#e9c3b8")), (1.0, hexc("#fbe2c0"))],
    "midday": [(0.0, hexc("#4a8fd3")), (0.6, hexc("#7fb6e4")), (1.0, hexc("#b9dcf2"))],
    "evening": [(0.0, hexc("#2f2f5e")), (0.45, hexc("#9c5577")), (0.8, hexc("#e2876a")), (1.0, hexc("#f6b26b"))],
    "night": [(0.0, hexc("#090b20")), (0.6, hexc("#161a3c")), (1.0, hexc("#2c2d58"))],
}
CLOUD = {
    "morning": (hexc("#fff3e6"), hexc("#e8b9b0"), hexc("#c99aa6")),
    "midday": (hexc("#ffffff"), hexc("#dbe8f2"), hexc("#a9bfd6")),
    "evening": (hexc("#ffc89a"), hexc("#d97d7d"), hexc("#7e4a72")),
    "night": (hexc("#3b3f6a"), hexc("#2c2f57"), hexc("#20223f")),
}


def cloud(img, cx, cy, w, h, time, rng):
    """A puffy cumulus cloud: a cluster of circles with a lit top and
    shadowed underside."""
    light, mid, dark = CLOUD[time]
    blobs = []
    n = max(3, w // 10)
    for i in range(n):
        bx = cx - w / 2 + (i + 0.5) * w / n + rng.uniform(-3, 3)
        r = h * rng.uniform(0.45, 0.8) * (1 - abs(i - (n - 1) / 2) / n * 0.9)
        blobs.append((bx, cy - r * 0.4, r))
    for extra in range(n // 2):
        bx = cx + rng.uniform(-w / 4, w / 4)
        r = h * rng.uniform(0.5, 0.9)
        blobs.append((bx, cy - r * 0.7, r))
    base_y = cy + h * 0.25
    for y in range(int(cy - h * 1.8), int(base_y) + 1):
        for x in range(int(cx - w / 2 - h), int(cx + w / 2 + h)):
            inside = None
            for (bx, by, r) in blobs:
                d = (x - bx) ** 2 + (y - by) ** 2
                if d <= r * r:
                    # light comes from the upper left
                    lit = (x - bx) * -0.5 + (y - by) * -1.0
                    inside = lit / r
                    break
            if inside is None:
                continue
            frac = (y - (cy - h * 1.8)) / (base_y - (cy - h * 1.8))
            v = inside - frac * 0.9 + BAYER4[y % 4, x % 4] * 0.25
            c = light if v > 0.05 else (mid if v > -0.45 else dark)
            px(img, x, y, c)


def sky(w, h, time, rng, horizon=None, clouds=True, sun_x=None, scale=2):
    k = scale
    img = new(w, h)
    vgradient(img, 0, 0, w, h if horizon is None else horizon, SKY[time], bands=14)
    if horizon is not None and horizon < h:
        rect(img, 0, horizon, w, h - horizon, SKY[time][-1][1])
    if time == "night":
        srng = random.Random(7)
        for _ in range(w * h // 120):
            x, y = srng.randrange(w), srng.randrange(int(h * 0.75))
            r = srng.random()
            px(img, x, y, hexc("#e6e9ff") if r < 0.12 else hexc("#8e95cc") if r < 0.5 else hexc("#4f5590"))
            if r < 0.03:  # twinkly cross stars
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    px(img, x + dx, y + dy, hexc("#8e95cc"))
        mx, my = (sun_x or int(w * 0.78)), int(h * 0.18)
        R = 7 * k
        bx, by = mx + 3 * k, my - 2 * k
        for y in range(int(my - R - 4), int(my + R + 5)):
            for x in range(int(mx - R - 4), int(mx + R + 5)):
                d = math.hypot(x - mx, y - my)
                bite = math.hypot(x - bx, y - by) <= 6 * k
                if d <= R and not bite:
                    px(img, x, y, hexc("#f4f0d6") if d < R - 1 else hexc("#d8d2b8"))
                elif d <= R + 3 and not bite and BAYER4[y % 4, x % 4] < 0.5:
                    px(img, x, y, mix(img.getpixel((x, y)), hexc("#f4f0d6"), 0.25))
        disc(img, mx - 3 * k, my + 2 * k, 1.5 * k, hexc("#d8d2b8"))
    elif time == "morning":
        sx, sy = sun_x or int(w * 0.2), int(h * 0.62)
        disc(img, sx, sy, 10 * k + 6, mix(SKY[time][-1][1], hexc("#fff4cf"), 0.5))
        disc(img, sx, sy, 10 * k, hexc("#fff4cf"))
    elif time == "evening":
        sx, sy = sun_x or int(w * 0.7), int(h * 0.72)
        disc(img, sx, sy, 13 * k + 8, mix(SKY[time][-1][1], hexc("#ffd27a"), 0.5))
        disc(img, sx, sy, 13 * k, hexc("#ffd27a"))
        disc(img, sx, sy, 10 * k, hexc("#fff0b5"))
        for j in range(4):   # thin cloud streaks across the sun
            rect(img, sx - 40, sy - 6 + j * 7, 80 - j * 10, 2, hexc("#e2876a"))
    else:
        sx, sy = sun_x or int(w * 0.85), int(h * 0.12)
        disc(img, sx, sy, 11 * k + 5, mix(SKY[time][0][1], hexc("#fffbe8"), 0.4))
        disc(img, sx, sy, 11 * k, hexc("#fffbe8"))
    if clouds:
        crng = random.Random(3)
        for _ in range(max(2, w // 200)):
            cloud(img, crng.randrange(w), crng.randint(int(h * 0.22), int(h * 0.55)),
                  crng.randint(40, 80) * k, crng.randint(9, 14) * k, time, crng)
        for _ in range(max(2, w // 160)):   # small wisps
            cx, cy = crng.randrange(w), crng.randint(int(h * 0.1), int(h * 0.4))
            for j in range(3):
                rect(img, cx + crng.randint(-6, 6), cy + j * 3, crng.randint(20, 50), 2, CLOUD[time][1])
    return img


# --------------------------------------------------------- city details ---

GLASS = hexc("#6f8fa8")
GLASS_HI = hexc("#a9c6d6")
LIT = [hexc("#ffd98a"), hexc("#ffc56b"), hexc("#ffe7b0"), hexc("#ffb5a0")]


def window(img, emis, x, y, w, h, frame, rng, lit_chance=0.45, curtains=True):
    orect(img, x, y, w, h, GLASS, frame)
    # glass shine: a short diagonal streak
    for k in range(min(w, h) - 3):
        px(img, x + 2 + k, y + h - 3 - k, GLASS_HI) if k < 3 else None
    if curtains and rng.random() < 0.35:
        cc = rng.choice([hexc("#d9a6a0"), hexc("#e8d6a8"), hexc("#a8c4b0"), hexc("#c7b2d6")])
        rect(img, x + 1, y + 1, max(1, (w - 2) // 3), h - 2, cc)
    if w >= 8:
        line(img, x + w // 2, y + 1, x + w // 2, y + h - 2, frame)
    if emis is not None and rng.random() < lit_chance:
        c = rng.choice(LIT)
        rect(emis, x + 1, y + 1, w - 2, h - 2, c)
        if w >= 8:
            line(emis, x + w // 2, y + 1, x + w // 2, y + h - 2, shade(c, 0.6))


def ac_unit(img, x, y, w=12, h=9, body=hexc("#e6e1cf")):
    orect(img, x, y, w, h, body, hexc("#5b5650"))
    disc(img, x + h // 2 + 1, y + h // 2, h // 2 - 1, hexc("#7c776d"))
    disc(img, x + h // 2 + 1, y + h // 2, 1, hexc("#4a4640"))
    for k in range(3):
        line(img, x + h + 1, y + 2 + k * 2, x + w - 2, y + 2 + k * 2, hexc("#9b958a"))


def railing(img, x, y, w, h, c, step=3):
    rect(img, x, y, w, 1, c)
    rect(img, x, y + h - 1, w, 1, c)
    for i in range(0, w, step):
        rect(img, x + i, y, 1, h, c)


LEAF = [hexc("#3f7a3a"), hexc("#5c9a41"), hexc("#86bd4f"), hexc("#2f5a33")]


def leaf_blob(img, cx, cy, r, rng, colours=LEAF):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = math.hypot(x - cx, (y - cy) * 1.2)
            if d <= r + rng.uniform(-1, 0.8):
                lit = (cx - x) + (cy - y) * 1.3
                c = colours[2] if lit > r * 0.5 else colours[1] if lit > -r * 0.3 else colours[0]
                if rng.random() < 0.08:
                    c = colours[3]
                px(img, x, y, c)


def vine(img, x, y, length, rng, colours=LEAF):
    """A hanging vine that wanders downwards with little leaves."""
    for i in range(length):
        px(img, x, y + i, colours[3] if i % 3 else colours[0])
        if rng.random() < 0.45:
            side = rng.choice([-1, 1])
            px(img, x + side, y + i, rng.choice(colours[:3]))
            if rng.random() < 0.4:
                px(img, x + side * 2, y + i - 1, colours[2])
        if rng.random() < 0.18:
            x += rng.choice([-1, 1])


def potted_plant(img, x, y, rng, pot=hexc("#b8643f")):
    """Small pot whose bottom-centre is at (x, y)."""
    orect(img, x - 3, y - 4, 7, 4, pot, shade(pot, 0.6))
    rect(img, x - 3, y - 5, 7, 1, shade(pot, 1.15))
    kind = rng.random()
    if kind < 0.4:
        leaf_blob(img, x, y - 8, 3.5, rng)
    elif kind < 0.7:
        for k in range(-2, 3):
            line(img, x + k, y - 5, x + k * 2, y - 9 - abs(k), LEAF[1 + (k % 2)])
    else:
        leaf_blob(img, x, y - 8, 3, rng)
        px(img, x - 1, y - 10, hexc("#e8607a"))
        px(img, x + 2, y - 8, hexc("#f2d16b"))


def paste(dst, src, x, y):
    """alpha_composite that tolerates negative / off-image positions."""
    x, y = int(x), int(y)
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(src.width, dst.width - x), min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def tile_paste(dst, src, x, y):
    for dx in (-dst.width, 0, dst.width):
        paste(dst, src, x + dx, y)
