/** Process equipment that fills the ground between the units. The player does not operate it. Data only; the models are recipes in assets/blender/scenery_kit/process.py. */
export interface Equipment {
  /** Model name in assets/scenery. */
  id: string;
  name: string;
  /** Ground needed in tiles, front (south) side first. */
  w: number; h: number;
  /** Unit types it belongs beside, best first. Empty: it serves the whole plant and can stand anywhere. */
  near: string[];
  /** Most that look right in one plant. */
  most: number;
  /** 1 no refinery runs without it, 2 most have it, 3 fills space well. */
  rank: 1 | 2 | 3;
  about: string;
}
const e = (id: string, name: string, w: number, h: number, near: string[], most: number, rank: 1 | 2 | 3, about: string): Equipment => ({ id, name, w, h, near, most, rank, about });
export const EQUIPMENT: Equipment[] = [
  e('desalter', 'Desalter', 3, 2, ['cdu'], 1, 1, 'Washes salt out of crude oil with water and an electric field. Salt would eat the crude column from the inside.'),
  e('charge', 'Charge pumps', 2, 1, ['cdu', 'vacuum', 'fcc', 'hydrotreater'], 3, 1, 'Push the main oil stream through a unit. One pump always waits as a spare.'),
  e('exbank', 'Heat exchangers', 2, 1, ['cdu', 'vacuum', 'hydrotreater', 'reformer'], 4, 1, 'Hot products warm the cold feed, which saves a lot of furnace fuel.'),
  e('separator', 'Three-phase separator', 2, 1, ['hydrotreater', 'reformer', 'fcc', 'cdu'], 3, 1, 'Lets a mixture settle into gas, oil, and water, and sends each its own way.'),
  e('splitter', 'Naphtha splitter', 2, 2, ['reformer', 'cdu'], 1, 1, 'Parts light naphtha from heavy naphtha. The heavy part feeds the reformer.'),
  e('amine', 'Amine treater', 3, 2, ['sulfur', 'hydrotreater', 'gasplant'], 2, 1, 'Washes hydrogen sulfide out of gas, then boils the washing liquid clean to use it again.'),
  e('sourwater', 'Sour water stripper', 2, 2, ['sulfur', 'hydrotreater'], 1, 1, 'Steam drives sulfur gas and ammonia out of waste water.'),
  e('boilers', 'Boiler house', 3, 2, ['h2plant', 'vacuum', 'cdu'], 1, 1, 'Makes the steam that heats columns and drives machines.'),
  e('oilwater', 'Oil-water separator', 3, 2, ['tank', 'cdu'], 1, 1, 'Waste water moves slowly through long channels while the oil floats up and is skimmed off.'),
  e('plantair', 'Plant air', 2, 1, [], 2, 1, 'Dry compressed air moves almost every control valve in the plant.'),
  e('pumprow', 'Transfer pumps', 2, 1, ['tank', 'blender', 'terminal', 'dock'], 5, 1, 'Move liquids between tanks, units, and the loading docks.'),
  e('flaregas', 'Flare gas recovery', 2, 2, ['flare', 'fcc', 'gasplant'], 1, 1, 'Catches gas on its way to the flare and sends it back as fuel. The drum also keeps liquid out of the flame.'),
  e('mcc', 'Motor control building', 2, 1, [], 4, 1, 'Holds the switches for every pump and fan nearby.'),
  e('coker', 'Delayed coker', 4, 3, ['vacuum', 'fcc'], 1, 2, 'Bakes the heaviest oil until it cracks. The solid coke left behind is cut out of the drums with water jets.'),
  e('tailgas', 'Tail gas treater', 3, 2, ['sulfur'], 1, 2, 'Catches the last sulfur before gas goes to the stack.'),
  e('isomer', 'Isomerization', 3, 2, ['reformer', 'gasplant', 'blender'], 1, 2, 'Bends straight, light gasoline molecules into branched ones, which raises their octane.'),
  e('merox', 'Caustic treater', 2, 2, ['gasplant', 'alky', 'fcc'], 2, 2, 'Removes the bad smell from propane, gasoline, and jet fuel.'),
  e('dryer', 'Salt and clay dryer', 2, 1, ['hydrotreater', 'alky', 'cdu'], 2, 2, 'Takes the last water and color out of jet fuel and diesel.'),
  e('h2comp', 'Hydrogen compressors', 3, 2, ['h2plant', 'hydrotreater', 'reformer'], 1, 2, 'Raise hydrogen to the high pressure the treating units need.'),
  e('turbine', 'Gas turbine generator', 3, 2, ['h2plant', 'gasplant'], 1, 2, 'Burns fuel gas to make power, and its hot exhaust makes steam.'),
  e('demin', 'Water treatment', 2, 2, ['h2plant'], 1, 2, 'Takes minerals out of water so the boilers do not scale up.'),
  e('deaerator', 'Deaerator', 2, 1, ['h2plant', 'fcc'], 1, 2, 'Strips air from boiler water so the pipes do not rust.'),
  e('nitrogen', 'Nitrogen plant', 2, 2, ['hydrotreater', 'fcc'], 1, 2, 'Nitrogen does not burn, so it is used to clear vessels before anyone opens them.'),
  e('vapor', 'Vapor recovery', 2, 1, ['dock', 'blender', 'tank'], 2, 2, 'Beds of carbon catch gasoline vapor from tanks and truck loading.'),
  e('hotoil', 'Hot oil heater', 2, 2, ['alky', 'blender', 'gasplant'], 1, 2, 'A small furnace that heats distant equipment through a loop of hot oil.'),
  e('slops', 'Slop drum', 2, 1, ['tank', 'cdu', 'vacuum'], 2, 2, 'Collects drained and off-spec oil so it can go through the plant again.'),
  e('finbank', 'Air coolers', 3, 1, ['cdu', 'fcc', 'reformer', 'alky', 'gasplant'], 4, 2, 'Fans cool hot product without using water.'),
  e('manifold', 'Valve manifold', 2, 1, ['tank', 'blender', 'terminal'], 3, 2, 'Lets any tank connect to any pump.'),
  e('kodrum', 'Knock-out drum', 1, 1, ['gasplant', 'flare', 'fcc', 'h2plant', 'reformer', 'sulfur'], 5, 3, 'Gas slows down here and drops its liquid before it reaches a compressor or burner.'),
  e('filters', 'Filter skid', 1, 1, ['hydrotreater', 'blender', 'tank', 'alky', 'terminal'], 5, 3, 'Two filters: one works while the other is cleaned.'),
  e('loop', 'Expansion loops', 1, 1, [], 6, 3, 'Bends that let hot pipes grow longer without breaking anything.'),
];
