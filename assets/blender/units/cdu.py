"""Atmospheric crude unit, 32 x 48 m.

Flow: crude enters west, through the desalter and preheat exchangers, is heated in the cabin furnace,
and flashes in the main column. Vapour goes overhead to the air coolers and reflux drum; side draws go
through the strippers; residue leaves from the bottom.
"""
import numpy as np
from kit import Kit, V, polar, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, PAINT

SIZE = (4, 6)              # tiles
PORT_Z = 2.56              # height of the game's east-west pipes
IN = [-4.]                 # y of each connection, in the order used by src/sim/units.ts
OUT = [20., 12., 4., -4., -12., -20.]


def heater(k):
    k.tag = 'heater'; x, y, w, d = -9.7, -14.4, 8.6, 11.6; z0, z1 = 2.5, 11.2
    for sx in (-1, 1):
        for i in range(4): k.box((x + sx * (w / 2 - .3), y - d / 2 + .4 + i * (d - .8) / 3, 1.35), (.55, .55, 2.4), 'concrete', CONCRETE)
    k.box((x, y, (z0 + z1) / 2), (w, d, z1 - z0), 'casing', CASING, bevel=.05, grid=.9)
    n = 8  # channel stiffeners on the casing
    for i in range(n + 1):
        yy = y - d / 2 + d * i / n
        for s in (-1, 1): k.beam((x + s * (w / 2 + .1), yy, z0), (x + s * (w / 2 + .1), yy, z1), .22, 'frame', up=(0, 1, 0))
    for i in range(6):
        xx = x - w / 2 + w * i / 5
        for s in (-1, 1): k.beam((xx, y + s * (d / 2 + .1), z0), (xx, y + s * (d / 2 + .1), z1), .22, 'frame', up=(1, 0, 0))
    for z in (z0, 5.4, 8.3, z1):
        for s in (-1, 1): k.beam((x - w / 2 - .1, y + s * (d / 2 + .12), z), (x + w / 2 + .1, y + s * (d / 2 + .12), z), .2, 'frame'); k.beam((x + s * (w / 2 + .12), y - d / 2, z), (x + s * (w / 2 + .12), y + d / 2, z), .2, 'frame')
    # arch: sloping roof up to the convection section
    cw, cz = 3.2, 13.1
    for s in (-1, 1):
        a, b = V(x + s * w / 2, 0, z1), V(x + s * cw / 2, 0, cz); dn = V(s * (cz - z1), 0, (w - cw) / 2); dn /= np.linalg.norm(dn); m = [10, 5, 2][k.lod]; ys = np.linspace(y - d / 2, y + d / 2, m + 1); P, UV, F = [], [], []
        for i, yy in enumerate(ys):
            for j in range(4): q = a + (b - a) * j / 3; P.append((q[0], yy, q[2])); UV.append((yy + 30, j))
            if i: o = (i - 1) * 4; F += [t for j in range(3) for t in ((o + j, o + j + 1, o + j + 5), (o + j, o + j + 5, o + j + 4))]
        k.add(P, [dn] * len(P), UV, F, 'casing', CASING)
        for i in range(0, n + 1, 2): yy = y - d / 2 + d * i / n; k.beam((a[0], yy, z1 + .1), (b[0], yy, cz + .1), .16, 'frame', up=(0, 1, 0))
        e = V(0, s, 0); k.add([(x - w / 2, y + s * d / 2, z1), (x + w / 2, y + s * d / 2, z1), (x + cw / 2, y + s * d / 2, cz), (x - cw / 2, y + s * d / 2, cz)], [e] * 4, [(0, 0), (8, 0), (6, 2), (2, 2)], [(0, 1, 2), (0, 2, 3)], 'casing', CASING)
    k.box((x, y, (cz + 17) / 2), (cw, d - 1.2, 17 - cz), 'casing', CASING, grid=.9, bevel=.04)
    for i in range(7):
        yy = y - d / 2 + .7 + i * (d - 1.4) / 6
        for s in (-1, 1): k.beam((x + s * (cw / 2 + .08), yy, cz), (x + s * (cw / 2 + .08), yy, 17), .16, 'frame', up=(0, 1, 0))
    for s in (-1, 1):  # return-bend headers on the ends of the convection coil
        for r in range(5):
            for c in range(4): q = V(x - 1.05 + c * .7, y + s * (d / 2 - .55), cz + .55 + r * .7); k.torus(q + V(.0, 0, 0), (0, 1, 0), .26, .1, 'rust', HOT, seg=10, side=5)
    # breeching and stack
    k.lathe([(1.9, 0), (1.15, 1.7), (1.15, 2.2)], (x, y, 17), (0, 0, 1), 'casing', CASING, seg=[40, 20, 12][k.lod]); k.box((x, y, 17.1), (cw + .3, d - 1., .2), 'casing', CASING)
    k.cyl((x, y, 19), (x, y, 38), 1.15, 'steel', HOT, r2=1.0, step=1.2, seg=[48, 22, 12][k.lod], caps=False); k.lathe([(1.0, 0), (1.12, 0), (1.12, .5), (.9, .5), (.9, -2.5)], (x, y, 37.7), (0, 0, 1), 'dark', HOT, seg=[48, 22, 12][k.lod]); k.disc((x, y, 36), (0, 0, 1), .92, 'black')
    for z in (22, 26, 30, 34): k.lathe([(1.0, -.12), (1.24, -.12), (1.24, .12), (1.0, .12)], (x, y, z), (0, 0, 1), 'dark', HOT)
    for z, c in ((36.9, 'red'), (35.7, 'white'), (34.5, 'red')): k.lathe([(1.045, -.55), (1.05, -.55), (1.05, .55), (1.0, .55)], (x, y, z), (0, 0, 1), c)
    k.ring_deck((x, y, 28), 1.1, 2.2, 0, 360, gaps=((-105, -75),)); k.ladder((x, y - 1.75, 17.2), 10.8, (0, -1, 0)); k.deck(x - 1.3, y - d / 2 - .3, x + 1.3, y - d / 2 + .75, 17.2, rails='swe'); k.ladder((x + .6, y - d / 2 - .46, z1), 17.2 - z1, (0, -1, 0)); k.stacks.append(V(x, y, 38.3))
    # burners below the floor, gas manifold, and glowing peep doors
    for i in range(5):
        for s in (-1, 1): q = V(x + s * 1.9, y - 4.2 + i * 2.1, z0); k.lathe([(.55, 0), (.55, -.7), (.4, -.85), (.4, -1.15), (0, -1.15)], q, (0, 0, 1), 'dark'); k.disc(q - V(0, 0, 1.16), (0, 0, -1), .3, 'fire', FIRE); k.tube([q - V(0, 0, .95), q + V(s * 1.6, 0, -.95), q + V(s * 1.6, 0, -1.3)], .06, 'orange', seg=7)
    for s in (-1, 1): k.pipe([(x + s * 3.5, y - 5.2, 1.2), (x + s * 3.5, y + 5.2, 1.2)], .13, 'orange', PAINT)
    for i in range(4):
        for z in (4.3, 7.1):
            for s in (-1, 1): q = V(x + s * (w / 2 + .03), y - 4.35 + i * 2.9, z); k.box(q, (.1, .5, .62), 'dark'); k.box(q + V(s * .055, 0, 0), (.02, .24, .3), 'fire', FIRE, bevel=0)
    for i in range(3):
        for z in (4.3, 7.1): q = V(x - 2.6 + i * 2.6, y - d / 2 - .03, z); k.box(q, (.5, .1, .62), 'dark'); k.box(q + V(0, -.055, 0), (.24, .02, .3), 'fire', FIRE, bevel=0)
    k.box((x + 2.9, y - d / 2 - .08, 3.6), (1.0, .14, 1.7), 'frame'); k.box((x - 2.7, y - d / 2 - .08, 9.7), (1.5, .12, 1.5), 'frame')
    # access platforms and stairs on the south and east faces
    k.deck(x - w / 2 - .1, y - d / 2 - 1.5, x + w / 2 + 1.5, y - d / 2 - .25, 5.9, rails='swe'); k.deck(x + w / 2 + .25, y - d / 2 - .2, x + w / 2 + 1.5, y + d / 2, 5.9, rails='ne'); k.deck(x - w / 2 - .1, y - d / 2 - 1.5, x + w / 2 + .1, y - d / 2 - .25, z1, rails='swe')
    k.stairs((x + 3.6, y - d / 2 - 2.05, .15), (x - 3.0, y - d / 2 - 2.05, 5.9)); k.ladder((x - 3.8, y - d / 2 - .8, 5.9), z1 - 5.9, (-1, 0, 0), cage=True)
    for xx in (x - 4.2, x, x + 4.2, x + 5.6): k.beam((xx, y - d / 2 - 1.4, .15), (xx, y - d / 2 - 1.4, 5.8 if xx > x + 5 else z1), .22, 'frame')
    # crossover piping from convection to radiant coils
    for i, xx in enumerate((-1.2, -.4, .4, 1.2)): k.pipe([(x + xx, y + d / 2 - .4, 14 + (i % 2) * 1.2), (x + xx, y + d / 2 + .8, 14 + (i % 2) * 1.2), (x + xx * 2.4, y + d / 2 + .8, 9.6), (x + xx * 2.4, y + d / 2 - .1, 9.6)], .17, 'alu', bend=.45)
    k.lamps += [V(x + w / 2 + 1.2, y - 2, 8.4), V(x, y - d / 2 - 1.2, 8.4), V(x, y - 2, 30.4)]


