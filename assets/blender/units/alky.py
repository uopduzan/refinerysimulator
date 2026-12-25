"""Alkylation unit, 32 x 32 m: three green contactors, the acid settler above them, yellow acid tanks, and the tall deisobutaniser.

Flow: butanes enter west and mix with acid in the contactors. The emulsion rises to the settler, acid falls back.
Boiling butane keeps the contactors cold; the refrigeration compressor and air coolers turn it back to liquid.
The deisobutaniser returns isobutane and sends alkylate out east; the small tower takes out the leftover butanes.
"""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *
from .gasplant import line, overhead, post, sleepers, column, drop, guides, finfans, vessel, standing, reboiler, pumpset, steelrack, tray, condenser, station, stand, hose, shower, drain, bund, bright_steel

HOT_, COOL_ = '#ff9ed2', '#8fd3f0'
CY = (-12.4, -8.6, -4.8)               # contactor rows
EMULSION, ACID, VAPOUR, TOP = -9., -4.4, -3.3, 5.5   # x of the three headers over the contactors, and their height


def ringflange(k, c, d, r0, r, n):
    """Large body flange that stays slim enough for the contactors to stand side by side."""
    c, d = V(*c), V(*d); [k.lathe([(r0, 0), (r, 0), (r, .12), (r0, .12)], c + d * s * .02, d * s, 'green', wear=.4) for s in (-1, 1)]; k.bolts(c + d * .14, d, (r0 + r) / 2 + .03, n, .05, .09)


def contactor(k, y):
    k.tag = 'contactors'; x, z = -6.4, 2.5; e = V(1, 0, 0); k.drum((x, y, z), 9.4, 1.2, 'green', PAINT); ringflange(k, (x + 3.7, y, z), e, 1.2, 1.4, 24); ringflange(k, (x - 3.6, y, z), -e, 1.2, 1.38, 24)
    [k.lathe([(1.2, -.22), (1.235, -.22), (1.235, .22), (1.2, .22)], (x + q, y, z), e, 'rail') for q in (-.8,)]
    # impeller drive: seal housing, guard, gearbox, finned motor
    k.lathe([(.75, 0), (.75, .35), (.45, .5), (.45, .75), (.3, .8)], (x + 4.45, y, z), e, 'steel'); k.bolts((x + 4.8, y, z), e, .66, 10, .04, .08); k.cyl((x + 5.2, y, z), (x + 5.65, y, z), .27, 'orange'); m = x + 5.65; k.cyl((m, y, z), (m + 1.5, y, z), .56, 'blue', step=.4); k.cyl((m + 1.5, y, z), (m + 1.72, y, z), .5, 'dark'); k.box((m + .7, y - .2, z + .62), (.6, .5, .35), 'blue')
    if k.lod < 2:
        for i in range(14 if not k.lod else 7): a = i * 360 / (14 if not k.lod else 7); q = V(m + .75, y, z) + V(0, math.cos(math.radians(a)), math.sin(math.radians(a))) * .6; k.box(q, (1.3, .04, .12), 'blue', bevel=0, axes=np.array([e, V(0, -math.sin(math.radians(a)), math.cos(math.radians(a))), V(0, math.cos(math.radians(a)), math.sin(math.radians(a)))]))
    k.box((m + .75, y, 1.75), (1.4, 1., .4), 'dark'); k.box((m + .6, y, .85), (2.2, 1.35, 1.4), 'concrete', CONCRETE, bevel=.05); core(k, 1., 8.4, (x, y, z), HOT_, COOL_, True)
    # legs up to the three headers, feed in at the west end, spare nozzle, drain
    for X, r, c in ((EMULSION, .24, 'white'), (ACID, .2, 'rail'), (VAPOUR, .2, 'alu')): line(k, [(X, y, 3.62), (X, y, TOP)], r, c, 'a'); k.nozzle((X, y, 3.6), (0, 0, 1), r, .18); k.valve((X, y, 4.72), (0, 0, 1), r * .9, up=(0, -1, 0))
    line(k, [(-13., y, PORT_Z), (-11.05, y, PORT_Z)], .18, 'white', 'b'); k.valve((-12.2, y, PORT_Z), (1, 0, 0), .17); k.nozzle((x + .3, y, 3.6), (0, 0, 1), .26, .35, blind=True); line(k, [(x + 1., y, 1.35), (x + 1., y, .55), (x + 1., y - 1.45, .55), (x + 1., y - 1.45, .15)], .07, 'steel'); stand(k, -1.75 - .3, y - 1.5)


