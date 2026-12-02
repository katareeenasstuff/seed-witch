"""Writes the first version of the new area scenes (.tscn files).

This was used ONCE to lay out the scenes. From now on, open and edit the
scenes in Godot. Running this again would overwrite your changes!
    python3 tools/make_scenes.py --i-am-sure
"""
import json
import os
import random
import sys

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
TIMES = ["morning", "midday", "evening", "night"]


# ------------------------------------------------------- tiny tscn writer ---

def v2(x, y):
    return "Vector2(%g, %g)" % (x, y)


# Layout numbers below are written in "half pixels" (the old 320x180 grid)
# and doubled by w2() for the 640x360 game.
K = 2


def w2(x, y):
    return v2(x * K, y * K)


def col(r, g, b, a=1.0):
    return "Color(%g, %g, %g, %g)" % (r, g, b, a)


def s(text):
    return '"%s"' % text


class Scene:
    def __init__(self, root_name, root_type, props=None, root_instance=None):
        self.ext = []      # (type, path, id)
        self.subs = []     # (type, id, props)
        self.nodes = []    # (header, props)
        self._ids = {}
        head = '[node name="%s" type="%s"]' % (root_name, root_type)
        self.nodes.append((head, props or {}))

    def res(self, rtype, path):
        key = (rtype, path)
        if key not in self._ids:
            rid = "%d_%s" % (len(self.ext) + 1, os.path.splitext(os.path.basename(path))[0][:20])
            self.ext.append((rtype, path, rid))
            self._ids[key] = rid
        return 'ExtResource("%s")' % self._ids[key]

    def tex(self, path):
        return self.res("Texture2D", "res://" + path)

    def script(self, path):
        return self.res("Script", "res://" + path)

    def sub(self, stype, props):
        sid = "%s_%d" % (stype, len(self.subs) + 1)
        self.subs.append((stype, sid, props))
        return 'SubResource("%s")' % sid

    def node(self, name, ntype, parent=".", props=None, instance=None):
        if instance:
            head = '[node name="%s" parent="%s" instance=%s]' % (name, parent, instance)
        else:
            head = '[node name="%s" type="%s" parent="%s"]' % (name, ntype, parent)
        self.nodes.append((head, props or {}))
        return name if parent == "." else parent + "/" + name

    def write(self, path):
        out = ["[gd_scene load_steps=%d format=3]\n" % (len(self.ext) + len(self.subs) + 1)]
        for (rtype, p, rid) in self.ext:
            out.append('[ext_resource type="%s" path="%s" id="%s"]' % (rtype, p, rid))
        out.append("")
        for (stype, sid, props) in self.subs:
            out.append('[sub_resource type="%s" id="%s"]' % (stype, sid))
            for k, v in props.items():
                out.append("%s = %s" % (k, v))
            out.append("")
        for head, props in self.nodes:
            out.append(head)
            for k, v in props.items():
                out.append("%s = %s" % (k, v))
            out.append("")
        full = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write("\n".join(out))


# --------------------------------------------------------- shared pieces ---

def time_sprite(sc, name, parent, folder, layer, pos=(0, 0), extra=None):
    props = {"texture": sc.tex("art/%s/%s_midday.png" % (folder, layer)), "centered": "false",
             "position": w2(*pos), "script": sc.script("scripts/time_sprite.gd")}
    for t in TIMES:
        props[t] = sc.tex("art/%s/%s_%s.png" % (folder, layer, t))
    props.update(extra or {})
    return sc.node(name, "Sprite2D", parent, props)


def add_material(sc):
    if not hasattr(sc, "_add_mat"):
        sc._add_mat = sc.sub("CanvasItemMaterial", {"blend_mode": "1"})
    return sc._add_mat


def glow(sc, name, parent, pos, colour, size=1.0, always=False, pulse=0.0, speed=0.5, tex="art/effects/glow.png",
         centered=True, raw=False):
    props = {"material": add_material(sc), "position": (v2 if raw else w2)(*pos), "texture": sc.tex(tex),
             "script": sc.script("scripts/night_glow.gd"), "glow_color": col(*colour)}
    if not centered:
        props["centered"] = "false"
    if size != 1.0:
        props["scale"] = v2(size, size)
    if always:
        props["always_on"] = "true"
    if pulse:
        props["pulse_amount"] = str(pulse)
        props["pulse_speed"] = str(speed)
    return sc.node(name, "Sprite2D", parent, props)


