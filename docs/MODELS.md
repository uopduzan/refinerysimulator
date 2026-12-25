# Detailed 3D units

![The crude unit in the game](images/crude-unit.png)

The look we want is a game first and realistic second: high definition, with real equipment in believable
places, and still easy to read from above. Triangle counts follow from that. A big unit such as the
crude unit uses about 150,000; a tank or a dock needs far fewer.

## How a unit is made

1. **A Python recipe** places parts: `assets/blender/units/cdu.py`. One tile is 8 m, so sizes are real metres.
2. **The parts kit** builds them: `assets/blender/kit.py` has vessels, platforms, ladders, stairs, pipes with
   elbows, flanges, valves, pumps, exchangers, air coolers, and steelwork.
3. **Blender** computes soft contact shadows for every vertex: `assets/blender/build.py`.
4. **Compression** writes the file the game loads: `assets/models/cdu.glb`.
5. **The shader** adds surfaces: `src/render/hero.ts`. Rust, dirt, rain streaks, sheet seams, grating, wet
   concrete, and night lighting are all calculated, so there are no texture files.

```bash
pip install bpy numpy
```

```bash
python assets/blender/build.py cdu && npm run models
```

Add `--count` for triangle counts only, or `--blend` to save a file you can open in Blender.

## Detail levels

Each model holds three versions. The game picks one from the zoom.

| Crude unit | Triangles | Used when one tile covers |
|---|---|---|
| Close | 152,429 | more than 62 pixels |
| Medium | 61,180 | 30 to 62 pixels |
| Far | 22,034 | less than 30 pixels |

## Adding a unit

- Write `units/<type>.py` with a `build(lod)` function, using the same type name as `src/sim/units.ts`.
- End each connection at the edge of the slab, 2.56 m up, in the middle of its tile. The game's pipes meet it there.
- Keep tall equipment to the north and small equipment to the south, because the camera looks from the south.
- Add the file to `FILES` in `src/render/hero.ts`.

## Not checked

Frame rate on a real graphics card. This was built on a machine without one.

The proportions follow typical real equipment. No specific plant or existing 3D model was copied.
