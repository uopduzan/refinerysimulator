"""Hydrotreater, 32 x 32 m: blue heavy-wall reactor with its stair tower, round furnace, and reciprocating hydrogen compressor.

Flow: oil enters west into the feed drum, is pumped through the exchangers with hydrogen, heated in the furnace,
and falls through the reactor. The effluent is cooled against the feed and in the air coolers, then split in the
high-pressure separator: gas goes back to the compressor, oil to the stripper. Sour gas and clean oil leave east.
"""
import math
from types import SimpleNamespace
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *
from .gasplant import line, overhead, post, sleepers, ring, column, drop, guides, finfans, vessel, standing, pumpset, steelrack, tray, condenser, station, stand, hose, shower, drain, bund, bright_steel

HOT_, COOL_ = '#ffb24a', '#e8f6ff'
FX, FY, FR = -10.2, -6., 3.1           # furnace
RX, RY, RR = .6, 3.6, 2.15             # reactor
FLIGHT = 3.1                           # rise of one stair flight
SHELL = '#4f7c9e'                      # heat-indicating paint on the reactor


def furnace(k):
    """Round furnace: ribs stand between the shading points of the casing, so the panels stay clean."""
    k.tag = 'heater'; z0, h = 2.3, 8.8; z1 = z0 + h; n = [48, 24, 12][k.lod]; at = lambda r, a, z: V(FX, FY, z) + polar(r, a); m = [12, 6, 3][k.lod]; cr = FR * .5; zc = h + FR * .5
    for i in range(12): k.box(at(FR * .9, 30 * i, 1.2), (.42, .42, 2.2), 'concrete', CONCRETE, yaw=30 * i)
    k.cyl((FX, FY, .1), (FX, FY, .24), FR * 1.12, 'concrete', CONCRETE, seg=n)
    k.lathe([(0, 0), (FR, 0)] + [(FR, h * (i + .5) / m) for i in range(m)] + [(FR, h), ((FR + cr) / 2, (h + zc) / 2), (cr, zc)] + [(cr, zc + 3. * i / 3) for i in range(1, 4)] + [(FR * .3, zc + 4.1)], (FX, FY, z0), (0, 0, 1), 'casing', CASING, seg=n)
    if k.lod < 2:
        for i in range(24): a = 15 * i + 3.75; k.beam(at(FR + .06, a, z0), at(FR + .06, a, z1), .15, 'frame', up=polar(1, a)); i % 2 or k.beam(at(FR, a, z1 + .05), at(cr, a, z0 + zc + .05), .12, 'frame', up=polar(1, a))
    for z in (z0 + .1, z0 + 2.9, z0 + 6., z1): k.lathe([(FR - .02, -.09), (FR + .18, -.09), (FR + .18, .09), (FR - .02, .09), (FR - .02, -.09)], (FX, FY, z), (0, 0, 1), 'frame', seg=n)
    for z in (z0 + zc + .1, z0 + zc + 1.5, z0 + zc + 2.95): k.lathe([(cr, -.07), (cr + .12, -.07), (cr + .12, .07), (cr, .07)], (FX, FY, z), (0, 0, 1), 'frame', seg=n)
    for i in range(8):  # burners, their gas legs, and two rows of glowing peep doors
        a = 45 * i + 7.5; p = at(FR * .6, a, z0); k.lathe([(.42, 0), (.42, -.6), (.32, -.72), (.32, -1.), (0, -1.)], p, (0, 0, 1), 'dark'); k.disc(p - V(0, 0, 1.01), (0, 0, -1), .25, 'fire', FIRE); k.tube([p - V(0, 0, .8), at(FR * 1.02, a, 1.5), at(FR * 1.02, a, 1.1)], .05, 'orange', seg=6)
        for z, o in ((z0 + 1.7, 3.75), (z0 + 7.3, 18.75)): e = at(FR + .02, a + o, z); k.box(e, (.12, .46, .6), 'dark', yaw=a + o); k.box(e + polar(.065, a + o), (.02, .22, .3), 'fire', FIRE, bevel=0, yaw=a + o)
    k.torus((FX, FY, 1.1), (0, 0, 1), FR * 1.02, .11, 'orange', side=7); k.box(at(FR + .03, -90, z0 + 1.35), (1., .16, 1.8), 'frame')
    zp = z0 + 4.2; ring(k, (FX, FY, zp), FR + .2, FR + 1.4, -200, -42, gate=-42); k.ladder(at(FR + .85, -34.5, .15), zp - .15, polar(1, -34.5)); ring(k, (FX, FY, z1 + .12), FR + .02, FR + 1.3, -112, 20, gate=-112); k.ladder(at(FR + .85, -119.5, zp), z1 + .12 - zp, polar(1, -119.5))
    zs = z0 + zc + 4.; ztop = 28.; r = FR * .3; rt = r * .87; sg = [36, 18, 11][k.lod]; k.cyl((FX, FY, zs), (FX, FY, ztop), r, 'steel', HOT, r2=rt, step=1.3, seg=sg, caps=False); k.lathe([(rt, -.05), (rt + .1, -.05), (rt + .1, .4), (rt * .86, .4), (rt * .86, -1.8)], (FX, FY, ztop - .3), (0, 0, 1), 'dark', HOT, seg=sg); k.disc((FX, FY, ztop - 1.6), (0, 0, 1), rt * .9, 'black')
    for z in np.arange(zs + 2.5, ztop - 4, 3.6): k.lathe([(rt, -.1), (r + .14, -.1), (r + .14, .1), (rt, .1)], (FX, FY, z), (0, 0, 1), 'dark', HOT, seg=sg)
    for i, c in enumerate(('red', 'white', 'red')): q = rt + (r - rt) * (1.8 + i) / (ztop - zs) + .02; k.lathe([(q - .06, -.5), (q, -.5), (q, .5), (q - .06, .5)], (FX, FY, ztop - 1.3 - i), (0, 0, 1), c, seg=sg)
    ring(k, (FX, FY, zs + .1), r + .03, r + 1.05, -80, 260, gate=260); k.ladder(at(FR * .5 + .55, -90, z0 + zc + .3), zs - z0 - zc - .2, (0, -1, 0), cage=False)
    k.stacks.append(V(FX, FY, ztop + .2)); k.lamps += [at(FR + 1.3, -100, zp + 2.2), at(FR + 1.2, -50, z1 + 2.3)]; core(k, FR * .8, h * .9, (FX, FY, z0 + h / 2), '#ffd24a', '#ff5a1f')