def box_body(sc, name, parent, x0, y0, x1, y1, one_way=False):
    shape = sc.sub("RectangleShape2D", {"size": w2(x1 - x0, y1 - y0)})
    p = sc.node(name, "StaticBody2D", parent, {"position": w2((x0 + x1) / 2, (y0 + y1) / 2)})
    props = {"shape": shape}
    if one_way:
        props["one_way_collision"] = "true"
    sc.node("CollisionShape2D", "CollisionShape2D", p, props)
    return p


def segment_body(sc, name, parent, a, b, one_way=True):
    shape = sc.sub("SegmentShape2D", {"a": w2(*a), "b": w2(*b)})
    p = sc.node(name, "StaticBody2D", parent)
    props = {"shape": shape}
    if one_way:
        props["one_way_collision"] = "true"
    sc.node("CollisionShape2D", "CollisionShape2D", p, props)
    return p


def exit_zone(sc, name, pos, size, target, spawn, door=False, note=None, raw=False):
    V = v2 if raw else w2
    props = {"position": V(*pos), "script": sc.script("scripts/scene_exit.gd"),
             "target_scene": s("res://scenes/areas/%s.tscn" % target), "target_spawn": s(spawn)}
    if door:
        props["needs_interact"] = "true"
    if note:
        props["editor_description"] = s(note)
    p = sc.node(name, "Area2D", ".", props)
    sc.node("CollisionShape2D", "CollisionShape2D", p, {"shape": sc.sub("RectangleShape2D", {"size": V(*size)})})
    if door:
        sc.node("Prompt", "Label", p, {
            "offset_left": "-20.0", "offset_top": "%g" % (-size[1] * (1 if raw else K) / 2 - 44),
            "offset_right": "20.0", "offset_bottom": "%g" % (-size[1] * (1 if raw else K) / 2 - 20),
            "theme_override_font_sizes/font_size": "16",
            "theme_override_colors/font_shadow_color": col(0, 0, 0, 0.7),
            "text": s("E"), "horizontal_alignment": "1"})
    return p


def spawns(sc, points, raw=False):
    sc.node("SpawnPoints", "Node2D", ".", {"editor_description": s(
        "Where the witch appears when arriving. Names must match target_spawn on the exits that lead here.")})
    for name, pos in points.items():
        sc.node(name, "Marker2D", "SpawnPoints", {"position": (v2 if raw else w2)(*pos)})


def hud(sc):
    sc.node("HUD", None, ".", instance=sc.res("PackedScene", "res://scenes/ui/hud.tscn"))


def side_scene(root_name, area_name, size, folder, layers, note, tint=True, fixed_tint=None):
    """Root + parallax backgrounds + the time-tinted World node."""
    sc = Scene(root_name, "Node2D", {
        "editor_description": s(note), "script": None, "area_name": s(area_name), "area_size": w2(*size)})
    sc.nodes[0][1]["script"] = sc.script("scripts/area.gd")
    sc.node("Background", "Node2D", ".", {"editor_description": s(
        "Pictures behind everything. Each one has a version per time of day (see time_sprite.gd). "
        "Parallax2D layers scroll slower than the camera, so they look far away.")})
    for (layer, scroll, repeat, src) in layers:
        p = sc.node(layer.capitalize(), "Parallax2D", "Background", {
            "scroll_scale": v2(*scroll), **({"repeat_size": w2(repeat, 0), "repeat_times": "3"} if repeat else {})})
        if src == "plain":
            sc.node("Picture", "Sprite2D", p, {"texture": sc.tex("art/%s/%s.png" % (folder, layer)), "centered": "false"})
        else:
            time_sprite(sc, "Picture", p, src, layer if src != "backgrounds/sky" else "sky")
    tprops = {"editor_description": s(
        "Everything in here (the witch, props, ground) is tinted for the time of day by time_tint.gd."),
        "script": sc.script("scripts/time_tint.gd")}
    if not tint:
        tprops["follow_time_of_day"] = "false"
        tprops["fixed_tint"] = col(*fixed_tint)
    sc.node("World", "Node2D", ".", tprops)
    return sc


def standard_layers(name, far_repeat=320, mid_repeat=480, mid=True):
    L = [("sky", (0, 0), 0, "backgrounds/sky"), ("far", (0.2, 0.2), far_repeat, "backgrounds/" + name)]
    if mid:
        L.append(("mid", (0.5, 0.5), mid_repeat, "backgrounds/" + name))
    return L


