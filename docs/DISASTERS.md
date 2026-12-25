# Fires, explosions, and gas releases

Nothing here is random spectacle. Each accident starts with a problem the player was told about and left alone.

![A crude unit exploding](images/explosion.jpg)

## How trouble grows

| Cause | Warning | What happens if ignored |
|---|---|---|
| A leak nobody fixes | At 0.6 days: it could ignite | At 1.1 days: a jet fire on the pipe, or a toxic cloud if the line carries much hydrogen sulfide |
| A unit pushed too hard | At 40% and 80% stress, with the reason | At 100%: the unit catches fire. Easing off brings stress back down |
| A tank more than 97% full | The same two stress warnings | A tank fire |
| A unit or tank fire | A rising explosion risk, shown as a percentage | After about a day: an explosion, or a boilover from a tank that still holds enough oil |
| Anything burning | | Units within 3 tiles heat up, so spacing matters |

Load above 110%, a cat cracker above 1030°F, and running a reformer on spent catalyst all add stress.
A large release also sends gas to the flare, which burns much higher for a while and costs fines.

## Putting it out

- **Yourself, free.** Choose "Fight it on site", walk to the red fire monitor, hold E, and aim with the mouse.
  Water falls, so aim a little high.
  The plant's own firewater monitors, from [SITE.md](SITE.md), put fires out too if one is in range.
- **With the fire engine, free.** Yours waits near the fire, on the road if one comes close. Drive within 55 m, press R for water, and
  look around to aim.
- **The fire crew, $150k.** The crew's engine drives there, arrives within 0.12 days, and sprays without you.

**Practice.** "Fight a fire" in the menu lights a small flame on a real pipe. It costs nothing, damages nothing,
and cannot spread or explode. All other fires come from the causes above.

![Spraying a burning unit from the fire monitor](images/fire-monitor.jpg)

![The fire crew at night](images/fire-night.jpg)

A burned unit stays black and does not run until it is repaired. Drones rebuild it from the ground up for up to
45% of its price, in half the time it took to build. Nobody is ever shown hurt, and the player cannot die.

![A tank boiling over](images/boilover.jpg)

## Seeing the effects without waiting

```bash
npm run drill
```

This opens a complex refinery with a button for each disaster. The normal game does not contain those buttons.
On site, press Esc to free the mouse before clicking them.

## How it is made

| File | Job |
|---|---|
| `src/sim/disaster.ts` | The rules: stress, ignition, spread, explosions, firefighting, repair. No graphics |
| `src/render/disaster.ts` | Places flames on each unit's real surface; blasts, wreckage, scorch marks, water, light |
| `src/render/puffs.ts` | Draws all flame, smoke, gas, steam, and sparks in one sorted pass, so fire glows through smoke |
| `src/render/hero.ts` | Soot, glowing metal, dents, and the repair line on the units themselves |

The blueprint and the site use the same effect code at different scales, so both show the same event. Effects add
no picture files. Low picture quality draws fewer particles, and the browser's "reduce motion" setting turns off
camera shake and softens the flash.