def reaction(k):
    for y in CY: contactor(k, y)
    k.tag = 'headers'; line(k, [(EMULSION, -12.95, TOP), (EMULSION, 1.2, TOP), (EMULSION, 1.2, 7.2)], .32, 'white', flanges=(.62,)); line(k, [(ACID, -12.95, TOP), (ACID, 1.2, TOP), (ACID, 1.2, 7.2)], .27, 'rail', flanges=(.62,)); line(k, [(VAPOUR, -12.95, TOP), (VAPOUR, -4.3, TOP)], .28, caps=True); [k.disc((X, -12.95, TOP), (0, -1, 0), r, c) for X, r, c in ((EMULSION, .32, 'white'), (ACID, .27, 'rail'))]
    for y in (-10.5, -6.7):
        for x in (EMULSION - .55, VAPOUR + .6): k.beam((x, y, .15), (x, y, 5.1), .22, 'frame'); k.box((x, y, .28), (.5, .5, .28), 'concrete', CONCRETE)
        k.beam((EMULSION - .8, y, 5.02), (VAPOUR + .85, y, 5.02), .28, 'frame')
    # walkway along the valves, reached from the south
    k.deck(EMULSION + .45, -13.2, EMULSION + 1.45, -3.2, 4.3, rails='ew'); k.rail([(EMULSION + .45, -3.2, 4.3), (EMULSION + 1.45, -3.2, 4.3)]); k.ladder((EMULSION + .95, -13.35, .15), 4.15, (0, -1, 0)); [k.beam((EMULSION + q, y, .15), (EMULSION + q, y, 4.1), .16, 'frame') for q in (.5, 1.4) for y in (-10.5, -6.7)]; k.lamps.append(V(EMULSION + 1, -9, 6.6))
    k.tag = 'settler'; raised_drum(k, -6.6, 1.2, 8.8, 12.6, 1.7, 'white', PAINT, HOT_, COOL_); [k.lathe([(1.7, -.35), (1.74, -.35), (1.74, .35), (1.7, .35)], (-6.6 + q, 1.2, 8.8), (1, 0, 0), 'green') for q in (-4.6, 4.6)]; [k.nozzle((-6.6 + q, 1.2, 10.45), (0, 0, 1), .2, .35, blind=True) for q in (-2., 0)]; k.nozzle((-2.6, 1.2, 10.4), (0, 0, 1), .26, .4)
    for q in (-3.6, 3.): b = V(-6.6 + q, 1.2 - 1.95, 8.8); k.cyl(b - V(0, 0, .9), b + V(0, 0, .9), .08, 'steel', GALV); k.box(b + V(0, -.12, 0), (.1, .1, 1.3), 'dark'); [k.tube([b + V(0, 0, h), b + V(0, .6, h)], .045, 'steel', GALV, seg=6) for h in (-.75, .75)]
    # hydrocarbon layer leaves the settler for the towers
    line(k, [(-2.6, 1.2, 10.7), (-2.6, 1.2, 11.5), (.3, 1.2, 11.5), (.3, 1.2, 6.95), (.3, -1.6, 6.95), (13., -1.6, 6.95)], .24, 'white', flanges=(.03,), caps=True); post(k, .3, .2, 6.66)
    port(k, -1, 1, [(-13., 4, PORT_Z), (-13., -12.4, PORT_Z), (-12.8, -12.4, PORT_Z)], .27, 'white', PAINT, valve=False); k.valve((-13., 2.2, PORT_Z), (0, 1, 0), .26); [post(k, -13., y, PORT_Z - .28) for y in (-1.2, -6.7, -10.5)]


def acid(k):
    k.tag = 'acid tanks'; bund(k, 1.2, 1.1, 8.3, 4.8, .75)
    for x in (2.95, 6.45):
        y, r = 2.95, 1.35; k.cyl((x, y, .15), (x, y, .4), r + .15, 'concrete', CONCRETE); k.cyl((x, y, .4), (x, y, 4.4), r, 'rail', step=.8, caps=False); k.lathe([(r + .04, -.06), (r + .04, .02), (0, .5)], (x, y, 4.4), (0, 0, 1), 'rail'); [k.lathe([(r, -.05), (r + .05, -.05), (r + .05, .05), (r, .05)], (x, y, z), (0, 0, 1), 'dark') for z in (.6, 2.4, 4.3)]; k.lathe([(r, -.22), (r + .012, -.22), (r + .012, .22), (r, .22)], (x, y, 3.3), (0, 0, 1), 'white')
        ps = [V(x, y, 4.45) + polar(r - .03, a) for a in np.linspace(-72, 252, 11)]; k.rail(ps, kick=False); k.ladder((x, y - r - .14, .15), 4.25, (0, -1, 0)); k.manway(V(x, y, 1.35) + polar(r, -140), polar(1, -140), .36); k.nozzle((x + .5, y + .3, 4.6), (0, 0, 1), .14, .35, blind=True); k.tube([(x - .6, y + .3, 4.6), (x - .6, y + .3, 5.4), (x - .9, y + .3, 5.4), (x - .9, y + .3, 5.15)], .08, 'steel', GALV, seg=7)
        line(k, [(x, y, 4.8), (x, y, 6.15), (x, -1.45, 6.15), (x, -1.45, TOP)], .13, 'rail', 'a'); core(k, 1.15, 3.6, (x, y, 2.4), '#ffd24a', '#ff9ed2')
    line(k, [(12.9, -1.45, TOP), (ACID, -1.45, TOP)], .15, 'rail', caps=True); post(k, -1.9, -1.45, TOP - .15, 'y'); line(k, [(4.3, 2.95, .9), (4.95, 2.95, .9)], .12, 'rail'); k.valve((4.7, 2.95, .9), (1, 0, 0), .11)


