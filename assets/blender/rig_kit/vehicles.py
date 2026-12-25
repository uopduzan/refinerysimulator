"""Vehicles, facing east. Wheels turn and steer, booms and forks lift. Bones: body, wheel*, steer*, wheelhand (steering wheel), and moving gear."""
import math
import numpy as np
from .base import *
from sculpt import V, ball, block, both, cut, egg, grow, join, loft, mirror_y, noise, pill, plane, poly, ring, rod, span

BLACK, TRIM, SEAT = '#17181a', '#26282b', '#2f3236'
def tyre(r, bone, c, R, w, out, rim='#a9adb0', hub='#5d6165', truck=False, tris=5200):
    """Tyre with cut tread and a rim with spokes. c: centre, out: side the rim faces."""
    c = V(*c); T = 40 if truck else 34; ax = lambda p: np.arctan2(p[:, 2], p[:, 0]); rad = lambda p: np.hypot(p[:, 0], p[:, 2]); Y = lambda p: p[:, 1]; same = (R, w, truck, tris); ri = R * (.6 if truck else .645)
    def shape(p):
        q, y = rad(p), np.abs(Y(p)); side = np.maximum(np.abs(q - (R + ri) / 2) - (R - ri) / 2 + .02, y - w / 2 + .02 + .012 * np.clip((q - R + .05) / .05, 0, 1)); d = np.hypot(np.maximum(np.abs(q - (R + ri) / 2) - (R - ri) / 2 + .02, 0), np.maximum(y - w / 2 + .02, 0)) + np.minimum(side, 0) - .02
        groove = np.minimum(np.abs(y - w * .14) - .006, np.abs((ax(p) + np.sign(Y(p)) * .05) * T / (2 * math.pi) % 1 - .5) * 2 * math.pi * R / T - .006); deep = np.maximum(np.maximum(groove, R - .011 - q), w * -.0 - y); return np.maximum(d, -deep)
    r.sculpt(shape, -V(R + .01, w / 2 + .01, R + .01), V(R + .01, w / 2 + .01, R + .01), .0068, tris, '#1c1d1e', RUBBER, bone, name='tyres', reuse=('tyre', *same), at=c)
    n = 10 if truck else 6; o = V(0, out, 0)
    def rimf(p):
        q, y = rad(p), Y(p) * out; a = np.abs((ax(p) * n / (2 * math.pi)) % 1 - .5) * 2 * math.pi / n * q
        if truck: face = np.maximum(np.abs(y - (.02 + .06 * np.clip((q / ri - .35) * 1.6, 0, 1) * -1 + .03)) - .012, q - ri + .01); hole = np.hypot(a, q - ri * .72) - ri * .11; f = np.maximum(face, -hole); f = np.minimum(f, np.maximum(q - ri * .3, np.abs(y - .045) - .05))
        else: face = np.maximum(np.abs(y - w * .24 + .05 * (1 - q / ri)) - .016, q - ri + .012); win = np.maximum(np.maximum(.022 + .03 * (1 - q / ri) - a, ri * .34 - q), q - ri * .86); win = np.maximum(win, -(np.abs((ax(p) * n / (2 * math.pi)) % 1 - .5) * 0 + 1)); f = np.maximum(face, -win)
        barrel = np.maximum(np.abs(q - ri + .006) - .0085, np.abs(y) - w / 2 + .012); lip = np.hypot(q - ri, np.abs(y) - w / 2 + .012) - .009; return np.minimum(np.minimum(f, barrel), lip)
    r.sculpt(rimf, -V(ri + .02, w / 2 + .08, ri + .02), V(ri + .02, w / 2 + .08, ri + .02), .0062, int(tris * .85), rim, CHROME, bone, name='rims', reuse=('rim', out, *same), at=c)
    def small(k):
        hy = .1 if truck else w * .24 - .03; k.cyl(c + o * (hy - .06), c + o * (hy + .015), ri * .17, hub, CHROME); k.cyl(c - o * w * .3, c - o * (w * .3 - .03), ri * .62, '#7b7571', GALV); k.cyl(c - o * w * .34, c + o * .02, ri * .24, '#4d4b49', GALV)
        if k.lod == 0:
            for i in range(n if truck else 5): a = 2 * math.pi * (i + .5) / (n if truck else 5); q = c + V(math.cos(a), 0, math.sin(a)) * ri * (.42 if truck else .24); k.cyl(q + o * (hy - .03 if truck else hy - .02), q + o * (hy + .012 if truck else hy + .006), .013, '#8b8f92', GALV, seg=6)
    r.kit(bone, small, 'hubs')
def wheels(r, spec, R, w, **kw):
    for n, (x, y, z) in spec.items(): tyre(r, n, (x, y, z), R, w, 1 if y > 0 else -1, **kw)
def wheel_bones(spec, steer=()):
    o = []
    for n, c in spec.items():
        if n in steer: o += [('steer' + n[5:], 'body', c), (n, 'steer' + n[5:], c)]
        else: o.append((n, 'body', c))
    return o
def seats(r, spots, s=1.):
    """Bucket seats with side bolsters, as one shape."""
    f = []
    for x, y, z in spots:
        a = math.radians(-14); A = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); f += [join(cut(block((x, y, z + .07), (.52 * s, .5, .17), .055), block((x + .06, y, z + .19), (.5, .3, .1), .04), k=.05), cut(block((x - .29 * s, y, z + .42), (.15, .48, .66), .06, A), block((x - .19 * s, y, z + .42), (.1, .29, .5), .04, A), k=.05), k=.03), block((x - .385 * s, y, z + .83), (.1, .27, .17), .045, A), rod((x - .35 * s, y - .07, z + .7), (x - .37 * s, y - .07, z + .78), .008, .002), rod((x - .35 * s, y + .07, z + .7), (x - .37 * s, y + .07, z + .78), .008, .002)]
    P = np.array(spots); r.sculpt(join(*f), P.min(0) - V(.6, .32, .06), P.max(0) + V(.35, .32, .98), .009, 2600 * len(spots), SEAT, RUBBER, 'body', name='seats', most=1)
def helm(r, c, R=.19, tilt=28):
    """Steering wheel on its own bone."""
    c = V(*c); a = math.radians(tilt); n = V(-math.cos(a), 0, math.sin(a)); u = V(0, 1, 0); v = np.cross(n, u)
    def f(k): k.torus(c, n, R, .015, BLACK, RUBBER, seg=[40, 18, 8][k.lod], side=[10, 6, 4][k.lod]); k.cyl(c - n * .03, c + n * .02, .055, BLACK, RUBBER); [k.cyl(c, c + (u * math.cos(t) + v * math.sin(t)) * R, .013, TRIM, RUBBER, seg=6) for t in (0, math.pi, math.pi * 1.5)]
    r.kit('helm', f, 'cabin'); r.kit('body', lambda k: k.cyl(c - n * .02, c - n * .42, .028, TRIM, RUBBER), 'cabin')
def light(k, c, s, on='#fff6e0', cls=HEAD, face=(1, 0, 0)):
    """Lamp unit: dark housing, bright reflector, and lens."""
    c, f = V(*c), V(*face); k.box(c - f * .01, s, '#101214', CLEAN, bevel=.008); k.box(c + f * (abs(V(*s) @ f) / 2 - .004), V(*s) * (1 - abs(f) * .8) - (1 - abs(f)) * .022, on, cls, bevel=.004)