def reactor(k):
    k.tag = 'reactor'; x, y, r = RX, RY, RR; z0 = 4.6; zt = z0 + r * .5 + 18.; top = zt + r; n = [6, 4, 3][k.lod]; hemi = [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, math.pi / 2, n + 4)]; low = zt - 18.; m = [18, 9, 4][k.lod]
    k.lathe([(a, -b) for a, b in hemi[::-1]] + [(r, 18. * i / m) for i in range(1, m + 1)] + [(a, 18. + b) for a, b in hemi[1:]], (x, y, low), (0, 0, 1), SHELL)
    k.lathe([(r * 1.32, 0), (r * 1.32, .14), (r * 1.2, .14), (r + .1, low - 1.2), (r + .1, low - .5), (r, low - .3)], (x, y, .75), (0, 0, 1), 'concrete', CONCRETE); k.cyl((x, y, .15), (x, y, .75), r * 1.4, 'concrete', CONCRETE); k.bolts((x, y, .89), (0, 0, 1), r * 1.27, 24, .07, .24)
    for i in range(7): k.lathe([(r - .02, -.11), (r + .035, -.07), (r + .035, .07), (r - .02, .11)], (x, y, low + .3 + i * 2.9), (0, 0, 1), SHELL)   # weld overlays between forged rings
    for z in (low + 6.2, low + 12.1): k.lathe([(r, -.35), (r + .22, -.3), (r + .22, .3), (r, .35)], (x, y, z), (0, 0, 1), 'steel')   # quench zones
    k.lathe([(r, -.3), (r + .05, -.3), (r + .05, .3), (r, .3)], (x, y, zt - .7), (0, 0, 1), 'white'); wall = lambda z, a: V(x, y, z) + polar(r, a)
    # platforms meet every second landing of the stair tower on the east side
    zd = [.15 + FLIGHT * i for i in (2, 4, 6)]
    for z in zd:
        ring(k, (x, y, z), r + .24, r + 1.5, -200, -46, gate=-46); k.manway(wall(z + 1.1, -90), polar(1, -90), .5); k.nozzle(wall(z + 1.4, -130), polar(1, -130), .1, .4, color='steel')
        for a in (-160, -146, -66, -54): k.nozzle(wall(z + .9, a), polar(1, a), .06, .35, color='steel')
        for a in (-160, -66): k.tube([wall(z + .9, a) + polar(.35, a), wall(z + .9, a) + polar(.6, a), wall(z - 1.6, a) + polar(.6, a)], .03, 'galv', GALV, seg=5)
        k.lamps.append(V(x, y - r - 1.4, z + 2.2))
    zq = .15 + FLIGHT * 8; ring(k, (x, y, zq), 1.7, r + 1.5, -22, 314, gate=314); line(k, [(x, y, top - .3), (x, y, top + .9)], .62, 'steel'); k.flange((x, y, top + .3), (0, 0, 1), .62)
    for a in (150, 210): p = V(x, y, zq - .1) + polar(1.7, a); k.cyl(p, p + V(0, 0, 1.2), .14, 'steel', GALV); k.lathe([(.22, 0), (.22, .45), (.14, .6), (.14, 1.1), (0, 1.15)], p + V(0, 0, 1.2), (0, 0, 1), 'red')
    # hydrogen quench lines down the west side
    for z, a, d in ((low + 6.2, 140, .9), (low + 12.1, 149, 1.5)): o = polar(1, a); b = V(x, y, 0) + o * (r + d); line(k, [wall(z, a) + o * .15, b + V(0, 0, z), b + V(0, 0, 5.2), (b[0], -1.6, 5.2), (b[0], -1.6, 6.9)], .12, 'white', 'a'); k.valve(b + V(0, 0, z - 1.2), (0, 0, 1), .11, up=polar(1, a + 90))
    for a in (-140, -38): p = V(x, y, 0) + polar(r + .09, a); k.tube([p + V(0, 0, low + .5), p + V(0, 0, zt - 1)], .04, 'galv', GALV, seg=5)
    core(k, r * .8, 19., (x, y, low + 9), HOT_, COOL_); return SimpleNamespace(x=x, y=y, zt=top, z0=low, rad=lambda z: r, r=r, wall=wall), zq


