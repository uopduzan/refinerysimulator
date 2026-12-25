"""Truck loading rack: two road tankers either side of a raised gantry with loading arms.

Flow: product enters west and runs along the island. Each arm has its own meter and set-stop valve, a riser through
the platform, and a boom that swings over a tanker hatch. Vapour pushed out of the tankers goes to the carbon beds
in the north. Additives are dosed from the bund in the south, through a covered trench under the lane.
"""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *
from .terminal import bollard, cabinet, gauge, grating, hut, paint, prism, smooth, wheel

COLS = ('red', 'rail', 'green', 'blue')
Y0, REACH, DECK_Z = .6, 4.1, 4.3        # gantry centre line, distance to each lane, platform height
HATCHES = (-4.5, -2.6, -.7, 1.2)        # hatch positions along a tanker, from its middle


def truck(k, x, y, cab='red', tank='white', cls=PAINT, side=1, loading=()):
    """Road tanker facing east. `side` is where the gantry stands; `loading` lists the open hatches."""
    k.tag = 'trucks'; X = lambda a, b=0, c=0: V(x + a, y + b, c); d = V(1, 0, 0); at = (x, y, 0); c = -1.7; z = 2.35; r = 1.13
    fender = lambda q, s, R, w: k.lathe([(R, -w), (R, w), (R + .04, w), (R + .04, -w), (R, -w)], X(q, s * .92, .68), (0, 1, 0), 'black', seg=[14, 8, 6][k.lod], arc=(12, 168))
    # running gear
    for s in (-1, 1):
        k.beam(X(-6.3, s * .42, 1.08), X(2.6, s * .42, 1.08), .22, 'dark', up=(0, 0, 1)); k.beam(X(.1, s * .4, .86), X(6.6, s * .4, .86), .22, 'black')
        for q in (-5.5, -4.25, .9, 2.15): wheel(k, X(q, s * 1.2, .67), (0, s, 0), .52, .56); fender(q, s, .6, .3)
        wheel(k, X(5.75, s * 1.18, .67), (0, s, 0), .52, .32); [k.box(X(q, s * .92, .62), (.03, .56, .62), 'black', bevel=0) for q in (-6.2, .2)]
    for q in (-5.5, -4.25, .9, 2.15, 5.75) if not k.lod else (): k.cyl(X(q, -.9, .67), X(q, .9, .67), .09, 'dark', seg=8)
    # tank barrel, stiffening rings, livery stripe, saddles, catwalk
    n = [44, 20, 12][k.lod]; k.lathe([(0, -4.55), (.3, -4.54), (.6, -4.5), (1., -4.32), (r - .02, -4.12), (r, -3.95)] + [(r, q) for q in np.linspace(-3, 3, 7)] + [(r, 3.95), (r - .02, 4.12), (1., 4.32), (.6, 4.5), (.3, 4.54), (0, 4.55)], X(c, 0, z), d, tank, cls, seg=n)
    [k.lathe([(r, -.045), (r + .035, -.045), (r + .035, .045), (r, .045)], X(c + q, 0, z), d, 'galv', GALV, seg=n) for q in (-3.9, -1.95, 0, 1.95, 3.9)]
    for a in (0, 180): k.lathe([(r + .012, -3.8 + i * 1.52) for i in range(6)], X(c, 0, z), d, cab, seg=4, arc=(a - 9, a + 9)); k.lathe([(r + .012, -3.8), (r + .012, 3.8)], X(c, 0, z), d, cab, seg=2, arc=(a - 14, a - 12)) if k.lod < 2 else None
    for q in (-5.6, -4.1, -1.9, .2, 2.0): k.box(X(q, 0, 1.24), (.16, 1.5, .28), 'dark', bevel=0)
    zt = z + r; k.box(X(c, 0, zt + .04), (8., .62, .05), 'galv', DECK, bevel=0, grid=1.5)
    for s in (-1, 1): k.box(X(c, s * .46, zt + .03), (8., .05, .24), 'galv', GALV, bevel=0, grid=2.)
    for i, h in enumerate(HATCHES):
        p = X(h, 0, zt); k.cyl(p, p + V(0, 0, .2), .3, 'dark', seg=[20, 12, 8][k.lod])
        if k.lod == 2: continue
        k.torus(p + V(0, 0, .2), (0, 0, 1), .28, .035, 'galv', side=4)
        if i in loading: k.disc(p + V(0, 0, .205), (0, 0, 1), .26, 'black'); k.lathe([(0, 0), (.29, 0), (.29, .05), (0, .09)], p + V(.36, 0, .47), (.96, 0, .28), 'galv', GALV)
        else: k.lathe([(.29, 0), (.29, .05), (0, .1)], p + V(0, 0, .2), (0, 0, 1), 'galv', GALV); k.box(p + V(0, 0, .3), (.44, .06, .05), 'dark', bevel=0)
        if k.lod < 2: k.cyl(p + V(.55, -.2, 0), p + V(.55, -.2, .2), .09, cab, seg=8)
    # product couplings, hose tube, landing legs, side guards
    for s in (-1, 1):
        k.box(X(-1.7, s * .98, 1.02), (1.9, .22, .52), 'galv', GALV); k.cyl(X(-.6, s * 1.0, 1.16), X(-.6 + .85, s * 1., 1.16), .11, 'grey', seg=10)
        if k.lod < 2: [(k.lathe([(.12, 0), (.12, .12), (.15, .12), (.15, .2), (0, .2)], X(-2.35 + i * .43, s * 1.09, .98), (0, s, 0), COLS[i])) for i in range(4)]
        if k.lod == 2: continue
        k.box(X(-.3, s * .62, .72), (.14, .14, .9), 'dark'); k.box(X(-.3, s * .62, .3), (.34, .34, .06), 'dark'); [k.box(X(-3.0, s * 1.14, h), (.9, .05, .1), 'galv', GALV, bevel=0) for h in (.62, .9)]
    # tail: ladder, bumper, lights, hazard placard
    if k.lod < 2: [k.box(X(-6.32, .5 + s * .2, 2.1), (.04, .05, 2.7), 'galv', GALV, bevel=0) for s in (-1, 1)]; [k.cyl(X(-6.32, .3, h), X(-6.32, .7, h), .02, 'galv', GALV, seg=5, caps=False) for h in np.arange(1., 3.4, .32 * (1 + k.lod))]
    k.box(X(-6.42, 0, .72), (.14, 2.3, .2), 'galv', GALV); [k.box(X(-6.42, s * .85, 1.05), (.1, .42, .18), 'red', bevel=0) for s in (-1, 1)]; k.box(X(-6.42, 0, 1.12), (.1, .5, .3), 'dark')
    e = .5 ** .5; [k.box(p, (.3, .03, .3), 'orange', bevel=0, axes=np.array([[e, 0, e], [0, 1, 0], [-e, 0, e]])) for p in (X(-5.9, -.62, 1.22), X(-5.9, .62, 1.22))]; k.box(X(-6.27, -.45, 2.35), (.04, .34, .34), 'orange', bevel=0, axes=np.array([[1, 0, 0], [0, e, e], [0, -e, e]]))
    # tractor: hood, cab, sleeper
    prism(k, [(5.1, 1.0), (6.82, 1.0), (6.95, 1.35), (6.86, 1.84), (6.5, 1.98), (5.1, 2.2)], -.82, .82, cab, at, b=.12); prism(k, [(4.0, .95), (5.28, .95), (5.32, 2.15), (4.86, 2.95), (4., 3.02)], -1.12, 1.12, cab, at, b=.09); prism(k, [(3.08, .95), (4.04, .95), (4.04, 3.3), (3.86, 3.42), (3.08, 3.42)], -1.12, 1.12, cab, at, b=.09); prism(k, [(4.0, 2.98), (4.8, 2.98), (4.06, 3.4), (4., 3.4)], -.85, .85, cab, at, b=.05)
    t, nn = unit(V(-.46, 0, .8)), unit(V(.8, 0, .46)); k.box(X(5.09, 0, 2.55) + nn * .025, (.05, 1.96, .78), 'black', axes=np.array([nn, [0, 1, 0], t]), bevel=.02); k.box(X(5.09, 0, 2.55) + nn * .04, (.05, .05, .78), cab, axes=np.array([nn, [0, 1, 0], t]), bevel=0); k.box(X(4.98, 0, 3.02), (.42, 2., .05), 'black', bevel=0)
    for s in (-1, 1):
        ys = sorted((s * 1.11, s * 1.135)); prism(k, [(4.22, 2.12), (5.16, 2.12), (4.84, 2.78), (4.22, 2.78)], *ys, 'black', at, b=0); prism(k, [(3.3, 2.3), (3.85, 2.3), (3.85, 2.75), (3.3, 2.75)], *ys, 'black', at, b=0)
        if not k.lod: [k.box(X(q, s * 1.125, 1.75), (.02, .02, 1.5), 'black', bevel=0) for q in (4.14, 5.22)]; k.box(X(4.3, s * 1.15, 1.95), (.2, .05, .05), 'galv', GALV, bevel=0)
        k.lathe([(.32, 0), (.34, .03), (.34, 1.27), (.32, 1.3), (0, 1.3)], X(3.05, s * .92, .84), d, 'galv', GALV); k.disc(X(3.05, s * .92, .84), -d, .32, 'galv', GALV); [k.torus(X(q, s * .92, .84), d, .345, .02, 'dark', side=4) for q in (3.35, 4.05) if not k.lod]; [k.box(X(4.75, s * 1.0, h), (.7, .34, .05), 'galv', DECK, bevel=0) for h in (.62, .95)]
        k.lathe([(.62, -.2), (.62, .2), (.68, .2), (.68, -.2), (.62, -.2)], X(5.75, s * .97, .67), (0, 1, 0), cab, seg=[18, 10, 6][k.lod], arc=(-5, 165)); k.box(X(6.55, s * .97, 1.28), (.5, .42, .42), cab, bevel=.08); k.box(X(6.8, s * .97, 1.32), (.06, .32, .24), 'lamp', LAMP, bevel=0); k.box(X(6.8, s * .97, 1.14), (.05, .3, .08), 'orange', bevel=0)
        k.tube([X(5.0, s * 1.1, 2.5), X(5.18, s * 1.42, 2.5), X(5.18, s * 1.42, 2.2)], .025, 'black', seg=5) if not k.lod else None; k.box(X(5.18, s * 1.42, 2.42), (.09, .24, .55), 'black', bevel=.03)
        k.cyl(X(2.93, s * .95, 1.0), X(2.93, s * .95, 3.95), .075, 'galv', GALV, seg=12); k.lod < 2 and k.cyl(X(2.93, s * .95, 1.7), X(2.93, s * .95, 3.1), .12, 'steel', GALV, seg=12); k.tube([X(4.2, s * .5, 3.12), X(4.7, s * .5, 3.12)], .04, 'galv', GALV, seg=6) if not k.lod else None
    k.box(X(6.98, 0, .82), (.2, 2.34, .38), 'galv', GALV, bevel=.06); k.box(X(6.92, 0, 1.44), (.06, 1.02, .72), 'black', bevel=0)
    if not k.lod: [k.box(X(6.965, 0, 1.14 + i * .1), (.04, .98, .035), 'galv', GALV, bevel=0) for i in range(7)]; [k.box(X(4.86, q, 3.03), (.12, .12, .07), 'orange', bevel=0) for q in (-.9, -.45, 0, .45, .9)]
    k.box(X(6.965, 0, 1.84), (.05, 1.12, .07), 'galv', GALV, bevel=0); k.cyl(X(2.3, 0, 1.), X(2.3, 0, 1.2), .5, 'dark'); core(k, 1., 8.4, (x + c, y, z), '#e3b21c', '#f3dc8a', True)

