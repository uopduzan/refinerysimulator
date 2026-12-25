"""Process equipment that stands between the units: separators, treaters, compressors, pumps, and utilities.

The player does not operate these. What each one does and which units it serves is in src/field/equipment.ts.
Lines that leave a plot go underground through a sleeve, so a piece looks complete wherever it stands.
"""
from .base import *
from units.common import box_heater, can_heater, compressor, core, kettle, monitor, reliefs
from units.gasplant import bright_steel, bund, column, condenser, drain, drop, finfans, hose, line, overhead, post, pumpset, reboiler, shower, sleepers, stand, standing, station, steelrack, tray, vessel
from units.h2plant import tall_stack
from units.reformer import furnace
from units.terminal import bollard, cabinet, crossover, gauge, grating, hut, smooth

def plot(w, d, accent='blue'):
    """An asset on its own slab, with the light steelwork the units use."""
    def wrap(f):
        def g(k): bright_steel(k); k.accent = accent; slab(k, w - 1, d - 1); f(k)
        g.__name__ = f.__name__; g.__doc__ = f.__doc__; return asset(w, d)(g)
    return wrap

def run(k, pts, r=.16, color='steel', ends='', **kw):
    """Line; any end at ground level gets a sleeve and carries on underground."""
    P = [tuple(p) for p in pts]
    for i, j in ((0, 1), (-1, -2)):
        if P[i][2] <= .16: x, y, _ = P[i]; k.lathe([(r + .22, 0), (r + .22, .22), (r + .1, .28), (r, .28)], (x, y, .14), (0, 0, 1), 'concrete', CONCRETE); P[i] = (x, y, .02)
    line(k, P, r, color, ends, **kw)

def machine(k, x, y, a, b, color='blue', roof=True, w=8.5, d=6.):
    """Compressor train. `a` and `b` are the points its suction and discharge run on to."""
    compressor(k, x, y, w, d, roof, color); c, yy = x - w * .27 + 4.5, y + d / 2 + .6
    for s, r, rest in ((-.45, .3, a), (.45, .24, b)): run(k, [(c + s, yy, 5.1), (c + s, yy, 6.)] + rest, r, 'alu')

def tankette(k, x, y, r, h, color='white', band=None):
    """Small closed tank with a ladder and a vent."""
    n = [40, 22, 12][k.lod]; k.lathe([(r, h * i / 4) for i in range(5)] + [(r + .05, h), (r + .05, h + .08), (0, h + r * .2)], (x, y, .15), (0, 0, 1), color, seg=n); band and k.lathe([(r + .02, h * .7), (r + .02, h * .84)], (x, y, .15), (0, 0, 1), band, seg=n)
    k.rail([V(x, y, h + .2) + polar(r - .08, a) for a in np.linspace(-60, 240, [16, 9, 6][k.lod])]); k.ladder(V(x, y, .15) + polar(r + .15, -82), h + .1, polar(1, -82)); k.lathe([(.12, 0), (.12, .5), (.24, .55), (.24, .7), (0, .8)], (x, y + r * .4, h + .2), (0, 0, 1), 'galv', GALV); k.nozzle(V(x, y, .7) + polar(r, -30), polar(1, -30), .16, .4)

def frame(k, x0, y0, x1, y1, zs, bays=1):
    """Open steel structure with a grating floor at each height."""
    for i in range(bays + 1):
        x = x0 + (x1 - x0) * i / bays
        for y in (y0, y1): k.beam((x, y, .15), (x, y, zs[-1]), .28, 'frame'); k.box((x, y, .3), (.65, .65, .32), 'concrete', CONCRETE)
    for z in zs:
        k.deck(x0, y0, x1, y1, z)
        for i in range(bays + 1): x = x0 + (x1 - x0) * i / bays; k.beam((x, y0, z - .22), (x, y1, z - .22), .24, 'frame')


# ---- crude and separation ---------------------------------------------------
@plot(24, 16, 'rail')
def desalter(k):
    """Two electrostatic desalters in series, with their transformers on top, mixing valves, and wash-water pumps."""
    for y in (3.9, -.9):
        k.drum((0, y, 3.4), 16, 1.85, 'alu', CLAD); k.manway((-7.95, y, 3.4), (-1, 0, 0), .45); reliefs(k, 5.6, y, 5.2, .01, (0,)); [k.lathe([(1.86, -.3), (1.9, -.3), (1.9, .3), (1.86, .3)], (q, y, 3.4), (1, 0, 0), 'rail') for q in (-5.6, 5.6)]
        for x in (-2.6, 0, 2.6): k.box((x, y, 5.9), (1.5, 1.1, 1.), 'grey', bevel=.05); k.lathe([(.28, 0), (.28, .28)], (x, y, 5.2), (0, 0, 1), 'steel'); [k.box((x + q, y - .62, 5.9), (.06, .2, .8), 'grey', bevel=0) for q in np.linspace(-.6, .6, 7 if not k.lod else 3)]; k.lathe([(.1, 0), (.16, .1), (.1, .2), (.16, .3), (.06, .45)], (x, y, 6.4), (0, 0, 1), 'rust')
        k.pipe([(-4.6, y, 5.2), (-4.6, y, 6.6)], .06, 'steel', GALV); k.tube([(-4.2, y - .3, 6.75), (4.2, y - .3, 6.75)], .05, 'galv', GALV)
    k.deck(-4.6, .55, 4.6, 2.45, 5.35); [k.beam((x, 1.5, .15), (x, 1.5, 5.2), .24, 'frame') for x in (-4.4, 0, 4.4)]; k.ladder((4.75, 1.5, .15), 5.2, (1, 0, 0))
    run(k, [(-10.6, 3.9, 0), (-10.6, 3.9, 1.), (-6, 3.9, 1.), (-6, 3.9, 1.7)], .3, 'alu'); station(k, -8.4, 3.9, 1., (1, 0, 0), .28); run(k, [(6.4, 3.9, 5.1), (6.4, 3.9, 6.), (9.4, 3.9, 6.), (9.4, -3.6, 6), (9.4, -3.6, .9), (-6, -3.6, .9), (-6, -.9, .9), (-6, -.9, 1.7)], .28, 'alu', flanges=(.4,)); station(k, 2, -3.6, .9, (1, 0, 0), .26); sleepers(k, [(-3.4, -3.6), (5.6, -3.6)], .62)
    run(k, [(6.4, -.9, 5.1), (6.4, -.9, 5.9), (10.6, -.9, 5.9), (10.6, -.9, 0)], .28, 'alu'); pumpset(k, (-9.6, -7.6), -5.6, .75, 2.5); run(k, [(-9.9, -5.6 + 1.42, 2.5), (-10.8, -4.18, 2.5), (-10.8, -4.18, 0)], .16, 'green'); run(k, [(-7.3, -4.95, 2.5), (-5, -4.95, 2.5), (-5, -3.6, 2.5), (-5, -3.6, 1.1)], .13, 'green')
    k.exchanger((1.6, -5.9, 1.6), 5.6, .5, 0, 'green'); run(k, [(-.5, -5.9, 2.), (-.5, -5.9, 2.7), (-2.4, -5.9, 2.7), (-2.4, -5.9, 0)], .13); run(k, [(3.75, -5.9, 2.), (3.75, -5.9, 2.7), (5.4, -5.9, 2.7), (5.4, -5.9, 0)], .13); stand(k, 7.4, -5.6); stand(k, 8.4, -5.6); cabinet(k, 10.4, -6, .9, .6); k.lamp(-11, 7, .15, 8, arm=(1, 0)); k.lamp(11, -7, .15, 7, arm=(-1, 0)); hose(k, 11, 6.6)

@plot(16, 8, 'green')
def separator(k):
    """Three-phase separator: gas off the top, oil off the end, water from the boot."""
    vessel(k, -.6, .9, 3., 9.6, 1.25, 'white', nozzles=(-.3,)); [k.lathe([(1.26, -.2), (1.3, -.2), (1.3, .2), (1.26, .2)], (q, .9, 3.), (1, 0, 0), 'green') for q in (-3.6, 2.4)]
    run(k, [(-6.6, 2.4, 0), (-6.6, 2.4, 5.), (-3.5, 2.4, 5.), (-3.5, .9, 5.), (-3.5, .9, 4.1)], .24, 'alu'); run(k, [(-.4, .9, 4.1), (-.4, .9, 5.3), (-.4, 2.9, 5.3), (6.6, 2.9, 5.3), (6.6, 2.9, 0)], .2, 'rail'); k.control_valve((3., 2.9, 5.3), (1, 0, 0), .2)
    run(k, [(3.2, .9, 1.9), (3.2, .9, .7), (3.2, -1.8, .7), (6.6, -1.8, .7), (6.6, -1.8, 0)], .16); station(k, 4.9, -1.8, .7, (1, 0, 0), .14); run(k, [(-2., .9, 1.8), (-2., .9, .7), (-2, -1.8, .7), (-6.4, -1.8, .7), (-6.4, -1.8, 0)], .13, 'green'); station(k, -4.2, -1.8, .7, (1, 0, 0), .12)
    k.deck(-4.4, -.9, 2., -.25, 2.5, rails='sew'); k.ladder((-1.2, -1.05, .15), 2.35, (0, -1, 0)); [k.beam((q, -.6, .15), (q, -.6, 2.4), .16, 'frame') for q in (-4.2, 1.8)]; stand(k, .8, -2.4); stand(k, 1.7, -2.4); k.lamp(-7, -2.9, .15, 6, arm=(1, 0))

