"""Catalytic reformer, 40 x 32 m.

Flow: naphtha enters west, meets recycle gas, and is warmed in the tall feed exchanger. It then passes heater,
reactor, heater, reactor, heater, reactor, because the reaction cools it each time. The effluent goes back through
the exchanger, the air coolers, and the separator: gas to the recycle compressor, liquid to the stabiliser.
Catalyst travels in the orange lines: from reactor to reactor, up to the regenerator, and back to the start.
"""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *

# ---- parts also used by the vacuum unit -----------------------------------
EVEN, ODD = (-205, -62), (-118, 28)      # platforms take turns, so each ladder rises past the open end of the next one


def sheets(k, since, su=.35, sv=.62):
    """Stretch the cladding pattern on parts added after `since`, so big vessels show wide sheets and not bricks."""
    for i in range(since, len(k.UV)): k.UV[i] = k.UV[i] * (su, sv)

def climb(k, x, y, decks, rad, foot=.15, gaps=(), even=EVEN, odd=ODD, manways=True):
    """Ladders and platforms up a round vessel. decks: (height, inner radius, outer radius, is it the full ring on top)."""
    lo = foot
    for i, (z, r0, r1, top) in enumerate(decks):
        R = max(max(rad(q) for q in np.linspace(lo, z, 9)) + .28, r1 - .72); off = math.degrees(.5 / R); a0, a1 = odd if i % 2 else even; t = a0 - off if i % 2 else a1 + off
        if top: a0, a1 = t + off, t - off + 360
        k.ring_deck((x, y, z), r0, r1, a0, a1, rails=False, brackets=not top); n = max(3, round((a1 - a0) / [14, 24, 45][k.lod])); run = []
        for a in np.linspace(a0, a1, n + 1):
            if top and any(g0 < (a - g0) % 360 + g0 < g1 for g0, g1 in gaps):
                if len(run) > 1: k.rail(run)
                run = []
            else: run.append(V(x, y, z) + polar(r1, a))
        if not top: run = run + [V(x, y, z) + polar(r0 + .1, a1)] if i % 2 else [V(x, y, z) + polar(r0 + .1, a0)] + run
        if len(run) > 1: k.rail(run)
        k.ladder(V(x, y, lo) + polar(R, t), z - lo, polar(1, t))
        if manways and not top: a = -12 if i % 2 else -88; r = rad(z + 1.1); k.manway(V(x, y, z + 1.1) + polar(r, a), polar(1, a), min(.45, r * .3))
        lo = z

def radius(z0, secs):
    """Shell radius at any height, for stacked (radius, height) sections joined by cones."""
    pts = [(0, secs[0][0])]; z = 0
    for i, (r, h) in enumerate(secs): z += abs(secs[i - 1][0] - r) * 1.6 if i else 0; pts += [(z, r), (z + h, r)]; z += h
    return (lambda q: float(np.interp(q - z0, [p[0] for p in pts], [p[1] for p in pts]))), z0 + z

def sleeve(k, p, d, r, color='steel'):
    """Collar where a line passes through a wall."""
    if k.lod < 2: k.lathe([(r, .07), (r + .16, .07), (r + .16, -.05)], p, d, color, GALV)

def outlet(k, p, d, r, l=.7):
    """Short flanged stub on a furnace wall. It starts at the wall, not inside it, so no dark shading creeps along it."""
    p = V(*p); k.lathe([(r + .16, 0), (r + .16, .1), (r, .1), (r, l)], p, d, 'alu', CLAD); k.flange(p + V(*d) * l, d, r); return p + V(*d) * l

def bridle(k, x, y, z, r, a=-100, h=2.):
    """Level gauge on a vessel wall."""
    if k.lod == 2: return
    o = polar(1, a); b = V(x, y, z) + o * (r + .38); k.cyl(b, b + V(0, 0, h), .1, 'steel', GALV); k.box(b + V(.17, 0, h / 2), (.1, .1, h * .8), 'dark', bevel=0); [k.tube([b + V(0, 0, q), V(x, y, z + q) + o * (r - .05)], .045, 'steel', GALV, seg=6) for q in (.15, h - .15)]

def post(k, x, y, z, w=1.2, size=.24, along='y'):
    """T support under a line."""
    k.beam((x, y, .15), (x, y, z), size, 'frame'); k.box((x, y, .3), (.6, .6, .32), 'concrete', CONCRETE); d = V(0, w / 2, 0) if along == 'y' else V(w / 2, 0, 0); k.beam(V(x, y, z) - d, V(x, y, z) + d, size, 'frame')

def gantry(k, xs, ya, yb, zs):
    """Bare steelwork of an east-west pipe rack."""
    for q in xs:
        for yy in (ya, yb): k.beam((q, yy, .15), (q, yy, zs[-1] + .12), .3, 'frame', up=(0, 1, 0)); k.box((q, yy, .3), (.65, .65, .32), 'concrete', CONCRETE)
        for z in zs: k.beam((q, ya, z), (q, yb, z), .28, 'frame')
    for yy in (ya, yb):
        for z in zs: k.beam((xs[0], yy, z - .3), (xs[-1], yy, z - .3), .22, 'frame')
    for yy in (ya, yb): k.beam((xs[0], yy, .4), (xs[1], yy, zs[0] - .4), .13, 'frame', 'L'); k.beam((xs[1], yy, .4), (xs[0], yy, zs[0] - .4), .13, 'frame', 'L')

def tray(k, x0, x1, y, z, w=.6):
    """Ladder tray with cables."""
    for s in (-1, 1): k.box(((x0 + x1) / 2, y + s * w / 2, z), (x1 - x0, .04, .16), 'galv', GALV, bevel=0)
    if not k.lod: [k.box((q, y, z - .05), (.05, w, .03), 'galv', GALV, bevel=0) for q in np.arange(x0 + .3, x1, .6)]
    n = 6 if not k.lod else 2; [k.tube([(x0, y + (i - (n - 1) / 2) * w * .8 / n, z), (x1, y + (i - (n - 1) / 2) * w * .8 / n, z)], .035 if not k.lod else .1, 'black', seg=5) for i in range(n)]

