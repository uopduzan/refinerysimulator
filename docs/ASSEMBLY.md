# How the 3D units become a walkable refinery

[MODELS.md](MODELS.md) covers how a unit is made. This page covers what happens after it is delivered.
Nothing on the site is written for one particular unit, so an improved model works as soon as it is dropped in.

## Bringing in new or changed models

1. Put the finished files in `assets/models/`, named after the unit: `cdu.glbz`, `fcc.glbz`, and so on.
2. Run `python3 assets/blender/ladders.py`. It reads the recipes and records where every ladder is.
3. Run `npm run check:models`. It lists each unit's size, ladders, walkable area, and problems.
4. Run `npm run dev` and choose **Tour a complete refinery on foot**.

![The cat cracker stop on the tour](images/tour.png)

![The cat cracker at night](images/on-site-night.png)

## What the game expects from a model

| Agreement | Value | Checked |
| --- | --- | --- |
| One blueprint tile | 8 m | yes, by the slab size |
| Pipe connections | Edge of the slab, 2.56 m up, middle of their tile | yes, every connection of every unit |
| Slab | Inside the unit's tiles, bottom at ground level | yes |
| Detail levels | Three, each simpler than the last | yes |
| Ladders | Drawn with `Kit.ladder`, with floor at both ends | reported, does not fail |

## What the game does with it

- **Walking.** Each model is turned into a grid of small cells, 12 cm across and 10 cm high. Floors, stairs,
  handrails, and vessels all come from that grid. Nobody has to draw collision shapes by hand.
- **Ladders.** The game finds a clear place to stand at the top and bottom by itself.
- **Falls.** Walking stops at a drop of more than 0.6 m. Jumping does not, except that you cannot jump a handrail.
- **Pipes.** Each line starts at the model's flange, narrows, drops to a valve at hand height, then climbs to the
  overhead rack.
- **Detail.** Near units use the full model and distant ones the simpler versions. The quality setting moves the distances.
- **Running state.** Fans, furnace glow, vapor, the flare, and the tank roof follow the simulation.
- **Construction.** The drones print the delivered model.

## The tour

`src/field/tour.ts` follows the oil from the crude terminal through every type of unit once: 14 stops. Each stop
explains the unit and lists what flows in and out right now, and the pipes that carry it glow.
Controls: N next, B back, G go there now, H end the tour, C first or third person.

## Open points in the finished units

123 of 138 ladders work. For the next pass over the models. `npm run check:models` prints this list with heights.
Positions are metres from the middle of the unit, east then south:

| Unit | What to look at |
| --- | --- |
| Crude unit | The ladder at -9.7, 16.5 starts 17.2 m up, where nothing leads to it |
| Reformer | The ladders at -11.5, -2.7, and 6.1 (all -6.3 south) start 15.6 m up with no floor to stand on |
| Vacuum unit | The ladder at -7.2, 7.2 starts 16.8 m up with no floor to stand on |
| Hydrotreater | The ladders at 9.5, -1.2 (8.6 m) and 12.6, -1.4 (15.4 m) cannot be reached |
| Hydrogen plant | The ladder at -3.3, -0.3 (6.5 m) cannot be reached |
| Sulfur plant | The ladder at 9.0, -6.2 (0.9 m) cannot be reached |
| Gas plant | On the two tall columns, platforms are too cramped to pass from one ladder to the next: above 16.5 m on the left one, above 9 m on the middle one |

## Moving to Unreal

The shapes, ladder positions, pipe rules, and tour order carry over. The surfaces do not: rust, cladding seams, and
grating are calculated in a custom WebGL shader, so they need to be rebuilt as Unreal materials.
