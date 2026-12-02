"""The mushroom sewer: dark teal brick tunnels lit by glowing fungus.

The sewer is underground, so it has no time-of-day versions.
"""
import math
import random

from pix import (
    BAYER4, disc, dither_fill, ellipse, hexc, line, mix, new, noise_speckle, orect, paste,
    px, rect, shade, tile_paste,
)

BRICK = hexc("#24403f")
BRICK_HI = hexc("#2f5250")
MORTAR = hexc("#162a2b")
STONE = hexc("#3b5553")
WATER = hexc("#123038")
WATER_HI = hexc("#3fb6c4")

MUSH_COLOURS = {
    "cyan": (hexc("#7ff6ff"), hexc("#2fc0d6"), hexc("#16707f")),
    "pink": (hexc("#ffb3f0"), hexc("#e05ac8"), hexc("#7d2a74")),
    "lime": (hexc("#e6ff8a"), hexc("#9ad63a"), hexc("#4c7a1f")),
}
STEM = (hexc("#e9f3e6"), hexc("#a9bdb6"))


def bricks(img, x, y, w, h, rng, base=BRICK):
    rect(img, x, y, w, h, MORTAR)
    for j in range(y, y + h, 5):
        off = 0 if (j // 5) % 2 else 5
        for i in range(x - off, x + w, 10):
            c = shade(base, rng.uniform(0.85, 1.12))
            rect(img, max(x, i), j, min(9, x + w - max(x, i)), 4, c)
            px(img, max(x, i), j, shade(c, 1.15))


def arch(img, cx, top, w, h, depth_col=hexc("#0b1718")):
    """A dark tunnel mouth: a half-circle top on a rectangle."""
    r = w // 2
    for yy in range(top, top + h):
        for xx in range(cx - r, cx + r):
            if yy < top + r:
                if (xx - cx) ** 2 + (yy - (top + r)) ** 2 > r * r:
                    continue
            px(img, xx, yy, depth_col)
    # stone rim
    for a in range(0, 181, 2):
        t = math.radians(a)
        for rr in (r, r + 1, r + 2):
            px(img, int(cx - rr * math.cos(t)), int(top + r - rr * math.sin(t)), STONE)


def moss(img, x, y, w, rng):
    for i in range(w):
        if rng.random() < 0.7:
            for k in range(rng.randint(1, 4)):
                px(img, x + i, y + k, rng.choice([hexc("#2f6b3f"), hexc("#3f8a4a"), hexc("#25543a")]))


def mushroom(size, colour, seed):
    """One glowing mushroom cluster sprite. Bottom-centre is the root."""
    rng = random.Random(seed)
    light, mid, dark = MUSH_COLOURS[colour]
    W, H = {"small": (14, 12), "medium": (20, 18), "big": (30, 28)}[size]
    img = new(W, H)
    caps = {"small": [(0, 4, 3)], "medium": [(-3, 7, 4), (4, 4, 3)],
            "big": [(-4, 11, 7), (6, 6, 4), (-9, 4, 3)]}[size]
    caps += [(rng.randint(-W // 3, W // 3), rng.randint(2, 3), 2)]
    for (dx, stem_h, r) in sorted(caps, key=lambda c: -c[1]):
        cx = W // 2 + dx
        base = H - 1
        cap_y = base - stem_h
        rect(img, cx - max(1, r // 3), cap_y, max(2, r // 2 + 1), stem_h + 1, STEM[0])
        rect(img, cx + max(1, r // 3) - 1 if r > 3 else cx, cap_y, 1, stem_h + 1, STEM[1])
        # dome cap
        for yy in range(-r, 1):
            for xx in range(-r - 1, r + 2):
                if (xx / (r + 1.0)) ** 2 + (yy / (r * 0.8)) ** 2 <= 1.0:
                    v = -xx * 0.4 - yy * 0.9
                    c = light if v > r * 0.55 else mid if v > -r * 0.1 else dark
                    px(img, cx + xx, cap_y + yy, c)
        rect(img, cx - r, cap_y + 1, 2 * r + 1, 1, dark)  # gills
        for _ in range(r // 2 + 1):  # spots
            px(img, cx + rng.randint(-r + 1, r - 1), cap_y - rng.randint(1, max(1, r - 1)), hexc("#ffffff"))
    return img


def glow_texture(size=64, bands=6):
    """Soft round glow, stepped into bands so it still looks like pixel art.
    White, so the scene can colour it with `modulate`."""
    img = new(size, size)
    c = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - c, y - c) / c
            if d >= 1:
                continue
            v = (1 - d) ** 1.6
            v = math.floor(v * bands + BAYER4[y % 4, x % 4] * 0.9) / bands
            if v > 0:
                px(img, x, y, (255, 255, 255, int(255 * min(1, v))))
    return img


def cone_texture(w=64, h=110, top_w=12):
    """Light cone for street lamps, fading towards the bottom."""
    img = new(w, h)
    for y in range(h):
        half = top_w / 2 + (w / 2 - top_w / 2) * y / h
        a = (1 - y / h) ** 0.7
        for x in range(w):
            if abs(x - w / 2) <= half:
                edge = 1 - abs(x - w / 2) / half
                v = a * min(1, edge * 3)
                v = math.floor(v * 5 + BAYER4[y % 4, x % 4] * 0.9) / 5
                if v > 0:
                    px(img, x, y, (255, 255, 255, int(200 * v)))
    return img


def scene_sewer(rng):
    W, H, G = 960, 180, 150
    # far layer: a deeper tunnel with arches fading into darkness (repeats)
    far = new(480, H)
    bricks(far, 0, 0, 480, H, random.Random(61), shade(BRICK, 0.6))
    for cx in range(60, 480, 120):
        arch(far, cx, 50, 70, 100)
        for k in range(10):
            px(far, cx - 30 + k * 6, 148, shade(STONE, 0.6))
    rect(far, 0, 146, 480, 34, shade(WATER, 0.8))
    far_e = new(480, H)
    for cx in range(60, 480, 120):
        for k in range(5):
            disc(far_e, cx + rng.randint(-25, 25), rng.randint(110, 145), 1, hexc("#7ff6ff", 160))

    base, emis = new(W, H), new(W, H)
    bricks(base, 0, 0, W, G, rng)
    # big arches into the side tunnels
    for cx in (200, 520, 840):
        arch(base, cx, 40, 90, 110)
        dither_fill(base, cx - 44, 120, 88, 30, hexc("#0b1718"), hexc("#12302f"), 0.3)
    # ceiling: a band of dark stone and a big pipe running along it
    rect(base, 0, 0, W, 10, hexc("#14262a"))
    rect(base, 0, 12, W, 6, hexc("#5c6b5e"))
    rect(base, 0, 12, W, 1, hexc("#8a9a88"))
    rect(base, 0, 17, W, 1, hexc("#3a4740"))
    for k in range(20, W, 64):
        rect(base, k, 11, 3, 8, hexc("#46524a"))
    # drip stains and moss
    for _ in range(60):
        x = rng.randrange(W)
        for k in range(rng.randint(4, 20)):
            px(base, x, 19 + k, hexc("#1b3434"))
    for _ in range(20):
        moss(base, rng.randrange(W), 19, rng.randint(6, 20), rng)
    # pipes pouring glowing water into the channel
    for x in (90, 380, 690):
        orect(base, x - 7, 60, 14, 10, hexc("#5c6b5e"), hexc("#26302b"))
        rect(base, x - 5, 70, 10, 2, hexc("#26302b"))
        for y in range(72, H):
            for i in range(-3, 4):
                c = WATER_HI if (y + i * 3) % 7 < 4 else hexc("#9ff2ff")
                px(emis, x + i, y, c)
                px(base, x + i, y, shade(c, 0.6))
        for k in range(14):
            px(emis, x + rng.randint(-8, 8), G + 4 + rng.randint(0, 6), hexc("#bff8ff"))
    # walkway
    rect(base, 0, G, W, 6, STONE)
    rect(base, 0, G, W, 1, hexc("#5f7a76"))
    for k in range(0, W, 12):
        rect(base, k, G + 1, 1, 5, hexc("#2c403e"))
    moss(base, 0, G - 1, W, random.Random(9))
    # water channel with glowing ripples
    rect(base, 0, G + 6, W, H - G - 6, WATER)
    for y in range(G + 8, H, 3):
        for x in range(rng.randrange(8), W, rng.randint(14, 30)):
            ln = rng.randint(3, 8)
            rect(emis, x, y, ln, 1, hexc("#3fb6c4", 150))
    # ledges you can jump onto (match sewer.tscn)
    for (lx, lw, ly) in [(300, 70, 118), (620, 80, 112)]:
        rect(base, lx, ly, lw, 5, STONE)
        rect(base, lx, ly, lw, 1, hexc("#5f7a76"))
        rect(base, lx + 2, ly + 5, lw - 4, 2, shade(STONE, 0.7))
        moss(base, lx, ly + 5, lw, rng)
    # ladder up to the street manhole
    for y in range(0, G, 6):
        rect(base, 22, y, 14, 1, hexc("#8a8a7a"))
    rect(base, 22, 0, 1, G, hexc("#6a6a5e"))
    rect(base, 35, 0, 1, G, hexc("#6a6a5e"))
    rect(emis, 24, 0, 10, 2, hexc("#fff0c0"))   # daylight leaking from the manhole
    # strings of little hanging lamps
    for (x0, x1) in [(60, 300), (420, 640), (700, 940)]:
        for x in range(x0, x1):
            t = (x - x0) / (x1 - x0)
            y = int(26 + 22 * 4 * t * (1 - t))
            px(base, x, y, hexc("#0f1c1d"))
            if (x - x0) % 30 == 15:
                rect(base, x, y + 1, 1, 3, hexc("#0f1c1d"))
                rect(base, x - 1, y + 4, 3, 3, hexc("#8a6a2a"))
                rect(emis, x - 1, y + 4, 3, 3, hexc("#ffcf6a"))
    return {"far": (far, far_e), "near": (base, emis)}