def arm(k, x, s, color, down):
    """One loading arm: meter and set-stop valve on the island, riser, swivel, boom, and drop tube."""
    k.tag = 'arms'; y = Y0 + s * .62; ty = Y0 + s * REACH; A = V(x, y, 5.45); o = V(0, s, 0); z = V(0, 0, 1)
    k.pipe([(x, Y0, .82), (x, y, .82), A], .11, color, PAINT, bend=.22, flanges=(.16, .36, .47) if not k.lod else (), step=0); k.lod < 2 and k.valve((x, y, 1.2), z, .11, up=o)
    k.lathe([(.11, -.42), (.26, -.42), (.26, -.34), (.21, -.3), (.21, .3), (.26, .34), (.26, .42), (.11, .42)], (x, y, 2.02), z, 'blue'); k.box(V(x, y, 2.05) + o * .3, (.28, .22, .34), 'white', bevel=.03); k.box(V(x, y, 2.08) + o * .415, (.2, .01, .14), 'black', bevel=0); k.lathe([(.11, -.24), (.2, -.2), (.2, .2), (.11, .24)], (x, y, 2.86), z, 'grey'); k.box(V(x, y, 2.9) + o * .26, (.16, .16, .26), 'red', bevel=.02)
    if k.lod == 2: k.pipe([A, V(x, Y0 + s * 2.4, 6.), V(x, Y0 + s * (REACH if down else 2.5), 5.3), V(x, Y0 + s * (REACH if down else 2.5), 3.6)], .12, color, PAINT, step=0); return
    k.lathe([(.12, -.16), (.2, -.12), (.2, .12), (.12, .16)], A, z, 'grey'); k.lathe([(.12, -.24), (.17, -.2), (.17, .2), (.12, .24)], A + z * .12, (1, 0, 0), 'grey')
    B, C = (V(x, Y0 + s * 2.5, 5.95), V(x, ty, 5.35)) if down else (V(x, Y0 + s * 1.95, 6.55), V(x, Y0 + s * 2.35, 5.3)); D = V(C[0], C[1], 3.5 if down else 3.55)
    k.pipe([A + z * .12, B, C, D + z * 1.0], .095, color, PAINT, bend=.25, step=0); k.lathe([(.1, -.18), (.16, -.14), (.16, .14), (.1, .18)], B, (1, 0, 0), 'grey'); k.cyl(D + z * 1.12, D, .085, 'alu', GALV, seg=14); k.lathe([(.09, 0), (.16, .02), (.16, .3), (.09, .36)], D + z * .8, z, 'grey'); k.tube([D + z * 1.0 - o * .1, D + z * 1.0 - o * .5], .025, 'black', seg=6)
    m = A + (B - A) * .45; q = A - o * .5 + z * .42; k.cyl(q, q + (m - q) * .7, .1, 'rail', seg=12); k.cyl(q, m, .035, 'galv', GALV, seg=6); k.beam(A + z * .1, q, .08, 'dark', 'L')  # balance spring

