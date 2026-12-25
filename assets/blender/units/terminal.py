"""Pipeline receiving station: pig receiver, metering skid, pipe prover, booster pumps, control building, radio mast.

Flow: the buried pipeline rises in the west, passes the shutdown valve and a barred tee, and turns north into
the meter runs. A receiver on the straight leg catches cleaning pigs. Metered crude goes through the yellow prover
loop when it is being checked, then to the booster pumps, and leaves east. Surges relieve into the white drum.
"""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


# ---- small parts also used by the dock and the blender ------------------------
def smooth(k, f=1.4):
    """More sides on round parts wider than a hand rail: small sites have triangles to spare for it.

    Far away the kit draws anything under 1 m radius with three sides, so tanks get a floor of seven here."""
    base = k.seg; k.seg = lambda r, lo=6, hi=72: int(max(base(r, lo, hi) * (f if k.lod == 0 and r >= .24 else 1), [0, 10, 7][k.lod] if r >= .3 else 0))
    return k

def turned(at, yaw):
    """Place local points: forward, left, up."""
    d = polar(1, yaw); n = V(-d[1], d[0], 0); o = np.asarray(at, float); return lambda a, b, h: o + d * a + n * b + V(0, 0, h)

def prism(k, poly, y0, y1, color, at=(0, 0, 0), yaw=0., b=.06, cls=PAINT, wear=.3):
    """Solid with a convex side outline of (forward, up) points, between y0 and y1, with softened edges."""
    o = turned(at, yaw); q = np.array(poly, float); c = q.mean(0); b = b if k.lod == 0 else 0; s = q - np.array([unit(p - c) * b * 1.3 for p in q]); n = len(q); d = o(1, 0, 0) - o(0, 0, 0); left = o(0, 1, 0) - o(0, 0, 0); P, N, UV, F, W = [], [], [], [], []
    def face(p, nn, w): m = len(P); P.extend(p); N.extend([nn] * len(p)); UV.extend([(i % 2, i // 2) for i in range(len(p))]); W.extend([w] * len(p)); F.extend([(m, m + i, m + i + 1) for i in range(1, len(p) - 1)])
    for i in range(n):
        p, r = q[i], q[(i + 1) % n]; e = r - p; out = np.array([e[1], -e[0]]); out = out if out @ ((p + r) / 2 - c) > 0 else -out; nn = unit(d * out[0] + V(0, 0, out[1])); face([o(p[0], y0 + b, p[1]), o(r[0], y0 + b, r[1]), o(r[0], y1 - b, r[1]), o(p[0], y1 - b, p[1])], nn, 0.)
        if b:
            for y, sg in ((y0, -1), (y1, 1)): sp, sr = s[i], s[(i + 1) % n]; face([o(p[0], y - sg * b, p[1]), o(r[0], y - sg * b, r[1]), o(sr[0], y, sr[1]), o(sp[0], y, sp[1])], unit(nn + left * sg), wear)
    for y, sg in ((y0, -1), (y1, 1)): face([o(p[0], y, p[1]) for p in s], left * sg, 0.)
    k.add(P, N, UV, F, color, cls, W)

def wheel(k, c, out, r, w, color='galv'):
    """Tyre and rim. c is the middle of the outer face."""
    o = unit(np.asarray(out, float)); c = np.asarray(c, float); n = [20, 11, 7][k.lod]
    if k.lod == 2: k.cyl(c - o * w, c, r, 'black', seg=n); return
    k.lathe([(r * .7, -w), (r * .95, -w), (r, -w * .85), (r, -w * .15), (r * .95, 0), (r * .64, 0), (r * .6, -.06)], c, o, 'black', seg=n); k.lathe([(r * .6, -.05), (r * .5, -.1), (r * .24, -.04), (r * .2, .03), (0, .03)], c, o, color, GALV, seg=n)
    k.bolts(c - o * .08, o, r * .38, 6, .025, .05)

def paint(k, x, y, w, d, color='rail'):
    """Painted marking on the slab."""
    if k.lod < 2: k.box((x, y, .158), (w, d, .016), color, bevel=0, grid=2.)

def bollard(k, x, y): k.cyl((x, y, .15), (x, y, 1.15), .11, 'rail', seg=12); k.lathe([(.115, 0), (.115, .14)], (x, y, .8), (0, 0, 1), 'black', seg=12)

def gauge(k, p, h=.45):
    """Pressure gauge on a stub, facing south."""
    if k.lod: return
    p = np.asarray(p, float); q = p + V(0, 0, h); k.cyl(p, q, .025, 'galv', GALV, seg=6, caps=False); k.lathe([(0, .06), (.12, .06), (.13, 0), (.13, -.08), (0, -.08)], q + V(0, -.04, .1), (0, 1, 0), 'dark', seg=14); k.disc(q + V(0, -.125, .1), (0, -1, 0), .105, 'white', seg=14)

def grating(k, x0, y0, x1, y1, z): k.box(((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, y1 - y0, .06), 'galv', DECK, bevel=0, grid=1.5)

def crossover(k, x, y0, y1, z, w=.9, run=1.0):
    """Step-over platform across pipes running east-west, with a flight at each end."""
    k.deck(x - w / 2, y0, x + w / 2, y1, z, rails='we'); [k.beam((x + s * (w / 2 - .06), q, .15), (x + s * (w / 2 - .06), q, z - .3), .1, 'dark', 'L') for s in (-1, 1) for q in (y0 + .1, y1 - .1)]
    k.stairs((x, y0 - run, .15), (x, y0, z), w - .1); k.stairs((x, y1 + run, .15), (x, y1, z), w - .1)

def tray(k, a, b, legs=(), w=.5):
    """Cable tray from a to b, square to an axis, on posts at the given fractions."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); n = V(-d[1], d[0], 0); L = float(np.linalg.norm(b - a)); yaw = math.degrees(math.atan2(d[1], d[0]))
    for s in (-1, 1): k.box((a + b) / 2 + n * s * w / 2, (L, .04, .14), 'galv', GALV, bevel=0, yaw=yaw)
    if not k.lod: [k.box(a + d * (i + .5) * .45 - V(0, 0, .05), (.05, w, .03), 'galv', GALV, bevel=0, yaw=yaw) for i in range(int(L / .45))]
    for i in range(4 if not k.lod else 1): q = n * ((i - 1.5) * .1 if not k.lod else 0); k.tube([a + q, b + q], .04 if not k.lod else .14, 'black', seg=6)
    for f in legs: p = a + (b - a) * f; k.beam((p[0], p[1], .15), p - V(0, 0, .1), .12, 'frame'); k.box(p - V(0, 0, .11), (.1, w + .16, .08), 'frame', bevel=0, yaw=yaw)

def cabinet(k, x, y, w=.9, d=.5, h=1.7, color='grey', yaw=0.):
    """Outdoor electrical cabinet, doors facing south when yaw is 0."""
    o = turned((x, y, .15), yaw - 90); k.box(o(0, 0, .08), (w + .1, d + .1, .16), 'concrete', CONCRETE, yaw=yaw); k.box(o(0, 0, .16 + h / 2), (w, d, h), color, yaw=yaw); k.box(o(.03, 0, .19 + h), (w + .1, d + .16, .06), color, yaw=yaw)
    if not k.lod: [(k.box(o(d / 2 + .01, s * w / 4, .16 + h / 2), (w / 2 - .06, .03, h - .16), color, yaw=yaw, bevel=0), k.box(o(d / 2 + .04, s * .06, .2 + h * .5), (.03, .04, .22), 'black', yaw=yaw, bevel=0)) for s in (-1, 1)]

def hut(k, x, y, w, d, h, roof='red', wall='white', door=.3, glass=(-.32, .08), side=0, plant=True):
    """Site building: plinth, livery band, parapet roof with ribs and plant, framed windows, porch over the door.

    `door` and `glass` are positions along the south wall as fractions of its width; `side` 1 or -1 adds an end window."""
    k.tag = 'building'; z0 = .4; zt = z0 + h; ys = y - d / 2; k.box((x, y, .27), (w + .5, d + .5, .26), 'concrete', CONCRETE, grid=1.5); k.box((x, y, (z0 + zt) / 2), (w, d, h), wall, bevel=.04, grid=.9)
    for s in (-1, 1):  # livery band and corner trims
        k.box((x, y + s * (d / 2 + .015), z0 + .3), (w + .06, .05, .5), roof, bevel=0, grid=1.5); k.box((x + s * (w / 2 + .015), y, z0 + .3), (.05, d + .06, .5), roof, bevel=0, grid=1.5)
        if k.lod < 2: [k.box((x + s * (w / 2 + .01), y + t * (d / 2 + .01), (z0 + zt) / 2), (.16, .16, h), 'grey', bevel=0) for t in (-1, 1)]
    k.box((x, y, zt + .09), (w + .5, d + .5, .18), roof, grid=1.2)
    for s in (-1, 1): k.box((x, y + s * (d / 2 + .16), zt + .28), (w + .5, .18, .26), roof, grid=1.5); k.box((x + s * (w / 2 + .16), y, zt + .28), (.18, d + .16, .26), roof, grid=1.5)
    if not k.lod: [k.box((x - w / 2 + .1 + i * (w - .2) / max(1, round(w / .62)), y, zt + .21), (.06, d + .1, .07), roof, bevel=0) for i in range(round(w / .62) + 1)]
    q = V(x + w * door, ys, z0)  # door, frame, step, and porch
    k.box(q + V(0, -.02, 1.08), (1.12, .1, 2.2), 'grey'); k.box(q + V(0, -.06, 1.04), (.94, .08, 2.06), 'frame'); k.box(q + V(0, -.11, 1.5), (.42, .02, .6), 'black', bevel=0); k.box(q + V(.34, -.13, 1.), (.05, .06, .16), 'galv', GALV, bevel=0); k.box(q + V(0, -.75, -.14), (1.5, 1., .22), 'concrete', CONCRETE); k.box(q + V(0, -.55, 2.4), (1.7, 1.15, .09), roof); [k.beam(q + V(s * .75, -.03, 1.9), q + V(s * .75, -.95, 2.35), .06, 'dark', 'L') for s in (-1, 1)]; k.box(q + V(0, -.12, 2.27), (.5, .14, .12), 'lamp', LAMP, bevel=0); k.lamps.append(q + V(0, -.9, 2.1))
    def window(c, out, ww, hh):
        n = V(*out, 0); yaw = 0 if out[1] else 90; k.box(c, (ww + .16, .1, hh + .16), 'grey', yaw=yaw); k.box(c + n * .05, (ww, .03, hh), 'black', yaw=yaw, bevel=0); k.box(c + n * .06 + V(0, 0, hh * .37), (ww, .03, hh * .22), 'lamp', LAMP, yaw=yaw, bevel=0)  # blind, lit from inside at night
        if k.lod < 2: k.box(c + n * .07, (.05, .03, hh), 'grey', yaw=yaw, bevel=0); k.box(c + n * .1 - V(0, 0, hh / 2 + .1), (ww + .26, .2, .06), 'concrete', CONCRETE, yaw=yaw, bevel=0)
    for g in glass: window(V(x + w * g, ys, z0 + 1.6), (0, -1), min(1.5, w * .26), .95)
    if side: window(V(x + side * w / 2, y, z0 + 1.6), (side, 0), min(1.5, d * .4), .95)
    for s in (-1, 1): k.tube([(x + s * (w / 2 + .1), ys + .3, zt), (x + s * (w / 2 + .1), ys + .3, z0 + .1), (x + s * (w / 2 + .3), ys + .3, z0)], .05, 'grey', seg=7)
    if plant:  # rooftop plant
        for q, s in ((V(x - w * .24, y + d * .12, zt + .75), 1.), (V(x + w * .1, y + d * .2, zt + .62), .75)):
            k.box(q, (1.5 * s, 1.1 * s, .85 * s), 'galv', GALV, bevel=.04); k.lathe([(.42 * s, 0), (.42 * s, .1), (.36 * s, .1), (.36 * s, .02)], q + V(0, 0, .425 * s), (0, 0, 1), 'dark'); k.disc(q + V(0, 0, .435 * s), (0, 0, 1), .37 * s, 'black')
            if not k.lod: [k.box(q + V(0, 0, .52 * s), (.76 * s, .03, .02), 'galv', GALV, bevel=0, yaw=a) for a in (0, 45, 90, 135)]; [k.box(q + V(0, -.56 * s, (i - 2.5) * .11 * s), (1.2 * s, .03, .05), 'dark', bevel=0) for i in range(6)]
        k.tube([(x - w * .24 + .75, y + d * .12, zt + .5), (x + w * .1 - .5, y + d * .2, zt + .5)], .09, 'alu', CLAD, seg=8); q = V(x + w * .36, y + d * .28, zt + .1); k.cyl(q, q + V(0, 0, .8), .1, 'steel', GALV); k.lathe([(.2, 0), (.05, .16), (0, .16)], q + V(0, 0, .8), (0, 0, 1), 'steel', GALV)


# ---- the station ----------------------------------------------------------------
def pickup(k, x, y, yaw, color='white'):
    k.tag = 'pickup'; at = (x, y, .15); o = turned(at, yaw); left = o(0, 1, 0) - o(0, 0, 0)
    prism(k, [(-2.55, .42), (2.5, .42), (2.62, .6), (2.55, .92), (2.35, 1.05), (.95, 1.13), (-2.55, 1.13)], -.95, .95, color, at, yaw); prism(k, [(-.95, 1.1), (1.15, 1.1), (.45, 1.72), (-.8, 1.72)], -.84, .84, 'black', at, yaw, .1); prism(k, [(-.86, 1.7), (.5, 1.7), (.42, 1.8), (-.8, 1.8)], -.78, .78, color, at, yaw, .05)
    for s in (-1, 1):
        for a, b in (((1.12, 1.1), (.46, 1.74)), ((.1, 1.1), (.05, 1.74)), ((-.94, 1.1), (-.8, 1.74))): k.beam(o(a[0], s * .84, a[1]), o(b[0], s * .76, b[1]), .08, color)
        for q in (1.6, -1.55): wheel(k, o(q, s * .98, .38), left * s, .38, .26); prism(k, [(q - .5, .5), (q + .5, .5), (q + .36, .82), (q, .92), (q - .36, .82)], *sorted((s * .9, s * .965)), 'black', at, yaw, 0)
        k.box(o(2.56, s * .7, .78), (.12, .36, .2), 'lamp', LAMP, bevel=0, yaw=yaw); k.box(o(-2.55, s * .84, .85), (.06, .16, .34), 'red', bevel=0, yaw=yaw); k.box(o(.85, s * 1.02, 1.2), (.12, .2, .16), 'black', yaw=yaw)
    k.box(o(2.6, 0, .56), (.16, 1.9, .2), 'dark', yaw=yaw); k.box(o(-2.6, 0, .52), (.14, 1.8, .16), 'galv', GALV, yaw=yaw); k.box(o(2.58, 0, .8), (.06, .9, .18), 'black', yaw=yaw, bevel=0); k.box(o(-1.75, 0, 1.14), (1.45, 1.6, .02), 'black', yaw=yaw, bevel=0)
    for s in (-1, 1): k.box(o(-1.75, s * .87, 1.2), (1.6, .1, .14), color, yaw=yaw)
    k.box(o(-2.5, 0, 1.2), (.1, 1.84, .14), color, yaw=yaw); k.box(o(-1.15, 0, 1.33), (.42, 1.5, .4), 'galv', GALV, yaw=yaw); k.box(o(-.15, 0, 1.85), (.2, .8, .1), 'orange', yaw=yaw)

def receiver(k):
    k.tag = 'receiver'; y, z = -2.6, 2.1; X = lambda x, dy=0, dz=0: V(x, y + dy, z + dz); d = V(1, 0, 0)
    for s in (-1, 1): k.box((-9.7, y + s * 1.15, .32), (2.6, .3, .36), 'concrete', CONCRETE); k.box((-9.7 + s * 1.15, y, .32), (.3, 2., .36), 'concrete', CONCRETE)
    grating(k, -10.7, y - 1, -8.7, y + 1, .3); k.pipe([(-9.7, y, .1), (-9.7, y, z), (-3.4, y, z)], .5, 'green', PAINT, bend=1.25, step=1.2); k.lathe([(.5, 0), (.66, 0), (.66, .16), (.5, .16)], (-9.7, y, .34), (0, 0, 1), 'dark')
    # emergency shutdown ball valve with its gas-hydraulic actuator
    k.lathe([(.5, -.8), (.86, -.8), (.86, -.62), (.6, -.56), (.86, -.3), (.9, 0), (.86, .3), (.6, .56), (.86, .62), (.86, .8), (.5, .8)], X(-7.3), d, 'grey'); k.bolts(X(-6.68), d, .73, 14, .05, .1); k.cyl(X(-7.3, 0, .7), X(-7.3, 0, 1.35), .26, 'grey'); k.box(X(-7.3, 0, 1.55), (.6, .6, .5), 'red', bevel=.05)
    k.lathe([(0, -1.5), (.3, -1.45), (.34, -1.35), (.34, -.35), (.2, -.3), (.2, .3), (.28, .35), (.28, 1.2), (.24, 1.3), (0, 1.32)], X(-7.3, 0, 1.6), d, 'red'); [k.lathe([(.34, -.04), (.39, -.04), (.39, .04), (.34, .04)], X(-7.3 + q, 0, 1.6), d, 'dark') for q in (-1.3, -.4)]
    for s in (-1, 1): k.cyl(X(-7.3 + s * .3, .62, .9), X(-7.3 + s * .3, .62, 2.1), .17, 'alu'); k.tube([X(-7.3 + s * .3, .62, 2.1), X(-7.3 + s * .3, .62, 2.3), X(-7.3 + s * .3, .1, 2.3), X(-7.3 + s * .3, .1, 1.8)], .025, 'galv', GALV, seg=5)
    k.box(X(-7.3, .62, .95), (1.2, .4, .06), 'dark', bevel=0)
    # barred tee, gate valve, then the oversize barrel with its quick-opening door
    k.lathe([(.5, 0), (.64, .06), (.64, 1.5), (.5, 1.56)], X(-6.2), d, 'green'); k.pipe([X(-5.4, .3), (-5.4, -.2, z), (-5.4, -.2, 1.3), (-5.4, 5., 1.3)], .4, 'steel', GALV, bend=.6, step=1.); k.lathe([(.62, 0), (.52, .3), (.4, .3)], X(-5.4, .5), (0, 1, 0), 'green'); k.flange(X(-5.4, 1.2), (0, 1, 0), .4); k.valve(X(-3.6), d, .46)
    k.flange(X(-4.75), d, .5, 'green', PAINT); k.lathe([(.5, 0), (.5, .35), (.8, 1.15)] + [(.8, 1.15 + i * .85) for i in range(1, 6)], X(-2.75), d, 'green'); k.flange(X(2.68), d, .84, 'green', PAINT, blind=True); k.lathe([(.74, 0), (.68, .14), (.4, .28), (0, .32)], X(2.86), d, 'green'); k.torus(X(2.7), d, 1.33, .07, 'red', side=6)
    for a in (35, 145, 215, 325): p = X(2.7) + V(0, math.cos(math.radians(a)), math.sin(math.radians(a))) * 1.35; k.box(p, (.42, .2, .2), 'red', bevel=.03)
    k.tube([X(2.55, 1.35, -.6), X(2.55, 1.35, .6), X(3.05, .5, .6), X(3.12, .3, 0)], .07, 'dark', seg=8); k.torus(X(3.3, -.2, 0), d, .3, .035, 'red', seg=16); k.cyl(X(3.1, -.2, 0), X(3.32, -.2, 0), .05, 'galv', GALV); [k.cyl(X(3.3, -.2, 0) - e, X(3.3, -.2, 0) + e, .02, 'red', seg=4) for e in (V(0, .3, 0), V(0, 0, .3))]
    for x, r in ((-8.35, .5), (-4.75 + .55, .5), (-1.3, .8), (1.9, .8)):
        k.box((x, y, (z - r * .6) / 2 + .08), (.5, r * 1.9 + .3, z - r * .6 - .14), 'concrete', CONCRETE, bevel=.05, grid=1.); k.lathe([(r + .01, -.14), (r + .06, -.14), (r + .06, .14), (r + .01, .14)], X(x), d, 'dark')
    # kicker line back to the tee, vent, drain to the sump, gauges, and pig signal flag
    k.pipe([X(1.3, .7), (1.3, -1.25, z), (-5.1, -1.25, z)], .2, 'green', PAINT, bend=.45, flanges=(.12, .9)); k.valve((-1.9, -1.25, z), d, .2); [k.beam((q, -1.25, .15), (q, -1.25, z - .2), .16, 'dark') for q in (-3.6, -.2)]
    k.pipe([X(.2, 0, .7), X(.2, 0, 1.6), X(.2, -.55, 1.6), X(.2, -.55, 1.3)], .07, 'steel', GALV); k.valve(X(.2, 0, 1.2), (0, 0, 1), .08, up=(0, -1, 0)); k.pipe([X(1., 0, -.7), X(1., 0, -1.3), (1., -4.7, .8), (1., -4.7, .5)], .12, 'steel', GALV, bend=.25); k.valve((1., -4., .8), (0, 1, 0), .11); gauge(k, X(-.7, 0, .78)); gauge(k, X(2.2, 0, .78)); k.cyl(X(-1.5, 0, .75), X(-1.5, 0, 1.3), .1, 'orange'); k.box(X(-1.5, 0, 1.42), (.3, .06, .26), 'orange', bevel=0)
    k.box((1., -4.9, .3), (1.5, 1.3, .32), 'concrete', CONCRETE); grating(k, .4, -5.4, 1.6, -4.4, .48); k.cyl((.55, -4.9, .45), (.55, -4.9, 1.35), .16, 'blue'); k.cyl((.55, -4.9, 1.35), (.55, -4.9, 1.45), .2, 'blue')
    # loading tray with a pig on it, and the jib that lifts it
    k.lathe([(.7, 0), (.7, 1.9), (.65, 1.9), (.65, 0), (.7, 0)], X(3.6), d, 'galv', GALV, arc=(190, 350)); [k.beam((q, y + s * .5, .15), (q, y + s * .5, 1.62), .1, 'dark', 'L') for q in (3.8, 5.3) for s in (-1, 1)]; [k.beam((q, y - .5, .8), (q, y + .5, .8), .1, 'dark', 'L') for q in (3.8, 5.3)]
    k.cyl(X(3.95, 0, -.05), X(5.15, 0, -.05), .38, 'orange', step=.4); [k.lathe([(.36, 0), (.6, .05), (.62, .12), (.36, .12)], X(q, 0, -.05), d, 'black') for q in (4.0, 4.35, 4.75, 5.0)]
    p = V(4.6, -4.5, .15); k.box(p + V(0, 0, .12), (.8, .8, .24), 'concrete', CONCRETE); k.cyl(p, p + V(0, 0, 3.9), .14, 'rail'); k.beam(p + V(0, -.5, 3.75), p + V(0, 2.5, 3.75), .2, 'rail'); k.beam(p + V(0, 0, 2.9), p + V(0, 1.2, 3.65), .1, 'rail', 'L'); q = p + V(0, 1.9, 3.5); k.box(q, (.24, .34, .3), 'red'); k.tube([q, q - V(0, 0, 1.)], .02, 'black', seg=5); k.torus(q - V(0, 0, 1.08), (1, 0, 0), .07, .02, 'dark', seg=8)
    core(k, .68, 4.6, tuple(X(.2)), '#7a4a26', '#b57a3f', True)

def meters(k):
    """Three runs on a skid: valve, basket strainer, flow meter, control valve, valve."""
    k.tag = 'meters'; x0, x1, ya, yb, z = -4.9, 4.55, .15, 5.25, 1.3
    for yy in (ya, yb): k.beam((x0, yy, .27), (x1, yy, .27), .24, 'dark')
    for xx in np.linspace(x0, x1, 5): k.beam((xx, ya, .27), (xx, yb, .27), .24, 'dark')
    grating(k, x0, ya, x1, yb, .41); k.lathe([(.4, 0), (.38, .12), (.24, .2), (0, .22)], (-5.4, 5., z), (0, 1, 0), 'steel', GALV)
    for i, y in enumerate((1., 2.7, 4.4)):
        P = lambda x, h=0: V(x, y, z + h); d = V(1, 0, 0); k.pipe([P(-5.1), P(5.)], .24, 'steel', GALV, flanges=(.375, .56), step=1.); k.valve(P(-4.3), d, .24); k.valve(P(4.15), d, .24)
        k.cyl(P(-3.05, -.62), P(-3.05, .7), .4, 'green', step=.5); k.flange(P(-3.05, .74), (0, 0, 1), .4, 'green', PAINT, blind=True); k.tube([P(-3.05, .85), P(-3.05, 1.15), V(-3.05, y - .35, z + 1.15), V(-3.05, y - .35, z + .8)], .03, 'dark', seg=5); k.pipe([P(-3.05, -.6), P(-3.05, -.75)], .06, 'steel', GALV)
        k.lathe([(.24, -.75), (.46, -.75), (.46, -.6), (.36, -.55), (.42, -.3), (.42, .3), (.36, .55), (.46, .6), (.46, .75), (.24, .75)], P(-.35), d, 'blue'); k.cyl(P(-.35, .38), P(-.35, .72), .1, 'galv', GALV); k.box(P(-.35, .95), (.5, .42, .5), 'white', bevel=.05); k.box(P(-.35, .98) - V(0, .22, 0), (.34, .02, .22), 'black', bevel=0); gauge(k, P(-1.75, .24)); gauge(k, P(.55, .24))
        k.control_valve(P(2.75), d, .24); [k.box((q, y, .72), (.2, .56, .62), 'dark', bevel=.02) for q in (-3.7, -1.5, .9, 3.5)]
    crossover(k, 1.55, .15, 5.25, 2.05, run=.95)
    k.tube([(-.35, 1., 2.52), (-.35, 1., 2.7), (-.35, 5.75, 2.7), (-.35, 5.75, 2.45)], .035, 'black', seg=6); tray(k, (4.6, 5.8, 2.4), (-4.4, 5.8, 2.4), (.03, .36, .7)); tray(k, (-4.65, 5.55, 2.4), (-4.65, 6.6, 2.4))
    k.lathe([(.4, 0), (.38, .12), (.24, .2), (0, .22)], (5., 4.9, z), (0, 1, 0), 'steel', GALV); k.pipe([(5., 4.95, z), (5., -.35, z), (5., -.35, 2.56), (6.4, -.35, 2.56), (6.4, -6.9, 2.56), (-9.9, -6.9, 2.56)], .34, 'steel', GALV, bend=.6, flanges=(.235, .36), caps=True, step=1.5)
    k.valve((6.4, -3.6, 2.56), (0, 1, 0), .34); [k.beam((6.4, q, .15), (6.4, q, 2.2), .2, 'dark') for q in (-1., -6.)]

def prover(k):
    """Folded pipe of known volume, for checking the meters."""
    k.tag = 'prover'; a, b, yn, ys, zl, zu = .5, 10.6, -9.55, -10.75, .95, 2.05; q = V(6.4, -8.75, zl); r = .33
    k.pipe([q - V(.5, 0, 0), (4.5, q[1], zl), (4.5, yn, zl), (a, yn, zl), (a, ys, zl), (b, ys, zl), (b, ys, zu), (a, ys, zu), (a, yn, zu), (b, yn, zu), (b, yn, zl), (8.3, yn, zl), (8.3, q[1], zl), q + V(.5, 0, 0)], r, 'rail', PAINT, bend=.55, step=1.4, flanges=(.075, .22, .36, .48, .61, .74, .93))
    k.lathe([(.33, -.75), (.52, -.75), (.52, -.62), (.4, -.58), (.62, -.3), (.62, .3), (.4, .58), (.52, .62), (.52, .75), (.33, .75)], q, (1, 0, 0), 'grey'); k.cyl(q, q + V(0, 0, 1.), .4, 'grey'); k.cyl(q + V(0, 0, 1.), q + V(0, 0, 1.12), .52, 'grey'); k.box(q + V(0, 0, 1.4), (.55, .5, .5), 'blue', bevel=.05); k.torus(q + V(0, -.42, 1.4), (0, 1, 0), .24, .03, 'red', seg=14)
    for x, y0, s in ((7.3, -2.0, 1), (5.5, -5.3, -1)): k.pipe([(6.4 + s * .2, y0, 2.56), (x, y0, 2.56), (x, y0, zl), (x, -8.1, zl), (6.4 + s * .28, -8.1, zl), (6.4 + s * .28, -8.5, zl)], .24, 'rail', PAINT, bend=.4, flanges=(.5,), step=2.); k.valve((x, y0 + (-1.6 if s > 0 else -1.0), zl), (0, 1, 0), .24)
    for x in (2., 5.2, 8.9):
        for yy in (yn + .55, ys - .45): k.beam((x, yy, .15), (x, yy, zu - r - .02), .14, 'frame')
        for zz in (zl, zu): k.beam((x, ys - .5, zz - r - .07), (x, yn + .6, zz - r - .07), .14, 'frame')
        if k.lod < 2: [k.lathe([(r + .01, -.05), (r + .045, -.05), (r + .045, .05), (r + .01, .05)], (x, yy, zu), (1, 0, 0), 'dark') for yy in (yn, ys)]
    for x, y, z in ((3.4, yn, zl), (9.6, yn, zu)): k.cyl((x, y, z + r - .03), (x, y, z + r + .2), .07, 'galv', GALV); k.box((x, y, z + r + .28), (.26, .2, .2), 'red')

def mast(k, x, y, h=17.):
    k.tag = 'mast'; m = V(x, y, 0); R = lambda z: .85 - .62 * z / h; k.box((x, y, .3), (2.4, 2.4, .34), 'concrete', CONCRETE); n = 11 if k.lod < 2 else 5; zs = np.linspace(.45, h, n + 1); cols = ('red', 'white')
    for j in range(3):
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            c = cols[(i * 11 // n // 2) % 2]; p, q = m + polar(R(a), 120 * j + 90, a), m + polar(R(b), 120 * j + 90, b); k.beam(p, q, .1, c, 'L' if not k.lod else 'H')
            if k.lod < 2: u, v = m + polar(R(a), 120 * j + 210, a), m + polar(R(b), 120 * j + 210, b); k.beam(p, v, .05, c, 'L'); k.beam(q, v, .05, c, 'L')
    if not k.lod: [k.cyl(m + V(-.11, .1, z), m + V(.11, .1, z), .013, 'galv', GALV, seg=4, caps=False) for z in np.arange(.8, h, .4)]; [k.tube([m + V(s * .12, .1, .4), m + V(s * .12, .1, h)], .02, 'galv', GALV, seg=4) for s in (-1, 1)]
    k.lathe([(0, 0), (.24, 0), (.24, .06), (0, .06)], m + V(0, 0, h), (0, 0, 1), 'dark'); k.cyl(m + V(0, 0, h), m + V(0, 0, h + 2.4), .035, 'galv', GALV, seg=6); k.cyl(m + V(.15, 0, h), m + V(.15, 0, h + .35), .09, 'lamp', LAMP)
    for z, a, r in ((13.6, -75, .7), (11.2, -140, .5)):  # dishes on brackets
        o = polar(1, a); c = m + V(0, 0, z) + o * (R(z) + .35); k.cyl(m + V(0, 0, z) + o * R(z) * .3, c, .05, 'galv', GALV); k.lathe([(0, 0), (r * .5, .06), (r * .85, .2), (r, .34), (r, .38), (r * .84, .24), (r * .5, .1), (0, .04)], c, o, 'white'); k.cyl(c, c + o * .5, .025, 'dark', seg=6); k.cyl(c + o * .46, c + o * .56, .08, 'dark', seg=8)
    for a in (30, 150, 270): p = m + polar(R(15.6) + .3, a, 15.); k.box(p + V(0, 0, .6), (.12, .26, 1.3), 'white', yaw=a); k.cyl(m + polar(.1, a, 15.6), p + V(0, 0, .6), .03, 'galv', GALV, seg=5)
    lamps(k, [(x, y - .3, h + .4)])

def relief(k):
    """Surge relief: a spring valve off the inlet header into the white drum, and a pump to put the oil back."""
    k.tag = 'surge drum'; x, y, l, r, z = 3., 9., 8., 1.45, 2.75; k.drum((x, y, z), l, r, 'white', PAINT); k.lathe([(r + .005, -.5), (r + .008, -.5), (r + .008, .5), (r + .005, .5)], (x, y, z), (1, 0, 0), 'red')
    k.pipe([(-5.4, 4.9, 1.3), (-5.4, 6.1, 1.3), (-2.3, 6.1, 1.3), (-2.3, 9., 1.3), (-2.3, 9., z), (-.9, 9., z)], .24, 'steel', GALV, bend=.45, flanges=(.08, .43, .53, .95)); p = V(-2.3, 7.4, 1.3); k.lathe([(.24, -.42), (.42, -.42), (.42, -.3), (.34, -.25), (.4, 0), (.34, .25), (.42, .3), (.42, .42), (.24, .42)], p, (0, 1, 0), 'red'); k.lathe([(.3, .2), (.3, .5), (.22, .56), (.22, 1.3), (.12, 1.45), (.12, 1.7), (0, 1.72)], p, (0, 0, 1), 'red')
    zd = z + r + .3; k.deck(1.2, y - .8, 5.2, y + .8, zd, rails='nsw'); k.rail([(5.2, y - .15, zd), (5.2, y + .8, zd)]); k.ladder((4.6, y - r - .25, .15), zd - .15, (0, -1, 0), cage=False)
    [k.box((q, y + s * .7, z + r + .05), (.12, .12, .5), 'dark', bevel=0) for q in (1.4, 3.2, 5.) for s in (-1, 1)]
    for q in (2., 3.2): k.cyl((q, y, z + r - .1), (q, y, zd + .5), .14, 'steel', GALV); k.flange((q, y, zd + .25), (0, 0, 1), .14); k.lathe([(.2, 0), (.2, .42), (.13, .58), (.13, 1.), (0, 1.05)], (q, y, zd + .5), (0, 0, 1), 'red'); k.pipe([(q, y, zd + .75), (q, y + .6, zd + .75), (q, y + .6, zd + 1.7)], .09, 'steel', GALV)
    k.manway((x + l / 2 - .05, y, z), (1, 0, 0), .42); k.cyl((.2, y - r - .3, z - .9), (.2, y - r - .3, z + .9), .09, 'steel', GALV); [k.tube([(.2, y - r - .3, z + s * .7), (.2, y - r * .72, z + s * .7)], .05, 'steel', GALV, seg=7) for s in (-1, 1)]; k.box((.36, y - r - .3, z), (.1, .1, 1.4), 'orange', bevel=0)
    core(k, r * .86, l * .9, (x, y, z), '#7a4a26', '#b57a3f', True); k.tag = 'pumps'; k.pump(5.4 - .6 * 1.9, 6.55, 0, .6, 'green', lift=1.5); zp = .15 + 2.5 * .6
    k.pipe([(5.75, y, z - r + .1), (5.75, y, .75), (5.75, 7.2, .75), (5.4, 7.2, .75), (5.4, 7.2, zp), (5.4, 6.55, zp), (5.4, 6.55, zp - .4)], .12, 'steel', GALV, bend=.25); xd = 5.4 - .6 * 1.04; k.pipe([(xd, 6.55, zp - .3), (xd, 6.55, zp), (xd, 5.5, zp), (5., 5.5, zp), (5., 5.5, 1.3), (5., 4.9, 1.3)], .1, 'steel', GALV, bend=.2)

def boosters(k):
    k.tag = 'pumps'; xs = (-9., -6.4, -3.8, -1.2); y = -8.8
    for i, x in enumerate(xs): k.pump(x, y, 90, 1., 'blue', lift=1.7); k.box((x + .95, y - 1.2, .95), (.34, .22, .5), 'grey'); k.beam((x + .95, y - 1.1, .15), (x + .95, y - 1.1, .75), .08, 'dark', 'L'); gauge(k, (x, y + .86, 2.75)) 
    yd = y + .86; k.pipe([(xs[0] - .9, yd, 2.56), (8.4, yd, 2.56), (8.4, 0, 2.56), (9.4, 0, 2.56)], .3, 'steel', GALV, bend=.6, caps=True, flanges=(.44, .75), step=1.5); k.valve((8.4, -4.6, 2.56), (0, 1, 0), .3)
    for x in (-7.7, -2.5, 2.4): k.beam((x, yd - .2, 2.1), (x, y + 2.1, 2.1), .2, 'frame'); [k.beam((x, q, .15), (x, q, 2.), .2, 'frame') for q in (yd - .1, y + 2.)]; [k.box((x, q, .22), (.5, .5, .2), 'concrete', CONCRETE) for q in (yd - .1, y + 2.)]
    k.beam((8.4, -2.4, .15), (8.4, -2.4, 2.24), .2, 'frame')
    paint(k, -5.1, -11.05, 11., .1); paint(k, -10.6, -9., .1, 4.2)

def transformer(k, x, y):
    k.tag = 'transformer'; k.box((x, y, .3), (2.6, 2.3, .3), 'concrete', CONCRETE); c = V(x, y, 1.35); k.box(c, (1.5, 1.05, 1.7), 'grey', bevel=.05)
    for s in (-1, 1): [k.box(c + V(-.6 + i * (.15 if not k.lod else .4), s * .72, -.05), (.05, .34, 1.3), 'grey', bevel=0) for i in range(9 if not k.lod else 4)]
    for i in (-.45, 0, .45): k.lathe([(.09, 0), (.14, .08), (.08, .13), (.13, .22), (.07, .27), (.12, .36), (.05, .42), (.03, .55), (0, .55)], c + V(i, .15, .85), (0, 0, 1), 'rust')
    k.lathe([(0, -.55), (.2, -.55), (.2, .55), (0, .55)], c + V(.1, -.3, 1.15), (1, 0, 0), 'grey'); k.tube([c + V(-.2, -.3, 1.), c + V(-.2, -.3, .8)], .05, 'grey', seg=6); k.box(c + V(0, -.93, -.1), (.36, .04, .36), 'rail', bevel=0)


def build(lod):
    k = smooth(site(lod, 3, 3)); hut(k, -7.4, 8.9, 6.8, 4.4, 3.1, 'red', side=-1); receiver(k); meters(k); relief(k); boosters(k); prover(k); port(k, 1, 1, [(9.4, 0, PORT_Z)], .3); mast(k, 9.4, 9.3)
    cabinet(k, 9.6, 6.9, 1.3, .6, 1.8); transformer(k, 9.7, 3.9); [bollard(k, x, y) for x, y in ((8.1, 2.6), (8.1, 5.2), (7.6, -8.))]
    # parking bay, windsock, and site furniture
    pickup(k, -8.6, 3.3, 180); [paint(k, -8.7, 3.3 + s * 1.45, 5.2, .1, 'white') for s in (-1, 1)]; k.tag = 'site'; p = V(-10.6, .4, .15); k.cyl(p, p + V(0, 0, 5.6), .07, 'white', r2=.04); k.torus(p + V(.32, 0, 5.4), (1, 0, 0), .3, .02, 'dark', side=4)
    for i in range(5): a, b = .32 - i * .045, .275 - i * .045; q = p + V(.32 + i * .42, 0, 5.4 - i * i * .03); k.cyl(q, p + V(.32 + (i + 1) * .42, 0, 5.4 - (i + 1) ** 2 * .03), a, 'orange' if i % 2 == 0 else 'white', r2=b, caps=False, seg=12)
    monitor(k, 10.7, -5.6, 215); monitor(k, -10.7, -5.4, -35); lamps(k, [(-3, 2, 4.5), (3, 2, 4.5), (0, -4.6, 4), (6.4, -9.6, 3.6), (3, 6.9, 4)]); poles(k, ((-10.8, -10.9), (10.8, 1.9), (-10.8, 5.8), (3.4, -11.05))); return k