def mirror_arm(k, x, y, z, s, h=.24):
    k.tube([V(x, y, z), V(x + .02, y + s * .14, z + .02)], .014, BLACK, CLEAN); k.box((x + .01, y + s * .2, z + .05), (.07, .17, h), BLACK, CLEAN, bevel=.025); k.box((x - .029, y + s * .2, z + .05), (.004, .14, h - .05), '#c4d2da', CHROME, bevel=0)
def plate(k, x, z, s): k.box((x, 0, z), (.012, .32, .11), '#e9e6da', CLEAN, bevel=.002); [k.box((x + s * .007, -.1 + i * .05, z), (.002, .024, .055), '#22334d', CLEAN, bevel=0) for i in range(5)] if k.lod == 0 else None
def gaps(f, lines, w=.0055, deep=.02):
    """Cut panel gaps: each line is a polyline in side view (x, z), on both sides of the body."""
    def g(p):
        d = np.full(len(p), 9.)
        for L in lines:
            for a, b in zip(L, L[1:]): a, b = V(*a), V(*b); e = b - a; q = p[:, [0, 2]] - a; t = np.clip(q @ e / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(q - t[:, None] * e, axis=1))
        return np.maximum(f(p), np.minimum(w - d, 1) * 1. if deep is None else np.minimum(np.maximum(w - d, -(f(p) + deep)), 1))
    return g
def paint(r, f, lo, hi, tris, color, h=.011, name='body', cls=BODY, bone='body', keep=None): r.sculpt(f, lo, hi, h, tris, color, cls, bone, keep, name=name, crisp=.988)

def road_body(side, plan, front, arches, k=.05):
    """Car body from three outlines: side view (x, z), plan (x, y), and front view (y, z), with wheel arches cut out."""
    f = both(poly([0, 2], side, .03), poly([0, 1], plan, .05), poly([1, 2], front, .03), k=k)
    for x, z, R in arches: f = cut(f, rod((x, -2, z), (x, 2, z), R), k=.03); f = join(f, both(lambda p, x=x, z=z, R=R: np.abs(np.hypot(p[:, 0] - x, p[:, 2] - z) - R - .024) - .024, lambda p: np.abs(np.abs(p[:, 1]) - arch_y(p, plan)) - .05, lambda p, z=z: z - .14 - p[:, 2], k=.02), k=.03)
    return f
def arch_y(p, plan): return np.interp(p[:, 0], *zip(*sorted((x, y) for x, y in plan if y > 0))) + .035
def both_y(pts): return pts + [(x, -y) for x, y in pts[::-1]]