@plot(8, 8)
def kodrum(k):
    """Knock-out drum: gas slows down and drops its liquid before a compressor or burner."""
    standing(k, -.4, .8, 1.05, 4.6, 'white', legs=1.4); k.lathe([(1.06, -.25), (1.1, -.25), (1.1, .25), (1.06, .25)], (-.4, .8, 5.2), (0, 0, 1), 'blue'); run(k, [(-2.9, .8, 0), (-2.9, .8, 3.2), (-1.3, .8, 3.2)], .24, 'alu', 'b'); run(k, [(-.4, .8, 6.5), (-.4, .8, 7.5), (2.8, .8, 7.5), (2.8, .8, 0)], .24, 'alu', flanges=(.05, .8)); post(k, 2.8, 1.6, 4.); reliefs(k, -.4, .8, 6.35, .6, (120,))
    k.pump(.6, -2., 0, .7, 'blue', lift=1.3); run(k, [(-.4, .8, 1.3), (-.4, .8, .7), (-.4, -.6, .7), (-1., -.6, .7), (-1., -.6, 0)], .1); stand(k, -2.6, -1.8); k.lamp(-3, 3, .15, 6, arm=(1, 0))

@plot(16, 16, 'red')
def splitter(k):
    """Naphtha splitter: one tall column with its reboiler, overhead condenser, and reflux pumps."""
    T = column(k, -2.4, 2.8, [(1.45, 5), (1.25, 21)], (9, 16, 23.5), color='alu', band=(27,)); reboiler(k, T, -1.6, -1.6, 4.4); a, v, q = condenser(k, 4.4, 4.6, 5., .9, .5); r = (a[0], T.y + 2.8); overhead(k, T, (r[0], r[1] - .8), .3, [(r[0], r[1] - .8, a[2] + .7), (a[0], a[1], a[2] + .7), tuple(a)])
    pumpset(k, (3., 5.), -4.4, .8, 2.5); run(k, [tuple(q), (q[0], q[1], .8), (q[0], -2.88, .8), (q[0], -2.88, 2.5)], .15); run(k, [(5.3, -3.71, 2.5), (6.6, -3.71, 2.5), (6.6, -3.71, 0)], .14); run(k, [(2.7, -3.71, 2.5), (1.6, -3.71, 2.5), (1.6, -3.71, 5.6), (1.6, 1.2, 5.6)], .13); drop(k, T, -40, 24, 5.6, .13, [(1.6, 1.2, 5.6)])
    run(k, [(-6.8, 2.8, 0), (-6.8, 2.8, 14), tuple(T.wall(14, 180))], .22, 'alu', 'b'); k.tag = 'site'; run(k, [(-3.4, -1.6, 1.3), (-3.4, -1.6, .7), (-6.6, -1.6, .7), (-6.6, -1.6, 0)], .15); station(k, -5.1, -1.6, .7, (1, 0, 0), .13); k.exchanger((-3.4, -5.4, 1.6), 5.4, .5, 0, 'green'); run(k, [(-5.4, -5.4, 2.), (-5.4, -5.4, 2.8), (-6.8, -5.4, 2.8), (-6.8, -5.4, 0)], .14); run(k, [(-1.3, -5.4, 2.), (-1.3, -5.4, 2.8), (.6, -5.4, 2.8), (.6, -5.4, 0)], .14); k.lamp(7, -7, .15, 7, arm=(-1, 0)); hose(k, 7, 0); stand(k, 2.6, .8)

# ---- treating -----------------------------------------------------------------
@plot(24, 16, 'green')
def amine(k):
    """Amine treating: gas is washed in one tower, and the amine is boiled clean in the other."""
    A = column(k, -8.2, 3., [(1.2, 17)], (8.4, 14.8), color='white', cls=PAINT, band=(17.6,)); B = column(k, -.6, 3.2, [(1.45, 14)], (8.4, 13.2), color='alu', band=(16,)); reboiler(k, B, .2, -1.2, 4.4); a, v, q = condenser(k, 6.2, 4.8, 5., .8, .45); overhead(k, B, (a[0], 5.6), .28, [(a[0], 5.6, a[2] + .6), (a[0], a[1], a[2] + .6), tuple(a)])
    run(k, [(-11, .4, 0), (-11, .4, 5.2), (-8.2, .4, 5.2), tuple(A.wall(5.2, -90))], .26, 'rail', 'b'); overhead(k, A, (-10.4, 5.4), .26, [(-10.4, 5.4, .02)]); k.lathe([(.5, 0), (.5, .2), (.26, .2)], (-10.4, 5.4, .14), (0, 0, 1), 'concrete', CONCRETE)
    for i, y in enumerate((-3.4, -5.4)): k.exchanger((-6.2, y, 1.5), 6., .5, 0, 'green'); k.exchanger((-6.2, y, 2.9), 6., .5, 0, 'green', stack=True); run(k, [(-8.5, y, 3.3), (-8.5, y, 4.1), (-10.4, y, 4.1), (-10.4, y, 0)], .13); run(k, [(-3.8, y, 3.3), (-3.8, y, 4.1), (-2., y, 4.1), (-2., y, 0)], .13)
    pumpset(k, (1.6, 3.4), -5.4, .8, 2.5); run(k, [(1.3, -3.88, 2.5), (.2, -3.88, 2.5), (.2, -3.88, 0)], .15); run(k, [(3.7, -4.71, 2.5), (5., -4.71, 2.5), (5., -4.71, 0)], .14); tankette(k, 8.6, -3.2, 2., 4.6, 'white', 'green'); vessel(k, 4.4, .4, 2.1, 4.6, .8, 'white', yaw=0); k.lamp(11, 7, .15, 7, arm=(-1, 0)); shower(k, 5.6, -6.4); monitor(k, 11, -6.8, 140)

@plot(16, 16, 'green')
def sourwater(k):
    """Sour water stripper: steam drives gas out of waste water so the water can be reused."""
    T = column(k, -3.4, 3., [(1.05, 16)], (8.4, 15.), color='white', cls=PAINT, band=(17.,)); reboiler(k, T, -2.6, -.9, 4., r=.6); tankette(k, 4.4, 3.6, 2.6, 6., 'white', 'green'); bund(k, 1.4, .6, 7.2, 6.8, .6); overhead(k, T, (-6.4, 4.2), .2, [(-6.4, 4.2, .1)])
    k.exchanger((-3.6, -4.8, 1.5), 5.4, .45, 0, 'green'); k.exchanger((-3.6, -4.8, 2.8), 5.4, .45, 0, 'green', stack=True); run(k, [(-5.65, -4.8, 3.2), (-5.65, -4.8, 4.), (-6.9, -4.8, 4.), (-6.9, -4.8, 0)], .12); run(k, [(-1.45, -4.8, 3.2), (-1.45, -4.8, 4.), (.4, -4.8, 4.), (.4, -4.8, 0)], .12); pumpset(k, (2.6, 4.4), -4.6, .75, 2.5); run(k, [(4.7, -3.18, 2.5), (6.4, -3.18, 2.5), (6.4, .2, .7), (6.4, 1.8, .7)], .14, bend=.3); run(k, [(2.3, -3.95, 2.5), (1.4, -3.95, 2.5), (1.4, -3.95, 0)], .13); k.lamp(7, -7, .15, 7, arm=(-1, 0)); stand(k, .8, -1.2)

