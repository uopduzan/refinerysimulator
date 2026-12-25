"""In-line fuel blender: four colour-coded components, metered into one header and mixed on the way out.

Flow, once per colour: in from the west, up into a component vessel, down through a pump, then a strainer, flow meter,
and control valve into the header. The header feeds the orange static mixer, and the blend leaves east past the
analyser, which trims the valves. Additives are dosed from the north just before the mixer.
"""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *
from .terminal import bollard, cabinet, crossover, gauge, hut, paint, smooth, tray
from .dock import bund, dose_tank

COLS = ('red', 'rail', 'blue', 'green')
HOT_C, COOL_C = ('#ff7d6b', '#ffc94d', '#7fb0e0', '#8fd08a'), ('#ffc9bf', '#fff0c0', '#cfe6ff', '#d5f5d0')
XH = 4.8          # the header runs north-south here
XM = 7.8          # and the mixer here


def loop_valve(k, c, r, color):
    """Control valve with a broad diaphragm in the component's colour and a positioner on its yoke."""
    c = np.asarray(c, float); d = V(1, 0, 0); z = V(0, 0, 1); l = r * 2.2
    if k.lod == 2: return k.cyl(c, c + z * 1.25, r * 2, color)
    k.lathe([(r, -l), (r * 1.6, -l), (r * 1.6, -l * .8), (r * 1.2, -l * .7), (r * 1.7, 0), (r * 1.2, l * .7), (r * 1.6, l * .8), (r * 1.6, l), (r, l)], c, d, 'grey'); k.cyl(c, c + z * r * 2.6, r * .75, 'steel', GALV); q = c + z * r * 2.6; k.lathe([(r * .75, 0), (r * 1.15, 0), (r * 1.15, .07), (r * .4, .07)], q, z, 'grey')
    for s in (-1, 1): k.cyl(q + V(0, s * r * .75, 0), q + V(0, s * r * .75, .5), .03, 'galv', GALV, seg=6, caps=False)
    k.cyl(q, q + z * .5, .03, 'galv', GALV, seg=6); k.box(q + V(0, -r * 1.15, .27), (.24, .16, .3), 'white', bevel=.02); R = .52; k.lathe([(.1, 0), (R * .6, 0), (R, .15), (R * 1.07, .16), (R * 1.07, .21), (R, .22), (R * .55, .36), (0, .4)], q + z * .48, z, color); k.bolts(q + z * .69, z, R * 1.01, 12, .022, .04)

def vessel(k, i, y):
    """Component vessel on legs, with a top platform, relief valve, and level glass."""
    k.tag = 'vessels'; c, x, yc, r = COLS[i], -8.2, y + 1.95, 1.4; z0, h = 3.4, 4.3; o = V(x, yc, 0)
    for a in (45, 135, 225, 315): p = o + polar(r - .12, a); k.beam(p + V(0, 0, .5), p + V(0, 0, z0 + .7), .24, 'frame', up=polar(1, a)); k.box(p + V(0, 0, .32), (.55, .55, .36), 'concrete', CONCRETE); q = o + polar(r - .12, a + 90); k.beam(p + V(0, 0, 1.), q + V(0, 0, 1.), .1, 'frame', 'L')
    n = [7, 4, 2][k.lod]; k.lathe([(a, -b) for a, b in k.head(r)[::-1]] + [(r, h * j / n) for j in range(1, n)] + [(r, h)], o + V(0, 0, z0), (0, 0, 1), 'white', PAINT); k.lathe([(a, b) for a, b in k.head(r)], o + V(0, 0, z0 + h), (0, 0, 1), c, PAINT)
    k.lathe([(r + .004, 0), (r + .01, 0), (r + .01, 1.15), (r + .004, 1.15)], o + V(0, 0, z0 + 1.35), (0, 0, 1), c); [k.lathe([(r, -.04), (r + .04, -.04), (r + .04, .04), (r, .04)], o + V(0, 0, z), (0, 0, 1), 'grey') for z in (z0, z0 + h)]
    # filling line, platform and ladder, manway, relief valve, level glass
    port(k, -1, i, [(x, y, PORT_Z), (x, y, 4.35), (x, yc - r + .05, 4.35)], .24, c, PAINT); k.flange((x, y + .42, 4.35), (0, 1, 0), .24, c, PAINT); zd = 6.95; k.ring_deck(o + V(0, 0, zd), r + .04, r + .95, -165, 25, gaps=((-60, -40),)); k.ladder(o + polar(r + 1.2, -50, .15), zd - .15, polar(1, -50))
    zt = z0 + h + r * .5; k.nozzle((x, yc, zt - .05), (0, 0, 1), .3, .3, blind=True, color='steel'); p = o + polar(.75, -20, zt - .2); k.cyl(p, p + V(0, 0, .5), .1, 'steel', GALV); k.lathe([(.16, 0), (.16, .34), (.1, .46), (.1, .8), (0, .84)], p + V(0, 0, .5), (0, 0, 1), 'red'); k.pipe([p + V(0, 0, .7), p + V(.55, 0, .7), p + V(.55, 0, 1.6)], .08, 'steel', GALV, bend=.15)
    b = o + polar(r + .3, -120); k.cyl(b + V(0, 0, z0 + .4), b + V(0, 0, z0 + 3.), .07, 'steel', GALV); [k.tube([b + V(0, 0, z0 + q), o + polar(r - .03, -120, z0 + q)], .04, 'steel', GALV, seg=6) for q in (.6, 2.8)]; k.box(b + V(0, -.1, z0 + 1.7), (.12, .06, 2.), 'black', bevel=0)
    core(k, r * .84, h * .95, (x, yc, z0 + h / 2), HOT_C[i], COOL_C[i]); k.lamps.append(V(x + .4, y - .6, zd + 2.))