@rig
def pickup(lod):
    """Crew-cab site pickup with a light bar, tool rack, and a full cabin."""
    W = {'wheelFL': (1.72, .8, .4), 'wheelFR': (1.72, -.8, .4), 'wheelRL': (-1.72, .8, .4), 'wheelRR': (-1.72, -.8, .4)}; r = Rig(lod, [('body', None, (0, 0, .6)), ('helm', 'body', (.79, .38, 1.12))] + wheel_bones(W, ('wheelFL', 'wheelFR')))
    side = [(-2.72, .56), (2.5, .5), (2.72, .62), (2.74, .98), (2.62, 1.1), (1.25, 1.17), (1.0, 1.2), (-2.72, 1.2)]; plan = both_y([(-2.74, .86), (-2.2, .91), (1.2, .92), (2.3, .88), (2.62, .78), (2.76, .6)]); plan = [(x, y) for x, y in plan]
    front = [(-.86, .45), (.86, .45), (.93, .62), (.94, .95), (.88, 1.24), (-.88, 1.24), (-.94, .95), (-.93, .62)]; arches = [(1.72, .42, .5), (-1.72, .42, .5)]; base = road_body(side, plan, front, arches)
    hood = lambda p: base(p) - .012 * np.exp(-((np.abs(p[:, 1]) - .42) / .12) ** 2) * (p[:, 0] > 1.2) * np.clip((p[:, 2] - 1.0) * 9, 0, 1)
    bed = block((-1.76, 0, 1.25), (1.78, 1.56, 1.05), .02); cabin = block((.2, 0, 1.02), (1.95, 1.6, .9), .04); grille = join(block((2.78, 0, .86), (.16, 1.1, .25), .02), mirror_y(block((2.74, .7, .9), (.26, .27, .17), .02)), block((2.78, 0, .6), (.12, .95, .08), .015))
    shell = cut(hood, bed, cabin, grille, block((-2.8, 0, .72), (.18, .56, .2), .02), k=.012)
    doors = [[(1.08, 1.22), (1.06, .62), (.98, .55), (.16, .55), (.1, .62), (.1, 1.22)], [(.1, 1.22), (.1, .62), (.04, .55), (-.55, .55), (-.86, .86), (-.88, 1.22)], [(1.14, 1.2), (1.16, 1.05), (2.66, .985)]]
    paint(r, gaps(shell, doors), (-2.85, -1.05, .4), (2.85, 1.05, 1.32), 27000, '#ffffff')
    # Greenhouse: roof and pillars, with the windows cut through.
    gh = both(poly([0, 2], [(1.28, 1.17), (.42, 1.80), (.1, 1.86), (-.62, 1.84), (-.8, 1.74), (-.93, 1.17)], .02), poly([1, 2], [(-.85, 1.1), (.85, 1.1), (.69, 1.88), (-.69, 1.88)], .02), k=.05); hollow = both(poly([0, 2], [(1.22, 1.1), (.4, 1.75), (.1, 1.8), (-.6, 1.78), (-.74, 1.7), (-.86, 1.1)], 0.), poly([1, 2], [(-.8, 1.0), (.8, 1.0), (.645, 1.82), (-.645, 1.82)], 0.), k=.02)
    sidewin = join(poly([0, 2], [(1.02, 1.24), (.44, 1.69), (.2, 1.745), (.15, 1.745), (.15, 1.24)], .012), poly([0, 2], [(.03, 1.24), (.03, 1.745), (-.55, 1.735), (-.68, 1.68), (-.76, 1.24)], .012)); wind = both(poly([1, 2], [(-.74, 1.23), (.74, 1.23), (.6, 1.735), (-.6, 1.735)], .02), span(0, .3, 1.5)); rear = both(poly([1, 2], [(-.66, 1.27), (.66, 1.27), (.56, 1.7), (-.56, 1.7)], .02), span(0, -1.2, -.6))
    paint(r, cut(gh, hollow, both(sidewin, lambda p: .5 - np.abs(p[:, 1])), wind, rear, k=.006), (-1., -.92, 1.15), (1.4, .92, 1.92), 11000, '#ffffff', h=.0095)
    panes(r, [([(1.262, -.76, 1.215), (1.262, .76, 1.215), (.41, .63, 1.768), (.41, -.63, 1.768)]), ([(-.898, .7, 1.25), (-.898, -.7, 1.25), (-.768, -.58, 1.72), (-.768, .58, 1.72)])] + [q for s in (1, -1) for q in ([(1.06, s * .812, 1.22), (.14, s * .812, 1.22), (.14, s * .703, 1.755), (.42, s * .703, 1.725)], [(.04, s * .812, 1.22), (-.8, s * .812, 1.22), (-.6, s * .703, 1.745), (.04, s * .703, 1.755)])])
    def fit(k):
        k.box((.0, 0, .5), (4.9, 1.0, .16), BLACK, GALV, bevel=.02); [k.box((-1.76, y, .72), (1.74, .16, .05), BLACK, RUBBER) for y in (-.7, .7)]; k.box((-1.76, 0, .73), (1.8, 1.58, .06), BLACK, RUBBER)
        [k.box((-1.76, y, .77), (1.7, .05, .03), BLACK, RUBBER, bevel=.008) for y in np.linspace(-.65, .65, [11, 5, 0][k.lod])]; [k.box((x, s * .52, .84), (.86, .3, .2), BLACK, RUBBER, bevel=.05) for s in (-1, 1) for x in (-1.72,)]
        for s in (-1, 1):
            light(k, (2.635, s * .7, .9), (.13, .25, .15)); light(k, (-2.735, s * .84, .98), (.05, .11, .34), '#c21d12', TAIL, (-1, 0, 0)); mirror_arm(k, .98, s * .86, 1.24, s); k.box((-.1, s * .95, .47), (2.1, .17, .05), BLACK, CLEAN, bevel=.018); k.box((.33, s * .95, 1.1), (.17, .03, .035), BLACK, CLEAN, bevel=.01); k.box((-.62, s * .95, 1.1), (.17, .03, .035), BLACK, CLEAN, bevel=.01); k.box((2.58, s * .8, .6), (.04, .15, .06), '#fff1cf', HEAD, bevel=.008)
        k.box((2.69, 0, .87), (.03, 1.12, .25), BLACK, CLEAN, bevel=0); [k.box((2.72, 0, z), (.028, 1.08, .022), '#8d9194', CHROME, bevel=.006) for z in np.linspace(.78, .96, [6, 3, 1][k.lod])]; k.box((2.735, 0, .87), (.02, .2, .07), '#c9ced1', CHROME, bevel=.01); plate(k, 2.775, .68, 1); plate(k, -2.775, .8, -1); k.box((2.72, 0, .53), (.14, 1.5, .1), BLACK, CLEAN, bevel=.03); k.box((-2.74, 0, .58), (.18, 1.72, .13), '#9ca0a3', CHROME, bevel=.03); k.cyl((-2.78, 0, .52), (-2.95, 0, .52), .03, 'dark', GALV); k.cyl((-2.35, -.55, .42), (-2.82, -.55, .42), .035, '#8b8580', GALV)
        # Light bar, whip flag, tool rack, ladder, and cargo.
        k.box((.0, 0, 1.915), (.26, 1.1, .05), BLACK, CLEAN, bevel=.015); [k.box((.0, y, 1.965), (.22, .24, .075), '#ff9a1a', BEACON, bevel=.02) for y in (-.4, -.13, .13, .4)]; [k.tube([V(-.98, s * .78, 1.22), V(-.98, s * .74, 1.8), V(-.98, 0, 1.84)], .024, BLACK, CLEAN) for s in (-1, 1)]; [k.cyl((-.98, y, 1.22), (-.98, y, 1.83), .011, BLACK, CLEAN, seg=6) for y in np.linspace(-.6, .6, [9, 4, 0][k.lod])]
        k.cyl((-2.6, .8, 1.2), (-2.6, .8, 2.75), .008, '#e4e6e6', CLEAN, seg=5); k.add([(-2.6, .8, 2.75), (-2.92, .8, 2.62), (-2.6, .8, 2.5)], [(0, 1, 0)] * 3, [(0, 0), (1, 0), (0, 1)], [(0, 1, 2)], '#ff6a13', FABRIC); k.add([(-2.6, .797, 2.75), (-2.92, .797, 2.62), (-2.6, .797, 2.5)], [(0, -1, 0)] * 3, [(0, 0), (1, 0), (0, 1)], [(0, 1, 2)], '#ff6a13', FABRIC)
        k.box((-1.14, 0, .98), (.34, 1.5, .42), '#9aa0a4', GALV, bevel=.02); k.box((-1.14, 0, 1.2), (.38, 1.54, .035), '#aab0b4', GALV, bevel=.01); [k.box((-.96, y, 1.13), (.03, .09, .05), BLACK, CLEAN, bevel=.008) for y in (-.45, .45)]; k.cyl((-2.2, .45, .78), (-2.2, .45, 1.18), .16, '#b3261c', CLEAN); k.cyl((-2.2, .45, 1.18), (-2.2, .45, 1.26), .05, 'steel', GALV); k.box((-1.95, -.35, .94), (.62, .5, .32), '#d8641c', CLEAN, bevel=.03); k.box((-1.95, -.35, 1.11), (.66, .54, .04), BLACK, CLEAN, bevel=.012)
        if k.lod < 2: k.lathe([(.05, .78), (.15, .78), (.15, .8), (.12, .81), (.03, 1.3), (0, 1.3)], (-1.55, .5, 0), (0, 0, 1), 'orange', CLEAN); k.lathe([(.098, .95), (.07, 1.1)], (-1.55, .5, 0), (0, 0, 1), 'white', TAPE); k.torus((-2.45, -.45, .83), (0, 0, 1), .16, .035, '#2a5f8a', RUBBER)
        # Cabin.
        k.box((.1, 0, .66), (1.9, 1.56, .06), TRIM, RUBBER); k.box((-.52, 0, .8), (.46, 1.36, .2), SEAT, RUBBER, bevel=.05); k.box((-.76, 0, 1.12), (.14, 1.36, .56), SEAT, RUBBER, bevel=.05); k.box((1.0, 0, 1.07), (.32, 1.52, .26), TRIM, RUBBER, bevel=.05); k.box((.9, .38, 1.2), (.14, .4, .08), BLACK, RUBBER, bevel=.03); k.box((.835, .38, 1.15), (.01, .3, .09), '#9fd8e8', SCREEN, bevel=.003); k.box((.835, 0, 1.12), (.012, .26, .16), '#9fc4e8', SCREEN, bevel=.004); k.box((.35, 0, .86), (.8, .22, .22), TRIM, RUBBER, bevel=.03); k.cyl((.55, 0, .95), (.52, 0, 1.08), .012, BLACK, CLEAN); k.cyl((.52, 0, 1.08), (.518, 0, 1.12), .024, BLACK, RUBBER); k.box((.44, 0, 1.7), (.03, .2, .06), BLACK, CLEAN, bevel=.012)
    r.kit('body', fit, 'fittings'); seats(r, [(.28, .38, .72), (.28, -.38, .72)]); helm(r, (.76, .38, 1.13)); wheels(r, W, .4, .27); r.lamps += [V(2.8, .7, .9), V(2.8, -.7, .9)]; return r

BEACON = 29
def panes(r, quads):
    """Window glass, seen from both sides."""
    def f(k):
        for q in quads: q = [V(*a) for a in q]; n = unit(np.cross(q[1] - q[0], q[3] - q[0])); c = sum(q) / 4 - V(0, 0, 0); n = n if n @ (c - V(c[0] * .5, 0, 1.0)) > 0 else -n; k.add(q, [n] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], '#26313a', PANE); k.add([a - n * .004 for a in q], [-n] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], '#26313a', PANE)
    r.kit('body', f, 'glass')
PANE = 30

