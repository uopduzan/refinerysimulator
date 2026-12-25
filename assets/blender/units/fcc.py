"""Cat cracker, 48 x 40 m.

Flow: gas oil enters west, is preheated against slurry, and is sprayed into the foot of the riser. There it meets
glowing catalyst from the regenerator and cracks on the way up. The reactor separates the two: vapour goes to the main
fractionator, spent catalyst slides back to the regenerator, where air from the blower burns the coke off. Flue gas
leaves through the dust separator and the waste-heat boiler to the stack. Everything that carries hot catalyst or
flue gas is burnt orange, so the loop can be followed from above.
"""
import math
import numpy as np
from kit import V, basis, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, GALV, DECK
from .common import *

EMBER = '#b4623a'                 # the hot catalyst loop
RG = V(-10.8, 1., 0); RR = 5.4    # regenerator centre and radius
RX = V(.6, 3., 0)                 # reactor and its structure
RS = V(-1.6, -2.4, 0)             # riser
FR = V(11.4, 3., 0)               # main fractionator
FLOORS = (6.6, 13.2, 19.8, 26.4)  # reactor structure
RACK_Y, RACK_Z = -8., 5.2


# ---- parts used only here --------------------------------------------------
def lean(k):
    """This unit has three times the parts of the others, so small things are drawn with fewer sides here."""
    seg, rail, lathe, torus, tube, cyl, beam, flange = k.seg, k.rail, k.lathe, k.torus, k.tube, k.cyl, k.beam, k.flange; shell = k.shell
    k.seg = lambda r, lo=6, hi=72: max(4 if k.lod else 5, round(seg(r, lo, hi) * .78)) if r < .3 else round(seg(r, lo, hi) * (1.3 if 1.5 < r < 2.2 and not k.lod else 1))
    def bolts(c, axis, R, n, r=.045, h=.09, color='galv'):
        if R > .55 and not k.lod: d = unit(V(*axis)); u, w = basis(d); m = 8 if R < 1.2 else 12; [lathe([(r * 1.15, 0), (r * 1.15, h), (0, h)], V(*c) + (u * math.cos(t) + w * math.sin(t)) * R, d, color, GALV, 4) for t in (2 * math.pi * (i + .5) / m for i in range(m))]
    def curved(pts, closed=False, **q):  # round platforms keep every other rail point
        pts = [V(*p) for p in pts]; rail(pts[:-1:2] + [pts[-1]] if len(pts) > 6 else pts, closed, **{**q, 'kick': len(pts) < 5 and q.get('kick', True)})
    def pipes(pts, r, color, cls=PAINT, bend=None, seg=None, step=0., **q):
        if r < (0, .09, .15)[k.lod] and color != 'rail': return
        tube(pts, r, color, cls, 0. if color == 'rail' and bend == .05 else bend, 4 if color == 'rail' and seg == 5 else seg, step=7. if step == 4. and r < .35 else step, **q)
    def rods(a, b, r, color, cls=PAINT, r2=None, seg=None, caps=True, step=0., **q):
        if r < [0, .03, .13][k.lod] and color != 'rail': return
        cyl(a, b, r, color, cls, r2, 3 if color == 'rail' and not caps else seg, caps, 2.6 if step == 1.3 else step, **q)
    def rings(c, axis, R, r, color, cls=PAINT, seg=None, side=5, **q):
        if k.lod == 2 and color == 'rail' or k.lod and R < .35: return
        torus(c, axis, R, r, color, cls, 7 if seg == 13 else seg, 3 if side == 4 else side, **q)
    def steel(a, b, size=.3, color='frame', kind='H', **q):  # light sections as closed box sections
        if k.lod == 2 and size < .19: return
        l = k.lod; k.lod = 2 if kind == 'H' and size < (.25, .4, 9)[l] else l; beam(a, b, size, color, kind, **q); k.lod = l
    def joints(c, axis, r, *a, **q):
        if k.lod or r >= .24: return flange(c, axis, r, *a, **q) if r > (0, .24, 2)[k.lod] else None
        R = r * 1.55 + .05; t = max(.05, r * .28); lathe([(R, -t), (R, t), (0 if q.get('blind') else r, t)], c, axis, a[0] if a else q.get('color', 'steel'), GALV, 9, .4)  # one collar in place of a bolted pair
    k.shell = lambda *a, **q: shell(*a, **{'step': 2.4, **q}); k.bolts, k.rail, k.tube, k.cyl, k.torus, k.beam, k.flange = bolts, curved, pipes, rods, rings, steel, joints; return k

def trim(k):
    """Drop faces nobody can see: the undersides of everything that stands on the ground."""
    P, N, F = np.concatenate(k.P), np.concatenate(k.N), np.concatenate(k.F); F = F[~((P[F][:, :, 2].max(1) < .3) & (N[F][:, :, 2].max(1) < -.9))]; use, ix = np.unique(F, return_inverse=True)
    k.P, k.N, k.UV, k.COL, k.SURF, k.F = [P[use]], [N[use]], [np.concatenate(k.UV)[use]], [np.concatenate(k.COL)[use]], [np.concatenate(k.SURF)[use]], [ix.reshape(-1, 3)]; return k

def lined(k, pts, r, **q): k.pipe(pts, r, EMBER, CASING, step=2., **q)

def stiffener(k, c, r, axis=(0, 0, 1), color=EMBER, h=.12, out=.16): k.lathe([(r - .02, -h), (r + out, -h), (r + out, h), (r - .02, h)], c, axis, color, CASING)

def bellows(k, c, axis, r, n=5):
    """Expansion joint: thin steel folds between two end rings, held by tie rods."""
    d = unit(V(*axis)); c = V(*c); p = .2; h = n * p / 2; n = n if k.lod == 0 else 2; p = 2 * h / n
    k.lathe([q for i in range(n) for q in ((r + .03, -h + i * p), (r + .2, -h + (i + .5) * p))] + [(r + .03, h)], c, d, 'steel', GALV, crease=5)
    for s in (-1, 1): k.lathe([(r, -.06), (r + .32, -.06), (r + .32, .06), (r, .06), (r, -.06)], c + d * s * (h + .08), d, 'dark')
    if k.lod < 2:
        u, w = basis(d)
        for i in range(4): e = (u * math.cos(i * math.pi / 2 + .6) + w * math.sin(i * math.pi / 2 + .6)) * (r + .26); k.cyl(c + e - d * (h + .25), c + e + d * (h + .25), .035, 'galv', GALV, seg=6)