def stairs(k, zq):
    """Stair tower beside the reactor with the catalyst hoist on top."""
    k.tag = 'stair tower'; x0, x1, y0, y1 = 4.55, 6.95, .9, 6.5; xs = (x0, x1); a, b = x0 + .6, x1 - .6; l0, l1 = y0 + 1.15, y1 - 1.15; H = zq + 5.4
    for x in xs:
        for y in (y0, y1): k.beam((x, y, .15), (x, y, H if y == y0 or x == x0 else zq + 1.2), .3, 'frame'); k.box((x, y, .32), (.8, .8, .36), 'concrete', CONCRETE)
    for i in range(1, 9):
        z = .15 + FLIGHT * i; south = i % 2 == 0; ya, yb = (y0, l0) if south else (l1, y1)
        k.deck(x0, ya, x1, yb, z, rails='se' if south else 'new', beams=k.lod < 2); f = (a, l0, z - FLIGHT) if not south else (b, l1, z - FLIGHT); t = (a, l1, z) if not south else (b, l0, z); k.stairs(f, t, .95)
        for x in xs: k.beam((x, y0, z - .16), (x, y1, z - .16), .2, 'frame')
        for y in (y0, y1): k.beam((x0, y, z - .16), (x1, y, z - .16), .2, 'frame')
        s = i % 2; k.beam((x1, (y0, y1)[s], z - FLIGHT + .1), (x1, (y1, y0)[s], z - .2), .12, 'frame', 'L')
        if south: k.deck(2.4, y0 + .1, x0, l0, z - .02, rails='n', beams=False); k.rail([(3.15, y0 + .1, z), (x0, y0 + .1, z)]); [k.beam((2.7 + q, y0 + .2 + q, z - .16), (x0, y0 + .2 + q, z - .16), .16, 'frame') for q in (0, .85)]
    k.rail([(x0, l0, zq), ((x0 + x1) / 2, l0, zq)])
    # hoist beam from the tower out over the reactor head
    for y in (y0, y1): k.beam((x0, y, H), (x1 if y == y0 else x0, y, H), .3, 'rail')
    k.beam((x0, y0, H), (x0, y1, H), .3, 'rail'); k.beam((x0 + .2, RY, H + .2), (-1.2, RY, H + .2), .36, 'rail'); k.beam((x0, RY, H - .2), (x0, RY, zq), .26, 'rail'); k.beam((x0, RY, zq + 2.6), (3.1, RY, H), .2, 'rail')
    k.box((2.2, RY, H - .25), (.7, .45, .45), 'red'); k.cyl((2.2, RY, H - 1.9), (2.2, RY, H - .4), .03, 'dark', seg=5); k.torus((2.2, RY, H - 2.02), (0, 1, 0), .13, .04, 'dark', seg=10); k.lamps.append(V(5.7, y0 - .3, zq + 2.4))


