"""Makes all the placeholder pixel art for the city, rooftop garden and sewer.

You do NOT need to run this to play the game: the PNGs it makes are already
in the art/ folder. It is here so the placeholder art can be re-made or
tweaked. When you draw your own art, just save your PNG over the old one
(same name, same size is easiest) and Godot will pick it up.

Run it from the project folder (needs Python 3 with Pillow and numpy):
    python3 tools/make_placeholder_art.py
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "art_gen"))

import city  # noqa: E402
import iso  # noqa: E402
import sewer  # noqa: E402
import witch  # noqa: E402
from pix import TIMES, grade, new, paste, sky, with_emission  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "art")


def save(img, *parts):
    path = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    return path


def city_scenes():
    for t in TIMES:
        save(sky(640, 360, t, random.Random(2)), "backgrounds", "sky", "sky_%s.png" % t)
    for name in ["street", "overgrown", "alley", "rooftops", "factory"]:
        layers = getattr(city, "scene_" + name)(random.Random(sum(map(ord, name))))
        for layer, (base, emis, depth) in layers.items():
            for t in TIMES:
                save(with_emission(base, emis, t, depth), "backgrounds", name, "%s_%s.png" % (layer, t))
    for t in TIMES:
        save(city.apartment_room(t, random.Random(5)), "backgrounds", "apartment", "room_%s.png" % t)


def sewer_scene():
    layers = sewer.scene_sewer(random.Random(6))
    for layer, (base, emis) in layers.items():
        img = base.copy()
        img.alpha_composite(emis)
        save(img, "backgrounds", "sewer", "%s.png" % layer)
    for colour in sewer.MUSH_COLOURS:
        for i, size in enumerate(["small", "medium", "big"]):
            save(sewer.mushroom(size, colour, i * 7 + len(colour)), "sewer", "mushroom_%s_%s.png" % (colour, size))
    save(sewer.glow_texture(), "effects", "glow.png")
    save(sewer.cone_texture(), "effects", "light_cone.png")


def rooftop():
    save(iso.tile_atlas(), "rooftop", "tiles.png")
    save(iso.roof_back(), "rooftop", "roof_back.png")
    front, front_e = iso.roof_front(random.Random(9))
    save(front, "rooftop", "roof_front.png")
    save(front_e, "rooftop", "roof_front_windows.png")
    for t in TIMES:
        save(iso.iso_backdrop(t, random.Random(1)), "rooftop", "backdrop_%s.png" % t)
    anchors = {}
    makers = [iso.greenhouse, iso.stair_hut, iso.water_tank_iso, lambda: iso.planter(1, 3),
              lambda: iso.planter(3, 1), iso.shed, iso.bench, iso.crate_stack, iso.pot_tree,
              lambda: iso.pot_small(1), lambda: iso.pot_small(2), lambda: iso.pot_small(3),
              iso.lantern, iso.ac_box, iso.birdbath]
    for make in makers:
        img, anchor, foot, name = make()
        if isinstance(anchor, iso.Box):
            anchor = anchor.anchor()
        save(img, "rooftop", "props", name + ".png")
        anchors[name] = {"anchor": [round(anchor[0]), round(anchor[1])], "footprint": list(foot),
                         "size": [img.width, img.height]}
    for name, (img, anchor) in iso.crops().items():
        save(img, "rooftop", "crops", name + ".png")
        anchors["crop_" + name] = {"anchor": list(anchor), "footprint": [0, 0], "size": [img.width, img.height]}
    with open(os.path.join(os.path.dirname(__file__), "art_gen", "rooftop_props.json"), "w") as f:
        json.dump(anchors, f, indent=1)


if __name__ == "__main__":
    save(witch.sheet(), "player", "witch_placeholder.png")
    city_scenes()
    sewer_scene()
    rooftop()
    print("done")
