# Prototype notes

The prototype exists to answer one question: **is it fun to build and tune a refinery from above?**

The first version is frozen in [`prototypes/blueprint-v1`](../prototypes/blueprint-v1). This page describes the
current version.

## What the first playtest changed

| Feedback | Change |
|---|---|
| It was unclear what to do in the first two minutes | A "Do this next" box, with the right button and arrows lit in green |
| Walk around in the refinery | Tab switches between the blueprint and the full-size site |
| Pipes should become overhead racks | Each blueprint line is drawn on a steel rack, with drops and valves |

| New units should take a few minutes, with a high-tech animation | Drones print each unit from a hologram |
| Leaks and valves are good reasons to walk; sampling is not | Leaks and stuck valves to fix on site. The lab reports by itself |
| Low-end to high-end computers | Auto, Low, Medium, and High quality in the menu |

While testing the guide, we found that a pipe could block a new unit's connection point. Pipes now
move out of the way when you build.

## On site

Walk, run, jump, and climb any ladder to its platforms. Look at a unit or pipe to see its status, and press E
to open the same controls as the blueprint. X-ray view works here too.

![Drones printing a crude unit](images/construction.png)

**Trouble.** Starting after the first goal, a running pipe sometimes leaks or a valve sticks. A leak loses 10% of
the line's flow and costs $40k a day in fines. A stuck valve cuts the line to under a third. Furnaces go out
and feed pumps stop. Choose "Fix it on site" and hold E when you reach it, or send a crew for $60k, which takes
half a day. [PEOPLE.md](PEOPLE.md) lists every job. The menu has drills to practice them. A leak left for about a
day catches fire, and overworked units can burn and explode. See [DISASTERS.md](DISASTERS.md).

![A leaking line](images/leak.png)

**The rest of the plant.** Roads, buildings, storage tanks, trucks, workers, a jetty, and countryside fill in around
whatever you build. You can drive, spray water, and use the control room. See [SITE.md](SITE.md).

![The control room at night](images/site-control-room.jpg)

Missing for now: building on site, lighting furnaces, and pumps.

## The first twenty minutes

| Goal | What it teaches | Unlocks |
|---|---|---|
| Process your first crude | One crude makes many products, and each needs somewhere to go | |
| Sell 25 kb of jet fuel | Cut points and specifications | Reformer, blender |
| Sell 25 kb of Gasoline 87 | Octane and blending | Hydrotreater, sulfur plant, gas plant, hydrogen plant |
| Sell 30 kb of Road diesel | Hydrogen links units together | Vacuum unit, cat cracker |
| Crack 40 kb of gas oil | Turning residue into gasoline; overflow pipes | Alkylation unit |
| Earn $500k in a day | Putting it together with cheap heavy crude | |

An automated playthrough with the real starting cash finishes the first five goals in about 18 game
days, which is about 18 minutes at normal speed. It includes construction time but no leaks, and it never hesitates, so a person will take longer.
The sixth goal is not covered by that test.

kb means thousand barrels.

## Rules worth knowing

- **Back-pressure.** Units stop when an output is full. A stopped unit traces the jam to its cause
  and offers a button that takes you there.
- **Overflow pipes** carry only what the other pipes on that output cannot take.
- **Docks grade themselves.** They sell as the best product the stream qualifies for, until you pick one.
  Off-spec product sells as slop at a large discount.
- **Pipes** cost $2k per tile and are refunded in full, so rearranging is cheap. They may cross.
- **Prices** drift, and selling a lot of one product lowers its price by up to 25%.
- **Contracts** pay a bonus for a set volume by a deadline.

## Economics

Average operating profit after start-up, in $k per day, for the three example plants:

| Plant | Light sweet | Medium sour | Heavy sour |
|---|---|---|---|
| Topping | +150 | loses | loses |
| Simple | +227 | loses | loses |
| Complex | +346 | +465 | +534 |

The pattern matches the reference book: simple plants need light crude, and complex plants earn
most from heavy crude. Tests check the main parts of this pattern. These exact figures will move as we tune.

## What is tested

- Worked problems from the reference book: cut points and gasoline blending
- Mass balance in units and across a whole plant
- The same seed gives the same result, including after saving and loading
- Economics follow the pattern above
- The first five goals can be reached from the starting cash
- Following only the guide's hints completes the first goal
- Every unit has a full-size version, and the crude column can be climbed up and down
- Units do nothing until built, leaks cost money, stuck valves choke a line, and repairs restore both
- Neglected leaks and overwork warn before they burn, fires spread only to close neighbors, and damage must be repaired
- In a real browser, a fire is put out by hand and by the crew, an unattended one explodes, and drones rebuild the unit
- Two copies of the plant stay identical when given the same commands
- In a real browser, construction finishes, a leak and a valve are fixed by holding E, and each quality level runs
- Every delivered 3D model fits its slab, meets its pipes, and can be walked on
- In a real browser, the guided tour visits all 14 types of unit
- In a real browser, key presses walk, climb, open controls, and return to the blueprint
- In a real browser, mouse clicks build and pipe a plant that completes the first goal

Not tested: how the sound sounds, frame rate on a real graphics card, Firefox and Safari, touch screens, and whether it is fun.

## Simplified for now

- Hydrogen is bought from a hydrogen plant at a flat price
- Units do not wear out with age. The reformer's catalyst does, and overwork builds stress
- Sound is generated noise, not recordings
- There is no networking yet
- All 14 units have detailed Blender models. Pipes are still simple shapes built in code

## Questions for a playtest

1. Did you know what to do in the first two minutes?
2. Was there a moment when you wanted "just one more" change?
3. Did choosing where each pipe connects feel good, or did you want to lay the pipes yourself?
4. Was one day per minute too slow, too fast, or right?
5. When something went wrong, could you tell why?
6. Did you go to the site because you wanted to, or did you always send a crew?
7. Was construction time exciting, or just waiting?

## Ideas to expand it

Roughly in the order I would try them.

1. **Heat and utilities.** Steam and fuel gas networks shared by all units, like power in Factorio.
2. **Maintenance and fouling.** Exchangers foul, catalysts age, and planned shutdowns compete with contracts.
3. **Coker and hydrocracker.** Two different answers to the heaviest residue.
4. **Seasons and rules.** Summer gasoline limits vapor pressure, winter lifts heating oil, and sulfur limits tighten.
5. **Crude by ship.** Cargoes arrive in batches, so tank farms matter and crude choice is a commitment.
6. **Automation.** Controllers that hold octane or sulfur at a target, so experts can tune whole plants.
7. **More safety.** Pressure relief and planned inspections. Fires, explosions, and spacing are built.
8. **Challenge maps.** Tight sites, old plants to repair, or one strange crude.