def line(k, i, y):
    """Pump, strainer, meter, and control valve for one component."""
    c = COLS[i]; yc = y + 1.95; k.tag = 'pumps'; xp, s = -4.4, .85; k.pump(xp, yc, 180, s, c, lift=1.35); zp = .15 + 2.5 * s; xs, xd = xp - 1.9 * s, xp - .86 * s; k.pipe([(-8.2, yc, 2.85), (-8.2, yc, zp), (xs, yc, zp), (xs, yc, zp - .6)], .2, c, PAINT, bend=.35, flanges=(.5,))
    k.tag = 'component lines'; z = 1.3; P = lambda x, h=0.: V(x, y, z + h); d = V(1, 0, 0); r = .22; k.pipe([(xd, yc, zp - .6), (xd, yc, zp), (xd, y, zp), (xd, y, z), (XH, y, z)], r, c, PAINT, bend=.35, flanges=(.33, .77), step=1.2); k.valve(P(-4.1), d, r); k.valve(P(3.75), d, r)
    k.cyl(P(-2.95, -.55), P(-2.95, .62), .36, c, step=.5); k.flange(P(-2.95, .66), (0, 0, 1), .36, c, PAINT, blind=True); k.tube([P(-3.1, .76), P(-3.1, 1.), P(-2.8, 1.), P(-2.8, .76)], .025, 'dark', seg=5)
    k.lathe([(r, -.7), (.42, -.7), (.42, -.56), (.33, -.5), (.4, -.25), (.4, .25), (.33, .5), (.42, .56), (.42, .7), (r, .7)], P(-1.45), d, 'white'); k.cyl(P(-1.45, .36), P(-1.45, .7), .09, 'galv', GALV); k.box(P(-1.45, .92), (.5, .4, .48), 'white', bevel=.05); k.box(P(-1.45, .95) - V(0, .21, 0), (.36, .02, .24), 'black', bevel=0); k.box(P(-1.45, 1.17), (.52, .42, .06), c, bevel=0)
    loop_valve(k, P(1.), r, c); gauge(k, P(-2.2, r)); gauge(k, P(2., r)); crossover(k, -.2, y - .75, y + .75, 1.95, .75, .95)
    [k.box((q, y, .58), (.24, .6, .86), 'concrete', CONCRETE) for q in (-4.75, -2.2, .1, 2.9)]; bund(k, -10.3, y + .45, -2.7, y + 3.3, .45)
    # name board in the component's colour
    p = V(-1.45, y + 1.15, .15); [k.beam(p + V(s * .6, 0, 0), p + V(s * .6, 0, 2.55), .08, 'dark') for s in (-1, 1)]; k.box(p + V(0, -.07, 2.3), (1.7, .06, .95), 'white', bevel=.02); k.box(p + V(0, -.11, 2.3), (1.56, .04, .81), c, bevel=0); [k.box(p + V((j - i / 2) * .24, -.14, 2.3), (.12, .02, .5), 'white', bevel=0) for j in range(i + 1)]