@plot(24, 16, 'rail')
def tailgas(k):
    """Tail gas treater: the last sulfur is caught before the gas goes to the stack."""
    A = column(k, -1.6, 3.4, [(1.35, 10)], (8.,), color='alu', band=(11.6,)); B = column(k, 3.8, 3.4, [(1.15, 14)], (8., 13.4), color='white', cls=PAINT, band=(15.6,)); overhead(k, A, (1., 5.4), .3, [(1., 5.4, 6.), (3.8, 5.4, 6.), tuple(B.wall(6., 90))])
    vessel(k, -8., 3.4, 3.4, 6., 1.5, 'alu', nozzles=(-.2, .2)); run(k, [(-10.9, .6, 0), (-10.9, .6, 5.9), (-9.2, .6, 5.9), (-9.2, 3.4, 5.9), (-9.2, 3.4, 4.9)], .34, 'alu'); run(k, [(-6.8, 3.4, 4.9), (-6.8, 3.4, 5.9), (-4.2, 3.4, 5.9), tuple(A.wall(5.9, 180))], .34, 'alu')
    tall_stack(k, 9.4, 3.8, .3, 27, .7, 14); k.box((9.4, 3.8, .5), (2.6, 2.6, .7), 'concrete', CONCRETE); k.lathe([(0, 0), (1.1, 0), (1.1, 1.2), (1.1, 2.6), (.7, 3.1), (.7, 3.8)], (9.4, -1.6, 2.6), (0, 1, 0), 'casing', CASING); [k.box((9.4, y, 1.), (1.9, .4, 1.8), 'concrete', CONCRETE) for y in (-1., .6)]; k.cyl((9.4, -2.2, 2.6), (9.4, -1.6, 2.6), .45, 'dark'); overhead(k, B, (6.6, 1.6), .28, [(6.6, 1.6, 4.4), (9.4, .2, 4.4), (9.4, .2, 3.6)])
    vessel(k, -7.4, -3.8, 1.9, 6., .9, 'green', boot=False); k.exchanger((0., -3.2, 1.5), 5.6, .5, 0, 'green'); run(k, [(-2.1, -3.2, 1.9), (-2.1, -3.2, 2.8), (-3.3, -3.2, 2.8), (-3.3, -3.2, 0)], .14); run(k, [(2.1, -3.2, 1.9), (2.1, -3.2, 2.8), (3.8, -3.2, 2.8), (3.8, -3.2, 0)], .14); pumpset(k, (-1., 1.), -5.8, .75, 2.5); run(k, [(-1.3, -4.38, 2.5), (-3.2, -4.38, 2.5), (-3.2, -4.38, 0)], .13); run(k, [(1.3, -5.15, 2.5), (3., -5.15, 2.5), (3., -5.15, 0)], .13); hut(k, 7.6, -5.2, 4.4, 3., 2.8, 'rail', 'casing'); k.lamp(-11, -7, .15, 7, arm=(1, 0))

@plot(16, 16, 'rail')
def merox(k):
    """Caustic treater: takes the smell out of propane, gasoline, and jet fuel."""
    A = column(k, -4.6, 3.4, [(.95, 13)], (7.6, 12.4), color='white', cls=PAINT, band=(14.,)); standing(k, .4, 3.6, 1.35, 5.2, 'alu', legs=1.4); standing(k, 4.8, 3.6, 1.2, 4., 'white', legs=1.4); run(k, [(-6.9, .8, 0), (-6.9, .8, 4.9), (-4.6, .8, 4.9), tuple(A.wall(4.9, -90))], .2, 'alu', 'b'); overhead(k, A, (-2.2, 4.6), .2, [(-2.2, 4.6, 7.9), (.4, 3.6, 7.9), (.4, 3.6, 7.2)]); run(k, [(.4, 3.6, 1.3), (.4, 3.6, .8), (2.8, 3.6, .8), (2.8, 3.6, 4.), (3.7, 3.6, 4.)], .16); run(k, [(4.8, 3.6, 5.9), (4.8, 3.6, 7.), (7., 3.6, 7.), (7., 3.6, 0)], .16)
    bund(k, .6, -6.8, 7., -.6, .7, 'rail'); [tankette(k, x, -2.6, 1.3, 3.2, 'rail') for x in (2.4, 5.4)]; [k.pump(x, -5.4, 90, .62, 'blue', lift=1.25) for x in (2.2, 4., 5.8)]; vessel(k, -3.6, -3.4, 1.9, 5.4, .85, 'white', boot=False); run(k, [(-2.2, -3.4, 2.7), (-2.2, -3.4, 3.4), (-.4, -3.4, 3.4), (-.4, -3.4, 0)], .13); shower(k, -.2, -6.4); shower(k, 0, .4); k.lamp(-7, -7, .15, 7, arm=(1, 0))

@plot(16, 8)
def dryer(k):
    """Salt and clay treaters: polish jet fuel and diesel until they are dry and clear."""
    X = (-4.6, -.6, 3.4)
    for i, x in enumerate(X): standing(k, x, .7, 1.25, 3.8, ('white', 'alu', 'white')[i], legs=1.3); k.lathe([(1.26, -.2), (1.3, -.2), (1.3, .2), (1.26, .2)], (x, .7, 4.7), (0, 0, 1), 'blue')
    k.deck(-6.2, 2.05, 5., 2.95, 5.3, rails='nwe'); [k.beam((x, 2.6, .15), (x, 2.6, 5.2), .2, 'frame') for x in (-6, -2.6, 1.4, 4.8)]; k.ladder((5.15, 2.5, .15), 5.15, (1, 0, 0))
    run(k, [(-6.9, .7, 0), (-6.9, .7, 6.6), (X[0], .7, 6.6), (X[0], .7, 5.5)], .17, 'alu')
    for a, b in zip(X, X[1:]): run(k, [(a, .7, 1.2), (a, .7, .7), (a + 2., .7, .7), (a + 2., .7, 6.4), (b, .7, 6.4), (b, .7, 5.5)], .17, 'alu')
    run(k, [(X[2], .7, 1.2), (X[2], .7, .7), (6.8, .7, .7), (6.8, .7, 0)], .17, 'alu'); station(k, 5.3, .7, .7, (1, 0, 0), .15); [stand(k, x, -1.8) for x in X]; run(k, [(-6.6, -2.4, 0), (-6.6, -2.4, .7), (6.6, -2.4, .7), (6.6, -2.4, 0)], .14, 'green'); sleepers(k, [(x, -2.4) for x in (-3, 0, 3)], .56); k.lamp(-7, 2.9, .15, 6.5, arm=(1, 0))

@plot(8, 8)
def filters(k):
    """Pair of filter coalescers: one works while the other is cleaned."""
    for x in (-1.4, 1.4): k.lathe([(0, -.05), (.75, 0), (.75, 3.2)], (x, .8, .75), (0, 0, 1), 'white'); k.flange((x, .8, 4.), (0, 0, 1), .75, 'white', PAINT, blind=True); [k.beam((x + a, .8 + b, .15), (x + a, .8 + b, 1.2), .12, 'dark', 'L') for a in (-.55, .55) for b in (-.55, .55)]; run(k, [(x, -1.6, 2.7), (x, .1, 2.7)], .15, 'steel', 'b'); k.valve((x, -.7, 2.7), (0, 1, 0), .15); run(k, [(x, 1.5, 1.6), (x, 2.7, 1.6)], .15, 'steel', 'a'); gauge(k, (x, .02, 2.1)); k.box((x, .04, 3.3), (.7, .04, .3), 'blue', bevel=0)
    run(k, [(-3, -1.6, 0), (-3, -1.6, 2.7), (1.6, -1.6, 2.7)], .18, caps=True); run(k, [(-1.6, 2.7, 1.6), (3, 2.7, 1.6), (3, 2.7, 0)], .18, caps=True); post(k, 0, -1.6, 2.5); stand(k, 0, -2.7); k.lamp(-3, 3, .15, 5.5, arm=(1, 0))

# ---- conversion ----------------------------------------------------------------
@plot(24, 16, 'blue')
def isomer(k):
    """Isomerization: raises the octane of light gasoline. Driers, two reactors in series, and a stabilizer."""
    for i, x in enumerate((-9.6, -6.6)): standing(k, x, 4., 1.1, 5.6, 'white', legs=1.5); k.lathe([(1.11, -.3), (1.15, -.3), (1.15, .3), (1.11, .3)], (x, 4, 6.), (0, 0, 1), 'blue')
    A = column(k, -2.2, 3.8, [(1.3, 9)], (7.4,), color='blue', cls=PAINT, skirt=2.6); B = column(k, 2.6, 3.8, [(1.3, 9)], (7.4,), color='blue', cls=PAINT, skirt=2.6); S = column(k, 8.4, 3.6, [(1.05, 20)], (8.6, 15.4), color='alu', band=(20.,)); reboiler(k, S, 7.6, -.4, 4.2, r=.62)
    run(k, [(-11, .8, 0), (-11, .8, 9), (-9.6, 4, 9), (-9.6, 4, 7.6)], .18, 'alu'); run(k, [(-9.6, 4, 1.4), (-9.6, 4, .8), (-8.1, 4, .8), (-8.1, 4, 9), (-6.6, 4, 9), (-6.6, 4, 7.6)], .18, 'alu'); run(k, [(-6.6, 4, 1.4), (-6.6, 4, .8), (-4.6, 4, .8), (-4.6, 5.8, .8), (-4.6, 5.8, A.zt + 1.6), (A.x, 5.8, A.zt + 1.6), (A.x, A.y, A.zt + 1.6), (A.x, A.y, A.zt + .3)], .22, 'alu')
    run(k, [tuple(A.wall(4.2, 0)), (.1, 3.8, 4.2), (.1, 3.8, B.zt + 1.6), (B.x, B.y, B.zt + 1.6), (B.x, B.y, B.zt + .3)], .24, 'alu', 'a'); run(k, [tuple(B.wall(4.4, 0)), (5.2, 3.8, 4.4), (5.2, 3.8, 11), (8.4 - 1.2, 3.7, 11)], .2, 'alu', 'a'); overhead(k, S, (11, 5.), .2, [(11, 5., .1)])
    machine(k, -7., -3.6, [(-6.05, 1., 6.), (-6.05, 1., .1)], [(-4., 1., 6.), (-4., 1., .1)], 'green'); k.exchanger((1.2, -3.6, 1.6), 5.8, .55, 0, 'green'); k.exchanger((1.2, -3.6, 3.2), 5.8, .55, 0, 'green', stack=True); run(k, [(-1., -3.6, 3.6), (-1., -3.6, 4.5), (-1., -.6, 4.5), (-1., -.6, .1)], .15); run(k, [(3.5, -3.6, 3.6), (3.5, -3.6, 4.5), (3.5, -.6, 4.5), (3.5, -.6, .1)], .15); pumpset(k, (7., 9.), -5.4, .8, 2.5); run(k, [(6.7, -3.88, 2.5), (5.4, -3.88, 2.5), (5.4, -3.88, 0)], .14); run(k, [(9.3, -4.71, 2.5), (10.9, -4.71, 2.5), (10.9, -4.71, 0)], .13); k.lamp(-11, 7, .15, 7, arm=(1, 0)); k.lamp(11, -7, .15, 7, arm=(-1, 0))