def column(k):
    k.tag = 'column'; x, y = 2.5, 5.; k.skirt(x, y, 2.45, 4.2); z0 = 4.9
    k.lathe([(a, -b) for a, b in k.head(2.4)[::-1]], (x, y, z0 + .02), (0, 0, 1), 'alu', CLAD); k.shell(x, y, z0, [(2.4, 6), (3.3, 27), (2.7, 6.2)]); zt = z0 + 6 + 1.44 + 27 + .96 + 6.2 + 1.35
    decks = [(10.6, 2.4, 0), (17.2, 3.3, 1), (24, 3.3, 0), (30.8, 3.3, 1), (37.2, 3.3, 0), (43.2, 2.7, 1)]
    for i, (z, r, side) in enumerate(decks):
        a0, a1 = (-188, 28) if i % 2 == 0 else (-178, 52); k.ring_deck((x, y, z), r + .06, r + 1.75, a0, a1)
        for a in (-150, -35): k.manway((x, y, z + 1.15) + polar(r, a), polar(1, a), .45)
    zb = [.35] + [d[0] for d in decks]; rr = [3.3] + [max(d[1], 3.3) if i < 5 else 2.7 for i, d in enumerate(decks)]
    for i in range(6): a = -112 if i % 2 else -68; k.ladder(V(x, y, zb[i]) + polar(rr[min(i + 1, 6)] + .75, a), zb[i + 1] - zb[i], polar(1, a))
    # top platform, relief valves, davit, vent
    k.lathe([(.8, 0), (.8, 1.1)], (x, y, zt - .35), (0, 0, 1), 'alu', CLAD); top = zt - .1
    k.ring_deck((x, y, top + .15), .9, 3.0, -230, 110, gaps=((-83, -53),)); k.ladder(V(x, y, 43.2) + polar(3.45, -68), top + .15 - 43.2, polar(1, -68))
    for a in (-20, 15, 50): p = V(x, y, top) + polar(1.9, a); k.cyl(p, p + V(0, 0, .9), .16, 'steel', GALV); k.flange(p + V(0, 0, .5), (0, 0, 1), .16); k.lathe([(.24, 0), (.24, .5), (.15, .7), (.15, 1.25), (0, 1.3)], p + V(0, 0, .9), (0, 0, 1), 'red'); k.pipe([p + V(0, 0, 1.1), p + V(0, 0, 1.1) + polar(1.6, a)], .13, 'steel', GALV)
    k.tube([V(x - 1.9, y - 1.3, top), V(x - 1.9, y - 1.3, top + 3.2), V(x - 4.3, y - 2.6, top + 3.2)], .11, 'rail', seg=10); k.cyl((x - 4.2, y - 2.55, top + 2.5), (x - 4.2, y - 2.55, top + 3.2), .02, 'dark', seg=4)
    # overhead vapour line down to the air coolers
    vx, vy = x - 4.5, y + 3.3; k.pipe([(x, y, top + .8), (x, y, top + 2.6), (vx, vy, top + 2.6), (vx, vy, 13), (vx, 12.4, 13)], .78, bend=1.5, flanges=(.02,)); k.pipe([(-14.2, 12.4, 13), (1.4, 12.4, 13)], .62, caps=True)
    for i in range(3):
        for s in (-1.3, 1.3): k.pipe([(-11.6 + 5.35 * i + s, 12.4, 13), (-11.6 + 5.35 * i + s, 12.4, 11.6), (-11.6 + 5.35 * i + s, 13.05, 11.6), (-11.6 + 5.35 * i + s, 13.05, 9.6)], .22, bend=.4, flanges=(.86,))
    for z in (16, 23, 30, 37): k.box(V(x, y, z) + (V(vx, vy, 0) - V(x, y, 0)) * .78, (1.9, .3, .3), 'dark', yaw=143.7)
    # side draws, pump-around returns, and instrument lines running down the shell
    for a, r, z, zl in ((36, .3, 35, 7.4), (47, .22, 28.5, 7.2), (62, .34, 21, 7.4), (74, .2, 40, 7.2), (-205, .26, 32, 7.3), (-216, .2, 25, 7.3), (96, .3, 26, 7.3)):
        R = 3.3; o = polar(1, a); p = V(x, y, z) + o * R; q = V(x, y, z) + o * (R + .85); k.pipe([p, q, V(q[0], q[1], zl)], r, bend=.55, flanges=(.02, .55))
        for h in np.arange(zl + 3, z - 2, 6.): k.box(V(x, y, h) + o * (R + .4), (.9, .14, .14), 'dark', yaw=a, bevel=0)
    for a in (-142, -128, -48, -22, 5):
        for z in (12.6, 19, 26, 33, 39): 
            if z < 38: k.nozzle(V(x, y, z) + polar(3.3, a), polar(1, a), .09, .45, color='steel')
    for s in (-1, 1): b = V(x, y, 0) + polar(3.36, -90 + s * 9); k.tube([b + V(0, 0, 13), b + V(0, 0, 36.6)], .035, 'galv', GALV, seg=5)
    for i, z in enumerate((13.5, 20, 27, 34)):  # level bridles
        b = V(x, y, z) + polar(3.75, -92); k.cyl(b, b + V(0, 0, 2.2), .11, 'steel', GALV); [k.tube([b + V(0, 0, h), V(x, y, z + h) + polar(3.3, -92)], .05, 'steel', GALV, seg=7) for h in (.2, 2.)]; k.box(b + V(.18, 0, 1.1), (.12, .1, 1.7), 'dark')
    k.tag = 'transfer'; k.pipe([(-5.4, -12, 9), (-3.2, -12, 9), (-3.2, -12, 13.6), (-3.2, 3.4, 13.6), (-.4, 4.3, 13.6)], .7, bend=1.3, flanges=(.06, .5, .93))
    k.beam((-3.2, -9.4, .15), (-3.2, -9.4, 12.8), .4, 'frame'); k.beam((-3.2, -.6, .15), (-3.2, -.6, 12.8), .4, 'frame')
    # residue line off the bottom
    k.pipe([(x, y, z0 - 1), (x, y, 2.2), (x, y - 4.2, 2.2), (x, y - 4.2, 5.9)], .36, bend=.8); k.lamps += [V(x, y - 5.4, z + 2.5) for z in (10.6, 24, 37.2)] + [V(x + 1, y - 3.2, top + 2.6)]


