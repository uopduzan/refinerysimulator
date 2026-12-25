# The site around the units

Everything on the walkable site that is not one of the 14 units: roads, buildings, storage tanks, vehicles, people,
trees, water, and the horizon. The blueprint view does not show any of it.

![The filled site](images/site-overview.jpg)

## How the site fills in

`src/field/layout.ts` works the whole site out from what the player has built. Nothing is saved, and the same plant
always gives the same site.

1. A fence goes round the units with a few tiles to spare. It moves out in steps of eight tiles.
2. A ring road, avenues, and a road to each unit. Roads may cross a straight pipe rack, never run along it.
3. Support buildings first (control room, substation, cooling tower, office, fire station), then the 31 pieces of
   process equipment beside the units they serve, then storage tanks and yards.
4. Small things in the gaps: skids, shelters, scaffolds, signs, hydrants, street lights.
5. Trees outside the fence.

When something new is built, whatever was in the way disappears and most of the rest stays put. All of this is free
scenery for now. It does not affect the economy.

## Things you can use

| Thing | What it does |
|---|---|
| Orange pickup, fire engine, forklift | E to drive. They are parked near where you arrive |
| Firewater monitors (red nozzles) | E to spray, look around to aim. Puts out fires in reach |
| Pumps and burner panels beside units | Where feed pumps are started and furnaces lit. See [PEOPLE.md](PEOPLE.md) |
| Control room | Walk in. The wall shows live status of every unit. E at a desk opens the blueprint |
| Jetty | Walk out to the moored tanker |
| Storage tanks, spheres, cooling towers | Climb the stairs |
| Anything large | Look at it for its name and what it is for |

![The jetty](images/site-jetty.jpg)

Trucks keep to the road and stop for you. The gate lifts when something comes close.

## Making and changing assets

50 assets, plus 31 pieces of process equipment, built in code with the same parts kit as the units. Needs Python with `bpy` and `numpy`.

```bash
python3 assets/blender/scenery.py
```

```bash
npm run scenery
```

Add names after either command to do only those (`npm run scenery -- sphere`). Recipes are in
`assets/blender/scenery_kit`: `yard.py` (tanks and buildings), `small.py` (roadside things, pump set, and burner panel), and `land.py`
(trees, rocks, ship, jetty, power line). `assets/scenery.json` holds sizes and ladders and is written by the build.

| Code | Job |
|---|---|
| `layout.ts` | Decides what goes where |
| `ground.ts` | Land, shore, water, road surface, and grass |
| `scenery.ts` | Draws the assets in groups and gives them shapes to bump into |
| `traffic.ts` | Trucks, people, and vehicles you drive |
| `interact.ts` | Control room wall, water spray, and gate |

## Cost to draw

Each asset has three detail levels, and all copies of one asset are drawn together. The game's own code takes about
0.5 ms a frame in the full tour plant. Drawing was measured only on a machine without a graphics card, where a frame
costs a little under twice what it did before the site was filled. Low quality removes shadows and grass blades and
shows less at a distance. Loading or rebuilding the full site takes about half a second to a second there.

## Known limits

- A unit completely walled in by pipes gets no road. You can still walk to it
- The hills, far shore, and distant plants cannot be reached