def preset(k, p, s, color):
    """Batch controller on a post, facing the middle of the platform."""
    if k.lod == 2: return
    k.beam(p, p + V(0, 0, 1.1), .08, 'dark'); k.box(p + V(0, -s * .05, 1.3), (.4, .22, .5), 'white', bevel=.04); k.box(p + V(0, -s * .17, 1.36), (.28, .02, .2), 'black', bevel=0); k.box(p + V(0, -s * .17, 1.16), (.2, .02, .08), color, bevel=0)

def gantry(k):
    k.tag = 'gantry'; x0, x1 = -8.2, 6.6; cols = (-7.7, -3.0, 1.75, 6.25); w = 1.35
    k.box((-1.2, Y0, .3), (16.2, 2.5, .34), 'concrete', CONCRETE, grid=1.2)
    if k.lod < 2:  # striped kerb
        for s in (-1, 1): [k.box((-9.2 + (i + .5) * .8, Y0 + s * 1.26, .3), (.8, .06, .3), 'rail' if i % 2 else 'black', bevel=0) for i in range(20)]
    for x in cols:
        k.beam((x, Y0, .45), (x, Y0, 7.55), .32, 'rail'); k.box((x, Y0, .55), (.6, .6, .1), 'dark'); k.beam((x, Y0 - 1.95, 7.16), (x, Y0 + .55, 7.54), .24, 'rail'); k.beam((x, Y0 - .85, 4.02), (x, Y0 + .85, 4.02), .24, 'rail')
        k.beam((x, Y0, 6.1), (x, Y0 - 1.4, 7.16), .14, 'rail', 'L')
    k.deck(x0, Y0 - .9, x1, Y0 + .9, DECK_Z, rails='w'); k.stairs((11., Y0, .15), (x1, Y0, DECK_Z), 1.); k.rail([(x1, Y0 + .55, DECK_Z), (x1, Y0 + .9, DECK_Z)]); k.rail([(x1, Y0 - .9, DECK_Z), (x1, Y0 - .55, DECK_Z)]); k.beam((8.8, Y0 - .45, .15), (8.8, Y0 - .45, 2.1), .12, 'rail'); k.beam((8.8, Y0 + .45, .15), (8.8, Y0 + .45, 2.1), .12, 'rail')
    # roof: a frame leaning south, sheeted over the west bays only, so the game camera still sees the north tanker
    sl = .15; ax = np.array([[1, 0, 0], [0, 1, sl], [0, -sl, 1]]) / np.array([[1], [math.hypot(1, sl)], [math.hypot(1, sl)]]); L = x1 - x0 + .5; m = (x0 + x1) / 2; zr = lambda q: 7.62 + (q + .75) * sl
    [k.beam((x0 - .2, Y0 + q, zr(q)), (x1 + .2, Y0 + q, zr(q)), .16, 'rail') for q in (-1.85, -.7, .45)]; xe = -3.; k.box(((x0 - .25 + xe) / 2, Y0 - .7, zr(-.7) + .12), (xe - x0 + .25, 2.6, .07), 'white', grid=1.2, axes=ax, bevel=0)
    if not k.lod: [k.box((x0 - .2 + i * .52, Y0 - .7, zr(-.7) + .17), (.07, 2.6, .06), 'white', bevel=0, axes=ax) for i in range(int((xe - x0 + .2) / .52) + 1)]
    if k.lod < 2: [k.beam((x, Y0 - 1.95, zr(-1.95) + .1), (x, Y0 + .5, zr(.5) + .1), .1, 'rail', 'L') for x in np.arange(xe + 1.2, x1 + .3, 1.2)]
    for i in range(4): k.box((m + (i - 1.5) * L / 4, Y0 - 2.03, zr(-2.) - .02), (L / 4 - .02, .08, .5), COLS[i], bevel=0, grid=1.5)
    k.tube([(x0 - .2, Y0 - 2.13, zr(-2.) - .2), (x1 + .5, Y0 - 2.13, zr(-2.) - .2)], .07, 'grey', seg=8)
    [k.box((x, Y0 + q, zr(q) - .14), (.9, .2, .1), 'lamp', LAMP, bevel=0) for x in (-5.4, -.6, 4.) for q in (-1.5, .3)]
    # folding bridges with a safety cage over the open hatches
    for s, x in ((-1, 1.15), (1, .25)):
        ty = Y0 + s * REACH; a, b = V(x, Y0 + s * .9, DECK_Z), V(x, ty - s * .75, 3.72); d = unit(b - a); ax = np.array([[1, 0, 0], d, np.cross([1, 0, 0], d)]); k.box((a + b) / 2, (.8, float(np.linalg.norm(b - a)), .06), 'galv', DECK, bevel=0, axes=ax, grid=1.2); [k.rail([a + V(t * .4, 0, 0), b + V(t * .4, 0, 0)], kick=False) for t in (-1, 1)]
        h = 3.74; u, v = x - 1.35, x + 1.35; ya, yb = ty - s * .75, ty + s * .72; k.rail([(x - .4, ya, h), (u, ya, h), (u, yb, h), (v, yb, h), (v, ya, h), (x + .4, ya, h)], kick=False); k.cyl((x - .55, Y0 + s * .95, DECK_Z + .1), (x + .55, Y0 + s * .95, DECK_Z + .1), .09, 'dark', seg=10)
        k.rail([(x0, Y0 + s * .9, DECK_Z), (x - .4, Y0 + s * .9, DECK_Z)]); k.rail([(x + .4, Y0 + s * .9, DECK_Z), (x1, Y0 + s * .9, DECK_Z)])