def strippers(k):
    k.tag = 'strippers'
    for x, y, r, h, n in ((9.6, .6, 1.1, 19, 3), (12.4, 7.4, 1.25, 23, 3)):
        k.skirt(x, y, r * .98, 3); k.shell(x, y, 3.8, [(r, h)]); zt = 3.8 + h; zs = np.linspace(9, zt - 1.2, n)
        for i, z in enumerate(zs): k.ring_deck((x, y, z), r + .05, r + 1.3, -185, 35 if i < n - 1 else 175); k.manway(V(x, y, z + 1.1) + polar(r, -30), polar(1, -30), .38)
        for i, (a, b) in enumerate(zip([.35] + list(zs), zs)): t = -118 if i % 2 else -80; k.ladder(V(x, y, a) + polar(r + .65, t), b - a, polar(1, t))
        k.pipe([(x, y, zt + .3), (x, y, zt + 1.7), (x + (2.5 - x) * .38, y + (5 - y) * .38, zt + 1.7), (x + (2.5 - x) * .42, y + (5 - y) * .42, zt + 5), V(2.5, 5, zt + 5) + polar(3.3, np.degrees(np.arctan2(y - 5, x - 2.5)))], .24, bend=.6, flanges=(.06, .9))
        for a, z in ((20, zt - 2.4), (70, zt - 5.4), (150, 8.2)): o = polar(1, a); k.pipe([V(x, y, z) + o * r, V(x, y, z) + o * (r + .65), V(x, y, 5.6) + o * (r + .65)], .16, bend=.35, flanges=(.03,))
        b = V(x, y, 6) + polar(r + .4, -140); k.cyl(b, b + V(0, 0, 2), .1, 'steel', GALV); k.box(b + V(.16, 0, 1), (.1, .1, 1.5), 'dark'); k.lamps.append(V(x, y - r - 1.2, zs[1] + 2.4))


