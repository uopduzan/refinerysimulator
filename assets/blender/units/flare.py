"""Derrick-supported elevated flare, 16 x 16 m. The flame starts at the tip, 55.6 m up.

Flow: relief gas enters west, drops its liquid in the knockout drum, bubbles through the water seal at the
foot of the riser, and burns at the tip, where steam jets keep it from smoking.
"""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *

X, Y, H, TOP = 0., 1.6, 47., 55.6
LEVELS = [.7, 6.4, 12, 17.4, 22.6, 27.6, 32.4, 36.8, 40.8, 44, H]
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))
half = lambda z: 3.35 - 2.35 * z / H              # half width of the derrick at height z
at = lambda s, z: V(X + s[0] * half(z), Y + s[1] * half(z), z)


def derrick(k):
    k.tag = 'derrick'
    for s in CORNERS:
        p = at(s, 0); k.box((p[0], p[1], .4), (1.15, 1.15, .6), 'concrete', CONCRETE, bevel=.05); k.box((p[0], p[1], .73), (.7, .7, .06), 'galv', GALV, bevel=0)
        for a in (45, 135, 225, 315): q = p + polar(.38, a); k.cyl((q[0], q[1], .7), (q[0], q[1], .92), .045, 'galv', GALV, seg=5) if not k.lod else None
    for i, (a, b) in enumerate(zip(LEVELS, LEVELS[1:])):
        c = 'red' if i % 2 == 0 else 'white'; w = .32 - .014 * i
        for j, s in enumerate(CORNERS):
            t = CORNERS[(j + 1) % 4]; A, B, D, E = at(s, a), at(s, b), at(t, a), at(t, b); out = V(s[0] + t[0], s[1] + t[1], 0) / 2
            k.beam(A, B, w, c, 'L'); k.beam(B, E, w * .55, c, 'L')
            if k.lod < 2 or i % 2 == 0: k.beam(A, E, w * .42, c, 'L'); k.beam(D + out * .05, B + out * .05, w * .42, c, 'L')
            if not k.lod:  # gusset plates at the joints, bolted node where the braces cross
                ax = lambda n: np.array([np.cross(V(0, 0, 1), n), V(0, 0, 1), n])
                for q, e in ((B, E), (E, B)): k.box(q + unit(e - q) * w * .9 + out * .06, (w * 1.7, w * 1.7, .03), c, bevel=0, axes=ax(out))
                f = half(a) / (half(a) + half(b)); k.box(A + (E - A) * f + out * .06, (w * 1.1, w * 1.1, .04), c, bevel=0, axes=ax(out))
                if i < 4: m = A + (E - A) * f; k.beam((A + B) / 2, m, w * .3, c, 'L'); k.beam((D + E) / 2, m, w * .3, c, 'L')
        if 0 < i and k.lod < 2:  # guides that steady the riser at each level
            k.torus((X, Y, a), (0, 0, 1), .62, .06, 'dark', side=4)
            for s in CORNERS: k.beam(at(s, a), V(X, Y, a) + unit(V(*s, 0)) * .66, .1, 'dark', 'L')


def climb(k):
    """Ring platforms, with a ladder up the south face to each."""
    k.tag = 'platforms'; zs = [17.4, 32.4, 46.4]; lo = .15
    for i, z in enumerate(zs):
        e = half(lo) + .12; n = half(z) + .14; g = 1. if i % 2 else -1.35 if not i else -1.; x0 = X + g; h = z - .02
        for x, y, w, d in ((X, Y - (e + n) / 2, 2 * e, e - n), (X, Y + (e + n) / 2, 2 * e, e - n), (X - (e + n) / 2, Y, e - n, 2 * n), (X + (e + n) / 2, Y, e - n, 2 * n)): k.box((x, y, z - .04), (w, d, .08), 'galv', DECK, bevel=0, grid=1.5)
        for r in (e, n):
            for j, s in enumerate(CORNERS): t = CORNERS[(j + 1) % 4]; k.beam((X + s[0] * r, Y + s[1] * r, z - .19), (X + t[0] * r, Y + t[1] * r, z - .19), .2, 'dark')
        for s in CORNERS: k.beam(at(s, z - 1.5), V(X + s[0] * (e - .1), Y + s[1] * (e - .1), z - .25), .14, 'dark', 'L')
        k.rail([V(x0 + .36, Y - e, z), V(X + e, Y - e, z), V(X + e, Y + e, z), V(X - e, Y + e, z), V(X - e, Y - e, z), V(x0 - .36, Y - e, z)])
        k.ladder((x0, Y - e - .06, lo), h - lo, (0, -1, 0))
        for q in np.arange(lo + 2.2, z - 1, 3.): [k.beam((x0 + s * .27, Y - e - .04, q), (x0 + s * .27, Y - half(q), q), .07, 'dark', 'L') for s in (-1, 1)] if k.lod < 2 else None
        k.lamps += [V(X, Y - e - .3, z + 2.2), V(X, Y + e, z + 2.2)]; [(k.cyl((X + s * (e - .06), Y - e + .06, z), (X + s * (e - .06), Y - e + .06, z + 1.4), .04, 'galv', GALV, seg=5), k.cyl((X + s * (e - .06), Y - e + .06, z + 1.4), (X + s * (e - .06), Y - e + .06, z + 1.62), .09, 'fire', FIRE, seg=8)) for s in (-1, 1)]; lo = z