def refrigeration(k):
    k.tag = 'compressor'; cx, cy = 8.6, -8.; compressor(k, cx, cy, 8.6, 6., color='blue'); m = cx - 8.6 * .27 + 4.5; k.tag = 'refrigeration'; top = standing(k, 2.4, -6.6, .8, 3., 'white', hot=HOT_, cool=COOL_); line(k, [(VAPOUR, -6.6, TOP), (1.2, -6.6, TOP), (1.2, -6.6, 3.5), (1.75, -6.6, 3.5)], .28, ends='b', flanges=(.3,))
    line(k, [(2.4, -6.6, top - .1), (2.4, -6.6, 5.95), (2.4, -4.4, 5.95), (m - .45, -4.4, 5.95), (m - .45, -4.4, 5.05)], .3, ends='a'); post(k, 4.6, -4.4, 5.64, 'y', .5); line(k, [(m + .45, -4.4, 5.05), (m + .45, -4.4, 7.55), (m + .45, -2.6, 7.55), (.95, -2.6, 7.55), (.95, 5.2, 7.55), (-8.4, 5.2, 7.55), (-8.4, 5.2, 9.6), (-8.4, 8.8, 9.6)], .26); [k.beam((x, -2.6, 6.7), (x, -2.6, 7.28), .18, 'frame') for x in (1.6, 6.9)]; [post(k, x, 5.2, 7.28, 'y') for x in (.2, -5.4)]
    k.tag = 'coolers'; A, B = finfans(k, -14.6, 4.7, 11.6, 6.2, 7.6, (2, 2), fans=2, rin=.32, rout=.24); k.tag = 'accumulators'
    for x, o in ((-9., A), (-.9, B)): vessel(k, x, 11.4, 2.3, 6., .95, 'white', hot=HOT_, cool=COOL_, nozzles=(.2,)); X = o[1][0] + .9; line(k, [(X, o[1][1], o[1][2]), (X, 15.15, o[1][2]), (X, 15.15, 5.4), (X, 11.4, 5.4), (X, 11.4, 3.5)], .2, 'alu', 'b'); k.nozzle((X, 11.4, 3.2), (0, 0, 1), .2, .3)
    line(k, [(-10.4, 11.4, 1.4), (-10.4, 11.4, .85), (-12.2, 11.4, .85), (-12.2, .6, .85), (-12.2, .6, PORT_Z), (-13., .6, PORT_Z)], .15, 'steel'); station(k, -12.2, 7.2, .85, (0, 1, 0), .14); sleepers(k, [(-12.2, 9.3), (-12.2, 3.)], .7)
    line(k, [(-2.2, 11.4, 1.4), (-2.2, 11.4, .85), (-2.2, 6.4, .85), (.45, 6.4, .85), (.45, -3.2, .85), (.45, -3.2, 5.37), (1.4, -3.2, 5.37)], .16, 'steel'); station(k, .45, -.6, .85, (0, 1, 0), .14); sleepers(k, [(-2.2, 8.6), (.45, 4.6), (.45, 1.3)], .69); return B