def recip(k, x, y):
    """Two-stage reciprocating compressor: big flat motor, crankcase, two cylinders each side with their pulsation bottles, under a travelling crane."""
    k.tag = 'compressor'; z = 2.35; k.box((x - .35, y, .55), (7.6, 2.7, .8), 'concrete', CONCRETE, bevel=.06, grid=1.4); k.box((x + 1.3, y, .5), (3.6, 7., .7), 'concrete', CONCRETE, bevel=.06, grid=1.4)
    m = x - 2.6; k.cyl((m - .75, y, z), (m + .75, y, z), 1.25, 'blue', step=.5); k.lathe([(.5, 0), (1.05, .12), (1.05, .3), (.5, .42)], (m + .75, y, z), (1, 0, 0), 'dark'); k.lathe([(0, 0), (.7, 0), (.8, -.12), (.8, -.3), (0, -.42)], (m - .75, y, z), (1, 0, 0), 'dark'); k.box((m, y, 1.15), (1.7, 1.9, .5), 'dark')
    for i in range(7 if k.lod < 2 else 0): k.lathe([(1.25, -.04), (1.31, -.04), (1.31, .04), (1.25, .04)], (m - .66 + i * .22, y, z), (1, 0, 0), 'blue')
    k.box((m, y - 1.35, z + .1), (.8, .5, .8), 'grey'); k.cyl((m + .75, y, z), (x - .5, y, z), .24, 'steel'); k.cyl((m + 1.3, y, z), (m + 1.62, y, z), 1.05, 'orange'); k.box((x + 1.3, y, 1.85), (3.5, 1.6, 1.5), 'green', bevel=.08); k.box((x + 1.3, y, 2.68), (3.2, 1.2, .2), 'green', bevel=.04); k.bolts((x + 1.3, y, 2.78), (0, 0, 1), .5, 8, .05, .1)
    for i in range(4 if k.lod < 2 else 0): k.cyl((x + .1 + i * .8, y - .9, 2.0), (x + .1 + i * .8, y - .78, 2.0), .27, 'grey')
    tops = {}
    for s in (-1, 1):
        for q in (0, 1):
            c = x + .45 + q * 1.7; R = (.62, .5)[q]; Y = lambda d: y + s * d; k.cyl((c, Y(.8), 1.95), (c, Y(1.75), 1.95), .34, 'steel'); k.lathe([(0, 0), (R + .12, 0), (R + .12, .14), (R, .16), (R, 1.3), (R + .12, 1.32), (R + .12, 1.5), (0, 1.5)], (c, Y(1.75), 1.95), (0, s, 0), 'green'); k.bolts((c, Y(3.25), 1.95), (0, s, 0), R * .92, 10, .05, .09)
            for zz in (1, -1): k.cyl((c, Y(2.5), 1.95 + zz * R * .8), (c, Y(2.5), 1.95 + zz * .85), .2, 'steel', GALV)
        k.drum((x + 1.3, y + s * 2.5, 3.12), 3.3, .36, 'white', PAINT, saddles=False); k.drum((x + 1.3, y + s * 2.5, .98), 3.2, .3, 'orange', PAINT, saddles=False); tops[s] = V(x + 1.3, y + s * 2.5, 3.46)
    # crane: four posts, two runways, one bridge
    X0, X1, Y0, Y1, h = x - 4., x + 3.6, y - 3.7, y + 3.7, 6.2
    for yy in (Y0, Y1):
        for xx in (X0, (X0 + X1) / 2, X1): k.beam((xx, yy, .15), (xx, yy, h), .26, 'rail'); k.box((xx, yy, .3), (.6, .6, .32), 'concrete', CONCRETE)
        k.beam((X0 - .2, yy, h + .1), (X1 + .2, yy, h + .1), .34, 'rail')
    for d in (-.35, .35): k.beam((x - 1.6 + d, Y0 - .2, h + .45), (x - 1.6 + d, Y1 + .2, h + .45), .26, 'rail')
    k.box((x - 1.6, y + .9, h + .72), (1., .8, .4), 'red'); k.cyl((x - 1.6, y + .9, h - 1.3), (x - 1.6, y + .9, h + .5), .03, 'dark', seg=5); k.torus((x - 1.6, y + .9, h - 1.42), (0, 1, 0), .13, .04, 'dark', seg=10); k.box((x - 3.4, y - 3., 1.), (1.3, .5, 1.6), 'grey'); k.box((x - 3.4, y - 3.27, 1.25), (1., .05, .7), 'black')
    k.lamps += [V(x, Y0, 5.4), V(x + 2, y, 5.4)]; return tops


