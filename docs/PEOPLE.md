# People, vehicles, and jobs on site

![The crew](images/crew.jpg)

## Models

| Model | Triangles close up | Middle | Far |
|---|---|---|---|
| Four workers | 104,000 to 130,000 | 31,000 to 37,000 | 7,000 to 9,000 |
| Fire engine | 99,000 | 36,000 | 21,000 |
| Tanker truck | 118,000 | 46,000 | 46,000 |
| Pickup | 85,000 | 32,000 | 20,000 |
| SUV | 73,000 | 22,000 | 23,000 |
| Forklift | 66,000 | 17,000 | 15,000 |

The process units have 82,000 to 167,000 triangles close up, so a worker has about as many as a whole unit.

People are sculpted in code: folds in the cloth, stitched vests, gloves, boots, faces, and safety gear. Skin,
coverall, hair, and hat colors change per person, so four bodies become a varied crew. Vehicles have a full cabin,
turning wheels, steering, lights, and a driver with hands on the wheel. The tanker's trailer swings, the forklift's
mast rises, and the fire engine's roof nozzle aims.

```bash
python3 assets/blender/rigs.py worker1
```

```bash
npm run rigs
```

The first command builds a model (about a minute and a half each); leave the name out to build all nine. The second makes the
small files in `assets/rigs`. `npm run build` puts them in `dist/rigs.js`, which must sit beside `dist/index.html`.

| File | Job |
|---|---|
| `assets/blender/sculpt.py` | Turns rounded solid shapes into triangles |
| `assets/blender/rig_kit/people.py`, `vehicles.py` | The recipes |
| `src/field/motion.ts` | Every pose. Nothing is recorded: steps follow the speed and hands reach the real object |
| `src/field/rig.ts` | Loads a model and joins it to its bones |
| `src/field/people.ts` | One person: colors, pose, tablet |
| `src/field/vehicle.ts` | One vehicle: wheels, steering, lights, driver, and how it handles |
| `src/field/traffic.ts` | Who goes where, and crews walking to jobs |

## Jobs

| Job | Where | What you do | If it is left |
|---|---|---|---|
| Leak | On a pipe | Hold E to raise a clamp and tighten it | Fines, and after about a day it catches fire |
| Stuck valve | On a pipe | Hold E to turn the wheel | The line runs at a third |
| Furnace out | Burner panel beside the unit | Hold E: blow out old gas, light the pilots, open the main gas | The unit runs at a third |
| Pump stopped | Pump beside the unit | Hold E: check the seal, open the inlet valve, press start | The unit runs at a third |
| Fire or gas | On a pipe, unit, or tank | Water, from about 55 m or closer, from the fire engine or a red water cannon | It spreads and explodes. See [DISASTERS.md](DISASTERS.md) |

Sending a crew costs $60k and takes half a day. The fire crew costs $150k and arrives within minutes. You can watch them do it: people run to the job, and the crew's fire
engine drives to a fire and sprays it. **Practice on site** in the menu starts any job as a drill, which costs nothing.

![The crew engine at a pipe fire](images/fire.jpg)

## Vehicles you can drive

| Vehicle | Keys |
|---|---|
| Orange pickup | WASD, Space brakes |
| Fire engine | Also R for water. Look around to aim |
| Forklift | Also R to raise the forks and Q to lower them |

## Known limits

- The forklift does not pick anything up yet
- Workers do not climb ladders or enter buildings
- Speed on a real graphics card has not been measured with the crew on site
