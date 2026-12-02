# Swapping in your own art

All the city, rooftop and sewer pictures here are placeholders made by
`tools/make_placeholder_art.py`. To use your own, save your PNG over the old
file with the same name. Keeping the same size is easiest, because the
collision (floors, walls, stairs) in the scenes was lined up with these pictures.

- `backgrounds/<area>/<layer>_<time>.png`: one picture per time of day
  (morning, midday, evening, night). `near` is the scenery right behind the
  witch, `mid` and `far` scroll slower to look far away, and `sky/` is shared.
  Only have one version? In Godot, click the picture's node, put your PNG in
  "Texture" and clear the four time slots: it is tinted for you instead.
- `rooftop/tiles.png`: the floor tiles for the rooftop garden, 32 x 16 each,
  in this order: grass, grass, grass with flowers, soil rows, soil, stone path,
  wood deck, roof concrete.
- `rooftop/props/`: greenhouse, stairwell hut, water tank, planters and so on.
  Each one has a scene in `scenes/props/rooftop/` you can drag into the garden.
- `rooftop/crops/`: small plants placed on the soil beds.
- `sewer/mushroom_<colour>_<size>.png`: the glowing mushrooms.
- `effects/glow.png` and `light_cone.png`: white glows, coloured in the scenes.