def aircoolers(k):
    k.tag = 'air coolers'; z = 8.8; xs = [-14.3, -8.95, -3.6, 1.75]
    for x in xs:
        for y in (13.3, 17.5, 21.7): k.beam((x, y, .15), (x, y, z), .36, 'frame'); k.box((x, y, .3), (.8, .8, .35), 'concrete', CONCRETE)
        k.beam((x, 13.3, z - .2), (x, 21.7, z - .2), .4, 'frame'); k.beam((x, 13.3, 4.8), (x, 21.7, 4.8), .3, 'frame')
    for y in (13.3, 21.7):
        k.beam((xs[0], y, z - .2), (xs[-1], y, z - .2), .4, 'frame'); k.beam((xs[0], y, 4.8), (xs[-1], y, 4.8), .3, 'frame')
    for a, b in zip(xs, xs[1:]):
        if a != xs[1]: k.beam((a, 13.3, .3), (b, 13.3, 4.7), .16, 'frame', 'L'); k.beam((b, 13.3, .3), (a, 13.3, 4.7), .16, 'frame', 'L')
    for i in range(3): k.fan_bay(-11.62 + 5.35 * i, 17.5, z, 5.2, 9.2, fans=2)
    k.deck(-14.6, 10.9, 2.1, 12.5, z, rails='swe'); k.ladder((2.4, 11.7, .15), z - .15, (1, 0, 0))
    for x in (-14.4, -8.9, -3.6): k.beam((x, 11, .15), (x, 11, z - .2), .24, 'frame')
    for i, r in enumerate((.32, .24, .3, .2, .26)): k.pipe([(-14.6, 14.3 + i * 1.3, 5.1 + r), (3.4, 14.3 + i * 1.3, 5.1 + r)], r, ['alu', 'green', 'alu', 'orange', 'steel'][i], [CLAD, PAINT, CLAD, PAINT, GALV][i], step=3)
    k.lamps += [V(-9, 11.4, z + 2.4), V(-1, 11.4, z + 2.4)]
    # reflux drum on its own frame
    k.tag = 'reflux drum'; cx, cy, cz = 9.6, 17.2, 7.4; k.drum((cx, cy, cz), 9.6, 1.55, z0=5.1)
    for x in (5.6, 9.6, 13.6):
        for y in (14.8, 19.6): k.beam((x, y, .15), (x, y, 5), .34, 'frame'); k.box((x, y, .3), (.75, .75, .35), 'concrete', CONCRETE)
        k.beam((x, 14.8, 4.85), (x, 19.6, 4.85), .34, 'frame')
    for y in (14.8, 19.6): k.beam((5.6, y, 4.85), (13.6, y, 4.85), .34, 'frame')
    k.deck(4.8, 14, 14.6, 15.6, 5.1, rails='swe'); k.deck(4.8, 18.8, 14.6, 20.4, 5.1, rails='nwe'); k.ladder((14.2, 13.7, .15), 4.95, (0, -1, 0)); k.manway((cx + 4.75, cy, cz), (1, 0, 0), .45)
    k.nozzle((cx - 2.6, cy, cz + 1.5), (0, 0, 1), .35); k.pipe([(-14.2, 21.9, 8.1), (3.6, 21.9, 8.1), (3.6, 21.9, 10.6), (7, 21.9, 10.6), (7, cy, 10.6), (7, cy, cz + 2.2)], .4, bend=.8, flanges=(.95,)); k.pipe([(cx + 2.4, cy, cz + 1.4), (cx + 2.4, cy, cz + 2.8), (13.2, cy, cz + 2.8), (13.2, OUT[0], cz + 2.8), (13.2, OUT[0], PORT_Z), (14.3, OUT[0], PORT_Z)], .3, 'orange', PAINT, bend=.6, flanges=(.05,))
    k.cyl((cx, cy, cz - 2.6), (cx, cy, cz - 1.4), .42, 'alu', CLAD); k.pipe([(cx, cy, cz - 2.4), (cx, cy, 2), (cx, 12.2, 2)], .24, 'steel', GALV); 
    for i, r in enumerate((.17, .17)): p = V(cx - .8 + i * 1.6, cy - .5, cz + 1.4); k.cyl(p, p + V(0, 0, .8), r, 'steel', GALV); k.lathe([(.22, 0), (.22, .45), (.14, .6), (.14, 1.05), (0, 1.1)], p + V(0, 0, .8), (0, 0, 1), 'red')
    k.lamps.append(V(cx, 14.3, 7.6))
    for x in (7.8, 11.4): k.pump(x, 11.6, -90, .85, 'blue', lift=1.2)