def scenery(sc, folder, layer="near", parent="World/..", pos=(0, 0)):
    # the main scenery picture sits on top of the parallax layers, scrolling 1:1
    time_sprite(sc, "Scenery", "Background", folder, layer, pos)


def player(sc, pos):
    sc.node("Player", None, "World", {"position": w2(*pos)},
            instance=sc.res("PackedScene", "res://scenes/player/player.tscn"))


def ground(sc, y, width, x0=0):
    box_body(sc, "Ground", "World", x0, y, x0 + width, y + 40)


def walls(sc, width, height, left=True, right=True, y0=-200):
    if left:
        box_body(sc, "LeftWall", "World", -20, y0, 0, height)
    if right:
        box_body(sc, "RightWall", "World", width, y0, width + 20, height)


# ----------------------------------------------------------- side scenes ---

def street():
    sc = side_scene("CityStreet", "Pastel Street", (640, 180), "backgrounds/street", standard_layers("street"),
                    "kat's street. Doors: her apartment, the boss arena (dark door) and the manhole down to the sewer.")
    scenery(sc, "backgrounds/street")
    ground(sc, 150, 640)
    player(sc, (146, 150))
    sc.node("Glows", "Node2D", ".", {"editor_description": s("Lamps and windows that glow in the evening and at night.")})
    glow(sc, "ShopWindow1", "Glows", (40, 138), (1, 0.85, 0.55, 0.45), 1.4)
    glow(sc, "ShopWindow2", "Glows", (378, 138), (1, 0.8, 0.6, 0.45), 1.4)
    glow(sc, "HomeDoor", "Glows", (146, 119), (1, 0.85, 0.55, 0.6), 0.6)
    for i, bx in enumerate((195, 855)):
        glow(sc, "LampCone%d" % (i + 1), "Glows", (bx - 64, 161), (1, 0.92, 0.7, 0.45),
             tex="art/effects/light_cone.png", centered=False, raw=True)
        glow(sc, "LampBulb%d" % (i + 1), "Glows", (bx, 160), (1, 0.9, 0.6, 0.8), 0.35, raw=True)
    glow(sc, "ArenaDoorGlow", "Glows", (301, 148), (0.7, 0.4, 1, 0.55), 0.7, always=True, pulse=0.5, speed=0.4)
    exit_zone(sc, "LeftExit", (-4, 90), (8, 400), "overgrown", "Right")
    exit_zone(sc, "RightExit", (644, 90), (8, 400), "alley", "Left")
    exit_zone(sc, "ApartmentDoor", (146, 136), (16, 28), "apartment", "FrontDoor", door=True,
              note="kat's front door.")
    exit_zone(sc, "ArenaDoor", (301, 136), (18, 28), "arena", "Door", door=True)
    exit_zone(sc, "Manhole", (520, 140), (20, 20), "sewer", "Ladder", door=True,
              note="Climb down into the mushroom sewer.")
    spawns(sc, {"Left": (16, 150), "Right": (624, 150), "ApartmentDoor": (146, 150),
                "ArenaDoor": (301, 150), "Manhole": (520, 150)})
    hud(sc)
    sc.write("scenes/areas/street.tscn")


def overgrown():
    sc = side_scene("OvergrownLane", "Overgrown Lane", (480, 180), "backgrounds/overgrown",
                    standard_layers("overgrown"), "A street swallowed by plants. The balcony can be jumped onto.")
    scenery(sc, "backgrounds/overgrown")
    ground(sc, 150, 480)
    box_body(sc, "VineWall", "World", -20, -200, 14, 180)
    box_body(sc, "Balcony", "World", 198, 112, 282, 116, one_way=True)
    walls(sc, 480, 180, left=False, right=False)
    player(sc, (440, 150))
    sc.node("Glows", "Node2D")
    glow(sc, "Shop1", "Glows", (124, 138), (1, 0.85, 0.55, 0.45), 1.4)
    glow(sc, "Shop2", "Glows", (339, 138), (1, 0.85, 0.55, 0.45), 1.4)
    exit_zone(sc, "RightExit", (484, 90), (8, 400), "street", "Left")
    spawns(sc, {"Right": (464, 150)})
    hud(sc)
    sc.write("scenes/areas/overgrown.tscn")