def towers(k, B):
    k.tag = 'towers'; T = column(k, 8.2, 9.2, [(1.75, 31)], (9.6, 17.4, 25.2, 32.4), 3.6, hot=HOT_, cool=COOL_, wide=1.48, band=(29.,)); overhead(k, T, (4.75, 10.4), .42, [(4.75, 10.4, 9.6), (4.75, 8.8, 9.6), (B[0][0], 8.8, 9.6)])
    drop(k, T, 60, 26., 6.2, .18); drop(k, T, 100, 20., 6., .2); line(k, [(5.35, -1.6, 6.95), (5.35, 5.6, 6.95), (5.35, 5.6, 14.6), (6.9, 5.6, 14.6), (7.4, 7.65, 14.6)], .2, 'white', 'b'); guides(k, T, (5.35, 5.6, 0), (10.6,), .2)
    S = column(k, 12.4, 3., [(1.2, 19)], (9., 16.6), 3., 'white', PAINT, HOT_, COOL_, band=(21.,)); k.tag = 'reboilers'; steam = (-2.05, 5.41); reboiler(k, T, 7.6, 6.2, 4.4, steam); reboiler(k, S, 11.9, .3, 3.7, steam, .55)
    k.tag = 'products'; ci, cv, cl = condenser(k, 13., 7.8, 4.2, .75, .48, 90, hot=HOT_, cool=COOL_); overhead(k, S, ci, .24, [tuple(ci)]); line(k, [tuple(cv), (cv[0], cv[1], 3.35), (14.7, cv[1], 3.35), (14.7, cv[1], .15)], .08, 'steel')
    port(k, 1, 0, [(10.8, 12, PORT_Z), (10.8, 12, .85), (10.8, 5.35, .85), (6.4, 5.35, .85), (6.4, 6.2, .85), (6.4, 6.2, 1.3)], .24, 'steel'); station(k, 10.8, 8.8, .85, (0, 1, 0), .17); sleepers(k, [(10.8, 6.6), (10.8, 10.9), (8.4, 5.35)], .62)
    port(k, 1, 2, [(13.2, -4, PORT_Z), (13.2, -4, .8), (13.2, -1.7, .8), (14.95, -1.7, .8), (14.95, 7.8, .8), (13., 7.8, .8), (13., 7.8, 1.25)], .2, 'white', PAINT, valve=False); k.valve((14.95, 3., .8), (0, 1, 0), .18); sleepers(k, [(14.95, y) for y in (-.4, 5.)], .6)
    line(k, [(10.3, -1.6, 6.95), (10.3, 1.1, 6.95), (10.3, 1.1, 11.2), (11.2, 2.8, 11.2)], .15, 'white', 'b')


def build(lod):
    k = bright_steel(site(lod, 4, 4)); k.accent = 'green'; reaction(k); acid(k); B = refrigeration(k); towers(k, B)
    xs = [1.6, 6.9, 12.6]; steelrack(k, xs, -2.4, 2.6, (5., 6.6)); k.tag = 'rack lines'; line(k, [(1.1, -3.2, 5.37), (13., -3.2, 5.37)], .2, caps=True); line(k, [(1.1, -2.6, 5.36), (13., -2.6, 5.36)], .16, 'green', caps=True); line(k, [(1.1, -2.05, 5.41), (13.7, -2.05, 5.41)], .2, caps=True, flanges=(.4,)); tray(k, 1.3, 12.9, -3.3, 6.78); [k.shoe((x, y, z), r) for x in xs for y, z, r in ((-3.2, 5.37, .2), (-2.05, 5.41, .2), (-1.6, 6.95, .24))]
    ys, yd = pumpset(k, (4.4, 6.1, 7.8), -13.5, .85); k.tag = 'pump lines'; line(k, [(2.4, -6.6, .9), (2.4, -6.6, .7), (2.4, ys, .7), (2.4, ys, 2.5), (4.2, ys, 2.5)], .18, 'steel'); line(k, [(4.4, yd, 2.5), (3.2, yd, 2.5), (3.2, yd, 5.37), (3.2, -3.2, 5.37)], .16, 'steel'); post(k, 3.2, -9.6, 5.2)
    # caustic wash drum beside the pumps
    k.tag = 'caustic drum'; vessel(k, 12.1, -13.2, 1.95, 4.4, .8, 'green', hot=HOT_, cool=COOL_, nozzles=(-.1,), relief=.05, boot=False); line(k, [(7.7, yd, 2.5), (9.1, yd, 2.5), (9.1, yd, 3.9), (10.9, yd, 3.9), (10.9, -13.2, 3.9), (10.9, -13.2, 2.7)], .14, 'steel', 'b'); line(k, [(13.5, -13.2, 2.7), (13.5, -13.2, 5.37), (13.5, -3.2, 5.37), (12.9, -3.2, 5.37)], .15, 'steel', 'a'); post(k, 13.5, -9., 5.2)
    k.tag = 'site'; shower(k, 9.3, 4.4); shower(k, .6, -14.4); drain(k, -12.4, -14.6, -1., -14.6); drain(k, 3.2, -11.35, 12.8, -11.35); hose(k, -14.4, -13.6); hose(k, 14.6, -7.6); [stand(k, *p) for p in ((3.7, -5.4), (13.7, -10.2), (4.9, 6.9), (-13.9, 6.4), (9.3, 3.1))]
    poles(k, ((-15., -14.9), (15., -14.9), (3.2, 14.9), (-15., 6.8))); monitor(k, -14.6, -4., 0); monitor(k, 14.6, -9.6, 200); return k