def rack_piping(k, arms):
    k.tag = 'supply'; k.pipe([(-9.3, 0, PORT_Z), (-9.3, 0, .82), (-9.3, Y0, .82), (4.9, Y0, .82)], .26, 'steel', GALV, bend=.4, caps=True, flanges=(.12, .3), step=1.5); [k.box((x, Y0, .5), (.3, .5, .2), 'dark') for x in (-8., -5., -3.7, 0, 4.4)]
    k.cyl((-6.4, Y0, .55), (-6.4, Y0, 1.6), .42, 'green', step=.5); k.flange((-6.4, Y0, 1.62), (0, 0, 1), .42, 'green', PAINT, blind=True); k.valve((-5.2, Y0, .82), (1, 0, 0), .26); gauge(k, (-7.3, Y0, 1.05))
    for i, (x, s, c, down) in enumerate(arms): arm(k, x, s, c, down); preset(k, V(x + .42, Y0 + s * .74, DECK_Z), s, c)
    # vapour line: along the roof beam, over the north lane, down to the carbon beds
    k.tag = 'vapour'; zv = 6.7; k.pipe([(5.4, Y0 + .3, zv), (-8.9, Y0 + .3, zv), (-8.9, 7.7, zv), (-8.9, 7.7, 1.3), (-4.7, 7.7, 1.3)], .17, 'orange', PAINT, bend=.45, caps=True, flanges=(.42, .5, .72), step=2.); k.flange((-4.75, 7.7, 1.3), (1, 0, 0), .17, 'orange', PAINT, blind=True)
    k.beam((-8.9, 7.1, .15), (-8.9, 7.1, zv - .2), .2, 'frame'); k.box((-8.9, 7.1, .3), (.6, .6, .3), 'concrete', CONCRETE); k.beam((-8.9, 7.1, zv - .24), (-8.9, 7.9, zv - .24), .14, 'frame'); [k.beam((x, Y0, zv - .22), (x, Y0 + .5, zv - .22), .1, 'dark', 'L') for x in (-7.7, -3., 1.75)]; k.beam((-7.7, Y0 + .3, zv - .22), (-9.1, Y0 + .3, zv - .22), .12, 'dark')
    for s, x in ((-1, -4.7), (1, -3.9)):  # vapour hoses to the tail of each tanker
        t = Y0 + s * (REACH - .9); k.pipe([(x, Y0 + .3, zv), (x, Y0 + s * 1.1, zv), (x, Y0 + s * 1.1, 4.7)], .08, 'orange', PAINT, bend=.2, step=0); k.tube([(x, Y0 + s * 1.1, 4.7), (x, Y0 + s * 1.15, 3.4), (x + .1, Y0 + s * 1.5, 2.3), (x + .2, Y0 + s * 2.1, 1.6), (x + .3, t - s * .3, 1.1), (x + .35, t + s * .1, 1.12)], .07, 'black', bend=.8, seg=8); k.cyl((x + .35, t - s * .1, 1.12), (x + .35, t + s * .3, 1.12), .11, 'orange', seg=10)
    for s, x in ((-1, 1.75), (1, 1.75)):  # earthing reels
        k.box((x, Y0 + s * .26, 1.75), (.4, .2, .5), 'rail', bevel=.03); k.torus((x, Y0 + s * .4, 1.72), (0, 1, 0), .15, .05, 'black', seg=12); k.tube([(x, Y0 + s * .4, 1.58), (x - .5, Y0 + s * 1.6, .9), (x - .9, Y0 + s * (REACH - 1.0), 1.05)], .02, 'rail', bend=.6, seg=5)

