# Refinery Simulator: design and technical plan

Status: draft for review. No game code exists yet.
Facts and numbers behind this plan are in [DOMAIN.md](DOMAIN.md).

## 1. The game in one paragraph

You run an oil refinery. You choose which crude to buy, set how each unit runs, blend
the results into fuels that must pass a specification, and sell them. You start with a small,
barely profitable plant and grow it into a complex one. The plant is a live 3D site that visibly
responds: flares light, columns flood, coke drums fill, tanks rise and fall.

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
- Time is compressed, and pipes route themselves in version 1

**Out of scope for version 1:** drilling, lubricants, petrochemicals, multiplayer, and real company names.

The drilling book covers the step before a refinery. It is useful for crude-supply events and
flavor, and could support an expansion, but adding drilling now would mean making two games.

## 4. Player view

Recommended: a **free camera over the 3D plant plus a control-room screen for each unit**.
Click a unit in the world to open its panel, with trends, setpoints, and alarms.

Walking around in first person is left out of version 1. It needs far more art detail at eye level
and does not add any decisions. It could come later as an inspection mode.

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

If photorealism or first-person walking is a must, the answer changes to **Unreal** or **Unity**.
That is cheap to decide now and expensive later.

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
sim/      simulation; runs without graphics
data/     crudes, unit yields, product specs, prices
game/     campaign, economy, contracts, saves
render/   Three.js scene and shaders
ui/       control panels
desktop/  Electron and Steam
assets/   Blender scripts and exported models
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

1. **Paper refinery.** Crude column, reformer, and blender in the browser with plain panels.
   *Done when:* the book's worked problems pass as tests, and choosing crude and cut points is interesting.
2. **Look and Steam test.** One detailed crude column with a flare at night, packaged as a Windows app.
   *Done when:* it looks right and runs smoothly on your PC, and the overlay works.
3. **Playable slice.** Stages 1 and 2 of the campaign in 3D with sound, saves, and a tutorial.
   *Done when:* someone who knows nothing about refining can turn a profit.
4. **Demo and store page.**
5. **Full campaign**, then release.

## 9. Decisions needed

1. **Player view:** overhead camera with control panels (recommended), or walking the plant in first person?
2. **Audience:** accessible management game with real chemistry (recommended), or strict operator training?

This plan assumes the recommended answer to both.
