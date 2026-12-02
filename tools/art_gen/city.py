"""City backgrounds for the side-scrolling areas.

Each scene is drawn ONCE in daytime colours, plus a separate "emission"
picture holding things that glow at night (lit windows, signs, lamps).
`pix.with_emission` then makes the morning / midday / evening / night
versions from those two pictures.
"""
import random

from pix import (
    LEAF, LIT, ac_unit, cloud, disc, dither_fill, ellipse, hexc, leaf_blob, line,
    mix, new, noise_speckle, orect, paste, poly, potted_plant, px, railing, rect,
    shade, sky, tile_paste, vgradient, vine, window,
)

OUTLINE = hexc("#3a3142")


# ------------------------------------------------------------ buildings ---

def water_tank(img, x, base_y, rng, w=22, h=20, body=hexc("#8a5a44")):
    """Rusty rooftop water tank on little legs. (x, base_y) = bottom-left."""
    legs = 6
    for lx in (x + 3, x + w - 4):
        rect(img, lx, base_y - legs, 1, legs, hexc("#4a3a36"))
    rect(img, x + 2, base_y - legs, w - 4, 1, hexc("#4a3a36"))
    top = base_y - legs - h
    orect(img, x, top, w, h, body, shade(body, 0.55))
    rect(img, x + 1, top + 1, 3, h - 2, shade(body, 1.2))      # highlight
    rect(img, x + w - 5, top + 1, 4, h - 2, shade(body, 0.8))  # shadow side
    for k in (5, h - 6):
        rect(img, x + 1, top + k, w - 2, 1, shade(body, 0.7))
    ellipse(img, x + w / 2 - 0.5, top, w / 2 - 1, 2, shade(body, 0.9))
    rect(img, x + w // 2 - 1, top - 3, 2, 2, shade(body, 0.6))
    noise_speckle(img, x + 1, top + 1, w - 2, h - 2, [shade(body, 0.75), hexc("#a36d4f")], 0.08, rng)


def facade(img, emis, x, top, w, bottom, rng, body, trim=None, floor_h=26, win=(8, 11),
           ground="door", balcony=False, ac=True, vines=0, roof=True, lit=0.45,
           shop_colour=None, awning=None):
    """One building front. (x, top) is the top-left of the wall; the ground
    floor ends at `bottom`."""
    trim = trim or shade(body, 0.82)
    dark = shade(body, 0.62)
    rect(img, x, top, w, bottom - top, body)
    rect(img, x, top, 1, bottom - top, dark)
    rect(img, x + w - 1, top, 1, bottom - top, dark)
    # paint worn into patches and streaks
    for _ in range(w * (bottom - top) // 700):
        px0, py0 = rng.randrange(x + 2, x + w - 6), rng.randrange(top + 4, bottom - 8)
        dither_fill(img, px0, py0, rng.randint(3, 9), rng.randint(2, 6), body, shade(body, 1.07), 0.5)
    # cornice
    rect(img, x - 1, top, w + 2, 3, trim)
    rect(img, x - 1, top + 3, w + 2, 1, dark)
    if roof:
        r = rng.random()
        if r < 0.35:
            water_tank(img, x + rng.randint(4, max(5, w - 28)), top, rng)
        elif r < 0.6:
            railing(img, x + 2, top - 5, w - 4, 5, shade(trim, 0.6))
            for k in range(rng.randint(1, 4)):
                potted_plant(img, x + 6 + k * 9, top, rng)
        elif r < 0.75:
            rect(img, x + w // 2, top - 16, 1, 16, hexc("#4a4250"))
            line(img, x + w // 2 - 4, top - 13, x + w // 2 + 4, top - 13, hexc("#4a4250"))
            line(img, x + w // 2 - 3, top - 9, x + w // 2 + 3, top - 9, hexc("#4a4250"))
    ground_h = 34
    floors_bottom = bottom - ground_h
    # upper floors
    fy = top + 7
    cols = max(1, (w - 8) // (win[0] + 8))
    gap = (w - cols * win[0]) / (cols + 1)
    while fy + win[1] + 4 <= floors_bottom:
        for c in range(cols):
            wx = int(x + gap + c * (win[0] + gap))
            window(img, emis, wx, fy, win[0], win[1], OUTLINE, rng, lit)
            rect(img, wx - 1, fy + win[1], win[0] + 2, 1, trim)  # sill
            # rain streak under some windows
            if rng.random() < 0.4:
                for k in range(rng.randint(3, 8)):
                    px(img, wx + rng.randint(1, win[0] - 2), fy + win[1] + 1 + k, shade(body, 0.9))
            if ac and rng.random() < 0.25 and wx + win[0] + 13 < x + w:
                ac_unit(img, wx + win[0] + 2, fy + win[1] - 8)
        if balcony:
            railing(img, x + 2, fy + win[1] - 4, w - 4, 6, hexc("#3f7d61"))
            for c in range(cols):
                if rng.random() < 0.5:
                    potted_plant(img, int(x + gap + c * (win[0] + gap)) + 3, fy + win[1] + 1, rng)
        fy += floor_h
    # ground floor
    rect(img, x, floors_bottom, w, 2, trim)
    gy = floors_bottom + 2
    if ground == "shop":
        sc = shop_colour or hexc("#6f8f6a")
        orect(img, x + 4, gy + 6, w - 8, ground_h - 8, sc, OUTLINE)
        for k in range(x + 8, x + w - 12, 14):
            orect(img, k, gy + 9, 11, ground_h - 14, hexc("#88a7b4"), shade(sc, 0.6))
            line(img, k + 2, gy + 16, k + 6, gy + 12, hexc("#c5dbe2"))
            if emis is not None:
                rect(emis, k + 1, gy + 10, 9, ground_h - 16, hexc("#ffe0a0", 200))
        if awning:
            for i in range(w - 4):
                c = awning[(i // 5) % 2]
                rect(img, x + 2 + i, gy, 1, 6, c)
                px(img, x + 2 + i, gy + 6 + ((i // 2) % 2), c)
    elif ground == "shutter":
        sw = min(w - 16, 56)
        sx = x + (w - sw) // 2
        orect(img, sx, gy + 4, sw, ground_h - 4, hexc("#8a7a6e"), OUTLINE)
        for k in range(gy + 6, gy + ground_h - 1, 3):
            rect(img, sx + 1, k, sw - 2, 1, hexc("#6c5f57"))
        rect(img, sx - 2, gy + 2, sw + 4, 3, hexc("#5b524c"))
        # a scribble of graffiti (abstract, no letters)
        gc = rng.choice([hexc("#b04a5a"), hexc("#3a3550"), hexc("#d7d2c4")])
        cx = sx + rng.randint(6, sw - 18)
        for k in range(12):
            px(img, cx + k, gy + 16 + int(3 * ((k * 7) % 5 - 2) / 2), gc)
    elif ground == "door":
        dx = x + w // 2 - 6
        orect(img, dx, gy + 6, 12, ground_h - 6, hexc("#7a5f55"), OUTLINE)
        rect(img, dx + 2, gy + 9, 8, 7, hexc("#8fa9b4"))
        px(img, dx + 9, gy + 20, hexc("#e9d27a"))
        rect(img, dx - 2, gy + 4, 16, 2, shade(body, 0.7))
        if emis is not None:
            rect(emis, dx + 2, gy + 9, 8, 7, hexc("#ffd98a"))
    if vines:
        for _ in range(vines):
            vine(img, rng.randrange(x + 1, x + w - 1), top + 2, rng.randint(10, 40), rng)


def poster(img, x, y, rng):
    """A torn paper poster with an abstract picture (no text)."""
    pc = rng.choice([hexc("#e9e2cf"), hexc("#f2d36b"), hexc("#d96c5a"), hexc("#9cc5c0")])
    w, h = rng.randint(9, 13), rng.randint(12, 16)
    orect(img, x, y, w, h, pc, shade(pc, 0.7))
    disc(img, x + w // 2, y + h // 2 - 1, 2, rng.choice([hexc("#3a3142"), hexc("#b04a5a"), hexc("#3f7a3a")]))
    rect(img, x + 2, y + h - 4, w - 4, 1, shade(pc, 0.6))
    px(img, x + w - 2, y + h - 1, (0, 0, 0, 0))
    px(img, x + w - 1, y + h - 2, (0, 0, 0, 0))


def sidewalk(img, x, w, y, rng, h_walk=10, road=True):
    """Pavement with a kerb, and a strip of road beneath it."""
    rect(img, x, y, w, h_walk, hexc("#a9a59c"))
    rect(img, x, y, w, 1, hexc("#c9c4b8"))
    for k in range(x, x + w, 16):
        rect(img, k, y + 1, 1, h_walk - 1, hexc("#8f8a82"))
    noise_speckle(img, x, y + 1, w, h_walk - 1, [hexc("#99948b"), hexc("#b7b2a7")], 0.06, rng)
    # weeds in the cracks
    for _ in range(w // 40):
        wx = rng.randrange(x, x + w)
        for k in range(3):
            px(img, wx + k - 1, y - 1 - (k % 2), LEAF[1 + k % 2])
    ky = y + h_walk
    rect(img, x, ky, w, 3, hexc("#7b7068"))
    rect(img, x, ky, w, 1, hexc("#9b8f86"))
    if road:
        rect(img, x, ky + 3, w, img.height - ky - 3, hexc("#5a5560"))
        noise_speckle(img, x, ky + 3, w, img.height - ky - 3, [hexc("#4f4a55"), hexc("#66616b")], 0.1, rng)
        for k in range(x + 8, x + w, 40):
            rect(img, k, ky + 11, 18, 1, hexc("#b8b1a0"))


# ----------------------------------------------------- background layers ---

def far_skyline(w, h, rng, horizon, colour=hexc("#9aa7b8"), density=1.0, emis_chance=0.25):
    """Distant tower blocks. Seamless left-right so it can repeat."""
    base, emis = new(w, h), new(w, h)
    x = 0
    while x < w:
        bw = rng.randint(14, 34)
        bh = rng.randint(int(horizon * 0.25), int(horizon * 0.75))
        c = shade(colour, rng.uniform(0.92, 1.06))
        b = new(bw, bh + 6)
        rect(b, 0, 6, bw, bh, c)
        rect(b, bw - 2, 6, 2, bh, shade(c, 0.9))
        if rng.random() < 0.3:
            rect(b, bw // 2 - 3, 0, 6, 6, c)
        e = new(bw, bh + 6)
        for wy in range(10, bh, 5):
            for wx in range(2, bw - 3, 4):
                if rng.random() < 0.7:
                    rect(b, wx, wy, 2, 2, shade(c, 0.85))
                    if rng.random() < emis_chance:
                        rect(e, wx, wy, 2, 2, rng.choice(LIT))
        tile_paste(base, b, x, horizon - bh - 6)
        tile_paste(emis, e, x, horizon - bh - 6)
        x += int(bw * rng.uniform(0.6, 1.1) / density)
    rect(base, 0, horizon, w, h - horizon, shade(colour, 0.95))
    return base, emis


def mid_blocks(w, h, rng, ground, palette, tanks=True):
    """Middle-distance apartment blocks with window grids, tanks and plants."""
    base, emis = new(w, h), new(w, h)
    x = 0
    while x < w:
        bw = rng.randint(40, 70)
        top = rng.randint(int(ground * 0.15), int(ground * 0.55))
        c = rng.choice(palette)
        b, e = new(bw, ground + 30), new(bw, ground + 30)
        rect(b, 0, 30, bw, ground, c)
        rect(b, 0, 30, bw, 2, shade(c, 0.85))
        rect(b, bw - 3, 30, 3, ground, shade(c, 0.88))
        for wy in range(36, ground + 30 - top - 4, 9):
            for wx in range(4, bw - 6, 7):
                rect(b, wx, wy, 4, 5, shade(c, 0.7))
                rect(b, wx, wy + 5, 5, 1, shade(c, 1.08))
                if rng.random() < 0.3:
                    rect(e, wx, wy, 4, 5, rng.choice(LIT))
            if rng.random() < 0.3:
                railing(b, 2, wy + 3, bw - 4, 3, shade(c, 0.6))
        if tanks and rng.random() < 0.5:
            water_tank(b, rng.randint(2, max(3, bw - 18)), 30, rng, w=14, h=12, body=shade(hexc("#8a5a44"), 1.1))
        elif rng.random() < 0.5:
            for k in range(3):
                potted_plant(b, 5 + k * 7, 30, rng)
        tile_paste(base, b, x, top - 30)
        tile_paste(emis, e, x, top - 30)
        x += bw + rng.randint(-6, 4)
    return base, emis


def power_lines(img, w, y, rng, colour=hexc("#5d5470")):
    for k in range(0, w, 80):
        px0 = k + 20
        rect(img, px0, y, 2, 60, colour)
        for t in range(3):
            line(img, px0 - 8 + t, y + 4 + t * 6, px0 + 9 - t, y + 4 + t * 6, colour)
    for t in range(3):
        for xx in range(w):
            sag = int(6 * ((xx % 80) - 40) ** 2 / 1600)
            px(img, xx, y + 4 + t * 6 + 6 - sag, colour)


# ----------------------------------------------------------- the scenes ---
# Each returns a dict: layer name -> (base, emis, depth)

def scene_street(rng):
    W, H, G = 640, 180, 150
    layers = {}
    layers["far"] = (*far_skyline(320, H, random.Random(11), 120, hexc("#b5bfc6")), 0.85)
    layers["mid"] = (*mid_blocks(480, H, random.Random(12), 140, [hexc("#d5d6cb"), hexc("#c9ccc3"), hexc("#dcd3c1")]), 0.5)
    base, emis = new(W, H), new(W, H)
    specs = [
        # x, w, top, body, ground, extras
        (0, 92, 58, hexc("#d8c25a"), "shop", dict(vines=9, shop_colour=hexc("#6c8f72"))),
        (92, 108, 26, hexc("#e6dcc4"), "door", dict(balcony=True)),          # kat's apartment block
        (200, 132, 78, hexc("#b9cfc0"), "shutter", dict(vines=6)),
        (332, 104, 48, hexc("#e2b8b0"), "shop", dict(awning=(hexc("#c75b5b"), hexc("#f1e6d6")), shop_colour=hexc("#8a6a7a"))),
        (436, 112, 70, hexc("#aebccc"), "door", dict(ac=True)),
        (548, 92, 36, hexc("#d9d4c2"), "shutter", dict(vines=4)),
    ]
    for (x, w, top, body, gtype, extra) in specs:
        facade(base, emis, x, top, w, G, rng, body, ground=gtype, floor_h=30, win=(10, 14), **extra)
    # power cables sagging between the buildings
    for (x0, x1, y0) in [(0, 200, 70), (180, 440, 90), (420, 640, 76)]:
        for xx in range(x0, x1):
            t = (xx - x0) / (x1 - x0)
            px(base, xx, int(y0 + 14 * 4 * t * (1 - t)), hexc("#3a3142"))
    # her front door: a little lamp and a door mat + mailbox
    rect(base, 140, G - 1, 14, 1, hexc("#8a5a4a"))
    orect(base, 160, G - 22, 7, 9, hexc("#6d7f9a"), OUTLINE)
    # the boss-arena door: a heavy dark door with a purple glow under it
    orect(base, 292, G - 30, 18, 30, hexc("#2a1f33"), hexc("#140d1a"))
    for k in range(4):
        rect(base, 294, G - 27 + k * 7, 14, 1, hexc("#3b2e47"))
    rect(emis, 293, G - 2, 16, 1, hexc("#b46cff"))
    rect(base, 293, G - 2, 16, 1, hexc("#6b3f99"))
    for _ in range(9):
        poster(base, rng.choice([rng.randint(204, 222), rng.randint(312, 318)]), rng.randint(G - 30, G - 18), rng)
    # dumpster
    orect(base, 446, G - 16, 30, 16, hexc("#4f6b4f"), OUTLINE)
    rect(base, 445, G - 18, 32, 3, hexc("#3e563f"))
    # sleeping black cat on the step of the shop
    for (cx, cy) in [(0, 0), (1, 0), (2, 0), (3, 0), (0, -1), (1, -1), (2, -1), (3, -1), (0, -2), (3, -2), (4, -1)]:
        px(base, 360 + cx, G - 1 + cy, hexc("#1d1a22"))
    px(base, 360, G - 3, hexc("#e0c64a"))
    # alley opening on the far right
    rect(base, 626, 40, 14, G - 40, hexc("#3e3a44"))
    rect(base, 626, 40, 1, G - 40, hexc("#2c2932"))
    sidewalk(base, 0, W, G, rng)
    # manhole cover on the pavement
    ellipse(base, 520, G + 4, 9, 2, hexc("#5b5650"))
    line(base, 513, G + 4, 527, G + 4, hexc("#46423d"))
    layers["near"] = (base, emis, 0.0)
    return layers


def scene_overgrown(rng):
    W, H, G = 480, 180, 150
    layers = {}
    layers["far"] = (*far_skyline(320, H, random.Random(21), 110, hexc("#c3b2bd")), 0.85)
    layers["mid"] = (*mid_blocks(480, H, random.Random(22), 140, [hexc("#d39a9a"), hexc("#b8c6a8"), hexc("#e0c9a6")]), 0.5)
    base, emis = new(W, H), new(W, H)
    specs = [
        (0, 70, 30, hexc("#6f8b6a"), "door"),
        (70, 120, 56, hexc("#d98e8e"), "shop"),
        (190, 100, 34, hexc("#7fb0a6"), "door"),
        (290, 110, 64, hexc("#e6c58d"), "shop"),
        (400, 80, 44, hexc("#b9849a"), "shutter"),
    ]
    for (x, w, top, body, gtype) in specs:
        facade(base, emis, x, top, w, G, rng, body, ground=gtype, vines=22, balcony=rng.random() < 0.6,
               floor_h=30, win=(10, 14), shop_colour=hexc("#6a7f8a"), awning=(hexc("#3f7d61"), hexc("#efe3c8")))
        # thick clumps of leaves spilling over the roof edge and down the corners
        for _ in range(w // 5):
            leaf_blob(base, rng.randint(x - 2, x + w + 2), top + rng.randint(-6, 6), rng.uniform(3, 6), rng)
        for _ in range(8):
            cx = rng.choice([x + 2, x + w - 2])
            leaf_blob(base, cx, rng.randint(top, G - 40), rng.uniform(2.5, 5), rng)
        for _ in range(4):
            vine(base, rng.randrange(x + 2, x + w - 2), top + 2, rng.randint(30, 70), rng)
    # the wooden balcony you can stand on (x 200-280, y 112)
    rect(base, 198, 112, 84, 4, hexc("#8a5f45"))
    rect(base, 198, 116, 84, 1, hexc("#5b3d2e"))
    railing(base, 198, 103, 84, 9, hexc("#3f5d4a"))
    for k in range(6):
        potted_plant(base, 205 + k * 13, 112, rng)
    for k in range(0, 84, 6):
        vine(base, 199 + k, 117, rng.randint(6, 22), rng)
    # a big curtain of vines blocking the left end
    leafy = [hexc("#2f5a33"), hexc("#3f7a3a"), hexc("#5c9a41"), hexc("#86bd4f")]
    for _ in range(140):
        leaf_blob(base, rng.randint(-4, 18), rng.randint(0, G), rng.uniform(3, 7), rng, leafy)
    # hanging laundry line between buildings
    for xx in range(70, 190):
        sag = int(8 * ((xx - 130) ** 2) / 3600)
        px(base, xx, 46 - sag + 8, hexc("#5a4e58"))
    for k, c in enumerate([hexc("#e8d6a8"), hexc("#c75b5b"), hexc("#7fa9cf"), hexc("#f1e6d6")]):
        rect(base, 85 + k * 25, 48, 8, 10, c)
    # a street tree in front of the teal building
    rect(base, 349, 96, 4, 54, hexc("#5b4330"))
    for _ in range(26):
        leaf_blob(base, 351 + rng.randint(-20, 20), 92 + rng.randint(-14, 12), rng.uniform(5, 9), rng)
    sidewalk(base, 0, W, G, rng)
    for _ in range(14):
        leaf_blob(base, rng.randrange(W), G - 2, rng.uniform(2, 5), rng)
    layers["near"] = (base, emis, 0.0)
    return layers


def stair_flight(img, x0, y0, x1, y1, metal=hexc("#2b2629")):
    """Diagonal fire-escape stairs from (x0, y0) to (x1, y1), with railing."""
    steps = abs(x1 - x0) // 6
    dirn = 1 if x1 > x0 else -1
    for i in range(abs(x1 - x0)):
        t = i / abs(x1 - x0)
        x = x0 + i * dirn
        y = int(y0 + (y1 - y0) * t)
        rect(img, x, y, 1, 3, metal)            # stringer
        px(img, x, y - 16, metal)               # handrail
        if i % 12 == 0:
            rect(img, x, y - 16, 1, 16, metal)  # rail post
    for s in range(steps):
        t = s / steps
        x = x0 + int(s * 6 * dirn)
        y = int(y0 + (y1 - y0) * t)
        rect(img, min(x, x + 5 * dirn), y - 1, 5, 1, hexc("#7c7a78"))


def scene_alley(rng):
    W, H, G = 320, 540, 520
    layers = {}
    layers["far"] = (*far_skyline(320, 180, random.Random(31), 140, hexc("#a8a4b6")), 0.85)
    base, emis = new(W, H), new(W, H)
    wall = hexc("#5a5658")
    rect(base, 70, 40, W - 70, G - 40, wall)
    for _ in range(260):
        dither_fill(base, rng.randrange(70, W), rng.randrange(40, G), rng.randint(4, 14), rng.randint(3, 10),
                    wall, shade(wall, rng.choice([0.92, 1.06])), 0.5)
    # panel lines on the wall
    for k in range(40, G, 60):
        rect(base, 70, k, W - 70, 1, shade(wall, 0.85))
    # the pale building on the left, with a column of AC units like a ladder
    rect(base, 0, 20, 70, G - 20, hexc("#c8c1ad"))
    rect(base, 66, 20, 4, G - 20, hexc("#9d9684"))
    for k in range(30, G - 20, 34):
        ac_unit(base, 6, k, 22, 15)
        window(base, emis, 40, k + 2, 14, 18, OUTLINE, rng, 0.5)
    # long horizontal pipes
    for (py, c) in [(150, hexc("#b4573f")), (156, hexc("#d9893a")), (372, hexc("#d9893a"))]:
        rect(base, 70, py, W - 70, 3, c)
        rect(base, 70, py + 3, W - 70, 1, shade(c, 0.6))
        for k in range(80, W, 40):
            rect(base, k, py - 1, 2, 5, shade(c, 0.7))
    # vertical drain pipe
    rect(base, 298, 40, 3, G - 40, hexc("#7b6e66"))
    # wall AC units
    for (ax, ay) in [(250, 70), (250, 92), (90, 250), (240, 300), (100, 470), (250, 470)]:
        ac_unit(base, ax, ay, 22, 15)
    # a painted mural: a big sunflower on a mint square
    orect(base, 120, 230, 70, 60, hexc("#9fd1c2"), hexc("#3a3a3a"))
    for k in range(8):
        import math
        a = k * math.pi / 4
        disc(base, 155 + int(12 * math.cos(a)), 258 + int(12 * math.sin(a)), 7, hexc("#f2c94c"))
    disc(base, 155, 258, 9, hexc("#7a4b2a"))
    noise_speckle(base, 146, 249, 18, 18, [hexc("#5e3a22"), hexc("#94603a")], 0.3, rng)
    rect(base, 154, 268, 2, 22, hexc("#4b8a3d"))
    # doors on each landing, with plants
    for (dx, dy) in [(220, 430), (80, 320), (220, 210), (80, 100)]:
        orect(base, dx, dy - 30, 18, 30, hexc("#3d3a3c"), hexc("#262325"))
        rect(base, dx + 4, dy - 26, 3, 9, hexc("#151315"))
        rect(base, dx + 2, dy - 2, 14, 1, hexc("#d9893a"))
        rect(emis, dx + 4, dy - 26, 3, 9, hexc("#ffd98a"))
        for k in range(3):
            potted_plant(base, dx + 24 + k * 8, dy, rng)
    # stairs (these line up with the collision in alley.tscn)
    stair_flight(base, 60, 520, 190, 430)
    stair_flight(base, 296, 422, 166, 320)
    stair_flight(base, 24, 312, 154, 210)
    stair_flight(base, 296, 202, 166, 100)
    metal = hexc("#2b2629")
    for (lx0, lx1, ly) in [(190, 300, 430), (20, 160, 320), (160, 300, 210), (0, 160, 100)]:
        rect(base, lx0, ly, lx1 - lx0, 3, metal)
        for k in range(lx0, lx1, 3):
            px(base, k, ly + 1, hexc("#5b5552"))
        railing(base, lx0, ly - 16, lx1 - lx0, 16, metal, step=6)
        rect(base, lx0, ly + 3, 1, 8, metal)
        rect(base, lx1 - 1, ly + 3, 1, 8, metal)
    # roof parapet at the top
    rect(base, 0, 100, 70, 6, hexc("#9d9684"))
    # ground: concrete, a crate and some bins
    rect(base, 0, G, W, H - G, hexc("#6d6966"))
    rect(base, 0, G, W, 1, hexc("#8a8582"))
    noise_speckle(base, 0, G + 1, W, H - G - 1, [hexc("#5d5956"), hexc("#7b7673")], 0.1, rng)
    orect(base, 230, G - 14, 16, 14, hexc("#a07a52"), hexc("#5b4330"))
    line(base, 231, G - 13, 244, G - 2, hexc("#7a5a3c"))
    orect(base, 120, G - 18, 14, 18, hexc("#3f5f6e"), OUTLINE)
    layers["near"] = (base, emis, 0.0)
    return layers


def scene_rooftops(rng):
    W, H = 640, 180
    layers = {}
    far, far_e = far_skyline(320, H, random.Random(41), 150, hexc("#cdb7cf"), density=0.7)
    power_lines(far, 320, 95, random.Random(42), hexc("#b6a2c3"))
    layers["far"] = (far, far_e, 0.8)
    layers["mid"] = (*mid_blocks(480, H, random.Random(43), 165, [hexc("#e6dfd2"), hexc("#d7cfe0"), hexc("#efd9c4")]), 0.45)
    base, emis = new(W, H), new(W, H)
    # (x, w, roof_y, colour) -- must match the platforms in rooftops.tscn
    roofs = [(0, 150, 130, hexc("#c9bfdc")), (150, 150, 112, hexc("#efe6d6")),
             (300, 120, 136, hexc("#b9c8d8")), (420, 220, 118, hexc("#e8d2c0"))]
    for (x, w, ry, c) in roofs:
        facade(base, emis, x, ry, w, H + 60, rng, c, roof=False, balcony=True, lit=0.4, floor_h=24)
        rect(base, x, ry - 4, w, 4, shade(c, 0.85))     # parapet
        rect(base, x, ry - 4, w, 1, shade(c, 1.1))
    water_tank(base, 200, 112, rng, w=30, h=28)
    railing(base, 196, 72, 38, 6, hexc("#4a3a36"))
    # ladder up the side of the tank stand
    for k in range(80, 112, 4):
        rect(base, 236, k, 6, 1, hexc("#5a4e70"))
    rect(base, 236, 80, 1, 32, hexc("#5a4e70"))
    rect(base, 241, 80, 1, 32, hexc("#5a4e70"))
    # rows of potted plants
    for k in range(10):
        potted_plant(base, 20 + k * 11, 126, rng)
    for k in range(8):
        potted_plant(base, 310 + k * 13, 132, rng)
    # a little tiled-roof shelter dripping with vines on the last roof
    rect(base, 470, 84, 90, 34, hexc("#8a7f72"))
    for k in range(472, 558, 12):
        orect(base, k, 92, 10, 18, hexc("#90a8a4"), OUTLINE)
    for i in range(96):
        rect(base, 466 + i, 76 + (i % 4 == 0), 1, 8, hexc("#9a5a44") if (i // 3) % 2 else hexc("#83493a"))
    for k in range(0, 96, 4):
        vine(base, 467 + k, 84, rng.randint(6, 26), rng)
    for _ in range(9):
        leaf_blob(base, rng.randint(466, 560), rng.randint(72, 84), rng.uniform(3, 5), rng)
    # a small water heater and an antenna
    ac_unit(base, 590, 105, 16, 12)
    rect(base, 330, 96, 1, 40, hexc("#4a4250"))
    for k in range(3):
        line(base, 324 + k, 100 + k * 5, 337 - k, 100 + k * 5, hexc("#4a4250"))
    # plank bridge decoration between roof 3 and 4
    layers["near"] = (base, emis, 0.0)
    return layers


def chain_fence(img, x, y, w, h, c=hexc("#2f2a33")):
    rect(img, x, y, w, 2, c)
    for k in range(x, x + w, 40):
        rect(img, k, y, 2, h, c)
    for j in range(h):
        for i in range(w):
            if (i + j) % 6 == 0 or (i - j) % 6 == 0:
                px(img, x + i, y + j, c)


def scene_factory(rng):
    W, H, G = 480, 180, 150
    layers = {}
    far, far_e = new(320, H), new(320, H)
    fc = hexc("#8a7480")
    for (x, w, h) in [(10, 30, 70), (60, 24, 90), (110, 60, 50), (190, 40, 80), (250, 50, 60)]:
        rect(far, x, 130 - h, w, h + 50, fc)
        for k in range(x + 3, x + w - 3, 6):
            rect(far_e, k, 130 - h + 5, 2, 1, hexc("#ffb37a"))
    for x in (68, 75, 200):
        rect(far, x, 20, 6, 110, shade(fc, 0.95))
        rect(far_e, x + 2, 22, 2, 1, hexc("#ff7a6a"))
    for cx in (130, 150, 170):
        disc(far, cx, 80, 10, fc)
    rect(far, 0, 128, 320, 52, shade(fc, 0.95))
    layers["far"] = (far, far_e, 0.7)
    mid, mid_e = new(480, H), new(480, H)
    mc = hexc("#5e4a58")
    for (x, w, h) in [(0, 70, 60), (80, 90, 40), (190, 60, 75), (270, 110, 45), (400, 80, 65)]:
        rect(mid, x, 140 - h, w, h + 40, mc)
        for k in range(x + 4, x + w - 4, 9):
            rect(mid, k, 140 - h + 6, 4, 3, shade(mc, 0.8))
            if rng.random() < 0.5:
                rect(mid_e, k, 140 - h + 6, 4, 3, hexc("#ffcf8a"))
    for x in (100, 125, 300):
        rect(mid, x, 30, 9, 80, shade(mc, 0.9))
        rect(mid, x - 2, 50, 13, 2, shade(mc, 0.8))
    # catwalk
    railing(mid, 160, 92, 120, 8, shade(mc, 0.75))
    for cx in (330, 350):
        disc(mid, cx, 96, 12, mc)
    layers["mid"] = (mid, mid_e, 0.35)
    base, emis = new(W, H), new(W, H)
    # brick wall segments behind the fence
    for x in range(0, W, 120):
        bw = 100
        rect(base, x + 10, 92, bw, 58, hexc("#5a4048"))
        for j in range(92, 150, 4):
            off = 0 if (j // 4) % 2 else 4
            for i in range(x + 10 + off, x + 10 + bw, 8):
                rect(base, i, j, 7, 3, hexc("#8a5a5a") if rng.random() < 0.6 else hexc("#704a4e"))
    chain_fence(base, 0, 100, W, 50)
    # a blank warning sign on the fence
    orect(base, 300, 118, 24, 12, hexc("#7a3d3d"), hexc("#2f2a33"))
    rect(base, 303, 121, 18, 1, hexc("#c99a8a"))
    rect(base, 303, 124, 12, 1, hexc("#c99a8a"))
    # street lamp: the light cone itself is a glow sprite in the scene
    rect(base, 118, 40, 3, 110, hexc("#1f1a22"))
    rect(base, 118, 40, 22, 3, hexc("#1f1a22"))
    rect(base, 132, 43, 12, 3, hexc("#1f1a22"))
    rect(emis, 133, 45, 10, 1, hexc("#fff0c0"))
    rect(base, 133, 45, 10, 1, hexc("#c9c0a0"))
    # asphalt
    rect(base, 0, G, W, H - G, hexc("#3e3840"))
    rect(base, 0, G, W, 1, hexc("#57505a"))
    noise_speckle(base, 0, G + 1, W, H - G - 1, [hexc("#352f37"), hexc("#4a434c")], 0.1, rng)
    for _ in range(10):
        wx = rng.randrange(W)
        for k in range(3):
            px(base, wx + k, G - 1 - k % 2, LEAF[k % 2])
    layers["near"] = (base, emis, 0.0)
    return layers


def apartment_room(time, rng):
    """Cosy side-view room. The window shows the sky for this time of day."""
    W, H, G = 320, 180, 150
    img = new(W, H)
    wall, wall2 = hexc("#e8d9c5"), hexc("#dccab3")
    rect(img, 0, 0, W, G, wall)
    for k in range(0, W, 12):
        rect(img, k, 0, 6, G, wall2)               # striped wallpaper
    rect(img, 0, G - 14, W, 14, hexc("#c9a98a"))   # wainscot
    rect(img, 0, G - 14, W, 1, hexc("#f2e6d4"))
    rect(img, 0, 0, W, 8, hexc("#b9a28c"))         # ceiling beam
    wx, wy, ww, wh = 118, 40, 76, 64
    orect(img, wx - 3, wy - 3, ww + 6, wh + 6, hexc("#f4efe6"), hexc("#8a7262"))
    rect(img, wx - 6, wy + wh + 3, ww + 12, 4, hexc("#c9a98a"))  # sill
    # curtains
    for side in (wx - 12, wx + ww + 4):
        rect(img, side, wy - 8, 8, wh + 18, hexc("#c86f6f"))
        for k in range(0, wh + 18, 3):
            px(img, side + 2, wy - 8 + k, hexc("#a85a5a"))
    # bed (right)
    orect(img, 222, G - 22, 74, 22, hexc("#8a5f45"), hexc("#4f3528"))
    rect(img, 224, G - 28, 70, 8, hexc("#7fa9cf"))
    rect(img, 224, G - 28, 70, 1, hexc("#a9c6e0"))
    orect(img, 226, G - 34, 18, 7, hexc("#f4efe6"), hexc("#a99a8a"))
    rect(img, 292, G - 46, 4, 46, hexc("#6d4a37"))
    # kitchen counter + shelf (left side)
    orect(img, 40, G - 26, 56, 26, hexc("#9fb8a6"), hexc("#4f6457"))
    rect(img, 38, G - 28, 60, 3, hexc("#d6d0c3"))
    orect(img, 48, G - 40, 10, 12, hexc("#b8643f"), hexc("#5e3020"))  # kettle-ish pot
    rect(img, 40, 50, 56, 3, hexc("#8a5f45"))
    for k in range(5):
        c = [hexc("#c75b5b"), hexc("#7fa9cf"), hexc("#f2c94c"), hexc("#86bd4f"), hexc("#b98ad6")][k]
        orect(img, 44 + k * 10, 41, 6, 9, c, shade(c, 0.6))         # seed jars
    for k in range(3):
        vine(img, 45 + k * 20, 53, 10 + k * 4, rng)
    # front door (left) and the ladder to the roof hatch (right)
    orect(img, 6, G - 40, 22, 40, hexc("#7a5f55"), hexc("#3d2e29"))
    px(img, 24, G - 20, hexc("#e9d27a"))
    rect(img, 4, G - 42, 26, 2, hexc("#5e463e"))
    for k in range(0, G, 8):
        rect(img, 302, k, 12, 1, hexc("#6d4a37"))
    rect(img, 302, 0, 1, G, hexc("#5a3d2e"))
    rect(img, 313, 0, 1, G, hexc("#5a3d2e"))
    # floor boards
    rect(img, 0, G, W, H - G, hexc("#9a6d4c"))
    for j in range(G, H, 5):
        rect(img, 0, j, W, 1, hexc("#7f5a3f"))
        for i in range((j // 5) % 3 * 20, W, 60):
            rect(img, i, j, 1, 5, hexc("#7f5a3f"))
    # rug
    rect(img, 120, G + 2, 80, 4, hexc("#b98ad6"))
    rect(img, 122, G + 3, 76, 2, hexc("#d4b0ea"))
    # a little lamp on the bedside (glows in the evening / at night)
    orect(img, 206, G - 30, 10, 30, hexc("#8a5f45"), hexc("#4f3528"))
    poly(img, [(205, G - 44), (217, G - 44), (219, G - 34), (203, G - 34)], hexc("#f2d6a0"), hexc("#8a7262"))
    rect(img, 210, G - 34, 2, 4, hexc("#4f3528"))

    # light the room for the time of day (the window view is added after)
    from pix import GRADE, grade, with_emission
    room_grade = {"morning": (1.02, 0.97, 0.92), "midday": (1, 1, 1),
                  "evening": (0.95, 0.80, 0.72), "night": (0.50, 0.46, 0.58)}[time]
    old = GRADE[time]["mult"]
    GRADE[time]["mult"] = room_grade
    img = grade(img, time, 0.0)
    GRADE[time]["mult"] = old

    view = sky(ww, wh, time, random.Random(5), horizon=wh, clouds=True, sun_x=ww - 18)
    sk, ske = far_skyline(ww, wh, random.Random(51), wh - 4, hexc("#9aa7b8"))
    paste(view, with_emission(sk, ske, time, 0.6), 0, 0)
    paste(img, view, wx, wy)
    rect(img, wx + ww // 2, wy, 2, wh, room_tint(hexc("#f4efe6"), room_grade))
    rect(img, wx, wy + wh // 2, ww, 2, room_tint(hexc("#f4efe6"), room_grade))
    plants = new(W, H)
    for k in range(5):
        potted_plant(plants, wx + 4 + k * 17, wy + wh + 3, random.Random(k))
    GRADE[time]["mult"] = room_grade
    paste(img, grade(plants, time, 0.0), 0, 0)
    GRADE[time]["mult"] = old
    return img


def room_tint(c, m):
    return tuple(min(255, int(c[i] * m[i])) for i in range(3)) + (255,)