def riser(k):
    k.tag = 'water seal'; z0 = 1.2; r = 1.2; k.cyl((X, Y, .15), (X, Y, .6), 1.75, 'concrete', CONCRETE); k.lathe([(1.5, 0), (1.5, .1), (r + .02, .1), (r + .02, .9), (r - .04, .9)], (X, Y, .6), (0, 0, 1), 'steel'); k.bolts((X, Y, .7), (0, 0, 1), 1.38, 16, .05, .16)
    k.lathe([(r, 0), (r, 1.2), (r, 2.4), (r, 3.6), (r, 4.6)] + [(.52 + (r - .52) * math.cos(t) ** 1.0, 4.6 + 1.1 * math.sin(t)) for t in np.linspace(.25, math.pi / 2, [6, 4, 2][k.lod])], (X, Y, z0), (0, 0, 1), 'alu', CLAD)
    for z in (2.6, 5.2): k.lathe([(r, -.05), (r + .05, -.05), (r + .05, .05), (r, .05)], (X, Y, z), (0, 0, 1), 'alu', CLAD)
    k.manway(V(X, Y, 2.6) + polar(r, -45), polar(1, -45), .4); b = V(X, Y, 1.9) + polar(r + .35, -120); k.cyl(b, b + V(0, 0, 1.9), .09, 'steel', GALV); k.box(b + V(.14, -.06, .95), (.12, .1, 1.4), 'dark'); [k.tube([b + V(0, 0, q), V(X, Y, 1.9 + q) + polar(r - .1, -120)], .05, 'steel', GALV, seg=7) for q in (.2, 1.7)]
    k.tag = 'riser'; k.cyl((X, Y, 6.7), (X, Y, 46.4), .5, 'steel', HOT, step=1.6, caps=False)
    for z in np.arange(9.4, 45, 5.2): k.flange((X, Y, z), (0, 0, 1), .5)
    k.lathe([(.5, 0), (1., .9), (1., 1.6), (1., 2.4), (1., 3.1), (.52, 3.9)], (X, Y, 46.4), (0, 0, 1), 'steel', HOT); k.flange((X, Y, 50.4), (0, 0, 1), .5)  # gas seal below the tip
    k.lathe([(.5, 0), (.5, 1.2), (.5, 2.4), (.54, 2.5), (.72, 3.1), (.72, 4.), (.72, 5.), (.62, 5.), (.6, 3.4)], (X, Y, TOP - 5.05), (0, 0, 1), 'dark', HOT); k.disc((X, Y, TOP - .75), (0, 0, 1), .66, 'black')
    k.disc((X, Y, TOP - .7), (0, 0, 1), .45, 'fire', FIRE)
    for i in range(12 if not k.lod else 0): e = polar(.72, 30 * i); k.box(V(X, Y, TOP - .35) + e * 1.02, (.05, .1, .6), 'dark', HOT, yaw=30 * i, bevel=0)
    k.torus((X, Y, TOP - .95), (0, 0, 1), 1.08, .09, 'steel', HOT, side=7)  # steam ring and its jets
    for i in range(12): a = 30 * i + 15; p = V(X, Y, TOP - .95); k.tube([p + polar(1.08, a), p + polar(1.06, a, .75), p + polar(.86, a, 1.)], .035, 'steel', HOT, seg=5) if k.lod < 2 else None
    for i in range(4 if k.lod < 2 else 0): a = 90 * i + 45; k.beam(V(X, Y, TOP - .95) + polar(.7, a), V(X, Y, TOP - .95) + polar(1.05, a), .07, 'dark', 'L')
    tr = .74; q = lambda a, z: V(X, Y, z) + polar(tr, a)
    k.pipe([q(180, 1.) + V(-.9, 0, 0), q(180, 6.9) + V(-.9, 0, 0), q(180, 7.4), q(180, 45.6), q(180, 46.3) + V(-.42, 0, 0), q(180, TOP - 1.7) + V(-.42, 0, 0), V(X - 1.08, Y, TOP - 1.3), V(X - 1.08, Y, TOP - .95)], .1, 'alu', CLAD, step=3.)
    for a in (60, 300, 0):  # pilot gas lines, each to its own pilot burner
        d = V(.5 * math.cos(math.radians(a)), .5 * math.sin(math.radians(a)), 0); lo = V(X, Y, .9) + polar(1.55, a)
        k.pipe([lo, lo + V(0, 0, 5.8), q(a, 7.4), q(a, 45.6), q(a, 46.4) + d, q(a, TOP - 1.9) + d, q(a, TOP - 1.4) + polar(.18, a), q(a, TOP - .9) + polar(.18, a)], .045, 'orange' if a else 'steel', PAINT if a else GALV, step=5.)
        p = q(a, TOP - .9) + polar(.18, a); k.cyl(p, p + polar(-.06, a, .75), .1, 'dark', HOT, r2=.12); k.disc(p + polar(-.06, a, .76), (0, 0, 1), .08, 'fire', FIRE)
    for z in np.arange(9, 45, 3.5):
        if k.lod < 2: k.torus((X, Y, z), (0, 0, 1), .7, .025, 'dark', side=3)