@rig
def car(lod):
    """Family SUV for the car parks and roads."""
    W = {'wheelFL': (1.42, .77, .36), 'wheelFR': (1.42, -.77, .36), 'wheelRL': (-1.36, .77, .36), 'wheelRR': (-1.36, -.77, .36)}; r = Rig(lod, [('body', None, (0, 0, .6)), ('helm', 'body', (.55, .36, 1.0))] + wheel_bones(W, ('wheelFL', 'wheelFR')))
    side = [(-2.2, .42), (2.05, .38), (2.28, .5), (2.32, .74), (2.16, .9), (1.05, 1.05), (.8, 1.08), (-2.2, 1.1), (-2.3, .8)]; plan = both_y([(-2.3, .72), (-1.9, .86), (1.3, .87), (1.95, .8), (2.2, .62), (2.32, .4)]); front = [(-.8, .34), (.8, .34), (.88, .52), (.9, .78), (.82, 1.14), (-.82, 1.14), (-.9, .78), (-.88, .52)]; base = road_body(side, plan, front, [(1.42, .37, .435), (-1.36, .37, .435)], .07)
    f = cut(base, block((-.45, 0, .95), (2.7, 1.46, .8), .05), block((2.36, 0, .66), (.2, .95, .16), .02), mirror_y(block((2.22, .66, .79), (.36, .32, .11), .025)), block((2.32, 0, .45), (.16, 1.1, .08), .02), mirror_y(block((-2.26, .74, .93), (.24, .3, .13), .02)), k=.012)
    paint(r, gaps(f, [[(.93, 1.1), (.92, .56), (.84, .46), (.05, .46), (0, .54), (0, 1.1)], [(-.03, 1.1), (-.03, .5), (-.75, .5), (-.98, .8), (-1.02, 1.1)], [(1.0, 1.06), (1.06, .98), (2.2, .84)]]), (-2.45, -.98, .28), (2.45, .98, 1.22), 22000, '#ffffff', h=.01)
    gh = both(poly([0, 2], [(1.15, 1.03), (.28, 1.55), (-.1, 1.63), (-1.55, 1.6), (-1.95, 1.48), (-2.2, 1.05)], .02), poly([1, 2], [(-.8, .95), (.8, .95), (.6, 1.66), (-.6, 1.66)], .02), k=.08); hol = both(poly([0, 2], [(1.08, .95), (.26, 1.5), (-.1, 1.575), (-1.53, 1.55), (-1.9, 1.44), (-2.12, .95)]), poly([1, 2], [(-.76, .85), (.76, .85), (.56, 1.61), (-.56, 1.61)]), k=.03)
    win = join(poly([0, 2], [(.86, 1.1), (.24, 1.47), (.04, 1.52), (.04, 1.1)], .012), poly([0, 2], [(-.06, 1.1), (-.06, 1.525), (-.92, 1.525), (-.98, 1.1)], .012), poly([0, 2], [(-1.08, 1.12), (-1.03, 1.52), (-1.5, 1.505), (-1.78, 1.42), (-1.82, 1.12)], .012)); wind = both(poly([1, 2], [(-.7, 1.08), (.7, 1.08), (.52, 1.52), (-.52, 1.52)], .02), span(0, .15, 1.4)); rear = both(poly([1, 2], [(-.66, 1.12), (.66, 1.12), (.52, 1.46), (-.52, 1.46)], .02), span(0, -2.4, -1.85))
    paint(r, cut(gh, hol, both(win, lambda p: .45 - np.abs(p[:, 1])), wind, rear, k=.006), (-2.35, -.9, 1.0), (1.3, .9, 1.7), 11000, '#ffffff', h=.009)
    panes(r, [[(1.12, -.72, 1.06), (1.12, .72, 1.06), (.28, .54, 1.53), (.28, -.54, 1.53)], [(-2.16, .68, 1.1), (-2.16, -.68, 1.1), (-1.93, -.54, 1.48), (-1.93, .54, 1.48)]] + [q for s in (1, -1) for q in ([(.9, s * .765, 1.09), (.03, s * .765, 1.09), (.03, s * .632, 1.53), (.23, s * .64, 1.485)], [(-.05, s * .765, 1.09), (-.99, s * .765, 1.09), (-.92, s * .632, 1.535), (-.05, s * .632, 1.535)], [(-1.07, s * .765, 1.1), (-1.85, s * .765, 1.1), (-1.79, s * .655, 1.43), (-1.02, s * .632, 1.53)])])
    def fit(k):
        k.box((0, 0, .4), (4., 1.3, .14), BLACK, GALV, bevel=.03); k.box((2.29, 0, .66), (.03, .95, .17), BLACK, CLEAN, bevel=0); [k.box((2.31, 0, z), (.02, .92, .014), '#9ca1a4', CHROME, bevel=.004) for z in np.linspace(.6, .72, [5, 3, 1][k.lod])]; k.box((2.33, 0, .66), (.015, .14, .06), '#c9ced1', CHROME, bevel=.01); plate(k, 2.34, .5, 1); plate(k, -2.335, .72, -1); k.box((-2.27, 0, .5), (.12, 1.36, .16), BLACK, CLEAN, bevel=.03)
        for s in (-1, 1): light(k, (2.05, s * .63, .79), (.2, .3, .085)); light(k, (-2.225, s * .74, .93), (.09, .25, .115), '#c21d12', TAIL, (-1, 0, 0)); mirror_arm(k, .86, s * .8, 1.08, s, .15); k.tube([V(-.05, s * .55, 1.66), V(-.1, s * .55, 1.69), V(-1.5, s * .55, 1.67), V(-1.55, s * .55, 1.63)], .014, '#8d9194', CHROME, seg=6); [k.box((x, s * .905, .97), (.16, .025, .03), '#c1c5c8', CHROME, bevel=.008) for x in (.2, -.76)]; k.box((-.0, s * .87, .42), (2., .06, .1), BLACK, CLEAN, bevel=.02)
        k.box((-.4, 0, .52), (2.6, 1.4, .05), TRIM, RUBBER); k.box((-.8, 0, .64), (.46, 1.26, .18), SEAT, RUBBER, bevel=.05); k.box((-1.05, 0, .96), (.14, 1.26, .54), SEAT, RUBBER, bevel=.05); k.box((.8, 0, .95), (.34, 1.4, .24), TRIM, RUBBER, bevel=.05); k.box((.62, 0, 1.0), (.012, .24, .14), '#9fc4e8', SCREEN, bevel=.004)
    r.kit('body', fit, 'fittings'); seats(r, [(.1, .36, .55), (.1, -.36, .55)]); helm(r, (.54, .36, 1.0), .175); wheels(r, W, .36, .23, tris=4400); return r

