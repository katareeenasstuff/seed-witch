"""Isometric art for the rooftop garden.

Tiles are 32x16 diamonds (Godot TileSet: Isometric, Diamond Down).
Props are drawn as little 3D boxes; each prop also reports its "anchor"
(the centre of its footprint) so the scene can place and y-sort it.
"""
import math
import random

from pix import (
    BAYER4, LEAF, LIT, disc, ellipse, hexc, leaf_blob, line, mix, new, paste, poly, px,
    rect, shade, window,
)

TW, TH = 32, 16
OUT = hexc("#2e2838")


# ------------------------------------------------------------------ tiles ---

def in_diamond(x, y):
    return abs(x - 15.5) / 16 + abs(y - 7.5) / 8 <= 1.0


def tile(kind, seed):
    rng = random.Random(seed)
    img = new(TW, TH)
    for y in range(TH):
        for x in range(TW):
            if not in_diamond(x, y):
                continue
            d = BAYER4[y % 4, x % 4]
            if kind.startswith("grass"):
                c = hexc("#5f9a45") if d < 0.5 else hexc("#558f40")
                r = rng.random()
                if r < 0.10:
                    c = hexc("#7db552")
                elif r < 0.17:
                    c = hexc("#467a37")
            elif kind == "soil_rows":
                c = hexc("#6b4a33") if ((y * 2 - x) // 3) % 2 == 0 else hexc("#4e3424")
                if rng.random() < 0.06:
                    c = hexc("#7d5a40")
            elif kind == "soil":
                c = hexc("#6b4a33") if d < 0.6 else hexc("#5e412d")
                if rng.random() < 0.08:
                    c = hexc("#7d5a40")
            elif kind == "path":
                cell = ((x + 2 * y) // 7, (x - 2 * y + 40) // 7)
                cr = random.Random(hash(cell) + seed)
                c = shade(hexc("#b9b2a5"), cr.uniform(0.88, 1.06))
                if (x + 2 * y) % 7 == 0 or (x - 2 * y + 40) % 7 == 0:
                    c = hexc("#7d7569")
            elif kind == "deck":
                c = hexc("#b07d52") if ((y * 2 + x) // 5) % 2 == 0 else hexc("#9a6a45")
                if (y * 2 + x) % 5 == 0:
                    c = hexc("#6e4a33")
            elif kind == "roof":
                c = hexc("#a29c94") if d < 0.5 else hexc("#99938b")
                if rng.random() < 0.08:
                    c = hexc("#8b857d")
            px(img, x, y, c)
    if kind == "grass_flowers":
        for _ in range(5):
            x, y = rng.randint(6, 25), rng.randint(3, 12)
            if in_diamond(x, y):
                px(img, x, y, rng.choice([hexc("#f2d16b"), hexc("#ffffff"), hexc("#e8607a"), hexc("#b98ad6")]))
    if kind.startswith("grass"):
        for _ in range(4):  # little tufts poking up
            x, y = rng.randint(6, 25), rng.randint(4, 12)
            if in_diamond(x, y) and in_diamond(x, y - 1):
                px(img, x, y - 1, hexc("#8cc45a"))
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
        self.e = (nx + w * 16, ny + w * 8)
        self.s = (nx + (w - d) * 16, ny + (w + d) * 8)
        self.w = (nx - d * 16, ny + d * 8)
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

    def anchor(self):
        return ((self.n[0] + self.s[0]) / 2, (self.n[1] + self.s[1]) / 2)


def face_px(base, slope, u, v):
    """Point u pixels along a face and v pixels up from its bottom edge."""
    return (int(base[0] + u), int(round(base[1] + slope * u - v)))


def face_quad(img, base, slope, u0, u1, v0, v1, colour):
    for u in range(u0, u1):
        for v in range(v0, v1):
            x, y = face_px(base, slope, u, v)
            px(img, x, y, colour)


def canvas(w, d, h, pad_top=4, pad=2):
    W = (w + d) * 16 + pad * 2
    H = (w + d) * 8 + h + pad_top + pad
    img = new(W, H)
    box = Box(d * 16 + pad, h + pad_top, w, d, h)
    return img, box


# ------------------------------------------------------------------ props ---

def greenhouse():
    w, d, h = 4, 3, 46
    img, b = canvas(w, d, h, pad_top=14)
    frame = hexc("#4a4458")
    glass_l, glass_r, glass_t = hexc("#bfe3e6"), hexc("#94c4cf"), hexc("#dff3f2")
    # plants inside (seen through the glass)
    b.draw(img, glass_t, glass_l, glass_r, frame)
    rng = random.Random(4)
    for _ in range(26):
        u = rng.randint(4, d * 16 - 4)
        x, y = face_px(b.w, 0.5, u, rng.randint(2, 14))
        leaf_blob(img, x, y, rng.uniform(1.5, 3), rng, [hexc("#5f8f6a"), hexc("#79a983"), hexc("#99c3a0"), hexc("#4c7a58")])
    for _ in range(30):
        u = rng.randint(4, w * 16 - 4)
        x, y = face_px(b.s, -0.5, u, rng.randint(2, 14))
        leaf_blob(img, x, y, rng.uniform(1.5, 3), rng, [hexc("#4f7c60"), hexc("#678f72"), hexc("#86ab8c"), hexc("#3d634b")])
    # window grid on both faces
    for (base, slope, length) in [(b.w, 0.5, d * 16), (b.s, -0.5, w * 16)]:
        for u in range(0, length + 1, 8):
            for v in range(0, h):
                px(img, *face_px(base, slope, min(u, length - 1), v), frame)
        for v in (0, 12, 24, 36, h - 1):
            for u in range(0, length):
                px(img, *face_px(base, slope, u, v), frame)
        # shine
        for u in range(3, length, 16):
            for k in range(4):
                px(img, *face_px(base, slope, u + k, 30 + k), hexc("#f4ffff"))
    # roof: a glass ridge
    top_n, top_s = b.up(b.n), b.up(b.s)
    for k in range(0, w * 16, 8):
        p0 = (b.up(b.n)[0] + k, b.up(b.n)[1] + k // 2)
        p1 = (p0[0] - d * 16, p0[1] + d * 8)
        line(img, p0[0], p0[1], p1[0], p1[1], frame)
    # door on the left face
    face_quad(img, b.w, 0.5, 20, 30, 0, 22, hexc("#d4ecec"))
    for v in range(0, 23):
        px(img, *face_px(b.w, 0.5, 20, v), frame)
        px(img, *face_px(b.w, 0.5, 30, v), frame)
    return img, b, (w, d), "greenhouse"


def stair_hut():
    """Little brick stairwell hut with the door down to the apartment."""
    w, d, h = 3, 3, 38
    img, b = canvas(w, d, h, pad_top=12)
    brick, brick_r = hexc("#b0705a"), hexc("#8e5847")
    b.draw(img, hexc("#8f8a84"), brick, brick_r)
    for (base, slope, length, col) in [(b.w, 0.5, d * 16, brick), (b.s, -0.5, w * 16, brick_r)]:
        for v in range(3, h, 4):
            off = 0 if (v // 4) % 2 else 4
            for u in range(off, length, 8):
                px(img, *face_px(base, slope, u, v), shade(col, 0.78))
            for u in range(1, length - 1):
                if (u + v) % 11 == 0:
                    px(img, *face_px(base, slope, u, v), shade(col, 1.1))
    # roof lip
    for p, q in [(b.up(b.w), b.up(b.s)), (b.up(b.s), b.up(b.e))]:
        line(img, p[0], p[1] + 1, q[0], q[1] + 1, hexc("#6b6560"))
    # the door (left face)
    face_quad(img, b.w, 0.5, 30, 44, 0, 26, hexc("#4f6f8a"))
    face_quad(img, b.w, 0.5, 32, 42, 14, 23, hexc("#a9c6d6"))
    for v in range(0, 27):
        px(img, *face_px(b.w, 0.5, 29, v), OUT)
        px(img, *face_px(b.w, 0.5, 44, v), OUT)
    for u in range(29, 45):
        px(img, *face_px(b.w, 0.5, u, 26), OUT)
    px(img, *face_px(b.w, 0.5, 41, 11), hexc("#f2d16b"))
    # little lamp above the door
    lx, ly = face_px(b.w, 0.5, 37, 31)
    rect(img, lx - 1, ly - 2, 3, 3, hexc("#f2d6a0"))
    # vent pipe on the roof
    tx, ty = b.up(b.s)
    rect(img, tx + 10, ty - 22, 4, 10, hexc("#77706a"))
    rect(img, tx + 9, ty - 23, 6, 2, hexc("#5c5650"))
    return img, b, (w, d), "stair_hut"


def water_tank_iso():
    w, d = 2, 2
    img = new(48, 72)
    cx, top, rx, ry, body_h, legs = 24, 10, 15, 7, 30, 14
    for lx in (cx - 11, cx - 4, cx + 4, cx + 11):
        rect(img, lx, top + body_h + ry - 2, 2, legs, hexc("#3e3540"))
    line(img, cx - 11, top + body_h + ry + 6, cx + 12, top + body_h + ry + 6, hexc("#3e3540"))
    body = hexc("#8a5a44")
    for x in range(-rx, rx + 1):
        shadef = 1.15 - (x + rx) / (2 * rx) * 0.45
        c = shade(body, shadef)
        yb = top + body_h + ry * math.sqrt(max(0, 1 - (x / rx) ** 2))
        yt = top + ry * math.sqrt(max(0, 1 - (x / rx) ** 2))
        for y in range(int(yt), int(yb) + 1):
            px(img, cx + x, y, c)
        for band in (8, 20):
            px(img, cx + x, int(yt) + band, shade(c, 0.75))
    ellipse(img, cx, top, rx, ry, shade(body, 1.2))
    ellipse(img, cx, top, rx - 3, ry - 2, shade(body, 1.05))
    rect(img, cx - 2, top - 4, 4, 3, shade(body, 0.7))
    rng = random.Random(2)
    for _ in range(40):
        x, y = rng.randint(cx - rx + 1, cx + rx - 1), rng.randint(top + ry, top + body_h)
        px(img, x, y, rng.choice([hexc("#6d4535"), hexc("#a36d4f")]))
    return img, (cx, 72 - 8 - 2), (w, d), "water_tank"


def planter(w, d):
    img, b = canvas(w, d, 9, pad_top=12)
    b.draw(img, hexc("#6b4a33"), hexc("#a8744c"), hexc("#8a5d3c"))
    for (base, slope, length) in [(b.w, 0.5, d * 16), (b.s, -0.5, w * 16)]:
        for u in range(0, length):
            px(img, *face_px(base, slope, u, 4), hexc("#6e4a33"))
    rng = random.Random(w * 10 + d)
    # plants growing out of the soil
    # run the plants along the long side of the box
    U = b.up
    mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    if d >= w:
        n, s = mid(U(b.n), U(b.e)), mid(U(b.w), U(b.s))
    else:
        n, s = mid(U(b.n), U(b.w)), mid(U(b.e), U(b.s))
    for k in range(max(w, d) * 3):
        t = (k + 0.5) / (max(w, d) * 3)
        x = int(n[0] + (s[0] - n[0]) * t)
        y = int(n[1] + (s[1] - n[1]) * t)
        if rng.random() < 0.5:
            leaf_blob(img, x + rng.randint(-2, 2), y - 3, rng.uniform(2.5, 4), rng)
            if rng.random() < 0.4:
                px(img, x, y - 5, rng.choice([hexc("#e8607a"), hexc("#f2d16b"), hexc("#ffffff")]))
        else:
            for j in range(-2, 3):
                line(img, x + j, y, x + j * 2, y - 6 - abs(j), LEAF[1 + (j % 2)])
    return img, b, (w, d), "planter_%dx%d" % (w, d)


def shed():
    w, d, h = 2, 2, 26
    img, b = canvas(w, d, h, pad_top=16)
    b.draw(img, hexc("#7a5a8a"), hexc("#9bb8a6"), hexc("#7f9c8a"))
    for (base, slope, length, col) in [(b.w, 0.5, d * 16, hexc("#9bb8a6")), (b.s, -0.5, w * 16, hexc("#7f9c8a"))]:
        for u in range(3, length, 4):
            for v in range(0, h):
                px(img, *face_px(base, slope, u, v), shade(col, 0.85))
    # pitched roof
    n, e, s, wv = b.up(b.n), b.up(b.e), b.up(b.s), b.up(b.w)
    ridge0 = ((n[0] + wv[0]) / 2, (n[1] + wv[1]) / 2 - 10)
    ridge1 = ((e[0] + s[0]) / 2, (e[1] + s[1]) / 2 - 10)
    poly(img, [wv, s, ridge1, ridge0], hexc("#b0574a"), OUT)
    poly(img, [s, e, ridge1], hexc("#8e4539"), OUT)
    face_quad(img, b.s, -0.5, 10, 22, 0, 18, hexc("#5b4a3a"))
    return img, b, (w, d), "shed"


def bench():
    w, d = 2, 1
    img, b = canvas(w, d, 6, pad_top=10)
    b.draw(img, hexc("#c28a5a"), hexc("#8a5d3c"), hexc("#a8744c"))
    # backrest along the north-east side
    n, e = b.up(b.n), b.up(b.e)
    poly(img, [n, e, (e[0], e[1] - 7), (n[0], n[1] - 7)], hexc("#b07d52"), OUT)
    return img, b, (w, d), "bench"


def crate_stack():
    """A wooden crate full of seed packets."""
    w, d, h = 1, 1, 10
    img, b = canvas(w, d, h, pad_top=8)
    b.draw(img, hexc("#6b4a33"), hexc("#b07d52"), hexc("#946540"))
    tx, ty = b.up(b.n)
    for k, c in enumerate([hexc("#e8607a"), hexc("#f2d16b"), hexc("#7fa9cf"), hexc("#b98ad6")]):
        rect(img, tx - 6 + k * 4, ty + 2 - (k % 2) * 2, 3, 6, c)
        px(img, tx - 6 + k * 4, ty + 2 - (k % 2) * 2, (255, 255, 255, 255))
    return img, b, (w, d), "crates"


def pot_tree():
    img = new(30, 44)
    cx = 15
    poly(img, [(cx - 7, 32), (cx + 7, 32), (cx + 5, 41), (cx - 5, 41)], hexc("#c06a44"), OUT)
    ellipse(img, cx, 32, 7, 2, hexc("#5e412d"))
    rect(img, cx - 1, 18, 2, 14, hexc("#6d4a37"))
    rng = random.Random(8)
    for _ in range(9):
        leaf_blob(img, cx + rng.randint(-6, 6), 14 + rng.randint(-6, 5), rng.uniform(4, 6), rng)
    for _ in range(5):
        disc(img, cx + rng.randint(-8, 8), 14 + rng.randint(-6, 6), 1, hexc("#f2a03d"))
    return img, (cx, 40), (1, 1), "pot_tree"


def pot_small(seed):
    rng = random.Random(seed)
    img = new(16, 20)
    cx = 8
    pc = rng.choice([hexc("#c06a44"), hexc("#d9d0c0"), hexc("#7fa9cf")])
    poly(img, [(cx - 4, 12), (cx + 4, 12), (cx + 3, 18), (cx - 3, 18)], pc, OUT)
    ellipse(img, cx, 12, 4, 1, hexc("#5e412d"))
    if seed % 2:
        leaf_blob(img, cx, 8, 4, rng)
        px(img, cx - 1, 6, hexc("#e8607a"))
        px(img, cx + 2, 8, hexc("#f2d16b"))
    else:
        for j in range(-3, 4):
            line(img, cx + j // 2, 12, cx + j, 3 + abs(j), LEAF[1 + (j % 2)])
    return img, (cx, 17), (1, 1), "pot_%d" % seed


def lantern():
    img = new(12, 34)
    rect(img, 5, 10, 2, 22, hexc("#2e2838"))
    rect(img, 3, 31, 6, 2, hexc("#2e2838"))
    rect(img, 3, 3, 6, 8, hexc("#2e2838"))
    rect(img, 4, 4, 4, 6, hexc("#f6dc9a"))
    rect(img, 2, 2, 8, 1, hexc("#2e2838"))
    return img, (6, 32), (1, 1), "lantern"


def ac_box():
    img, b = canvas(1, 1, 12, pad_top=2)
    b.draw(img, hexc("#e6e1cf"), hexc("#d2ccb8"), hexc("#b8b29e"))
    cx, cy = face_px(b.s, -0.5, 8, 6)
    ellipse(img, cx, cy, 4, 4, hexc("#7c776d"))
    px(img, cx, cy, hexc("#4a4640"))
    return img, b, (1, 1), "ac_unit"


def birdbath():
    img = new(24, 26)
    cx = 12
    rect(img, cx - 2, 10, 4, 12, hexc("#c9c2b4"))
    ellipse(img, cx, 22, 5, 2, hexc("#a9a294"))
    ellipse(img, cx, 9, 9, 4, hexc("#d9d2c4"))
    ellipse(img, cx, 8, 7, 2, hexc("#6fb6d0"))
    px(img, cx - 3, 8, hexc("#c9f0ff"))
    return img, (cx, 22), (1, 1), "birdbath"


def crops():
    """Small plants that sit on the soil tiles (no collision)."""
    out = {}
    img = new(10, 9)
    for j in range(-2, 3):
        line(img, 5, 8, 5 + j, 4 - (j % 2), LEAF[2 - (abs(j) % 2)])
    out["sprout"] = (img, (5, 8))
    img = new(12, 12)
    for j in range(-3, 4):
        line(img, 6, 9, 6 + j, 2 + abs(j), LEAF[1 + (j % 2)])
    rect(img, 5, 9, 3, 2, hexc("#e8803a"))
    out["carrot"] = (img, (6, 10))
    img = new(14, 11)
    leaf_blob(img, 7, 6, 4.5, random.Random(1), [hexc("#5d8f4a"), hexc("#8dbf6a"), hexc("#b6df8c"), hexc("#4a7a3a")])
    out["cabbage"] = (img, (7, 10))
    img = new(12, 26)
    rect(img, 6, 8, 1, 17, hexc("#4b8a3d"))
    px(img, 5, 15, LEAF[2])
    px(img, 7, 18, LEAF[2])
    for k in range(8):
        a = k * math.pi / 4
        px(img, int(6 + 3 * math.cos(a)), int(6 + 3 * math.sin(a)), hexc("#f2c94c"))
    disc(img, 6, 6, 1.5, hexc("#7a4b2a"))
    out["sunflower"] = (img, (6, 25))
    img = new(12, 10)
    rng = random.Random(3)
    for _ in range(6):
        x, y = rng.randint(2, 9), rng.randint(2, 6)
        line(img, x, y, x, 9, LEAF[1])
        px(img, x, y, rng.choice([hexc("#e8607a"), hexc("#b98ad6"), hexc("#ffffff"), hexc("#f2d16b")]))
    out["flowers"] = (img, (6, 9))
    return out


# ----------------------------------------------------------- roof + city ---

N_TILES = 40
ROOF_OFFSET = (-640, -40)   # where the big roof images sit in the scene
WALL_H = 420


def P(gx, gy):
    """Scene position of a grid corner (between tiles)."""
    return (16 + (gx - gy) * 16, (gx + gy) * 8)


def _img_pt(p):
    return (p[0] - ROOF_OFFSET[0], p[1] - ROOF_OFFSET[1])


def roof_back():
    """Low parapet wall along the two back edges (drawn behind everything)."""
    n = N_TILES
    img = new(1312, 720)
    a, b_, c = _img_pt(P(0, n)), _img_pt(P(0, 0)), _img_pt(P(n, 0))
    hgt = 12
    for (p, q, col) in [(a, b_, hexc("#9a6a58")), (b_, c, hexc("#b07c66"))]:
        poly(img, [p, q, (q[0], q[1] - hgt), (p[0], p[1] - hgt)], col)
        line(img, p[0], p[1] - hgt, q[0], q[1] - hgt, hexc("#d6c2b0"))
        line(img, p[0], p[1] - hgt + 1, q[0], q[1] - hgt + 1, hexc("#c4ab98"))
        steps = int(abs(q[0] - p[0]))
        for i in range(0, steps, 8):
            t = i / steps
            x = int(p[0] + (q[0] - p[0]) * t)
            y = int(p[1] + (q[1] - p[1]) * t)
            for v in range(2, hgt - 1, 4):
                px(img, x, y - v, shade(col, 0.8))
    return img


def roof_front(rng):
    """The two visible outside walls of the building, dropping down below the
    roof, plus the safety railing along the front edges."""
    n = N_TILES
    img = new(1312, 640 + 40 + WALL_H + 20)
    emis = new(img.width, img.height)
    wv, s, e = _img_pt(P(0, n)), _img_pt(P(n, n)), _img_pt(P(n, 0))
    left, right = hexc("#d9c7a8"), hexc("#b9a68c")
    poly(img, [wv, s, (s[0], s[1] + WALL_H), (wv[0], wv[1] + WALL_H)], left)
    poly(img, [s, e, (e[0], e[1] + WALL_H), (s[0], s[1] + WALL_H)], right)
    for (base, slope, length, col) in [(wv, 0.5, n * 16, left), (s, -0.5, n * 16, right)]:
        # cornice
        for u in range(length):
            for v in range(-6, 0):
                px(img, *face_px(base, slope, u, v), shade(col, 1.08) if v > -3 else shade(col, 0.8))
        # rows of windows going down the building
        for row, vv in enumerate(range(-22, -WALL_H, -34)):
            for u0 in range(14, length - 20, 26):
                lit = rng.random() < 0.4
                for u in range(u0, u0 + 12):
                    for v in range(vv - 16, vv):
                        edge = u in (u0, u0 + 11) or v in (vv - 16, vv - 1)
                        x, y = face_px(base, slope, u, v)
                        px(img, x, y, OUT if edge else (hexc("#7f9fb4") if (u - u0) + (v - vv) > -6 else hexc("#a9c6d6")))
                        if lit and not edge:
                            px(emis, x, y, rng.choice(LIT))
                for u in range(u0 - 1, u0 + 13):
                    px(img, *face_px(base, slope, u, vv), shade(col, 0.75))
                if rng.random() < 0.2:
                    for u in range(u0 + 13, u0 + 22):
                        for v in range(vv - 10, vv - 2):
                            px(img, *face_px(base, slope, u, v), hexc("#e6e1cf") if v > vv - 9 else OUT)
            # stains running down
        for _ in range(60):
            u = rng.randint(0, length - 1)
            v0 = rng.randint(-WALL_H, -10)
            for k in range(rng.randint(4, 16)):
                px(img, *face_px(base, slope, u, v0 - k), shade(col, 0.9))
    # railing on the front edges
    rail = hexc("#3f4a4f")
    for (p, q) in [(wv, s), (s, e)]:
        steps = int(abs(q[0] - p[0]))
        for i in range(steps + 1):
            t = i / steps
            x = int(round(p[0] + (q[0] - p[0]) * t))
            y = int(round(p[1] + (q[1] - p[1]) * t))
            px(img, x, y - 12, rail)
            px(img, x, y - 6, shade(rail, 1.3))
            if i % 8 == 0:
                rect(img, x, y - 12, 1, 12, rail)
    return img, emis


def iso_backdrop(time, rng):
    """Sky and a wide city skyline behind the rooftop (one per time of day)."""
    from city import far_skyline, mid_blocks
    from pix import sky, with_emission
    W, H = 420, 300
    img = sky(W, H, time, random.Random(1), horizon=200)
    far, far_e = far_skyline(W, H, random.Random(71), 170, hexc("#a9b4c4"))
    paste(img, with_emission(far, far_e, time, 0.75), 0, 0)
    mid, mid_e = mid_blocks(W, H, random.Random(72), 215, [hexc("#d8d2c6"), hexc("#cfc6d6"), hexc("#e6d4c2")])
    paste(img, with_emission(mid, mid_e, time, 0.45), 0, 0)
    near, near_e = mid_blocks(W, H, random.Random(73), 260, [hexc("#c9b8a8"), hexc("#b8a8b8"), hexc("#d6c0a6")])
    paste(img, with_emission(near, near_e, time, 0.25), 0, 30)
    return img