def alley():
    sc = side_scene("FireEscapeAlley", "Fire Escape Alley", (320, 540), "backgrounds/alley",
                    [("sky", (0, 0), 0, "backgrounds/sky"), ("far", (0.2, 0), 320, "backgrounds/alley")],
                    "A tall alley. Walk up the zig-zag fire escape (jump onto each new flight) to reach the rooftops.")
    scenery(sc, "backgrounds/alley")
    ground(sc, 520, 320)
    # stair flights: one-way slopes you can jump up through
    for i, (a, b) in enumerate([((60, 520), (190, 430)), ((296, 422), (166, 320)),
                                ((24, 312), (154, 210)), ((296, 202), (166, 100))]):
        segment_body(sc, "Stairs%d" % (i + 1), "World", a, b)
    for i, (x0, x1, y) in enumerate([(190, 300, 430), (20, 160, 320), (160, 300, 210), (-20, 160, 100)]):
        box_body(sc, "Landing%d" % (i + 1), "World", x0, y, x1, y + 3, one_way=True)
    box_body(sc, "LeftWall", "World", -20, 110, 0, 440)
    box_body(sc, "RightWall", "World", 320, -100, 340, 450)
    player(sc, (16, 520))
    sc.node("Glows", "Node2D")
    for i, (dx, dy) in enumerate([(220, 430), (80, 320), (220, 210), (80, 100)]):
        glow(sc, "DoorLight%d" % (i + 1), "Glows", (dx + 8, dy - 33), (1, 0.85, 0.55, 0.45), 0.5)
    exit_zone(sc, "LeftExit", (-4, 490), (8, 80), "street", "Right")
    exit_zone(sc, "RightExit", (324, 490), (8, 80), "factory", "Left")
    exit_zone(sc, "TopExit", (-4, 70), (8, 80), "rooftops", "Left", note="Off the top landing to the rooftops.")
    spawns(sc, {"Left": (16, 520), "Right": (304, 520), "Top": (16, 100)})
    hud(sc)
    sc.write("scenes/areas/alley.tscn")


def rooftops():
    sc = side_scene("Rooftops", "Rooftops", (640, 180), "backgrounds/rooftops", standard_layers("rooftops"),
                    "Hop across the roofs. Water tanks, plants and a vine-covered shelter.")
    scenery(sc, "backgrounds/rooftops")
    for i, (x, w, y) in enumerate([(0, 150, 130), (150, 150, 112), (300, 120, 136), (420, 220, 118)]):
        box_body(sc, "Roof%d" % (i + 1), "World", x, y, x + w, 240)
    walls(sc, 640, 180, left=False)
    player(sc, (16, 130))
    exit_zone(sc, "LeftExit", (-4, 90), (8, 120), "alley", "Top")
    spawns(sc, {"Left": (16, 130)})
    hud(sc)
    sc.write("scenes/areas/rooftops.tscn")


def factory():
    sc = side_scene("FactoryEdge", "Factory Edge", (480, 180), "backgrounds/factory", standard_layers("factory"),
                    "The industrial edge of town, behind a chain-link fence. Moody at night.")
    scenery(sc, "backgrounds/factory")
    ground(sc, 150, 480)
    walls(sc, 480, 180, left=False)
    player(sc, (16, 150))
    sc.node("Glows", "Node2D")
    glow(sc, "LampCone", "Glows", (197, 91), (1, 0.92, 0.7, 0.55), tex="art/effects/light_cone.png", centered=False,
         raw=True)
    glow(sc, "LampBulb", "Glows", (261, 90), (1, 0.9, 0.6, 0.8), 0.4, raw=True)
    exit_zone(sc, "LeftExit", (-4, 90), (8, 400), "alley", "Right")
    spawns(sc, {"Left": (16, 150)})
    hud(sc)
    sc.write("scenes/areas/factory.tscn")


def apartment():
    sc = Scene("Apartment", "Node2D", {"editor_description": s(
        "kat's little flat. Front door to the street, ladder up to the rooftop garden."), "script": None,
        "area_name": s("Apartment")})
    sc.nodes[0][1]["script"] = sc.script("scripts/area.gd")
    sc.node("Background", "Node2D")
    time_sprite(sc, "Room", "Background", "backgrounds/apartment", "room")
    sc.node("World", "Node2D", ".", {"script": sc.script("scripts/time_tint.gd")})
    ground(sc, 150, 320)
    walls(sc, 320, 180)
    player(sc, (60, 150))
    sc.node("Glows", "Node2D")
    glow(sc, "BedLamp", "Glows", (211, 112), (1, 0.8, 0.5, 0.6), 1.3)
    exit_zone(sc, "FrontDoor", (17, 136), (20, 28), "street", "ApartmentDoor", door=True)
    exit_zone(sc, "RoofLadder", (308, 136), (16, 28), "rooftop_garden", "Door", door=True,
              note="Up the ladder to the rooftop garden.")
    spawns(sc, {"FrontDoor": (24, 150), "RoofLadder": (294, 150)})
    hud(sc)
    sc.write("scenes/areas/apartment.tscn")