def mixer(k):
    k.tag = 'mixer'; z = 1.3; k.pipe([(XH, -12.6, z), (XH, 12.6, z)], .38, 'alu', CLAD, step=1.5, flanges=(.1, .36, .64, .9)); [k.lathe([(.38, 0), (.36, .12), (.22, .2), (0, .22)], (XH, s * 12.6, z), (0, s, 0), 'alu', CLAD) for s in (-1, 1)]; [k.box((XH, y, .5), (.8, .3, .74), 'concrete', CONCRETE) for y in (-10., -4., 0, 7.5, 10.)]
    ym, zm = -6.4, 2.; k.pipe([(XH, ym, z), (6.1, ym, z), (6.1, ym, zm), (XM, ym, zm), (XM, -5.3, zm)], .36, 'alu', CLAD, bend=.5, flanges=(.1,)); d = V(0, 1, 0); q = V(XM, -5.3, zm); L = 6.8; R = .74
    k.lathe([(.36, 0), (.36, .15), (R, .75)] + [(R, .75 + i * .88) for i in range(1, 7)] + [(.36, L - .15), (.36, L)], q, d, 'orange', seg=[44, 20, 11][k.lod]); [k.flange(q + d * f, d, .36) for f in (.02, L - .02)]
    t = np.linspace(0, 1, [81, 31, 13][k.lod])  # the helix outside follows the blades inside
    for s in (0, math.pi): k.tube([q + d * (.95 + u * (L - 1.9)) + V(math.cos(u * 10 * math.pi / 2 + s), 0, math.sin(u * 10 * math.pi / 2 + s)) * (R + .03) for u in t], .06, 'white', seg=6, bend=1e-9)
    for y in (-3.7, -.1): k.box((XM, y, .7), (1.3, .45, 1.1), 'concrete', CONCRETE, bevel=.05, grid=.8); k.lathe([(R + .01, -.16), (R + .11, -.16), (R + .11, .16), (R + .01, .16)], (XM, y, zm), d, 'dark')
    k.pipe([(XM, 1.5, zm), (XM, 2.75, zm), (XM, 2.75, PORT_Z), (XM, 4, PORT_Z), (9.4, 4, PORT_Z)], .36, 'alu', CLAD, bend=.3); port(k, 1, 1, [(9.4, 4, PORT_Z)], .34); k.beam((XM, 3.6, .15), (XM, 3.6, PORT_Z - .4), .22, 'dark')
    # sample taps: a fast loop of thin tube from the mixer outlet to the analyser and back
    for i in range(3): x = XM - .12 + i * .12; k.tube([(x, 2.2, zm + .3), (x, 2.2, 3.2 + i * .12), (x, 5.9, 3.2 + i * .12), (x + .5, 5.9, 3.2 + i * .12), (x + .5, 5.9, 1.6 + i * .12), (x + .5, 7., 1.6 + i * .12)], .03, 'galv', GALV, seg=6)
    k.beam((XM + .75, 5.75, .15), (XM + .75, 5.75, 3.5), .12, 'frame'); k.beam((XM + .75, 5.75, 3.12), (XM - .3, 5.75, 3.12), .08, 'frame'); gauge(k, (XM, 2.45, zm + .3))