def station(k, x, y, top, l=3.4, r=.14, color='steel', cls=GALV):
    """Control valve with block valves and bypass, hung from two lines overhead."""
    k.tag = 'control stations'; a, b = x - l / 2, x + l / 2; k.pipe([(a, y, top), (a, y, 1.05), (b, y, 1.05), (b, y, top)], r, color, cls, bend=.3); k.control_valve((x, y, 1.05), (1, 0, 0), r); [k.valve((q, y, 1.05), (1, 0, 0), r * .93) for q in (x - l * .28, x + l * .28)]
    k.pipe([(a + .3, y, 1.05), (a + .3, y, 1.95), (b - .3, y, 1.95), (b - .3, y, 1.05)], r * .72, color, cls, bend=.22); k.valve((x, y, 1.95), (1, 0, 0), r * .7, up=(0, -1, 0)); [k.beam((q, y, .15), (q, y, .92), .1, 'dark', 'L') for q in (a + .55, b - .55)]

def bank(k, x, y, l, r, color, north, south):
    """Two stacked exchangers lying north-south. `north` and `south` are the points their lines run on to."""
    k.tag = 'exchangers'; z0 = r + 1.25; z1 = z0 + r * 2.9; [k.exchanger((x, y, z), l, r, -90, color, stack=z > z0) for z in (z0, z1)]
    for e, pts in ((l * .38, north), (-l * .37, south)): a = V(x, y + e, z1 + r * 1.4); k.pipe([a] + [V(*p) for p in pts], r * .3, bend=.4, flanges=(.03,))

def hose(k, x, y):
    """Utility station: steam, air and water drops with a hose reel."""
    if k.lod == 2: return
    k.tag = 'site'; k.beam((x, y, .15), (x, y, 1.9), .12, 'dark'); [k.tube([(x + q, y - .1, .15), (x + q, y - .1, 1.5)], .035, c, seg=5) for q, c in ((-.2, 'orange'), (0, 'blue'), (.2, 'green'))]; k.torus((x, y - .2, 1.2), (0, 1, 0), .3, .07, 'dark', seg=14); k.box((x, y - .06, 1.75), (.5, .06, .3), 'white', bevel=0)

def eyewash(k, x, y): k.tag = 'site'; k.tube([(x, y, .15), (x, y, 2.4), (x + .5, y, 2.4)], .05, 'green', seg=7); k.cyl((x + .5, y, 2.25), (x + .5, y, 2.4), .2, 'green', r2=.08); k.lathe([(0, 0), (.2, .1), (.22, .1)], (x + .2, y, 1.), (0, 0, 1), 'green')

def chimney(k, x, y, z0, z1, r, deck):
    """Steel stack with wind rings, painted bands, and a platform for the sampling ports."""
    n = [28, 16, 11][k.lod]; at = lambda z: r * (1 - .13 * (z - z0) / (z1 - z0)); k.cyl((x, y, z0), (x, y, z1), r, 'steel', HOT, r2=at(z1), step=1.3, seg=n, caps=False); rt = at(z1)
    k.lathe([(rt, -.05), (rt + .1, -.05), (rt + .1, .4), (rt * .86, .4), (rt * .86, -1.8)], (x, y, z1 - .3), (0, 0, 1), 'dark', HOT, seg=n); k.disc((x, y, z1 - 1.6), (0, 0, 1), rt * .9, 'black')
    for i, c in enumerate(('red', 'white', 'red')): a, b = z1 - 1.7 - i * 1.15, z1 - .55 - i * 1.15; k.lathe([(at(a), a), (at(a) + .035, a), (at(b) + .035, b), (at(b), b)], (x, y, 0), (0, 0, 1), c, seg=n)
    for z in np.arange(z0 + 1.6, z1 - 4.6, 3.2): k.lathe([(rt, -.09), (at(z) + .13, -.09), (at(z) + .13, .09), (rt, .09)], (x, y, z), (0, 0, 1), 'dark', HOT, seg=n)
    climb(k, x, y, [(deck, r + .03, r + 1.15, True)], lambda z: r, foot=z0, manways=False); k.stacks.append(V(x, y, z1 + .2)); k.lamps.append(V(x, y - r - .8, deck + 2))
    if not k.lod: [k.nozzle(V(x, y, deck + 1.2) + polar(r * .95, a), polar(1, a), .1, .35, blind=True, color='steel') for a in (-150, 0)]

