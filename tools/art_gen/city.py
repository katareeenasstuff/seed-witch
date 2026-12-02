"""City backgrounds for the side-scrolling areas (drawn at 640 x 360).

Each scene is drawn ONCE in daytime colours, plus a separate "emission"
picture holding things that glow at night (lit windows, signs, lamps).
`pix.with_emission` then makes the morning / midday / evening / night
versions from those two pictures.

Positions of floors, doors, stairs and ledges here must match the
collision in the scenes (tools/make_scenes.py uses half these numbers x 2).
"""
import math
import random

import detail as D
from pix import (
    GRADE, LEAF, LIT, BAYER4, disc, dither_fill, ellipse, grade, hexc, leaf_blob, line, mix, new,
    noise_speckle, orect, paste, poly, px, rect, shade, sky, tile_paste, vine, with_emission,
)

INK = D.INK


# ------------------------------------------------------------ buildings ---

def water_tank(img, x, base_y, rng, w=44, h=40, body=hexc("#8a5a44")):
    """Rusty rooftop water tank on a little stand. (x, base_y) = bottom-left."""
    legs = 12
    steel = hexc("#3e3540")
    for lx in (x + 5, x + w // 2 - 1, x + w - 7):
        rect(img, lx, base_y - legs, 2, legs, steel)
    line(img, x + 5, base_y - legs, x + w // 2, base_y - 2, steel)
    line(img, x + w - 6, base_y - legs, x + w // 2, base_y - 2, steel)
    rect(img, x + 2, base_y - legs, w - 4, 2, steel)
    top = base_y - legs - h
    for i in range(w):
        f = 1.18 - (i / w) * 0.5
        rect(img, x + i, top, 1, h, shade(body, f))
    rect(img, x, top, 1, h, INK)
    rect(img, x + w - 1, top, 1, h, INK)
    for k in (8, h // 2, h - 8):
        for i in range(w):
            px(img, x + i, top + k, shade(body, 0.62))
            px(img, x + i, top + k + 1, shade(body, 1.05))
    ellipse(img, x + w / 2 - 0.5, top, w / 2 - 1, 4, shade(body, 0.95))
    ellipse(img, x + w / 2 - 0.5, top - 1, w / 2 - 3, 3, shade(body, 1.15))
    poly(img, [(x + w // 2 - 6, top - 3), (x + w // 2 + 6, top - 3), (x + w // 2, top - 10)], shade(body, 0.8))
    for _ in range(w * h // 18):  # rust spots and drips
        rx, ry = rng.randrange(x + 2, x + w - 2), rng.randrange(top + 2, top + h - 2)
        px(img, rx, ry, rng.choice([hexc("#6d4535"), hexc("#a36d4f"), hexc("#7b4a36")]))
    for _ in range(6):
        rx = rng.randrange(x + 3, x + w - 3)
        for k in range(rng.randint(4, 14)):
            px(img, rx, top + 9 + k, hexc("#6a3f30"))
    # ladder on the side
    for k in range(top + 4, base_y - legs, 5):
        rect(img, x + w + 1, k, 6, 1, steel)
    rect(img, x + w + 1, top + 2, 1, h + 2, steel)
    rect(img, x + w + 6, top + 2, 1, h + 2, steel)


def roof_stuff(img, emis, x, top, w, rng):
    r = rng.random()
    if r < 0.35:
        water_tank(img, x + rng.randint(8, max(9, w - 60)), top, rng)
    elif r < 0.6:
        D.balcony(img, x + 4, top, w - 8, rng, rail=shade(hexc("#3f5d4a"), 1.0))
    elif r < 0.8:
        ax = x + rng.randint(10, max(11, w - 20))
        rect(img, ax, top - 34, 2, 34, hexc("#4a4250"))
        for k in range(4):
            line(img, ax - 10 + k * 2, top - 30 + k * 7, ax + 11 - k * 2, top - 30 + k * 7, hexc("#4a4250"))
        # satellite dish
        dx = x + rng.randint(8, max(9, w - 24))
        ellipse(img, dx + 6, top - 10, 7, 6, hexc("#d8d2c4"))
        ellipse(img, dx + 7, top - 10, 5, 4, hexc("#bdb6a8"))
        rect(img, dx + 6, top - 5, 2, 5, hexc("#6b6460"))
    else:
        # little rooftop hut with a door
        hx = x + rng.randint(6, max(7, w - 46))
        rect(img, hx, top - 26, 36, 26, hexc("#b8ab98"))
        rect(img, hx - 2, top - 28, 40, 3, hexc("#8a7f72"))
        D.door(img, emis, hx + 10, top - 22, 14, 22, rng, plate=False, lamp=False)


def facade(img, emis, x, top, w, bottom, rng, body, trim=None, floor_h=56, win=(22, 30),
           ground="door", balcony=False, ac=True, vines=0, roof=True, lit=0.45,
           shop_colour=None, awning=None, grime=1.0, sign=True):
    """One detailed building front. (x, top) is the top-left of the wall;
    the ground floor ends at `bottom`."""
    trim = trim or shade(body, 1.18)
    D.plaster(img, x, top, w, bottom - top, body, rng, grime)
    rect(img, x, top, 2, bottom - top, shade(body, 0.72))
    rect(img, x + w - 3, top, 3, bottom - top, shade(body, 0.8))
    D.cornice(img, x, top, w, shade(body, 0.95))
    if roof:
        roof_stuff(img, emis, x, top, w, rng)
    ground_h = 68
    floors_bottom = bottom - ground_h
    cols = max(1, (w - 16) // (win[0] + 20))
    gap = (w - cols * win[0]) / (cols + 1)
    fy = top + 18
    pipe_x = x + (6 if rng.random() < 0.5 else w - 12)
    while fy + win[1] + 10 <= floors_bottom:
        # string course between floors
        rect(img, x + 2, fy + win[1] + 14, w - 5, 2, shade(body, 0.9))
        rect(img, x + 2, fy + win[1] + 14, w - 5, 1, shade(body, 1.06))
        for c in range(cols):
            wx = int(x + gap + c * (win[0] + gap))
            D.window(img, emis, wx, fy, win[0], win[1], rng, trim=trim, lit=lit)
            if ac and rng.random() < 0.28 and wx + win[0] + 30 < x + w:
                D.ac_unit(img, wx + win[0] + 5, fy + win[1] - 16, rng)
        if balcony:
            D.balcony(img, x + 4, fy + win[1] + 6, w - 8, rng)
        fy += floor_h
    if rng.random() < 0.6:
        D.drain_pipe(img, pipe_x, top + 8, bottom)
    # ground floor
    rect(img, x, floors_bottom, w, 4, shade(body, 0.86))
    rect(img, x, floors_bottom, w, 1, shade(body, 1.08))
    rect(img, x, floors_bottom + 4, w, 1, shade(body, 0.7))
    gy = floors_bottom + 4
    if ground == "shop":
        sc = shop_colour or hexc("#6f8f6a")
        rect(img, x + 4, gy, w - 8, ground_h - 4, sc)
        if sign:
            D.sign_board(img, emis, x + w // 2 - 30, gy + 2, 60, 14, rng)
        D.shop_window(img, emis, x + 10, gy + 20, w - 44, ground_h - 26, rng, frame=shade(sc, 0.75))
        D.door(img, emis, x + w - 30, gy + 22, 18, ground_h - 26, rng, colour=shade(sc, 0.8), plate=False, lamp=False)
        if awning:
            D.awning(img, x + 4, gy + 16, w - 8, awning)
    elif ground == "shutter":
        sw = min(w - 30, 110)
        D.shutter(img, x + (w - sw) // 2, gy + 10, sw, ground_h - 10, rng)
    elif ground == "door":
        D.door(img, emis, x + w // 2 - 12, gy + 14, 24, ground_h - 14, rng)
        D.pot_plant(img, x + w // 2 - 22, bottom, rng)
        D.pot_plant(img, x + w // 2 + 22, bottom, rng)
    if vines:
        for _ in range(vines):
            vine(img, rng.randrange(x + 2, x + w - 2), top + 4, rng.randint(20, 80), rng)
        for _ in range(vines // 2):
            leaf_blob(img, rng.randrange(x, x + w), top + rng.randint(-2, 8), rng.uniform(4, 8), rng)


# ----------------------------------------------------- background layers ---

def far_skyline(w, h, rng, horizon, colour=hexc("#9aa7b8"), density=1.0, emis_chance=0.25):
    """Distant towers with tiny windows, roof gear and the odd sign.
    Seamless left-right so it can repeat."""
    base, emis = new(w, h), new(w, h)
    x = 0
    while x < w:
        bw = rng.randint(26, 66)
        bh = rng.randint(int(horizon * 0.25), int(horizon * 0.8))
        c = shade(colour, rng.uniform(0.9, 1.07))
        b = new(bw, bh + 20)
        e = new(bw, bh + 20)
        rect(b, 0, 20, bw, bh, c)
        rect(b, bw - 4, 20, 4, bh, shade(c, 0.9))
        rect(b, 0, 20, bw, 2, shade(c, 1.06))
        kind = rng.random()
        if kind < 0.25:
            rect(b, bw // 2 - 6, 8, 12, 12, c)
            rect(b, bw // 2 - 1, 0, 2, 8, shade(c, 0.85))
        elif kind < 0.45:
            ellipse(b, bw // 3, 14, 6, 6, shade(c, 0.95))
            rect(b, bw // 3 - 5, 14, 10, 6, shade(c, 0.95))
        elif kind < 0.55:
            rect(b, 3, 8, bw - 6, 10, shade(c, 0.85))          # rooftop billboard frame (blank)
            rect(e, 4, 9, bw - 8, 8, (255, 200, 160, 90))
        step = rng.choice([5, 6, 7])
        for wy in range(26, bh + 14, step + 2):
            for wx in range(3, bw - 5, step):
                if rng.random() < 0.8:
                    rect(b, wx, wy, 3, 3, shade(c, 0.82))
                    px(b, wx, wy + 3, shade(c, 1.05))
                    if rng.random() < emis_chance:
                        rect(e, wx, wy, 3, 3, rng.choice(LIT))
        tile_paste(base, b, x, horizon - bh - 20)
        tile_paste(emis, e, x, horizon - bh - 20)
        x += int(bw * rng.uniform(0.55, 1.05) / density)
    rect(base, 0, horizon, w, h - horizon, shade(colour, 0.95))
    return base, emis


def mid_blocks(w, h, rng, ground, palette, tanks=True):
    """Middle-distance apartment blocks: window grids, balconies, tanks, plants."""
    base, emis = new(w, h), new(w, h)
    x = 0
    while x < w:
        bw = rng.randint(80, 140)
        top = rng.randint(int(ground * 0.15), int(ground * 0.55))
        c = rng.choice(palette)
        b, e = new(bw, ground + 60), new(bw, ground + 60)
        D.plaster(b, 0, 60, bw, ground, c, rng, grime=0.5)
        rect(b, 0, 60, bw, 3, shade(c, 1.1))
        rect(b, 0, 63, bw, 2, shade(c, 0.8))
        rect(b, bw - 5, 60, 5, ground, shade(c, 0.88))
        for wy in range(72, ground + 60 - top - 8, 20):
            for wx in range(8, bw - 12, 14):
                rect(b, wx - 1, wy - 1, 10, 12, shade(c, 1.08))
                rect(b, wx, wy, 8, 10, shade(hexc("#6f8fa8"), 0.95))
                rect(b, wx, wy, 8, 2, shade(hexc("#6f8fa8"), 0.75))
                rect(b, wx + 3, wy, 2, 10, shade(c, 1.08))
                rect(b, wx - 1, wy + 10, 10, 2, shade(c, 0.85))
                if rng.random() < 0.3:
                    rect(e, wx, wy, 8, 10, rng.choice(LIT))
                elif rng.random() < 0.2:
                    rect(b, wx, wy + 1, 3, 9, rng.choice([hexc("#d9a6a0"), hexc("#e8d6a8"), hexc("#a8c4b0")]))
            if rng.random() < 0.35:
                rect(b, 4, wy + 12, bw - 8, 2, shade(c, 0.7))
                for k in range(4, bw - 4, 3):
                    rect(b, k, wy + 6, 1, 6, shade(c, 0.6))
                rect(b, 4, wy + 6, bw - 8, 1, shade(c, 0.6))
            if rng.random() < 0.15:
                D.ac_unit(b, rng.randint(4, bw - 30), wy + 2, rng, w=18, h=13)
        if tanks and rng.random() < 0.5:
            water_tank(b, rng.randint(4, max(5, bw - 44)), 60, rng, w=30, h=26, body=shade(hexc("#8a5a44"), 1.1))
        elif rng.random() < 0.6:
            for k in range(rng.randint(2, 6)):
                D.pot_plant(b, 10 + k * 13, 60, rng)
        tile_paste(base, b, x, top - 60)
        tile_paste(emis, e, x, top - 60)
        x += bw + rng.randint(-10, 6)
    return base, emis


def power_lines(img, w, y, rng, colour=hexc("#5d5470")):
    for k in range(0, w, 160):
        p = k + 40
        rect(img, p, y, 3, 120, colour)
        for t in range(3):
            rect(img, p - 16 + t * 2, y + 8 + t * 12, 35 - t * 4, 2, colour)
    for t in range(3):
        for xx in range(w):
            sag = int(12 * ((xx % 160) - 80) ** 2 / 6400)
            px(img, xx, y + 9 + t * 12 + 12 - sag, colour)


# ----------------------------------------------------------- the scenes ---
# Each returns a dict: layer name -> (base, emis, depth)

H = 360


def scene_street(rng):
    W, G = 1280, 300
    layers = {}
    layers["far"] = (*far_skyline(640, H, random.Random(11), 240, hexc("#b5bfc6")), 0.85)
    layers["mid"] = (*mid_blocks(960, H, random.Random(12), 280, [hexc("#d5d6cb"), hexc("#c9ccc3"), hexc("#dcd3c1")]), 0.5)
    base, emis = new(W, H), new(W, H)
    specs = [
        (0, 184, 116, hexc("#d8c25a"), "shop", dict(vines=14, shop_colour=hexc("#6c8f72"))),
        (184, 216, 52, hexc("#e6dcc4"), "door", dict(balcony=True)),          # kat's apartment block
        (400, 264, 156, hexc("#b9cfc0"), "shutter", dict(vines=8)),
        (664, 208, 96, hexc("#e2b8b0"), "shop", dict(awning=(hexc("#c75b5b"), hexc("#f1e6d6")), shop_colour=hexc("#8a6a7a"))),
        (872, 224, 140, hexc("#aebccc"), "door", dict(ac=True)),
        (1096, 184, 72, hexc("#d9d4c2"), "shutter", dict(vines=6)),
    ]
    for (x, w, top, body, gtype, extra) in specs:
        facade(base, emis, x, top, w, G, rng, body, ground=gtype, **extra)
    for (x0, x1, y0) in [(0, 400, 140), (360, 880, 180), (840, 1280, 152)]:
        D.wires(base, x0, x1, y0, 28)
        D.wires(base, x0, x1, y0 + 6, 24)
    # the boss-arena door: a heavy dark door with a purple glow under it
    ax = 584
    rect(base, ax - 4, G - 64, 44, 64, hexc("#1d1424"))
    orect(base, ax, G - 60, 36, 60, hexc("#2a1f33"), hexc("#140d1a"))
    for k in range(5):
        rect(base, ax + 3, G - 55 + k * 11, 30, 2, hexc("#3b2e47"))
    for k in range(4):
        disc(base, ax + 5 + k * 9, G - 58, 1, hexc("#55466a"))
    rect(base, ax + 2, G - 3, 32, 2, hexc("#6b3f99"))
    rect(emis, ax + 2, G - 3, 32, 2, hexc("#c07cff"))
    for _ in range(10):
        D.poster(base, rng.choice([rng.randint(408, 440), rng.randint(626, 640)]), rng.randint(G - 62, G - 36), rng)
    D.vending_machine(base, emis, 1120, G, rng)
    D.trash_bags(base, 892, G, rng)
    orect(base, 920, G - 32, 60, 32, hexc("#4f6b4f"), INK)    # dumpster
    rect(base, 918, G - 36, 64, 5, hexc("#3e563f"))
    rect(base, 922, G - 30, 56, 1, hexc("#6a8a6a"))
    D.cat(base, 720, G)
    for k in range(3):
        D.crate_of(base, 690 + k * 24, G, rng)
    D.street_lamp(base, emis, 830, G, 150)
    D.street_lamp(base, emis, 230 - 60, G, 150)
    # alley opening on the far right
    rect(base, 1252, 80, 28, G - 80, hexc("#3e3a44"))
    rect(base, 1252, 80, 2, G - 80, hexc("#2c2932"))
    D.sidewalk(base, 0, W, G, rng)
    # manhole cover on the pavement
    ellipse(base, 1040 - 0, G + 9, 18, 4, hexc("#5b5650"))
    ellipse(base, 1040, G + 9, 14, 3, hexc("#6b6660"))
    for k in range(-12, 13, 4):
        px(base, 1040 + k, G + 9, hexc("#46423d"))
    layers["near"] = (base, emis, 0.0)
    return layers


def scene_overgrown(rng):
    W, G = 960, 300
    layers = {}
    layers["far"] = (*far_skyline(640, H, random.Random(21), 220, hexc("#c3b2bd")), 0.85)
    layers["mid"] = (*mid_blocks(960, H, random.Random(22), 280, [hexc("#d39a9a"), hexc("#b8c6a8"), hexc("#e0c9a6")]), 0.5)
    base, emis = new(W, H), new(W, H)
    specs = [
        (0, 140, 60, hexc("#6f8b6a"), "door"),
        (140, 240, 112, hexc("#d98e8e"), "shop"),
        (380, 200, 68, hexc("#7fb0a6"), "door"),
        (580, 220, 128, hexc("#e6c58d"), "shop"),
        (800, 160, 88, hexc("#b9849a"), "shutter"),
    ]
    for (x, w, top, body, gtype) in specs:
        facade(base, emis, x, top, w, G, rng, body, ground=gtype, vines=30, balcony=rng.random() < 0.6,
               shop_colour=hexc("#6a7f8a"), awning=(hexc("#3f7d61"), hexc("#efe3c8")))
        for _ in range(w // 4):
            leaf_blob(base, rng.randint(x - 4, x + w + 4), top + rng.randint(-10, 10), rng.uniform(5, 11), rng)
        for _ in range(12):
            leaf_blob(base, rng.choice([x + 4, x + w - 4]), rng.randint(top, G - 70), rng.uniform(4, 9), rng)
        for _ in range(8):
            vine(base, rng.randrange(x + 2, x + w - 2), top + 4, rng.randint(60, 150), rng)
    # the wooden balcony you can stand on (x 396-564, y 224)
    wood = hexc("#8a5f45")
    rect(base, 396, 224, 168, 8, wood)
    rect(base, 396, 224, 168, 2, shade(wood, 1.25))
    rect(base, 396, 232, 168, 2, shade(wood, 0.55))
    for k in range(400, 560, 24):
        rect(base, k, 234, 3, 10, shade(wood, 0.7))
    D.balcony(base, 396, 224, 168, random.Random(3), rail=hexc("#3f5d4a"))
    for k in range(7):
        D.pot_plant(base, 408 + k * 24, 224, rng)
    for k in range(0, 168, 7):
        vine(base, 398 + k, 234, rng.randint(10, 44), rng)
    # a big curtain of leaves blocking the left end
    leafy = [hexc("#2f5a33"), hexc("#3f7a3a"), hexc("#5c9a41"), hexc("#86bd4f")]
    for _ in range(320):
        leaf_blob(base, rng.randint(-8, 34), rng.randint(0, G), rng.uniform(5, 13), rng, leafy)
    # hanging laundry line between buildings
    D.wires(base, 140, 380, 96, 30, hexc("#5a4e58"))
    for k, c in enumerate([hexc("#e8d6a8"), hexc("#c75b5b"), hexc("#7fa9cf"), hexc("#f1e6d6"), hexc("#9fd1a2")]):
        xx = 168 + k * 42
        t = (xx - 140) / 240
        yy = int(96 + 30 * 4 * t * (1 - t))
        rect(base, xx, yy, 18, 22, c)
        rect(base, xx, yy, 18, 2, shade(c, 0.8))
        rect(base, xx + 16, yy, 2, 22, shade(c, 0.85))
    # a street tree in front of the teal building
    rect(base, 696, 190, 8, 110, hexc("#5b4330"))
    rect(base, 696, 190, 2, 110, hexc("#7a5a40"))
    for _ in range(60):
        leaf_blob(base, 700 + rng.randint(-42, 42), 180 + rng.randint(-30, 24), rng.uniform(8, 15), rng)
    D.sidewalk(base, 0, W, G, rng)
    for _ in range(30):
        leaf_blob(base, rng.randrange(W), G - 3, rng.uniform(3, 8), rng)
    D.cat(base, 300, G, hexc("#d9853a"), hexc("#3f7a3a"))
    layers["near"] = (base, emis, 0.0)
    return layers


def stair_flight(img, x0, y0, x1, y1, metal=hexc("#2b2629")):
    """Diagonal fire-escape stairs from (x0, y0) to (x1, y1), with railing."""
    dirn = 1 if x1 > x0 else -1
    n = abs(x1 - x0)
    for i in range(n):
        t = i / n
        x = x0 + i * dirn
        y = int(y0 + (y1 - y0) * t)
        rect(img, x, y, 1, 5, metal)            # stringer
        px(img, x, y + 5, shade(metal, 1.8))
        rect(img, x, y - 32, 1, 2, metal)       # handrail
        if i % 8 == 0:
            rect(img, x, y - 30, 1, 30, metal)  # balusters
    steps = n // 10
    for s_ in range(steps):
        t = s_ / steps
        x = x0 + int(s_ * 10 * dirn)
        y = int(y0 + (y1 - y0) * t)
        rect(img, min(x, x + 9 * dirn), y - 2, 9, 2, hexc("#8c8a86"))
        rect(img, min(x, x + 9 * dirn), y - 2, 9, 1, hexc("#b0aea8"))


def scene_alley(rng):
    W, HH, G = 640, 1080, 1040
    layers = {}
    layers["far"] = (*far_skyline(640, 360, random.Random(31), 280, hexc("#a8a4b6")), 0.85)
    base, emis = new(W, HH), new(W, HH)
    wall = hexc("#5a5658")
    D.plaster(base, 140, 80, W - 140, G - 80, wall, rng, grime=1.3)
    for k in range(80, G, 120):                 # concrete panel joints
        rect(base, 140, k, W - 140, 2, shade(wall, 0.82))
        rect(base, 140, k + 2, W - 140, 1, shade(wall, 1.08))
    for k in range(200, W, 160):
        rect(base, k, 80, 2, G - 80, shade(wall, 0.85))
    rect(base, 140, 72, W - 140, 8, shade(wall, 1.1))
    # the pale building on the left, with a column of AC units
    D.plaster(base, 0, 40, 140, G - 40, hexc("#c8c1ad"), rng)
    rect(base, 132, 40, 8, G - 40, hexc("#9d968a"))
    for k in range(60, G - 40, 68):
        D.ac_unit(base, 10, k, rng, 44, 30)
        D.window(base, emis, 78, k + 2, 28, 38, rng, trim=hexc("#e9e2d0"), lit=0.5)
    # long horizontal pipes
    for (py, c) in [(300, hexc("#b4573f")), (312, hexc("#d9893a")), (744, hexc("#d9893a")), (756, hexc("#7b6e66"))]:
        rect(base, 140, py, W - 140, 6, c)
        rect(base, 140, py, W - 140, 2, shade(c, 1.25))
        rect(base, 140, py + 6, W - 140, 2, shade(c, 0.55))
        for k in range(160, W, 80):
            rect(base, k, py - 2, 4, 10, shade(c, 0.7))
    D.drain_pipe(base, 596, 80, G)
    for (ax, ay) in [(500, 140), (500, 184), (180, 500), (480, 600), (200, 940), (500, 940), (420, 860)]:
        D.ac_unit(base, ax, ay, rng, 44, 30)
    # an electrical box with cables
    orect(base, 540, 640, 30, 40, hexc("#9aa39a"), INK)
    for k in range(3):
        line(base, 548 + k * 6, 680, 548 + k * 6 - 20, 744, INK)
    # a painted mural: a big sunflower on a mint square
    orect(base, 240, 460, 140, 120, hexc("#9fd1c2"), hexc("#3a3a3a"))
    dither_fill(base, 242, 540, 136, 38, hexc("#9fd1c2"), hexc("#8ac2b2"), 0.5)
    for k in range(12):
        a = k * math.pi / 6
        ellipse(base, 310 + int(24 * math.cos(a)), 516 + int(24 * math.sin(a)), 9, 9, hexc("#f2c94c"))
        ellipse(base, 310 + int(26 * math.cos(a)), 516 + int(26 * math.sin(a)), 4, 4, hexc("#f7dc7c"))
    disc(base, 310, 516, 17, hexc("#7a4b2a"))
    noise_speckle(base, 293, 499, 34, 34, [hexc("#5e3a22"), hexc("#94603a")], 0.35, rng)
    rect(base, 308, 536, 4, 44, hexc("#4b8a3d"))
    ellipse(base, 296, 556, 10, 4, hexc("#5c9a41"))
    ellipse(base, 324, 566, 10, 4, hexc("#5c9a41"))
    # doors on each landing, with plants
    for (dx, dy) in [(440, 860), (160, 640), (440, 420), (160, 200)]:
        D.door(base, emis, dx, dy - 56, 32, 56, rng, colour=hexc("#3d3a3c"), plate=False)
        for k in range(3):
            D.pot_plant(base, dx + 46 + k * 15, dy, rng)
    # stairs (these line up with the collision in alley.tscn)
    stair_flight(base, 120, 1040, 380, 860)
    stair_flight(base, 592, 844, 332, 640)
    stair_flight(base, 48, 624, 308, 420)
    stair_flight(base, 592, 404, 332, 200)
    metal = hexc("#2b2629")
    for (lx0, lx1, ly) in [(380, 600, 860), (40, 320, 640), (320, 600, 420), (0, 320, 200)]:
        rect(base, lx0, ly, lx1 - lx0, 5, metal)
        for k in range(lx0, lx1, 3):
            px(base, k, ly + 2, hexc("#5b5552"))
        rect(base, lx0, ly - 32, lx1 - lx0, 2, metal)
        for k in range(lx0, lx1, 8):
            rect(base, k, ly - 30, 1, 30, metal)
        rect(base, lx0, ly - 16, lx1 - lx0, 1, metal)
        rect(base, lx0, ly + 5, 2, 16, metal)
        rect(base, lx1 - 2, ly + 5, 2, 16, metal)
        line(base, lx0, ly + 20, lx0 + 20, ly + 5, metal)
    # roof parapet at the top
    rect(base, 0, 200, 140, 10, hexc("#9d968a"))
    # ground: concrete, crates and bins
    rect(base, 0, G, W, HH - G, hexc("#6d6966"))
    rect(base, 0, G, W, 2, hexc("#8a8582"))
    noise_speckle(base, 0, G + 2, W, HH - G - 2, [hexc("#5d5956"), hexc("#7b7673")], 0.12, rng)
    for k in range(2):
        D.crate_of(base, 460 + k * 24, G, rng, hexc("#c9a36b"))
    orect(base, 240, G - 36, 28, 36, hexc("#3f5f6e"), INK)
    rect(base, 238, G - 40, 32, 5, hexc("#2f4f5e"))
    D.trash_bags(base, 290, G, rng)
    D.cat(base, 520, G)
    layers["near"] = (base, emis, 0.0)
    return layers


def scene_rooftops(rng):
    W = 1280
    layers = {}
    far, far_e = far_skyline(640, H, random.Random(41), 300, hexc("#cdb7cf"), density=0.7)
    power_lines(far, 640, 190, random.Random(42), hexc("#b6a2c3"))
    layers["far"] = (far, far_e, 0.8)
    layers["mid"] = (*mid_blocks(960, H, random.Random(43), 330, [hexc("#e6dfd2"), hexc("#d7cfe0"), hexc("#efd9c4")]), 0.45)
    base, emis = new(W, H), new(W, H)
    # (x, w, roof_y, colour) -- must match the platforms in rooftops.tscn
    roofs = [(0, 300, 260, hexc("#c9bfdc")), (300, 300, 224, hexc("#efe6d6")),
             (600, 240, 272, hexc("#b9c8d8")), (840, 440, 236, hexc("#e8d2c0"))]
    for (x, w, ry, c) in roofs:
        facade(base, emis, x, ry, w, H + 120, rng, c, roof=False, balcony=True, lit=0.4, floor_h=50)
        rect(base, x, ry - 8, w, 8, shade(c, 0.85))     # parapet
        rect(base, x, ry - 8, w, 2, shade(c, 1.12))
        rect(base, x, ry, w, 2, shade(c, 0.6))
    water_tank(base, 400, 224, rng, w=60, h=56)
    D.balcony(base, 392, 144, 76, random.Random(1), rail=hexc("#4a3a36"))
    for k in range(14):
        D.pot_plant(base, 30 + k * 18, 252, rng)
    for k in range(10):
        D.pot_plant(base, 616 + k * 22, 264, rng)
    # tiled-roof shelter dripping with vines on the last roof
    rect(base, 940, 168, 180, 68, hexc("#8a7f72"))
    for k in range(946, 1112, 24):
        D.window(base, None, k, 184, 18, 36, rng, trim=hexc("#cfc6b6"), style="plain")
    for i in range(192):
        c = hexc("#9a5a44") if (i // 6) % 2 else hexc("#83493a")
        rect(base, 932 + i, 152 + (i % 6 == 0), 1, 16, c)
        px(base, 932 + i, 152, shade(c, 1.3))
    rect(base, 930, 168, 196, 2, hexc("#5e3a2e"))
    for k in range(0, 192, 5):
        vine(base, 934 + k, 168, rng.randint(10, 60), rng)
    for _ in range(26):
        leaf_blob(base, rng.randint(932, 1120), rng.randint(144, 168), rng.uniform(5, 10), rng)
    D.ac_unit(base, 1180, 204, rng, 32, 24)
    D.ac_unit(base, 1214, 210, rng, 26, 19)
    rect(base, 660, 192, 2, 80, hexc("#4a4250"))
    for k in range(4):
        line(base, 648 + k * 2, 200 + k * 9, 675 - k * 2, 200 + k * 9, hexc("#4a4250"))
    # clothes line + bench on roof 1
    D.wires(base, 120, 260, 214, 10, hexc("#5a4e58"))
    for k, c in enumerate([hexc("#f1e6d6"), hexc("#7fa9cf"), hexc("#e8b4c8")]):
        rect(base, 140 + k * 36, 216, 16, 20, c)
    rect(base, 40, 238, 50, 4, hexc("#9a6540"))
    rect(base, 44, 242, 3, 18, hexc("#6d4a37"))
    rect(base, 84, 242, 3, 18, hexc("#6d4a37"))
    layers["near"] = (base, emis, 0.0)
    return layers


def chain_fence(img, x, y, w, h, c=hexc("#2f2a33")):
    rect(img, x, y, w, 3, c)
    for k in range(x, x + w, 80):
        rect(img, k, y - 4, 4, h + 4, c)
        rect(img, k + 1, y - 4, 1, h + 4, shade(c, 1.6))
    for j in range(h):
        for i in range(w):
            if (i + j) % 8 == 0 or (i - j) % 8 == 0:
                px(img, x + i, y + j, c)
    # barbed wire on top
    for i in range(0, w, 6):
        px(img, x + i, y - 3, c)
        px(img, x + i + 1, y - 4, c)
        px(img, x + i + 3, y - 2, c)


def scene_factory(rng):
    W, G = 960, 300
    layers = {}
    far, far_e = new(640, H), new(640, H)
    fc = hexc("#8a7480")
    for (x, w, h) in [(20, 60, 140), (120, 48, 180), (220, 120, 100), (380, 80, 160), (500, 100, 120)]:
        rect(far, x, 260 - h, w, h + 100, fc)
        rect(far, x + w - 6, 260 - h, 6, h + 100, shade(fc, 0.92))
        for k in range(x + 6, x + w - 6, 10):
            for j in range(260 - h + 12, 250, 14):
                rect(far, k, j, 4, 2, shade(fc, 0.88))
                if rng.random() < 0.3:
                    rect(far_e, k, j, 4, 2, hexc("#ffb37a"))
    for x in (136, 150, 400):
        rect(far, x, 40, 12, 220, shade(fc, 0.95))
        for j in range(60, 220, 30):
            rect(far, x - 2, j, 16, 3, shade(fc, 0.85))
        rect(far_e, x + 4, 44, 4, 2, hexc("#ff7a6a"))
    for cx in (260, 300, 340):
        disc(far, cx, 160, 20, fc)
        rect(far, cx - 20, 160, 40, 100, fc)
    rect(far, 0, 256, 640, 104, shade(fc, 0.95))
    layers["far"] = (far, far_e, 0.7)
    mid, mid_e = new(960, H), new(960, H)
    mc = hexc("#5e4a58")
    for (x, w, h) in [(0, 140, 120), (160, 180, 80), (380, 120, 150), (540, 220, 90), (800, 160, 130)]:
        rect(mid, x, 280 - h, w, h + 80, mc)
        rect(mid, x, 280 - h, w, 3, shade(mc, 1.15))
        for k in range(x + 8, x + w - 8, 18):
            rect(mid, k, 280 - h + 12, 8, 6, shade(mc, 0.78))
            if rng.random() < 0.5:
                rect(mid_e, k, 280 - h + 12, 8, 6, hexc("#ffcf8a"))
        poly(mid, [(x, 280 - h), (x + w // 2, 280 - h - 16), (x + w, 280 - h)], shade(mc, 0.9))
    for x in (200, 250, 600):
        rect(mid, x, 60, 18, 160, shade(mc, 0.9))
        rect(mid, x - 4, 100, 26, 4, shade(mc, 0.8))
        rect(mid, x - 4, 150, 26, 4, shade(mc, 0.8))
    # catwalk with railing
    rect(mid, 320, 196, 240, 4, shade(mc, 0.7))
    for k in range(320, 560, 8):
        rect(mid, k, 180, 1, 16, shade(mc, 0.75))
    rect(mid, 320, 180, 240, 2, shade(mc, 0.75))
    for cx in (660, 700):
        disc(mid, cx, 192, 24, mc)
        rect(mid, cx - 24, 192, 48, 90, mc)
    layers["mid"] = (mid, mid_e, 0.35)
    base, emis = new(W, H), new(W, H)
    # brick wall segments behind the fence
    for x in range(0, W, 240):
        D.bricks(base, x + 20, 184, 200, 116, hexc("#7a4f52"), rng)
        rect(base, x + 18, 180, 204, 5, hexc("#5a4048"))
    chain_fence(base, 0, 200, W, 100)
    orect(base, 600, 236, 48, 24, hexc("#7a3d3d"), hexc("#2f2a33"))
    rect(base, 606, 242, 36, 2, hexc("#c99a8a"))
    rect(base, 606, 248, 24, 2, hexc("#c99a8a"))
    poly(base, [(610, 254), (616, 244), (622, 254)], hexc("#e9c46a"))
    # street lamp: the light cone itself is a glow sprite in the scene
    D.street_lamp(base, emis, 236, G, 220)
    # a gate in the fence
    rect(base, 760, 196, 4, 104, hexc("#2f2a33"))
    rect(base, 840, 196, 4, 104, hexc("#2f2a33"))
    rect(base, 790, 244, 24, 8, hexc("#6b6460"))
    # asphalt
    rect(base, 0, G, W, H - G, hexc("#3e3840"))
    rect(base, 0, G, W, 2, hexc("#57505a"))
    noise_speckle(base, 0, G + 2, W, H - G - 2, [hexc("#352f37"), hexc("#4a434c")], 0.14, rng)
    for k in range(40, W, 140):
        rect(base, k, G + 30, 60, 3, hexc("#8a8072"))
    for _ in range(26):
        wx = rng.randrange(W)
        for k in range(5):
            line(base, wx + k, G, wx + k + rng.randint(-1, 1), G - rng.randint(3, 8), LEAF[k % 3])
    D.trash_bags(base, 120, G, rng)
    layers["near"] = (base, emis, 0.0)
    return layers


def room_tint(c, m):
    return tuple(min(255, int(c[i] * m[i])) for i in range(3)) + (255,)


def apartment_room(time, rng):
    """Cosy side-view room. The window shows the sky for this time of day."""
    W, G = 640, 300
    img = new(W, H)
    wall, wall2 = hexc("#e8d9c5"), hexc("#dccab3")
    rect(img, 0, 0, W, G, wall)
    for k in range(0, W, 24):                      # striped wallpaper with little dots
        rect(img, k, 0, 12, G, wall2)
        for j in range(8, G, 16):
            px(img, k + 18, j, hexc("#c9b49a"))
            px(img, k + 6, j + 8, hexc("#ead9c0"))
    rect(img, 0, G - 28, W, 28, hexc("#c9a98a"))   # wainscot
    rect(img, 0, G - 28, W, 2, hexc("#f2e6d4"))
    for k in range(0, W, 32):
        orect(img, k + 4, G - 22, 24, 18, hexc("#c09f80"), hexc("#a8886a"))
    rect(img, 0, 0, W, 16, hexc("#b9a28c"))         # ceiling beam
    rect(img, 0, 16, W, 2, hexc("#8a7262"))
    wx, wy, ww, wh = 236, 80, 152, 128
    orect(img, wx - 6, wy - 6, ww + 12, wh + 12, hexc("#f4efe6"), hexc("#8a7262"))
    rect(img, wx - 12, wy + wh + 6, ww + 24, 8, hexc("#c9a98a"))  # sill
    rect(img, wx - 12, wy + wh + 6, ww + 24, 2, hexc("#e0c4a4"))
    # curtains
    for side in (wx - 26, wx + ww + 8):
        for j in range(wh + 36):
            bulge = int(3 * math.sin(j / (wh + 36) * math.pi))
            rect(img, side - bulge, wy - 16 + j, 18 + bulge, 1, hexc("#c86f6f"))
            for k in range(0, 18, 5):
                px(img, side + k, wy - 16 + j, hexc("#a85a5a"))
    rect(img, wx - 34, wy - 20, ww + 68, 4, hexc("#6d4a37"))   # curtain rod
    # framed pictures + a clock
    orect(img, 470, 70, 40, 30, hexc("#9fd1c2"), hexc("#6d4a37"))
    disc(img, 490, 84, 6, hexc("#f2c94c"))
    orect(img, 520, 60, 26, 36, hexc("#e8b4c8"), hexc("#6d4a37"))
    leaf_blob(img, 533, 78, 6, rng)
    disc(img, 120, 60, 12, hexc("#6d4a37"))
    disc(img, 120, 60, 10, hexc("#f4efe6"))
    line(img, 120, 60, 120, 53, INK)
    line(img, 120, 60, 125, 62, INK)
    # bed (right)
    orect(img, 444, G - 44, 148, 44, hexc("#8a5f45"), hexc("#4f3528"))
    rect(img, 448, G - 56, 140, 16, hexc("#7fa9cf"))
    for k in range(448, 588, 10):
        rect(img, k, G - 56, 5, 16, hexc("#8fb6da"))
    rect(img, 448, G - 56, 140, 2, hexc("#a9c6e0"))
    orect(img, 452, G - 68, 36, 14, hexc("#f4efe6"), hexc("#a99a8a"))
    rect(img, 584, G - 92, 8, 92, hexc("#6d4a37"))
    rect(img, 584, G - 92, 2, 92, hexc("#8a6248"))
    # bedside table + lamp (glows in the evening / at night)
    orect(img, 412, G - 60, 20, 60, hexc("#8a5f45"), hexc("#4f3528"))
    rect(img, 414, G - 40, 16, 1, hexc("#4f3528"))
    poly(img, [(410, G - 88), (434, G - 88), (438, G - 68), (406, G - 68)], hexc("#f2d6a0"), hexc("#8a7262"))
    rect(img, 420, G - 68, 4, 8, hexc("#4f3528"))
    # kitchen counter + shelf (left side)
    orect(img, 80, G - 52, 112, 52, hexc("#9fb8a6"), hexc("#4f6457"))
    for k in (82, 136):
        orect(img, k + 2, G - 44, 50, 40, hexc("#a9c2b0"), hexc("#7f9a88"))
        rect(img, k + 24, G - 26, 6, 2, hexc("#e9d27a"))
    rect(img, 76, G - 56, 120, 6, hexc("#d6d0c3"))
    rect(img, 76, G - 56, 120, 2, hexc("#eee8dc"))
    orect(img, 96, G - 80, 20, 24, hexc("#b8643f"), hexc("#5e3020"))      # cooking pot
    rect(img, 92, G - 74, 4, 3, hexc("#5e3020"))
    rect(img, 116, G - 74, 4, 3, hexc("#5e3020"))
    for k in range(3):                                                  # steam
        for j in range(6):
            px(img, 102 + k * 4 + (j % 2), G - 84 - j * 2, hexc("#ffffff"))
    rect(img, 80, 100, 112, 6, hexc("#8a5f45"))
    rect(img, 80, 106, 112, 2, hexc("#5e3f2e"))
    jars = [hexc("#c75b5b"), hexc("#7fa9cf"), hexc("#f2c94c"), hexc("#86bd4f"), hexc("#b98ad6"), hexc("#ff9a5c")]
    for k, c in enumerate(jars):
        orect(img, 86 + k * 17, 82, 12, 18, hexc("#e6eef0"), hexc("#8a9aa0"))
        rect(img, 88 + k * 17, 88, 8, 10, c)
        rect(img, 86 + k * 17, 80, 12, 3, hexc("#8a5f45"))
    for k in range(4):
        vine(img, 90 + k * 30, 108, 20 + k * 8, rng)
    # hanging plant pot from the ceiling
    line(img, 330, 18, 330, 44, INK)
    D.pot_plant(img, 330, 58, random.Random(2))
    for k in range(5):
        vine(img, 324 + k * 3, 56, 16 + k * 4, rng)
    # front door (left) and the ladder to the roof hatch (right)
    D.door(img, None, 12, G - 80, 44, 80, rng, colour=hexc("#7a5f55"), plate=False, lamp=False)
    rect(img, 4, G - 2, 64, 2, hexc("#8a5a4a"))
    for k in range(0, G, 16):
        rect(img, 604, k, 24, 2, hexc("#6d4a37"))
    rect(img, 604, 0, 2, G, hexc("#5a3d2e"))
    rect(img, 626, 0, 2, G, hexc("#5a3d2e"))
    rect(img, 596, 16, 40, 4, hexc("#5a3d2e"))
    # floor boards
    rect(img, 0, G, W, H - G, hexc("#9a6d4c"))
    for j in range(G, H, 10):
        rect(img, 0, j, W, 1, hexc("#7f5a3f"))
        rect(img, 0, j + 1, W, 1, hexc("#a87a58"))
        for i in range((j // 10) % 3 * 40, W, 120):
            rect(img, i, j, 1, 10, hexc("#7f5a3f"))
    for _ in range(300):
        px(img, rng.randrange(W), rng.randrange(G + 2, H), hexc("#8a6044"))
    # rug
    rect(img, 240, G + 4, 160, 8, hexc("#b98ad6"))
    rect(img, 244, G + 6, 152, 4, hexc("#d4b0ea"))
    for k in range(244, 396, 8):
        px(img, k, G + 8, hexc("#f2e6f8"))

    # light the room for the time of day (the window view is added after)
    room_grade = {"morning": (1.02, 0.97, 0.92), "midday": (1, 1, 1),
                  "evening": (0.95, 0.80, 0.72), "night": (0.50, 0.46, 0.58)}[time]
    old = GRADE[time]["mult"]
    GRADE[time]["mult"] = room_grade
    img = grade(img, time, 0.0)
    view = sky(ww, wh, time, random.Random(5), horizon=wh, clouds=True, sun_x=ww - 36)
    sk, ske = far_skyline(ww, wh, random.Random(51), wh - 8, hexc("#9aa7b8"))
    paste(view, with_emission(sk, ske, time, 0.6), 0, 0)
    paste(img, view, wx, wy)
    rect(img, wx + ww // 2 - 2, wy, 4, wh, room_tint(hexc("#f4efe6"), room_grade))
    rect(img, wx, wy + wh // 2 - 2, ww, 4, room_tint(hexc("#f4efe6"), room_grade))
    plants = new(W, H)
    for k in range(6):
        D.pot_plant(plants, wx + 10 + k * 26, wy + wh + 6, random.Random(k))
    paste(img, grade(plants, time, 0.0), 0, 0)
    GRADE[time]["mult"] = old
    return img