def drums(k):
    k.tag = 'knockout drum'; y, z, r = -5.65, 2.75, 1.1; ground_drum(k, .6, y, 9., r, 'white', PAINT, '#c9a04a', '#e8f6ff', z=z); [k.lathe([(r + .004, -.16), (r + .035, -.16), (r + .035, .16), (r + .004, .16)], (.6 + s * 3.55, y, z), (1, 0, 0), 'red') for s in (-1, 1)]
    port(k, -1, 1, [(-2.9, -4, PORT_Z), (-2.9, -4, 5.), (-2.9, y, 5.), (-2.9, y, z + r)], .42, 'steel', GALV); k.flange((-2.9, y, z + r + .3), (0, 0, 1), .42); k.beam((-4.6, -4, .15), (-4.6, -4, PORT_Z - .42), .2, 'dark')
    k.pipe([(3.6, y, z + r - .1), (3.6, y, 5.2), (3.6, -3.1, 5.2), (0, -3.1, 5.2), (0, Y - 1.1, 5.2)], .44, 'steel', GALV, bend=.9, flanges=(.07, .93)); k.beam((3.0, -3.1, .15), (3.0, -3.1, 4.75), .24, 'frame'); k.box((3.0, -3.1, .3), (.6, .6, .3), 'concrete', CONCRETE)
    p = V(5.35, y, z); b = p + V(.1, -.5, -.9); k.cyl(b, b + V(0, 0, 1.8), .09, 'steel', GALV); k.box(b + V(.15, 0, .9), (.1, .12, 1.4), 'dark'); [k.tube([b + V(0, 0, q), V(4.75, y - .5, b[2] + q)], .05, 'steel', GALV, seg=7) for q in (.25, 1.55)]
    # small platform over the drum for the nozzles and relief valve
    k.deck(-1.9, y - 1.5, 2.7, y - .7, z + 1.05, rails='swe'); k.ladder((2.76, y - 1.1, .15), z + .9, (1, 0, 0)); [k.beam((q, y - 1.42, .15), (q, y - 1.42, z + .8), .18, 'frame') for q in (-1.8, 2.6)]; k.lamps.append(V(.5, y - 1.7, z + 3))
    # liquid pump-out: drum boot, two pumps, and the line back to slops
    k.tag = 'pumps'; k.cyl((2.4, y, z - r - .55), (2.4, y, z - r + .15), .34, 'white'); k.pipe([(2.4, y, z - r - .5), (2.4, y, .75), (2.4, -3.95, .75), (4.7, -3.95, .75), (4.7, -.67, .75), (4.7, -.67, 1.9), (7., -.67, 1.9)], .13, 'steel', GALV, bend=.3, caps=True); 
    for x in (5.5, 6.7): k.pump(x, -2., 90, .7, 'blue', lift=1.9)
    k.pipe([(5.3, -1.4, 1.9), (7.3, -1.4, 1.9), (7.3, 2.6, 1.9), (7.3, 2.6, .15)], .1, 'steel', GALV, bend=.25, caps=True)