def desalter(k):
    k.tag = 'desalter'; x, y, z = -9.2, 3.6, 3.7; k.drum((x, y, z), 10.8, 1.9)
    k.deck(x - 4.6, y - 1.7, x + 4.6, y + 1.7, z + 2.25, rails='nsew'); k.ladder((x + 3.6, y - 1.9, .15), z + 2.1, (0, -1, 0))
    for xx in (-3.6, 0, 3.6):
        for s in (-1, 1): k.beam((x + xx, y + s * 1.6, z + 1), (x + xx, y + s * 1.6, z + 2.1), .2, 'dark')
    for xx in (-2.5, .9):  # high-voltage transformers with cooling fins and bushings
        c = V(x + xx, y, z + 3.05); k.box(c, (1.5, 1.1, 1.5), 'grey', bevel=.04)
        for i in range(9 if not k.lod else 4):
            for s in (-1, 1): k.box(c + V(-.6 + i * (.15 if not k.lod else .4), s * .68, -.05), (.05, .26, 1.15), 'grey', bevel=0)
        for i in (-.4, 0, .4): k.lathe([(.09, 0), (.13, .07), (.08, .12), (.12, .2), (.07, .25), (.11, .33), (.05, .38), (.03, .5), (0, .5)], c + V(i, 0, .75), (0, 0, 1), 'rust')
        k.cyl(c + V(.95, 0, .55), c + V(.95, 0, -.55), .16, 'grey')
    for xx in (-3.9, 2.9): k.nozzle((x + xx, y, z + 1.8), (0, 0, 1), .22, 1.0)
    k.manway((x - 5.35, y, z), (-1, 0, 0), .45)
    # crude in, through a mixing valve
    k.pipe([(-14.4, IN[0], PORT_Z), (-12.6, IN[0], PORT_Z), (-12.6, -1.2, PORT_Z), (-12.6, -1.2, 1.1), (-12.6, y, 1.1), (-12.6, y, 2)], .42, bend=.7, flanges=(.1, .3)); k.control_valve((-12.6, -2.6, PORT_Z), (0, 1, 0), .34, 'green'); k.valve((-13.6, IN[0], PORT_Z), (1, 0, 0), .4)
    for i, xx in enumerate((-10.6, -8.4, -6.2)): k.pipe([(xx, y, 2), (xx, y, .9), (xx, .4, .9), (xx, .4, 6)], .15, ['steel', 'green', 'steel'][i], [GALV, PAINT, GALV][i], bend=.35); k.valve((xx, .9, .9), (0, 1, 0), .15); k.control_valve((xx, 1.1 if i % 2 else 2.0, .9), (0, 1, 0), .12)
    k.lamps.append(V(x, y - 1.5, z + 4.4))


