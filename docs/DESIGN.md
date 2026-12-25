# Refinery Simulator: design and technical plan

Status: a playable browser prototype exists, with two linked views: a blueprint you build in, and a
full-size plant you walk through.

**Target:** the players who love Factorio and Satisfactory, in a game only about oil refining, with
better graphics than Satisfactory. Anyone should be able to start; experts should find real depth.

- [PROTOTYPE.md](PROTOTYPE.md): what is built, how it plays, how it was tested, and what to try next
- [DOMAIN.md](DOMAIN.md): the refining facts and numbers behind the game

## 1. The game in one paragraph

You run an oil refinery. You choose which crude to buy, set how each unit runs, blend
the results into fuels that must pass a specification, and sell them. You start with an empty
site, place units on a grid, and pipe them together. A small, barely profitable plant grows into a
complex one. It is a live 3D site seen from above: flares light, tank roofs rise and fall, and
every pipe shows what is moving through it.

**The promise:** every number on screen has a cause you can find and change.

## 2. What makes it fun

The reference books describe a set of real trade-offs that already work as game decisions.

| Decision | The pull in each direction |
|---|---|
| Which crude to buy | Heavy, sour crude is cheap, but only pays if you own the units to convert and clean it |
| Where to set cut points | Moving a cut trades naphtha for jet or diesel, and changes the quality of both |
| How hard to run the reformer | More octane means less product, and faster catalyst decline |
| Cat cracker temperature | More conversion, until gas production takes off at gasoline's expense |
| What to put in gasoline | Butane is cheap volume but raises vapor pressure; alkylate fixes octane but is scarce |
| When to shut down for maintenance | Lost income now, or declining yields and a breakdown later |
| What to build next | Each unit removes one bottleneck and exposes another |

Units also depend on each other. The reformer makes the hydrogen that the hydrotreaters
consume, so a reformer trip can put diesel off-spec. These chains are the heart of the game.

### Loops

- **Minute to minute:** watch the plant, adjust setpoints, respond to alarms, keep products on spec.
- **Each game month:** buy crude, choose an operating mode, fill contracts, schedule maintenance.
- **Whole campaign:** simple refinery, then complex, then very complex.

### Campaign

| Stage | New units | New problem |
|---|---|---|
| 1. Topping plant | Desalter, crude column, tanks | Cut points, crude choice |
| 2. Simple refinery | Naphtha and diesel hydrotreaters, reformer, gasoline blender, sulfur plant | Octane, hydrogen, sulfur |
| 3. Complex refinery | Vacuum flasher, cat cracker, alkylation, gas plant | Converting heavy oil, catalyst, gas handling |
| 4. Very complex refinery | Delayed coker, hydrocracker, hydrogen plant | Cheap heavy crude, no leftover residue |

### Failure

Mistakes should escalate in a readable order: drift, alarm, off-spec product, unit trip, flaring,
then damage. The player should always have been able to see it coming. Accidents are treated
seriously, as consequences to prevent and not as spectacle to trigger.

## 3. What "realistic" means here

**Simulated properly**
- Crude as about 30 boiling-range slices, each with density, sulfur, and quality properties
- Mass balance by **weight** in every unit. Volume gain from cracking then appears by itself
- Imperfect separation, so neighbouring products overlap
- Catalyst ageing, coke build-up, heat-exchanger fouling
- Delays: a changed setpoint takes time to reach the product tank

**Simplified on purpose**
- No tray-by-tray column solving. Fast yield curves are calibrated to published data
- Units settle toward their target with a lag, instead of full dynamic physics
- Time and building costs are compressed, so a unit pays for itself in days and not years
- You choose which ports to connect; the game finds the pipe's path

**Out of scope for version 1:** drilling, lubricants, petrochemicals, multiplayer, and real company names.

The drilling book covers the step before a refinery. It is useful for crude-supply events and
flavor, and could support an expansion, but adding drilling now would mean making two games.

## 4. Two views of one plant

| | Blueprint | On site |
|---|---|---|
| View | From above, like a process flow diagram (PFD) | First or third person, at full size |
| You use it to | Build, pipe, control, and watch the whole plant | Explore, inspect, climb, and operate units up close |
| Pipes | Colored lines that route themselves | Lines on overhead steel racks, with drops, valves, and utility lines |
| Feels like | A PI Vision screen that you can build in | Being an operator on shift |

There is one simulation. Both views draw it, so a change in either appears in the other at once.

**One recipe per unit.** Each unit has one parts list. The blueprint draws it simply, and the site
draws the same parts at full size with ladders, platforms, handrails, burners, and nozzles.
One blueprint tile is 6 meters.

**Pipes become racks.** East-west lines run 5.4 m up and north-south lines 7.4 m up, so they can cross.
Each end drops to a nozzle with a block valve.

**What this adds over other factory games**

| Factorio and Satisfactory | Refinery Simulator |
|---|---|
| Items are identical | Every stream has its own density, sulfur, octane, and boiling range |
| Recipes are fixed | You set the cut points, temperatures, and blend proportions |
| One recipe makes a set output | One barrel makes everything at once, and all of it needs somewhere to go |
| More throughput is better | Pushing a unit harder lowers its quality or its catalyst life |
| You build where you stand, or you only look from above | You design on the drawing, then walk through what you designed |

**Reasons to leave the blueprint.** Walking must be worth doing, or players will never do it. Candidates:
find a leak or a failed pump, take a sample, light a furnace, open a bypass by hand, read a local
gauge the blueprint does not show, or watch a new unit being built.

## 5. Technology