@plot(32, 24, 'rail')
def coker(k):
    """Delayed coker: two coke drums under drilling derricks, a furnace, a fractionator, and the coke pit."""
    X, Y, zb = (-3.4, 3.4), 4.6, 15.; seg = [56, 30, 16][k.lod]
    for x in (-6.8, 0, 6.8):
        for y in (1.2, 8.): k.box((x, y, zb / 2 - .7), (1.3, 1.3, zb - 1.4), 'concrete', CONCRETE, grid=2.)
    k.box((0, Y, zb - .8), (15.2, 8.4, 1.2), 'concrete', CONCRETE, grid=2.); k.box((0, Y, 7.4), (14.8, 8., .5), 'concrete', CONCRETE, grid=2.)
    for x in X:
        k.lathe([(.9, -4.2), (.9, -3.2), (3., .8)] + [(3., .8 + 13 * i / 4) for i in range(1, 5)] + [(3 * math.cos(t), 13.8 + 2.1 * math.sin(t)) for t in np.linspace(.2, 1.3, 5)], (x, Y, zb + 1.2), (0, 0, 1), 'alu', CLAD, seg=seg); k.flange((x, Y, zb - 3.), (0, 0, 1), .9, 'steel', GALV); [k.lathe([(3., -.15), (3.14, -.15), (3.14, .15), (3., .15)], (x, Y, z), (0, 0, 1), 'dark', seg=seg) for z in (18.6, 23, 27.4)]
        run(k, [(x + 1., Y, 31.6), (x + 1., Y, 34.2), (x + 1., 9.6, 34.2), (x + 1., 9.6, 28), (11., 9.6, 28), (11., 7.4, 28)] if x > 0 else [(x + 1., Y, 31.6), (x + 1., Y, 34.2), (x + 1., 9.6, 34.2), (x + 1., 9.6, 28), (4.4, 9.6, 28)], .5, 'alu', bend=1.2)
    for x in (-7.2, 0, 7.2):
        for y in (.9, 8.3): k.beam((x, y, zb - .2), (x, y, 33.4), .4, 'frame')
    for z in (22., 28., 33.4):
        k.deck(-7.4, .5, 7.4, 1.4, z, rails='swe'); k.deck(-7.4, 7.8, 7.4, 8.7, z, rails='nwe'); [k.beam((x, .9, z - .25), (x, 8.3, z - .25), .3, 'frame') for x in (-7.2, 0, 7.2)]
    k.deck(-7.4, 1.4, 7.4, 7.8, 33.4, rails='')
    for a, b in (((-7.2, zb), (0, 22)), ((0, 22), (7.2, 28)), ((7.2, zb), (0, 22)), ((0, 22), (-7.2, 28)), ((-7.2, 28), (0, 33.2)), ((7.2, 28), (0, 33.2))): k.beam((a[0], .8, a[1]), (b[0], .8, b[1]), .2, 'frame', 'L')
    for x in X:  # drilling derricks that cut the coke out with water jets
        hw = lambda z: 1.7 - 1.05 * z / 19; L = np.linspace(0, 19, [8, 6, 4][k.lod]); cor = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for a, b in zip(L, L[1:]):
            for j, (sx, sy) in enumerate(cor):
                tx, ty = cor[(j + 1) % 4]; P = lambda u, v, z: (x + u * hw(z), Y + v * hw(z), 33.6 + z); k.beam(P(sx, sy, a), P(sx, sy, b), .2, 'rail', 'L'); k.beam(P(sx, sy, b), P(tx, ty, b), .12, 'rail', 'L'); k.lod < 2 and k.beam(P(sx, sy, a), P(tx, ty, b), .1, 'rail', 'L')
        k.cyl((x, Y, 32), (x, Y, 51), .13, 'steel', GALV); k.box((x, Y, 52.7), (1.5, 1.5, .4), 'red'); k.box((x, Y, 44), (.9, .9, 1.1), 'red')
    for i in range(5): a, b = (-1, 1) if i % 2 else (1, -1); z0, z1 = (.15, 7.4, zb, 22, 28)[i], (7.4, zb, 22, 28, 33.4)[i]; k.stairs((8.9 + a * 1. * 0 + (.0 if i % 2 else 0), 4.6 + a * 3, z0), (8.9, 4.6 + b * 3, z1)); k.deck(8.2, 4.6 + b * 3 - (.0 if b > 0 else 1.1), 9.6, 4.6 + b * 3 + (1.1 if b > 0 else 0), z1, rails='e')
    [k.beam((9.7, y, .15), (9.7, y, 33.3), .3, 'frame') for y in (.4, 8.8)]
    # pit, coke, and the bridge crane
    k.box((-1., -6.4, .5), (18., 8.4, .6), 'concrete', CONCRETE, grid=2.); [k.box((-1., y, 1.7), (18.4, .4, 3.), 'concrete', CONCRETE, grid=2.) for y in (-10.6, -2.2)]; k.box((-10., -6.4, 1.7), (.4, 8.4, 3.), 'concrete', CONCRETE, grid=2.); rng = np.random.default_rng(8); n, m = [26, 14, 8][k.lod], [11, 6, 4][k.lod]
    H = lambda x, y: .8 + 2.7 * math.exp(-((x + 5.5) / 3.2) ** 2 - ((y + 6.) / 2.6) ** 2) + 2.1 * math.exp(-((x - 1.5) / 3.) ** 2 - ((y + 6.8) / 2.4) ** 2) + rng.uniform(0, .22); P = [V(x, y, H(x, y)) for x in np.linspace(-9.8, 7.6, n) for y in np.linspace(-10.4, -2.4, m)]; F = [t for i in range(n - 1) for j in range(m - 1) for a in (i * m + j,) for t in ((a, a + m, a + m + 1), (a, a + m + 1, a + 1))]; P = np.array(P); N = np.zeros_like(P); 
    for f in F: c = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]); N[list(f)] += c
    k.add(P, [unit(q) for q in N], P[:, :2] + 30, F, '#1d1c1c')
    for y in (-10.6, -2.2): k.beam((-9.8, y, 7.6), (8.6, y, 7.6), .5, 'rail'); [k.beam((x, y, .15), (x, y, 7.4), .36, 'frame') for x in (-9.6, -3.6, 2.4, 8.4)]
    for x in (-3.2, -1.8): k.beam((x, -10.9, 8.2), (x, -1.9, 8.2), .55, 'rail')
    k.box((-2.5, -6.8, 8.8), (2., 1.8, .8), 'red'); [k.tube([(-2.5 + s, -6.8, 8.4), (-2.5 + s, -6.8, 5.2)], .03, 'black') for s in (-.4, .4)]; k.lathe([(.2, 0), (1.1, -.5), (1.3, -1.2), (.1, -2.)], (-2.5, -6.8, 5.2), (0, 0, 1), 'dark')
    furnace(k, -12.2, 5.2, 5.6, 7.6, 6.6, 27); run(k, [(-9.2, 5.2, 6.4), (-8., 5.2, 6.4), (-8., 5.2, 11.4), (-3.4, 5.2, 11.4), (-3.4, 5.2, 11.9)], .34, 'alu')
    T = column(k, 12.6, 5.2, [(1.7, 25)], (9, 16, 23.4), color='alu', band=(27.,), wide=1.5); overhead(k, T, (14.6, 9.), .4, [(14.6, 9., .1)]); pumpset(k, (11., 13.), -4.4, .9, 2.5); run(k, [(10.7, -2.69, 2.5), (9.8, -2.69, 2.5), (9.8, -2.69, 0)], .16); run(k, [(13.3, -3.63, 2.5), (14.9, -3.63, 2.5), (14.9, -3.63, 0)], .15); hut(k, 12.4, -9., 5., 3.4, 2.9, 'rail', 'casing'); k.lamp(-15, -11, .15, 9, arm=(1, 0)); cabinet(k, -13, -8, 1.2, .7); vessel(k, -12.6, -4.2, 2., 4.4, .85, 'white', boot=False)