def recovery(k):
    """Vapour recovery: two carbon beds that take turns, their valves, a vacuum pump skid, and a vent."""
    k.tag = 'vapour'; y = 9.6
    k.box((-5.5, 9.3, .25), (8.2, 3.6, .24), 'concrete', CONCRETE, grid=1.2)
    for i, x in enumerate((-7.8, -5.6)):
        for a in (45, 135, 225, 315): p = V(x, y, 0) + polar(.78, a); k.beam(p + V(0, 0, .35), p + V(0, 0, 1.7), .16, 'frame'); 
        k.lathe([(a, -b) for a, b in k.head(.9)[::-1]] + [(.9, i * .7) for i in range(6)] + [(a, 3.5 + b) for a, b in k.head(.9)[1:]], (x, y, 1.75), (0, 0, 1), 'white', PAINT); k.lathe([(.905, 0), (.912, 0), (.912, .45), (.905, .45)], (x, y, 4.1), (0, 0, 1), 'orange'); [k.lathe([(.9, -.05), (.95, -.05), (.95, .05), (.9, .05)], (x, y, h), (0, 0, 1), 'dark') for h in (1.8, 5.2)]; k.manway((x, y - .88, 3.3), (0, -1, 0), .3)
        k.pipe([(x, y, 1.45), (x, y, .85), (x, 7.7, .85), (x, 7.7, 1.3)], .12, 'orange', PAINT, bend=.25); k.valve((x, 8.35, .85), (0, 1, 0), .12); k.pipe([(x, y, 5.6), (x, y, 6.5), (-4.1, y, 6.5)] if not i else [(x, y, 5.6), (x, y, 6.5)], .12, 'steel', GALV, bend=.3); gauge(k, (x + .4, y - .8, 4.75), .1); k.ladder((x + 1.1, y, .37), 5.1, (1, 0, 0), cage=False) if i else None; core(k, .75, 3.6, (x, y, 3.5), '#e8d06a', '#cfd6da')
    k.pipe([(-4.1, y, 6.5), (-3.75, y, 6.5), (-3.75, y, .8), (-3., y, .8)], .12, 'steel', GALV, bend=.3); k.pipe([(-3.75, y, 6.4), (-3.75, y, 8.6)], .13, 'steel', GALV, step=0); k.lathe([(.24, 0), (.24, .1), (.05, .3), (0, .3)], (-3.75, y, 8.65), (0, 0, 1), 'dark'); k.beam((-3.75, y + .3, .37), (-3.75, y + .3, 6.2), .14, 'frame')
    k.box((-2.3, 9.5, .5), (1.9, 1.7, .2), 'dark'); k.cyl((-2.95, 9.2, 1.05), (-2.05, 9.2, 1.05), .32, 'blue', step=.3); k.cyl((-2.05, 9.2, 1.05), (-1.8, 9.2, 1.05), .12, 'orange'); k.lathe([(0, 0), (.38, 0), (.42, .05), (.42, .4), (.38, .45), (0, .45)], (-1.85, 9.2, 1.05), (1, 0, 0), 'green'); k.cyl((-2.3, 10.05, .6), (-2.3, 10.05, 1.7), .28, 'alu', CLAD); k.lathe(k.head(.28), (-2.3, 10.05, 1.7), (0, 0, 1), 'alu', CLAD); k.pipe([(-1.6, 9.2, 1.45), (-1.6, 9.2, 1.9), (-1.6, 10.05, 1.9), (-2.05, 10.05, 1.9), (-2.05, 10.05, 1.5)], .07, 'steel', GALV)