def slide_valve(k, c, axis, r, out):
    """Catalyst slide valve: flanged body, side bonnet, yoke, hydraulic cylinder, and handwheel."""
    c = V(*c); d = unit(V(*axis)); o = V(*out); o = unit(o - d * float(o @ d)); s = np.cross(d, o); l = r * 1.7; ax = np.array([o, d, s])
    k.lathe([(r, -l), (r * 1.5, -l), (r * 1.5, -l + .2), (r * 1.12, -l + .26), (r * 1.4, -l * .5), (r * 1.4, l * .5), (r * 1.12, l - .26), (r * 1.5, l - .2), (r * 1.5, l), (r, l)], c, d, EMBER, CASING, wear=.2)
    for e in (-1, 1): k.bolts(c + d * e * (l - .2 if e < 0 else l), d * e, r * 1.32, 14, .05, .09)
    k.box(c + o * r * 1.5, (r * 1.1, r * .8, r * 2.), 'grey', axes=ax, bevel=.05); k.box(c + o * r * 2.1, (.16, r * 1.1, r * 2.3), 'dark', axes=ax)
    for e in (-1, 1): k.cyl(c + o * r * 2.1 + s * e * r * .5, c + o * (r * 2.1 + .95) + s * e * r * .5, .05, 'galv', GALV, seg=7)
    k.cyl(c + o * r * 2.1, c + o * (r * 2.1 + 1.), .07, 'steel', GALV, seg=8); q = c + o * (r * 2.1 + .95); k.box(q, (.12, r * .9, r * 1.4), 'dark', axes=ax); k.cyl(q, q + o * 1.25, .24, 'blue'); k.lathe([(.24, -.05), (.3, -.05), (.3, .05), (.24, .05)], q + o * 1.2, o, 'dark'); k.cyl(q + o * 1.25, q + o * 1.55, .05, 'galv', GALV, seg=6); k.torus(q + o * 1.5, o, .3, .035, 'red', seg=12, side=4)
    if k.lod < 2:
        for e in (0, 90): a, b = basis(o); v = (a if e else b) * .3; k.cyl(q + o * 1.5 - v, q + o * 1.5 + v, .02, 'red', seg=4, caps=False)
    k.box(q + o * .5 + V(0, 0, .5), (.7, .4, .3), 'grey', yaw=math.degrees(math.atan2(o[1], o[0])))

def row_line(i, top=False):
    """Centre (y, z) and radius of a line in the pipe rack; must match the rack() call in south()."""
    rs = (.28, .18, .24, .16) if not top else (.16, .24, .18); return RACK_Y - 1.5 + 3. * (i + .7) / (len(rs) + .4), RACK_Z + (1.8 if top else 0) + .17 + rs[i], rs[i]

def tie(k, p, x, i, r, color='alu', cls=CLAD, top=False):
    """Run a line from p up beside the rack, over, and down onto rack line i at x."""
    y, z, rr = row_line(i, top); h = z + .85; p = V(*p); pts = [p] + ([V(p[0], p[1], h)] if abs(p[2] - h) > .1 else []) + ([V(x, p[1], h)] if abs(p[0] - x) > .1 else []) + [V(x, y, h), V(x, y, z)]
    k.pipe(pts, r, color, cls, bend=min(.45, r * 2.4), step=0); k.lathe([(r, 0), (r + .07, 0), (r + .07, .12), (r, .12)], (x, y, z + rr), (0, 0, 1), color, cls)

def station(k, x, y, rows, l=3.4, r=.14):
    """Control valve with block valves and bypass, both ends taken up into the rack."""
    a, b = x - l / 2, x + l / 2; z = 1.05; tie(k, (a, y, z), a, rows[0], r, 'steel', GALV); tie(k, (b, y, z), b, rows[1], r, 'steel', GALV); k.pipe([(a, y, z), (b, y, z)], r, 'steel', GALV); [k.lathe([(0, -r), (r, -r * .4), (r, .02)], (q, y, z), (0, 0, 1), 'steel', GALV) for q in (a, b)]
    k.control_valve((x, y, z), (1, 0, 0), r); [k.valve((q, y, z), (1, 0, 0), r * .95) for q in (x - l * .25, x + l * .25)]; k.pipe([(a + .35, y, z), (a + .35, y - .55, z), (b - .35, y - .55, z), (b - .35, y, z)], r * .75, 'steel', GALV, bend=.22); k.valve((x, y - .55, z), (1, 0, 0), r * .75)
    for q in (a + .15, b - .15): k.beam((q, y, .15), (q, y, z - r), .12, 'dark', 'L')

def footing(k, x, y, s=.95): k.box((x, y, .35), (s, s, .45), 'concrete', CONCRETE, bevel=0)


# ---- the catalyst loop -----------------------------------------------------
def regenerator(k):
    k.tag = 'regenerator'; z0 = 7.6; n = [7, 4, 2][k.lod]; sg = [72, 36, 20][k.lod]
    for i in range(12): a = 15 + 30 * i; p = RG + polar(RR - .35, a); k.beam(p + V(0, 0, .15), p + V(0, 0, z0 + .9), .46, 'frame', up=polar(1, a)); footing(k, p[0], p[1]); k.lathe([(.0, 0), (.42, 0), (.42, 2.2), (0, 2.2)], p + V(0, 0, .5), (0, 0, 1), 'concrete', CONCRETE, seg=[10, 6, 4][k.lod])
    for i in range(12):
        a, b = RG + polar(RR - .35, 15 + 30 * i), RG + polar(RR - .35, 45 + 30 * i)
        if i not in (8, 9): k.beam(a + V(0, 0, 4.6), b + V(0, 0, 4.6), .22, 'frame')
        if i % 3 == 1 and i != 8: k.beam(a + V(0, 0, 4.7), b + V(0, 0, z0), .14, 'frame', 'L'); k.beam(b + V(0, 0, 4.7), a + V(0, 0, z0), .14, 'frame', 'L')
    top = 13.6; prof = [(.95, -3.9), (.95, -3.1), (RR * .8, -.3), (RR, .6)] + [(RR, .6 + 13 * i / n) for i in range(1, n + 1)] + [(RR * math.cos(t), top + RR * .6 * math.sin(t)) for t in np.linspace(0, 1.34, [10, 6, 4][k.lod])]; k.lathe(prof, RG + V(0, 0, z0), (0, 0, 1), 'casing', CASING, seg=sg)
    for q in (.7, 4.2, 9.4, 13.4): k.lathe([(RR, -.16), (RR + .24, -.16), (RR + .24, .16), (RR, .16)], RG + V(0, 0, z0 + q), (0, 0, 1), 'frame', seg=sg)
    k.lathe([(RR + .015, -.5), (RR + .03, -.5), (RR + .03, .5), (RR + .015, .5)], RG + V(0, 0, z0 + 11.6), (0, 0, 1), EMBER, seg=sg)  # colour band
    core(k, 4.7, 13, tuple(RG + V(0, 0, z0 + 7)), '#ff4a1f', '#ffb24a')
    # platforms: the east side stays open for the two catalyst lines
    lv, arcs, w = (8.9, FLOORS[1], 20.4), ((-205, -62), (-205, 2), (-230, 60)), 1.8
    for i, z in enumerate(lv):
        k.ring_deck(RG + V(0, 0, z), RR + .26, RR + w, *arcs[i], gaps=((-14, 3),) if i == 1 else ())
        for a in ((-150, -100), (-165, -52), (-150, -20))[i]: k.manway(RG + V(0, 0, z + 1.15) + polar(RR, a), polar(1, a), .5)
        lo = lv[i - 1] if i else .3; t = (-116, -84, -124)[i]; k.ladder(RG + V(0, 0, lo) + polar(RR + 1.05, t), z - lo, polar(1, t))
    k.deck(RG[0] + RR + w - .12, -.7, RX[0] - 3.7 + .1, .9, FLOORS[1], rails='ns', beams=False)  # bridge to the reactor structure
    for z, m in ((10.3, 9), (17.2, 7)):  # torch oil, instrument, and sample nozzles
        for i in range(m):
            a = -200 + 190 * i / (m - 1)
            if all(abs(a - q) > 7 for q in (-150, -100, -165, -52)): k.nozzle(RG + V(0, 0, z) + polar(RR, a), polar(1, a), .1, .42, blind=True, color=EMBER)
    for a in (-138, -40): k.tube([RG + polar(RR + .14, a, 9.4), RG + polar(RR + .14, a, 20)], .05, 'galv', GALV, seg=6)
    for a in (-178, -70):  # level bridles
        p = RG + polar(RR + .5, a, 14.6); k.cyl(p, p + V(0, 0, 3), .11, 'steel', GALV); [k.tube([p + V(0, 0, h), RG + polar(RR - .1, a, 14.6 + h)], .05, 'steel', GALV, seg=6) for h in (.2, 2.8)]; k.box(p + V(.18, 0, 1.5), (.1, .1, 2.2), 'dark')
    zr = z0 + top + RR * .56; k.ring_deck(RG + V(0, 0, zr - .55), 1.9, 4.3, -230, 130, brackets=False, gaps=((-103, -77),)); k.ladder(RG + V(0, 0, lv[2]) + polar(4.72, -90), zr - lv[2] - .55, polar(1, -90))
    for a in (-160, -125, -55, -15, 20): p = RG + polar(3.2, a, z0 + top + RR * .6 * .8 - .2); k.nozzle(p, (0, 0, 1), .22, .95, blind=True, color=EMBER)  # cyclone hatches
    for i in range([24, 12, 6][k.lod]): a = 360 * (i + .5) / [24, 12, 6][k.lod]; p = RG + polar(3.4, a, zr - 1.1); k.cyl(p, p + V(0, 0, .55), .07, 'dark', seg=4, caps=False)

