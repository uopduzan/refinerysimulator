"""Build game models: geometry -> ambient occlusion in Blender -> compact glTF.

    python assets/blender/build.py cdu            build all detail levels
    python assets/blender/build.py cdu --count    print triangle counts only
    python assets/blender/build.py cdu --blend    also save build/cdu.blend, to open in Blender

Needs `pip install bpy numpy`. Output goes to assets/models/<unit>.glb, then
`npm run models` compresses it.
"""
import argparse, importlib, json, os, struct, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import TILE

def bake_ao(m, samples, save=None):
    """Per-vertex ambient occlusion with Cycles, on the CPU."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('unit'); me.from_pydata(m['P'].tolist(), [], m['F'].tolist()); me.normals_split_custom_set_from_vertices(m['N'].tolist())
    ob = bpy.data.objects.new('unit', me); sc = bpy.context.scene; sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True); n = len(m['P'])
    if save:
        c = me.color_attributes.new('Color', 'BYTE_COLOR', 'POINT'); c.data.foreach_set('color_srgb', np.c_[m['COL'] / 255., np.ones(n)].ravel())
    a = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a
    mat = bpy.data.materials.new('m'); me.materials.append(mat); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 9.; sc.render.bake.target = 'VERTEX_COLORS'
    # The ground around the slab also blocks light.
    g = bpy.data.meshes.new('g'); g.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('ground', g))
    bpy.ops.object.bake(type='AO'); v = np.empty(n * 4, np.float32); me.color_attributes['AO'].data.foreach_get('color', v)
    if save: os.makedirs(os.path.dirname(save), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=save)
    ao = np.clip(v.reshape(-1, 4)[:, 0], 0, 1).astype(float)
    # Vertices buried inside a neighbouring part read black and would smear across the visible face,
    # so give them the average of the lit vertices they connect to.
    e = np.concatenate([m['F'][:, [0, 1]], m['F'][:, [1, 2]], m['F'][:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); buried = ao < .06
    for _ in range(4):
        ok = ~buried[e[:, 1]]; s = np.bincount(e[ok, 0], ao[e[ok, 1]], n); c = np.bincount(e[ok, 0], minlength=n); fix = buried & (c > 0)
        if not fix.any(): break
        ao[fix] = s[fix] / c[fix] * .75; buried &= ~fix
    return np.maximum(ao, .06)

def weld(m):
    """Merge identical vertices so the index buffer does its job."""
    extra = [k for k in ('JO', 'WE') if k in m]; key = np.c_[(np.round(m['P'] * 1000), np.round(m['N'] * 60), np.round(m['UV'] * 100), m['COL'], m['SURF'] * 100, *[m[k] for k in extra])].astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); f = inv.ravel()[m['F']]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return {**{k: m[k][idx] for k in ('P', 'N', 'UV', 'COL', 'SURF', *extra)}, 'F': f}

def linear(c):
    """glTF vertex colours are linear, not sRGB."""
    c = c / 255.; return np.round(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) * 255).astype(np.uint8)

def write_glb(path, lods, extras):
    """glTF with small integer attributes. Positions come out in tiles, y up, z south."""
    buf, views, acc, meshes, nodes = b'', [], [], [], []
    def put(a, comp, typ, target, stride=None, norm=False, mm=False):
        nonlocal buf
        buf += b'\0' * (-len(buf) % 4); views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': a.nbytes, 'target': target, **({'byteStride': stride} if stride else {})}); buf += a.tobytes(); d = {'bufferView': len(views) - 1, 'componentType': comp, 'count': len(a) if typ != 'SCALAR' else a.size, 'type': typ, **({'normalized': True} if norm else {})}
        if mm: d['min'] = a[:, :3].min(0).tolist(); d['max'] = a[:, :3].max(0).tolist()
        acc.append(d); return len(acc) - 1
    pad = lambda a: np.c_[a, np.zeros(len(a), a.dtype)]
    for i, m in enumerate(lods):
        swap = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); p = swap(m['P']) / TILE; lo, hi = p.min(0), p.max(0); s = float((hi - lo).max()) / 65535; q = np.round((p - lo) / s).astype(np.uint16); n = swap(m['N']); n = np.round(n / np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-9) * 127).astype(np.int8)
        surf = np.stack([m['AO'] * 255, m['SURF'][:, 1] * 255, m['SURF'][:, 0]], 1).round().astype(np.uint8); uv = np.clip(m['UV'] / 128 * 65535, 0, 65535).round().astype(np.uint16)
        at = {'POSITION': put(pad(q), 5123, 'VEC3', 34962, 8, mm=True), 'NORMAL': put(pad(n), 5120, 'VEC3', 34962, 4, True), 'TEXCOORD_0': put(uv, 5123, 'VEC2', 34962, 4, True), 'COLOR_0': put(pad(linear(m['COL'])), 5121, 'VEC3', 34962, 4, True), '_SURF': put(pad(surf), 5121, 'VEC3', 34962, 4)}
        if 'JO' in m: at['JOINTS_0'] = put(m['JO'].astype(np.uint8), 5121, 'VEC4', 34962, 4); at['WEIGHTS_0'] = put(m['WE'].astype(np.uint8), 5121, 'VEC4', 34962, 4, True)  # Models with moving parts (rigs.py).
        ix = put(m['F'].astype(np.uint32).ravel(), 5125, 'SCALAR', 34963); meshes.append({'name': f'lod{i}', 'primitives': [{'attributes': at, 'indices': ix, 'material': 0}]}); nodes.append({'name': f'lod{i}', 'mesh': i, 'translation': lo.tolist(), 'scale': [s] * 3})
    buf += b'\0' * (-len(buf) % 4); doc = {'asset': {'version': '2.0', 'generator': 'refinery-simulator'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes))), 'extras': extras}], 'nodes': nodes, 'meshes': meshes, 'materials': [{'name': 'refinery', 'pbrMetallicRoughness': {'metallicFactor': .3, 'roughnessFactor': .6}}], 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}]}
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('unit'); ap.add_argument('--count', action='store_true'); ap.add_argument('--blend', action='store_true'); ap.add_argument('--samples', type=int, default=48); a = ap.parse_args(); make = importlib.import_module('units.' + a.unit).build; lods, full = [], None
    for lod in range(3):
        t = time.time(); k = make(lod); m = weld(k.mesh()); full = full or k; print(f'{a.unit} lod{lod}: {len(m["F"]):,} triangles, {len(m["P"]):,} vertices')
        if a.count:
            if not lod: print('  ' + ', '.join(f'{n} {c:,}' for n, c in sorted(k.stats.items(), key=lambda q: -q[1])))
            continue
        assert np.isfinite(m['P']).all() and np.isfinite(m['N']).all(); m['AO'] = bake_ao(m, a.samples, os.path.join(HERE, '../build', a.unit + '.blend') if a.blend and not lod else None); lods.append(m); print(f'  shading baked, {time.time() - t:.0f}s')
    if a.count: return
    y = lambda p: [round(float(p[0]) / TILE, 4), round(float(p[2]) / TILE, 4), round(-float(p[1]) / TILE, 4)]
    top = max(m['P'][:, 2].max() for m in lods) / TILE
    write_glb(os.path.join(HERE, '../build', a.unit + '.glb'), lods, {'cores': [{'r': c['r'] / TILE, 'h': c['h'] / TILE, **dict(zip('xyz', y(c['p']))), 'lying': c['lying'], 'hot': c['hot'], 'cool': c['cool']} for c in full.cores], 'stacks': [y(p) for p in full.stacks], 'lamps': [y(p) for p in full.lamps], 'top': round(float(top), 3), **({'flare': y(full.flare)} if hasattr(full, 'flare') else {})})
if __name__ == '__main__': main()
