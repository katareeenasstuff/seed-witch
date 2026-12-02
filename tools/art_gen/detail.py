"""Detailed building parts for the 640 x 360 city art.

Every function draws into a daytime picture (img) and, where something can
light up at night, into an "emission" picture (emis) as well.
"""
import math
import random

from pix import (
    BAYER4, LEAF, LIT, disc, dither_fill, ellipse, hexc, leaf_blob, line, mix, new, orect,
    poly, px, rect, shade,
)

INK = hexc("#2c2433")
GLASS_TOP = hexc("#4f6f8c")
GLASS_BOT = hexc("#7d9db5")
GLASS_HI = hexc("#c4dbe6")
FLOWERS = [hexc("#e8607a"), hexc("#f2d16b"), hexc("#ffffff"), hexc("#b98ad6"), hexc("#ff9a5c")]


# ---------------------------------------------------------------- walls ---

def plaster(img, x, y, w, h, base, rng, grime=1.0):
    """A worn painted wall: speckle, patches, rain streaks, a few cracks."""
    rect(img, x, y, w, h, base)
    light, dark = shade(base, 1.06), shade(base, 0.92)
    for _ in range(int(w * h / 260 * grime)):
        px0, py0 = rng.randrange(x, x + w), rng.randrange(y, y + h)
        dither_fill(img, px0, py0, min(rng.randint(4, 18), x + w - px0), min(rng.randint(3, 10), y + h - py0),
                    base, rng.choice([light, dark]), rng.choice([0.25, 0.5]))
    for _ in range(int(w * h / 40)):
        px(img, rng.randrange(x, x + w), rng.randrange(y, y + h), rng.choice([light, dark]))
    # streaks running down from the top
    for _ in range(int(w / 14 * grime)):
        sx = rng.randrange(x + 1, x + w - 1)
        sy = y + rng.randint(0, h // 3)
        for k in range(rng.randint(6, 40)):
            if sy + k < y + h and BAYER4[(sy + k) % 4, sx % 4] < 0.6:
                px(img, sx, sy + k, shade(base, 0.86))
    # hairline cracks
    for _ in range(int(w * h / 9000 * grime) + 1):
        cx, cy = rng.randrange(x + 4, x + w - 4), rng.randrange(y + 4, y + h - 4)
        for _k in range(rng.randint(6, 20)):
            px(img, cx, cy, shade(base, 0.7))
            cx += rng.choice([-1, 0, 1])
            cy += rng.choice([0, 1, 1])
    # chipped paint showing bricks
    for _ in range(int(w * h / 12000 * grime)):
        bx, by = rng.randrange(x + 4, x + w - 30), rng.randrange(y + 6, y + h - 20)
        bricks(img, bx, by, rng.randint(14, 26), rng.randint(8, 14), hexc("#a8705a"), rng, ragged=True)


def bricks(img, x, y, w, h, base, rng, ragged=False):
    mortar = shade(base, 0.7)
    for j in range(h):
        for i in range(w):
            if ragged:
                edge = min(i, w - 1 - i, j, h - 1 - j)
                if edge < 2 and rng.random() < 0.6:
                    continue
            row = j // 5
            off = 5 if row % 2 else 0
            if j % 5 == 4 or (i + off) % 10 == 9:
                c = mortar
            else:
                cell = random.Random((row * 31 + (i + off) // 10) * 7 + x)
                c = shade(base, cell.uniform(0.86, 1.1))
                if j % 5 == 0:
                    c = shade(c, 1.08)
            px(img, x + i, y + j, c)


def cornice(img, x, y, w, base):
    """A ledge along the top of a building: lit top, dark underside."""
    rect(img, x - 2, y, w + 4, 2, shade(base, 1.15))
    rect(img, x - 2, y + 2, w + 4, 3, base)
    rect(img, x - 2, y + 5, w + 4, 1, shade(base, 0.7))
    rect(img, x, y + 6, w, 2, shade(base, 0.8))
    for k in range(x, x + w, 6):
        rect(img, k, y + 6, 2, 2, shade(base, 0.65))


def drain_pipe(img, x, y0, y1, c=hexc("#7b6e66")):
    rect(img, x, y0, 4, y1 - y0, c)
    rect(img, x, y0, 1, y1 - y0, shade(c, 1.2))
    rect(img, x + 3, y0, 1, y1 - y0, shade(c, 0.7))
    for k in range(y0 + 10, y1, 36):
        rect(img, x - 1, k, 6, 2, shade(c, 0.6))
    rect(img, x - 2, y1 - 4, 8, 4, shade(c, 0.85))


# -------------------------------------------------------------- windows ---

def window(img, emis, x, y, w, h, rng, trim=hexc("#efe8da"), lit=0.45, style=None):
    """A detailed window: trim, lintel, glass, mullions, curtains, sill."""
    style = style or rng.choice(["curtain", "blind", "plain", "plant", "box"])
    # lintel + trim
    rect(img, x - 3, y - 3, w + 6, 3, shade(trim, 0.95))
    rect(img, x - 3, y - 3, w + 6, 1, shade(trim, 1.1))
    rect(img, x - 2, y, w + 4, h + 1, trim)
    rect(img, x - 2, y, 1, h + 1, shade(trim, 1.1))
    rect(img, x + w + 1, y, 1, h + 1, shade(trim, 0.8))
    # glass with a vertical gradient and a reflection
    for j in range(h):
        c = mix(GLASS_TOP, GLASS_BOT, j / max(1, h - 1))
        rect(img, x, y + j, w, 1, c)
    for k in range(3):
        for t in range(min(w, h)):
            xx, yy = x + 3 + t + k * 6, y + h - 3 - t
            if x <= xx < x + w and y <= yy < y + h and (k != 1 or t % 2 == 0):
                px(img, xx, yy, GLASS_HI)
    rect(img, x, y, w, 1, INK)
    # interior
    lit_now = emis is not None and rng.random() < lit
    lit_c = rng.choice(LIT)
    if lit_now:
        for j in range(h):
            rect(emis, x, y + j, w, 1, mix(shade(lit_c, 0.85), lit_c, j / max(1, h - 1)))
    if style == "curtain":
        cc = rng.choice([hexc("#d9a6a0"), hexc("#e8d6a8"), hexc("#a8c4b0"), hexc("#c7b2d6"), hexc("#e8b4c8")])
        for side in (0, 1):
            cw = max(3, w // 4)
            cx0 = x if side == 0 else x + w - cw
            for j in range(h - 1):
                bulge = int(1.5 * math.sin(j / h * math.pi))
                rect(img, cx0 + (0 if side == 0 else -bulge), y + 1 + j, cw + bulge, 1, cc)
                px(img, cx0 + cw // 2, y + 1 + j, shade(cc, 0.85))
                if lit_now:
                    rect(emis, cx0 + (0 if side == 0 else -bulge), y + 1 + j, cw + bulge, 1, shade(lit_c, 0.7))
        rect(img, x, y + 1, w, 2, shade(cc, 0.9))
    elif style == "blind":
        bh = rng.randint(h // 3, h * 2 // 3)
        bc = hexc("#e9e0c8")
        for j in range(bh):
            rect(img, x, y + 1 + j, w, 1, bc if j % 2 else shade(bc, 0.85))
            if lit_now:
                rect(emis, x, y + 1 + j, w, 1, shade(lit_c, 0.8) if j % 2 else shade(lit_c, 0.6))
    elif style == "plant":
        leaf_blob(img, x + w // 2, y + h - 6, min(w, h) / 4, rng)
        if lit_now:
            leaf_blob(emis, x + w // 2, y + h - 6, min(w, h) / 4, rng,
                      [shade(lit_c, 0.4)] * 4)
    # mullions
    rect(img, x + w // 2 - 1, y, 2, h, trim)
    rect(img, x, y + h // 2 - 1, w, 2, trim) if h > 22 else None
    if lit_now:
        rect(emis, x + w // 2 - 1, y, 2, h, shade(lit_c, 0.45))
        if h > 22:
            rect(emis, x, y + h // 2 - 1, w, 2, shade(lit_c, 0.45))
    # sill
    rect(img, x - 4, y + h + 1, w + 8, 3, shade(trim, 1.05))
    rect(img, x - 4, y + h + 1, w + 8, 1, shade(trim, 1.2))
    rect(img, x - 3, y + h + 4, w + 6, 1, shade(trim, 0.55))
    if style == "box":
        flower_box(img, x - 2, y + h + 4, w + 4, rng)


def flower_box(img, x, y, w, rng):
    wood = hexc("#9a6540")
    rect(img, x, y, w, 6, wood)
    rect(img, x, y, w, 1, shade(wood, 1.2))
    rect(img, x, y + 5, w, 1, shade(wood, 0.6))
    for k in range(x + 2, x + w - 2, 4):
        leaf_blob(img, k, y - 2, 2.6, rng)
        if rng.random() < 0.6:
            c = rng.choice(FLOWERS)
            px(img, k + rng.randint(-1, 1), y - 4, c)
            px(img, k + rng.randint(-1, 1), y - 3, c)
    for k in range(rng.randint(1, 3)):
        vx = rng.randrange(x + 2, x + w - 2)
        for j in range(rng.randint(4, 12)):
            px(img, vx, y + 6 + j, LEAF[j % 2])


def ac_unit(img, x, y, rng, w=26, h=19, body=hexc("#e9e4d2")):
    rect(img, x + 2, y + h, w - 2, 2, (0, 0, 0, 60))                 # shadow
    orect(img, x, y, w, h, body, shade(body, 0.45))
    rect(img, x + 1, y + 1, w - 2, 1, shade(body, 1.08))
    r = h // 2 - 2
    cx, cy = x + r + 3, y + h // 2
    disc(img, cx, cy, r, shade(body, 0.6))
    disc(img, cx, cy, r - 1, shade(body, 0.75))
    for a in range(0, 360, 90):
        t = math.radians(a + rng.randint(0, 30))
        line(img, cx, cy, int(cx + (r - 1) * math.cos(t)), int(cy + (r - 1) * math.sin(t)), shade(body, 0.5))
    disc(img, cx, cy, 1, shade(body, 0.4))
    for k in range(y + 3, y + h - 3, 2):
        rect(img, x + 2 * r + 6, k, w - 2 * r - 9, 1, shade(body, 0.8))
    rect(img, x + w - 7, y + 3, 4, 3, hexc("#e8803a"))              # little brand badge (no text)
    # brackets + drip pipe
    rect(img, x + 2, y + h, 2, 4, INK)
    rect(img, x + w - 4, y + h, 2, 4, INK)
    if rng.random() < 0.5:
        for k in range(rng.randint(8, 30)):
            px(img, x + w - 3, y + h + 4 + k, hexc("#4a4250"))


def balcony(img, x, y, w, rng, rail=hexc("#3f7d61")):
    """A little balcony slab at height y with railing and things on it."""
    slab = hexc("#cfc6b6")
    rect(img, x, y, w, 4, slab)
    rect(img, x, y, w, 1, shade(slab, 1.12))
    rect(img, x + 2, y + 4, w - 4, 3, (0, 0, 0, 50))
    stuff = rng.random()
    if stuff < 0.4:
        for k in range(rng.randint(2, 5)):
            pot_plant(img, x + 6 + k * (w - 10) // 5, y, rng)
    elif stuff < 0.7:
        # laundry on a line
        for xx in range(x + 2, x + w - 2):
            px(img, xx, y - 18, hexc("#5a4e58"))
        for k in range(rng.randint(2, 4)):
            cx = x + 6 + k * 12
            c = rng.choice([hexc("#e8d6a8"), hexc("#c75b5b"), hexc("#7fa9cf"), hexc("#f1e6d6"), hexc("#9fd1a2")])
            if cx + 10 < x + w:
                rect(img, cx, y - 17, 9, rng.randint(9, 13), c)
                rect(img, cx, y - 17, 9, 1, shade(c, 0.8))
                rect(img, cx + 8, y - 17, 1, 9, shade(c, 0.8))
    rect(img, x, y - 14, w, 2, rail)
    rect(img, x, y - 14, w, 1, shade(rail, 1.3))
    for k in range(x, x + w, 4):
        rect(img, k, y - 12, 1, 12, rail)
    rect(img, x, y - 7, w, 1, shade(rail, 0.8))


def pot_plant(img, x, y, rng, pot=None):
    """A clay pot with a plant. (x, y) = bottom-centre."""
    pot = pot or rng.choice([hexc("#b8643f"), hexc("#c97a4a"), hexc("#d8cfc0"), hexc("#7fa9cf")])
    poly(img, [(x - 5, y - 9), (x + 5, y - 9), (x + 4, y - 1), (x - 4, y - 1)], pot)
    rect(img, x - 6, y - 10, 13, 2, shade(pot, 1.15))
    rect(img, x + 2, y - 8, 2, 7, shade(pot, 0.8))
    rect(img, x - 4, y - 1, 9, 1, shade(pot, 0.6))
    kind = rng.random()
    if kind < 0.35:
        leaf_blob(img, x, y - 15, 6, rng)
    elif kind < 0.6:
        for k in range(-4, 5, 2):
            line(img, x + k // 2, y - 10, x + k * 2, y - 20 - abs(k), LEAF[1 + (k // 2 % 2)])
            px(img, x + k * 2, y - 21 - abs(k), LEAF[2])
    elif kind < 0.8:
        leaf_blob(img, x, y - 14, 5, rng)
        for _ in range(4):
            c = rng.choice(FLOWERS)
            px(img, x + rng.randint(-4, 4), y - 14 + rng.randint(-4, 2), c)
    else:
        # small cactus
        rect(img, x - 2, y - 22, 4, 12, hexc("#5c9a41"))
        rect(img, x - 1, y - 22, 1, 12, hexc("#86bd4f"))
        rect(img, x + 2, y - 18, 3, 2, hexc("#5c9a41"))
        rect(img, x + 4, y - 21, 2, 5, hexc("#5c9a41"))
        px(img, x, y - 23, hexc("#e8607a"))


# ----------------------------------------------------------- shopfronts ---

def awning(img, x, y, w, colours, depth=12):
    for i in range(w):
        c = colours[(i // 8) % 2]
        rect(img, x + i, y, 1, depth, c)
        rect(img, x + i, y, 1, 2, shade(c, 1.15))
        # scalloped edge
        k = i % 8
        drop = 3 if 2 <= k <= 5 else 2 if k in (1, 6) else 1
        rect(img, x + i, y + depth, 1, drop, shade(c, 0.85))
    rect(img, x, y + depth + 4, w, 3, (0, 0, 0, 55))


def sign_board(img, emis, x, y, w, h, rng, bg=None, icon=None):
    """A shop sign with a simple picture instead of words."""
    bg = bg or rng.choice([hexc("#f2d36b"), hexc("#3f7d61"), hexc("#c75b5b"), hexc("#efe6d4"), hexc("#3d4a6b")])
    fg = hexc("#2c2433") if sum(bg[:3]) > 450 else hexc("#f6efe0")
    orect(img, x, y, w, h, bg, shade(bg, 0.55))
    rect(img, x + 1, y + 1, w - 2, 1, shade(bg, 1.15))
    icon = icon or rng.choice(["leaf", "cup", "fish", "star", "pot", "moon"])
    cx, cy = x + w // 2, y + h // 2
    if icon == "leaf":
        ellipse(img, cx, cy, 6, 3, hexc("#5c9a41") if fg != hexc("#2c2433") else hexc("#3f7a3a"))
        line(img, cx - 6, cy + 1, cx + 6, cy - 1, fg)
    elif icon == "cup":
        rect(img, cx - 4, cy - 3, 8, 7, fg)
        rect(img, cx + 4, cy - 1, 2, 3, fg)
        for k in range(3):
            px(img, cx - 2 + k * 2, cy - 5 - (k % 2), fg)
    elif icon == "fish":
        ellipse(img, cx - 1, cy, 5, 3, fg)
        poly(img, [(cx + 4, cy), (cx + 8, cy - 3), (cx + 8, cy + 3)], fg)
        px(img, cx - 3, cy - 1, bg)
    elif icon == "star":
        for a in range(5):
            t = math.radians(a * 72 - 90)
            line(img, cx, cy, int(cx + 6 * math.cos(t)), int(cy + 6 * math.sin(t)), fg)
    elif icon == "pot":
        poly(img, [(cx - 4, cy), (cx + 4, cy), (cx + 3, cy + 5), (cx - 3, cy + 5)], fg)
        leaf_blob(img, cx, cy - 3, 3, rng)
    else:
        disc(img, cx, cy, 5, fg)
        disc(img, cx + 3, cy - 2, 4, bg)
    # decorative dashes either side (no letters)
    for side in (-1, 1):
        for k in range(2):
            rect(img, cx + side * (10 + k * 6) - 2, cy - 1 + k * 2, 4, 1, fg) if w > 40 else None
    if emis is not None and rng.random() < 0.7:
        rect(emis, x + 1, y + 1, w - 2, h - 2, (bg[0], bg[1], bg[2], 110))


def shop_window(img, emis, x, y, w, h, rng, frame=hexc("#4b5d55")):
    orect(img, x, y, w, h, frame, INK)
    panes = max(1, w // 34)
    pw = (w - 4 - (panes - 1) * 3) // panes
    for p in range(panes):
        gx = x + 2 + p * (pw + 3)
        for j in range(h - 4):
            rect(img, gx, y + 2 + j, pw, 1, mix(GLASS_TOP, GLASS_BOT, j / (h - 4)))
        # shelves with jars and plants behind the glass
        for sh in range(y + 10, y + h - 6, 14):
            rect(img, gx, sh + 8, pw, 1, hexc("#8a6a4a"))
            for k in range(gx + 2, gx + pw - 4, 6):
                c = rng.choice(FLOWERS + [hexc("#86bd4f"), hexc("#c9a36b")])
                rect(img, k, sh + 3, 4, 5, shade(c, 0.85))
                rect(img, k, sh + 2, 4, 1, hexc("#e8e0d0"))
        for t in range(0, min(pw, h), 2):
            xx, yy = gx + 4 + t, y + h - 6 - t
            if gx <= xx < gx + pw and y + 2 <= yy:
                px(img, xx, yy, GLASS_HI)
        if emis is not None:
            for j in range(h - 4):
                rect(emis, gx, y + 2 + j, pw, 1, (255, 222, 160, 150 + int(70 * j / h)))
    rect(img, x - 2, y + h, w + 4, 3, shade(frame, 0.8))


def door(img, emis, x, y, w, h, rng, colour=None, plate=True, lamp=True):
    colour = colour or rng.choice([hexc("#7a5f55"), hexc("#4f6f6a"), hexc("#8a4a4a"), hexc("#55607a")])
    rect(img, x - 3, y - 4, w + 6, h + 4, shade(colour, 0.55))            # frame
    rect(img, x, y, w, h, colour)
    rect(img, x, y, 1, h, shade(colour, 1.15))
    rect(img, x + w - 1, y, 1, h, shade(colour, 0.75))
    # glass panel up top + two lower panels
    gp = (x + 3, y + 4, w - 6, h // 3)
    rect(img, *gp, GLASS_BOT)
    rect(img, gp[0], gp[1], gp[2], 1, INK)
    line(img, gp[0] + 1, gp[1] + gp[3] - 2, gp[0] + 4, gp[1] + gp[3] - 5, GLASS_HI)
    for py in (y + h // 3 + 8, y + h * 2 // 3 + 2):
        orect(img, x + 3, py, w - 6, h // 3 - 8, shade(colour, 0.92), shade(colour, 0.7))
    rect(img, x + w - 5, y + h // 2, 2, 3, hexc("#e9d27a"))               # handle
    rect(img, x - 4, y + h, w + 8, 2, hexc("#9d968a"))                    # step
    if emis is not None:
        rect(emis, *gp, hexc("#ffd98a"))
    if plate:
        orect(img, x + w + 5, y + 6, 7, 5, hexc("#d9c7a0"), INK)
    if lamp:
        rect(img, x + w // 2 - 2, y - 12, 5, 6, hexc("#f2d6a0"))
        rect(img, x + w // 2 - 3, y - 13, 7, 1, INK)
        rect(img, x + w // 2 - 3, y - 6, 7, 1, INK)
        if emis is not None:
            rect(emis, x + w // 2 - 2, y - 12, 5, 5, hexc("#fff0c0"))


def shutter(img, x, y, w, h, rng):
    metal = hexc("#8f8378")
    rect(img, x - 3, y - 6, w + 6, 6, hexc("#5b524c"))
    rect(img, x - 3, y - 6, w + 6, 1, hexc("#776c64"))
    for j in range(h):
        c = metal if j % 4 < 2 else shade(metal, 0.82) if j % 4 == 2 else shade(metal, 1.1)
        rect(img, x, y + j, w, 1, c)
    for _ in range(w * h // 300):   # dents and rust
        px(img, rng.randrange(x, x + w), rng.randrange(y, y + h), rng.choice([hexc("#7a5a44"), hexc("#a08f80")]))
    rect(img, x + w // 2 - 3, y + h - 6, 6, 4, hexc("#3a3330"))
    rect(img, x, y + h - 2, w, 2, shade(metal, 0.6))
    # abstract graffiti swirl (no letters)
    gc = rng.choice([hexc("#b04a5a"), hexc("#3a3550"), hexc("#f2ead8"), hexc("#5aa0c8")])
    gx, gy = x + rng.randint(8, max(9, w - 40)), y + rng.randint(10, max(11, h - 24))
    for t in range(80):
        a = t / 8
        xx = gx + t * 0.4 + 6 * math.cos(a)
        yy = gy + 6 * math.sin(a * 1.3)
        px(img, xx, yy, gc)
        px(img, xx + 1, yy, gc)


def poster(img, x, y, rng):
    pc = rng.choice([hexc("#e9e2cf"), hexc("#f2d36b"), hexc("#d96c5a"), hexc("#9cc5c0"), hexc("#c7b2d6")])
    w, h = rng.randint(16, 24), rng.randint(22, 30)
    rect(img, x, y, w, h, pc)
    rect(img, x, y, w, 1, shade(pc, 1.1))
    rect(img, x + w - 1, y, 1, h, shade(pc, 0.75))
    art = rng.choice(["sun", "plant", "wave"])
    ac = rng.choice([INK, hexc("#b04a5a"), hexc("#3f7a3a"), hexc("#3d4a6b")])
    if art == "sun":
        disc(img, x + w // 2, y + h // 3, 4, ac)
        for k in range(x + 3, x + w - 3, 3):
            px(img, k, y + h // 3 + 8, ac)
    elif art == "plant":
        leaf_blob(img, x + w // 2, y + h // 3, 4, rng, [ac, ac, shade(ac, 1.3), ac])
    else:
        for k in range(w - 4):
            px(img, x + 2 + k, y + h // 3 + int(2 * math.sin(k / 2)), ac)
    for k in range(3):
        rect(img, x + 3, y + h - 10 + k * 3, rng.randint(5, w - 6), 1, shade(pc, 0.6))
    # torn corner + tape
    for k in range(4):
        rect(img, x + w - 4 + k, y + h - 1 - k, 4 - k, 1, (0, 0, 0, 0))
    rect(img, x + w // 2 - 2, y - 1, 5, 2, hexc("#efe6c8", 200))


def vending_machine(img, emis, x, y, rng, body=hexc("#c75b5b")):
    w, h = 26, 44
    rect(img, x + 2, y + h, w, 2, (0, 0, 0, 60))
    orect(img, x, y - h, w, h, body, shade(body, 0.5))
    rect(img, x + 1, y - h + 1, w - 2, 1, shade(body, 1.2))
    rect(img, x + 3, y - h + 4, w - 10, 26, hexc("#d7e7ea"))
    for r in range(3):
        for c in range(3):
            col = rng.choice(FLOWERS + [hexc("#7fa9cf"), hexc("#86bd4f")])
            rect(img, x + 5 + c * 5, y - h + 6 + r * 8, 3, 6, col)
    rect(img, x + w - 6, y - h + 6, 3, 10, hexc("#3a3330"))
    rect(img, x + 4, y - 10, w - 8, 5, hexc("#3a3330"))
    if emis is not None:
        rect(emis, x + 3, y - h + 4, w - 10, 26, (230, 245, 255, 170))


def trash_bags(img, x, y, rng):
    for k in range(3):
        c = rng.choice([hexc("#2f3238"), hexc("#3c4a3e"), hexc("#3a3550")])
        bx = x + k * 9
        ellipse(img, bx, y - 6, 6, 6, c)
        px(img, bx - 2, y - 9, shade(c, 1.6))
        rect(img, bx - 1, y - 13, 2, 2, shade(c, 0.8))


def crate_of(img, x, y, rng, colour=None):
    wood = hexc("#b0845a")
    rect(img, x, y - 12, 22, 12, wood)
    for k in (y - 12, y - 7, y - 2):
        rect(img, x, k, 22, 1, shade(wood, 0.7))
    rect(img, x, y - 12, 1, 12, shade(wood, 0.6))
    rect(img, x + 21, y - 12, 1, 12, shade(wood, 0.6))
    c = colour or rng.choice([hexc("#e8803a"), hexc("#c75b5b"), hexc("#86bd4f"), hexc("#f2d16b")])
    for k in range(5):
        disc(img, x + 3 + k * 4, y - 13, 2, shade(c, rng.uniform(0.85, 1.1)))
        px(img, x + 2 + k * 4, y - 14, shade(c, 1.3))


def cat(img, x, y, colour=hexc("#1d1a22"), eye=hexc("#e0c64a")):
    """A sitting cat, bottom-left at (x, y)."""
    ellipse(img, x + 6, y - 6, 6, 6, colour)
    rect(img, x, y - 4, 12, 4, colour)
    disc(img, x + 10, y - 14, 4, colour)
    poly(img, [(x + 7, y - 16), (x + 8, y - 21), (x + 10, y - 17)], colour)
    poly(img, [(x + 11, y - 17), (x + 13, y - 21), (x + 14, y - 15)], colour)
    px(img, x + 11, y - 15, eye)
    px(img, x + 13, y - 15, eye)
    for k in range(8):
        px(img, x - 1 - k // 2, y - 1 - int(3 * math.sin(k / 3)), colour)


def street_lamp(img, emis, x, ground, h=120, c=hexc("#2a2530")):
    rect(img, x, ground - h, 4, h, c)
    rect(img, x - 3, ground - 6, 10, 6, c)
    rect(img, x + 1, ground - h, 1, h, shade(c, 1.6))
    rect(img, x, ground - h, 26, 4, c)
    poly(img, [(x + 18, ground - h + 4), (x + 32, ground - h + 4), (x + 29, ground - h + 9), (x + 21, ground - h + 9)], c)
    rect(img, x + 21, ground - h + 9, 8, 2, hexc("#d8cfb0"))
    if emis is not None:
        rect(emis, x + 21, ground - h + 9, 8, 2, hexc("#fff3c8"))


def wires(img, x0, x1, y, sag, c=INK):
    for xx in range(x0, x1):
        t = (xx - x0) / max(1, x1 - x0)
        px(img, xx, int(y + sag * 4 * t * (1 - t)), c)


def sidewalk(img, x, w, y, rng, h_walk=20, road=True):
    """Paving slabs, kerb, gutter and road."""
    slab = hexc("#b3ada2")
    rect(img, x, y, w, h_walk, slab)
    rect(img, x, y, w, 2, shade(slab, 1.12))
    for j in range(y + 2, y + h_walk, 9):
        rect(img, x, j, w, 1, shade(slab, 0.8))
        off = 0 if ((j - y) // 9) % 2 else 14
        for k in range(x + off, x + w, 28):
            rect(img, k, j, 1, 9, shade(slab, 0.8))
            rect(img, k + 1, j + 1, 1, 8, shade(slab, 1.07))
    for _ in range(w * h_walk // 25):
        px(img, rng.randrange(x, x + w), rng.randrange(y + 2, y + h_walk), rng.choice([shade(slab, 0.92), shade(slab, 1.05)]))
    for _ in range(w // 60):     # cracks
        cx, cy = rng.randrange(x, x + w), rng.randrange(y + 3, y + h_walk - 2)
        for k in range(rng.randint(4, 10)):
            px(img, cx + k, cy + rng.choice([-1, 0, 1]), shade(slab, 0.7))
    for _ in range(w // 30):     # weeds against the wall and in cracks
        wx = rng.randrange(x, x + w)
        for k in range(rng.randint(3, 6)):
            line(img, wx + k, y + 1, wx + k + rng.randint(-1, 1), y - rng.randint(2, 6), LEAF[rng.randint(0, 2)])
    ky = y + h_walk
    kerb = hexc("#8a8078")
    rect(img, x, ky, w, 6, kerb)
    rect(img, x, ky, w, 2, shade(kerb, 1.2))
    rect(img, x, ky + 5, w, 1, shade(kerb, 0.6))
    for k in range(x, x + w, 40):
        rect(img, k, ky, 1, 6, shade(kerb, 0.7))
    if road:
        top = ky + 6
        asphalt = hexc("#55515c")
        rect(img, x, top, w, img.height - top, asphalt)
        rect(img, x, top, w, 3, shade(asphalt, 0.8))       # gutter
        for _ in range(w * (img.height - top) // 6):
            px(img, rng.randrange(x, x + w), rng.randrange(top + 3, img.height),
               rng.choice([shade(asphalt, 0.88), shade(asphalt, 1.1), shade(asphalt, 0.95)]))
        for k in range(x + 16, x + w, 80):
            for i in range(38):
                if rng.random() < 0.85:
                    rect(img, k + i, top + 20, 1, 2, hexc("#c8c0a8"))
        for k in range(x + 60, x + w, 260):   # drain grate in the gutter
            rect(img, k, top, 16, 3, hexc("#2c2830"))
            for i in range(0, 16, 3):
                rect(img, k + i, top, 1, 3, hexc("#6b6460"))