### Recommendation

| Job | Tool |
|---|---|
| Simulation | TypeScript, with no graphics code in it |
| 3D rendering | Three.js with custom WebGL2 shaders |
| 3D models | Blender, driven by Python scripts, exported as glTF |
| Interface | HTML/CSS over the 3D view |
| Desktop app | Electron |
| Steam features | `steamworks-ffi-node` |

### Why this over Unity or Unreal

| | Three.js + Blender | Unity | Unreal |
|---|---|---|---|
| Best possible graphics | Good | Very good | Best |
| Data-heavy control panels | Best (HTML) | Fair | Fair |
| I can build, run, and test it in this workspace | Yes | Not set up | Not set up |
| Steam integration | **Weakest** | Mature | Mature |
| Suits this game | Repeated pipes, tanks, and columns draw efficiently | Yes | More than needed |

This game depends on a trustworthy simulation and clear panels more than on cinematic graphics.
The third row matters most day to day: every change can be run and checked before you see it.

### This choice is open again

That recommendation assumed no walking view. The target is now a walkable plant that looks better than
Satisfactory, which is made in Unreal Engine. **For the final game I now recommend Unreal Engine 5.**

| | Stay with Three.js | Move to Unreal Engine 5 |
|---|---|---|
| Can it look better than Satisfactory? | Unlikely | Yes, with enough art |
| Steam and gamepad support | Weak | Mature |
| What carries over | Everything | The design, the numbers, and the tests. The simulation is rewritten in C++ and checked against this one |
| Who can run and test it | I can, in this workspace | Needs your PC, or another machine with a graphics card |
| Speed of trying ideas | Fast | Slower |

**Suggested path:** keep proving rules and ideas in this browser version, where changes are quick. Before
making final art, build one crude unit in Unreal and compare them. The simulation has no graphics code,
so it can move without a redesign.

### Checked in this workspace

- WebGL2 runs in the installed browser, using software rendering
- Blender 5.3.1 installs and starts as a Python module
- Three.js (0.188.0), Electron (45.8.2), and `steamworks-ffi-node` (0.13.0) were all updated in December 2026
- The better-known `steamworks.js` was last published in August 2024, so it is not recommended

There is no graphics card here. Frame rate and final look must be judged on your computer.

### Where shaders earn their place

Flare flames and heat shimmer, steam plumes, wet and rusted metal, sodium lighting at night, liquid
levels in tanks, and an **X-ray view** showing flow, temperature, and composition inside equipment.
The X-ray view makes the chemistry visible, so it is the signature feature.

### Code layout

```
src/sim/      simulation, economy, goals, saves; runs without graphics
src/render/   Three.js scene, unit models, shaders
src/field/    the walkable site: full-size models, pipe racks, walking and climbing
src/ui/       control panels
prototypes/   the first blueprint model, frozen for reference and reuse
tests/        simulation tests, a campaign playthrough, a browser playthrough
desktop/      Electron and Steam (not started)
assets/       Blender scripts and exported models (not started)
```

The simulation runs at a fixed step with a seeded random generator, so the same inputs always
give the same result. That makes saves, bug reports, and automated tests dependable.

## 6. Steam

- $100 fee per game, recoupable after $1,000 in adjusted gross revenue
- 21-day wait between paying the fee and release
- Public "coming soon" page for at least two weeks before release
- Valve reviews the store page and the build, 1 to 5 days each
- AI-made content that ships to players (art, sound, text) must be disclosed. Valve says
  efficiency tools are not the focus of that section. Keep a log of AI-made assets from day one

**Competition.** *Oil Refinery - The Simulation* (May 2025, $14.99) covers the same theme. In December
2026 it had 19 reviews, 36% positive. That shows room for a better game, but the low review count
also leaves demand unproven. Test it early with a store page and a demo.

## 7. Main risks

| Risk | Response |
|---|---|
| Steam overlay in Electron is labelled experimental by the library | Test on a real Windows PC in milestone 2, before building content. If it fails, reconsider the engine |
| Accurate but dull | Milestone 1 is playable without 3D. If the decisions are not fun there, fix that first |
| Too complex for newcomers | One unit at a time; every alarm explains its cause |
| Too much art | Build from reusable parts: vessels, pipes, stairs, exchangers |
| Reference books are copyrighted | Use facts and numbers only. No copied text, tables, or figures, and never commit the PDFs |

## 8. Milestones

Each one ends with something you can try, and a decision to continue or change course.

1. **Blueprint prototype. Built.** Kept unchanged in `prototypes/blueprint-v1`.
2. **Walkable prototype. Built.** The same plant in first or third person.
   *Done when:* you have walked it and we agree the two views belong together.
3. **A reason to walk.** Two or three on-site jobs, plus sound.
   *Done when:* you go down to the site because you want to.
4. **Engine test.** One crude unit in Unreal, on your PC, next to this version.
   *Done when:* we choose the engine for good.
5. **Playable slice** in the chosen engine, with final-quality art for the first few units.
6. **Demo and store page**, then the **full campaign** and release.

## 9. Decisions

| Question | Answer |
|---|---|
| Player view | Both: build in the blueprint, walk on site |
| Audience | Open to anyone, with the depth Factorio and Satisfactory players want |
| Pipes in the blueprint | Route themselves |
| First model | Kept forever as its own copy |
| Engine for the final game | Open. Unreal Engine 5 recommended |
| Building on site | Open. The prototype builds only in the blueprint |
| Construction | Open. Units appear at once; they could be built over time by crews |
| What walking is for | Open. See section 4 |
