"""Build the scenery: python assets/blender/scenery.py [names] [--count]. Then: npm run scenery

Same steps as build.py for the units, but one run does them all, on every processor core.
Writes assets/build-scenery/<name>.glb and assets/scenery.json (sizes and ladders)."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import kit

def one(name, count=False):
    import build as B, ladders as L; from scenery_all import ALL; t = time.time(); a = ALL[name]; lods, full, sizes = [], None, []
    for lod in range(3):
        L.found.clear(); k = a['build'](lod); m = B.weld(k.mesh()); assert np.isfinite(m['P']).all() and np.isfinite(m['N']).all(); sizes.append(len(m['F']))
        if not lod: full = k; lad = [dict(zip(('x', 'z', 'y0', 'y1', 'ox', 'oz'), v)) for v in L.found]
        if not count: m['AO'] = B.bake_ao(m, 24 if len(m['F']) > 4000 else 48)
        lods.append(m)
    y = lambda p: [round(float(p[0]) / kit.TILE, 4), round(float(p[2]) / kit.TILE, 4), round(-float(p[1]) / kit.TILE, 4)]
    if not count: B.write_glb(os.path.join(HERE, '../build-scenery', name + '.glb'), lods, {'cores': [], 'stacks': [y(p) for p in full.stacks], 'lamps': [y(p) for p in full.lamps], 'top': round(float(lods[0]['P'][:, 2].max()) / kit.TILE, 3)})
    return name, dict(w=a['w'], d=a['d'], solid=a['solid'], ladders=lad), sizes, time.time() - t

if __name__ == '__main__':
    from scenery_all import ALL
    args = [a for a in sys.argv[1:] if a[0] != '-'] or list(ALL); count = '--count' in sys.argv; path = os.path.join(HERE, '../scenery.json'); info = json.load(open(path)) if os.path.exists(path) else {}
    with ProcessPoolExecutor(mp_context=multiprocessing.get_context('spawn')) as ex:
        for n, d, s, t in ex.map(one, args, [count] * len(args)): info[n] = d; print(f'{n:12} {s[0]:7,} {s[1]:7,} {s[2]:6,}  {t:.0f}s', flush=True)
    info = {n: info[n] for n in ALL if n in info}
    with open(path, 'w') as f: f.write('{\n' + ',\n'.join(f'  "{n}": {json.dumps(d)}' for n, d in info.items()) + '\n}\n')
