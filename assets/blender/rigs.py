"""Build people and vehicles: python assets/blender/rigs.py [names] [--count]. Then: npm run rigs

Writes assets/build-rigs/<name>.glb. Each vertex carries its bones; the skeleton is in the file's extras."""
import os, sys, time
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(k, "1")  # One thread per model is about five times faster than letting them compete.
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import kit
def whole(w):
    """Weights as bytes that add up to exactly 255."""
    q = np.floor(w * 255).astype(int); q[:, 0] += 255 - q.sum(1); return q
def one(name, count=False):
    import build as B; from rigs_all import ALL; t = time.time(); lods, full, sizes = [], None, []
    for lod in range(3):
        r = ALL[name](lod); full = full or r; m = r.mesh(); m['WE'] = whole(m['WE']); m['P'] = np.round(m['P'], 4 if name[:6] == 'worker' else 3); m = B.weld(m); assert np.isfinite(m['P']).all() and np.isfinite(m['N']).all(); sizes.append(len(m['F']))
        if not count: m['AO'] = B.bake_ao(m, 32)
        lods.append(m)
    y = lambda p: [round(float(p[0]) / kit.TILE, 5), round(float(p[2]) / kit.TILE, 5), round(-float(p[1]) / kit.TILE, 5)]
    if not count: B.write_glb(os.path.join(HERE, '../build-rigs', name + '.glb'), lods, {'cores': [], 'stacks': [], 'lamps': [y(p) for p in full.lamps], 'top': 0, 'bones': [[n, -1 if q is None else full.id[q], y(c)] for n, q, c in full.bones]})
    return name, sizes, full.stats, time.time() - t
if __name__ == '__main__':
    from rigs_all import ALL
    args = [a for a in sys.argv[1:] if a[0] != '-'] or list(ALL)
    with ProcessPoolExecutor(max_workers=min(len(args), max(1, (os.cpu_count() or 4) - 1)), mp_context=multiprocessing.get_context('spawn')) as ex:
        for n, s, st, t in ex.map(one, args, ['--count' in sys.argv] * len(args)): print(f'{n:12} {s[0]:7,} {s[1]:7,} {s[2]:6,}  {t:.0f}s  ' + ', '.join(f'{a} {b:,}' for a, b in sorted(st.items(), key=lambda q: -q[1])[:9]), flush=True)