def ignition(k):
    k.tag = 'ignition'  # flame-front generator, pilot gas bottles, steam and pilot gas controls
    k.box((-5.9, 3.9, .3), (2.6, 3.6, .3), 'concrete', CONCRETE); k.box((-6.3, 3.9, 1.35), (.8, 2., 1.8), 'grey', bevel=.04); k.box((-5.87, 3.9, 1.6), (.05, 1.5, .8), 'black', bevel=0); k.box((-6.25, 3.9, 2.32), (1.3, 2.5, .1), 'blue')
    for i in range(3): k.cyl((-5.83, 3.4 + i * .5, 1.05), (-5.78, 3.4 + i * .5, 1.05), .07, ('red', 'green', 'rail')[i], seg=8)
    for i in range(5): x = -7.05 + i * .46; k.cyl((x, 6.6, .3), (x, 6.6, 1.65), .2, 'orange', seg=14 if not k.lod else None); k.lathe(k.head(.2), (x, 6.6, 1.65), (0, 0, 1), 'orange'); k.cyl((x, 6.6, 1.7), (x, 6.6, 1.95), .06, 'galv', GALV, seg=6)
    k.box((-6.13, 6.6, .24), (2.7, .8, .18), 'concrete', CONCRETE); k.pipe([(-7.05, 6.6, 2.), (-4.2, 6.6, 2.), (-4.2, 6.6, .6), (X + 1.55 * .5, 6.6, .6), (X + 1.55 * .5, Y + 1.55 * .866, .6), (X + 1.55 * .5, Y + 1.55 * .866, 1.)], .055, 'orange', PAINT, bend=.15); k.valve((-3.2, 6.6, .6), (1, 0, 0), .07); k.control_valve((-1.6, 6.6, .6), (1, 0, 0), .07); [k.beam((q, 6.6, .15), (q, 6.6, .54), .08, 'dark', 'L') for q in (-3.8, -.6)]; [k.beam((x, 6.95, .3), (x, 6.95, 1.5), .08, 'dark', 'L') for x in (-7.3, -4.95)]; k.beam((-7.3, 6.88, 1.3), (-4.95, 6.88, 1.3), .08, 'rail', 'L')
    k.pipe([(-5.85, 3.4, .75), (-4.6, 3.4, .75), (-4.6, 3.4, .32), (-4.6, -2.7, .32), (X + 1.55 * .5, -2.7, .32), (X + 1.55 * .5, Y - 1.55 * .866, .32), (X + 1.55 * .5, Y - 1.55 * .866, 1.)], .05, 'steel', GALV, bend=.15); k.pipe([(1.55 * .5, -1.6, .75), (1.95, -1.6, .75), (1.95, Y, .75), (1.55, Y, .75), (1.55, Y, 1.)], .05, 'steel', GALV, bend=.12)
    # steam to the tip, from the north edge through its control valve
    k.tag = 'steam'; k.pipe([(-7.3, 0.2, .3), (-7.3, .2, 1.1), (-1.64, .2, 1.1), (-1.64, Y, 1.1)], .13, 'alu', CLAD, bend=.3); k.control_valve((-6.1, .2, 1.1), (1, 0, 0), .13); [k.valve((q, .2, 1.1), (1, 0, 0), .12) for q in (-6.8, -5.3)]; [k.beam((q, .2, .15), (q, .2, .98), .1, 'dark', 'L') for q in (-7., -5., -2.6)]
    # water make-up drum for the seal
    k.tag = 'seal water'; x, y = 5.6, 5.6; k.cyl((x, y, .15), (x, y, .5), 1.2, 'concrete', CONCRETE); k.lathe([(1.01, 0), (1.01, 1.), (1.01, 2.), (1.01, 3.)] + [(a, 3. + b) for a, b in k.head(1.01)[1:]], (x, y, .5), (0, 0, 1), 'white'); k.lathe([(1.013, 0), (1.045, 0), (1.045, .3), (1.013, .3)], (x, y, 2.6), (0, 0, 1), 'blue'); k.manway((x + .71, y - .71, 1.6), (.7, -.7, 0), .3)
    k.pipe([(x - .95, y, 1.), (2.7, y, 1.), (2.7, 2.2, 1.), (1.1, 2.2, 1.)], .1, 'blue', PAINT, bend=.25, flanges=(.1, .95)); k.valve((3.9, y, 1.), (1, 0, 0), .1); k.pipe([(x, y, 3.8), (x, y, 4.3), (x, y + .8, 4.3), (x, y + .8, 3.9)], .07, 'steel', GALV, bend=.15)


def build(lod):
    k = site(lod, 2, 2); derrick(k); climb(k); riser(k); drums(k); ignition(k); core(k, 1.0, 4.4, (X, Y, 3.6), '#7fb7e8', '#d8efff')
    k.flare = V(X, Y, TOP); poles(k, ((7.2, 7.2), (-7.3, 1.9)), 6); monitor(k, -6.9, -5.9, 60); monitor(k, 7., -7., 140); return k
