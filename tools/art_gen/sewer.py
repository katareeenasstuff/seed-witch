"""The mushroom sewer: dark teal brick tunnels lit by glowing fungus.
Drawn at 640 x 360 scale. The sewer is underground, so it has no
time-of-day versions.
"""
import math
import random

from pix import (
    BAYER4, disc, dither_fill, ellipse, hexc, line, mix, new, noise_speckle, orect, paste,
    poly, px, rect, shade, tile_paste,
)

BRICK = hexc("#24403f")
MORTAR = hexc("#142627")
STONE = hexc("#3b5553")
WATER = hexc("#0f2a32")
WATER_HI = hexc("#3fb6c4")

MUSH_COLOURS = {
    "cyan": (hexc("#c8fdff"), hexc("#7ff6ff"), hexc("#2fc0d6"), hexc("#16707f")),
    "pink": (hexc("#ffe0f8"), hexc("#ffb3f0"), hexc("#e05ac8"), hexc("#7d2a74")),
    "lime": (hexc("#f6ffc8"), hexc("#e6ff8a"), hexc("#9ad63a"), hexc("#4c7a1f")),
}
STEM = (hexc("#eef6ea"), hexc("#c6d6cf"), hexc("#8fa69e"))


def bricks(img, x, y, w, h, rng, base=BRICK):
    rect(img, x, y, w, h, MORTAR)
    for j in range(y, y + h, 10):
        off = 0 if (j // 10) % 2 else 10
        for i in range(x - off, x + w, 20):
            c = shade(base, rng.uniform(0.82, 1.14))
            bx = max(x, i)
            bw = min(19, x + w - bx, i + 19 - bx)
            if bw <= 0:
                continue
            rect(img, bx, j, bw, 9, c)
            rect(img, bx, j, bw, 1, shade(c, 1.15))
            rect(img, bx, j + 8, bw, 1, shade(c, 0.8))
            if rng.random() < 0.2:
                px(img, bx + rng.randint(1, max(1, bw - 2)), j + rng.randint(2, 6), shade(c, 0.7))
            if rng.random() < 0.06:   # damp dark brick
                rect(img, bx, j + 1, bw, 7, shade(c, 0.75))


def arch(img, cx, top, w, h, depth_col=hexc("#081314")):
    """A dark tunnel mouth with a stone rim and keystone."""
    r = w // 2
    for yy in range(top, top + h):
        for xx in range(cx - r, cx + r):
            if yy < top + r and (xx - cx) ** 2 + (yy - (top + r)) ** 2 > r * r:
                continue
            depth = 1 - min(1, abs(xx - cx) / r)
            c = mix(depth_col, hexc("#0e2122"), 0.6 * (1 - depth)) if BAYER4[yy % 4, xx % 4] < 0.6 else depth_col
            px(img, xx, yy, c)
    for a in range(0, 181):
        t = math.radians(a)
        for rr in range(r, r + 7):
            c = STONE if (a // 12) % 2 else shade(STONE, 0.85)
            if rr == r + 6:
                c = shade(STONE, 0.6)
            px(img, int(cx - rr * math.cos(t)), int(top + r - rr * math.sin(t)), c)
    poly(img, [(cx - 6, top - 7), (cx + 6, top - 7), (cx + 4, top + 4), (cx - 4, top + 4)], shade(STONE, 1.15))
    for side in (-1, 1):
        rect(img, cx + side * r - (7 if side > 0 else 0), top + r, 7, h - r, STONE)


def moss(img, x, y, w, rng, hang=4):
    for i in range(w):
        if rng.random() < 0.7:
            for k in range(rng.randint(1, hang)):
                px(img, x + i, y + k, rng.choice([hexc("#2f6b3f"), hexc("#3f8a4a"), hexc("#25543a"), hexc("#4f9a52")]))


def roots(img, x, y, rng):
    for _ in range(rng.randint(2, 4)):
        rx, ry = x + rng.randint(-6, 6), y
        for k in range(rng.randint(16, 44)):
            px(img, rx, ry + k, hexc("#4a3a2e"))
            if rng.random() < 0.2:
                rx += rng.choice([-1, 1])


def mushroom(size, colour, seed):
    """One glowing mushroom cluster sprite. Bottom-centre is the root."""
    rng = random.Random(seed)
    glow, light, mid, dark = MUSH_COLOURS[colour]
    W, H = {"small": (28, 24), "medium": (40, 36), "big": (60, 56)}[size]
    img = new(W, H)
    caps = {"small": [(0, 8, 6)], "medium": [(-6, 14, 8), (8, 8, 6)],
            "big": [(-8, 22, 13), (12, 12, 8), (-18, 8, 6)]}[size]
    caps += [(rng.randint(-W // 3, W // 3), rng.randint(4, 6), 4)]
    for (dx, stem_h, r) in sorted(caps, key=lambda c: -c[1]):
        cx = W // 2 + dx
        base = H - 1
        cap_y = base - stem_h
        sw = max(3, r // 2 + 1)
        for k in range(stem_h + 1):
            wv = sw + (1 if k > stem_h - 3 else 0)
            rect(img, cx - wv // 2, cap_y + k, wv, 1, STEM[0])
            px(img, cx + wv // 2, cap_y + k, STEM[1])
            px(img, cx - wv // 2, cap_y + k, STEM[1] if k % 3 else STEM[2])
        if stem_h > 10:  # little ring (skirt) on tall stems
            rect(img, cx - sw // 2 - 1, cap_y + 4, sw + 2, 2, STEM[1])
        # dome cap with four tones and a bright rim
        for yy in range(-r, 1):
            for xx in range(-r - 2, r + 3):
                if (xx / (r + 2.0)) ** 2 + (yy / (r * 0.85)) ** 2 <= 1.0:
                    v = -xx * 0.45 - yy * 0.9 + BAYER4[(cap_y + yy) % 4, (cx + xx) % 4] * 1.2
                    c = glow if v > r * 0.85 else light if v > r * 0.4 else mid if v > -r * 0.2 else dark
                    px(img, cx + xx, cap_y + yy, c)
        rect(img, cx - r - 1, cap_y + 1, 2 * r + 3, 1, dark)       # gills
        for g in range(cx - r, cx + r + 1, 2):
            px(img, g, cap_y + 2, shade(dark, 0.8))
        for _ in range(r // 2 + 2):                              # spots
            sx = cx + rng.randint(-r + 2, r - 2)
            sy = cap_y - rng.randint(2, max(2, r - 2))
            if img.getpixel((sx, sy))[3]:
                px(img, sx, sy, hexc("#ffffff"))
                px(img, sx + 1, sy, glow)
    return img


def glow_texture(size=128, bands=7):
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


def cone_texture(w=128, h=220, top_w=20):
    """Light cone for street lamps, fading towards the bottom."""
    img = new(w, h)
    for y in range(h):
        half = top_w / 2 + (w / 2 - top_w / 2) * y / h
        a = (1 - y / h) ** 0.7
        for x in range(w):
            if abs(x - w / 2) <= half:
                edge = 1 - abs(x - w / 2) / half
                v = a * min(1, edge * 3)
                v = math.floor(v * 6 + BAYER4[y % 4, x % 4] * 0.9) / 6
                if v > 0:
                    px(img, x, y, (255, 255, 255, int(200 * v)))
    return img


def scene_sewer(rng):
    W, H, G = 1920, 360, 300
    # far layer: a deeper tunnel with arches fading into darkness (repeats)
    far = new(960, H)
    bricks(far, 0, 0, 960, H, random.Random(61), shade(BRICK, 0.55))
    for cx in range(120, 960, 240):
        arch(far, cx, 100, 140, 200)
        for k in range(12):
            px(far, cx - 60 + k * 10, 296, shade(STONE, 0.6))
    rect(far, 0, 292, 960, 68, shade(WATER, 0.8))
    far_e = new(960, H)
    for cx in range(120, 960, 240):
        for k in range(7):
            disc(far_e, cx + rng.randint(-50, 50), rng.randint(220, 290), 1.5, hexc("#7ff6ff", 150))

    base, emis = new(W, H), new(W, H)
    bricks(base, 0, 0, W, G, rng)
    # big arches into the side tunnels
    for cx in (400, 1040, 1680):
        arch(base, cx, 80, 180, 220)
        dither_fill(base, cx - 88, 240, 176, 60, hexc("#081314"), hexc("#12302f"), 0.3)
        for k in range(6):   # grate bars across the lower arch
            rect(base, cx - 80 + k * 32, 250, 3, 50, hexc("#3a4a48"))
        rect(base, cx - 86, 250, 172, 3, hexc("#3a4a48"))
    # ceiling: dark stone and a big pipe with valves
    rect(base, 0, 0, W, 20, hexc("#14262a"))
    rect(base, 0, 24, W, 12, hexc("#5c6b5e"))
    rect(base, 0, 24, W, 2, hexc("#8a9a88"))
    rect(base, 0, 34, W, 2, hexc("#3a4740"))
    for k in range(40, W, 128):
        rect(base, k, 22, 6, 16, hexc("#46524a"))
        rect(base, k + 1, 22, 1, 16, hexc("#6b7a6e"))
    for k in range(200, W, 400):
        disc(base, k, 30, 9, hexc("#a8473a"))
        disc(base, k, 30, 6, hexc("#c8604a"))
        for a in range(0, 360, 60):
            t = math.radians(a)
            px(base, int(k + 8 * math.cos(t)), int(30 + 8 * math.sin(t)), hexc("#5e2a22"))
    # drip stains, moss, roots, rust
    for _ in range(120):
        x = rng.randrange(W)
        for k in range(rng.randint(8, 50)):
            if BAYER4[(38 + k) % 4, x % 4] < 0.7:
                px(base, x, 38 + k, hexc("#1b3434"))
    for _ in range(40):
        moss(base, rng.randrange(W), 38, rng.randint(12, 40), rng, hang=7)
    for _ in range(14):
        roots(base, rng.randrange(W), 38, rng)
    # small pipe outlets in the wall with a blank number plate
    for k in range(120, W, 320):
        orect(base, k, 150, 24, 14, hexc("#c9c4b0"), hexc("#3a4740"))
        rect(base, k + 4, 154, 16, 2, hexc("#7a7668"))
        rect(base, k + 4, 158, 10, 2, hexc("#7a7668"))
    # pipes pouring glowing water into the channel
    for x in (180, 760, 1380):
        orect(base, x - 14, 120, 28, 20, hexc("#5c6b5e"), hexc("#26302b"))
        rect(base, x - 14, 120, 28, 3, hexc("#8a9a88"))
        rect(base, x - 10, 140, 20, 4, hexc("#26302b"))
        for y in range(144, H):
            for i in range(-6, 7):
                c = WATER_HI if (y + i * 3) % 9 < 5 else hexc("#9ff2ff")
                if abs(i) == 6:
                    c = shade(WATER_HI, 0.7)
                px(emis, x + i, y, c)
                px(base, x + i, y, shade(c, 0.6))
        for k in range(30):
            px(emis, x + rng.randint(-16, 16), G + 8 + rng.randint(0, 12), hexc("#bff8ff"))
        for k in range(3):
            ellipse(emis, x, G + 16 + k * 4, 14 + k * 6, 2, hexc("#3fb6c4", 120 - k * 30))
    # walkway
    rect(base, 0, G, W, 12, STONE)
    rect(base, 0, G, W, 2, hexc("#5f7a76"))
    rect(base, 0, G + 10, W, 2, shade(STONE, 0.6))
    for k in range(0, W, 24):
        rect(base, k, G + 2, 1, 8, hexc("#2c403e"))
    for _ in range(W // 6):
        px(base, rng.randrange(W), rng.randrange(G + 2, G + 10), shade(STONE, rng.choice([0.85, 1.12])))
    moss(base, 0, G - 2, W, random.Random(9), hang=3)
    for _ in range(14):   # puddles on the walkway
        px0 = rng.randrange(W - 30)
        ellipse(base, px0, G + 5, rng.randint(6, 14), 2, hexc("#1f3e44"))
        rect(emis, px0 - 4, G + 4, 6, 1, hexc("#3fb6c4", 100))
    # water channel with glowing ripples
    rect(base, 0, G + 12, W, H - G - 12, WATER)
    for y in range(G + 16, H, 5):
        for x in range(rng.randrange(16), W, rng.randint(24, 60)):
            ln = rng.randint(5, 16)
            rect(emis, x, y, ln, 1, hexc("#3fb6c4", 140))
            rect(base, x + 2, y + 1, ln - 2, 1, shade(WATER, 1.3))
    # floating leaves and a little paper boat (no text)
    for _ in range(10):
        lx, ly = rng.randrange(W), rng.randrange(G + 18, H - 6)
        rect(base, lx, ly, 3, 2, hexc("#4f7a3a"))
    poly(base, [(900, 330), (924, 330), (918, 336), (906, 336)], hexc("#e8e4d8"))
    poly(base, [(910, 330), (914, 322), (918, 330)], hexc("#d8d4c8"))
    # ledges you can jump onto (match sewer.tscn)
    for (lx, lw, ly) in [(600, 140, 236), (1240, 160, 224)]:
        rect(base, lx, ly, lw, 10, STONE)
        rect(base, lx, ly, lw, 2, hexc("#5f7a76"))
        rect(base, lx + 4, ly + 10, lw - 8, 4, shade(STONE, 0.7))
        for k in range(lx + 10, lx + lw - 10, 40):
            poly(base, [(k, ly + 14), (k + 12, ly + 14), (k + 6, ly + 26)], shade(STONE, 0.6))
        moss(base, lx, ly + 10, lw, rng, hang=8)
    # ladder up to the street manhole
    for y in range(0, G, 12):
        rect(base, 44, y, 28, 2, hexc("#8a8a7a"))
        rect(base, 44, y + 2, 28, 1, hexc("#4a4a40"))
    rect(base, 44, 0, 2, G, hexc("#6a6a5e"))
    rect(base, 70, 0, 2, G, hexc("#6a6a5e"))
    rect(emis, 46, 0, 24, 4, hexc("#fff0c0"))   # daylight leaking from the manhole
    for k in range(6):
        rect(emis, 48 + k * 4, 4, 2, 30 - k * 3, hexc("#fff0c0", 60))
    # strings of little hanging lamps
    for (x0, x1) in [(120, 600), (840, 1280), (1400, 1880)]:
        for x in range(x0, x1):
            t = (x - x0) / (x1 - x0)
            y = int(52 + 44 * 4 * t * (1 - t))
            px(base, x, y, hexc("#0f1c1d"))
            if (x - x0) % 60 == 30:
                rect(base, x, y + 1, 1, 6, hexc("#0f1c1d"))
                rect(base, x - 3, y + 7, 7, 2, hexc("#3a3020"))
                rect(base, x - 2, y + 9, 5, 5, hexc("#8a6a2a"))
                rect(emis, x - 2, y + 9, 5, 5, hexc("#ffcf6a"))
                px(emis, x, y + 11, hexc("#fff8d0"))
    return {"far": (far, far_e), "near": (base, emis)}