def cab_over(r, x0, x1, hw, z0, z1, color, tris=17000, arch=None):
    """Flat-fronted truck cab from x0 (back) to x1 (front), with windows, doors, and an interior."""
    zb = z0 + (z1 - z0) * .5; f = both(poly([0, 2], [(x0, z0), (x1 - .02, z0), (x1, z0 + .3), (x1 - .02, zb), (x1 - .26, z1 - .12), (x1 - .45, z1), (x0, z1)], .03), poly([0, 1], both_y([(x0, hw), (x1 - .3, hw), (x1 - .05, hw - .1), (x1 + .02, hw - .3)]), .04), poly([1, 2], [(-hw, z0), (hw, z0), (hw, zb), (hw - .06, z1), (-hw + .06, z1), (-hw, zb)], .03), k=.07)
    f = cut(f, both(poly([0, 2], [(x0 + .1, z0 + .28), (x1 - .1, z0 + .28), (x1 - .1, zb), (x1 - .33, z1 - .12), (x0 + .1, z1 - .1)], 0), lambda p: np.abs(p[:, 1]) - hw + .09, k=.02), k=.005); xd = x0 + .28; win = both(poly([0, 2], [(x1 - .17, zb + .1), (x1 - .34, z1 - .2), (xd + .08, z1 - .17), (xd + .08, zb + .02)], .02), lambda p: hw - .35 - np.abs(p[:, 1])); wind = both(poly([1, 2], [(-hw + .15, zb + .02), (hw - .15, zb + .02), (hw - .2, z1 - .2), (-hw + .2, z1 - .2)], .03), span(0, x1 - .6, x1 + .2)); f = cut(f, win, wind, k=.006); f = cut(f, block((x1, 0, z0 + .55), (.1, hw * 1.35, .34), .02), mirror_y(block((x1, hw - .32, z0 + .2), (.16, .4, .2), .02)), k=.01)
    if arch: f = cut(f, mirror_y(rod((arch[0], hw - .62, arch[1] + .03), (arch[0], hw + .3, arch[1] + .03), .66)), k=.015)
    paint(r, gaps(f, [[(x1 - .12, z0 + .1), (x1 - .13, zb + .05), (x1 - .32, z1 - .15), (xd, z1 - .12), (xd, z0 + .1), (x1 - .12, z0 + .1)]]), (x0 - .1, -hw - .12, z0 - .1), (x1 + .12, hw + .12, z1 + .1), tris, color, h=.0125)
    a, b = zb + .0, z1 - .18; panes(r, [[(x1 - .015, -hw + .13, a), (x1 - .015, hw - .13, a), (x1 - .215, hw - .18, b), (x1 - .215, -hw + .18, b)]] + [[(x1 - .15, s * (hw - .035), zb + .08), (xd + .06, s * (hw - .035), zb), (xd + .06, s * (hw - .065), z1 - .15), (x1 - .32, s * (hw - .065), z1 - .18)] for s in (1, -1)])
    def fit(k):
        k.box((x1 - .02, 0, z0 + .55), (.03, hw * 1.33, .33), BLACK, CLEAN, bevel=0); [k.box((x1 + .005, 0, z), (.025, hw * 1.28, .025), '#9ca1a4', CHROME, bevel=.006) for z in np.linspace(z0 + .42, z0 + .68, [6, 3, 2][k.lod])]; k.box((x1 + .02, 0, z0 + .02), (.2, hw * 2 - .06, .26), BLACK if color != '#ffffff' else '#c9cccd', CLEAN, bevel=.04); plate(k, x1 + .13, z0 + .02, 1)
        for s in (-1, 1):
            light(k, (x1 - .01, s * (hw - .32), z0 + .2), (.1, .38, .18)); k.box((x1 - .08, s * (hw - .02), z0 + .32), (.07, .06, .09), '#ff9a1a', TAIL, bevel=.012); [k.box((arch[0] + .84 if arch else xd + .4, s * (hw - .06), z0 - .02 - i * .2), (.4 if arch else .55, .2, .04), '#8d9194', DECK, bevel=.01) for i in (0, 1)]; k.tube([V(xd + .06, s * (hw + .02), z0 + .35), V(xd + .06, s * (hw + .07), z0 + .4), V(xd + .06, s * (hw + .07), zb + .2), V(xd + .06, s * (hw + .02), zb + .25)], .014, '#c1c5c8', CHROME, seg=6)
            k.tube([V(x1 - .28, s * (hw - .04), z1 - .2), V(x1 - .1, s * (hw + .2), z1 - .18), V(x1 - .1, s * (hw + .2), zb + .12), V(x1 - .16, s * hw, zb + .05)], .014, BLACK, CLEAN, seg=6); k.box((x1 - .1, s * (hw + .2), zb + .42), (.09, .22, .42), BLACK, CLEAN, bevel=.03); k.box((x1 - .149, s * (hw + .2), zb + .42), (.004, .18, .36), '#c4d2da', CHROME, bevel=0)
        [k.tube([V(x1 + .01, y, a - .02), V(x1 - .06, y + .5, a + .1)], .009, BLACK, RUBBER, seg=5) for y in (-hw + .35, -.1)]; k.box((x0 + .75, 0, z0 + .33), (1.2, hw * 1.8, .08), TRIM, RUBBER); k.box((x1 - .32, 0, zb - .12), (.34, hw * 1.82, .3), TRIM, RUBBER, bevel=.06); k.box((x1 - .505, hw - .5, zb - .02), (.012, .36, .14), '#9fd8e8', SCREEN, bevel=.004); k.box((x1 - .505, 0, zb - .08), (.012, .3, .18), '#9fc4e8', SCREEN, bevel=.004)
    r.kit('body', fit, 'fittings'); seats(r, [(x1 - 1.24, hw - .5, z0 + .52), (x1 - 1.24, .5 - hw, z0 + .52)]); helm(r, (x1 - .62, hw - .5, zb + .02), .22, 50)
def frame(k, x0, x1, z=.85):
    for s in (-1, 1): k.beam((x0, s * .42, z), (x1, s * .42, z), .24, '#33363a', 'C' if False else 'I')
    [k.box((x, 0, z), (.12, .84, .14), '#33363a', GALV, bevel=.01) for x in np.arange(x0 + .3, x1, 1.1)]
def axle(k, x, z, hw):
    k.cyl((x, -hw + .2, z), (x, hw - .2, z), .075, '#3a3d40', GALV); k.lathe([(0, -.2), (.16, -.14), (.2, 0), (.16, .14), (0, .2)], (x, 0, z), (0, 1, 0), '#3a3d40', GALV); [k.box((x, s * .5, z + .12 + i * .022), (1.0 - i * .16, .08, .02), '#3a3d40', GALV, bevel=.004) for s in (-1, 1) for i in range([5, 2, 0][k.lod])]
def duals(x, z, hw, n, bones): bones[f'wheel{n}L'] = (x, hw - .2, z); bones[f'wheel{n}R'] = (x, -hw + .2, z)