# ---- gas and compression --------------------------------------------------------
@plot(24, 16, 'blue')
def h2comp(k):
    """Hydrogen make-up compressors: two trains, each with a suction drum and an after-cooler."""
    for i, x in enumerate((-6.6, 4.6)):
        machine(k, x, -3., [(x + 1.75, 3.6, 6.), (x + 1.75, 3.6, 4.9)], [(x + 2.65, 1.4, 6.), (x + 4.4, 1.4, 6.), (x + 4.4, 1.4, .1)], ('blue', 'green')[i]); standing(k, x + 1.75, 3.6, .8, 3., 'white', legs=1.2); k.exchanger((x - 1.8, 5.4, 1.5), 5., .45, 0, 'green'); run(k, [(x + .15, 5.4, 1.9), (x + .15, 5.4, 2.8), (x + 1.75, 5.4, 2.8), (x + 1.75, 4.3, 2.8)], .15); run(k, [(x - 3.7, 5.4, 1.9), (x - 3.7, 5.4, 2.8), (x - 3.7, 3.4, 2.8), (x - 3.7, 3.4, 0)], .15); cabinet(k, x - 3.4, 1.6, 1., .5)
    hut(k, 10., 4.4, 2.8, 4.6, 2.8, 'blue', 'white'); k.lamp(-11, 7, .15, 8, arm=(1, 0)); k.lamp(11, -7, .15, 7, arm=(-1, 0)); k.lamp(-11, -7, .15, 7, arm=(1, 0)); monitor(k, -11, 0, 0)

@plot(16, 16, 'red')
def flaregas(k):
    """Flare gas recovery: catches gas on its way to the flare and sends it back as fuel."""
    vessel(k, -1.4, 4.6, 2.9, 10., 1.6, 'white', nozzles=(-.3,)); [k.lathe([(1.61, -.22), (1.65, -.22), (1.65, .22), (1.61, .22)], (q, 4.6, 2.9), (1, 0, 0), 'red') for q in (-4.2, 1.6)]; run(k, [(5.9, 6.4, 0), (5.9, 6.4, 5.4), (1.8, 6.4, 5.4), (1.8, 4.6, 5.4), (1.8, 4.6, 4.4)], .45, 'alu', bend=.9)
    machine(k, -2.6, -2.4, [(-.85, 2.2, 6.), (-.85, 4.6, 6.), (-.85, 4.6, 4.4)], [(.05, 1.4, 6.), (3.6, 1.4, 6.), (3.6, 1.4, 5.2)], 'blue'); standing(k, 5.4, 1.4, .85, 3.4, 'white', legs=1.2); run(k, [(3.6, 1.4, 5.3), (3.6, 1.4, 3.8), (4.6, 1.4, 3.8)], .22, 'alu'); run(k, [(5.4, 1.4, 5.1), (5.4, 1.4, 6.), (7., 1.4, 6.), (7., 1.4, 0)], .18, 'rail'); k.exchanger((4.6, -3.2, 1.5), 4.2, .45, 90, 'green'); run(k, [(4.6, -4.8, 1.9), (4.6, -4.8, 2.8), (6.2, -4.8, 2.8), (6.2, -4.8, 0)], .13); run(k, [(4.6, -1.55, 1.9), (4.6, -1.55, 2.8), (3., -1.55, 2.8), (3., -1.55, 0)], .13); k.lamp(-7, 7, .15, 7, arm=(1, 0)); monitor(k, 7, -6.8, 140); cabinet(k, -6.4, 1.8)

@plot(16, 8, 'green')
def vapor(k):
    """Vapor recovery: carbon beds catch gasoline vapor from tanks and loading."""
    for x in (-4.8, -1.6): standing(k, x, .9, 1.2, 4., 'white', legs=1.2); k.lathe([(1.21, -.25), (1.25, -.25), (1.25, .25), (1.21, .25)], (x, .9, 4.4), (0, 0, 1), 'green'); run(k, [(x, .9, 5.6), (x, .9, 6.5), (x, 2.8, 6.5)], .2, 'green'); run(k, [(x, .9, 1.2), (x, .9, .7), (x, -1.4, .7)], .2, 'green'); k.valve((x, 1.9, 6.5), (0, 1, 0), .2); k.valve((x, -.6, .7), (0, 1, 0), .2)
    run(k, [(-7, 2.8, 0), (-7, 2.8, 6.5), (-1.4, 2.8, 6.5)], .24, 'green', caps=True); run(k, [(-6.6, -1.4, 0), (-6.6, -1.4, .7), (3, -1.4, .7), (3, -1.4, 1.6)], .24, 'green'); sleepers(k, [(-3.2, -1.4), (.4, -1.4)], .46); k.box((3.9, -.6, .4), (4.4, 2.6, .4), 'dark'); k.cyl((2.6, -.6, 1.5), (4.3, -.6, 1.5), .7, 'blue'); k.cyl((4.5, -.6, 1.3), (5.7, -.6, 1.3), .45, 'grey'); standing(k, 4.6, 2.2, .55, 2.8, 'white', legs=.8); run(k, [(3.4, -.6, 2.1), (3.4, -.6, 2.9), (3.4, 2.2, 2.9), (4.1, 2.2, 2.9)], .16, 'green'); run(k, [(4.6, 2.2, 3.9), (4.6, 2.2, 9.)], .14, 'galv', caps=True); k.lathe([(.14, 0), (.32, .1), (0, .4)], (4.6, 2.2, 9.1), (0, 0, 1), 'galv', GALV); cabinet(k, 6.6, 1.6); k.lamp(7, -2.9, .15, 6, arm=(-1, 0))

# ---- utilities --------------------------------------------------------------------
@plot(24, 16, 'red')
def boilers(k):
    """Boiler house: two package boilers make the steam that heats and drives the plant."""
    for i, x in enumerate((-5.8, 4.4)):
        k.box((x, .4, .35), (7.6, 6.2, .4), 'concrete', CONCRETE); k.box((x, .4, 3.1), (7., 5., 5.), 'casing', CASING, grid=.9, bevel=.06); k.cyl((x - 3.1, 1.2, 6.2), (x + 3.1, 1.2, 6.2), .75, 'alu', CLAD, step=1.); [k.lathe([(.75, 0), (.5, .3), (0, .4)], (x + s * 3.1, 1.2, 6.2), (s, 0, 0), 'alu', CLAD) for s in (-1, 1)]; reliefs(k, x + 1.6, 1.2, 6.95, .5, (0, 180))
        for q in np.linspace(-3.5, 3.5, 6): [k.beam((x + q, .4 + s * 2.56, .6), (x + q, .4 + s * 2.56, 5.6), .16, 'red', up=(1, 0, 0)) for s in (-1, 1)]
        for q in (-1.4, 1.4): k.lathe([(.85, 0), (.85, .5), (.6, .8), (.6, 1.)], (x + q, -2.1, 2.2), (0, -1, 0), 'dark'); k.box((x + q, -2.17, 4.), (.4, .06, .5), 'dark'); k.box((x + q, -2.21, 4.), (.2, .04, .26), 'fire', FIRE, bevel=0); run(k, [(x + q, -2.8, 1.4), (x + q, -2.8, .5), (x + q, -4., .5)], .1, 'rail')
        k.deck(x - 3.4, -3.4, x + 3.4, -2.3, 5., rails='swe'); [k.beam((x + q, -3.3, .15), (x + q, -3.3, 4.9), .18, 'frame') for q in (-3.3, 0, 3.3)]; k.ladder((x + 2.6, -3.55, .15), 4.85, (0, -1, 0)); k.box((x, 3.9, 4.2), (2.6, 2.4, 2.6), 'casing', CASING, grid=.9); tall_stack(k, x, 5.5, .3, 20, .75, 11); k.box((x, 5.5, .45), (2.4, 2., .6), 'concrete', CONCRETE)
        k.lathe([(1.1, -.4), (1.1, .4)], (x - 2.4, 4.8, 1.6), (1, 0, 0), 'green'); k.box((x - 2.4, 4.8, .5), (1.6, 1.8, .7), 'concrete', CONCRETE); k.cyl((x - 3.8, 4.8, 1.6), (x - 2.9, 4.8, 1.6), .4, 'blue')
    run(k, [(-10.9, -4., 0), (-10.9, -4, .5), (6.4, -4, .5)], .14, 'rail', caps=True); run(k, [(-6.4, 1.2, 6.9), (-6.4, 1.2, 8.6), (9.4, 1.2, 8.6), (9.4, 1.2, .1)], .3, 'alu'); run(k, [(3.8, 1.2, 6.9), (3.8, 1.2, 8.6)], .24, 'alu'); hut(k, -.8, -5.3, 5., 2.4, 2.8, 'red', 'white'); standing(k, 10.4, -4.6, .7, 2.6, 'white'); k.lamp(-11, -7, .15, 7, arm=(1, 0)); k.lamp(11, 7, .15, 7, arm=(-1, 0))