def sewer():
    rng = random.Random(4)
    sc = side_scene("MushroomSewer", "Mushroom Sewer", (960, 180), "backgrounds/sewer",
                    [("far", (0.5, 0.5), 480, "plain")],
                    "Under the street. Dark tunnels full of glowing mushrooms. No time of day down here.",
                    tint=False, fixed_tint=(0.62, 0.78, 0.8))
    sc.node("Scenery", "Sprite2D", "Background", {"texture": sc.tex("art/backgrounds/sewer/near.png"), "centered": "false"})
    sc.node("MushroomsBack", "Node2D", "Background", {"editor_description": s(
        "Glowing mushrooms behind the witch. Duplicate one (Ctrl+D) and drag it around to add more.")})
    ground(sc, 150, 960)
    box_body(sc, "Ledge1", "World", 300, 118, 370, 123, one_way=True)
    box_body(sc, "Ledge2", "World", 620, 112, 700, 117, one_way=True)
    walls(sc, 960, 180)
    player(sc, (29, 150))
    sc.node("MushroomsFront", "Node2D")
    colours = {"cyan": (0.5, 0.95, 1.0), "pink": (1.0, 0.5, 0.9), "lime": (0.75, 1.0, 0.4)}
    spots = []
    x = 50
    while x < 950:
        spots.append(("floor", x, 150))
        x += rng.randint(18, 46)
    for lx, lw, ly in [(300, 70, 118), (620, 80, 112)]:
        for k in range(3):
            spots.append(("floor", lx + 10 + k * (lw - 20) // 2, ly))
    for k in range(14):
        spots.append(("ceiling", rng.randint(60, 940), 18))
    for i, (where, mx, my) in enumerate(spots):
        c = rng.choice(list(colours))
        size = rng.choice(["small", "small", "medium", "medium", "big"])
        if where == "ceiling":
            size = rng.choice(["small", "medium"])
        front = where == "floor" and rng.random() < 0.3 and my == 150
        parent = "MushroomsFront" if front else "Background/MushroomsBack"
        props = {"position": w2(mx, my + (6 if front else 0)), "texture": sc.tex("art/sewer/mushroom_%s_%s.png" % (c, size)),
                 "offset": w2(0, -{"small": 6, "medium": 9, "big": 14}[size])}
        if where == "ceiling":
            props["flip_v"] = "true"
            props["offset"] = w2(0, {"small": 6, "medium": 9}[size])
        name = sc.node("Mushroom%d" % (i + 1), "Sprite2D", parent, props)
        r, g, b = colours[c]
        gsize = {"small": 0.6, "medium": 0.9, "big": 1.3}[size]
        glow(sc, "Glow", name, (0, -8 if where != "ceiling" else 8), (r, g, b, 0.45), gsize, always=True,
             pulse=0.35, speed=rng.uniform(0.2, 0.5))
    sc.node("Spores", "CPUParticles2D", ".", {
        "editor_description": s("Little glowing specks floating up from the mushrooms."),
        "position": w2(480, 150), "amount": "120", "lifetime": "7.0", "preprocess": "7.0",
        "emission_shape": "3", "emission_rect_extents": w2(480, 4),
        "direction": v2(0, -1), "spread": "30.0", "gravity": v2(0, -8),
        "initial_velocity_min": "8.0", "initial_velocity_max": "20.0",
        "scale_amount_min": "2.0", "scale_amount_max": "3.0",
        "color": col(0.6, 1, 0.95, 0.7), "material": add_material(sc)})
    exit_zone(sc, "Ladder", (29, 136), (16, 28), "street", "Manhole", door=True, note="Climb back up to the street.")
    spawns(sc, {"Ladder": (29, 150)})
    hud(sc)
    sc.write("scenes/areas/sewer.tscn")


# --------------------------------------------------------- rooftop garden ---

PROPS = json.load(open(os.path.join(HERE, "art_gen", "rooftop_props.json")))
SOLID = {"greenhouse", "stair_hut", "water_tank", "planter_1x3", "planter_3x1", "shed", "bench", "crates",
         "pot_tree", "ac_unit", "birdbath", "lantern"}


def P(gx, gy):
    return (32 + (gx - gy) * 32, (gx + gy) * 16)


def prop_scene(name):
    """scenes/props/rooftop/<name>.tscn: picture + footprint collision."""
    info = PROPS[name]
    w, d = info["footprint"]
    sc = Scene(name.title().replace("_", ""), "StaticBody2D", {"editor_description": s(
        "The origin (cross) is the middle of the footprint on the floor; that is what y-sorting uses.")})
    sc.node("Sprite2D", "Sprite2D", ".", {"texture": sc.tex("art/rooftop/props/%s.png" % name), "centered": "false",
                                          "offset": v2(-info["anchor"][0], -info["anchor"][1])})
    if name in ("lantern", "pot_tree", "birdbath", "pot_1", "pot_2", "pot_3"):
        k = 0.35
        pts = [(0, -16 * k * 2), (32 * k * 2, 0), (0, 16 * k * 2), (-32 * k * 2, 0)]
    else:
        n = (-(w - d) * 16, -(w + d) * 8)
        pts = [n, (n[0] + w * 32, n[1] + w * 16), (n[0] + (w - d) * 32, n[1] + (w + d) * 16),
               (n[0] - d * 32, n[1] + d * 16)]
        pts = [(x * 0.92, y * 0.92) for x, y in pts]
    if name in SOLID or name.startswith("pot_"):
        sc.node("CollisionPolygon2D", "CollisionPolygon2D", ".", {
            "polygon": "PackedVector2Array(%s)" % ", ".join("%g, %g" % p for p in pts)})
    if name == "lantern":
        glow(sc, "Glow", ".", (0, -50), (1, 0.85, 0.5, 0.7), 0.7, pulse=0.15, speed=0.3, raw=True)
    if name == "stair_hut":
        glow(sc, "DoorLamp", ".", (-24, -26), (1, 0.85, 0.55, 0.7), 0.9, raw=True)
    if name == "greenhouse":
        glow(sc, "InsideGlow", ".", (-8, -36), (0.7, 1, 0.6, 0.35), 2.0, pulse=0.1, speed=0.2, raw=True)
    sc.write("scenes/props/rooftop/%s.tscn" % name)


def rooftop_garden():
    N = 40
    rng = random.Random(10)
    KIND = {"grass": 0, "grass2": 1, "grass_flowers": 2, "soil_rows": 3, "soil": 4, "path": 5, "deck": 6, "roof": 7}
    grid = {}
    for y in range(N):
        for x in range(N):
            r = rng.random()
            grid[(x, y)] = "grass_flowers" if r < 0.1 else ("grass2" if r < 0.45 else "grass")

    def fill(x0, y0, x1, y1, kind):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                grid[(x, y)] = kind

    # big rooms of the garden (tile coordinates, inclusive)
    fill(20, 0, 29, 3, "roof")                                   # machinery corner
    fill(11, 11, 18, 18, "deck")                                 # middle deck
    fill(31, 31, 38, 38, "deck")                                 # front lounge
    soil_beds = [(1, 11, 3, 18), (7, 11, 9, 13), (7, 16, 9, 18),          # section (0,1)
                 (30, 1, 33, 3), (30, 6, 38, 8), (35, 1, 38, 3),             # section (3,0)
                 (20, 11, 22, 18), (27, 11, 29, 18),                         # section (2,1)
                 (30, 20, 33, 23), (35, 20, 38, 23), (30, 27, 38, 29)]       # section (3,2)
    for b in soil_beds:
        fill(*b, "soil_rows")
    for k in (4, 5, 24, 25):                                     # stone paths
        for i in range(N):
            if grid[(k, i)] not in ("deck",):
                grid[(k, i)] = "path"
            if grid[(i, k)] not in ("deck",):
                grid[(i, k)] = "path"
    for i in range(N):                                           # roof edge ring
        for (x, y) in [(0, i), (N - 1, i), (i, 0), (i, N - 1)]:
            grid[(x, y)] = "roof"

    data = [0, 0]
    for (x, y), kind in sorted(grid.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        for v in (x, y, 0, KIND[kind], 0, 0):
            data += [v & 0xFF, (v >> 8) & 0xFF]

    sc = Scene("RooftopGarden", "Node2D", {"editor_description": s(
        "The big isometric rooftop garden. 4 x 4 sections of 10 x 10 tiles; the camera slides to the next "
        "section when the witch crosses into it. Paint tiles on World/Ground, drag props from "
        "scenes/props/rooftop into World/Objects."), "script": None, "area_name": s("Rooftop Garden")})
    sc.nodes[0][1]["script"] = sc.script("scripts/rooftop_garden.gd")

    sc.node("Backdrop", "CanvasLayer", ".", {"layer": "-1", "editor_description": s(
        "The sky and city far behind the roof. A CanvasLayer stays put on screen; the script nudges it a little.")})
    sc.node("Holder", "Node2D", "Backdrop")
    time_sprite(sc, "Sky", "Backdrop/Holder", "rooftop", "backdrop", pos=(-50, -40))
    # rename keys: rooftop backdrop files are art/rooftop/backdrop_<time>.png
    sc.node("World", "Node2D", ".", {"script": sc.script("scripts/time_tint.gd"), "editor_description": s(
        "Everything here is tinted for the time of day.")})
    sc.node("RoofBack", "Sprite2D", "World", {"texture": sc.tex("art/rooftop/roof_back.png"), "centered": "false",
                                              "position": v2(-1280, -80)})
    atlas = sc.sub("TileSetAtlasSource", dict(
        [("texture", sc.tex("art/rooftop/tiles.png")), ("texture_region_size", "Vector2i(64, 32)")] +
        [("%d:0/0" % i, "0") for i in range(8)]))
    tileset = sc.sub("TileSet", {"tile_shape": "1", "tile_layout": "5", "tile_size": "Vector2i(64, 32)",
                                 "sources/0": atlas})
    sc.node("Ground", "TileMapLayer", "World", {
        "editor_description": s("Floor tiles. Tiles in the atlas: grass, grass, grass+flowers, soil rows, "
                                "soil, stone path, wood deck, roof concrete."),
        "tile_map_data": "PackedByteArray(%s)" % ", ".join(map(str, data)), "tile_set": tileset})
    sc.node("Objects", "Node2D", "World", {"y_sort_enabled": "true", "editor_description": s(
        "Props and the witch. Y Sort makes things lower on the screen draw in front.")})

    placed = []

    def put(name, x0, y0, label=None):
        w, d = PROPS[name]["footprint"]
        n = P(x0, y0)
        pos = (n[0] + (w - d) * 16, n[1] + (w + d) * 8)
        label = label or "%s_%d" % (name, len(placed) + 1)
        sc.node(label, None, "World/Objects", {"position": v2(*pos)},
                instance=sc.res("PackedScene", "res://scenes/props/rooftop/%s.tscn" % name))
        placed.append((name, x0, y0, w, d))
        return pos

    hut = put("stair_hut", 1, 1, "StairHut")
    put("greenhouse", 12, 1, "Greenhouse")
    put("greenhouse", 12, 31, "Greenhouse2")
    put("water_tank", 22, 1, "WaterTank")
    for i, (x, y) in enumerate([(27, 1), (28, 2), (21, 6)]):
        put("ac_unit", x, y)
    for (x, y) in [(8, 1), (9, 1), (8, 2), (26, 31), (27, 31)]:
        put("crates", x, y)
    for (x, y) in [(6, 3), (16, 6), (6, 16), (26, 6), (6, 26), (16, 26), (26, 16), (26, 26), (36, 26), (26, 36),
                   (36, 6), (16, 36), (36, 16), (3, 6), (6, 36)]:
        put("lantern", x, y)
    put("bench", 13, 13)
    put("bench", 33, 33)
    put("bench", 14, 21)
    put("birdbath", 15, 16)
    put("birdbath", 15, 26)
    for (x, y) in [(17, 12), (12, 17), (32, 37), (37, 32)] + [(21 + 2 * i, 21 + 2 * j) for i in range(4) for j in range(4)
                                                            if (21 + 2 * i, 21 + 2 * j) not in [(23, 23)]]:
        if grid.get((x, y)) != "path":
            put("pot_tree", x, y)
    put("shed", 1, 31, "Shed")
    put("shed", 21, 33, "Shed2")
    for (x, y) in [(8, 29), (10, 29)]:
        put("planter_1x3", x, y)
    for (x, y) in [(1, 21), (1, 27), (11, 7), (15, 7), (31, 11), (31, 15), (35, 11), (35, 15)]:
        put("planter_3x1", x, y)
    for k in range(30):
        x, y = rng.randint(1, 38), rng.randint(1, 38)
        free = grid[(x, y)] in ("grass", "grass2", "grass_flowers") and not any(
            px0 - 1 <= x <= px0 + w and py0 - 1 <= y <= py0 + d for (_, px0, py0, w, d) in placed)
        if free:
            put("pot_%d" % rng.randint(1, 3), x, y)
    # crops on the soil beds (no collision, so they sit directly in Objects)
    crop_for = {0: "sprout", 1: "carrot", 2: "cabbage", 3: "carrot", 4: "cabbage", 5: "sprout", 6: "carrot",
                7: "cabbage", 8: "sprout", 9: "carrot", 10: "cabbage"}
    count = 0
    for bi, (x0, y0, x1, y1) in enumerate(soil_beds):
        kind = crop_for[bi]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x + y) % 2 == 0 or rng.random() < 0.3:
                    continue
                cx, cy = P(x, y)
                count += 1
                info = PROPS["crop_" + kind]
                sc.node("Crop%d" % count, "Sprite2D", "World/Objects", {
                    "position": v2(cx, cy + 16), "texture": sc.tex("art/rooftop/crops/%s.png" % kind),
                    "centered": "false", "offset": v2(-info["anchor"][0], -info["anchor"][1])})
    for k in range(60):   # sunflowers and wildflowers in the meadows
        sx = rng.choice([(30, 10, 38, 19), (10, 20, 19, 29), (1, 33, 9, 38), (30, 10, 38, 10)])
        x, y = rng.randint(sx[0], sx[2]), rng.randint(sx[1], sx[3])
        if grid[(x, y)] not in ("grass", "grass2", "grass_flowers") or any(
                px0 - 1 <= x <= px0 + w and py0 - 1 <= y <= py0 + d for (_, px0, py0, w, d) in placed):
            continue
        kind = "sunflower" if sx[0] == 30 and rng.random() < 0.7 else "flowers"
        cx, cy = P(x, y)
        count += 1
        info = PROPS["crop_" + kind]
        sc.node("Flower%d" % count, "Sprite2D", "World/Objects", {
            "position": v2(cx + rng.randint(-12, 12), cy + 16 + rng.randint(-4, 4)),
            "texture": sc.tex("art/rooftop/crops/%s.png" % kind), "centered": "false",
            "offset": v2(-info["anchor"][0], -info["anchor"][1])})

    # where the witch comes out of the stairwell door
    door = (hut[0] - 24, hut[1] + 36)
    spawn = (door[0] - 24, door[1] + 16)
    sc.node("Player", None, "World/Objects", {"position": v2(*spawn)},
            instance=sc.res("PackedScene", "res://scenes/player/iso_player.tscn"))

    sc.node("RoofFront", "Sprite2D", "World", {"texture": sc.tex("art/rooftop/roof_front.png"), "centered": "false",
                                               "position": v2(-1280, -80), "editor_description": s(
            "The outside walls of the building and the railing. Drawn after Objects so the railing is in front.")})
    sc.node("LitWindows", "Sprite2D", "World/RoofFront", {
        "texture": sc.tex("art/rooftop/roof_front_windows.png"), "centered": "false",
        "script": sc.script("scripts/night_glow.gd"), "glow_color": col(1, 1, 1, 1)})
    edges = sc.node("RoofEdges", "StaticBody2D", "World", {"editor_description": s(
        "Invisible walls along the roof edge, one tile in from the outside.")})
    corners = [P(1, 1), P(39, 1), P(39, 39), P(1, 39)]
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        sc.node("Edge%d" % (i + 1), "CollisionShape2D", edges, {"shape": sc.sub("SegmentShape2D", {
            "a": v2(*a), "b": v2(*b)})})

    sc.node("Camera2D", "Camera2D", ".", {"editor_description": s(
        "Moved by rooftop_garden.gd to the middle of the current section."), "position": v2(32, 160)})
    exit_zone(sc, "Door", (door[0] - 6, door[1] + 4), (28, 20), "apartment", "RoofLadder", door=True,
              note="The stairwell door down to the apartment.", raw=True)
    spawns(sc, {"Door": spawn}, raw=True)
    hud(sc)
    sc.write("scenes/areas/rooftop_garden.tscn")


if __name__ == "__main__":
    if "--i-am-sure" not in sys.argv:
        print(__doc__)
        sys.exit(1)
    for name in PROPS:
        if not name.startswith("crop_"):
            prop_scene(name)
    rooftop_garden()
    apartment()
    street()
    overgrown()
    alley()
    rooftops()
    factory()
    sewer()
    print("scenes written")
