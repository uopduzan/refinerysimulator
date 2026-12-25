"""Record where every ladder is, so the player can climb it. Run after changing a recipe:

    python assets/blender/ladders.py

Needs only numpy. Reads the same recipes as build.py and writes assets/ladders.json, in metres from the
middle of the unit: x east, z south, y up. `out` points away from the wall.
"""
import glob, importlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
found, draw = [], kit.Kit.ladder

def ladder(self, base, h, out, *a, **k):
    n = kit.unit(kit.V(out[0], out[1], 0)); found.append([round(float(v), 3) for v in (base[0], -base[1], base[2], base[2] + h, n[0], -n[1])]); return draw(self, base, h, out, *a, **k)
kit.Kit.ladder = ladder

if __name__ == '__main__':
    data = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'units', '*.py'))):
        t = os.path.basename(f)[:-3]
        if t in ('__init__', 'common'): continue
        found.clear(); importlib.import_module('units.' + t).build(0); data[t] = [dict(zip(('x', 'z', 'y0', 'y1', 'ox', 'oz'), v)) for v in found]; print(t, len(found))
    with open(os.path.join(HERE, '..', 'ladders.json'), 'w') as f: f.write('{\n' + ',\n'.join(f'  "{t}": {json.dumps(v)}' for t, v in data.items()) + '\n}\n')