def build(lod):
    k = bright_steel(site(lod, 4, 4)); k.accent = 'blue'; furnace(k); R, zq = reactor(k); stairs(k, zq)
    # feed: oil into the drum, pumps, exchangers
    k.tag = 'feed'; vessel(k, -9., 1.9, 2.5, 7.4, 1.15, 'steel', hot=HOT_, cool=COOL_, nozzles=(0., .2), relief=.36); port(k, -1, 1, [(-12.3, 4, PORT_Z), (-10.9, 4, PORT_Z), (-10.9, 4, 4.7), (-10.9, 1.9, 4.7), (-10.9, 1.9, 3.5)], .3); k.nozzle((-10.9, 1.9, 3.6), (0, 0, 1), .3, .3)
    ys, yd = pumpset(k, (-4.7, -2.7), -12.8, .88); k.tag = 'feed'; line(k, [(-6.8, 1.9, 1.5), (-6.8, 1.9, 1.), (-4.6, 1.9, 1.), (-4.6, ys, 1.), (-4.6, ys, 2.4)], .22, ends='a'); sleepers(k, [(-4.6, y) for y in (-.2, -4.6, -8.6)], .78)
    k.tag = 'exchangers'; x1, x2, yc, L, r = .6, 3.6, -9.2, 7., .75; lo, hi = 2.05, 2.05 + 2.9 * r; at = lambda f: yc + L / 2 - f * L
    for x, c in ((x1, 'green'), (x2, 'casing')):
        k.exchanger((x, yc, lo), L, r, -90, c); k.exchanger((x, yc, hi), L, r, -90, c, stack=True); [k.cyl((x, at(f), lo + r * .8), (x, at(f), hi - r * .8), r * .28, 'steel') for f in (.12, .68)]
    nt, nb = hi + 1.45 * r, lo - 1.45 * r; line(k, [(x1, at(.68), nb + .05), (x1, at(.68), .5), (x2, at(.68), .5), (x2, at(.68), nb + .05)], .2, bend=.3)
    line(k, [(x2, at(.87), nt), (x2, at(.87), nt + 1.), (x1, at(.87), nt + 1.), (x1, at(.87), nt)], .2, flanges=(.12, .88)); line(k, [(-2.6, yd, 2.5), (-1.3, yd, 2.5), (-1.3, -14., 2.5), (x2, -14., 2.5), (x2, -14., .55), (x2, at(.87), .55), (x2, at(.87), nb + .05)], .18, 'steel'); post(k, -.2, -14., 2.3, 'y')
    k.tag = 'transfer'; g = V(FX, FY, 0) + polar(FR + 1.75, -22); line(k, [(x1, at(.87), nb + .05), (x1, at(.87), .5), (-1.1, at(.87), .5), (-1.1, -9.3, .5), (g[0], -9.3, .5), (g[0], g[1], .5), (g[0], g[1], 14.6), (FX + 1.45, FY + .1, 14.6)], .24, ends='b', flanges=(.52, .75)); [k.box(V(FX, FY, z) + polar(FR + .95, -22), (1.7, .14, .14), 'frame', yaw=-22, bevel=0) for z in (4.9, 10.2)]
    o = polar(1, 42); p = V(FX, FY, 9.) + o * FR; b = V(RX, RY, 0) + polar(RR + 2.4, 196); line(k, [p, p + o * 1.6, (b[0], (p + o * 1.6)[1], 9.), (*b[:2], 9.), (*b[:2], R.zt + 2.4), (RX, RY, R.zt + 2.4), (RX, RY, R.zt + .9)], .42, bend=1., flanges=(.02, .4)); k.nozzle(p, o, .42, .5); guides(k, R, b, (11, 17, 22.5), .42)
    line(k, [(RX, RY - 1.9, 2.), (RX, -4.75, 2.), (RX, -4.75, nt + 1.), (x1, at(.12), nt + 1.), (x1, at(.12), nt)], .36, bend=.75, flanges=(.1,)); k.lathe([(.42, 0), (.62, 0), (.62, .12), (.42, .12)], (RX, RY - 2.72, 2.), (0, -1, 0), 'dark')
    # effluent coolers and high-pressure separator
    k.tag = 'coolers'; (i, o2), = finfans(k, -14.9, 4., 11.2, 7., 7.4, (3,), fans=2, rin=.36, rout=.28); k.tag = 'separator'; line(k, [(x2, at(.12), nt), (x2, at(.12), 7.5), (x2, -3.1, 7.5), (-5.6, -3.1, 7.5), (-5.6, .6, 7.5), (-5.6, .6, i[2]), (-5.6, i[1], i[2])], .32); [k.beam((q, -3.1, 6.7), (q, -3.1, 7.2), .2, 'frame') for q in (-3.6, 1.9)]
    sx, sy, sz = 9.4, 11.1, 6.1; raised_drum(k, sx, sy, sz, 7.2, 1.3, 'white', PAINT, '#c9d06a', '#e8f6ff'); [k.lathe([(1.3, -.4), (1.34, -.4), (1.34, .4), (1.3, .4)], (sx + q, sy, sz), (1, 0, 0), k.accent) for q in (-.6,)]; line(k, [o2, (7.3, o2[1], o2[2]), (7.3, sy, o2[2]), (7.3, sy, sz + 1.2)], .28, ends='b'); [post(k, x, o2[1], o2[2] - .28, 'y') for x in (.6, 4.2)]
    line(k, [(9.4, sy, sz + 1.2), (9.4, sy, 9.6), (14.7, sy, 9.6), (14.7, 7.6, 9.6), (14.7, 7.6, 7.4), (14.7, -7.9, 7.4), (12.1, -7.9, 7.4), (12.1, -7.9, 3.4)], .24, 'white', 'a'); [post(k, 14.7, y, 7.16) for y in (6.6, .6, -6.4)]
    # stripper, its condenser drum, and sour gas
    k.tag = 'stripper'; S = column(k, 11.1, 3., [(1.35, 5.5), (1.1, 12)], (8.6, 15.4), 3., 'white', PAINT, HOT_, COOL_, band=(19.6,)); ci, cv, cl = condenser(k, 11.75, 6.1, 4.2, .7, .48, 180, hot=HOT_, cool=COOL_); overhead(k, S, ci, .26, [tuple(ci)])
    port(k, 1, 0, [(cv[0], 12, PORT_Z), (cv[0], 12, 3.7), (cv[0], cv[1], 3.7), tuple(cv)], .2, 'rail', PAINT); line(k, [(8.0, sy, sz - 1.25), (8.0, sy, 1.05), (8.0, 3.4, 1.05), (8.0, 3.4, 12.2), (10.1, 3.4, 12.2)], .18, 'steel', 'ab'); guides(k, S, (8., 3.4, 0), (5.5, 10.5), .18); station(k, 8., 7.4, 1.05, (0, 1, 0), .16)
    # rack, bottoms pumps, clean oil
    rx = [-3.6, 1.9, 7.4, 12.6]; steelrack(k, rx, -2.5, 2.6, (5., 6.6)); k.tag = 'rack lines'; line(k, [(-4.1, -3.3, 5.38), (12.2, -3.3, 5.38)], .2, caps=True, flanges=(.4,)); line(k, [(-4.1, -2.75, 5.32), (13., -2.75, 5.32)], .15, 'green', caps=True); line(k, [(-4.1, -2.3, 5.29), (13., -2.3, 5.29)], .11, 'steel', caps=True); line(k, [(-4.1, -1.6, 6.9), (13., -1.6, 6.9)], .13, 'white', caps=True); tray(k, -3.9, 12.9, -2.15, 6.78)
    port(k, 1, 2, [(13.3, -4, PORT_Z), (13.3, -4, 5.45), (13.3, -1.75, 5.45), (8.5, -1.75, 5.45), (8.5, -1.75, 2.5), (9.2, -1.75, 2.5)], .24); [k.shoe((x, y, z), r) for x in rx for y, z, r in ((-3.3, 5.38, .2), (-2.75, 5.32, .15), (-1.6, 6.9, .13))]
    ps, pd = pumpset(k, (9.3, 11.1), -2.455, .82, colors=('green', 'blue')); line(k, [(11.1, 1.7, 2.15), (11.1, ps, 2.15), (11.1, ps, 2.5)], .22, bend=.3)
    # hydrogen: knockout drum, compressor, and discharge into the feed
    k.tag = 'hydrogen'; port(k, -1, 3, [(-12.9, -12, PORT_Z), (-12.9, -14.9, PORT_Z), (-12.9, -14.9, .75), (5.9, -14.9, .75), (5.9, -13.1, .75), (5.9, -13.1, 1.6)], .24, 'white', PAINT, valve=False); k.valve((-12.9, -13.3, PORT_Z), (0, 1, 0), .24); sleepers(k, [(x, -14.9) for x in (-10.6, -6.6, -1., 2.6)], .5)
    top = standing(k, 5.9, -12.6, .62, 3., k.accent, hot=HOT_, cool=COOL_); T = recip(k, 10.8, -10.4); line(k, [(5.9, -12.6, top - .1), (5.9, -12.6, 5.5), (12.1, -12.6, 5.5), (12.1, -12.9, 5.5), (12.1, -12.9, 3.4)], .2, 'white', 'ab'); line(k, [(13.5, -12.9, .98), (14.95, -12.9, .98), (14.95, -7.9, .98), (13.5, -7.9, .98)], .16, 'orange', 'ab'); line(k, [(10.7, -7.9, .98), (6.1, -7.9, .98), (6.1, -7.9, nt + 1.), (6.1, at(.87), nt + 1.), (x2, at(.87), nt + 1.)], .17, 'orange', 'a', flanges=(.6,)); k.valve((6.1, -7.9, 3.4), (0, 0, 1), .16, up=(-1, 0, 0))
    # grounds
    k.tag = 'wash water'; top = standing(k, 3.4, 11.4, .8, 2.6, 'white', hot=HOT_, cool=COOL_); line(k, [(3.4, 11.4, top - .1), (3.4, 11.4, 6.2), (3.4, 14.4, 6.2), (3.4, 14.4, 8.9)], .1, 'steel', 'a'); stand(k, 1.9, 10.6)
    k.tag = 'site'; drain(k, -14.8, -10.95, -7.2, -10.95); drain(k, 5.1, -14.4, 5.1, -5.4); hose(k, -5.7, -.6); hose(k, 14.2, -14.6); shower(k, -13.6, 6.); [stand(k, *p) for p in ((-6.2, -.9), (2.3, -4.9), (7.4, -6.), (13.5, 6.6), (-13.6, .4))]; building(k, -8.6, 12., 5.6, 3., 2.7)
    poles(k, ((-15., -14.2), (15., -14.9), (-15, 6.6))); monitor(k, -14.6, -9.2, 0); monitor(k, 7., -14.9, 40); return k