@plot(24, 16, 'blue')
def turbine(k):
    """Gas turbine generator: burns fuel gas for power, and its hot exhaust makes steam."""
    y = 1.2; k.box((-1., y, .5), (19., 4.4, .7), 'concrete', CONCRETE, grid=2.); k.box((-8.6, y, 6.), (4.6, 5.4, 4.4), 'white', grid=1.5); [k.beam((-8.6 + a * 2.1, y + b * 2.5, .5), (-8.6 + a * 2.1, y + b * 2.5, 3.9), .26, 'frame') for a in (-1, 1) for b in (-1, 1)]
    for i in range([9, 5, 0][k.lod]): k.box((-8.6, y - 2.78, 4.3 + i * 3.6 / max(1, [9, 5, 1][k.lod] - 1)), (4.2, .3, .08), 'grey', bevel=0)
    k.box((-5.4, y, 5.), (2., 2.6, 2.4), 'casing', CASING); k.box((-4.6, y, 3.8), (1.6, 2.4, 1.4), 'casing', CASING); k.box((-2.6, y, 2.4), (7., 3.4, 3.2), 'blue', bevel=.08, grid=1.2); [k.box((-2.6 + q, y - 1.74, 2.2), (1.2, .06, 2.2), 'white') for q in (-2., 0, 2.)]; k.box((-2.6, y, 4.3), (1.8, 1.8, .7), 'galv', GALV); k.disc((-2.6, y, 4.68), (0, 0, 1), .7, 'black')
    k.lathe([(1.25, 0), (1.25, 1.), (2.1, 3.)], (.9, y, 2.6), (1, 0, 0), 'casing', CASING); k.box((6., y, 4.6), (4.6, 4.2, 7.), 'casing', CASING, grid=.9); [k.beam((6 + q, y - 2.16, 1.1), (6 + q, y - 2.16, 8.1), .18, 'frame', up=(1, 0, 0)) for q in (-2.2, -.7, .7, 2.2)]; k.cyl((4., y, 8.8), (8., y, 8.8), .7, 'alu', CLAD, step=1.); tall_stack(k, 9.8, y, .3, 23, .95, 13); k.box((8.8, y, 4.4), (1.4, 2.4, 3.), 'casing', CASING); run(k, [(5., y, 9.4), (5., y, 10.4), (5., 5.4, 10.4), (5., 5.4, .1)], .24, 'alu')
    k.deck(3.7, y - 3.4, 8.3, y - 2.2, 5.2, rails='swe'); [k.beam((q, y - 3.3, .15), (q, y - 3.3, 5.1), .2, 'frame') for q in (3.8, 8.2)]; k.ladder((7.6, y - 3.55, .15), 5.05, (0, -1, 0)); k.box((-3., -5., .4), (4., 3., .5), 'concrete', CONCRETE); k.box((-3., -5., 1.9), (2.6, 1.8, 2.4), 'grey', bevel=.06); [k.lathe([(.1, 0), (.18, .1), (.1, .2), (.18, .3), (.06, .6)], (-3 + q, -5., 3.1), (0, 0, 1), 'rust') for q in (-.8, 0, .8)]; [k.box((-3 + q, -6.15, 1.9), (.09, .6, 2.), 'grey', bevel=0) for q in np.linspace(-1.1, 1.1, [9, 5, 3][k.lod])]; hut(k, 4.4, -5.1, 6., 3., 2.9, 'blue', 'casing'); run(k, [(-10.8, -3., 0), (-10.8, -3., .8), (-1., -3., .8), (-1., -.6, .8)], .16, 'rail'); station(k, -7.4, -3., .8, (1, 0, 0), .14); k.lamp(-11, -7, .15, 7, arm=(1, 0)); standing(k, -8.8, -5.4, .7, 2.4, 'white')

@plot(16, 8, 'blue')
def plantair(k):
    """Plant air: compressors, twin driers, and receivers for tools and control valves."""
    [k.beam((x, y, .15), (x, y, 4.2), .22, 'frame') for x in (-7, -2.6, 1.8) for y in (-2.2, 2.6)]; k.box((-2.6, .2, 4.35), (9.4, 5.6, .12), 'blue', grid=1.5); [k.box((-7 + i * .62, .2, 4.44), (.07, 5.6, .07), 'blue', bevel=0) for i in range(15 if not k.lod else 0)]
    for x in (-5.2, -1.): k.box((x, .3, 1.35), (3., 2., 2.2), 'white', bevel=.06, grid=1.); k.box((x, -.73, 1.4), (1., .05, 1.6), 'blue'); k.box((x + 1., -.73, 1.8), (.5, .05, .4), 'black', bevel=0); k.box((x, .3, 2.6), (1.4, 1.2, .3), 'galv', GALV); run(k, [(x, 1.3, 1.6), (x, 2.2, 1.6), (x, 2.2, 3.2)], .11, 'blue')
    run(k, [(-5.4, 2.2, 3.2), (3.1, 2.2, 3.2), (3.1, 1.6, 3.2)], .13, 'blue', caps=True); [(k.cyl((x, 1.4, .6), (x, 1.4, 2.8), .32, 'blue'), k.lathe(k.head(.32), (x, 1.4, 2.8), (0, 0, 1), 'blue')) for x in (2.8, 3.6)]; k.box((3.2, 1.4, .4), (1.6, .9, .4), 'dark'); [standing(k, x, .9, .8, 3.2, 'white', legs=.8) for x in (5.2,)]; run(k, [(3.6, 1.4, 3.), (3.6, 1.4, 3.6), (4.4, .9, 3.6)], .1, 'blue'); run(k, [(5.2, .9, 4.6), (5.2, .9, 5.4), (6.9, .9, 5.4), (6.9, .9, 0)], .13, 'blue'); cabinet(k, 6.4, -1.8); cabinet(k, 5.2, -1.8); k.lamp(-7.1, -3, .15, 6, arm=(1, 0))

@plot(16, 16, 'white')
def nitrogen(k):
    """Nitrogen plant: a cold box makes it, and a cryogenic tank with vaporizers holds the reserve."""
    k.box((-4.6, 3.4, 9.2), (3.4, 3.4, 18), 'white', bevel=.05, grid=2.); k.ladder((-4.6, 1.55, .15), 18, (0, -1, 0)); k.rail([(-6.2, 1.8, 18.2), (-3, 1.8, 18.2), (-3, 5., 18.2), (-6.2, 5., 18.2)], closed=True); [k.box((-4.6, 3.4, z), (3.5, 3.5, .5), 'blue') for z in (16.6,)]
    k.lathe([(0, 0)] + [(1.5 * math.sin(t), 1.2 - 1.2 * math.cos(t)) for t in np.linspace(.4, 1.57, 4)] + [(1.5, 1.2 + 9 * i / 4) for i in range(1, 5)] + [(1.5 * math.cos(t), 10.2 + 1.1 * math.sin(t)) for t in np.linspace(.3, 1.57, 5)], (1.6, 3.8, 1.3), (0, 0, 1), 'white', seg=[44, 24, 14][k.lod]); [k.beam(V(1.6, 3.8, .15) + polar(1.35, a), V(1.6, 3.8, 3.) + polar(1.35, a), .28, 'white') for a in (45, 135, 225, 315)]; k.lathe([(1.51, -.5), (1.53, -.5), (1.53, .5), (1.51, .5)], (1.6, 3.8, 9.6), (0, 0, 1), 'blue')
    for x in (4.6, 6.2):  # finned vaporizers
        for y in np.linspace(2., 5.6, 4 if k.lod < 2 else 2): [k.box((x, y, 2.9), a, 'alu', CLEAN, bevel=0) for a in ((.75, .04, 4.8), (.04, .75, 4.8))]
        k.pipe([(x, 1.8, 5.5), (x, 5.8, 5.5)], .06, 'galv', GALV, caps=True)
    run(k, [(3., 3.8, 1.9), (3.7, 3.8, 1.9), (3.7, 1.4, .8), (6.2, 1.4, .8), (6.2, 1.9, .8)], .07, 'galv', bend=.15); run(k, [(6.2, 5.8, 5.5), (7.1, 5.8, 5.5), (7.1, 5.8, 0)], .1, 'galv')
    k.box((-3.4, -3.8, 1.5), (5.6, 2.6, 2.6), 'white', bevel=.06, grid=1.2); k.box((-3.4, -5.13, 1.5), (4.6, .06, 1.8), 'blue'); [standing(k, x, -3.6, .75, 3., 'white', legs=.8) for x in (1.2, 3.2)]; run(k, [(-.6, -3.6, 2.), (.45, -3.6, 2.)], .13, 'galv'); run(k, [(1.95, -3.6, 2.), (2.45, -3.6, 2.)], .13, 'galv'); run(k, [(3.2, -3.6, 4.4), (3.2, -3.6, 5.2), (3.2, -.6, 5.2), (-4.6, -.6, 5.2), (-4.6, 1.8, 5.2)], .16, 'galv'); post(k, 0, -.6, 5.); cabinet(k, 5.8, -5.4); k.lamp(7, -7, .15, 7, arm=(-1, 0)); run(k, [(-6.8, 3.4, 0), (-6.8, 3.4, 2.4), (-6.2, 3.4, 2.4)], .14, 'galv')