def site_north(k):
    """Foam set for fires, and the pit that catches spills from the lanes."""
    k.tag = 'foam'; x, y = 1.4, 9.5; k.box((x, y, .25), (4., 2.6, .24), 'concrete', CONCRETE, grid=1.2); k.drum((x, y + .35, 1.35), 3., .62, 'red', PAINT, z0=.37); k.lathe([(.625, -.2), (.63, -.2), (.63, .2), (.625, .2)], (x, y + .35, 1.35), (1, 0, 0), 'white')
    k.pipe([(x - 1.7, y - .75, .15), (x - 1.7, y - .75, .85), (x + 1.7, y - .75, .85), (x + 1.7, y - .75, .15)], .12, 'red', PAINT, bend=.25, flanges=(.3, .68)); k.valve((x - .9, y - .75, .85), (1, 0, 0), .12, 'red'); k.valve((x + .9, y - .75, .85), (1, 0, 0), .12, 'red'); k.lathe([(.12, -.3), (.22, -.3), (.14, 0), (.22, .3), (.12, .3)], (x, y - .75, .85), (1, 0, 0), 'grey'); k.tube([(x, y - .75, .95), (x, y - .75, 2.25), (x, y + .35, 2.25), (x, y + .35, 1.95)], .06, 'red', seg=8); k.tag = 'pit'
    x, y = 7.2, 9.3; [k.box((x, y + s * 1.35, .42), (6., .24, .56), 'concrete', CONCRETE, grid=1.) for s in (-1, 1)]; [k.box((x + q, y, .42), (.24, 2.5, .56), 'concrete', CONCRETE, grid=1.) for q in (-2.88, -.6, 1.4, 2.88)]; k.box((x - 1.75, y, .28), (2.1, 2.5, .06), '#1d1c18', bevel=0); k.box((x + .4, y, .28), (1.8, 2.5, .06), '#24332f', bevel=0); grating(k, x + 1.45, y - 1.3, x + 2.85, y + 1.3, .7); k.rail([(x - 2.88, y - 1.35, .7), (x + 1.4, y - 1.35, .7), (x + 1.4, y + 1.35, .7), (x - 2.88, y + 1.35, .7)], closed=True, kick=False)
    k.cyl((x - 1.75, y - 1.2, .5), (x - 1.75, y + 1.2, .5), .1, 'steel', GALV); k.cyl((x + 2.15, y, .7), (x + 2.15, y, 1.9), .2, 'blue'); k.pipe([(x + 2.15, y + .2, 1.), (x + 2.15, y + .9, 1.), (x + 2.15, y + .9, .5)], .08, 'steel', GALV, bend=.18); k.box((x + 2.5, y - .9, 1.35), (.4, .2, .6), 'grey'); k.beam((x + 2.5, y - .9, .7), (x + 2.5, y - .9, 1.1), .08, 'dark')

