"""The placeholder witch: a 6-frame sheet of 48 x 80 frames.

Frames 0-1 = idle (breathing), frames 2-5 = walk cycle. She faces right;
the game flips her to face left. Swap witch_placeholder.png for your own
sheet with the same layout (6 frames side by side, 48 x 80 each).
"""
from pix import disc, ellipse, hexc, line, new, paste, poly, px, rect, shade

FW, FH = 48, 80
OUTLINE = hexc("#24182e")

HAT = hexc("#5b3a8c")
HAT_HI = hexc("#7b58b0")
HAT_DK = hexc("#3f2766")
BAND = hexc("#d9a441")
HAIR = hexc("#e0773f")
HAIR_HI = hexc("#f4a15c")
HAIR_DK = hexc("#b25530")
SKIN = hexc("#f6cfb0")
SKIN_DK = hexc("#e2a98a")
BLUSH = hexc("#f19c9c")
EYE = hexc("#2b2140")
DRESS = hexc("#3e3a6e")
DRESS_HI = hexc("#565294")
DRESS_DK = hexc("#2b2852")
CAPE = hexc("#2f6b5a")
CAPE_HI = hexc("#3f8a72")
COLLAR = hexc("#f2ead8")
BAG = hexc("#9a6540")
BAG_DK = hexc("#734a2e")
SOCK = hexc("#f2ead8")
SOCK_ST = hexc("#c75b6b")
BOOT = hexc("#5a3a2a")
BOOT_HI = hexc("#7a5238")
LEAF = hexc("#6fbf4a")


def outline(img, colour=OUTLINE):
    """Give every shape a 1px dark outline (classic sprite look)."""
    src = img.copy()
    W, H = img.size
    for y in range(H):
        for x in range(W):
            if src.getpixel((x, y))[3] > 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and src.getpixel((xx, yy))[3] > 0:
                    img.putpixel((x, y), colour)
                    break
    return img


def leg(img, x, top, bottom, lift):
    """One leg: striped stocking + boot. x = leg centre."""
    b = bottom - lift
    rect(img, x - 2, top, 5, b - top - 6, SOCK)
    for y in range(top + 1, b - 6, 3):
        rect(img, x - 2, y, 5, 1, SOCK_ST)
    # boot
    rect(img, x - 3, b - 7, 6, 6, BOOT)
    rect(img, x - 3, b - 2, 9, 2, BOOT)       # toe points forward (right)
    rect(img, x - 2, b - 6, 2, 3, BOOT_HI)
    rect(img, x - 3, b - 7, 6, 1, BOOT_HI)