@plot(16, 16, 'blue')
def demin(k):
    """Water treatment: resin beds take the minerals out so boilers do not scale up."""
    for i, x in enumerate((-5.6, -2.8, 0.)):
        standing(k, x, 3.6, 1.1, 2.8, ('blue', 'green', 'blue')[i], legs=1.); run(k, [(x, 3.6, 4.4), (x, 3.6, 5.), (x, 1.6, 5.), (x, 1.6, 1.)], .13, 'green'); [k.valve((x, 1.6, z), (0, 0, 1), .12, up=(0, -1, 0)) for z in (1.6, 2.7, 3.8)]
    run(k, [(-6.9, 1.6, 0), (-6.9, 1.6, 1.), (1.2, 1.6, 1.), (1.2, 1.6, .1)], .17, 'green'); tankette(k, 4.4, 3.4, 2.4, 6., 'white', 'blue'); bund(k, -6.8, -6.6, -1., -1.2, .6); [tankette(k, x, -3., 1., 2.6, c) for x, c in ((-5.4, 'white'), (-2.6, 'rail'))]; [k.pump(x, -5.4, 90, .5, 'blue', lift=1.) for x in (-5.4, -2.6)]
    k.box((3.4, -3.2, .4), (6., 2., .3), 'dark'); [k.cyl((.7, -3.2 + a, .9 + b * .45), (6.1, -3.2 + a, .9 + b * .45), .17, 'white') for a in (-.6, 0, .6) for b in range(4)]; [k.beam((x, -2.2, .4), (x, -2.2, 2.8), .12, 'blue') for x in (1, 3.4, 5.8)]; [k.beam((x, -4.2, .4), (x, -4.2, 2.8), .12, 'blue') for x in (1, 3.4, 5.8)]; cabinet(k, 6.6, -5.8); run(k, [(6.1, -3.2, 1.4), (6.9, -3.2, 1.4), (6.9, -3.2, 0)], .12, 'green'); k.lamp(-7, 7, .15, 7, arm=(1, 0)); shower(k, .2, -5.6); k.pump(4.4, -.4, 0, .7, 'blue', lift=1.4)

@plot(16, 8, 'blue')
def deaerator(k):
    """Deaerator: steam strips air from boiler water. It stands high so the pumps below never run dry."""
    frame(k, -5.8, -1.4, 4.2, 2.4, (6.,), 2); k.drum((-.8, .5, 8.), 8.8, 1.2, 'alu', CLAD, z0=6.); k.lathe([(.8, 0), (.8, 1.6), (.6, 1.95), (0, 2.1)], (-1.8, .5, 9.), (0, 0, 1), 'alu', CLAD); run(k, [(-1.8, .5, 11.), (-1.8, .5, 12.2)], .1, 'galv', caps=True); reliefs(k, 1.8, .5, 9.2, .01, (0,)); k.ladder((-5.95, .4, .15), 5.85, (-1, 0, 0))
    pumpset(k, (-3.6, -.8, 2.), -1.7, .8, 2.5); run(k, [(-.8, .5, 6.8), (-.8, .5, 3.4), (-.8, -.18, 2.7)], .2, 'alu', bend=.3); run(k, [(2.3, -1.01, 2.5), (6.6, -1.01, 2.5), (6.6, -1.01, 0)], .16, 'alu'); run(k, [(5.6, 2.9, 0), (5.6, 2.9, 10.), (-1.2, 2.9, 10.), (-1.2, 1.1, 10.)], .17, 'green'); run(k, [(6.8, 1.6, 0), (6.8, 1.6, 8.), (3.3, .5, 8.)], .2, 'alu'); cabinet(k, 6.2, -2.8); k.lamp(-7.2, -3, .15, 6, arm=(1, 0))

@plot(24, 16, 'green')
def oilwater(k):
    """Oil-water separator: oil floats off the plant's waste water in long, quiet channels."""
    x0, x1 = -9.6, 5.8; k.box(((x0 + x1) / 2, 1.6, .35), (x1 - x0, 9.6, .5), 'concrete', CONCRETE, grid=2.)
    for y in (-3., 0.1, 3.1, 6.2): k.box(((x0 + x1) / 2, y, 1.5), (x1 - x0 + .4, .35, 2.4), 'concrete', CONCRETE, grid=2.)
    for x in (x0, x1): k.box((x, 1.6, 1.5), (.35, 9.6, 2.4), 'concrete', CONCRETE, grid=2.)
    for i, y in enumerate((-1.45, 1.6, 4.65)):
        k.box(((x0 + x1) / 2, y, 2.1), (x1 - x0 - .4, 2.7, .08), ('#26302c', '#1f2622', '#2b3a34')[i], GLASS, bevel=0); k.cyl((x1 - 2.4, y - 1.35, 2.3), (x1 - 2.4, y + 1.35, 2.3), .2, 'green')
        for x in np.linspace(x0 + 1.4, x1 - 3.4, [10, 6, 4][k.lod]): k.box((x, y, 2.18), (.12, 2.5, .2), '#7b5b38', bevel=0)
        for s in (-1, 1): k.tube([(x0 + 1., y + s * 1.28, 2.25), (x1 - 3., y + s * 1.28, 2.25)], .04, 'dark'); [k.lathe([(.3, -.05), (.3, .05)], (x, y + s * 1.28, 2.25), (0, 1, 0), 'dark') for x in (x0 + 1., x1 - 3.)]
        k.box((x0 + .3, y, 3.), (.7, .6, .6), 'blue'); k.box((x0 + .3, y, 2.7), (1.1, 1., .1), 'galv', DECK, bevel=0)
    k.deck(-2.4, -3.2, -1.4, 6.4, 2.85, rails='we'); k.stairs((-1.9, -6.2, .15), (-1.9, -3.2, 2.85)); k.rail([(x0, -3., 2.7), (-2.6, -3., 2.7)]); k.rail([(-1.2, -3., 2.7), (x1, -3., 2.7), (x1, 6.2, 2.7), (x0, 6.2, 2.7), (x0, -3., 2.7)])
    vessel(k, 9., 3.6, 1.9, 4.6, .85, 'white', yaw=90, boot=False); pumpset(k, (7.4, 9.4), -4.6, .8, 2.5); run(k, [(7.1, -3.08, 2.5), (5.8, -3.08, 2.5), (5.8, -3.08, .1)], .15); run(k, [(9.7, -3.91, 2.5), (10.9, -3.91, 2.5), (10.9, -3.91, 0)], .14); run(k, [(x1 - 2.4, 6., 2.3), (x1 - 2.4, 6.9, 2.3), (9., 6.9, 2.3), (9., 6.9, 3.2), (9., 4.6, 3.2), (9., 4.6, 2.7)], .15, 'green', bend=.3); run(k, [(-11, 1.6, 0), (-11, 1.6, 1.4), (-9.7, 1.6, 1.4)], .4, 'green', bend=.6); k.lamp(-11, -7, .15, 7, arm=(1, 0)); k.lamp(11, 7, .15, 7, arm=(-1, 0)); hut(k, -7., -5.4, 4., 2.2, 2.6, 'green', 'white')

@plot(16, 8, 'rail')
def slops(k):
    """Slop drum: collects drains and off-spec oil so it can be run through the plant again."""
    k.box((-1.4, .6, .1), (11.4, 4., .14), 'dark', bevel=0); bund(k, -7., -1.8, 4.2, 2.9, .7); vessel(k, -1.6, .7, 2.1, 8.4, 1.2, 'steel', nozzles=(-.3, .05), boot=False); run(k, [(-4.1, .7, 3.2), (-4.1, .7, 4.2), (-4.1, 3.2, 4.2), (6.8, 3.2, 4.2), (6.8, 3.2, 0)], .16); [post(k, x, 3.2, 4.02) for x in (-2, 3.6)]
    pumpset(k, (5.4, 6.8), -1.8, .7, 2.4); run(k, [(5.1, -.47, 2.4), (4.6, -.47, 2.4), (4.6, .7, 1.4), (2.4, .7, 1.4)], .14, bend=.25); run(k, [(-6.6, -2.6, 0), (-6.6, -2.6, .7), (3.6, -2.6, .7), (3.6, -2.6, 0)], .14); sleepers(k, [(-4, -2.6), (0, -2.6)], .56); k.lamp(-7.1, 3, .15, 6, arm=(1, 0)); stand(k, 1.6, -3.1)

# ---- rows of the same thing ---------------------------------------------------------
@plot(16, 8)
def pumprow(k):
    """Row of transfer pumps with their headers and a valve at every branch."""
    xs = (-5.6, -2.9, -.2, 2.5, 5.2); s = .95; ys, yd = pumpset(k, xs, -1.3, s, 2.6); run(k, [(-5.8, ys, 2.6), (-6.95, ys, 2.6), (-6.95, ys, 0)], .22); run(k, [(5.4, yd, 2.6), (6.9, yd, 2.6), (6.9, yd, 0)], .2); run(k, [(-6.9, 2.4, 0), (-6.9, 2.4, 3.4), (6.9, 2.4, 3.4), (6.9, 2.4, 0)], .18, 'alu'); run(k, [(-6.2, 2.9, 0), (-6.2, 2.9, 3.4), (6.2, 2.9, 3.4), (6.2, 2.9, 0)], .14, 'green')
    for x in (-4.3, 1.1, 5.9): k.beam((x, 2.65, .15), (x, 2.65, 3.1), .2, 'frame'); k.beam((x, 2.1, 3.12), (x, 3.2, 3.12), .18, 'frame')
    [stand(k, x + 1.35, -2.8) for x in xs[:4:2]]; drain(k, -6, -3.2, 6, -3.2); k.lamp(7.1, -3, .15, 6, arm=(-1, 0))