def furnace(k, x, y, w, d, h, zs, conv=2.6, legs=2.4, doors=(.22, .62), foot=.15):
    """Cabin furnace on legs: ribbed casing, sloped arch, convection bank with its return bends, burners, stack to height zs."""
    z0, z1 = legs, legs + h; cw = w * .42; cz = z1 + (w - cw) * .32; ct = cz + conv; ny = max(3, round(d / 1.5)); nx = max(3, round(w / 1.6)); nl = max(2, round(d / 3.2)); rib = 'H' if k.lod == 0 else 'L'
    for s in (-1, 1): [k.box((x + s * (w / 2 - .3), y - d / 2 + .35 + i * (d - .7) / nl, legs / 2 + .1), (.5, .5, legs), 'concrete', CONCRETE) for i in range(nl + 1)]
    k.box((x, y, (z0 + z1) / 2), (w, d, h), 'casing', CASING, bevel=.05, grid=1.1)
    for s in (-1, 1):
        for i in range(ny + 1): yy = y - d / 2 + d * i / ny; k.beam((x + s * (w / 2 + .09), yy, z0), (x + s * (w / 2 + .09), yy, z1), .2, 'frame', rib, up=(0, 1, 0))
        for i in range(nx + 1): xx = x - w / 2 + w * i / nx; k.beam((xx, y + s * (d / 2 + .09), z0), (xx, y + s * (d / 2 + .09), z1), .2, 'frame', rib, up=(1, 0, 0))
        for z in np.linspace(z0, z1, 4): k.beam((x - w / 2 - .1, y + s * (d / 2 + .11), z), (x + w / 2 + .1, y + s * (d / 2 + .11), z), .18, 'frame', rib); k.beam((x + s * (w / 2 + .11), y - d / 2, z), (x + s * (w / 2 + .11), y + d / 2, z), .18, 'frame', rib)
        a, b = V(x + s * w / 2, 0, z1), V(x + s * cw / 2, 0, cz); n = unit(V(s * (cz - z1), 0, (w - cw) / 2)); m = [8, 4, 2][k.lod]; P, UV, F = [], [], []
        for i, yy in enumerate(np.linspace(y - d / 2, y + d / 2, m + 1)):
            for j in range(4): q = a + (b - a) * j / 3; P.append((q[0], yy, q[2])); UV.append((yy + 30, j))
            if i: o = (i - 1) * 4; F += [t for j in range(3) for t in ((o + j, o + j + 1, o + j + 5), (o + j, o + j + 5, o + j + 4))]
        k.add(P, [n] * len(P), UV, F, 'casing', CASING); Y = y + s * d / 2; k.add([(x - w / 2, Y, z1), (x + w / 2, Y, z1), (x + cw / 2, Y, cz), (x - cw / 2, Y, cz)], [(0, s, 0)] * 4, [(0, 0), (w, 0), (w * .7, 2), (w * .3, 2)], [(0, 1, 2), (0, 2, 3)], 'casing', CASING)
        for i in range(0, ny + 1): yy = y - d / 2 + d * i / ny; k.beam((a[0], yy, z1 + .08), (b[0], yy, cz + .08), .14, 'frame', 'L', up=(0, 1, 0))
        for i in range(ny): yy = y - d / 2 + .7 + (d - 1.4) * i / (ny - 1); k.beam((x + s * (cw / 2 + .07), yy, cz), (x + s * (cw / 2 + .07), yy, ct), .14, 'frame', 'L', up=(0, 1, 0))
        k.box((x, y + s * (d / 2 - .47), (cz + ct) / 2 + .05), (cw - .1, .1, conv - .3), 'dark', bevel=0)  # tube sheet
        for rr in range(max(2, int(conv / .72))): [k.torus((x + (c - (cn - 1) / 2) * .66, y + s * (d / 2 - .4), cz + .55 + rr * .68), (0, 1, 0), .23, .09, 'rust', HOT, seg=8, side=4) for cn in (max(2, int(cw / .68)),) for c in range(cn)]
    k.box((x, y, (cz + ct) / 2), (cw, d - 1, conv), 'casing', CASING, grid=.9); k.box((x, y, ct + .08), (cw + .3, d - .8, .18), 'frame')
    R = min(cw * .36, 1.1); k.lathe([(R * 1.7, 0), (R * 1.7, .2), (R, 1.5), (R, 1.8)], (x, y, ct + .15), (0, 0, 1), 'casing', CASING, seg=[36, 18, 11][k.lod]); chimney(k, x, y, ct + 1.9, zs, R, ct + 1.9 + (zs - ct - 1.9) * .46)
    za, ys = ct + 1.9, y - d / 2 - .55; k.deck(x - 1.9, ys, x + 1.9, y - R - .12, za, rails='swe'); k.ladder((x - 1.2, ys - .16, foot), za - foot, (0, -1, 0))  # the way up to the stack ladder, from the ground or from a deck at height foot
    for sx in (-1, 1): k.beam((x + sx * cw * .46, y - d / 2 + .75, ct + .1), (x + sx * cw * .46, y - d / 2 + .75, za - .1), .16, 'frame'); k.beam((x + sx * cw * .46, y - d / 2 + .75, ct + .5), (x + sx * cw * .46, ys + .1, za - .15), .12, 'frame', 'L')
    def door(p, n): n = V(*n); q = V(abs(n[1]), abs(n[0]), 0); k.box(p, np.abs(n) * .1 + q * .46 + V(0, 0, .58), 'dark', bevel=0); k.box(np.asarray(p) + n * .055, np.abs(n) * .02 + q * .22 + V(0, 0, .28), 'fire', FIRE, bevel=0)
    nb = max(2, round(d / 2.2))
    for s in (-1, 1):
        for i in range(nb):
            yy = y - d / 2 + d * (i + .5) / nb; q = V(x + s * w * .22, yy, z0); k.lathe([(.5, 0), (.5, -.65), (.36, -.8), (.36, -1.1), (0, -1.1)], q, (0, 0, 1), 'dark', seg=9); k.disc(q - V(0, 0, 1.11), (0, 0, -1), .26, 'fire', FIRE)
            if k.lod < 2: k.tube([q - V(0, 0, .95), V(x + s * w * .42, yy, z0 - .95), V(x + s * w * .42, yy, 1.1)], .05, 'orange', seg=6)
            for f in doors[:1 if k.lod == 2 else 2]: door(V(x + s * (w / 2 + .03), y - d / 2 + d * (i + .5) / ny * (ny // nb) + .01, z0 + h * f), (s, 0, 0))
        k.pipe([(x + s * w * .42, y - d / 2 + .3, 1.1), (x + s * w * .42, y + d / 2 + .9, 1.1)], .12, 'orange', PAINT)
    for i in range(nx): [door(V(x - w / 2 + w * (i + .5) / nx, y - d / 2 - .03, z0 + h * f), (0, -1, 0)) for f in doors]
    core(k, min(w, d) * .38, h * .9, (x, y, z0 + h / 2), '#ffd24a', '#ff5a1f'); return z1, cz, ct


# ---- the reformer -----------------------------------------------------------
HX, RX, RY = (-12.8, -4., 4.8), (-8.4, .4, 9.2), -3.2      # heaters and reactors stand in a zigzag, so every furnace front shows
ORANGE = dict(color='orange', cls=PAINT); ROW = (-6.78, -7.5, -8.08)   # lines on the pipe rack
CAT = .13


def heaters(k):
    k.tag = 'heaters'; y, d, z = 7.4, 8., 6.
    for i, x in enumerate(HX):
        furnace(k, x, y, 5.8, d, 7.6, 25.2 - i * 1.3)
        [k.beam((x + q, 2.25, .15), (x + q, 2.25, z - .3), .2, 'frame') for q in (-2.8, 2.8)]
    # one catwalk along all three fronts, with stairs in the gap between two reactors
    x0, x1 = HX[0] - 3., HX[2] + 3.; k.deck(x0, 2.1, x1, 3.2, z, rails=''); k.rail([V(x0, 3.2, z), V(x0, 2.1, z), V(-2.15, 2.1, z)]); k.rail([V(-1.1, 2.1, z), V(x1, 2.1, z), V(x1, 3.2, z)]); k.stairs((-7.1, 1.6, .15), (-1.6, 1.6, z), .85); k.deck(-1.65, 1.15, -1.1, 2.1, z, rails='se', beams=False)
    k.lamps += [V(x, 1.9, z + 2.2) for x in HX[::2]]; k.pipe([(x0 + .3, 12.3, 1.1), (x1 + .3, 12.3, 1.1)], .16, caps=True, **ORANGE); [k.box((q, 12.3, .5), (.3, .5, .75), 'concrete', CONCRETE) for q in np.linspace(x0 + 1, x1 - 1, 6)]
    # fuel gas knock-out drum feeding that header
    k.tag = 'fuel gas'; X = x1 + .3; Y = 14.; k.lathe([(0, -.35), (.4, -.28), (.6, 0), (.6, 2.4), (.4, 2.68), (0, 2.75)], (4.8, Y, 1.5), (0, 0, 1), 'steel'); [k.beam(V(4.8, Y, .15) + polar(.55, a), V(4.8, Y, 1.7) + polar(.55, a), .12, 'dark', 'L') for a in (45, 135, 225, 315)]; k.pipe([(4.8, Y, 4.1), (4.8, Y, 4.9), (6.4, Y, 4.9), (6.4, Y, 1.1), (6.4, 12.3, 1.1)], .13, bend=.3, **ORANGE); k.control_valve((6.4, 13.2, 1.1), (0, 1, 0), .13); bridle(k, 4.8, Y, 1.7, .6, -100, 1.5)


def reactors(k):
    k.tag = 'reactors'; z0, h, r = 4.1, 12.6, 1.75; zt = z0 + h + r * .5; top = zt - .3; zc = top + 2.5
    for i, x in enumerate(RX):
        n = len(k.UV); k.skirt(x, RY, r * .99, z0 - .75); m = len(k.UV); k.shell(x, RY, z0, [(r, h)]); sheets(k, m, .4, .7)
        if k.lod < 2: k.lathe([(a, -b) for a, b in k.head(r * .97)[::-1]], (x, RY, z0 + .02), (0, 0, 1), 'alu', CLAD)
        climb(k, x, RY, [(9.6, r + .05, r + 1.75, False), (top, r + .05, r + 1.75, True)], lambda z: r, gaps=((-14, 14),) * (i < 2) + ((166, 194),) * (i > 0))
        # heater outlet to the reactor's top, then reactor's bottom to the next heater
        hx = HX[i] + 2.9; outlet(k, (hx + .1, 4.6, 8.6), (1, 0, 0), .5, .35); k.pipe([(hx + .4, 4.6, 8.6), (x, 4.6, 8.6), (x, .95, 8.6), (x, .95, zt + 1.5), (x, RY, zt + 1.5), (x, RY, zt - .2)], .5, bend=1., flanges=(.98,)); [k.beam((x, .4, q), (x, RY + r, q), .16, 'dark') for q in (7.4, 13.4)]
        if i < 2: k.pipe([(x, RY + 1., 1.7), (x, 6.6, 1.7), (x, 6.6, 6.6), (x + 1.4, 6.6, 6.6)], .42, bend=.8, flanges=(.93,)); sleeve(k, (x, RY + r * 1.02, 1.7), (0, 1, 0), .42); [k.box((x, q, .7), (.7, .35, 1.1), 'concrete', CONCRETE) for q in (.2, 4.4)]
        # catalyst: inlet hopper on the head, lift pot at grade, line on to the next reactor, and a footbridge beside it
        k.lathe([(.18, 0), (.18, .3), (.42, .75), (.42, 1.5), (.13, 1.9)], (x - 1.1, RY, zt - .28), (0, 0, 1), **ORANGE)
        px, py = (x + 3.2, RY - 1.2) if i < 2 else (11.9, -.9); o = unit(V(px - x, py - RY, 0)); k.lathe([(0, 0), (.16, 0), (.16, .3), (.38, .75), (.38, 1.5), (CAT, 1.95)], (px, py, .5), (0, 0, 1), **ORANGE); [k.beam(V(px, py, .15) + polar(.34, a), V(px, py, 1.4) + polar(.34, a), .08, 'dark', 'L') for a in (0, 120, 240)]; k.pipe([V(x, RY, 3.3) + o * r, V(x, RY, 3.3) + o * (r + .35), V(px, py, 2.) - o * .3], CAT * .8, bend=.3, **ORANGE); k.valve(V(x, RY, 3.3) + o * (r + .35) + (V(px, py, 2.) - o * .3 - V(x, RY, 3.3) - o * (r + .35)) * .5, V(px, py, 2.) - o * .3 - V(x, RY, 3.3) - o * (r + .35), .1)
        for q in (6.8, 12.6): k.beam(V(x, RY, q) + o * r, V(px, py, q), .1, 'dark')
        if i < 2: X = RX[i + 1] - 1.1; k.pipe([(px, py, 2.2), (px, py, zc), (X, py, zc), (X, RY, zc), (X, RY, zt + 1.5)], CAT, bend=.7, flanges=(.1, .5), **ORANGE); k.deck(x + r + 1.28, RY - .5, RX[i + 1] - r - 1.28, RY + .5, top, rails='ns')
        # lifting davit, thermowells, gauges
        k.tube([(x + 1.3, RY - 1., top), (x + 1.3, RY - 1., top + 2.9), (x + 2.9, RY - 2.2, top + 2.9)], .09, 'rail', seg=8, caps=True); k.cyl((x + 2.8, RY - 2.12, top + 2.2), (x + 2.8, RY - 2.12, top + 2.9), .02, 'dark', seg=4)
        if k.lod < 2: [k.nozzle(V(x, RY, q) + polar(r, a), polar(1, a), .09, .4, blind=True, color='steel') for a, q in ((-140, 6.4), (-40, 11.6), (-140, 14.4))]; [k.tube([V(x, RY, 1.) + polar(r + .32, a), V(x, RY, top) + polar(r + .32, a)], .03, 'galv', GALV, seg=4) for a in (50, 56)]
        core(k, 1.5, h * .94, (x, RY, z0 + h / 2), '#ff8a3a', '#ffd9a0')
    # effluent of the last reactor runs back west on the rack to the top of the feed exchanger
    x = RX[2]; k.tag = 'transfer'; sleeve(k, (x, RY - r * 1.02, 1.7), (0, -1, 0), .42); k.pipe([(x, RY - 1, 1.7), (x, -5.6, 1.7), (x, -5.6, 5.4), (x, ROW[0], 5.4), (-14.05, ROW[0], 5.4), (-14.05, -4.3, 5.4), (-14.05, -4.3, 23.2), (-16.8, -2.8, 23.2), (-16.8, -2.8, 21.)], .42, bend=.9, flanges=(.03, .37, .99))


def feed_exchanger(k):
    """Tall, slim, upright: hot effluent down, cold feed up."""
    k.tag = 'feed exchanger'; x, y, r, z0, h = -16.8, -2.8, 1.1, 4., 16.6; k.skirt(x, y, r * .99, z0 - .75); m = len(k.UV); k.shell(x, y, z0, [(r, h)], 'green', PAINT); sheets(k, m); zt = z0 + h + r * .5
    for z in (z0 + .5, z0 + h - .5): k.flange((x, y, z), (0, 0, 1), r * .74, 'green', PAINT); k.lathe([(r, -.14), (r + .24, -.14), (r + .24, .14), (r, .14)], (x, y, z), (0, 0, 1), 'steel', GALV); k.bolts((x, y, z + .14), (0, 0, 1), r + .13, 22, .045, .1)
    climb(k, x, y, [(9.2, r + .05, r + 1.75, False), (15., r + .05, r + 1.75, False), (zt - .35, r + .05, r + 1.75, True)], lambda z: r, manways=False); reliefs(k, x, y, zt - .4, .75, (100, 200))
    k.pipe([(x, y + r - .1, 18.6), (x, .7, 18.6), (x, .7, 6.6), (x, 6.6, 6.6), (-15.8, 6.6, 6.6)], .42, bend=.9, flanges=(.02, .98)); [k.beam((x, y + r - .05, q), (x, .3, q), .14, 'dark') for q in (8., 13.)]
    k.pipe([(x, y - .9, 1.7), (x, -5.7, 1.7), (x, -5.7, 7.35), (x, -8.75, 7.35)], .4, bend=.8, flanges=(.12,)); sleeve(k, (x, y - r * 1.04, 1.7), (0, -1, 0), .4); sleeve(k, (x, y + r * 1.04, PORT_Z), (0, 1, 0), .32); bridle(k, x, y, 5.2, r, -150)
    port(k, -1, 1, [(x, 4, PORT_Z), (x, y + .9, PORT_Z)], .32); k.box((x, 1.6, 1.2), (.5, .3, 2.), 'concrete', CONCRETE); k.lamps.append(V(x, y - 2.5, 17.2)); core(k, .92, h * .94, (x, y, z0 + h / 2), '#ff8a3a', '#7fc8a0')


def regenerator(k):
    """Catalyst regenerator inside its own open tower, with stairs zigzagging up the front."""
    k.tag = 'regenerator'; x, y = 13.6, 8.; x0, x1, y0, y1 = 10.6, 16.6, 5.4, 10.6; lv = [4.6 + 4.4 * i for i in range(6)]; H = 28.6
    m = len(k.UV); k.shell(x, y, 6., [(1.6, 8), (1.05, 4.6), (1.7, 4.8)], 'white', CLAD); k.lathe([(.22, 0), (.22, .8), (1.6, 2.6)], (x, y, 3.4), (0, 0, 1), 'white', CLAD); sheets(k, m, .4, .7)
    for z, r in ((13.2, 1.6), (24.6, 1.7), (6.6, 1.6)): k.lathe([(r, -.12), (r + .2, -.12), (r + .2, .12), (r, .12)], (x, y, z), (0, 0, 1), 'orange'); [k.beam(V(x, y, z - .2) + polar(r, a), V(x, y, z - .2) + polar(3.0, a), .26, 'frame') for a in (0, 180)]
    for a in (x0, x1):
        for b in (y0, y1): k.beam((a, b, .15), (a, b, H), .36, 'frame', up=(0, 1, 0)); k.box((a, b, .35), (.9, .9, .42), 'concrete', CONCRETE)
    for i, z in enumerate(lv + [H]):
        for b in (y0, y1): k.beam((x0, b, z - .2), (x1, b, z - .2), .28, 'frame')
        for a in (x0, x1): k.beam((a, y0, z - .2), (a, y1, z - .2), .28, 'frame')
        lo = lv[i - 1] if i else .3
        for a in (x0, x1): k.beam((a, y0 if i % 2 else y1, lo), (a, y1 if i % 2 else y0, z - .3), .18, 'frame', 'L')
        k.beam((x0 if i % 2 else x1, y1, lo), (x1 if i % 2 else x0, y1, z - .3), .18, 'frame', 'L')
        if i == len(lv): break
        east = i % 2 == 0; k.deck(x0, y0 - .02, x1, y0 + .84, z, rails='we'); a, b = (x1 - 1, x1) if east else (x0, x0 + 1); k.deck(a, y0 - 1., b, y0, z, rails='s' + ('e' if east else 'w'), beams=False); k.beam((a, y0 - .95, z - .15), (b, y0 - .95, z - .15), .16, 'dark'); [k.beam((q, y0, z - .9), (q, y0 - .95, z - .15), .1, 'dark', 'L') for q in (a + .08, b - .08)]
        if i < 5: k.rail([V(x0 + 1.05, y0, z), V(x1 - 1.05, y0, z)])
        else: k.rail([V(x1, y0, z), V(x0 + 1, y0, z)])
        p, q = (V(x0 + 1, y0 - .5, lo if i else .15), V(x1 - 1, y0 - .5, z)); k.stairs(*((p, q) if east else (V(x1 - 1, y0 - .5, lo), V(x0 + 1, y0 - .5, z))), .8)
        if i in (1, 3, 5): k.manway((x, y - (1.6 if i == 1 else 1.05 if i == 3 else 1.7) + .02, z + 1.1 if i < 5 else z - 2.4), (0, -1, 0), .38); k.lamps.append(V(x, y0 - .3, z + 2.2))
    zt = 26.2; k.lathe([(.3, -.2), (.3, .4), (.85, 1.2), (.85, 3.), (.55, 3.5), (.2, 3.7), (.2, 4.1)], (x, y, zt), (0, 0, 1), **ORANGE); [k.beam(V(x, y, H - .1) + polar(.85, a), V(x, y, H - .1) + V(3. * np.sign(math.cos(math.radians(a))), 0, 0), .2, 'frame') for a in (0, 180)]
    # spent catalyst up from the third reactor; fresh catalyst back to the first, under the furnace catwalk
    k.pipe([(11.9, -.9, 2.2), (11.9, -.9, 19.4), (11.9, 3.7, 19.4), (9.9, 3.7, 19.4), (9.9, 8, 19.4), (9.9, 8, 31.2), (x, 8, 31.2), (x, 8, 30.1)], CAT, bend=.7, flanges=(.2, .6), **ORANGE); [k.beam((x0, 8, z), (9.9, 8, z), .12, 'dark') for z in (22, 26.4)]; k.lathe([(.16, 0), (.4, .5), (.4, 1.3), (.22, 1.8)], (x, y, 1.5), (0, 0, 1), **ORANGE); k.cyl((x, y, .15), (x, y, 1.55), .3, 'concrete', CONCRETE)
    X = RX[0] - 3.5; zc = 17.275 + 2.5; k.pipe([(x - .35, y, 2.4), (9.5, y, 2.4), (9.5, y, 4.4), (9.5, 2.65, 4.4), (X, 2.65, 4.4), (X, -2., 4.4), (X, -2., zc), (RX[0] - 1.1, -2., zc), (RX[0] - 1.1, RY, zc), (RX[0] - 1.1, RY, 19.)], CAT, bend=.6, flanges=(.1, .7), **ORANGE); [k.beam((X, -2., q), V(RX[0], RY, q) + polar(1.75, 160), .1, 'dark') for q in (8, 13.)]
    # burn-off gas loop: hot blower at grade, up and back
    k.pipe([(x + 1.5, y + .5, 11.8), (15.9, y + .5, 11.8), (15.9, y + .5, 2.2), (15.9, 9.4, 1.5)], .3, bend=.6, flanges=(.1,)); k.pipe([(15.2, 9.6, 2.1), (15.2, 9.6, 8.), (x + 1.2, y + .8, 8.)], .26, bend=.6); k.cyl((15.9, 9.1, 1.35), (15.9, 9.9, 1.35), .62, 'blue'); k.box((15.2, 9.6, 1.75), (.6, .55, .8), 'blue'); k.box((15.2, 9.5, .5), (2.4, 1.3, .7), 'concrete', CONCRETE); k.cyl((14.0, 9.5, 1.3), (15.3, 9.5, 1.3), .36, 'green'); core(k, 1.35, 20, (x, y, 16), '#ffb24a', '#ff8a3a')


def stabiliser(k):
    k.tag = 'stabiliser'; x, y, r, z0, h = 17., -2.2, 1.1, 3.9, 21.; k.skirt(x, y, r * .99, z0 - .75); m = len(k.UV); k.shell(x, y, z0, [(r, h)]); sheets(k, m, .5, .8); zt = z0 + h + r * .5
    climb(k, x, y, [(9., r + .05, r + 1.8, False), (15., r + .05, r + 1.8, False), (20.6, r + .05, r + 1.8, False), (zt - .3, r + .05, r + 1.8, True)], lambda z: r); reliefs(k, x, y, zt - .35, .7, (0, 190)); bridle(k, x, y, 5., r, -110); k.lamps.append(V(x, y - 2.4, 17.2)); core(k, .92, h * .94, (x, y, z0 + h / 2), '#ff8a3a', '#e8f6ff')
    port(k, 1, 1, [(x, 4, PORT_Z), (x, .75, PORT_Z), (x, .75, zt + 1.5), (x, y, zt + 1.5), (x, y, zt - .2)], .24, **ORANGE); [k.box((x, .3, q), (.5, .7, .12), 'dark', bevel=0) for q in (7, 13, 18.5, 23.5)]
    # reboiler beside the base
    k.tag = 'reboiler'; kettle(k, 14.4, -.7, 4.4, .72, 90); k.pipe([(14.4, -1.4, 2.6), (14.4, -1.4, 5.2), (x - 1., -1.9, 5.2)], .26, bend=.5, flanges=(.05, .9)); k.pipe([(x - .9, -2.9, 1.1), (14.4, -2.9, 1.1), (14.4, -2.9, 1.9), (14.4, -2.6, 1.9)], .18, 'steel', GALV, bend=.25); sleeve(k, (x - 1.12, -2.9, 1.1), (-1, 0, 0), .18); k.pipe([(14.4, .95, 2.45), (14.4, .95, 3.4), (13.5, .95, 3.4), (13.5, -4.6, 3.4), (13.5, -4.6, 5.3)], .12, bend=.3, **ORANGE)
    # bottoms to the product pumps
    k.tag = 'pumps'; k.pipe([(x, y - .9, 2.35), (x, -6.2, 2.35), (18.3, -6.2, 2.35), (18.3, -10.3, 2.35), (16.3, -10.3, 2.35), (16.3, -12.25, 2.35), (15.9, -12.25, 2.35)], .24, bend=.4, flanges=(.1, .5)); sleeve(k, (x, y - r * 1.04, 2.35), (0, -1, 0), .24); pumps(k, (11.2, 13.2, 15.2), -13.9, s=.9); port(k, 1, 3, [(16.9, -12, PORT_Z), (16.9, -13.15, PORT_Z), (15.8, -13.15, 2.45)], .3)


def separator(k):
    """Gas and liquid part here: drum on steel legs, with a walkway along the front."""
    k.tag = 'separator'; x, y, z, l, r = 14.8, -8.5, 7., 6.8, 1.25; zf = z - r - .75; k.drum((x, y, z), l, r, z0=zf)
    for q in (x - 2.5, x + 2.5):
        for yy in (y - r, y + r): k.beam((q, yy, .15), (q, yy, zf - .1), .3, 'frame', up=(0, 1, 0)); k.box((q, yy, .3), (.65, .65, .32), 'concrete', CONCRETE)
        k.beam((q, y - r - 1.2, zf - .16), (q, y + r, zf - .16), .3, 'frame'); k.beam((q, y - r, zf - 1.3), (q, y - r - 1.15, zf - .3), .14, 'frame', 'L')
    for yy in (y - r, y + r): k.beam((x - l / 2, yy, zf - .16), (x + l / 2, yy, zf - .16), .28, 'frame')
    k.beam((x - 2.5, y + r, .4), (x + 2.5, y + r, zf - .4), .14, 'frame', 'L'); a, b = x - l / 2, x + l / 2; k.deck(a, y - r - 1.25, b, y - r + .1, zf, rails=''); k.rail([V(a, y - r - .3, zf), V(a, y - r + .1, zf)]); k.rail([V(a, y - r - 1.25, zf), V(b, y - r - 1.25, zf), V(b, y - r + .1, zf)]); k.ladder((a - .28, y - r - .75, .15), zf - .15, (-1, 0, 0)); k.manway((b - .05, y, z), (1, 0, 0), .42); reliefs(k, x + 1.9, y, z + r, .01, (0,)); bridle(k, x + 1.2, y, z - 1., r + .02, -90)
    core(k, r * .86, l * .9, (x, y, z), '#e8d06a', '#9fd6f0', True); k.lamps.append(V(x, y - 2.5, z + 1.6))
    k.pipe([(x - 1.9, y, z + r - .1), (x - 1.9, y, z + r + 1.), (10.6, y, z + r + 1.), (10.6, ROW[1], z + r + 1.), (10.6, ROW[1], 5.28), (9.9, ROW[1], 5.28)], .3, bend=.55, flanges=(.06,))   # cooled effluent in
    k.pipe([(x, y, z + r - .1), (x, y, z + r + 1.7), (7.6, y, z + r + 1.7), (7.6, -8.9, z + r + 1.7), (7.6, -8.9, 6.6), (4.73, -8.9, 6.6), (4.73, -8.9, 5.0)], .26, 'white', PAINT, bend=.55, flanges=(.05,)) # gas to the compressor
    k.cyl((x, y, z - r - .55), (x, y, z - r + .1), .34, 'alu', CLAD); k.pipe([(x, y, z - r - .5), (x, y, 1.4), (x, -5.2, 1.4), (x, -5.2, 12.6), (x + .5, -4.7, 12.6), V(17, -2.2, 12.6) + polar(1., -132)], .2, bend=.45, flanges=(.96,)); k.control_valve((x, -6.4, 1.4), (0, 1, 0), .18); [k.valve((x, q, 1.4), (0, 1, 0), .17) for q in (-7.5, -5.75)]


def rack_and_coolers(k):
    k.tag = 'pipe rack'; ya, yb = -8.5, -6.3; xs = np.linspace(-14.9, 10., 6); gantry(k, xs, ya, yb, (4.8, 6.6))
    k.pipe([(-9.2, -13.6, 6.45), (-9.2, -13.6, 7.3), (-9.2, ROW[1], 7.3), (-9.2, ROW[1], 5.28), (10., ROW[1], 5.28)], .3, bend=.55, flanges=(.7,)); k.pipe([(5.4, -8.9, 5.), (5.4, -8.9, 6.), (5.4, -8.08, 6.), (5.4, -8.08, 5.16), (-7.0, -8.08, 5.16)], .2, 'white', PAINT, bend=.35)
    # recycle gas west to join the feed, hydrogen east and north to its connection
    k.pipe([(-7.2, -8.08, 5.16), (-14.2, -8.08, 5.16), (-14.2, -8.08, 6.95), (-15.35, -8.08, 6.95), (-15.35, -.2, 6.95), (-15.35, -.2, PORT_Z), (-16.6, -.2, PORT_Z)], .2, 'white', PAINT, bend=.4); port(k, 1, 0, [(17.1, 12, PORT_Z), (17.1, 13.4, PORT_Z), (17.1, 13.4, 5.2), (8.8, 13.4, 5.2), (8.8, 1.9, 5.2), (12.9, 1.9, 5.2), (12.9, -5.9, 5.2), (10.7, -5.9, 5.2), (10.7, -8.08, 5.16), (5., -8.08, 5.16)], .25, 'white', PAINT)
    k.tag = 'pipe rack'; [post(k, a, b, 4.8, .9, along=c) for a, b, c in ((8.8, 11.6, 'x'), (12.9, 13.4, 'y'), (12.9, .6, 'x'), (12.9, -4.6, 'x'))]
    for y, r, c, s in ((-6.75, .17, 'orange', PAINT), (-7.2, .2, 'alu', CLAD)): k.pipe([(-14.4, y, 6.75 + r), (9.6, y, 6.75 + r)], r, c, s, flanges=(.33,), caps=True)
    k.pipe([(-15.6, -6.75, 6.92), (-14.4, -6.75, 6.92)], .17, bend=.3, **ORANGE); [k.shoe((q, y, 6.75 + r), r) for q in xs for y, r in ((-6.75, .17), (-7.2, .2))]; [k.shoe((q, y, z), r) for q in xs[1:] for y, z, r in ((ROW[0], 5.4, .42), (ROW[1], 5.28, .3), (ROW[2], 5.16, .2))]; tray(k, -14.6, 9.9, -7.95, 6.95)
    for x in (-12.4, -2.6): station(k, x, -7.2, 6.9)
    k.tag = 'coolers'; x, y, l, z = -14.3, -11.2, 5.2, 5.2; coolers(k, x, y, 2, 4.4, l, z, fans=1, walk=False, lines=False)
    for e, zz, r in ((l / 2 - .3, 7.35, .38), (-l / 2 + .2, 6.45, .3)):  # hot header north, cold header south
        k.pipe([(x - 4.4, y + e, zz), (-9.2 if e < 0 else x + 4.2, y + e, zz)], r, caps=True); [k.pipe([(x + s * 2.2 + q, y + e, zz), (x + s * 2.2 + q, y + e, z + .6)], .15) for s in (-1, 1) for q in ((-1.1, 1.1) if e > 0 else (-1.1,))]
    k.deck(x - 4.5, -15.1, x + 4.5, -13.85, z, rails=''); k.rail([V(x - 4.5, -13.85, z), V(x - 4.5, -15.1, z), V(x + 4.5, -15.1, z)]); k.ladder((x + 4.78, -14.5, .15), z - .15, (1, 0, 0)); [k.beam((q, -15., .15), (q, -15., z - .2), .2, 'frame') for q in (x - 4.4, x, x + 4.4)]; k.lamps.append(V(x, -14.8, z + 2.2))
    pumps(k, (-16.6, -12.2), -12.4, ('green',), .85)   # charge pumps in the shade of the coolers, fed from the naphtha line
    k.pipe([(-17.2, -10.84, 2.35), (-19.15, -10.84, 2.35), (-19.15, 2.2, 2.35), (-16.9, 2.2, 2.5)], .19, 'steel', GALV, bend=.45, flanges=(.5,)); k.pipe([(-11.5, -11.69, 2.45), (-9.75, -11.69, 2.45), (-9.75, -7.2, 2.45), (-9.75, -7.2, 6.8)], .17, bend=.4, flanges=(.4,))
    bank(k, -7., -11.9, 5.8, .68, 'casing', [(-7., -9.7, 6.4), (-7., -7.2, 6.4), (-7., -7.2, 6.8)], [(-7., -14.05, 6.), (-5.85, -14.05, 6.), (-5.85, -14.05, .9), (-5.85, -9.4, .9), (-5.85, -9.4, 5.4), (-5.85, ROW[1], 5.4)])
    bank(k, -4.1, -11.9, 5.8, .68, 'green', [(-4.1, -9.7, 6.4), (-4.1, -7.2, 6.4), (-4.1, -7.2, 6.8)], [(-4.1, -14.05, 6.), (-2.95, -14.05, 6.), (-2.95, -14.05, .9), (-2.95, -9.4, .9), (-2.95, -9.4, 5.4), (-2.95, ROW[1], 5.4)]); [k.valve((q, -14.05, 3.2), (0, 0, 1), .2, up=(0, -1, 0)) for q in (-5.85, -2.95)]


def machinery(k):
    compressor(k, 2.6, -12.1, 8.4, 5.2)
    # lube oil console and local panel beside the compressor
    k.tag = 'lube oil'; x, y = 8.6, -11.2; k.box((x, y, .4), (2.2, 2.6, .5), 'concrete', CONCRETE); k.box((x, y + .5, 1.15), (1.8, 1.2, 1.), 'casing'); k.cyl((x - .5, y - .7, .95), (x + .5, y - .7, .95), .24, 'blue'); [k.cyl((x + q, y + .5, 1.6), (x + q, y + .5, 2.5), .22, 'steel') for q in (-.45, .45)]; k.tube([(x - .9, y + .5, 1.3), (x - 1.5, y + .5, 1.3), (x - 1.5, y + .5, .4), (5.6, y + .5, .4), (5.6, -12.5, .4), (5.6, -12.5, 1.3)], .06, 'steel', GALV, seg=6); k.box((x, -14.2, 1.1), (1.7, .5, 1.9), 'grey', bevel=.04); k.box((x, -14.47, 1.35), (1.3, .04, 1.), 'black', bevel=0)
    building(k, -13.6, 14.1, 6.4, 2.5, 3., roof='green'); k.tag = 'site'
    [k.box((-8.4 + i * 1.9, 14.3, .85), (1.3, 1.5, 1.4), 'grey', bevel=.04) for i in range(2)]; [k.box((-8.4 + i * 1.9 + s * .78, 14.3, .85), (.2, 1.2, 1.), 'grey', bevel=0) for i in range(2) for s in (-1, 1)]; [k.cyl((-8.4 + i * 1.9 + q, 14.3, 1.55), (-8.4 + i * 1.9 + q, 14.3, 2.), .07, 'rust') for i in range(2) for q in (-.35, 0, .35)]   # transformers
    poles(k, ((-19.2, -14.9), (19.2, -15.2), (-19.2, 15.2), (19.2, 8.))); monitor(k, -19., 7.6, -60); monitor(k, 10., -14.8, 160); monitor(k, 19.2, -7.4, 200); monitor(k, 9.6, 14.9, 0); hose(k, -9.6, -6.0); hose(k, 6.2, -5.4); eyewash(k, 10.2, -9.6)


def build(lod):
    k = site(lod, 5, 4); heaters(k); reactors(k); feed_exchanger(k); regenerator(k); stabiliser(k); separator(k); rack_and_coolers(k); machinery(k); return k
