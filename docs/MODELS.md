# Detailed 3D units

![All 14 units](images/all-units.png)

The look we want is a game first and realistic second: high definition, with real equipment in believable
places, and still easy to read from above. Triangle counts follow from that. A big unit such as the
crude unit uses about 150,000; a tank or a dock needs far fewer.

## How a unit is made

1. **A Python recipe** places parts, one file per unit in `assets/blender/units/`. One tile is 8 m, so sizes are real metres.
   Shared assemblies are in `common.py`. The dock and blender also borrow parts from `terminal.py`, the vacuum unit from
   `reformer.py`, the sulfur plant from `h2plant.py`, and the hydrotreater and alkylation unit from `gasplant.py`.
   Rebuild the borrowers when you change those.
2. **The parts kit** builds them: `assets/blender/kit.py` has vessels, platforms, ladders, stairs, pipes with
   elbows, flanges, valves, pumps, exchangers, air coolers, and steelwork.
3. **Blender** computes soft contact shadows for every vertex: `assets/blender/build.py`.
4. **Compression** writes the file the game loads: `assets/models/cdu.glbz`. All 14 together are about 10 MB.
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

Close is used when one tile covers more than 62 pixels, medium from 30 to 62, and far below 30.

| Triangles | Close | Medium | Far |
|---|---|---|---|
| Crude terminal | 59,539 | 28,952 | 11,316 |
| Crude unit | 153,229 | 61,610 | 22,182 |
| Sales dock | 66,177 | 32,322 | 12,943 |
| Tank | 24,925 | 10,961 | 3,860 |
| Flare | 37,367 | 15,781 | 6,582 |
| Reformer | 152,448 | 65,492 | 26,827 |
| Blender | 84,212 | 36,408 | 15,931 |
| Hydrotreater | 121,680 | 52,100 | 20,871 |
| Hydrogen plant | 119,795 | 46,923 | 18,940 |
| Sulfur plant | 82,207 | 31,064 | 13,507 |
| Gas plant | 114,556 | 49,187 | 18,837 |
| Vacuum unit | 112,197 | 45,077 | 18,016 |
| Cat cracker | 167,084 | 70,831 | 31,788 |
| Alkylation unit | 127,972 | 53,464 | 20,503 |

## Equipment between the units

![All 31 pieces](images/equipment.jpg)

A real refinery has far more on the ground than its named units. `assets/blender/scenery_kit/process.py` holds 31 extra pieces:
desalter, separators, treaters, strippers, a coker, compressors, pump rows, boilers, power, air, nitrogen, and water. The player
does not operate them. `src/field/equipment.ts` says what each one does, how much ground it needs, which units it belongs beside,
how many look right in one plant, and which matter most, so the site planner can place them.

- Build: `python assets/blender/scenery.py <names>`, then `npm run scenery -- <names>`.
- Ground is a multiple of 8 m and the front faces south.
- Lines that leave a piece go underground through a concrete sleeve, so it looks complete wherever it stands.
- They use the same parts as the units (`column`, `vessel`, `pumpset`, and others in `units/gasplant.py`), so a fix there reaches both.
- `assets/compress.mjs` also removes detail too small to see from them (1.2 cm close up), because many stand on the site at once.
  After that they have 1,800 to 49,000 triangles close up and at most 3,500 far away. All 31 together are 3.7 MB.

## Adding a unit

- Write `units/<type>.py` with a `build(lod)` function, using the same type name as `src/sim/units.ts`.
- End each connection at the edge of the slab, 2.56 m up, in the middle of its tile. The game's pipes meet it there.
- Keep tall equipment to the north and small equipment to the south, because the camera looks from the south.
- Run the two commands above. The game picks up every file in `assets/models/` by itself.
- Check it with `npm run build:viewer`, then `node tests/browser/viewer.mjs <folder> <type>`. `viewer-fly.mjs` in the same folder checks the free camera (`desktop`, `phone`, or `all`).
- The viewer shows the units and the equipment. Its page loads each model from `dist-viewer/models/` when it is chosen, so put the whole `dist-viewer` folder online, not only the page.

## Not checked

Frame rate on a real graphics card. This was built on a machine without one.

The proportions follow typical real equipment. No specific plant or existing 3D model was copied.