def rack(k):
    k.tag = 'pipe rack'; y0, y1 = -6.4, -2.9; xs = np.linspace(-13.8, 13.8, 6)
    for x in xs:
        for y in (y0, y1): k.beam((x, y, .15), (x, y, 7.6), .34, 'frame'); k.box((x, y, .3), (.75, .75, .35), 'concrete', CONCRETE)
        for z in (5.4, 7.4): k.beam((x, y0, z), (x, y1, z), .32, 'frame')
    for y in (y0, y1):
        for z in (4.6, 7.4): k.beam((xs[0], y, z), (xs[-1], y, z), .28, 'frame')
    for i, (r, c, s) in enumerate(((.34, 'alu', CLAD), (.2, 'steel', GALV), (.27, 'alu', CLAD), (.16, 'green', PAINT), (.24, 'orange', PAINT))):
        y = y0 + .55 + i * .6; k.pipe([(-14.2, y, 5.58 + r), (14.2, y, 5.58 + r)], r, c, s, flanges=(.23, .71)); [k.shoe((x, y, 5.58 + r), r) for x in xs]
    for i, (r, c, s) in enumerate(((.22, 'alu', CLAD), (.3, 'alu', CLAD), (.14, 'steel', GALV), (.18, 'blue', PAINT))): y = y0 + .5 + i * .58; k.pipe([(-14.2, y, 7.58 + r), (14.2, y, 7.58 + r)], r, c, s, flanges=(.37,)); [k.shoe((x, y, 7.58 + r), r) for x in xs]
    y = y1 - .5  # cable tray
    for s in (-1, 1): k.box((0, y + s * .36, 7.75), (28, .04, .18), 'galv', GALV, bevel=0)
    if not k.lod: [k.box((-13.9 + i * .5, y, 7.68), (.05, .7, .03), 'galv', GALV, bevel=0) for i in range(56)]
    for i in range(7 if not k.lod else 2): k.tube([(-13.9, y - .27 + i * (.09 if not k.lod else .4), 7.75), (13.9, y - .27 + i * (.09 if not k.lod else .4), 7.75)], .04 if not k.lod else .1, 'black', seg=6)
    # product lines out to the connection points, each with a control valve station
    for n, (yy, src) in enumerate(((OUT[1], None), (OUT[2], (11, 5.6)), (OUT[3], (11.6, 5.6)), (OUT[4], (12, 5.6)), (OUT[5], (12.4, 5.6)))):
        k.tag = 'products'
        if src is None: k.pipe([(9.6, yy, 2), (12, yy, 2), (12, yy, PORT_Z), (14.3, yy, PORT_Z)], .26, 'steel', GALV, bend=.4)
        else: yr = -4.4 - n * .25; k.pipe([(src[0], yr, src[1]), (src[0], yr, PORT_Z), (src[0], yy, PORT_Z), (14.3, yy, PORT_Z)] if abs(yy - yr) > 1 else [(src[0], yy, src[1]), (src[0], yy, PORT_Z), (14.3, yy, PORT_Z)], .28 if n < 4 else .36, bend=.5)
        k.valve((13.5, yy, PORT_Z), (1, 0, 0), .26)
        if abs(yy) > 11: k.beam((12.9, yy, .15), (12.9, yy, PORT_Z - .3), .2, 'dark')
    for yy, x in [(IN[0], -1)] + [(o, 1) for o in OUT]:  # adaptors up to the game's pipe size
        a = V(x * 14.15, yy, PORT_Z); k.lathe([(.36, 0), (1.0, .75), (1.0, .95), (1.42, .95), (1.42, 1.2), (1.05, 1.2), (1.05, 1.9)], a, (x, 0, 0), 'steel', GALV, wear=.3); k.bolts(a + V(x * 1.2, 0, 0), (x, 0, 0), 1.25, 16, .07, .1); k.box((x * 14.95, yy, .85), (.3, 1.5, 1.4), 'concrete', CONCRETE)
    k.lamps += [V(-8, -6.9, 7), V(2, -6.9, 7), V(11, -6.9, 7)]


