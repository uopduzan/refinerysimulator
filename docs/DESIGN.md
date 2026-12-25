# Refinery Simulator: design and technical plan

Status: a playable browser prototype exists, with two linked views: a blueprint you build in, and a
full-size plant you walk through.

**Target:** the players who love Factorio and Satisfactory, in a game only about oil refining, with
better graphics than Satisfactory. Anyone should be able to start; experts should find real depth.

- [PROTOTYPE.md](PROTOTYPE.md): what is built, how it plays, how it was tested, and what to try next
- [UNREAL-TEST.md](UNREAL-TEST.md): the engine test, and which computer does what
- [MODELS.md](MODELS.md): how the detailed 3D units are made
- [ASSEMBLY.md](ASSEMBLY.md): how those units become a walkable refinery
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

**Out of scope for version 1:** drilling, lubricants, petrochemicals, and real company names.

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
One blueprint tile is 8 meters.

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

### Reasons to leave the blueprint

| Job | State |
|---|---|
| Watch drones print a new unit | Built |
| Find and clamp a leak | Built |
| Free a stuck valve | Built |
| Light a furnace after it trips | Built |
| Restart a feed pump | Built |
| Put out a fire with the fire engine or a water cannon | Built, see [DISASTERS.md](DISASTERS.md) |
| Open a bypass so a unit can be repaired while running | Later |

**Rules for on-site jobs**
- Going yourself is free and quick. Sending a crew costs money and takes longer. Nobody is forced to walk.
- A job takes seconds once you arrive. Finding it is the interesting part.
- No chores. The lab samples and grades every product automatically.
- Trouble is rare enough to feel like an event: about one every two to four days in a running plant.

### Construction

A unit is printed from the ground up. A hologram shows the finished unit, and drones deposit solid
equipment beneath a rising plane of light. It takes about one minute for small units and up to two and
a half for the largest at normal speed. It cannot run until finished, and you can pipe it while you wait.

### Co-op

Single player is the full game. Co-op is the same campaign with friends on one site.

- One player's computer runs the plant. The others send it commands and receive the results.
- Every player action is already a small data message (`src/sim/commands.ts`). A test confirms that two
  copies of the plant stay identical when given the same commands. No networking exists yet.
- Natural roles appear by themselves: one person at the blueprint, another on site.
- Unreal and Steam already provide sessions, invitations, and connections between players.
- Open: how many players, and whether they share one bank account.

### Quality levels

| | Low | Medium | High |
|---|---|---|---|
| Resolution | 75% | Up to 1.25x | Up to 2x |
| Shadows | Off | Simple | Sharp |
| Full-detail distance | 30 m | 90 m | 260 m |
| Steam | Off | On | On |

Auto starts at High and steps down if the game drops below about 42 frames per second. The Unreal
version will use the engine's own Low to Epic levels, with the M2 as the low-to-medium target.

## 5. Technology

### Browser version, and the first recommendation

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

### Decision: Unreal Engine 5

The table above assumed no walking view. The target is now a walkable plant that looks better than
Satisfactory, with co-op, on computers from weak to strong. Unreal suits that best. The browser version
continues as the place to test rules quickly. See [UNREAL-TEST.md](UNREAL-TEST.md).

The Three.js and Electron plan above is kept only as the record of what was considered.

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
assets/       Blender scripts and exported models, see MODELS.md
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
| Unreal work cannot be run or checked in this workspace | Work on the RTX 4070 PC, and check the simulation against the browser version |
| Co-op added late is expensive | Every action is already a command. Test two players in the first Unreal build |
| Accurate but dull | Milestone 1 is playable without 3D. If the decisions are not fun there, fix that first |
| Too complex for newcomers | One unit at a time; every alarm explains its cause |
| Too much art | Build from reusable parts: vessels, pipes, stairs, exchangers |
| Reference books are copyrighted | Use facts and numbers only. No copied text, tables, or figures, and never commit the PDFs |

## 8. Milestones

Each one ends with something you can try, and a decision to continue or change course.

1. **Blueprint prototype. Built.** Kept unchanged in `prototypes/blueprint-v1`.
2. **Walkable prototype. Built.** The same plant in first or third person.
   *Done when:* you have walked it and we agree the two views belong together.
3. **A reason to walk. First version built.** Construction, five kinds of jobs, a crew you can meet,
   vehicles to drive, and sound. See [PEOPLE.md](PEOPLE.md).
   *Done when:* you go down to the site because you want to.
4. **Engine test.** One crude unit in Unreal, on your PC, next to this version.
   *Done when:* it meets the marks in [UNREAL-TEST.md](UNREAL-TEST.md).
5. **Playable slice** in Unreal, with two-player co-op and final-quality art for the first few units.
6. **Demo and store page**, then the **full campaign** and release.

## 9. Decisions

| Question | Answer |
|---|---|
| Player view | Both: build in the blueprint, walk on site |
| Audience | Open to anyone, with the depth Factorio and Satisfactory players want |
| Pipes in the blueprint | Route themselves |
| First model | Kept forever as its own copy |
| Engine for the final game | Unreal Engine 5 |
| Players | Single player, with optional co-op |
| Computers | Low-end to high-end, with quality levels |
| Building on site | Open. The prototype builds only in the blueprint |
| Construction | Printed by drones over one to three minutes |
| Lab samples | Automatic |
| Space between the units | Filled automatically with roads, buildings, tanks, and vehicles. See [SITE.md](SITE.md) |
| Support buildings | Open. Free scenery for now. They could become things players build |
| What walking is for | Leaks, valves, furnaces, pumps, fires, and watching construction. See section 4 |
