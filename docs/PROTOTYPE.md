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

While testing the guide, we found that a pipe could block a new unit's connection point. Pipes now
move out of the way when you build.

## On site

Walk, run, jump, and climb any ladder to its platforms. Look at a unit or pipe to see its status, and press E
to open the same controls as the blueprint. X-ray view works here too.

Missing for now: building on site, working hand valves, other people, sound, roads and buildings, and
any task that needs you there.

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
days, which is about 18 minutes at normal speed. It builds instantly, so a person will take longer.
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
- In a real browser, key presses walk, climb, open controls, and return to the blueprint
- In a real browser, mouse clicks build and pipe a plant that completes the first goal

Not tested: frame rate on a real graphics card, Firefox and Safari, touch screens, and whether it is fun.

## Simplified for now

- Hydrogen is bought from a hydrogen plant at a flat price
- Building is instant
- Units do not wear out, except the reformer's catalyst
- Models are assembled from simple shapes in code, not made by an artist
- No sound

## Questions for a playtest

1. Did you know what to do in the first two minutes?
2. Was there a moment when you wanted "just one more" change?
3. Did choosing where each pipe connects feel good, or did you want to lay the pipes yourself?
4. Was one day per minute too slow, too fast, or right?
5. When something went wrong, could you tell why?

## Ideas to expand it

Roughly in the order I would try them.

1. **Heat and utilities.** Steam and fuel gas networks shared by all units, like power in Factorio.
2. **Maintenance and fouling.** Exchangers foul, catalysts age, and planned shutdowns compete with contracts.
3. **Coker and hydrocracker.** Two different answers to the heaviest residue.
4. **Seasons and rules.** Summer gasoline limits vapor pressure, winter lifts heating oil, and sulfur limits tighten.
5. **Crude by ship.** Cargoes arrive in batches, so tank farms matter and crude choice is a commitment.
6. **Automation.** Controllers that hold octane or sulfur at a target, so experts can tune whole plants.
7. **Safety and incidents.** Pressure, leaks, and spacing between units, with clear warnings first.
8. **Challenge maps.** Tight sites, old plants to repair, or one strange crude.