def exchangers(k):
    k.tag = 'exchangers'
    for i, x in enumerate((-.6, 3., 6.6)):
        k.exchanger((x, -12.2, 2.1), 8.4, .78, -90, ['green', 'casing', 'green'][i]); k.exchanger((x, -12.2, 4.7), 8.4, .78, -90, ['green', 'casing', 'green'][i], stack=True)
        for s in (.8,): k.pipe([(x, -9.1, 5.9), (x, -9.1, 6.6), (x, -7.2, 6.6), (x, -7.2, 5.9), (x, -5.4, 5.9)], .22, bend=.4); k.pipe([(x, -15.3, 5.9), (x, -15.3, 6.5), (x + 1.3, -15.3, 6.5), (x + 1.3, -15.3, 1.), (x + 1.3, -8, 1.)], .2, bend=.4, flanges=(.3,))
        k.valve((x + 1.3, -15.3, 3.6), (0, 0, 1), .2, up=(0, -1, 0))
    k.tag = 'pumps'
    for i, x in enumerate((-2.6, .6, 3.8, 7., 10.2)): k.pump(x, -20, 90, 1.0, ['blue', 'blue', 'green', 'blue', 'green'][i], lift=1.9)
    k.pipe([(-3.6, -17.5, 2.65), (11.2, -17.5, 2.65)], .2, 'steel', GALV); k.pipe([(-3.6, -18.95, 2.75), (11.2, -18.95, 2.75), (11.2, -16.6, 2.75), (11.2, -16.6, 6), (11.2, -6, 6)], .24, bend=.4)
    k.tag = 'control station'
    for i, y in enumerate((-8.6, -10.4, -14.)):
        k.pipe([(9.3, y, 5.6), (9.3, y, 1.1), (13, y, 1.1), (13, y, 5)] if i else [(9.3, y, 1.1), (13, y, 1.1)], .15, 'steel', GALV, bend=.3); k.control_valve((11.1, y, 1.1), (1, 0, 0), .15); [k.valve((x, y, 1.1), (1, 0, 0), .14) for x in (10.1, 12.2)]; k.pipe([(9.6, y, 1.1), (9.6, y, 1.9), (12.7, y, 1.9), (12.7, y, 1.1)], .11, 'steel', GALV, bend=.25); [k.beam((x, y, .15), (x, y, 1), .12, 'dark', 'L') for x in (9.8, 12.5)]
    # analyser shelter
    k.tag = 'shelter'
    c = V(-12, 8.4, 1.35); k.box(c, (2., 2.2, 2.4), 'white', bevel=.04); k.box(c + V(0, 0, 1.28), (2.4, 2.6, .14), 'blue'); k.box(c + V(-.2, -1.12, -.12), (.85, .06, 2), 'frame'); k.box(c + V(-1.03, .3, .3), (.05, .8, .6), 'black'); k.box(c + V(.4, .4, 1.55), (.7, .7, .45), 'galv', GALV)
    # fire monitors, eyewash, lighting poles
    k.tag = 'site'
    for x, y in ((-14.3, -7.2), (13.8, -22.6), (-14.4, 9.4)): k.cyl((x, y, .15), (x, y, 1.3), .14, 'red'); k.torus((x, y, 1.0), (0, 0, 1), .2, .03, 'red', seg=12); k.tube([(x, y, 1.3), (x, y, 1.55), (x + .5, y - .4, 1.9)], .09, 'red', seg=10); k.cyl((x + .5, y - .4, 1.9), (x + .95, y - .75, 2.15), .09, 'red', r2=.05)
    k.tube([(8.6, -7.6, .15), (8.6, -7.6, 2.4), (9.1, -7.6, 2.4)], .05, 'green', seg=8); k.cyl((9.1, -7.6, 2.25), (9.1, -7.6, 2.4), .2, 'green', r2=.08)
    for x, y in ((-15, -22.6), (15, -8.2), (-15, 8), (4.2, 22.8)): k.lamp(x, y, .15, 8., arm=(-np.sign(x), 0))


def build(lod):
    k = Kit(lod); k.tag = 'pad'; k.pad(31.4, 47.4); column(k); heater(k); strippers(k); aircoolers(k); desalter(k); rack(k); exchangers(k)
    # what the X-ray view draws inside the equipment: r, h, x, y, z in metres
    core = lambda r, h, x, y, z, hot, cool, lying=False: k.cores.append(dict(r=r, h=h, p=(x, y, z), hot=hot, cool=cool, lying=lying))
    core(2.9, 40, 2.5, 5, 26, '#ff6a2b', '#5fb7d6'); core(3.6, 8, -9.7, -14.4, 7, '#ffd24a', '#ff5a1f'); core(.95, 18, 9.6, .6, 13.5, '#ffb24a', '#8fd6c0'); core(1.1, 22, 12.4, 7.4, 15.5, '#ff9a3a', '#c9c46a'); core(1.7, 10, -9.2, 3.6, 3.7, '#7a4a26', '#6fa0c0', True); core(1.35, 9, 9.6, 17.2, 7.4, '#e8d06a', '#9fd6f0', True)
    return k