def dose_tank(k, x, y, c, r=.92, h=2.5):
    """Additive tank with its sight glass, and the small metering pump in front. Returns the pump outlet."""
    p = V(x, y, .15); k.cyl(p, p + V(0, 0, .2), r + .13, 'concrete', CONCRETE); k.cyl(p + V(0, 0, .2), p + V(0, 0, .2 + h), r, 'white', step=.8, caps=False); k.lathe([(r + .005, 0), (r + .012, 0), (r + .012, .7), (r + .005, .7)], p + V(0, 0, h * .54 + .2), (0, 0, 1), c); k.lathe([(r, 0), (r + .05, 0), (r + .05, .07), (r - .02, .07), (.25, .32), (0, .32)], p + V(0, 0, h + .2), (0, 0, 1), c)
    t = p + V(.35, .2, h + .35); k.cyl(t, t + V(0, 0, .4), .07, 'steel', GALV); k.lathe([(.14, 0), (.03, .1), (0, .1)], t + V(0, 0, .4), (0, 0, 1), 'steel', GALV); k.cyl(p + V(-.3, -.2, h + .3), p + V(-.3, -.2, h + .58), .2, 'dark')
    if k.lod < 2: k.box(p + V(-.3, .03 - r, h * .6), (.07, .05, h * .84), 'black', bevel=0); k.box(p + V(-.3, -.01 - r, h * .44), (.05, .03, h * .48), 'orange', bevel=0)
    q = V(x + .5, y - r - .58, .15); k.box(q + V(0, 0, .15), (1.2, .7, .3), 'concrete', CONCRETE); k.cyl(q + V(-.45, 0, .6), q + V(.05, 0, .6), .18, 'blue'); k.box(q + V(.2, 0, .6), (.3, .34, .5), 'grey'); k.cyl(q + V(.2, -.15, .62), q + V(.2, -.34, .62), .16, c); k.pipe([V(q[0], y - r * .7, .65), q + V(0, .45, .5), q + V(.2, .17, .5)], .05, 'steel', GALV, bend=.1); return q + V(.2, 0, .85)

def bund(k, x0, y0, x1, y1, h=.7):
    """Spill wall round a rectangle."""
    [k.box(((x0 + x1) / 2, y, h / 2 + .07), (x1 - x0, .2, h - .14), 'concrete', CONCRETE, grid=1.) for y in (y0, y1)]; [k.box((x, (y0 + y1) / 2, h / 2 + .07), (.2, y1 - y0 - .2, h - .14), 'concrete', CONCRETE, grid=1.) for x in (x0, x1)]

def additives(k):
    k.tag = 'additives'; bund(k, -1.4, -10.9, 8., -7.3)
    for i in range(3): x = .1 + i * 2.75; q = dose_tank(k, x, -8.7, COLS[i]); k.pipe([q, q + V(0, 0, .3), (x + 1.36, q[1], 1.3), (x + 1.36, -7., 1.3), (x + 1.36, -7., .75)], .05, COLS[i], PAINT, bend=.12)
    k.pipe([(1.4, -7., .75), (6.96, -7., .75)], .07, 'steel', GALV, caps=True); k.pipe([(5.2, -7., .75), (5.2, -6.55, .75), (5.2, -6.55, .1)], .07, 'steel', GALV, bend=.15); grating(k, 4.95, -6.7, 5.45, -.7, .155); k.pipe([(5.2, -.45, .1), (5.2, -.45, .82), (5.2, Y0, .82), (4.8, Y0, .82)], .07, 'steel', GALV, bend=.15)

