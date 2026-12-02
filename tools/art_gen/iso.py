"""Isometric art for the rooftop garden (drawn for the 640 x 360 game).

Tiles are 64x32 diamonds (Godot TileSet: Isometric, Diamond Down).
Props are drawn as little 3D boxes; each prop also reports its "anchor"
(the centre of its footprint) so the scene can place and y-sort it.
"""
import math
import random

import detail as D
from pix import (
    BAYER4, LEAF, LIT, disc, ellipse, hexc, leaf_blob, line, mix, new, paste, poly, px,
    rect, shade,
)

TW, TH = 64, 32
HW, HH = TW // 2, TH // 2          # half a tile: 32 across, 16 down
OUT = hexc("#2e2838")
FLOWERS = D.FLOWERS


# ------------------------------------------------------------------ tiles ---

def in_diamond(x, y):
    return abs(x - (TW - 1) / 2) / HW + abs(y - (TH - 1) / 2) / HH <= 1.0


def tile(kind, seed):
    rng = random.Random(seed)
    img = new(TW, TH)
    for y in range(TH):
        for x in range(TW):
            if not in_diamond(x, y):
                continue
            d = BAYER4[y % 4, x % 4]
            if kind.startswith("grass"):
                c = hexc("#5f9a45") if d < 0.5 else hexc("#589341")
                r = rng.random()
                if r < 0.08:
                    c = hexc("#7db552")
                elif r < 0.14:
                    c = hexc("#467a37")
            elif kind == "soil_rows":
                band = ((y * 2 - x) // 5) % 3
                c = [hexc("#7a5539"), hexc("#5e412d"), hexc("#46301f")][band]
                if band == 0 and rng.random() < 0.15:
                    c = hexc("#8d6646")
            elif kind == "soil":
                c = hexc("#6b4a33") if d < 0.6 else hexc("#5e412d")
                if rng.random() < 0.08:
                    c = hexc("#7d5a40")
            elif kind == "path":
                u, v = (x + 2 * y), (x - 2 * y + 80)
                cell = (u // 14, v // 14)
                cr = random.Random(cell[0] * 1000 + cell[1] + seed)
                c = shade(hexc("#bdb6a8"), cr.uniform(0.86, 1.08))
                if u % 14 in (0, 1) or v % 14 in (0, 1):
                    c = hexc("#7d7569")
                elif u % 14 == 2 or v % 14 == 2:
                    c = shade(c, 1.1)
            elif kind == "deck":
                band = (y * 2 + x) // 10
                c = hexc("#b07d52") if band % 2 == 0 else hexc("#a07048")
                if (y * 2 + x) % 10 == 0:
                    c = hexc("#6e4a33")
                elif rng.random() < 0.06:
                    c = shade(c, 0.88)   # wood grain
                if (y * 2 + x) % 10 == 5 and (x - 2 * y) % 24 in (0, 1):
                    c = hexc("#5a3d2a")   # nails
            elif kind == "roof":
                c = hexc("#a29c94") if d < 0.5 else hexc("#99938b")
                if rng.random() < 0.08:
                    c = hexc("#8b857d")
            px(img, x, y, c)
    if kind.startswith("grass"):
        for _ in range(22):  # grass blades poking up
            x, y = rng.randint(8, TW - 9), rng.randint(4, TH - 4)
            if in_diamond(x, y) and in_diamond(x, y - 3):
                h = rng.randint(2, 4)
                for k in range(h):
                    px(img, x + (k // 2) * rng.choice([0, 1]), y - k, hexc("#8cc45a") if k == h - 1 else hexc("#6fae4c"))
        for _ in range(6):
            x, y = rng.randint(8, TW - 9), rng.randint(4, TH - 4)
            if in_diamond(x, y):
                px(img, x, y, hexc("#3f6e33"))
                px(img, x + 1, y, hexc("#3f6e33"))
    if kind == "grass_flowers":
        for _ in range(9):
            x, y = rng.randint(10, TW - 11), rng.randint(5, TH - 5)
            if in_diamond(x, y) and in_diamond(x, y - 1):
                c = rng.choice(FLOWERS)
                px(img, x, y - 1, c)
                px(img, x + 1, y - 1, c)
                px(img, x, y, shade(c, 0.75))
    if kind in ("soil", "soil_rows"):
        for _ in range(6):
            x, y = rng.randint(8, TW - 9), rng.randint(4, TH - 4)
            if in_diamond(x, y):
                px(img, x, y, hexc("#9a8a7a"))
                px(img, x + 1, y, hexc("#bfb3a4"))
    return img


TILE_KINDS = ["grass", "grass2", "grass_flowers", "soil_rows", "soil", "path", "deck", "roof"]


def tile_atlas():
    atlas = new(TW * len(TILE_KINDS), TH)
    for i, k in enumerate(TILE_KINDS):
        paste(atlas, tile(k, i * 13 + 1), i * TW, 0)
    return atlas


# ------------------------------------------------------------ box helpers ---

class Box:
    """Footprint w (along +x, down-right) by d (along +y, down-left), h tall.
    Points are in image pixels; n = the north (top) ground corner."""

    def __init__(self, nx, ny, w, d, h):
        self.n = (nx, ny)
        self.e = (nx + w * HW, ny + w * HH)
        self.s = (nx + (w - d) * HW, ny + (w + d) * HH)
        self.w = (nx - d * HW, ny + d * HH)
        self.h = h
        self.wt, self.dt = w, d

    def up(self, p, k=None):
        return (p[0], p[1] - (self.h if k is None else k))

    def draw(self, img, top, left, right, outline=OUT):
        up = self.up
        poly(img, [self.w, self.s, up(self.s), up(self.w)], left)
        poly(img, [self.s, self.e, up(self.e), up(self.s)], right)
        poly(img, [up(self.n), up(self.e), up(self.s), up(self.w)], top)
        for a, b in [(self.w, self.s), (self.s, self.e), (up(self.n), up(self.e)), (up(self.e), up(self.s)),
                     (up(self.s), up(self.w)), (up(self.w), up(self.n)), (self.w, up(self.w)),
                     (self.s, up(self.s)), (self.e, up(self.e))]:
            line(img, a[0], a[1], b[0], b[1], outline)
        # a soft highlight along the top front edges
        a, b, c = up(self.w), up(self.s), up(self.e)
        line(img, a[0] + 1, a[1] + 1, b[0], b[1] + 1 - 0, shade(left, 1.12))
        line(img, b[0], b[1] + 1, c[0] - 1, c[1] + 1, shade(right, 1.12))

    def anchor(self):
        return ((self.n[0] + self.s[0]) / 2, (self.n[1] + self.s[1]) / 2)


def face_px(base, slope, u, v):
    """Point u pixels along a face and v pixels up from its bottom edge."""
    return (int(base[0] + u), int(round(base[1] + slope * u - v)))


def face_quad(img, base, slope, u0, u1, v0, v1, colour):
    for u in range(u0, u1):
        for v in range(v0, v1):
            px(img, *face_px(base, slope, u, v), colour)


def face_window(img, base, slope, u0, v0, w, h, rng, frame=OUT, glass=hexc("#8fb0c4"), emis=None):
    """A skewed window on a box face."""
    face_quad(img, base, slope, u0, u0 + w, v0, v0 + h, glass)
    for u in range(u0, u0 + w):
        for v in range(v0, v0 + h):
            if (u - u0) + (h - (v - v0)) in (5, 6, 11):
                px(img, *face_px(base, slope, u, v), hexc("#d2e6ee"))
    for u in range(u0, u0 + w):
        px(img, *face_px(base, slope, u, v0), frame)
        px(img, *face_px(base, slope, u, v0 + h - 1), frame)
        px(img, *face_px(base, slope, u, v0 + h // 2), frame)
    for v in range(v0, v0 + h):
        px(img, *face_px(base, slope, u0, v), frame)
        px(img, *face_px(base, slope, u0 + w - 1, v), frame)
        px(img, *face_px(base, slope, u0 + w // 2, v), frame)


def canvas(w, d, h, pad_top=8, pad=4):
    W = (w + d) * HW + pad * 2
    H = (w + d) * HH + h + pad_top + pad
    img = new(W, H)
    box = Box(d * HW + pad, h + pad_top, w, d, h)
    return img, box


def leafy(img, x, y, r, rng, colours=None):
    leaf_blob(img, x, y, r, rng, colours or LEAF)


# ------------------------------------------------------------------ props ---

def greenhouse():
    w, d, h = 4, 3, 92
    img, b = canvas(w, d, h, pad_top=28)
    frame = hexc("#4a4458")
    glass_l, glass_r, glass_t = hexc("#bfe3e6"), hexc("#94c4cf"), hexc("#dff3f2")
    b.draw(img, glass_t, glass_l, glass_r, frame)
    rng = random.Random(4)
    # plants and shelves seen through the glass
    for (base, slope, length, cols) in [
            (b.w, 0.5, d * HW, [hexc("#5f8f6a"), hexc("#79a983"), hexc("#99c3a0"), hexc("#4c7a58")]),
            (b.s, -0.5, w * HW, [hexc("#4f7c60"), hexc("#678f72"), hexc("#86ab8c"), hexc("#3d634b")])]:
        for u in range(4, length - 4):
            px(img, *face_px(base, slope, u, 26), hexc("#8a9a9a"))
        for _ in range(length // 3):
            u = rng.randint(6, length - 6)
            x, y = face_px(base, slope, u, rng.choice([rng.randint(4, 22), rng.randint(30, 44)]))
            leaf_blob(img, x, y, rng.uniform(3, 6), rng, cols)
            if rng.random() < 0.3:
                px(img, x, y - 2, rng.choice(FLOWERS))
        for _ in range(length // 10):     # tomatoes / hanging pots
            u = rng.randint(8, length - 8)
            x, y = face_px(base, slope, u, rng.randint(50, 70))
            line(img, x, y, x, y - 10, hexc("#6a7a7a"))
            disc(img, x, y + 3, 3, hexc("#c06a44"))
            leaf_blob(img, x, y - 1, 3, rng, cols)
    # window grid on both faces
    for (base, slope, length) in [(b.w, 0.5, d * HW), (b.s, -0.5, w * HW)]:
        for u in range(0, length + 1, 16):
            for v in range(0, h):
                px(img, *face_px(base, slope, min(u, length - 1), v), frame)
                px(img, *face_px(base, slope, min(u + 1, length - 1), v), frame)
        for v in (0, 1, 24, 48, 72, h - 1):
            for u in range(0, length):
                px(img, *face_px(base, slope, u, v), frame)
        for u in range(5, length, 32):   # shine
            for k in range(8):
                px(img, *face_px(base, slope, u + k, 56 + k), hexc("#f4ffff"))
                px(img, *face_px(base, slope, u + k + 3, 56 + k), hexc("#f4ffff"))
    # roof: glass panes with frames
    for k in range(0, w * HW + 1, 16):
        p0 = (b.up(b.n)[0] + k, b.up(b.n)[1] + k // 2)
        p1 = (p0[0] - d * HW, p0[1] + d * HH)
        line(img, p0[0], p0[1], p1[0], p1[1], frame)
    for k in range(0, d * HW + 1, 16):
        p0 = (b.up(b.n)[0] - k, b.up(b.n)[1] + k // 2)
        p1 = (p0[0] + w * HW, p0[1] + w * HH)
        line(img, p0[0], p0[1], p1[0], p1[1], frame)
    # roof vent window propped open
    tn = b.up(b.n)
    poly(img, [(tn[0] + 8, tn[1] + 12), (tn[0] + 40, tn[1] + 28), (tn[0] + 40, tn[1] + 20), (tn[0] + 8, tn[1] + 4)],
         hexc("#e8f8f8"), frame)
    # door on the left face
    face_quad(img, b.w, 0.5, 38, 60, 0, 46, hexc("#d4ecec"))
    for v in range(0, 47):
        for uu in (38, 39, 59, 60):
            px(img, *face_px(b.w, 0.5, uu, v), frame)
    for u in range(38, 61):
        px(img, *face_px(b.w, 0.5, u, 46), frame)
    px(img, *face_px(b.w, 0.5, 56, 22), hexc("#e9d27a"))
    return img, b, (w, d), "greenhouse"


def stair_hut():
    """Little brick stairwell hut with the door down to the apartment."""
    w, d, h = 3, 3, 76
    img, b = canvas(w, d, h, pad_top=40)
    brick, brick_r = hexc("#b0705a"), hexc("#8e5847")
    b.draw(img, hexc("#8f8a84"), brick, brick_r)
    rng = random.Random(11)
    for (base, slope, length, col) in [(b.w, 0.5, d * HW, brick), (b.s, -0.5, w * HW, brick_r)]:
        for v in range(2, h - 1):
            row = v // 6
            for u in range(1, length - 1):
                cellc = random.Random(row * 97 + (u + (8 if row % 2 else 0)) // 16 + int(slope * 10))
                c = shade(col, cellc.uniform(0.88, 1.1))
                if v % 6 == 0 or (u + (8 if row % 2 else 0)) % 16 == 0:
                    c = shade(col, 0.7)
                px(img, *face_px(base, slope, u, v), c)
        for _ in range(8):   # moss in the corners
            u = rng.randint(1, length - 2)
            for k in range(rng.randint(1, 4)):
                px(img, *face_px(base, slope, u + k, rng.randint(1, 4)), rng.choice(LEAF))
    # roof lip
    for p, q in [(b.up(b.w), b.up(b.s)), (b.up(b.s), b.up(b.e))]:
        line(img, p[0], p[1] + 1, q[0], q[1] + 1, hexc("#6b6560"))
        line(img, p[0], p[1] + 2, q[0], q[1] + 2, hexc("#6b6560"))
    # the door (left face) with a little window, step and mat
    face_quad(img, b.w, 0.5, 58, 86, 0, 52, hexc("#4f6f8a"))
    face_quad(img, b.w, 0.5, 62, 82, 30, 46, hexc("#a9c6d6"))
    face_quad(img, b.w, 0.5, 62, 82, 6, 24, hexc("#46637c"))
    for v in range(0, 53):
        for uu in (57, 58, 86, 87):
            px(img, *face_px(b.w, 0.5, uu, v), OUT)
    for u in range(57, 88):
        px(img, *face_px(b.w, 0.5, u, 52), OUT)
        px(img, *face_px(b.w, 0.5, u, 53), hexc("#d8cfc0"))
    for u in range(64, 72):
        px(img, *face_px(b.w, 0.5, u, 38), hexc("#d2e6ee"))
    px(img, *face_px(b.w, 0.5, 80, 22), hexc("#f2d16b"))
    px(img, *face_px(b.w, 0.5, 80, 21), hexc("#f2d16b"))
    # lamp above the door
    lx, ly = face_px(b.w, 0.5, 72, 62)
    rect(img, lx - 3, ly - 5, 7, 7, hexc("#f2d6a0"))
    rect(img, lx - 4, ly - 6, 9, 1, OUT)
    rect(img, lx - 4, ly + 2, 9, 1, OUT)
    # potted plants beside the door
    for uu in (44, 98):
        x, y = face_px(b.w, 0.5, uu, 0)
        D.pot_plant(img, x - 6, y + 8, random.Random(uu))
    # vent pipe + small skylight on the roof
    tx, ty = b.up(b.s)
    rect(img, tx + 20, ty - 46, 8, 22, hexc("#77706a"))
    rect(img, tx + 20, ty - 46, 2, 22, hexc("#99928a"))
    rect(img, tx + 18, ty - 48, 12, 4, hexc("#5c5650"))
    tn = b.up(b.n)
    poly(img, [(tn[0], tn[1] + 18), (tn[0] + 20, tn[1] + 28), (tn[0], tn[1] + 38), (tn[0] - 20, tn[1] + 28)],
         hexc("#a9c6d6"), OUT)
    # vine climbing the corner
    sx, sy = b.s
    for k in range(60):
        px(img, sx + (k // 9) % 2, sy - k, LEAF[k % 3])
        if k % 4 == 0:
            leaf_blob(img, sx + rng.randint(-3, 3), sy - k, 2.5, rng)
    return img, b, (w, d), "stair_hut"


def water_tank_iso():
    w, d = 2, 2
    img = new(96, 144)
    cx, top, rx, ry, body_h, legs = 48, 20, 30, 14, 60, 28
    steel = hexc("#3e3540")
    for lx in (cx - 22, cx - 8, cx + 8, cx + 22):
        rect(img, lx, top + body_h + ry - 4, 3, legs, steel)
    line(img, cx - 22, top + body_h + ry + 12, cx + 24, top + body_h + ry + 12, steel)
    line(img, cx - 22, top + body_h + ry, cx + 24, top + body_h + ry + 22, steel)
    line(img, cx + 24, top + body_h + ry, cx - 22, top + body_h + ry + 22, steel)
    body = hexc("#8a5a44")
    for x in range(-rx, rx + 1):
        f = 1.2 - (x + rx) / (2 * rx) * 0.55
        c = shade(body, f)
        yb = top + body_h + ry * math.sqrt(max(0, 1 - (x / rx) ** 2))
        yt = top + ry * math.sqrt(max(0, 1 - (x / rx) ** 2))
        for y in range(int(yt), int(yb) + 1):
            px(img, cx + x, y, c)
        for band in (14, 30, 46):
            px(img, cx + x, int(yt) + band, shade(c, 0.7))
            px(img, cx + x, int(yt) + band + 1, shade(c, 1.08))
        px(img, cx + x, int(yb), OUT)
    for y in range(top, top + body_h + 1):
        px(img, cx - rx, y, OUT)
        px(img, cx + rx, y, OUT)
    ellipse(img, cx, top, rx, ry, shade(body, 1.2))
    ellipse(img, cx, top, rx - 5, ry - 3, shade(body, 1.05))
    poly(img, [(cx - 10, top), (cx + 10, top), (cx, top - 12)], shade(body, 0.85), OUT)
    rng = random.Random(2)
    for _ in range(160):
        x, y = rng.randint(cx - rx + 2, cx + rx - 2), rng.randint(top + ry, top + body_h)
        px(img, x, y, rng.choice([hexc("#6d4535"), hexc("#a36d4f"), hexc("#7b4a36")]))
    for _ in range(8):
        x = rng.randint(cx - rx + 4, cx + rx - 4)
        for k in range(rng.randint(6, 20)):
            px(img, x, top + ry + 6 + k, hexc("#6a3f30"))
    # ladder
    for k in range(top + 10, top + body_h + ry + legs, 6):
        rect(img, cx + rx - 4, k, 10, 1, steel)
    rect(img, cx + rx - 4, top + 8, 1, body_h + ry + legs - 8, steel)
    rect(img, cx + rx + 5, top + 8, 1, body_h + ry + legs - 8, steel)
    return img, (cx, 144 - 16 - 4), (w, d), "water_tank"


def planter(w, d):
    img, b = canvas(w, d, 18, pad_top=28)
    wood, wood_r = hexc("#a8744c"), hexc("#8a5d3c")
    b.draw(img, hexc("#6b4a33"), wood, wood_r)
    for (base, slope, length, col) in [(b.w, 0.5, d * HW, wood), (b.s, -0.5, w * HW, wood_r)]:
        for u in range(0, length):
            px(img, *face_px(base, slope, u, 9), shade(col, 0.7))
            px(img, *face_px(base, slope, u, 10), shade(col, 1.1))
        for u in range(0, length, 32):
            for v in range(1, 18):
                px(img, *face_px(base, slope, u, v), shade(col, 0.6))
    rng = random.Random(w * 10 + d)
    U = b.up
    mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    if d >= w:
        n, s = mid(U(b.n), U(b.e)), mid(U(b.w), U(b.s))
    else:
        n, s = mid(U(b.n), U(b.w)), mid(U(b.e), U(b.s))
    for k in range(max(w, d) * 4):
        t = (k + 0.5) / (max(w, d) * 4)
        x = int(n[0] + (s[0] - n[0]) * t)
        y = int(n[1] + (s[1] - n[1]) * t)
        r = rng.random()
        if r < 0.4:
            leaf_blob(img, x + rng.randint(-3, 3), y - 6, rng.uniform(5, 8), rng)
            for _ in range(3):
                if rng.random() < 0.6:
                    px(img, x + rng.randint(-5, 5), y - 6 + rng.randint(-5, 3), rng.choice(FLOWERS))
        elif r < 0.75:
            for j in range(-4, 5, 2):
                line(img, x + j // 2, y, x + j * 2, y - 12 - abs(j), LEAF[1 + (j // 2 % 2)])
                px(img, x + j * 2, y - 13 - abs(j), LEAF[2])
        else:   # lettuce
            leaf_blob(img, x, y - 3, 4.5, rng, [hexc("#5d8f4a"), hexc("#8dbf6a"), hexc("#b6df8c"), hexc("#4a7a3a")])
    return img, b, (w, d), "planter_%dx%d" % (w, d)


def shed():
    w, d, h = 2, 2, 52
    img, b = canvas(w, d, h, pad_top=34)
    sl, sr = hexc("#9bb8a6"), hexc("#7f9c8a")
    b.draw(img, hexc("#7a5a8a"), sl, sr)
    for (base, slope, length, col) in [(b.w, 0.5, d * HW, sl), (b.s, -0.5, w * HW, sr)]:
        for u in range(4, length, 8):
            for v in range(0, h):
                px(img, *face_px(base, slope, u, v), shade(col, 0.82))
                px(img, *face_px(base, slope, u + 1, v), shade(col, 1.06))
    # pitched roof
    n, e, s, wv = b.up(b.n), b.up(b.e), b.up(b.s), b.up(b.w)
    ridge0 = ((n[0] + wv[0]) / 2, (n[1] + wv[1]) / 2 - 20)
    ridge1 = ((e[0] + s[0]) / 2, (e[1] + s[1]) / 2 - 20)
    poly(img, [wv, s, ridge1, ridge0], hexc("#b0574a"), OUT)
    poly(img, [s, e, ridge1], hexc("#8e4539"), OUT)
    for k in range(1, 6):   # roof shingle rows
        t = k / 6
        a = (wv[0] + (ridge0[0] - wv[0]) * t, wv[1] + (ridge0[1] - wv[1]) * t)
        c = (s[0] + (ridge1[0] - s[0]) * t, s[1] + (ridge1[1] - s[1]) * t)
        line(img, a[0], a[1], c[0], c[1], hexc("#8e4539"))
    # door + window
    face_quad(img, b.s, -0.5, 20, 44, 0, 38, hexc("#5b4a3a"))
    for v in range(0, 39):
        px(img, *face_px(b.s, -0.5, 32, v), hexc("#46382c"))
    px(img, *face_px(b.s, -0.5, 30, 18), hexc("#e9d27a"))
    face_window(img, b.w, 0.5, 18, 22, 24, 18, random.Random(1))
    # tools leaning on the wall
    x, y = face_px(b.w, 0.5, 52, 0)
    line(img, x, y, x + 4, y - 40, hexc("#8a6a4a"))
    rect(img, x - 3, y - 4, 7, 4, hexc("#9aa3a6"))
    return img, b, (w, d), "shed"


def bench():
    w, d = 2, 1
    img, b = canvas(w, d, 12, pad_top=22)
    seat = hexc("#c28a5a")
    b.draw(img, seat, hexc("#8a5d3c"), hexc("#a8744c"))
    n, e = b.up(b.n), b.up(b.e)
    poly(img, [n, e, (e[0], e[1] - 14), (n[0], n[1] - 14)], hexc("#b07d52"), OUT)
    for k in (-5, -10):
        line(img, n[0], n[1] + k, e[0], e[1] + k, hexc("#8a5d3c"))
    # slats on the seat
    wv, s = b.up(b.w), b.up(b.s)
    for t in (0.33, 0.66):
        a = (n[0] + (wv[0] - n[0]) * t, n[1] + (wv[1] - n[1]) * t)
        c = (e[0] + (s[0] - e[0]) * t, e[1] + (s[1] - e[1]) * t)
        line(img, a[0], a[1], c[0], c[1], hexc("#a8744c"))
    # a cushion
    x, y = (n[0] + s[0]) / 2, (n[1] + s[1]) / 2
    ellipse(img, x, y - 3, 9, 4, hexc("#b98ad6"))
    ellipse(img, x - 1, y - 4, 6, 2, hexc("#d4b0ea"))
    return img, b, (w, d), "bench"


def crate_stack():
    """A wooden crate full of seed packets."""
    w, d, h = 1, 1, 20
    img, b = canvas(w, d, h, pad_top=18)
    wood = hexc("#b07d52")
    b.draw(img, hexc("#6b4a33"), wood, hexc("#946540"))
    for (base, slope, col) in [(b.w, 0.5, wood), (b.s, -0.5, hexc("#946540"))]:
        for v in (7, 14):
            for u in range(1, HW):
                px(img, *face_px(base, slope, u, v), shade(col, 0.7))
    tx, ty = b.up(b.n)
    for k, c in enumerate([hexc("#e8607a"), hexc("#f2d16b"), hexc("#7fa9cf"), hexc("#b98ad6"), hexc("#86bd4f")]):
        bx, by = tx - 12 + k * 6, ty + 6 - (k % 2) * 3
        rect(img, bx, by, 5, 11, c)
        rect(img, bx, by, 5, 1, hexc("#ffffff"))
        disc(img, bx + 2, by + 5, 1, shade(c, 0.6))
    return img, b, (w, d), "crates"


def pot_tree():
    img = new(60, 88)
    cx = 30
    pot = hexc("#c06a44")
    poly(img, [(cx - 14, 64), (cx + 14, 64), (cx + 10, 82), (cx - 10, 82)], pot, OUT)
    rect(img, cx - 15, 62, 31, 4, shade(pot, 1.15))
    rect(img, cx + 4, 66, 4, 15, shade(pot, 0.82))
    ellipse(img, cx, 63, 13, 3, hexc("#5e412d"))
    rect(img, cx - 2, 34, 4, 30, hexc("#6d4a37"))
    rect(img, cx - 2, 34, 1, 30, hexc("#8a6248"))
    line(img, cx, 44, cx + 8, 36, hexc("#6d4a37"))
    rng = random.Random(8)
    for _ in range(16):
        leaf_blob(img, cx + rng.randint(-12, 12), 26 + rng.randint(-12, 10), rng.uniform(7, 11), rng)
    for _ in range(9):
        disc(img, cx + rng.randint(-16, 16), 26 + rng.randint(-12, 12), 2, hexc("#f2a03d"))
        px(img, cx + rng.randint(-16, 16), 26 + rng.randint(-12, 12), hexc("#ffd27a"))
    return img, (cx, 80), (1, 1), "pot_tree"


def pot_small(seed):
    rng = random.Random(seed)
    img = new(32, 40)
    D.pot_plant(img, 16, 36, rng)
    leaf_blob(img, 16, 18, 5, rng) if seed == 3 else None
    return img, (16, 34), (1, 1), "pot_%d" % seed


def lantern():
    img = new(24, 68)
    c = OUT
    rect(img, 10, 20, 4, 44, c)
    rect(img, 11, 20, 1, 44, hexc("#5a5068"))
    rect(img, 6, 62, 12, 4, c)
    rect(img, 6, 6, 12, 16, c)
    rect(img, 8, 8, 8, 12, hexc("#f6dc9a"))
    rect(img, 8, 8, 8, 2, hexc("#fff3c8"))
    rect(img, 11, 8, 2, 12, c)
    poly(img, [(4, 6), (20, 6), (12, 0)], c)
    return img, (12, 64), (1, 1), "lantern"


def ac_box():
    img, b = canvas(1, 1, 24, pad_top=4)
    b.draw(img, hexc("#e6e1cf"), hexc("#d2ccb8"), hexc("#b8b29e"))
    cx, cy = face_px(b.s, -0.5, 16, 12)
    ellipse(img, cx, cy, 8, 8, hexc("#7c776d"))
    ellipse(img, cx, cy, 6, 6, hexc("#958f84"))
    for a in range(0, 360, 90):
        t = math.radians(a + 20)
        line(img, cx, cy, int(cx + 6 * math.cos(t)), int(cy + 6 * math.sin(t)), hexc("#5b5650"))
    for v in range(4, 22, 3):
        for u in range(2, 14):
            px(img, *face_px(b.w, 0.5, u, v), hexc("#b8b29e"))
    return img, b, (1, 1), "ac_unit"


def birdbath():
    img = new(48, 52)
    cx = 24
    rect(img, cx - 4, 20, 8, 24, hexc("#c9c2b4"))
    rect(img, cx - 4, 20, 2, 24, hexc("#e0d9cb"))
    ellipse(img, cx, 44, 10, 4, hexc("#a9a294"))
    ellipse(img, cx, 18, 18, 7, hexc("#d9d2c4"))
    ellipse(img, cx, 16, 15, 4, hexc("#6fb6d0"))
    rect(img, cx - 8, 15, 5, 1, hexc("#c9f0ff"))
    # a little bird
    ellipse(img, cx + 9, 10, 4, 3, hexc("#8a5a44"))
    disc(img, cx + 12, 7, 2.5, hexc("#8a5a44"))
    px(img, cx + 15, 7, hexc("#e8a33a"))
    px(img, cx + 12, 6, OUT)
    ellipse(img, cx + 9, 11, 2, 1, hexc("#e8c09a"))
    return img, (cx, 44), (1, 1), "birdbath"


def crops():
    """Small plants that sit on the soil tiles (no collision)."""
    out = {}
    img = new(20, 18)
    for j in range(-4, 5, 2):
        line(img, 10, 16, 10 + j, 8 - (j % 4 == 0), LEAF[2 - (abs(j) % 2)])
        px(img, 10 + j, 7, LEAF[2])
    out["sprout"] = (img, (10, 16))
    img = new(24, 26)
    for j in range(-6, 7, 2):
        line(img, 12, 18, 12 + j, 4 + abs(j), LEAF[1 + (j // 2 % 2)])
        px(img, 12 + j, 3 + abs(j), LEAF[2])
    poly(img, [(9, 18), (15, 18), (12, 24)], hexc("#e8803a"))
    rect(img, 10, 19, 3, 1, hexc("#f2a05a"))
    out["carrot"] = (img, (12, 21))
    img = new(28, 22)
    leaf_blob(img, 14, 12, 9, random.Random(1), [hexc("#5d8f4a"), hexc("#8dbf6a"), hexc("#b6df8c"), hexc("#4a7a3a")])
    for k in range(-6, 7, 3):
        line(img, 14, 12, 14 + k, 6, hexc("#d6efb0"))
    out["cabbage"] = (img, (14, 20))
    img = new(24, 52)
    rect(img, 11, 16, 2, 34, hexc("#4b8a3d"))
    ellipse(img, 8, 32, 4, 2, LEAF[1])
    ellipse(img, 16, 38, 4, 2, LEAF[1])
    for k in range(12):
        a = k * math.pi / 6
        ellipse(img, int(12 + 7 * math.cos(a)), int(12 + 7 * math.sin(a)), 3, 3, hexc("#f2c94c"))
    disc(img, 12, 12, 4.5, hexc("#7a4b2a"))
    for k in range(5):
        px(img, 10 + k, 11 + (k % 2), hexc("#5e3a22"))
    out["sunflower"] = (img, (12, 50))
    img = new(24, 20)
    rng = random.Random(3)
    for _ in range(9):
        x, y = rng.randint(3, 20), rng.randint(3, 11)
        line(img, x, y, x + rng.randint(-1, 1), 18, LEAF[1])
        c = rng.choice(FLOWERS)
        rect(img, x - 1, y - 1, 3, 2, c)
        px(img, x, y - 1, shade(c, 1.2))
    out["flowers"] = (img, (12, 18))
    return out


# ----------------------------------------------------------- roof + city ---

N_TILES = 40
ROOF_OFFSET = (-1280, -80)   # where the big roof images sit in the scene
WALL_H = 840


def P(gx, gy):
    """Scene position of a grid corner (between tiles)."""
    return (HW + (gx - gy) * HW, (gx + gy) * HH)


def _img_pt(p):
    return (p[0] - ROOF_OFFSET[0], p[1] - ROOF_OFFSET[1])


ROOF_W = 2624


def roof_back():
    """Low brick parapet along the two back edges (drawn behind everything)."""
    n = N_TILES
    img = new(ROOF_W, 1440)
    a, b_, c = _img_pt(P(0, n)), _img_pt(P(0, 0)), _img_pt(P(n, 0))
    hgt = 24
    for (p, q, col, slope) in [(a, b_, hexc("#9a6a58"), -0.5), (b_, c, hexc("#b07c66"), 0.5)]:
        poly(img, [p, q, (q[0], q[1] - hgt), (p[0], p[1] - hgt)], col)
        steps = int(abs(q[0] - p[0]))
        for u in range(steps):
            for v in range(1, hgt - 3):
                row = v // 6
                c2 = col
                if v % 6 == 0 or (u + (8 if row % 2 else 0)) % 16 == 0:
                    c2 = shade(col, 0.75)
                elif random.Random(row * 1000 + (u + (8 if row % 2 else 0)) // 16).random() < 0.3:
                    c2 = shade(col, 0.9)
                px(img, *face_px(p, slope, u, v), c2)
            for v in range(hgt - 4, hgt + 1):
                px(img, *face_px(p, slope, u, v), hexc("#d6c2b0") if v > hgt - 2 else hexc("#c4ab98"))
    return img


def roof_front(rng):
    """The two visible outside walls of the building, dropping down below the
    roof, plus the safety railing along the front edges."""
    n = N_TILES
    img = new(ROOF_W, 1280 + 80 + WALL_H + 40)
    emis = new(img.width, img.height)
    wv, s, e = _img_pt(P(0, n)), _img_pt(P(n, n)), _img_pt(P(n, 0))
    left, right = hexc("#d9c7a8"), hexc("#b9a68c")
    poly(img, [wv, s, (s[0], s[1] + WALL_H), (wv[0], wv[1] + WALL_H)], left)
    poly(img, [s, e, (e[0], e[1] + WALL_H), (s[0], s[1] + WALL_H)], right)
    for (base, slope, length, col) in [(wv, 0.5, n * HW, left), (s, -0.5, n * HW, right)]:
        # plaster speckle
        for _ in range(length * WALL_H // 40):
            u, v = rng.randrange(length), -rng.randrange(WALL_H)
            px(img, *face_px(base, slope, u, v), shade(col, rng.choice([0.93, 1.05])))
        # cornice
        for u in range(length):
            for v in range(-12, 0):
                c = shade(col, 1.12) if v > -4 else shade(col, 0.95) if v > -9 else shade(col, 0.72)
                px(img, *face_px(base, slope, u, v), c)
        # rows of windows, balconies and AC units going down the building
        for row, vv in enumerate(range(-44, -WALL_H, -68)):
            for u in range(length):
                px(img, *face_px(base, slope, u, vv + 6), shade(col, 0.9))
            for u0 in range(28, length - 40, 52):
                lit = rng.random() < 0.4
                lc = rng.choice(LIT)
                ww, wh = 24, 32
                for u in range(u0, u0 + ww):
                    for v in range(vv - wh, vv):
                        edge = u in (u0, u0 + ww - 1, u0 + ww // 2) or v in (vv - wh, vv - 1, vv - wh // 2)
                        x, y = face_px(base, slope, u, v)
                        glass = hexc("#7f9fb4") if (u - u0) + (v - vv) > -14 else hexc("#a9c6d6")
                        px(img, x, y, OUT if edge else glass)
                        if lit and not edge:
                            px(emis, x, y, lc)
                for u in range(u0 - 3, u0 + ww + 3):    # sill + lintel
                    px(img, *face_px(base, slope, u, vv), shade(col, 1.15))
                    px(img, *face_px(base, slope, u, vv - 1), shade(col, 0.7))
                    px(img, *face_px(base, slope, u, vv - wh - 1), shade(col, 1.1))
                r = rng.random()
                if r < 0.2:
                    for u in range(u0 + ww + 4, u0 + ww + 22):
                        for v in range(vv - 20, vv - 4):
                            edge = v in (vv - 20, vv - 5) or u in (u0 + ww + 4, u0 + ww + 21)
                            px(img, *face_px(base, slope, u, v), OUT if edge else hexc("#e6e1cf"))
                elif r < 0.4:
                    for u in range(u0 - 2, u0 + ww + 2):   # flower box
                        for v in range(vv - 6, vv):
                            px(img, *face_px(base, slope, u, v), hexc("#9a6540"))
                        if u % 3 == 0:
                            x, y = face_px(base, slope, u, vv - 7)
                            px(img, x, y, rng.choice(LEAF[:3] + FLOWERS[:2]))
                            px(img, x, y - 1, LEAF[2])
        for _ in range(120):   # stains running down
            u = rng.randint(0, length - 1)
            v0 = rng.randint(-WALL_H, -14)
            for k in range(rng.randint(6, 30)):
                px(img, *face_px(base, slope, u, v0 - k), shade(col, 0.9))
    # railing on the front edges
    rail = hexc("#3f4a4f")
    for (p, q) in [(wv, s), (s, e)]:
        steps = int(abs(q[0] - p[0]))
        for i in range(steps + 1):
            t = i / steps
            x = int(round(p[0] + (q[0] - p[0]) * t))
            y = int(round(p[1] + (q[1] - p[1]) * t))
            px(img, x, y - 24, rail)
            px(img, x, y - 23, shade(rail, 1.4))
            px(img, x, y - 12, shade(rail, 1.2))
            if i % 12 == 0:
                rect(img, x, y - 24, 2, 24, rail)
            elif i % 4 == 0:
                rect(img, x, y - 22, 1, 22, shade(rail, 1.15))
    return img, emis


def iso_backdrop(time, rng):
    """Sky and a wide city skyline behind the rooftop (one per time of day)."""
    from city import far_skyline, mid_blocks
    from pix import sky, with_emission
    W, H = 840, 600
    img = sky(W, H, time, random.Random(1), horizon=400)
    far, far_e = far_skyline(W, H, random.Random(71), 340, hexc("#a9b4c4"))
    paste(img, with_emission(far, far_e, time, 0.75), 0, 0)
    mid, mid_e = mid_blocks(W, H, random.Random(72), 430, [hexc("#d8d2c6"), hexc("#cfc6d6"), hexc("#e6d4c2")])
    paste(img, with_emission(mid, mid_e, time, 0.45), 0, 0)
    near, near_e = mid_blocks(W, H, random.Random(73), 520, [hexc("#c9b8a8"), hexc("#b8a8b8"), hexc("#d6c0a6")])
    paste(img, with_emission(near, near_e, time, 0.25), 0, 60)
    return img