def frame(phase, walking):
    img = new(FW, FH)
    feet = 78
    bob = 0
    legs = [(0, 0), (0, 0)]     # (x offset, lift) for back leg, front leg
    sway = 0
    if walking:
        bob = [0, -2, 0, -2][phase]
        legs = [[(-5, 0), (5, 0)], [(-1, 3), (1, 0)], [(5, 0), (-5, 0)], [(1, 0), (-1, 3)]][phase]
        sway = [1, 0, -1, 0][phase]
    else:
        bob = [0, 1][phase]
    cx = 23
    y0 = bob  # everything above the legs moves with the bob

    # back hair (long, behind the body)
    poly(img, [(cx - 9, 20 + y0), (cx + 4, 20 + y0), (cx + 2 - sway, 48 + y0), (cx - 12 - sway, 46 + y0)], HAIR_DK)
    poly(img, [(cx - 8, 22 + y0), (cx - 1, 22 + y0), (cx - 3 - sway, 44 + y0), (cx - 10 - sway, 43 + y0)], HAIR)
    # cape behind
    poly(img, [(cx - 6, 34 + y0), (cx + 5, 34 + y0), (cx + 2 - sway * 2, 60 + y0), (cx - 13 - sway * 2, 58 + y0)], CAPE)
    poly(img, [(cx - 6, 36 + y0), (cx - 2, 36 + y0), (cx - 8 - sway * 2, 57 + y0), (cx - 12 - sway * 2, 56 + y0)], CAPE_HI)

    # legs (back one darker)
    for i, (dx, lift) in enumerate(legs):
        leg(img, cx + dx + (1 if i else -1), 58 + y0 // 2, feet, lift)
        if i == 0:
            for y in range(58, feet):
                for x in range(cx + dx - 4, cx + dx + 6):
                    p = img.getpixel((x, y))
                    if p[3]:
                        img.putpixel((x, y), shade(p, 0.78))

    # dress: A-line skirt and bodice
    poly(img, [(cx - 6, 42 + y0), (cx + 7, 42 + y0), (cx + 12, 62 + y0), (cx - 11, 62 + y0)], DRESS)
    poly(img, [(cx + 3, 43 + y0), (cx + 7, 43 + y0), (cx + 12, 62 + y0), (cx + 7, 62 + y0)], DRESS_DK)
    poly(img, [(cx - 5, 44 + y0), (cx - 2, 44 + y0), (cx - 6, 61 + y0), (cx - 9, 61 + y0)], DRESS_HI)
    rect(img, cx - 11, 60 + y0, 24, 2, DRESS_DK)  # hem
    for x in range(cx - 10, cx + 12, 4):
        px(img, x, 62 + y0, DRESS_DK)
    rect(img, cx - 6, 32 + y0, 13, 11, DRESS)       # bodice
    rect(img, cx + 3, 32 + y0, 4, 11, DRESS_DK)
    rect(img, cx - 6, 41 + y0, 13, 2, BAG_DK)       # belt
    rect(img, cx, 41 + y0, 2, 2, BAND)
    # collar
    poly(img, [(cx - 6, 31 + y0), (cx + 7, 31 + y0), (cx + 3, 35 + y0), (cx + 1, 33 + y0), (cx - 1, 35 + y0)], COLLAR)
    # satchel on the strap
    line(img, cx - 5, 32 + y0, cx + 6, 45 + y0, BAG)
    rect(img, cx + 4, 44 + y0, 8, 7, BAG)
    rect(img, cx + 4, 44 + y0, 8, 2, BAG_DK)
    px(img, cx + 8, 46 + y0, BAND)
    px(img, cx + 10, 43 + y0, LEAF)    # a sprout poking out of the seed bag
    px(img, cx + 11, 42 + y0, LEAF)

    # arms: back arm swings opposite the front one
    aswing = [2, 0, -2, 0][phase] if walking else 0
    rect(img, cx - 9 - aswing, 34 + y0, 4, 10, shade(DRESS, 0.8))
    rect(img, cx - 9 - aswing, 44 + y0, 4, 3, SKIN_DK)
    rect(img, cx + 5 + aswing, 34 + y0, 4, 10, DRESS_HI)
    rect(img, cx + 5 + aswing, 44 + y0, 4, 3, SKIN)

    # head
    disc(img, cx + 1, 24 + y0, 8.5, SKIN)
    rect(img, cx - 1, 31 + y0, 4, 2, SKIN_DK)  # neck
    # eyes look to the right
    rect(img, cx + 3, 23 + y0, 2, 4, EYE)
    rect(img, cx + 7, 23 + y0, 2, 4, EYE)
    px(img, cx + 3, 23 + y0, hexc("#ffffff"))
    px(img, cx + 7, 23 + y0, hexc("#ffffff"))
    rect(img, cx + 2, 28 + y0, 2, 1, BLUSH)
    rect(img, cx + 8, 28 + y0, 2, 1, BLUSH)
    px(img, cx + 6, 29 + y0, SKIN_DK)  # little mouth
    # fringe and side hair
    poly(img, [(cx - 8, 17 + y0), (cx + 10, 17 + y0), (cx + 9, 21 + y0), (cx + 5, 20 + y0),
               (cx + 2, 23 + y0), (cx - 1, 20 + y0), (cx - 4, 25 + y0), (cx - 8, 30 + y0)], HAIR)
    poly(img, [(cx - 8, 18 + y0), (cx - 4, 18 + y0), (cx - 6, 32 + y0), (cx - 9, 33 + y0)], HAIR_DK)
    line(img, cx + 1, 18 + y0, cx + 6, 18 + y0, HAIR_HI)
    px(img, cx - 6, 22 + y0, HAIR_HI)

    # hat: wide brim + tall cone with a bent tip, a band and a little sprout
    ellipse(img, cx + 1, 17 + y0, 15, 3, HAT_DK)
    ellipse(img, cx + 1, 16 + y0, 14, 2, HAT)
    poly(img, [(cx - 8, 16 + y0), (cx + 10, 16 + y0), (cx + 6, 5 + y0), (cx - 1, 4 + y0)], HAT)
    poly(img, [(cx - 1, 4 + y0), (cx + 6, 5 + y0), (cx + 9 + sway, 1 + y0), (cx + 13 + sway, 2 + y0)], HAT)
    poly(img, [(cx + 6, 5 + y0), (cx + 9 + sway, 1 + y0), (cx + 13 + sway, 2 + y0), (cx + 9, 6 + y0)], HAT_DK)
    poly(img, [(cx + 3, 16 + y0), (cx + 9, 16 + y0), (cx + 4, 5 + y0)], HAT_DK)
    line(img, cx - 4, 14 + y0, cx + 1, 6 + y0, HAT_HI)
    rect(img, cx - 6, 12 + y0, 15, 3, BAND)
    rect(img, cx + 1, 12 + y0, 3, 3, hexc("#f6e08a"))
    # sprout tucked into the band
    line(img, cx - 5, 12 + y0, cx - 7, 8 + y0, hexc("#4b8a3d"))
    px(img, cx - 8, 7 + y0, LEAF)
    px(img, cx - 6, 7 + y0, LEAF)
    px(img, cx - 9, 8 + y0, LEAF)

    return outline(img)


def sheet():
    out = new(FW * 6, FH)
    for i in range(2):
        paste(out, frame(i, False), i * FW, 0)
    for i in range(4):
        paste(out, frame(i, True), (i + 2) * FW, 0)
    return out