def overhead(k):
    """Pipe and cable rack above the control valves."""
    k.tag = 'pipe rack'; xa, xb, z = 1.75, 3.25, 4.6; ys = (-14., -8., 0., 8., 14.)
    for y in ys:
        for x in (xa, xb): k.beam((x, y, .15), (x, y, z + .1), .26, 'frame'); k.box((x, y, .3), (.6, .6, .32), 'concrete', CONCRETE)
        k.beam((xa, y, z), (xb, y, z), .24, 'frame'); k.beam((xa, y, z - 1.1), (xb, y, z - .1), .1, 'frame', 'L')
    for x in (xa, xb): k.beam((x, ys[0], z - .02), (x, ys[-1], z - .02), .22, 'frame')
    for x, r, c, s in ((2.02, .17, 'alu', CLAD), (2.36, .09, 'steel', GALV), (2.6, .07, 'blue', PAINT)): h = z + .14 + r; k.pipe([(x, -14.7, .15), (x, -14.7, h), (x, 14.7, h), (x, 14.7, .15)], r, c, s, bend=.35, flanges=(.06, .5, .94)); [k.shoe((x, y, h), r) for y in ys]
    tray(k, (2.98, -14.1, z + .25), (2.98, 14.1, z + .25), w=.4)
    for y in (12., 4., -4., -12.): k.tube([(2.36, y - .5, z + .2), (2.36, y - .5, 4.05), (1., y - .5, 4.05), (1., y - .5, 2.6), (1., y - .22, 2.55)], .025, 'galv', GALV, seg=5, bend=.12); k.tube([(2.9, y + .4, z + .2), (2.9, y + .4, 3.7), (-1.05, y + .4, 3.7), (-1.05, y + .4, 2.35), (-1.3, y + .15, 2.3)], .035, 'black', seg=5, bend=.15)
    tray(k, (3.2, -10.2, 3.2), (5.4, -10.2, 3.2), (.62,)); [k.tube([(3. + i * .06, -10.35 + i * .1, z + .2), (3. + i * .06, -10.35 + i * .1, 3.25), (3.4, -10.35 + i * .1, 3.2)], .04, 'black', seg=6, bend=.15) for i in range(4)]
    k.lamps += [V(2.5, y, 4.2) for y in (-10, -2, 6, 13)]

def quality(k):
    """Analyser house with its gas bottles, and the additive tanks."""
    hut(k, 9.4, 8.3, 3.2, 2.4, 2.5, 'green', door=.22, glass=(-.2,), plant=False); k.tag = 'analyser'
    for i, c in enumerate(('red', 'grey', 'green', 'grey')): p = V(7.35, 7.45 + i * .34, .15); k.cyl(p, p + V(0, 0, 1.45), .13, c, seg=12); k.lathe([(.13, 0), (.1, .1), (.05, .16), (.05, .28), (0, .28)], p + V(0, 0, 1.45), (0, 0, 1), c, seg=12)
    k.box((7.52, 7.96, 1.), (.05, 1.5, .08), 'dark', bevel=0); k.tube([(7.35, 7.35, 1.85), (7.35, 8.6, 1.85)], .025, 'galv', GALV, seg=5); q = V(9.8, 8.6, 3.05); k.cyl(q, q + V(0, 0, 1.4), .12, 'galv', GALV); k.lathe([(.24, 0), (.05, .2), (0, .2)], q + V(0, 0, 1.4), (0, 0, 1), 'galv', GALV); k.box((8.9, 8.5, 3.45), (1., .8, .55), 'galv', GALV)
    k.tag = 'additives'; bund(k, 6.3, 10.6, 11.2, 14.9, .6)
    for i, c in enumerate(('orange', 'blue', 'white')): q = dose_tank(k, 7.2 + i * 1.5, 13.7, c, .62, 2.1); k.pipe([q, q + V(0, 0, .3), (q[0], 10.95, 1.3), (q[0], 10.95, .75)], .045, 'orange', PAINT, bend=.1)
    k.pipe([(11., 10.95, .75), (5.75, 10.95, .75), (5.75, -6.4, .75), (5.75, -6.4, 1.)], .07, 'orange', PAINT, bend=.2, caps=True); k.valve((5.75, -5.4, .75), (0, 1, 0), .07); [k.box((5.75, y, .4), (.3, .2, .5), 'concrete', CONCRETE) for y in (-4., 0., 3., 6.5, 9.5)]