@plot(16, 8, 'red')
def charge(k):
    """Main charge pumps: three big machines under a roof, one always on standby."""
    [k.beam((x, y, .15), (x, y, 5.2), .28, 'frame') for x in (-6.6, 0, 6.6) for y in (-.2, 3.)]; k.box((0, 1.4, 5.35), (14.2, 4., .12), 'red', grid=1.6); [k.box((-7 + i * .7, 1.4, 5.45), (.08, 4., .07), 'red', bevel=0) for i in range(21 if not k.lod else 0)]; k.beam((-6.6, .4, 5.), (6.6, .4, 5.), .3, 'rail'); k.box((2.4, .4, 4.55), (.6, .5, .6), 'rail')
    ys, yd = pumpset(k, (-4.4, 0, 4.4), -.7, 1.3, 3.2, ('blue', 'blue', 'green')); run(k, [(-4.7, ys, 3.2), (-7., ys, 3.2), (-7., ys, 0)], .28, 'alu'); run(k, [(4.7, yd, 3.2), (7., yd, 3.2), (7., yd, 0)], .24, 'alu'); [cabinet(k, x, -3, .8, .5) for x in (-2.2, 2.2)]; k.lamp(-7.2, -3.1, .15, 6, arm=(1, 0))

@plot(16, 8, 'green')
def exbank(k):
    """Bank of heat exchangers: hot products warm the cold feed, which saves fuel."""
    for i, x in enumerate((-5.6, -2.8, 0., 2.8, 5.6)):
        c = ('green', 'casing', 'green', 'green', 'casing')[i]; L, r = 5.4, .56; k.exchanger((x, -.4, 1.6), L, r, -90, c); k.exchanger((x, -.4, 3.2), L, r, -90, c, stack=True); f, b = -.4 - L * .37, -.4 + L * .38
        run(k, [(x, f, 3.6), (x, f, 4.9), (x, 2.7, 4.9)], .15, 'alu'); run(k, [(x, b, 3.6), (x, b, 4.3), (x, 3.3, 4.3)], .15, 'alu')
    run(k, [(-7, 2.7, 0), (-7, 2.7, 4.9), (5.8, 2.7, 4.9)], .24, 'alu', caps=True); run(k, [(-5.8, 3.3, 4.3), (7, 3.3, 4.3), (7, 3.3, 0)], .22, 'alu', caps=True); [k.beam((x, 3., .15), (x, 3., 4.6), .2, 'frame') for x in (-4.2, 1.4, 6.4)]; k.lamp(7.1, -3, .15, 6, arm=(-1, 0)); stand(k, -7, -2.6)

@plot(24, 8, 'grey')
def finbank(k):
    """Bank of air coolers: big fans cool product where water is scarce."""
    g = finfans(k, -10., 4., .7, 5.2, 5.6, (3, 2), fans=1)
    for (i, o), xa, xb in ((g[0], -11, .6), (g[1], 11., 1.4)): run(k, [tuple(i), (i[0], -3.1, i[2]), (xa, -3.1, i[2]), (xa, -3.1, 0)], .24, 'alu'); run(k, [tuple(o), (o[0], 3.35, o[2]), (xa, 3.35, o[2]), (xa, 3.35, 0)], .18, 'alu')
    [k.pump(x, -.4, 90, .7, c, lift=1.4) for x, c in ((-6, 'blue'), (-4, 'green'), (5, 'blue'))]; standing(k, 1.4, .8, .7, 2.2, 'white', legs=.7)

@plot(16, 8, 'rail')
def manifold(k):
    """Valve manifold: every tank can be lined up to every pump."""
    X, Y = np.linspace(-5.4, 5.4, 7), (-1.8, -.4, 1., 2.4); c = ('steel', 'rail', 'green', 'alu')
    for i, y in enumerate(Y): run(k, [(-7, y, 0), (-7, y, .9), (7, y, .9), (7, y, 0)], .2, c[i]); sleepers(k, [(x, y) for x in X[::2] + .9 if x < 6.6], .7)
    for j, x in enumerate(X):
        run(k, [(x, -2.9, 0), (x, -2.9, 1.9), (x, 3.1, 1.9), (x, 3.1, 0)], .15, 'steel')
        for i, y in enumerate(Y): run(k, [(x, y, .9), (x, y, 1.9)], .13, 'steel'); k.valve((x, y, 1.42), (0, 0, 1), .13, up=(0, -1, 0)) if (i + j) % 2 == 0 or k.lod < 2 else None
    k.lamp(-7.2, 3.1, .15, 6, arm=(1, 0))

@plot(16, 16, 'red')
def hotoil(k):
    """Hot oil heater: a small furnace that heats distant equipment through a loop of hot oil."""
    furnace(k, -3.2, 2.2, 5., 6.4, 5., 19, conv=1.8); frame(k, 1.8, 3., 6.8, 6.2, (4.6,), 1); k.drum((4.3, 4.6, 6.3), 4., .85, 'alu', CLAD, z0=4.6); k.ladder((6.95, 4.6, .15), 4.45, (1, 0, 0))
    pumpset(k, (3., 5.), -3.2, .85, 2.5); run(k, [(4.3, 4.6, 5.5), (4.3, 4.6, 3.8), (4.3, .6, 3.8), (4.3, -1.58, 2.7)], .18, 'alu', bend=.4); run(k, [(2.7, -2.47, 2.5), (.6, -2.47, 2.5), (.6, .4, 2.5), (.6, .4, 9.), (-.4, 1., 9.)], .18, 'alu'); run(k, [(-6., 2.2, 5.2), (-7., 2.2, 5.2), (-7., 2.2, 0)], .18, 'alu'); run(k, [(5.3, -1.58, 2.5), (7., -1.58, 2.5), (7., -1.58, 0)], .17, 'alu'); standing(k, -5.6, -5.2, .6, 1.8, 'rail'); cabinet(k, 2., -6.2); k.lamp(7, -7, .15, 7, arm=(-1, 0)); monitor(k, -1., -6.6, 90)

@plot(16, 8)
def mcc(k):
    """Motor control building: the switches for every pump and fan nearby, raised on legs over its cables."""
    x, y, w, d, z = -.6, .7, 11.5, 4.2, 1.5; [k.box((x + a * w / 2.2, y + b * 1.6, .75), (.4, .4, 1.3), 'concrete', CONCRETE) for a in (-1, -.33, .33, 1) for b in (-1, 1)]; k.box((x, y, z + 1.7), (w, d, 3.2), 'casing', bevel=.04, grid=1.5); k.box((x, y, z + 3.38), (w + .4, d + .4, .18), 'blue', grid=2.); k.box((x, y, z + .05), (w + .1, d + .1, .3), 'blue')
    for q in (-3., 0., 3.): p = V(x + q, y, z + 4.05); k.box(p, (1.8, 1.4, 1.1), 'galv', GALV); k.cyl(p + V(0, 0, .55), p + V(0, 0, .65), .5, 'dark')
    k.box((x + 4., y - d / 2 - .03, z + 1.25), (1.1, .08, 2.2), 'blue'); k.deck(x + 3., y - d / 2 - 1.3, x + 5., y - d / 2 - .04, z + .1, rails='se'); k.stairs((x + .6, y - d / 2 - .67, .15), (x + 3., y - d / 2 - .67, z + .1)); k.box((x - 3., y - d / 2 - .04, z + 1.9), (.6, .04, .6), 'rail', bevel=0)
    tray(k, x - 5.6, 7.2, 3.1, 3.4); [k.beam((q, 3.1, .15), (q, 3.1, 3.35), .18, 'frame') for q in (-5, -1, 3, 6.9)]; [k.tube([(7.1, 3.1 + q, 3.45), (7.15, 3.1 + q, .05)], .05, 'black', seg=6) for q in (-.15, .05)]; k.box((6.4, -.4, 1.), (1.3, 1.6, 1.7), 'grey', bevel=.05); k.lamp(-7.2, -3, .15, 6, arm=(1, 0))

@plot(8, 8)
def loop(k):
    """Pipe sleepers with expansion loops, which let hot lines grow without bending anything."""
    for i, (y, r, c) in enumerate(((-2.6, .24, 'alu'), (-1.7, .16, 'steel'), (-.9, .2, 'alu'), (-.2, .13, 'green'))): a = 2. - i * .38; Y = 2.9 - i * .72; run(k, [(-3.1 - (i % 2) * .0, y, 0), (-3.1, y, .95), (-a, y, .95), (-a, Y, 1.7), (a, Y, 1.7), (a, y, .95), (3.1, y, .95), (3.1, y, 0)], r, c, bend=r * 2)
    [k.box((x, -1.4, .4), (.35, 3.4, .5), 'concrete', CONCRETE) for x in (-2.5, 2.5)]; k.beam((-1.9, 1.9, 1.35), (1.9, 1.9, 1.35), .2, 'frame'); [k.beam((x, 1.9, .15), (x, 1.9, 1.3), .2, 'frame') for x in (-1.8, 1.8)]; bollard(k, -3.2, -3.2); bollard(k, 3.2, -3.2)