def flue_gas(k):
    k.tag = 'flue gas'; zr = 24.1; sx, sy = -11.2, 9.9; bx, by = -11.8, 16.
    lined(k, [RG + V(0, 0, zr - .4), RG + V(0, 0, zr + 3.1), (sx, sy, zr + 3.1), (sx, sy, 20)], 1.05, bend=1.9, flanges=(.07,)); [stiffener(k, RG + (V(sx, sy, 0) - RG) * f + V(0, 0, zr + 3.1), 1.05, V(sx, sy, 0) - RG) for f in (.32, .5, .68)]; bellows(k, (sx, sy, zr + .2), (0, 0, 1), 1.05)
    # dust separator on its own legs
    k.lathe([(.42, -11.4), (.42, -10.4)] + [(2., -5.7 + 5.6 * i / 4) for i in range(5)] + [(2., .1), (1.6, .75), (1.05, 1.), (0, 1.05)], (sx, sy, 20), (0, 0, 1), EMBER, CASING); [stiffener(k, (sx, sy, z), 2., color='frame') for z in (19.4, 16.9, 14.6)]
    for a in (-1, 1):
        for b in (-1, 1): k.beam((sx + a * 1.9, sy + b * 1.9, .15), (sx + a * 1.9, sy + b * 1.9, 14.5), .32, 'frame'); footing(k, sx + a * 1.9, sy + b * 1.9, .8)
        for z in (5., 9.8, 14.4): k.beam((sx + a * 1.9, sy - 1.9, z), (sx + a * 1.9, sy + 1.9, z), .26, 'frame'); k.beam((sx - 1.9, sy + a * 1.9, z), (sx + 1.9, sy + a * 1.9, z), .26, 'frame')
        k.beam((sx + a * 1.9, sy - 1.9, .4), (sx + a * 1.9, sy + 1.9, 4.9), .14, 'frame', 'L')
    k.valve((sx, sy, 8.1), (0, 0, 1), .4, up=(1, 0, 0)); k.lathe([(0, .15), (.3, .15), (.3, 2.6), (.95, 4.), (.95, 6.9), (.42, 7.6)], (sx, sy, 0), (0, 0, 1), 'casing', CASING); k.ring_deck((sx, sy, 17), 2.1, 3.4, 110, 330); k.ladder(V(sx, sy, .3) + polar(2.75, 178), 16.7, polar(1, 178))
    lined(k, [(sx, sy + 1.6, 18.2), (sx, 15.2, 18.2), (sx, 15.2, 11)], .95, bend=1.7, flanges=(.18,)); bellows(k, (sx, 15.2, 14.4), (0, 0, 1), .95)
    # waste-heat boiler: ribbed casing, inlet hood, steam drum, feed pipes
    k.tag = 'waste-heat boiler'; w, d, z0, z1 = 8.2, 6., 1., 9.4; k.box((bx, by, .6), (w - .5, d - .5, .95), 'concrete', CONCRETE); k.box((bx, by, (z0 + z1) / 2), (w, d, z1 - z0), 'casing', CASING, grid=.9)
    for i in range(7): x = bx - w / 2 + w * i / 6; [k.beam((x, by + s * (d / 2 + .09), z0), (x, by + s * (d / 2 + .09), z1), .2, 'frame', up=(1, 0, 0)) for s in (-1, 1)]
    for i in range(5): y = by - d / 2 + d * i / 4; [k.beam((bx + s * (w / 2 + .09), y, z0), (bx + s * (w / 2 + .09), y, z1), .2, 'frame', up=(0, 1, 0)) for s in (-1, 1)]
    for z in (z0, 3.8, 6.6, z1): [k.beam((bx - w / 2 - .1, by + s * (d / 2 + .1), z), (bx + w / 2 + .1, by + s * (d / 2 + .1), z), .2, 'frame') for s in (-1, 1)]; [k.beam((bx + s * (w / 2 + .1), by - d / 2, z), (bx + s * (w / 2 + .1), by + d / 2, z), .2, 'frame') for s in (-1, 1)]
    k.lathe([(2.3, 0), (1.05, 1.5), (1.05, 1.8)], (sx, 15.2, z1), (0, 0, 1), EMBER, CASING); k.drum((bx, 18., 11.3), 8.4, .8, z0=9.5); reliefs(k, bx + 2.4, 18., 12.1, .01, (0,)); core(k, 2.4, 7.4, (bx, by, 5.2), '#ff8a3a', '#7fb8d6')
    for i in range(6): k.pipe([(bx - 3.2 + 1.28 * i, 18.3, 10.8), (bx - 3.2 + 1.28 * i, 19.25, 10.4), (bx - 3.2 + 1.28 * i, 19.25, 2), (bx - 3.2 + 1.28 * i, 18.8, 1.6)], .13, 'steel', GALV, bend=.3)
    k.pipe([(bx + 3, 18., 11.9), (bx + 3, 18., 13.2), (bx + 5.4, 18., 13.2), (bx + 5.4, 18., 3.6), (-5.4, 16., 3.6)], .2, bend=.5, flanges=(.04, .8))  # steam out, to the blowdown drum's header
    k.deck(bx + w / 2 + .2, by - d / 2, bx + w / 2 + 1.5, by + d / 2, z1, rails='nse'); k.ladder((bx + w / 2 + .85, by - d / 2 - .35, .15), z1 - .15, (0, -1, 0)); [k.beam((bx + w / 2 + 1.4, by + s * 2.9, .15), (bx + w / 2 + 1.4, by + s * 2.9, z1 - .2), .2, 'frame') for s in (-1, 1)]
    k.skirt(-5.4, 15.2, 1.05, 1.6); k.shell(-5.4, 15.2, 2.35, [(1.1, 4.2)]); k.manway((-4.3, 15.2, 4.), (1, 0, 0), .38)
    # breeching to the stack
    k.tag = 'stack'; a = bx - w / 2 - .1; X, Y = -20.6, 15.6; k.box((a - .15, 16., 4.2), (.5, 4., 4.2), 'casing', CASING); P = [(a - .3, 16. + s * 1.8, 4.2 + t * 1.9) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Q = [(X + 1., Y + s * .85, 4.4 + t * 1.3) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): j = (i + 1) % 4; n = unit(np.cross(V(*P[j]) - V(*P[i]), V(*Q[i]) - V(*P[i]))); n = n if n @ (V(*P[i]) + V(*P[j]) - V(2 * P[i][0], 32., 8.4)) > 0 else -n; R = [V(*A) + (V(*B) - V(*A)) * t for t in np.linspace(0, 1, 6) for A, B in ((P[i], Q[i]), (P[j], Q[j]))]; k.add(R, [n] * 12, [(4 * (m % 2), m // 2 * .7) for m in range(12)], [f for m in range(0, 10, 2) for f in ((m, m + 1, m + 3), (m, m + 3, m + 2))], 'casing', CASING)
    k.box((X, Y, .5), (4., 4., .7), 'concrete', CONCRETE); k.bolts((X, Y, .85), (0, 0, 1), 1.6, 14, .07, .22); k.lathe([(1.8, 0), (1.8, .12), (1.36, .12)], (X, Y, .85), (0, 0, 1), 'dark'); stack(k, X, Y, .85, 45, 1.35, deck=27)

def reactor(k):
    """Reactor on top of its stripper, hung in an open steel structure with a zigzag stair."""
    x, y = RX[:2]; h = 3.7; k.tag = 'reactor structure'; top = FLOORS[-1]
    for a in (-1, 1):
        for b in (-1, 1): p = RX + V(a * h, b * h, 0); footing(k, p[0], p[1], 1.2); k.box(p + V(0, 0, 3.4), (.62, .62, 6.1), 'concrete', CONCRETE, grid=2.); k.beam(p + V(0, 0, 6.4), p + V(0, 0, top), .46, 'frame')
        for z in FLOORS: k.beam(RX + V(-h, a * h, z - .28), RX + V(h, a * h, z - .28), .42, 'frame'); k.beam(RX + V(a * h, -h, z - .28), RX + V(a * h, h, z - .28), .42, 'frame')
        for lo, hi in zip(FLOORS, FLOORS[1:]): k.beam(RX + V(h, -h * a, lo), RX + V(h, h * a, hi - .4), .2, 'frame', 'L'); k.beam(RX + V(-h * a, h, lo), RX + V(h * a, h, hi - .4), .2, 'frame', 'L')
        k.beam(RX + V(-h, -h * a, FLOORS[2]), RX + V(-h, h * a, top - .4), .2, 'frame', 'L')
    w = 1.3; gate = (-.75, .4)  # floors run round the vessel; the gate is where the stair lands
    for i, z in enumerate(FLOORS):
        g0, g1 = x + gate[0], x + gate[1]
        k.deck(x - h, y - h, x + h, y - h + w, z, rails=''); k.rail([(x - h, y - h, z), (g0, y - h, z)]); k.rail([(g1, y - h, z), (x + h, y - h, z)]); k.deck(x - h, y + h - w, x + h, y + h, z, rails='n'); k.deck(x + h - w, y - h + w, x + h, y + h - w, z, rails='ew')
        if i != 1: k.deck(x - h, y - h + w, x - h + w, y + h - w, z, rails='ew')
        else: k.rail([(x - h, y + h - w, z), (x - h, y + h, z)]); k.rail([(x - h + w, y + h - w, z), (x - h, y + h - w, z)])
        k.rail([(x - h + w, y - h + w, z), (x + h - w, y - h + w, z)]); k.rail([(x - h + w, y + h - w, z), (x + h - w, y + h - w, z)])
    # stair: two flights to each floor
    k.tag = 'stairs'; xa, xb, y1, y2 = .95, 4.6, -1.28, -2.24; lo = .15
    for z in FLOORS:
        m = (lo + z) / 2; k.stairs((xa, y2, lo), (xb, y2, m)); k.stairs((xb, y1, m), (xa, y1, z)); k.deck(xb, y2 - .5, xb + .95, y1 + .5, m, rails='nse', beams=False); k.deck(-.08, y2 - .5, xa, y1 + .58, z, rails='sw' if z < top else 'swe', beams=False)
        for q in (xb + .9, -.05): k.beam((q, y2 - .5, (m if q > 1 else z) - .16), (q, y1 + .5, (m if q > 1 else z) - .16), .18, 'frame')
        for yy in (y2 - .52, y1 + .5): k.beam((-.05, yy, z - .16), (xb + .9, yy, z - .16), .16, 'frame')
        lo = z
    for q in (-.05, xb + .9): [k.beam((q, yy, .15), (q, yy, top), .2, 'frame') for yy in (y2 - .52, y1 + .5)]; footing(k, q, (y1 + y2) / 2, 1.)
    # vessel
    k.tag = 'reactor'; r, R = 1.8, 3.1; za, zb, zc = 25.4, 27.5, 36.2; m = [6, 4, 2][k.lod]
    k.lathe([(.78, 17.6), (.78, 18.2), (r, 19.7)] + [(r, 19.7 + (za - 19.7) * i / m) for i in range(1, m + 1)] + [(R, zb)] + [(R, zb + (zc - zb) * i / m) for i in range(1, m + 1)] + [(a, zc + b) for a, b in k.head(R)[1:]], RX, (0, 0, 1), 'alu', CLAD)
    [k.lathe([(R, -.05), (R + .04, -.05), (R + .04, .05), (R, .05)], RX + V(0, 0, z), (0, 0, 1), 'alu', CLAD) for z in (28.6, 31.4, 34.) if k.lod < 2]; k.lathe([(r, 0), (2.7, 0), (2.7, .2), (2.3, .2)], RX + V(0, 0, top + .02), (0, 0, 1), 'frame'); k.lathe([(R + .01, -.45), (R + .05, -.45), (R + .05, .45), (R + .01, .45)], RX + V(0, 0, 35.2), (0, 0, 1), EMBER)
    for i in range(8): p = RX + polar(2.45, 45 * i + 22, top); k.box(p + V(0, 0, .5), (.7, .08, .9), 'frame', yaw=45 * i + 22, bevel=0)
    core(k, 2.6, 9, tuple(RX + V(0, 0, 32)), '#ff8a3a', '#ffe08a'); core(k, 1.4, 6, tuple(RX + V(0, 0, 22.4)), '#ff6a2b', '#ffb24a')
    zt = zc + R * .5; dk = (30., 34.4)
    for i, z in enumerate(dk): k.ring_deck(RX + V(0, 0, z), R + .06, R + 1.45, -185, 50); [k.manway(RX + V(0, 0, z + 1.1) + polar(R, a), polar(1, a), .45) for a in ((-20, -165) if not i else (-150, -10))]
    k.ring_deck(RX + V(0, 0, zt - .2), 1.35, 3.3, -230, 120, brackets=False, gaps=((-72, -44),)); [k.cyl(RX + polar(2.6, 45 * i, zt - .75), RX + polar(2.6, 45 * i, zt - .2), .07, 'dark', seg=4, caps=False) for i in range(8)]
    for lo, hi, a, rr in ((top, dk[0], -55, R + .65), (dk[0], dk[1], -38, R + .65), (dk[1], zt - .2, -58, R + .62)): k.ladder(RX + V(0, 0, lo) + polar(rr, a), hi - lo, polar(1, a))
    reliefs(k, x, y, zt - .1, 2.4, (-20, 12, 40)); p = RX + polar(2.9, -140, zt - .2); k.tube([p, p + V(0, 0, 2.6), p + V(0, 0, 2.6) + polar(2.2, -140)], .1, 'rail', seg=8)  # davit
    for zz in (21.2, 22.8, 24.4): k.torus(RX + V(0, 0, zz), (0, 0, 1), r + .42, .1, 'steel', GALV, side=6); [k.tube([RX + polar(r + .42, a, zz), RX + polar(r - .1, a, zz)], .06, 'steel', GALV, seg=6) for a in range(0, 360, 60)]  # stripping steam rings
    k.pipe([RX + polar(r + .42, 100, 24.4), RX + polar(r + .42, 100, 20.4)], .1, 'steel', GALV); k.pipe([RX + polar(r + .42, 100, 21.2), RX + V(-.38, 4.4, 21.2), RX + V(1.4, 4.4, 21.2), RX + V(1.4, 4.4, .15)], .14, bend=.35)
    return zt

def catalyst(k):
    k.tag = 'catalyst lines'
    # spent catalyst: stripper to regenerator
    a, b = RX + V(0, 0, 16.6), RG + polar(RR - .5, 9, 9.7); d = unit(b - a); lined(k, [RX + V(0, 0, 18.), a, b], .76, bend=1.5); L = np.linalg.norm(b - a); slide_valve(k, a + d * L * .5, d, .76, (0, -1, 0)); bellows(k, a + d * L * .78, d, .76); stiffener(k, RG + polar(RR + .1, 9, 9.7) - d * .15, .8, d, h=.2, out=.3)
    # regenerated catalyst: regenerator to the foot of the riser
    a, b = RG + polar(RR - .6, -40, 10.3), RS + V(0, 0, 4.1); d = unit(b - a); L = np.linalg.norm(b - a); lined(k, [a, b], .72); slide_valve(k, a + d * L * .56, d, .72, (0, -1, .1)); bellows(k, a + d * L * .33, d, .72, 4); stiffener(k, a + d * .75, .76, d, h=.2, out=.3)
    p = a + d * L * .56; k.deck(p[0] - 1.5, p[1] - 3.9, p[0] + 1.5, p[1] - 1.3, p[2] - 1.2, rails='nsew'); [(k.beam((p[0] + e * 1.4, p[1] - 3.8 + f, .15), (p[0] + e * 1.4, p[1] - 3.8 + f, p[2] - 1.3), .2, 'frame'), footing(k, p[0] + e * 1.4, p[1] - 3.8 + f, .6)) for e in (-1, 1) for f in (0, 2.4)]; k.ladder((p[0] - 1.85, p[1] - 3., .15), p[2] - 1.35, (-1, 0, 0), cage=False)
    # riser: up the front of the structure and across into the reactor
    e = RX - RS; e = unit(V(e[0], e[1], 0)); zc = 32.2; lined(k, [RS + V(0, 0, 1.7), RS + V(0, 0, zc), RX - e * 2.8 + V(0, 0, zc)], .82, bend=1.7, flanges=(.18, .47)); k.lathe([(0, .9), (.62, .95), (.82, 1.7)], RS, (0, 0, 1), EMBER, CASING); k.box(RS + V(0, 0, .55), (2.1, 2.1, .8), 'concrete', CONCRETE, bevel=.05); stiffener(k, RX - e * 3.2 + V(0, 0, zc), .84, e, h=.14, out=.3)
    [stiffener(k, RS + V(0, 0, z), .82) for z in (9.5, 16.5, 23, 29)]; bellows(k, RS + V(0, 0, 27.4), (0, 0, 1), .82)
    for z in FLOORS: k.lathe([(.83, -.12), (1.02, -.12), (1.02, .12), (.83, .12)], RS + V(0, 0, z - .28), (0, 0, 1), 'dark'); [k.beam(RS + V(s * .8, .4, z - .28), V(RS[0] + s * .8, RX[1] - 3.6, z - .28), .16, 'frame') for s in (-1, 1)]
    # feed ring and spray nozzles
    q = RS + V(0, 0, 6.); k.torus(q, (0, 0, 1), 1.32, .13, 'alu', CLAD, side=8)
    for i in range(6): t = 60 * i + 30; k.tube([q + polar(1.32, t), q + polar(1.32, t, .55), q + polar(.75, t, 1.1)], .08, 'steel', GALV, bend=.15, seg=8); k.flange(q + polar(1.02, t, .84), polar(1, t, -1.), .08)
    k.tag = 'catalyst hoppers'
    for i, (sy, r, h, c) in enumerate(((9.7, 1.75, 9., 'white'), (5., 1.75, 9., 'white'), (-4.6, 1.05, 4.6, 'casing'))):
        sx = -20.5; z = 6.4 if i < 2 else 4.4; g = r * .78; k.shell(sx, sy, z, [(r, h)], c, PAINT); k.lathe([(.26, -r * 1.75 - .5), (.26, -r * 1.75), (r, 0)], (sx, sy, z), (0, 0, 1), c); zt = z + h; k.lathe([(r, -.12), (r + .16, -.12), (r + .16, .12), (r, .12)], (sx, sy, z + .1), (0, 0, 1), 'frame'); k.lathe([(r + .005, -.3), (r + .02, -.3), (r + .02, .3), (r + .005, .3)], (sx, sy, zt - 1.), (0, 0, 1), EMBER)
        for a in (-g, g):
            for b in (-g, g): k.beam((sx + a, sy + b, .15), (sx + a, sy + b, z + .1), .24, 'frame'); footing(k, sx + a, sy + b, .6)
            k.beam((sx + a, sy - g, .4), (sx + a, sy + g, z - .6), .11, 'frame', 'L'); k.beam((sx - g, sy + a, z * .5), (sx + g, sy + a, z * .5), .16, 'frame')
        zo = z - r * 1.75 - .5; k.valve((sx, sy, zo - .1), (0, 0, 1), .16, up=(0, -1, 0)); k.pipe([(sx, sy, zo), (sx, sy, 1.), (-17.6, sy, 1.)], .13, 'steel', GALV, bend=.4); k.pipe([(sx + .5, sy, zt + r * .4), (sx + .5, sy, zt + 1.6), (sx - r - .45, sy, zt + 1.6), (sx - r - .45, sy, .9)], .11, 'steel', GALV, bend=.35); k.valve((sx - r - .45, sy, 1.3), (0, 0, 1), .1, up=(0, -1, 0)); k.box((sx - r - .45, sy, .5), (.4, .4, .7), 'concrete', CONCRETE)
        if i < 2: k.ring_deck((sx, sy, zt - .1), .9, r + .5, 0, 360, brackets=False, gaps=((-112, -68),) if i else ()); k.cyl((sx - .5, sy + .3, zt + .6), (sx - .5, sy + .3, zt + 1.9), .38, 'galv', GALV); k.lathe([(.5, 0), (0, .3)], (sx - .5, sy + .3, zt + 1.9), (0, 0, 1), 'galv')  # vent filter
    k.ladder((-20.5, 2.45, .15), 15.15, (0, -1, 0)); k.deck(-21.3, 7., -19.7, 7.75, 15.3, rails='ew', beams=False)
    k.pipe([(-17.6, 10., 1.), (-17.6, -4.9, 1.)], .14, 'steel', GALV, caps=True); k.pipe([(-17.6, 3., 1.), (-15., 1.9, 1.), (-15., 1.9, 6.), RG + polar(3.2, 170, 6.7)], .13, 'steel', GALV, bend=.4)  # carrier line up into the regenerator


# ---- product recovery ------------------------------------------------------
def fractionator(k, zr):
    k.tag = 'fractionator'; x, y = FR[:2]; zf = tower(k, x, y, [(2.3, 5.6), (2.9, 23), (2.4, 6)], (10.2, 18.6, 27, 35.4), 4., hot='#ff8a3a', cool='#ffe08a', wide=1.6, arc=(-185, 18))
    # reactor vapour: over the top and down beside the tower
    vx, vy = 6.7, 6.7; k.pipe([RX + V(0, 0, zr - .3), RX + V(0, 0, zr + 2.5), (vx, vy, zr + 2.5), (vx, vy, 12.6), FR + (V(vx, vy, 0) - FR) * .42 + V(0, 0, 12.6)], .95, bend=1.8, flanges=(.03, .62, .95)); d = unit(V(vx, vy, 0) - FR)
    for z in (18, 24, 30): k.beam(FR + d * 2.85 + V(0, 0, z), FR + d * 5.1 + V(0, 0, z), .3, 'frame'); k.lathe([(.96, -.12), (1.1, -.12), (1.1, .12), (.96, .12)], (vx, vy, z), (0, 0, 1), 'dark')
    for z in (15, 21, 27, 33): k.lathe([(2.9, -.14), (2.98, -.14), (2.98, .14), (2.9, .14)], (x, y, z), (0, 0, 1), 'steel')
    # overhead to the air coolers
    vapour(k, x, y, zf, .72, [(9.2, 9., zf + 2.), (9.2, 9., 10.4), (9.2, 11.2, 10.4)], up=2.)
    for z in (16, 23, 30, 37): k.beam((x - .7, y + 2.3, z), (9.35, 8.3, z), .2, 'frame')
    # side draws and pump-arounds, dropping behind the tower to the drum under the coolers
    for a, r, z, s in ((64, .28, 33, 'alu'), (82, .22, 27, 'orange'), (100, .26, 19, 'alu')): o = polar(1, a); p = FR + o * (2.9 + r + .5); k.pipe([FR + o * 2.5 + V(0, 0, z), p + V(0, 0, z), p + V(0, 0, 6.2), (p[0], 14.4, 6.2), (p[0], 14.4, 3.7)], r, s, CLAD if s == 'alu' else PAINT, bend=r * 2.4, flanges=(.02, .5)); [k.box(FR + o * 3.15 + V(0, 0, h), (.7, .12, .12), 'dark', yaw=a, bevel=0) for h in np.arange(9, z - 1.5, 5.)]
    # cycle oil side stripper
    k.tag = 'stripper'; X, Y = 15.9, 8.; zs = tower(k, X, Y, [(.9, 15)], (8.4, 15.), 2.6, hot='#ffb24a', cool='#c9c46a', wide=1.1); d = unit(V(X, Y, 0) - FR); k.pipe([FR + d * 2.6 + V(0, 0, 21.4), (X, Y, 21.4), (X, Y, zs - .2)], .22, bend=.6, flanges=(.1,)); k.pipe([V(X, Y, 4.4) + polar(.6, 200), V(X, Y, 4.4) + polar(1.5, 200), V(X, Y, .9) + polar(1.5, 200), (14.6, -4.6, .9), (14.6, -5.6, .9)], .16, 'steel', GALV, bend=.35); tie(k, (14.6, -5.6, .9), 14.6, 3, .16, 'steel', GALV)
    # slurry from the bottom to its pumps
    k.tag = 'fractionator'; k.pipe([FR + V(0, -1.4, 2.35), (x, -14.26, 2.35)], .3, flanges=(.35, .8)); k.lathe([(.32, 0), (.6, 0), (.6, .12), (.32, .12)], (x, y - 2.27, 2.35), (0, -1, 0), 'dark'); [k.beam((x, q, .15), (x, q, 2.0), .16, 'dark') for q in (-3.2, -6., -11.)]

def gas_plant(k):
    k.tag = 'gas concentration'; x, y1, y2 = 19.4, 3.6, -2.8
    z1 = tower(k, x, y1, [(1.25, 26)], (9.6, 19.), 3.2, 'white', PAINT, '#ffb24a', '#e8f6ff', arc=(-185, 25)); z2 = tower(k, x, y2, [(1.15, 18)], (8.4, 15.6), 3., 'white', PAINT, '#ffb24a', '#e8f6ff')
    for X, Y, r, zs in ((x, y1, 1.25, (12, 19, 27.5)), (x, y2, 1.15, (11.5, 19.5))): [k.lathe([(r, -.25), (r + .02, -.25), (r + .02, .25), (r, .25)], (X, Y, z), (0, 0, 1), 'blue') for z in zs]
    k.pipe([(x, y1, z1 - .2), (x, y1, z1 + 1.6), (21.7, 7., z1 + 1.6), (21.7, 7., 10.4), (21.7, 11.2, 10.4)], .3, bend=.7, flanges=(.02, .5)); [k.beam((x + .8, y1 + 1., z), (21.6, 6.8, z), .14, 'frame') for z in (14, 20, 26)]
    k.pipe([(x, y2, z2 - .2), (x, y2, z2 + 1.3), (x, y1 - 1.1, z2 + 1.3)], .26, bend=.6, flanges=(.05, .9))
    k.tag = 'reboiler'; kettle(k, 15.8, -2.4, 4.6, .78, 90.); k.pipe([(15.8, -3.3, 2.7), (15.8, -3.3, 6.2), (x - 1.05, y2 - .3, 6.2)], .28, bend=.6, flanges=(.12,)); k.pipe([(x - .9, y2, 4.6), (x - 1.9, y2, 4.6), (x - 1.9, y2, 1.), (15.8, y2, 1.), (15.8, y2, 1.4)], .2, bend=.4)

def north(k):
    k.tag = 'coolers'; full = k.lathe; k.lathe = lambda prof, o, axis, color, cls=PAINT, seg=None, *a, **q: None if seg == 6 and color == 'galv' and round((o[0] + 30) / .3) % 2 else full(prof, o, axis, color, cls, 4 if seg == 6 and color == 'galv' else seg, *a, **q)  # half the header plugs
    coolers(k, 4.3, 14.4, 3, 5., 7., 8.4, walk=False); coolers(k, 16.9, 14.4, 2, 5., 7., 8.4, walk=False)
    k.lathe = full; [k.disc((4.3 + 5 * i - 1.2125, 17.6, 9.37) if i < 3 else (16.9 + 5 * (i - 3.5) - 1.2125, 17.6, 9.37), (0, 0, 1), .27, 'steel', GALV) for i in range(5)]; k.deck(-3.3, 18., 22., 19.2, 8.4, rails='nwe'); [k.beam((q, 19.1, .15), (q, 19.1, 8.2), .2, 'frame') for q in (-3.2, 1.8, 6.8, 11.9, 16.9, 21.9)]; k.ladder((-3.65, 18.6, .15), 8.25, (-1, 0, 0))
    k.tag = 'drums'; ground_drum(k, 10., 14.4, 9., 1.35); ground_drum(k, 18., 13.6, 4.6, 1.05)
    for q in (0., 2.6): k.pump(q, 14., -90, .9, 'blue', lift=1.5)
    k.pipe([(-.8, 14. - 1.9 * .9, 2.1), (4.6, 14. - 1.9 * .9, 2.1), (4.6, 14.4, 2.1), (5.6, 14.4, 2.1)], .18, 'steel', GALV, bend=.4, caps=True); k.pipe([(-.8, 14. - .86 * .9, 2.2), (3.9, 14. - .86 * .9, 2.2), (3.9, 9.4, 2.2), (9.6, 9.4, 2.2), (9.6, 9.4, 8.), FR + polar(2.7, 116, 8.)], .17, 'steel', GALV, bend=.4, caps=True)


# ---- south strip: blower, rack, exchangers, pumps ---------------------------
def blower(k):
    """Main air blower: filter house, axial machine, motor, and the big air duct to the regenerator."""
    k.tag = 'blower'; Y, z = -14.6, 2.7; k.box((-12.3, Y, .8), (9.4, 3., 1.3), 'concrete', CONCRETE, bevel=.06, grid=1.5)
    # filter house on legs with louvred faces
    fx, fy = -20.6, -15.; w, d, z0, z1 = 4.6, 5.4, 2.6, 7.2; k.box((fx, fy, (z0 + z1) / 2), (w, d, z1 - z0), 'white', bevel=.04, grid=1.5); k.box((fx, fy, z1 + .1), (w + .5, d + .5, .22), 'blue'); [(k.beam((fx + a * 2.1, fy + b * 2.5, .15), (fx + a * 2.1, fy + b * 2.5, z0), .3, 'frame'), footing(k, fx + a * 2.1, fy + b * 2.5, .7)) for a in (-1, 1) for b in (-1, 0, 1)]
    for i in range([13, 7, 4][k.lod]):
        n = [13, 7, 4][k.lod]; zz = z0 + .6 + 3.4 * i / (n - 1); ax = np.array([[1, 0, 0], [0, .8, -.6], [0, .6, .8]])
        for s in (-1.05, 1.05): k.box((fx + s, fy - d / 2 - .06, zz), (1.8, .26, .05), 'galv', GALV, bevel=0, axes=ax)
        k.box((fx - w / 2 - .06, fy, zz), (4.4, .26, .05), 'galv', GALV, bevel=0, axes=np.array([[0, 1, 0], [.8, 0, -.6], [.6, 0, .8]]))
    for s in (-1.05, 1.05): k.box((fx + s, fy - d / 2 - .01, z0 + 2.3), (1.8, .04, 3.8), 'black', bevel=0)
    k.box((fx - w / 2 - .01, fy, z0 + 2.3), (.04, 4.4, 3.8), 'black', bevel=0); k.lathe([(1.6, 0), (1.1, 1.)], (fx + w / 2, Y, 4.9), (1, 0, 0), 'galv', GALV); k.pipe([(fx + w / 2 + .9, Y, 4.9), (-15.2, Y, 4.9), (-15.2, Y, z)], 1.08, 'galv', GALV, bend=1.6, flanges=(.1, .72)); k.lathe([(1.13, -.3), (1.3, -.2), (1.3, .2), (1.13, .3)], (-15.2, Y, 3.6), (0, 0, 1), 'dark')
    # axial casing, gearbox, motor
    k.lathe([(0, -1.35), (.4, -1.35), (.5, -1.), (1.2, -.95), (1.3, -.8), (1.3, .7), (1.05, 1.), (1.05, 2.9), (1.3, 3.2), (1.3, 4.2), (1.15, 4.4), (.5, 4.5), (.4, 4.8), (0, 4.8)], (-15.2, Y, z), (1, 0, 0), 'green'); [k.lathe([(1.05, -.07), (1.2, -.07), (1.2, .07), (1.05, .07)], (-13.9 + .55 * i, Y, z), (1, 0, 0), 'green') for i in range(3)]; k.box((-13.1, Y, z), (5.4, 2.7, .1), 'dark'); [k.bolts((q, Y + s * 1.24, z + .05), (0, 0, 1), .001, 1, .06, .12) for q in np.arange(-15.4, -10.8, .5) for s in (-1, 1)]
    for q in (-15.2, -11.5): [k.box((q, Y + s * .95, 1.7), (.6, .3, 1.), 'dark', bevel=0) for s in (-1, 1)]
    k.cyl((-10.4, Y, z), (-9.8, Y, z), .26, 'orange'); k.cyl((-9.8, Y, z), (-7.9, Y, z), .95, 'blue', step=.5); k.box((-8.9, Y, z + 1.), (1.6, 1.2, .55), 'blue'); k.box((-8.9, Y, 1.7), (2., 1.7, .6), 'dark')
    for i in range([16, 0, 0][k.lod]): t = i * math.pi / 8; e = V(0, math.cos(t), math.sin(t)); k.box(V(-8.85, Y, z) + e * .98, (1.7, .04, .12), 'blue', bevel=0, axes=np.array([V(1, 0, 0), np.cross(V(1, 0, 0), e), e]))
    k.box((-13.8, -18., .8), (3., 1., 1.1), 'casing'); k.cyl((-14.6, -18., 1.35), (-14.6, -18., 2.1), .3, 'grey'); k.box((-11., -18., 1.05), (1.2, .4, 1.7), 'grey'); k.box((-11., -18.21, 1.4), (.9, .03, .6), 'black', bevel=0)  # oil skid and gauge board
    for i in range(3): k.tube([(-14.2 + i * .7, -17.5, .9), (-14.2 + i * .7, -16.4, .9), (-14.2 + i * .7, -16.4, 1.6)], .06, 'steel', GALV, seg=7)
    # discharge: up, over the feed line, and into the regenerator's cone from below, between two legs
    x = RG[0]; k.pipe([(-11.5, Y, z + .9), (-11.5, Y, 4.9), (-11.5, -11.4, 4.9), (x, -10.6, 4.9), (x, -6.4, 4.9), (x, -5.4, 2.6), (x, RG[1], 2.6), (x, RG[1], 4.)], .82, EMBER, CASING, bend=1.4, flanges=(.06, .3)); k.lathe([(.84, -1.1), (1.15, -.7), (1.15, .7), (.84, 1.1)], (x, -8.5, 4.9), (0, 1, 0), EMBER, CASING); k.box((x + 1.3, -8.5, 4.9), (.5, .6, .7), 'grey')  # check valve
    for q in (-12., -7.3): [k.beam((x + s * 1.1, q, .15), (x + s * 1.1, q, 4.), .24, 'frame') for s in (-1, 1)]; k.beam((x - 1.25, q, 3.95), (x + 1.25, q, 3.95), .26, 'frame'); [footing(k, x + s * 1.1, q, .6) for s in (-1, 1)]
    # crane beam over the machine
    for q in (-16.9, -7.1): k.beam((q, Y + 2.2, .15), (q, Y + 2.2, 7.2), .3, 'frame'); k.beam((q, Y - 2.2, .15), (q, Y - 2.2, 7.2), .3, 'frame'); k.beam((q, Y - 2.2, 7.2), (q, Y + 2.2, 7.2), .3, 'frame'); [footing(k, q, Y + s * 2.2, .8) for s in (-1, 1)]
    for s in (-1, 1): k.beam((-16.9, Y + s * 2.2, 7.05), (-7.1, Y + s * 2.2, 7.05), .3, 'rail')
    k.beam((-9.2, Y - 2.3, 7.35), (-9.2, Y + 2.3, 7.35), .34, 'rail'); k.box((-9.2, Y - .4, 6.95), (.6, .7, .5), 'red'); k.cyl((-9.2, Y - .4, 5.6), (-9.2, Y - .4, 6.8), .025, 'dark', seg=4); k.torus((-9.2, Y - .4, 5.45), (0, 1, 0), .14, .04, 'dark', seg=8)

def south(k):
    rack(k, -5., 21., RACK_Y, 3., RACK_Z, bay=5.2); k.tag = 'pipe rack'
    y = RACK_Y + 1.1; z = RACK_Z + 1.95; [k.box((8., y + s * .3, z + .08), (26., .04, .16), 'galv', GALV, bevel=0) for s in (-1, 1)]; [k.box((-4.9 + i * .52, y, z + .03), (.05, .6, .03), 'galv', GALV, bevel=0) for i in range(50 if not k.lod else 0)]; [k.tube([(-4.9, y - .22 + i * [.09, .22, .3][k.lod], z + .08), (20.9, y - .22 + i * [.09, .22, .3][k.lod], z + .08)], [.04, .09, .12][k.lod], 'black', seg=6) for i in range([6, 3, 2][k.lod])]  # cable tray
    # feed preheat: slurry gives its heat to the incoming gas oil
    xs, Y, r, l = (-3.9, -.9, 2.1), -14.6, .78, 6.6; exchangers(k, xs, Y, l, r, ('green', 'casing', 'green')); yb = Y + l * .37; zt = r + 1.25 + r * 2.9 + r * 2.6
    for i, x in enumerate(xs): q = x + r * 1.65; tie(k, (x, yb + 1.3, zt), x, 0, r * .28); k.pipe([(q, yb - .1, .9), (q, yb + 1.4, .9), (q, yb + 1.4, 2.)], r * .26, bend=.35); tie(k, (q, yb + 1.4, 1.9), q, 2, r * .26)
    # hot feed over to the ring at the foot of the riser
    ry, rz, _ = row_line(2); k.pipe([(.55, ry, rz), (.55, ry, rz + .85), (.55, -5., rz + .85), (RS[0] + .4, -4.6, 6.), (RS[0] + .4, RS[1] - 1.2, 6.)], .22, bend=.5, flanges=(.5,)); k.control_valve((.55, -5.7, rz + .85), (0, 1, 0), .2)
    k.tag = 'pumps'; px, py = (5.2, 7.6, 10., 12.4), -16.; pumps(k, px, py); k.tag = 'pumps'
    for q in (4.1, 13.4): k.box((q, py + .1, .22), (.16, 4.4, .16), 'concrete', CONCRETE)  # drip kerb
    for q in (py - 2.1, py + 2.3): k.box((8.75, q, .22), (9.46, .16, .16), 'concrete', CONCRETE)
    k.pipe([(4.5, -15.21, 2.45), (4.5, -15.21, 3.4), (3.9, -15.21, 3.4), (3.9, -11.6, 3.4)], .17, bend=.35); tie(k, (3.9, -11.7, 3.4), 3.9, 1, .17)  # slurry back to the exchangers
    k.tag = 'control stations'; station(k, 6.2, -11., (3, 1), 3.2); station(k, 9.45, -11., (3, 1), 2.6)
    k.tag = 'wet gas'; x, y = 18., -12.7; compressor(k, x, y, 8.5, 4.4); c = x - .27 * 8.5 + 4.5
    for s, i, r in ((-.45, 0, .3), (.45, 2, .24)): tie(k, (c + s, y + 2.8, 5.1), c + s, i, r)
    building(k, -20.7, -9.4, 4.4, 3., 2.9, roof=EMBER)

def site_bits(k):
    """Small things people need: fire, wash, hoses, light."""
    monitor(k, -7.2, -18.6, 60); monitor(k, 22.6, -18.4, 130); monitor(k, -23., 2.4, 0); monitor(k, 5.6, -4.6, 100); k.tag = 'site'
    for x, y in ((12.7, -10.3), (-6.3, -5.9)): k.tube([(x, y, .15), (x, y, 2.4), (x + .5, y, 2.4)], .05, 'green', seg=8); k.cyl((x + .5, y, 2.25), (x + .5, y, 2.4), .2, 'green', r2=.08); k.cyl((x + .3, y, .9), (x + .3, y, 1.02), .22, 'green')  # safety shower
    for x, y in ((-5.75, -11.), (13.9, -6.2)):  # hose reel
        k.box((x, y, .8), (.1, .5, 1.3), 'red'); k.torus((x - .12, y, 1.1), (1, 0, 0), .32, .1, 'black', side=6); k.cyl((x - .24, y, 1.1), (x, y, 1.1), .12, 'red')
    poles(k, ((-23., -19.), (22.9, -4.6), (-5.6, -18.9), (22.9, 11.9)), 8)


def build(lod):
    k = lean(site(lod, 6, 5)); regenerator(k); flue_gas(k); zr = reactor(k); catalyst(k); fractionator(k, zr); gas_plant(k); north(k); blower(k); south(k); y, z, _ = row_line(0)
    port(k, -1, 2, [(-18.4, 0, PORT_Z), (-18.4, -7.2, PORT_Z), (-6.3, -7.2, PORT_Z), (-6.3, y, PORT_Z), (-6.3, y, z), (-5.4, y, z)], .3); [k.beam(p, V(p[0], p[1], PORT_Z - .32), .16, 'dark') for p in (V(-18.4, -5., .15), V(-14.5, -7.2, .15), V(-8., -7.2, .15))]
    port(k, 1, 0, [(20.9, 16, PORT_Z), (20.9, 16, 5.6), (18.6, 16, 5.6), (18.6, 13.6, 5.6), (18.6, 13.6, 3.)], .3, 'orange', PAINT); port(k, 1, 1, [(19.4, 8, PORT_Z), (19.4, 4.6, PORT_Z)], .3); y, z, _ = row_line(1); port(k, 1, 3, [(19.4, -8, PORT_Z), (19.4, y, z)], .26); port(k, 1, 4, [(14.6, -16, PORT_Z), (14.6, -15.21, 2.45), (13., -15.21, 2.45)], .28, 'alu', CLAD)
    k.lamps = []; site_bits(k)  # lights: four poles, then the best sixteen spots
    lamps(k, [RG + polar(RR + 1.6, a, z) for a, z in ((-90, 11), (-130, 15.4), (-60, 15.4), (-90, 22.6))] + [(RX[0] + 1.5, -2.6, z + 2.2) for z in FLOORS[::2]] + [RX + V(0, -4.4, 36.4), FR + V(0, -4.3, 20.8), FR + V(0, -4.3, 37.6), FR + V(0, -3.8, 43.), (19.4, -5, 10.4), (19.4, 1.2, 21.2), (-12.4, -14.6, 6.4), (-1., -14.5, 7.4), (8.8, -14, 4.6), (18, -12.7, 4.6)])
    return trim(k)