def bays(k):
    """What fills the space between the component lines: utility lines on sleepers, and the off-spec drum."""
    k.tag = 'utilities'; z = .62
    for y, cs in ((9., (('alu', CLAD, .16), ('steel', GALV, .11), ('green', PAINT, .09), ('steel', GALV, .13))), (-14.2, (('red', PAINT, .13), ('steel', GALV, .1)))):
        for j, (c, cls, r) in enumerate(cs):
            q = y - j * .46; k.pipe([(-10.7, q, .1), (-10.7, q, z + r), (1.1 - j * .1, q, z + r), (1.1 - j * .1, q, .1)], r, c, cls, bend=.3, flanges=(.12, .8), step=2.); k.valve((-9.2 + j * .5, q, z + r), (1, 0, 0), r)
        n = len(cs); [k.box((x, y - (n - 1) * .23, .36), (.3, n * .46 + .2, .44), 'concrete', CONCRETE, grid=.8) for x in (-9.9, -6.6, -3.4, -.2)]
    x, y, r = -5.6, -7.05, .82; k.tag = 'off-spec drum'; k.drum((x, y, 1.75), 5.2, r, 'white', PAINT); k.lathe([(r + .004, -.3), (r + .01, -.3), (r + .01, .3), (r + .004, .3)], (x, y, 1.75), (1, 0, 0), 'orange'); k.manway((x - 2.55, y, 1.75), (-1, 0, 0), .32)
    k.pipe([(XH - .3, -7.05, 1.3), (-1.2, -7.05, 1.3), (-1.2, -7.05, 3.1), (-4.2, -7.05, 3.1), (-4.2, -7.05, 2.45)], .15, 'steel', GALV, bend=.35, flanges=(.08, .95)); k.valve((.6, -7.05, 1.3), (1, 0, 0), .15); [k.beam((q, -7.05, .15), (q, -7.05, 1.12), .14, 'dark') for q in (-.6, 3.6)]; core(k, .68, 4.6, (x, y, 1.75), '#c86a24', '#e8d06a', True)
    p = V(-6.6, y, 1.75 + r - .05); k.cyl(p, p + V(0, 0, .45), .09, 'steel', GALV); k.lathe([(.15, 0), (.15, .3), (.09, .42), (.09, .7), (0, .74)], p + V(0, 0, .45), (0, 0, 1), 'red'); k.pipe([p + V(0, 0, .65), p + V(-.45, 0, .65), p + V(-.45, 0, 1.4)], .07, 'steel', GALV, bend=.15)
    # starter panels and a hose reel beside the middle walkway
    cabinet(k, -10., 1.3, 1.3, .5, 1.6); cabinet(k, -8.7, 1.3, 1.0, .5, 1.6); p = V(-7.4, 2.4, .15); k.beam(p, p + V(0, 0, 1.5), .12, 'red'); k.lathe([(.5, -.16), (.5, -.12), (.2, -.12), (.2, .12), (.5, .12), (.5, .16), (0, .16)], p + V(0, -.25, 1.25), (0, 1, 0), 'red'); [k.torus(p + V(0, -.25 + i * .08, 1.25), (0, 1, 0), R, .05, 'black') for i in (-1, 0, 1) for R in (.28, .37)]; k.disc(p + V(0, -.42, 1.25), (0, -1, 0), .5, 'red')

def yard(k):
    k.tag = 'site'; cabinet(k, 10.4, -7.4, 1.4, .6, 1.8); cabinet(k, 10.3, 1.6, 1.0, .6, 1.5, 'white'); k.box((10., -3.6, .22), (1.5, 1.5, .14), 'rust', bevel=0)
    for i, (x, y) in enumerate(((-.36, -.36), (.36, -.36), (-.36, .36), (.36, .36))): p = V(10. + x, -3.6 + y, .29); k.lathe([(.3, 0), (.3, .3), (.315, .3), (.315, .33), (.3, .33), (.3, .6), (.315, .6), (.315, .63), (.3, .63), (.3, .9), (.27, .87), (0, .87)], p, (0, 0, 1), COLS[i], seg=[20, 12, 8][k.lod])
    k.tube([(10.9, -1., .15), (10.9, -1., 2.4), (10.4, -1., 2.4)], .05, 'green', seg=8); k.cyl((10.4, -1., 2.22), (10.4, -1., 2.38), .2, 'green', r2=.08); k.lathe([(.05, 0), (.22, .14), (.22, .18)], (10.6, -1., 1.), (0, 0, 1), 'green'); k.cyl((10.85, -1., 1.05), (10.6, -1., 1.05), .035, 'green', seg=6)
    [paint(k, -3.4, .95 + s * .65, 9.8, .1) for s in (-1, 1)]; [bollard(k, x, -14.9) for x in (4.6, 11.)]


def build(lod):
    k = smooth(site(lod, 3, 4))
    for i in range(4): vessel(k, i, row(k, i)); line(k, i, row(k, i))
    mixer(k); overhead(k); quality(k); bays(k); hut(k, 8.3, -11.3, 5.6, 4.4, 3.1, 'blue', side=-1); yard(k); lamps(k, [(XM, -2, 4.6), (9.4, 3, 4.5), (8.6, 11.4, 4)]); poles(k, ((-10.9, -14.9), (10.9, 5.9), (-10.9, 8.6))); monitor(k, 10.8, -5.8, 160); monitor(k, -4., 1., -60); return k
