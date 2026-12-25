"""Open-top storage tank, 24 x 24 m. The game draws the floating roof, so it can rise and fall: keep the inside clear."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CONCRETE, HOT, GALV, DECK
from .common import *

R, H, Z0 = 10., 14.2, .3     # shell radius and height, and the level it stands on
TOP = Z0 + H                 # rim
WALK = TOP - .95             # walkway round the outside, just below the rim
BLUE = '#2f6690'


def ring(k, z, prof, color, cls=PAINT, seg=None): k.lathe(prof, (0, 0, z), (0, 0, 1), color, cls, seg=seg)

def shell(k, seg):
    k.tag = 'shell'; n = [8, 5, 3][k.lod]; zs = np.linspace(0, H, n + 1)
    ring(k, .15, [(R + .75, 0), (R + .75, .22), (R + .1, .3)], 'concrete', CONCRETE, seg); ring(k, Z0, [(R + .1, .15), (R + .1, .19), (R, .19)], 'dark', seg=seg)  # ring wall and bottom plate
    ring(k, Z0, [(R, z) for z in zs], 'white', PAINT, seg); ring(k, Z0, [(R - .05, z) for z in zs[::-1]], 'steel', GALV, seg); ring(k, 0, [(R + .1, TOP - .1), (R + .1, TOP), (R - .05, TOP)], 'galv', GALV, seg); k.disc((0, 0, .5), (0, 0, 1), R - .05, 'dark', HOT, seg)
    ring(k, 0, [(R + .012, 11.1), (R + .012, 12.5)], BLUE, seg=seg)  # colour band
    if k.lod < 2:
        for i in range(1, 6): ring(k, Z0 + H * i / 6, [(R, -.025), (R + .025, 0), (R, .025)], 'white', seg=seg)  # course welds
        for i in range(6):  # vertical welds, staggered course by course
            for j in range([10, 0, 0][k.lod]): a = 36 * j + (18 if i % 2 else 0) + 7; k.strip(polar(R + .012, a - .14, Z0 + H * i / 6), polar(R + .012, a + .14, Z0 + H * i / 6), H / 6, '#b9b6ac')
    ring(k, 8.9, [(R, -.1), (R + .42, -.1), (R + .42, .06), (R, .06)], 'white', seg=seg)  # wind girder
    if not k.lod: [k.beam(polar(R, a, 8.45), polar(R + .36, a, 8.8), .08, 'white', 'L') for a in range(0, 360, 15)]

def walkway(k, seg):
    """Grating all the way round, with a gap in the rail where the stair arrives."""
    k.tag = 'walkway'; r1 = R + .95; ring(k, WALK, [(R, -.05), (r1, -.05), (r1, 0), (R, 0)], 'galv', DECK, seg); ring(k, WALK, [(r1, -.22), (r1 + .05, -.22), (r1 + .05, .08), (r1, .08)], 'dark', seg=seg); m = [40, 22, 12][k.lod]; k.rail([polar(r1, a, WALK) for a in np.linspace(STAIR[1] + 5.2, STAIR[1] + 360, m)], kick=False)
    if k.lod < 2: [k.beam(polar(R, a, WALK - .75), polar(R + .85, a, WALK - .12), .1, 'dark', 'L') for a in np.arange(0, 360, [12, 30][k.lod])]

STAIR = (-158, -48)          # angles where the stair starts and ends

def stair(k):
    k.tag = 'stairs'; a0, a1 = STAIR; n = [60, 30, 12][k.lod]; g = [30, 16, 8][k.lod]; r0, r1 = R + .1, R + .98; zb = .32
    f = lambda t, r, dz=0.: polar(r, a0 + (a1 - a0) * t, zb + (WALK - zb) * t + dz)
    for i in range(1, n): t = i / n; k.box(f(t, (r0 + r1) / 2, -.02), (r1 - r0 - .06, .33 * 64 / n, .045), 'galv', DECK, bevel=0, yaw=a0 + (a1 - a0) * t)
    for r in (r0, r1):  # stringers: flat plates on edge
        P, N, UV, F = [], [], [], []
        for i in range(g + 1):
            t = i / g; o = polar(1, a0 + (a1 - a0) * t)
            for s in (-1, 1): P += [f(t, r + s * .02, -.2), f(t, r + s * .02, .08)]; N += [o * s] * 2; UV += [(i, 0), (i, .28)]
            P += [f(t, r - .02, .08), f(t, r + .02, .08)]; N += [V(0, 0, 1)] * 2; UV += [(i, 0), (i, .04)]
            if i: q = 6 * i; F += [w for c in (0, 2, 4) for w in ((q + c - 6, q + c - 5, q + c + 1), (q + c - 6, q + c + 1, q + c))]
        k.add(P, N, UV, F, 'rail')
    k.rail([f(i / g, r1, .06) for i in range(g + 1)], h=1.05, kick=False); k.box(polar(R + .54, a0 - 2.2, .27), (1.2, .9, .24), 'concrete', CONCRETE, yaw=a0)
    if k.lod < 2: [k.beam(f(t, R, -.75), f(t, R + .95, -.2), .1, 'dark', 'L') for t in np.linspace(.1, .95, [11, 6][k.lod])]

def gauge_platform(k):
    """Level gauge at the head of the stair. Its pipe runs down the outside, so nothing meets the moving roof."""
    k.tag = 'gauge platform'; a = STAIR[1] + 9; o = polar(1, a); s = V(-o[1], o[0], 0); z = TOP + .45; ax = a; c = o * (R + .35)
    k.box(c + V(0, 0, z - .04), (2.1, 2.2, .08), 'galv', DECK, bevel=0, yaw=ax); [k.beam(c + s * q - o * 1.05 + V(0, 0, z - .16), c + s * q + o * 1.05 + V(0, 0, z - .16), .16, 'dark') for q in (-1.05, 1.05)]; e = [c + o * u + s * v + V(0, 0, z) for u, v in ((1.05, -1.1), (1.05, 1.1), (-1.05, 1.1), (-1.05, -1.1), (.1, -1.1))]; k.rail(e)
    [k.beam(o * R + s * q + V(0, 0, WALK), o * (R + 1.3) + s * q + V(0, 0, z - .2), .1, 'dark', 'L') for q in (-.95, .95)]
    q = c + s * -1.5 + o * .62; [k.box(q + V(0, 0, WALK + .47 * (i + 1)) - s * .28 * (1 - i), (.75, .28, .05), 'galv', DECK, bevel=0, yaw=ax) for i in range(2)]  # two steps up from the walkway
    p = o * (R + .22) + s * .5; k.cyl(V(p[0], p[1], .5), V(p[0], p[1], z + .55), .16, 'galv', GALV, seg=[10, 6, 4][k.lod]); k.lathe([(.16, 0), (.27, 0), (.27, .1), (0, .1)], p + V(0, 0, z + .55), (0, 0, 1), 'steel', GALV); k.box(p + V(0, 0, z + .85), (.4, .4, .42), 'blue', yaw=ax); k.box(p + o * .75 + V(0, 0, z + .62), (.34, .28, .4), 'grey', yaw=ax); k.beam(p + o * .75 + V(0, 0, z), p + o * .75 + V(0, 0, z + .5), .09, 'dark')
    q = c + s * 1. + o * .95; k.cyl(q + V(0, 0, z), q + V(0, 0, z + 2.2), .05, 'galv', GALV, seg=6); k.lamp(q[0], q[1], z + 2.2, arm=tuple(-o[:2]))

def fittings(k):
    k.tag = 'fittings'
    for a in (-58, 66, 122): k.nozzle(polar(R + .16, a, 1.25), polar(1, a), .42, .34, blind=True, color='white'); k.lathe([(.45, 0), (.85, 0), (.8, .05), (.45, .05)], polar(R - .012, a, 1.25), polar(1, a), 'white')  # manways with reinforcing plates
    k.box(polar(R + .06, -98, .78), (.12, 1.5, .8), 'white', yaw=-98); k.nozzle(polar(R + .16, -98, .78), polar(1, -98), .3, .19, blind=True, color='white')  # clean-out door
    for s in (-1, 1): a = 0 if s > 0 else 180; k.lathe([(.45, 0), (.95, 0), (.9, .05), (.45, .05)], (s * (R - .012), 0, PORT_Z), (s, 0, 0), 'white'); k.flange((s * (R + .32), 0, PORT_Z), (s, 0, 0), .4)
    # foam: a main round the foot, risers clear of the stair, and a pourer over the rim at each
    fa = (-168, -24, 52, 142); rm = R + 1.25; n = [22, 12, 6][k.lod]
    for a, b in ((-168, -24), (52, 142)): k.tube([polar(R + .3, a, .5), polar(rm, a, .5)] + [polar(rm, q, .5) for q in np.linspace(a, b, n)[1:-1]] + [polar(rm, b, .5), polar(R + .3, b, .5)], .08, 'red', seg=7, bend=.12); [k.beam(polar(rm, q, .15), polar(rm, q, .43), .1, 'dark') for q in np.linspace(a, b, 7)[1:-1] if k.lod < 2]
    k.tube([polar(rm, 97, .5), polar(rm, 97, .1)], .08, 'red', seg=7)  # the north main is fed from underground
    for a in fa:
        k.pipe([polar(R + .3, a, .5), polar(R + .3, a, TOP + .55), polar(R - .12, a, TOP + .55), polar(R - .12, a, TOP + .3)], .075, 'red', PAINT, seg=7, bend=.2); k.box(polar(R + .1, a, TOP + .55), (.34, .7, .5), 'red', yaw=a); k.valve(polar(R + .3, a, 1.3), (0, 0, 1), .08, up=polar(1, a))
        if k.lod < 2: [k.box(polar(R + .15, a, z), (.32, .22, .06), 'dark', yaw=a, bevel=0) for z in (3.5, 6.5, 11.)]
    # water draw-off with its sump, thermometers, earthing straps
    a = -78; p, o = polar(R, a, .95), polar(1, a); k.pipe([p, p + o * .8, p + o * .8 - V(0, 0, .65)], .1, 'steel', GALV, bend=.2); k.valve(p + o * .4, o, .1); k.box(polar(R + .78, a, .4), (.5, .7, .14), 'dark', yaw=a)
    for a in (-49, 160): k.box(polar(R + .1, a, 1.7), (.16, .2, .26), 'grey', yaw=a)
    # hazard diamond on the camera side
    for w, c, r in ((1.9, 'white', .05), (1.72, 'red', .07)): k.box(polar(R + r, -90, 10.2 - 3.3), (w, .04, w), c, bevel=0, axes=np.array([[.707, 0, .707], [0, 1, 0], [-.707, 0, .707]]))

def yard(k):
    """What stands in the corners: transfer pump, mixer, foam station, sump."""
    k.tag = 'yard'; x, y = 9.7, -9.4; k.pump(x, y, 90, .72, 'blue', lift=1.7); z = .15 + 2.3 * .72
    k.pipe([(x, y + 1.9 * .72, z - .15), (x, y + 1.9 * .72, z + .35), (x, -5.2, z + .35), (x, -5.2, 1.), (8.52, -5.2, 1.)], .13, 'steel', GALV, bend=.3); k.valve((9.12, -5.2, 1.), (1, 0, 0), .13); k.box((8.6, -5.2, 1.), (.1, .7, .7), 'white', yaw=-31); k.pipe([(x, y + .86 * .72, z - .1), (x, y + .86 * .72, z + .5), (x - 1.3, y + .86 * .72, z + .5), (x - 1.3, y + .86 * .72, .55)], .1, 'steel', GALV, bend=.25); k.lathe([(.26, 0), (.26, .4), (.12, .4)], (x - 1.3, y + .86 * .72, .15), (0, 0, 1), 'dark')
    # side-entry mixer
    a = -140; o = polar(1, a); p = polar(R, a, 1.35); k.lathe([(.36, 0), (.36, .3), (.5, .3), (.5, .4), (.2, .4), (.2, .9)], p, o, 'grey'); k.cyl(p + o * .9, p + o * 1.75, .3, 'green'); k.beam(V(*(p + o * .85)[:2], .15), p + o * .85 - V(0, 0, .3), .14, 'dark')
    # foam station
    x, y = -9.9, -9.9; k.cyl((x, y, .55), (x, y, 1.75), .42, 'red'); k.lathe([(a, b) for a, b in k.head(.42)], (x, y, 1.75), (0, 0, 1), 'red'); k.lathe([(.36, 0), (.42, .1)], (x, y, .45), (0, 0, 1), 'red'); [k.beam((x + a, y + b, .15), (x + a, y + b, .8), .08, 'dark', 'L') for a in (-.3, .3) for b in (-.3, .3)]; e = polar(R + 1.25, -128, .5); k.tube([(x, y, .5), e], .07, 'red', seg=7)
    monitor(k, -10.7, 9.6, -45); poles(k, ((10.9, -10.9), (-10.9, 10.9)), 6)
    if not k.lod: k.box((9.9, 10.2, .21), (1.6, 1.2, .1), 'galv', DECK, bevel=0); k.box((9.9, 10.2, .19), (1.8, 1.4, .08), 'concrete', CONCRETE, bevel=0)


def build(lod):
    k = site(lod, 3, 3); seg = [80, 44, 26][lod]; shell(k, seg); walkway(k, seg); stair(k); gauge_platform(k); fittings(k); yard(k)
    for s in (-1, 1): port(k, s, 1, [(s * (R - .03), 0, PORT_Z)], .4, valve=False)
    lamps(k, [polar(R + .9, a, WALK + 2.4) for a in (-90, -140, 30, 150)] + [(-7.5, -8.6, 3.5), (3.5, -10.6, 3.5)])
    return k