def barrier(k, x, y, s, up):
    """Exit barrier; the arm points along s and may be raised."""
    k.tag = 'site'; k.box((x, y, .72), (.42, .42, 1.14), 'orange', bevel=.04); k.box((x, y, 1.32), (.48, .48, .08), 'dark'); a = math.radians(78 if up else 0); d = V(0, s * math.cos(a), math.sin(a)); p = V(x - .28, y, 1.1); m = [7, 7, 3][k.lod]; e = 3.5 / m
    for i in range(m): k.cyl(p + d * (i * e - .3), p + d * ((i + 1) * e - .3), .055, 'white' if i % 2 else 'red', seg=[8, 5, 4][k.lod])
    k.box(p - d * .45, (.14, .3, .3), 'dark', bevel=.02); q = V(x, y - s * .75, .15); k.cyl(q, q + V(0, 0, 3.1), .06, 'galv', GALV); k.box(q + V(-.1, 0, 2.8), (.24, .34, .86), 'black', bevel=.03)
    for i, c in enumerate(('red', 'rail', 'green')) if not k.lod else (): k.disc(q + V(-.225, 0, 3.07 - i * .27), (-1, 0, 0), .1, c, seg=12); k.lathe([(.12, 0), (.12, .14)], q + V(-.22, 0, 3.07 - i * .27), (-1, 0, 0), 'black', seg=10, arc=(-10, 190))


def build(lod):
    k = smooth(site(lod, 3, 3)); k.tag = 'lanes'
    for s in (-1, 1):
        y = Y0 + s * REACH; k.box((0, y, .152), (22.7, 3.3, .02), '#6f6d68', CONCRETE, bevel=0, grid=1.15); [paint(k, 0, y + t * 1.78, 22.6, .12, 'white' if t == s else 'rail') for t in (-1, 1)]
        if lod < 2: [k.box((9.72, y + q, .168), (.3, .5, .012), 'white', bevel=0) for q in (-1.2, -.4, .4, 1.2)]; k.box((-9.2, y, .168), (1.6, .12, .012), 'white', bevel=0); grating(k, -7.75, y - 1.6, -7.35, y + 1.6, .145)
    gantry(k); sx, nx = .9, 1.9; arms = [(sx + h, -1, COLS[i], i in (2, 3)) for i, h in enumerate(HATCHES)] + [(nx + h, 1, COLS[(i + 1) % 4], i in (1, 3)) for i, h in enumerate(HATCHES)]; rack_piping(k, arms)
    truck(k, sx, Y0 - REACH, 'red', 'white', side=1, loading=(2, 3)); truck(k, nx, Y0 + REACH, 'blue', 'white', side=-1, loading=(1, 3)); port(k, -1, 1, [(-9.3, 0, PORT_Z)], .26)
    hut(k, -7.3, -8.45, 6.2, 3.7, 2.9, 'blue', side=1); recovery(k); site_north(k); additives(k); barrier(k, 10.5, -5.9, 1, False); barrier(k, 10.5, 7.05, -1, True)
    for x, y in ((-9.75, 1.7), (-9.75, -1.3), (7.4, 2.), (7.4, -.8)): bollard(k, x, y)
    k.tag = 'site'
    for x, y in ((9.4, -7.4), (9.9, -8.2), (9.3, -8.9)) if lod < 2 else (): k.box((x, y, .18), (.42, .42, .05), 'black'); k.lathe([(.16, 0), (.105, .22)], (x, y, .2), (0, 0, 1), 'orange', seg=12); k.lathe([(.105, 0), (.07, .16)], (x, y, .42), (0, 0, 1), 'white', seg=12); k.lathe([(.07, 0), (.03, .16), (0, .16)], (x, y, .58), (0, 0, 1), 'orange', seg=12)
    cabinet(k, 10., -10.4, 1.2, .5, 1.6); lamps(k, [(x, Y0 + s * 1.5, 7.) for x in (-5.4, -.6, 4.) for s in (-1, 1)] + [(8.4, Y0 + s * REACH, 1.6) for s in (-1, 1)] + [(3.4, -6.4, 4.), (-5.4, 7.4, 4.), (4.5, 8., 4.)]); poles(k, ((-10.9, 10.9), (10.9, -9.4), (10.9, 10.9))); monitor(k, -10.8, -5.7, 20); return k