@rig
def fireengine(lod):
    """Refinery foam tender. Lockers, pump panel, ladder, hoses, and a roof monitor you can aim."""
    hw, R = 1.24, .52; W = {}; duals(2.75, R, hw, 'F', W); duals(-2.2, R, hw, 'R', W); r = Rig(lod, [('body', None, (0, 0, .9)), ('helm', 'body', (3.5, .74, 1.98)), ('turret', 'body', (-.1, 0, 3.1)), ('nozzle', 'turret', (-.1, 0, 3.42))] + wheel_bones(W, ('wheelFL', 'wheelFR'))); RED = '#ffffff'
    cab_over(r, 1.75, 4.15, hw, .78, 2.95, RED, 20000, (2.75, R)); arch = [rod((x, -2, R + .03), (x, 2, R + .03), .66) for x in (2.75, -2.2)]
    box = cut(block((-1.45, 0, 1.92), (6.2, hw * 2, 2.15), .035), *arch[1:], block((-1.45, 0, 2.95), (5.9, 1.9, .5), .03), *[mirror_y(block((x, hw, 1.68), (w, .16, 1.42), .015)) for x, w in ((.92, 1.2), (-.62, 1.5), (-3.62, 1.5))], mirror_y(block((-2.2, hw, 2.05), (1.2, .16, .62), .015)), k=.012); paint(r, box, (-4.7, -1.35, .7), (1.75, 1.35, 3.1), 17000, RED, h=.014)
    r.sculpt(both(lambda p: np.abs(np.hypot(p[:, 0] - 2.75, p[:, 2] - R - .03) - .7) - .035, lambda p: np.abs(np.abs(p[:, 1]) - hw) - .06, lambda p: .5 - p[:, 2], k=.01), (1.9, -1.4, .4), (3.6, 1.4, 1.4), .012, 2600, BLACK, RUBBER, 'body', name='body')
    def fit(k):
        frame(k, -4.4, 3.7); axle(k, 2.75, R, hw); axle(k, -2.2, R, hw); k.cyl((1.8, 0, .8), (-1.9, 0, .62), .05, 'steel', GALV); [k.box((-.2, s * .85, .72), (1.3, .55, .5), '#8d9194', GALV, bevel=.05) for s in (-1, 1)]
        for s in (-1, 1):
            for x, w in ((.92, 1.2), (-3.62, 1.5)):  # Roller shutters.
                n = [22, 8, 1][k.lod]; [k.box((x, s * (hw - .055), 1.68 - .7 + (i + .5) * 1.4 / n), (w - .02, .03, 1.4 / n * .86), '#b4b9bc', GALV, bevel=.006 if k.lod == 0 else 0) for i in range(n)]; k.box((x, s * (hw - .03), 1.02), (w * .8, .03, .035), 'steel', CHROME, bevel=.01)
            k.box((-2.2, s * (hw - .05), 2.05), (1.18, .02, .6), '#b4b9bc', GALV, bevel=0); k.box((-1.45, s * (hw + .004), 2.8), (6.1, .012, .12), '#f3d02a', TAPE, bevel=0); k.box((-1.45, s * (hw + .004), .92), (4.6 if False else 1.1, .012, .1), '#f3d02a', TAPE, bevel=0); k.box((2.9, s * (hw + .012), 1.62), (1.7, .012, .13), '#f3d02a', TAPE, bevel=0)
            # Pump panel: gauges, valves, and hose outlets.
            k.box((-.62, s * (hw - .06), 1.68), (1.48, .03, 1.4), '#9aa0a4', GALV, bevel=0)
            if k.lod < 2:
                for i in range(6): c = V(-1.12 + i * .2, s * (hw - .04), 2.2); k.cyl(c, c + V(0, s * .03, 0), .07, 'steel', CHROME); k.cyl(c + V(0, s * .03, 0), c + V(0, s * .034, 0), .058, '#f1efe6', CLEAN); k.box(c + V(.012, s * .036, .014), (.05, .003, .006), 'red', CLEAN, bevel=0)
                for i in range(4): c = V(-1.1 + i * .32, s * (hw - .05), 1.42); k.cyl(c, c + V(0, s * .12, -.03), .055, '#c9a24a', CHROME); k.cyl(c + V(0, s * .1, -.025), c + V(0, s * .16, -.04), .07, '#c9a24a', CHROME, seg=8); k.cyl(c + V(0, s * .02, .3), c + V(0, s * .1, .3), .014, 'steel', GALV); k.lathe([(0, 0), (.035, .01), (.035, .03), (0, .04)], c + V(0, s * .09, .3), (0, s, 0), ['red', 'blue', 'rail', 'green'][i], CLEAN)
                k.cyl((-.62, s * (hw - .05), 1.12), (-.62, s * (hw + .1), 1.12), .1, '#c9a24a', CHROME); k.cyl((-.62, s * (hw + .1), 1.12), (-.62, s * (hw + .13), 1.12), .115, BLACK, RUBBER)
            light(k, (-4.56, s * 1.05, 1.15), (.05, .22, .34), '#c21d12', TAIL, (-1, 0, 0)); k.tube([V(-4.5, s * .98, 1.4), V(-4.58, s * .98, 1.45), V(-4.58, s * .98, 2.6), V(-4.5, s * .98, 2.65)], .018, 'steel', CHROME, seg=6)
            [k.box((x, s * (hw - .1), 3.06), (.16, .1, .06), '#cfe0ff', HEAD, bevel=.012) for x in (1.2, -1.4, -4.0)]
        k.box((-4.56, 0, 1.75), (.03, 1.6, 1.7), '#b4b9bc', GALV, bevel=0); [k.add([(-4.58, y - .13 + d, 1.0), (-4.58, y + .13 + d, 1.0), (-4.58, y + .13 - d, 1.9), (-4.58, y - .13 - d, 1.9)], [(-1, 0, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], c, TAPE) for y, c, d in [(-.65, 'red', .1), (-.39, '#f3d02a', .1), (-.13, 'red', .1), (.13, '#f3d02a', .1), (.39, 'red', .1), (.65, '#f3d02a', .1)]]; k.box((-4.72, 0, .82), (.36, 2.3, .06), 'steel', DECK, bevel=.01); plate(k, -4.6, 2.1, -1)
        # Roof: walkway, hose bed, ladder, warning lights.
        k.box((-1.45, 0, 2.7), (5.85, 1.86, .04), '#8d9194', DECK, bevel=0); 
        for s in (-1, 1): k.tube([V(1.4, s * 1.12, 3.0), V(1.4, s * 1.12, 3.22), V(-4.3, s * 1.12, 3.22), V(-4.3, s * 1.12, 3.0)], .02, 'steel', CHROME, seg=6); [k.cyl((x, s * 1.12, 3.0), (x, s * 1.12, 3.22), .015, 'steel', CHROME, seg=5) for x in (.4, -.8, -2., -3.2)] if k.lod < 2 else None
        for y in (.5, .86): k.box((-1.9, y, 3.12), (4.6, .035, .07), '#b9bec1', GALV, bevel=.006)
        [k.cyl((x, .5, 3.12), (x, .86, 3.12), .016, '#b9bec1', GALV, seg=6) for x in np.linspace(-4.1, .3, [16, 8, 3][k.lod])]
        for j in range([5, 3, 1][k.lod]): k.tube([V(-1.2, -.85 + j * .13, 2.77), V(-4.1, -.85 + j * .13, 2.77), V(-4.2, -.85 + j * .13, 2.82), V(-4.1, -.85 + j * .13, 2.88), V(-1.2, -.85 + j * .13, 2.88)], .05, '#d8c79c' if j % 2 else '#c9a93a', FABRIC, seg=8)
        k.box((3.1, 0, 3.02), (.36, 2.1, .07), BLACK, CLEAN, bevel=.02); [k.box((3.1, y, 3.12), (.32, .3, .13), '#2a62ff' if i % 2 else '#ff2418', BEACON, bevel=.03) for i, y in enumerate((-.86, -.52, -.18, .18, .52, .86))]; [k.cyl((3.72, y, 2.93), (3.95, y, 2.9), .05, 'steel', CHROME) for y in (-.3, .3)]; [k.box((4.17, y, 1.05), (.02, .16, .08), '#2a62ff' if y > 0 else '#ff2418', BEACON, bevel=.01) for y in (-.55, .55)]
        k.cyl((-.1, 0, 2.7), (-.1, 0, 3.1), .1, 'red', CLEAN); k.flange((-.1, 0, 3.08), (0, 0, 1), .1)
    r.kit('body', fit, 'fittings')
    def turret(k): k.cyl((-.1, 0, 3.1), (-.1, 0, 3.24), .13, 'red', CLEAN); [k.tube([V(-.1, 0, 3.2), V(-.1, s * .16, 3.26), V(-.1, s * .16, 3.42), V(-.1, s * .05, 3.42)], .05, 'red', CLEAN) for s in (-1, 1)]; k.lathe([(0, 0), (.09, 0), (.09, .05), (0, .05)], (-.1, .2, 3.42), (0, 1, 0), BLACK, RUBBER)
    def nozzle(k): k.cyl((-.2, 0, 3.42), (.62, 0, 3.42), .062, 'red', CLEAN, r2=.05); k.lathe([(.05, .72), (.075, .75), (.095, 1.05), (.1, 1.12), (.08, 1.12), (.06, .9), (0, .9)], (-.1, 0, 3.42), (1, 0, 0), BLACK, CLEAN); k.torus((-.3, 0, 3.42), (1, 0, 0), .15, .014, BLACK, RUBBER, seg=20); k.cyl((-.3, 0, 3.42), (-.2, 0, 3.42), .03, 'steel', GALV)
    r.kit('turret', turret, 'monitor'); r.kit('nozzle', nozzle, 'monitor'); wheels(r, W, R, .34, truck=True, rim='#c3c7c9', tris=6200); r.lamps += [V(4.25, .9, .98), V(4.25, -.9, .98)]; return r

@rig
def tanker(lod):
    """Tractor and polished fuel trailer. The trailer bends at the hitch."""
    hw, R = 1.22, .5; W = {}; duals(5.55, R, hw, 'F', W); duals(2.55, R, hw, 'D', W); duals(1.3, R, hw, 'E', W); T = {}; duals(-4.3, R, hw, 'S', T); duals(-5.55, R, hw, 'T', T)
    r = Rig(lod, [('body', None, (4, 0, .9)), ('helm', 'body', (6.1, .72, 1.95)), ('trailer', 'body', (1.9, 0, 1.2))] + wheel_bones(W, ('wheelFL', 'wheelFR')) + [(n, 'trailer', c) for n, c in T.items()]); cab_over(r, 4.45, 6.75, hw, .8, 3.05, '#ffffff', 19000, (5.55, R))
    def tractor(k):
        frame(k, .8, 6.4); [axle(k, x, R, hw) for x in (5.55, 2.55, 1.3)]; [k.cyl((3.1, s * .85, .75), (4.3, s * .85, .75), .3, '#b9bec1', CHROME) for s in (-1, 1)]; [k.torus((x, s * .85, .75), (1, 0, 0), .305, .015, BLACK, RUBBER, seg=24) for x in (3.35, 4.05) for s in (-1, 1)] if k.lod < 2 else None; k.box((1.9, 0, 1.06), (1.0, .9, .1), '#4b4e52', GALV, bevel=.02)
        for s in (-1, 1): k.cyl((4.3, s * 1.02, 1.0), (4.3, s * 1.02, 3.35), .075, '#c1c5c8', CHROME); k.tube([V(4.3, s * 1.02, 3.35), V(4.22, s * 1.02, 3.5)], .075, '#c1c5c8', CHROME); [k.lathe([(.62, -.32), (.64, -.32), (.64, .32), (.62, .32)], (x, s * (hw - .2), R), (0, 1, 0), BLACK, RUBBER, arc=(0 if s < 0 else 0, 180)) for x in (2.55, 1.3)]; light(k, (.72, s * .7, .85), (.05, .3, .12), '#c21d12', TAIL, (-1, 0, 0))
        [k.tube([V(4.4, y, 1.7), V(3.6, y * 1.6, 1.3), V(2.8, y, 1.65)], .022, c, RUBBER, seg=6) for y, c in ((-.2, 'red'), (0, 'black'), (.2, 'blue'))]; k.box((5.6, 0, 3.12), (.3, 1.6, .06), BLACK, CLEAN, bevel=.02); [k.box((5.62, y, 3.17), (.2, .22, .07), '#ff9a1a', BEACON, bevel=.02) for y in (-.6, 0, .6)]
    r.kit('body', tractor, 'fittings')
    shell = join(loft((-6.45, 0, 2.18), (2.95, 0, 2.28), [(0, .98, .78, 0), (.02, 1.13, .9, 0), (.5, 1.2, .97, 0), (.98, 1.13, .9, 0), (1, .98, .78, 0)], side=(0, 1, 0), n=2.35), *[loft((x - .035, 0, 2.23), (x + .035, 0, 2.23), [(0, 1.215, .985, 0), (1, 1.215, .985, 0)], side=(0, 1, 0), n=2.35) for x in (-4.7, -2.95, -1.2, .55, 2.0)], k=.025); r.sculpt(shell, (-6.6, -1.35, 1.1), (3.1, 1.35, 3.4), .021, 15000, '#c9cdd0', CHROME, 'trailer', name='tank')
    def trailer(k):
        [k.beam((-6.2, s * .5, 1.18), (2.6, s * .5, 1.2), .2, '#4b4e52', 'I') for s in (-1, 1)]; [axle(k, x, R, hw) for x in (-4.3, -5.55)]; [k.lathe([(.62, -.32), (.64, -.32), (.64, .32), (.62, .32)], (x, s * (hw - .2), R), (0, 1, 0), BLACK, RUBBER, arc=(0, 180)) for x in (-4.3, -5.55) for s in (-1, 1)]
        for x in (-5.2, -3.6, -1.9, -.1, 1.4): k.cyl((x, 0, 3.1), (x, 0, 3.26), .28, 'steel', CHROME); k.lathe([(.3, 0), (.3, .035), (.1, .07), (0, .07)], (x, 0, 3.26), (0, 0, 1), '#b9bec1', CHROME); k.bolts((x, 0, 3.28), (0, 0, 1), .25, 10, .014, .03) if k.lod == 0 else None; k.box((x + .2, .2, 3.32), (.12, .06, .05), 'red', CLEAN, bevel=.01)
        k.box((-1.8, 0, 3.215), (8.2, .5, .025), '#8d9194', DECK, bevel=0); k.rail([V(-5.9, .62, 3.12), V(2.2, .62, 3.12)], h=.5, r=.018, color='steel', kick=False); [k.cyl((-6.5, s * .22, .9), (-6.35, s * .22, 3.3), .022, 'steel', CHROME, seg=6) for s in (-1, 1)]; [k.cyl((-6.47 + .15 * i / 9, -.22, 1. + i * .25), (-6.47 + .15 * i / 9, .22, 1. + i * .25), .016, 'steel', CHROME, seg=5) for i in range(10)] if k.lod < 2 else None
        for s in (-1, 1):
            k.tube([V(-3.4, s * 1.02, 1.12), V(2.0, s * 1.02, 1.15)], .1, '#b9bec1', CHROME); k.box((-.4, s * 1.18, .72), (4.4, .03, .3), '#b9bec1', GALV, bevel=.01); [k.box((x, s * 1.14, 1.25), (.09, .04, .05), '#ff9a1a', TAIL, bevel=.01) for x in np.arange(-6, 2.6, 1.7)]; light(k, (-6.55, s * .92, 1.02), (.05, .3, .14), '#c21d12', TAIL, (-1, 0, 0)); [k.box((x, s * .7, .72), (.12, .12, .7), '#6d7174', GALV, bevel=.01) for x in (.2,)]; k.box((.2, s * .7, .36), (.3, .26, .03), '#6d7174', GALV)
            c = V(-2.4, s * 1.215, 2.25); q = [(0, 0, .2), (.2, 0, 0), (0, 0, -.2), (-.2, 0, 0)]; k.add([c + V(*a) for a in q], [(0, s, 0)] * 4, [(0, 0)] * 4, [(0, 1, 2), (0, 2, 3)], 'red', TAPE)
        for i in range(4): x = -2.4 + i * .42; k.cyl((x, -.95, 1.0), (x, -1.2, .88), .06, 'steel', CHROME); k.cyl((x, -1.2, .88), (x, -1.25, .855), .085, ['red', 'rail', 'green', 'blue'][i], CLEAN); k.tube([V(x, -.95, 1.0), V(x, -.7, 1.1), V(x, -.55, 1.35)], .055, 'steel', CHROME)
        k.box((-6.55, 0, .75), (.12, 2.2, .16), '#dfe3e6', TAPE, bevel=.02); plate(k, -6.63, 1.1, -1)
    r.kit('trailer', trailer, 'fittings'); wheels(r, {**W, **T}, R, .36, truck=True, rim='#c3c7c9', tris=3900); r.lamps += [V(6.85, .9, 1.0), V(6.85, -.9, 1.0)]; return r

@rig
def forklift(lod):
    """Counterbalance forklift. The mast tilts and the forks lift."""
    W = {'wheelFL': (.62, .48, .34), 'wheelFR': (.62, -.48, .34), 'wheelRL': (-.92, .44, .27), 'wheelRR': (-.92, -.44, .27)}; r = Rig(lod, [('body', None, (0, 0, .6)), ('helm', 'body', (.36, 0, 1.28)), ('mast', 'body', (.95, 0, .35)), ('inner', 'mast', (.95, 0, .35)), ('forks', 'inner', (1.1, 0, .2))] + wheel_bones(W, ('wheelRL', 'wheelRR')))
    f = both(poly([0, 2], [(-1.42, .42), (-1.42, .95), (-1.3, 1.12), (-.35, 1.12), (-.3, .62), (.28, .56), (.42, 1.02), (.78, .98), (.8, .3), (-1.1, .26)], .03), lambda p: np.abs(p[:, 1]) - .5 + .06 * np.clip(-p[:, 0] - 1.1, 0, 1), k=.05); f = cut(f, rod((-.92, -1, .3), (-.92, 1, .3), .34), rod((.62, -1, .36), (.62, 1, .36), .41), mirror_y(block((-.85, .5, .86), (.7, .02, .2), .005)), k=.02); f = gaps(f, [[(-1.05, .4), (-1.05, 1.2)]])
    paint(r, f, (-1.55, -.6, .18), (.95, .6, 1.25), 15000, '#ffffff', h=.009); weight = cut(both(poly([0, 2], [(-1.5, .36), (-1.52, .9), (-1.36, 1.08), (-1.08, 1.08), (-1.08, .36)], .02), poly([0, 1], both_y([(-1.54, .3), (-1.4, .5), (-1.08, .53)]), .02), k=.06), block((-1.55, 0, .72), (.2, .18, .16), .02), rod((-.92, -1, .3), (-.92, 1, .3), .34), k=.02); r.sculpt(weight, (-1.65, -.62, .28), (-1., .62, 1.2), .009, 5000, '#2b2d30', BODY, 'body', name='weight')
    def fit(k):
        k.box((.02, 0, .6), (.62, .92, .03), BLACK, DECK, bevel=.005); k.box((.5, 0, 1.06), (.26, .74, .16), TRIM, RUBBER, bevel=.04); [k.cyl((.48, -.2 - i * .06, 1.12), (.44, -.2 - i * .06, 1.3), .009, BLACK, CLEAN, seg=6) or k.lathe([(0, 0), (.02, .012), (0, .04)], (.44, -.2 - i * .06, 1.29), (0, 0, 1), BLACK, RUBBER) for i in range(3)] if k.lod < 2 else None; k.box((.41, .2, 1.16), (.03, .14, .1), '#9fd8e8', SCREEN, bevel=.01)
        for s in (-1, 1): k.tube([V(.7, s * .46, 1.0), V(.42, s * .46, 2.1), V(-.85, s * .44, 2.12), V(-1.12, s * .44, 1.1)], .032, BLACK, CLEAN, seg=[10, 6, 4][k.lod], bend=.1); light(k, (.66, s * .46, 1.75), (.08, .14, .12)); light(k, (-1.13, s * .4, 1.42), (.05, .1, .16), '#c21d12', TAIL, (-1, 0, 0)); k.box((.2, s * .5, .44), (.34, .1, .04), BLACK, DECK, bevel=.01)
        [k.box((x, 0, 2.125), (.035, .9, .03), BLACK, CLEAN, bevel=.006) for x in np.linspace(-.8, .38, [11, 6, 3][k.lod])]; k.cyl((-.9, 0, 2.13), (-.9, 0, 2.18), .06, BLACK, CLEAN); k.lathe([(.055, 0), (.055, .08), (.03, .11), (0, .11)], (-.9, 0, 2.18), (0, 0, 1), '#ff9a1a', BEACON); k.cyl((-1.2, .0, 1.16), (-1.2, .0, 1.34), .16, '#d9dcdc', CLEAN) if False else k.cyl((-1.2, -.42, 1.32), (-1.2, .42, 1.32), .155, '#d9dcdc', CLEAN); [k.torus((-1.2, y, 1.32), (0, 1, 0), .16, .012, BLACK, RUBBER, seg=20) for y in (-.24, .24)]; [k.box((-.85, s * .515, .86), (.66, .008, .16), BLACK, CLEAN, bevel=0) for s in (-1, 1)]; k.cyl((.62, -.4, .34), (.62, .4, .34), .08, 'dark', GALV); k.cyl((-.92, -.36, .27), (-.92, .36, .27), .06, 'dark', GALV)
    r.kit('body', fit, 'fittings')
    seats(r, [(-.36, 0, 1.12)], .9); helm(r, (.3, 0, 1.36), .17, 55)
    def mast(k):
        for s in (-1, 1): k.box((.98, s * .36, 1.25), (.13, .035, 2.05), BLACK, CLEAN, bevel=.006); k.box((1.03, s * .335, 1.25), (.025, .07, 2.05), BLACK, CLEAN, bevel=.004); k.cyl((.9, s * .22, .3), (.9, s * .22, 1.6), .035, BLACK, CLEAN); k.cyl((.35, s * .32, .72), (.92, s * .32, .8), .03, 'steel', CHROME)
        [k.box((.97, 0, z), (.06, .72, .1), BLACK, CLEAN, bevel=.01) for z in (.3, 1.3, 2.24)]
    def inner(k):
        for s in (-1, 1): k.box((1.0, s * .295, 1.26), (.1, .03, 2.0), '#3a3d41', CLEAN, bevel=.005); k.cyl((.9, s * .22, 1.6), (.9, s * .22, 2.2), .024, '#d7dbdd', CHROME); [k.box((.93, s * .12, .32 + i * .055), (.018, .026, .034), '#6d6a64', GALV, bevel=0) for i in range([34, 12, 0][k.lod])]
        [k.box((.99, 0, z), (.05, .58, .08), '#3a3d41', CLEAN, bevel=.008) for z in (.34, 2.2)]
    def forks(k):
        [k.box((1.08, 0, z), (.045, .98, .1), BLACK, CLEAN, bevel=.008) for z in (.2, .58)]; [k.box((1.08, y, .39), (.03, .04, .3), BLACK, CLEAN, bevel=0) for y in (-.3, .3)]; [k.cyl((1.09, y, .6), (1.09, y, 1.28), .016, BLACK, CLEAN, seg=6) for y in np.linspace(-.46, .46, [8, 5, 2][k.lod])]; k.cyl((1.09, -.47, 1.28), (1.09, .47, 1.28), .02, BLACK, CLEAN)
        for s in (-1, 1): k.box((1.13, s * .27, .36), (.05, .11, .6), '#3b3d3f', GALV, bevel=.008); q = [V(1.1, 0, .05), V(2.2, 0, .055), V(2.2, 0, .067), V(1.1, 0, .1)]; hull(k, [[a + V(0, s * .27 + w, 0) for a in q] for w in (-.055, .055)], '#6a6d70', GALV)
    r.kit('mast', mast, 'mast'); r.kit('inner', inner, 'mast'); r.kit('forks', forks, 'mast'); wheels(r, {k: v for k, v in W.items() if 'F' in k[5:6]}, .34, .26, truck=True, rim='#d9dcdc'); wheels(r, {k: v for k, v in W.items() if 'R' == k[5:6]}, .27, .2, truck=True, rim='#d9dcdc'); r.lamps += [V(.72, .46, 1.75), V(.72, -.46, 1.75)]; return r
