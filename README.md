# Seed Witch

A little witch gets expelled from her rural witch community and moves into her
first city apartment, which has a tiny outdoor garden. Explore the city, find
seeds, grow them, and harvest them for magic powers.

Made with **Godot 4** (GDScript), as a 2D pixel-art side-scroller.

## How to open it

1. Install Godot 4 (the **standard** version, not ".NET") from
   <https://godotengine.org/download>. This project was set up with Godot 4.5.
   Godot is a single program you unzip and run; there's no installer.
2. Download this project (green **Code** button > **Download ZIP**, or `git clone`).
3. Open Godot. In the Project Manager click **Import**, choose this folder's
   `project.godot` file, then **Import & Edit**.
4. Press **F5** (or the ▶ Play button, top right) to play.

The first time you open it Godot spends a few seconds "importing" the art. That's normal.

## Controls

| Action   | Keys              |
|----------|-------------------|
| Walk     | A / D or ← / →    |
| Jump     | Space             |
| Use door | E, W or ↑         |

Change these in **Project > Project Settings > Input Map**.

## What's in here so far

- **Pixel-perfect setup.** The game is drawn at 320x180 and scaled up by whole
  numbers (4x = 1280x720 window), with nearest-neighbour filtering so pixels
  stay sharp. (Project Settings > Display > Window, and Rendering > Textures.)
- **The witch** walks, jumps, and plays idle/walk animations.
- **Four areas:** Apartment Garden ↔ City Street ↔ City Park. Walk off the edge
  of the screen to go to the next area. On the street there's a dark door:
  stand in front of it and press **E** to enter the (empty) **Boss Arena**.

## Folder guide

```
art/player/            Witch sprite sheet + the animation setup (witch_frames.tres)
scenes/player/         The witch: player.tscn (scene) and player.gd (movement code)
scenes/areas/          One scene per area: garden, street, park, arena
scripts/area.gd        Put on every area: places the witch at the right spawn point
scripts/scene_exit.gd  Screen edges and doors that lead to another area
scripts/autoload/      SceneChanger: fades out, loads the next area, fades in
tests/smoke_test.gd    Automatic check that all the areas connect
```

## Swapping in your own art

### The witch

The placeholder is `art/player/witch_placeholder.png`: one row of **6 frames,
each 16x24 pixels**. Frames 1-2 are *idle*, frames 3-6 are *walk*. She faces right
(the code flips her to face left).

- **Easiest:** draw your sheet with the same layout and save it over
  `witch_placeholder.png`. Done.
- **Different size or more frames:** put your PNG in `art/player/`, then
  double-click `art/player/witch_frames.tres` to open the **SpriteFrames**
  panel at the bottom of the editor. For each animation (`idle`, `walk`), delete
  the old frames and click the grid icon (**Add frames from sprite sheet**) to
  pick frames from your image. You can add more animations here later (like
  `jump` or `cast`) and play them from `player.gd`.
- If your witch is taller or wider, open `scenes/player/player.tscn` and adjust
  the `AnimatedSprite2D` position (so her feet touch the ground) and the
  `CollisionShape2D` size.

**Outfits for power levels (later):** make one SpriteFrames file per outfit
(e.g. `witch_frames_lv2.tres`) and swap `sprite.sprite_frames` in code when she levels up.

### Backgrounds and scenery

Each area's scenery is made of plain coloured rectangles under the `Decor` node,
plus `Background` and `Ground/Look`. Delete those and drag your PNGs into the
scene (they become `Sprite2D` nodes). A full-screen background image should be
320x180. Keep the `Ground` collision shape where the floor is in your art.

## Making a new area

1. Duplicate an existing area in the FileSystem panel (right click > Duplicate),
   e.g. `park.tscn` → `market.tscn`.
2. Set its `area_name` in the Inspector (click the root node).
3. Hook up exits. Click `LeftExit` / `RightExit` (or a door) and set:
   - **Target Scene**: the area it leads to.
   - **Target Spawn**: the name of a `Marker2D` under that area's `SpawnPoints`.
   An edge with no neighbour should be a wall (`StaticBody2D`) instead of an exit.
4. In the area you're coming *from*, point its exit at the new scene, and add a
   matching spawn point.

Spawn points are named after where you arrive: walking off the street's right
edge lands you at the park's `Left` spawn.

## Checking everything still connects (optional)

From a terminal in this folder:

```
godot --headless -s tests/smoke_test.gd
```

It walks the witch through every exit and door and prints `ALL GOOD` if they work.
(`godot` here means the path to your Godot program.)

## Next steps

- Seeds, pots, growing and harvesting
- Powers and outfits that change with power level
- NPCs with dialogue choices
- Enemies and a real boss in the arena
