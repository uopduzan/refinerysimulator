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

## Open points in the first delivery

114 of 123 ladders work. For the next pass over the models. Positions are metres from the middle of the unit,
east then south:

| Unit | What to look at |
| --- | --- |
| Crude unit | The ladder at -9.7, 16.5 starts 17.2 m up, where nothing leads to it |
| Reformer | The ladders at -13.4, -4.6, and 4.2 (all -3.5 south) start 15.1 m up with no floor to stand on |
| Vacuum unit | The ladder at -9.8, 8.0 starts 16.4 m up with no floor to stand on |
| Cat cracker | The ladders at 1.1, 3.3 (24.0 m) and -2.3, 3.3 (30.4 m) cannot be reached |
| Alkylation | The ladder at 6.8, -2.9 has no floor at its top (33.0 m), so the next one at 9.2, -2.9 cannot be reached |
| Blender | Reaches 1.4 m past the north edge of its slab, so it can touch pipes or a unit next door |

## Moving to Unreal

The shapes, ladder positions, pipe rules, and tour order carry over. The surfaces do not: rust, cladding seams, and
grating are calculated in a custom WebGL shader, so they need to be rebuilt as Unreal materials.
