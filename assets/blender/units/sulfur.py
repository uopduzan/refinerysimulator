"""Sulfur plant, 24 x 24 m: amine absorber and regenerator, Claus furnace, and the sulfur yard.

Flow: sour gas enters west, drops its liquid, and is washed with amine in the tall absorber; sweet gas goes
along the north edge and leaves east. The amine gives up its hydrogen sulfide in the regenerator. That gas
burns in the Claus furnace, passes three condensers and two converter beds, and the last of it is burned in
the incinerator. Liquid sulfur drains to the pit and is set, crushed, and piled in the yard.
"""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *
from .h2plant import tall_stack

YELLOW = '#f2d21c'
AX, AY, RX, RY = -8.4, 7., -3.2, 7.6                 # absorber, regenerator
CX, CZ, CONY = 4.9, 1.9, (-1.7, -4.1, -6.5)          # condensers: middle x, height, y of each


def amine(k):
    k.tag = 'absorber'; za = tower(k, AX, AY, [(1.15, 17)], (8.2, 14.6), 2.8, 'alu', CLAD, '#c6e03a', '#f3f7c0', arc=(-185, 20))
    k.tag = 'regenerator'; zr = tower(k, RX, RY, [(1.3, 12.6)], (7.2, 12.2), 2.6, 'white', PAINT, '#c6e03a', '#f3f7c0', arc=(-185, 20)); [k.lathe([(1.303, 0), (1.34, 0), (1.34, .5), (1.303, .5)], (RX, RY, z), (0, 0, 1), YELLOW) for z in (4., 14.6)]
    # sour gas in, through a liquid knockout drum
    k.tag = 'sour gas'; kx, ky = -6.9, .3; port(k, -1, 1, [(-7.6, 0, PORT_Z)], .26, 'rail', PAINT); k.skirt(kx, ky, .85, 1.); k.shell(kx, ky, 1.75, [(.85, 2.9)], 'white', PAINT); k.lathe([(a, -b) for a, b in k.head(.83)[::-1]], (kx, ky, 1.77), (0, 0, 1), 'white'); k.manway(V(kx, ky, 2.9) + polar(.85, -20), polar(1, -20), .32); core(k, .7, 2.8, (kx, ky, 3.2), '#d8d04a', '#f3f7c0')
    k.lathe([(.853, 0), (.885, 0), (.885, .3), (.853, .3)], (kx, ky, 4.), (0, 0, 1), 'rail'); k.pipe([(kx, ky, 4.9), (kx, ky, 5.7), (kx, 4.2, 5.7), (AX + 1.7, 4.2, 5.7), (AX + 1.7, AY, 5.7), (AX + 1.7, AY, 4.8), (AX + 1.1, AY, 4.8)], .26, 'rail', PAINT, bend=.45, flanges=(.04, .97)); b = V(kx, ky, 2.) + polar(1.2, -120); k.cyl(b, b + V(0, 0, 1.6), .08, 'steel', GALV); k.box(b + V(0, -.13, .8), (.12, .1, 1.2), 'dark'); [k.tube([b + V(0, 0, q), V(kx, ky, 2. + q) + polar(.83, -120)], .04, 'steel', GALV, seg=6) for q in (.2, 1.4)]
    k.pipe([(kx, ky + .8, 1.), (kx, 2.2, 1.), (kx, 2.2, .3)], .08, 'steel', GALV, bend=.2); k.valve((kx, 1.7, 1.), (0, 1, 0), .08)
    # rich and lean amine exchangers, and the lines between the towers
    k.tag = 'amine exchangers'; ex, ey = -10.4, 4.; k.exchanger((ex, ey, 1.5), 3.6, .5, -90, 'green'); k.exchanger((ex, ey, 3.), 3.6, .5, -90, 'green', stack=True)
    k.pipe([(AX - .3, AY - 1.1, 1.6), (AX - .3, ey + 1.33, 1.6), (AX - .3, ey + 1.33, 4.1), (ex, ey + 1.33, 4.1), (ex, ey + 1.33, 3.6)], .15, bend=.3, flanges=(.96,))
    k.pipe([(ex, ey - 1.33, 3.6), (ex, ey - 1.33, 6.4), (-5.6, ey - 1.33, 6.4), (-5.6, RY, 6.4), (-5.6, RY, 11.), (RX - 1.25, RY, 11.)], .16, bend=.35, flanges=(.03, .98)); k.control_valve((-5.6, 5.2, 6.4), (0, 1, 0), .15)
    k.tag = 'reboiler'; qy = 3.2; kettle(k, RX - .1, qy, 4.4, .75); k.pipe([(RX - 1., qy, 2.6), (RX - 1., qy, 5.), (RX - 1., RY - 1.1, 5.)], .3, bend=.5, flanges=(.06, .96)); k.pipe([(RX - .3, RY - 1.2, 1.7), (RX - .3, qy + .9, 1.7), (RX - .3, qy + .9, .8), (RX - .3, qy, .8), (RX - .3, qy, 1.3)], .18, bend=.25)
    k.pipe([(RX + 1.75, qy, 2.4), (RX + 1.75, qy, 3.3), (RX + 1.75, .9, 3.3), (RX + 1.75, .9, 1.)], .12, bend=.25, flanges=(.05,)); k.control_valve((RX + 1.75, 2., 3.3), (0, 1, 0), .11)
    # regenerator overhead: air cooler with the reflux drum beneath
    k.tag = 'overhead'; cx, cy, cz = 2.2, 8.3, 5.4; k.pipe([(RX, RY, zr - .2), (RX, RY, zr + 1.5), (-.1, RY, zr + 1.5), (-.1, RY, cz + 2.), (-.1, cy - 1.7, cz + 2.), (.1, cy - 1.7, cz + 2.)], .28, bend=.5, flanges=(.03, .6)); [k.beam((RX + 1.25, RY, z), (-.35, RY, z), .14, 'dark', 'L') for z in (9., 13.5)]
    coolers(k, cx, cy, 1, 4., 4., cz, fans=1, walk=False); k.deck(cx - 2.1, cy - 3., cx + 2.1, cy - 2.05, cz, rails='swe'); [k.beam((q, cy - 2., cz - 1.), (q, cy - 2.9, cz - .25), .14, 'frame', 'L') for q in (cx - 2, cx + 2)]; k.ladder((cx + 2.16, cy - 2.5, .15), cz - .15, (1, 0, 0)); k.lamps.append(V(cx, cy - 2.9, cz + 2.3))
    k.drum((cx, cy, 1.9), 3.2, .7, 'white', PAINT); k.manway((cx + 1.55, cy, 1.9), (1, 0, 0), .3); k.pipe([(cx + 1., cy + 1.7, 5.5), (cx + 1., cy + 1.7, 3.5), (cx + 1., cy, 3.5), (cx + 1., cy, 2.5)], .18, bend=.35, flanges=(.95,)); core(k, .6, 2.8, (cx, cy, 1.9), '#d8d04a', '#e8f6ff', True)


def bridge(k):
    """Sweet gas and lean amine lines along the north edge and down the east side."""
    k.tag = 'sweet gas'; za = .75 + 2.8 + 17 + .575; z = 6.8; y = 11.2
    k.pipe([(AX, AY, za - .2), (AX, AY, za + 1.5), (AX, y - .6, za + 1.5), (AX, y - .6, z), (-7.4, y, z), (10.9, y, z), (10.9, 5., z), (9.8, 5., z), (9.8, 0, z), (9.8, 0, PORT_Z), (10.1, 0, PORT_Z)], .28, bend=.55, flanges=(.02, .4, .62)); [k.beam((AX, AY + 1.1, q), (AX, y - .85, q), .16, 'dark', 'L') for q in (10., 16.)]
    port(k, 1, 1, [(9.85, 0, PORT_Z)], .28, 'alu', CLAD, valve=False); k.valve((9.8, 0, 4.6), (0, 0, 1), .26, up=(0, -1, 0))
    k.tag = 'amine lines'; zg = z + .55; k.pipe([(10.35, -5.6, 2.2), (10.35, -4.2, 2.2), (9.35, -4.2, 2.2), (9.35, -4.2, zg), (9.35, 4.4, zg), (10.3, 4.4, zg), (10.3, y - .6, zg), (-6.7, y - .6, zg), (-6.7, y - .6, 17.5), (-6.7, AY, 17.5), (AX + 1.1, AY, 17.5)], .13, 'green', PAINT, bend=.3, flanges=(.985,))
    for q in (-6., -1., 4.6, 8.6):
        k.beam((q, y - .3, .15), (q, y - .3, z - .5), .26, 'frame'); k.beam((q, y - .9, z - .42), (q, y + .35, z - .42), .22, 'frame'); k.box((q, y - .3, .3), (.6, .6, .32), 'concrete', CONCRETE); k.shoe((q, y, z), .28); k.beam((q, y - .6, z - .35), (q, y - .6, zg - .12), .12, 'frame', 'L')
    for yy in (7.4,): k.beam((10.6, yy, .15), (10.6, yy, z - .5), .26, 'frame'); k.beam((10., yy, z - .42), (11.2, yy, z - .42), .22, 'frame'); k.shoe((10.9, yy, z), .28); k.beam((10.3, yy, z - .35), (10.3, yy, zg - .12), .12, 'frame', 'L'); k.box((10.6, yy, .3), (.6, .6, .32), 'concrete', CONCRETE)
    k.beam((9.6, 2.6, .15), (9.6, 2.6, z - .5), .26, 'frame'); k.beam((9.1, 2.6, z - .42), (10.15, 2.6, z - .42), .22, 'frame'); k.shoe((9.8, 2.6, z), .28); k.beam((9.35, 2.6, z - .35), (9.35, 2.6, zg - .12), .12, 'frame', 'L'); k.box((9.6, 2.6, .3), (.6, .6, .32), 'concrete', CONCRETE)


def claus(k):
    k.tag = 'claus furnace'; y, z = -3.3, 2.7; x0 = -10.2; rs = 1.5  # burner, brick-lined chamber, then the boiler section
    prof = [(.85, 0), (.85, .7), (rs, 1.3)] + [(rs, 1.3 + 3.9 * i / 4) for i in range(1, 5)] + [(1.2, 5.7)] + [(1.2, 5.7 + 3.2 * i / 3) for i in range(1, 4)] + [(1.2 * math.cos(t), 8.9 + .6 * math.sin(t)) for t in np.linspace(.2, math.pi / 2, [6, 4, 2][k.lod])]
    k.lathe(prof, (x0, y, z), (1, 0, 0), 'casing', CASING)
    for q in (1.35, 2.3, 3.25, 4.2, 5.15): k.lathe([(rs, -.09), (rs + .16, -.09), (rs + .16, .09), (rs, .09)], (x0 + q, y, z), (1, 0, 0), 'red')
    for q in (5.75, 8.7): k.lathe([(1.2, -.1), (1.42, -.1), (1.42, .1), (1.2, .1)], (x0 + q, y, z), (1, 0, 0), 'steel', GALV); k.bolts((x0 + q + .1, y, z), (1, 0, 0), 1.32, 20, .035, .06)
    for q, r in ((1.9, rs), (4.6, rs), (7.3, 1.2)): k.box((x0 + q, y, (z - r * .72 + .15) / 2), (.5, r * 1.8, z - r * .72 - .15), 'concrete', CONCRETE, bevel=.04); k.lathe([(r + .01, -.18), (r + .09, -.18), (r + .09, .18), (r + .01, .18)], (x0 + q, y, z), (1, 0, 0), 'dark')
    if k.lod < 2:  # rain shield over the hot chamber
        for s in (-1, 1): k.beam((x0 + 1.4, y + s * 1.25, z + 1.5), (x0 + 5.1, y + s * 1.25, z + 1.5), .1, 'galv', 'L')
        k.lathe([(1.85, 0), (1.85, 1.2), (1.85, 2.4), (1.85, 3.7)], (x0 + 1.4, y, z), (1, 0, 0), 'galv', GALV, seg=14, arc=(48, 132))
    k.lathe([(0, -.95), (.7, -.95), (.7, -.2), (1., -.2), (1., 0), (.85, 0)], (x0, y, z), (1, 0, 0), 'dark'); k.bolts((x0 - .2, y, z), (-1, 0, 0), .87, 14, .035, .06); k.cyl((x0 - .95, y, z), (x0 - 1.2, y, z), .3, 'steel', GALV); k.lathe([(.32, 0), (.42, 0), (.42, .06), (.32, .06)], (x0 - .97, y, z), (-1, 0, 0), 'fire', FIRE)
    for q in (2.1, 3.6): e = V(x0 + q + .3, y - rs * .94, z + .5); k.cyl(e + V(0, .2, -.1), e - V(0, .22, -.1), .2, 'dark'); k.disc(e - V(0, .23, -.105), (0, -1, .4), .14, 'fire', FIRE)
    core(k, 1.25, 4.6, (x0 + 3.2, y, z), '#ffcf2a', '#ff7a2a', True); core(k, .95, 3., (x0 + 7.3, y, z), '#ffb24a', '#ffe25a', True)
    # air blower and its duct to the burner; acid gas beside it
    k.tag = 'air blower'; bx, by = -1.6, .3; k.box((bx, by, .4), (3.4, 1.5, .5), 'concrete', CONCRETE, bevel=.04); k.lathe([(0, -.32), (.85, -.32), (.95, -.22), (.95, .22), (.85, .32), (0, .32)], (bx - 1., by, 1.7), (1, 0, 0), 'blue'); k.cyl((bx - 1.6, by, 1.7), (bx - 1.3, by, 1.7), .42, 'galv', GALV); k.cyl((bx - .7, by, 1.7), (bx, by, 1.7), .1, 'galv', GALV); k.cyl((bx, by, 1.7), (bx + 1.1, by, 1.7), .42, 'blue', step=.3); k.box((bx + .5, by, 1.), (1., .7, .7), 'dark'); k.cyl((bx - 1.9, by, 1.7), (bx - 1.6, by, 1.7), .5, 'grey')
    k.pipe([(bx - 1., by, 2.5), (bx - 1., by, 5.3), (bx - 1., y - .45, 5.3), (x0 - .5, y - .45, 5.3), (x0 - .5, y - .45, z + .3)], .3, 'galv', GALV, bend=.6, flanges=(.05, .5)); k.control_valve((-7., y - .45, 5.3), (1, 0, 0), .24)
    k.pipe([(1.3, 8.3, 2.5), (1.3, 8.3, 3.3), (1.3, 5.5, 3.3), (-.6, 5.5, 3.3), (-.6, 5.5, 5.5), (-.6, y + .45, 5.5), (x0 - .5, y + .45, 5.5), (x0 - .5, y + .45, z + .3)], .2, 'rail', PAINT, bend=.4, flanges=(.03, .6)); k.control_valve((-7., y + .45, 5.5), (1, 0, 0), .17)
    for q in (-8.9, -5.4, -1.4): [k.beam((q, y + s * 1.85, .15), (q, y + s * 1.85, 5.05), .2, 'frame') for s in (-1, 1)]; k.beam((q, y - 1.95, 4.95), (q, y + 1.95, 4.95), .2, 'frame'); [k.box((q, y + s * 1.85, .3), (.5, .5, .3), 'concrete', CONCRETE) for s in (-1, 1)]
    # steam drum riding on the boiler section
    k.tag = 'boiler drum'; k.drum((x0 + 7.3, y, z + 1.95), 2.6, .42, saddles=False); [k.pipe([(x0 + 7.3 + s * .7, y, z + 1.1), (x0 + 7.3 + s * .7, y, z + 1.6)], .11) for s in (-1, 1)]


def converters(k):
    """Two catalyst beds in one raised vessel; gas goes back and forth to the condensers in front."""
    k.tag = 'converters'; x, y, z, l, r = 4.9, 3., 5.5, 7.8, 1.4; zf = z - r - .8; k.drum((x, y, z), l, r, 'alu', CLAD, z0=zf)
    for q in (x - 2.9, x, x + 2.9):
        for yy in (y - r, y + r): k.beam((q, yy, .15), (q, yy, zf - .1), .3, 'frame'); k.box((q, yy, .3), (.65, .65, .32), 'concrete', CONCRETE)
        k.beam((q, y - r, zf - .16), (q, y + r, zf - .16), .3, 'frame')
    for q in (x - 1.86, x + 1.86): k.beam((q, y - r, zf - .15), (q, y + r, zf - .15), .28, 'frame')
    for yy in (y - r, y + r): k.beam((x - l / 2, yy, zf - .16), (x + l / 2, yy, zf - .16), .3, 'frame')
    k.beam((x - 2.9, y - r, .5), (x, y - r, zf - .4), .13, 'frame', 'L'); k.beam((x, y - r, .5), (x - 2.9, y - r, zf - .4), .13, 'frame', 'L')
    k.deck(x - l / 2, y - r - 1.2, x + l / 2, y - r + .1, zf, rails='swe'); k.ladder((x - l / 2 - .06, y - r - .6, .15), zf - .15, (-1, 0, 0)); [k.manway((x + s * (l / 2 - .05), y, z), (s, 0, 0), .42) for s in (-1, 1)]; [k.lathe([(r + .01, -.12), (r + .05, -.12), (r + .05, .12), (r + .01, .12)], (x + q, y, z), (1, 0, 0), YELLOW) for q in (-3.1, 0, 3.1)]
    for s in (-1, 1): core(k, r * .84, l * .42, (x + s * l * .23, y, z), '#ffcf2a', '#c6e03a', True)
    k.lamps.append(V(x, y - r - 1., zf + 2.3))
    k.tag = 'condensers'; l = 6.6; r = .78
    for i, yy in enumerate(CONY):
        k.drum((CX, yy, CZ), l, r, ('green', 'rail', 'green')[i], PAINT); core(k, r * .84, l * .88, (CX, yy, CZ), '#ffe25a', '#c6e03a', True); [k.lathe([(r, -.07), (r + .14, -.07), (r + .14, .07), (r, .07)], (CX + s * 2.65, yy, CZ), (1, 0, 0), 'steel', GALV) for s in (-1, 1)]; [k.bolts((CX + s * 2.72, yy, CZ), (s, 0, 0), r + .08, 14, .03, .05) for s in (-1, 1)]; k.manway((CX + l / 2 - .06, yy, CZ), (1, 0, 0), .32)
        reliefs(k, CX - .55, yy, CZ + r, .01, (0,)); k.pipe([(CX + .3, yy, CZ + r - .05), (CX + .3, yy, CZ + r + .3)], .09, 'steel', GALV); k.flange((CX + .3, yy, CZ + r + .32), (0, 0, 1), .09, blind=True)
        b = V(CX + 1.2, yy - r - .2, CZ - .6); k.cyl(b, b + V(0, 0, 1.2), .07, 'steel', GALV); k.box(b + V(0, -.12, .6), (.11, .1, .95), 'dark'); [k.tube([b + V(0, 0, q), b + V(0, .5, q)], .035, 'steel', GALV, seg=6) for q in (.2, 1.)]
    # gas lines: furnace > condenser 1 > bed 1 > condenser 2 > bed 2 > condenser 3 > incinerator
    k.tag = 'gas lines'; t = CZ + r - .06; a, b, c = CONY; kw = dict(bend=.5)
    k.pipe([(-.8, -3.3, 2.7), (.6, -3.3, 2.7), (.6, a, 2.7), (.6, a, 3.6), (CX - 2.95, a, 3.6), (CX - 2.95, a, t)], .36, 'rust', HOT, bend=.6)
    k.pipe([(CX + 2.2, a, t), (CX + 2.2, a, 3.05), (CX + 2.2, -.3, 3.05), (2.9, -.3, 3.05), (2.9, 3., 3.05), (2.9, 3., 4.2)], .26, **kw)
    k.pipe([(2.2, 3., 6.8), (2.2, 3., 7.7), (2.2, .1, 7.7), (2.2, .1, 4.1), (2.2, b, 4.1), (2.2, b, t)], .28, flanges=(.03, .97), **kw)
    k.pipe([(CX + 2.95, b, t), (CX + 2.95, b, 3.4), (CX + 2.95, -.75, 3.4), (CX + 2.95, -.75, 3.05), (CX + 2.95, 3., 3.05), (7.2, 3., 3.05), (7.2, 3., 4.2)], .26, **kw)
    k.pipe([(6.6, 3., 6.8), (6.6, 3., 7.7), (6.6, .1, 7.7), (6.6, .1, 4.5), (3.6, .1, 4.5), (3.6, c, 4.5), (3.6, c, t)], .28, flanges=(.03, .97), **kw)
    k.pipe([(CX + 2.95, c, t), (CX + 2.95, c, 3.3), (8.75, c, 3.3), (8.75, 6.3, 3.3), (6.3, 6.3, 3.3), (6.3, 7.4, 3.3)], .28, flanges=(.9,), **kw)
    for q, z in ((2.2, 4.1), (3.6, 4.5)): k.beam((q + .55, -5.3, .15), (q + .55, -5.3, z - .4), .16, 'frame') if q > 3 else None; k.beam((q - .4 if q < 3 else q + .65, -2.9 if q < 3 else -5.3, z - .4), (q + .4 if q < 3 else q - .4, -2.9 if q < 3 else -5.3, z - .4), .16, 'frame')
    k.beam((1.85, -2.9, .15), (1.85, -2.9, 3.7), .16, 'frame'); [k.beam((8.75, q, .15), (8.75, q, 3.0), .18, 'frame') for q in (-5.3, -.9, 4.2)]


def yard(k):
    """Sulfur pit with its pumps, the forming belt, and the open yard of solid sulfur."""
    k.tag = 'sulfur pit'; x0, x1, y0, y1, zt = 1.7, 8.2, -9.9, -8.3, 1.; k.box(((x0 + x1) / 2, (y0 + y1) / 2, .55), (x1 - x0, y1 - y0, .9), 'concrete', CONCRETE, bevel=.05, grid=1.2)
    for i in range(3): q = x0 + 1.1 + i * 2.15; k.box((q, y0 + .8, zt + .05), (1.5, 1.2, .1), YELLOW); [k.box((q + s * .5, y0 + .8, zt + .14), (.06, .5, .08), 'dark', bevel=0) for s in (-1, 1)] if not k.lod else None
    for i, yy in enumerate(CONY):  # jacketed run-down lines from each condenser, through a look box
        q = 2.75 + i * .75; k.pipe([(q, yy, CZ - .7), (q, yy, .55), (q, y1 + .55, .55), (q, y1 + .55, 1.5), (q, y1 - .35, 1.5), (q, y1 - .35, .95)], .12, YELLOW, PAINT, bend=.22, flanges=(.06, .5, .97)); k.box((q, y1 + .55, 1.35), (.3, .3, .34), 'steel', GALV)
    k.cyl((7.7, -8.7, 1.), (7.7, -8.7, 3.6), .09, 'steel', GALV); k.cyl((7.7, -8.7, 3.6), (7.7, -8.7, 3.75), .24, 'steel', GALV, r2=.05)
    k.cyl((7.1, -9.4, 1.), (7.1, -9.4, 1.7), .24, 'grey'); k.cyl((7.1, -9.4, 1.7), (7.1, -9.4, 2.5), .3, 'blue', step=.3); k.pipe([(7.1, -9.65, 1.4), (7.1, -10.3, 1.4), (1.1, -10.3, 1.4), (1.1, -9.3, 1.4), (1.1, -9.3, 1.75)], .1, YELLOW, PAINT, bend=.22, flanges=(.5,)); [k.beam((q, -10.3, .15), (q, -10.3, 1.28), .1, 'dark', 'L') for q in (2., 4., 6.)]
    # forming belt: sulfur sets on the cooled flat run, then climbs to the pile
    k.tag = 'forming belt'; bx = V(1.7, -8.8, 2.); mid = V(-.6, -8.8, 2.); top = V(-5.1, -8.8, 4.4); k.box((.9, -8.8, 1.95), (1., 1.3, .5), 'grey', bevel=.04)
    for a, b in ((bx, mid), (mid, top)):
        d = unit(b - a); M = np.array([d, V(0, 1, 0), np.cross(d, V(0, 1, 0))]); L = np.linalg.norm(b - a); c = (a + b) / 2; up = V(0, 0, 1)
        k.box(c - up * .08, (L, .8, .07), 'black', axes=M, bevel=0); k.box(c - up * .03, (L, .55, .06), YELLOW, axes=M, bevel=0, grid=.8); [k.box(c + V(0, s * .48, -.12), (L, .1, .36), 'blue', axes=M, bevel=.02) for s in (-1, 1)]
        for i in range(int(L / .6) if not k.lod else 0): p = a + d * (.3 + i * .6) - up * .2; k.cyl(p - V(0, .42, 0), p + V(0, .42, 0), .06, 'galv', GALV, seg=7)
    for p in (bx - V(.2, 0, 0), mid, mid + (top - mid) * .5, top - (top - mid) * .04): [k.beam((p[0], p[1] + s * .55, .15), (p[0], p[1] + s * .5, p[2] - .2), .15, 'blue') for s in (-1, 1)]; k.beam((p[0], p[1] - .5, p[2] - .35), (p[0], p[1] + .5, p[2] - .35), .13, 'blue')
    k.cyl(top - V(0, .5, .1), top + V(0, .5, -.1), .16, 'grey'); k.box(top + V(-.05, .72, -.1), (.5, .4, .4), 'blue'); k.box(top - V(.28, 0, .25), (.4, .9, .7), 'grey', bevel=0); k.lathe([(.12, 0), (.2, -1.0)], top - V(.3, 0, .5), (0, 0, 1), YELLOW, seg=8)
    # the yard: walls on three sides, open to the south, with a pile drawn as one height field
    k.tag = 'sulfur'; X0, X1, Y0, Y1 = -11.2, -1.7, -11.2, -5.9; h = 1.5; k.box(((X0 + X1) / 2, Y1 - .12, .15 + h / 2), (X1 - X0, .25, h), 'concrete', CONCRETE, grid=1.); k.box((X0 + .12, (Y0 + Y1) / 2 - .12, .15 + h / 2), (.25, Y1 - Y0 - .25, h), 'concrete', CONCRETE, grid=1.)
    k.box(((X0 + X1) / 2, (Y0 + Y1) / 2, .17), (X1 - X0, Y1 - Y0, .06), '#cdb84a', CONCRETE, bevel=0, grid=1.2)
    for i in range(6): k.box((X0 + 1. + i * 1.65, Y1 + .1, .15 + h * .45), (.2, .3, h * .9), 'concrete', CONCRETE)
    g = [.14, .27, .55][k.lod]; xs, ys = np.arange(X0 + .25, X1 + .01, g), np.arange(Y0 + .1, Y1 - .2, g); gx, gy = np.meshgrid(xs, ys); Z = np.full(gx.shape, -.3)
    for ax, ay, cx, cy, H in ((-5.4, -8.5, -5.4, -8.5, 2.55), (-10.2, -7.6, -7.2, -7.5, 1.9), (-9.6, -9.2, -9.4, -7.4, 1.5)):  # ridges: a line and a peak height, falling at the angle loose sulfur rests at
        ab = V(cx - ax, cy - ay); u = np.clip(((gx - ax) * ab[0] + (gy - ay) * ab[1]) / max(ab @ ab, 1e-6), 0, 1); dist = np.hypot(gx - ax - ab[0] * u, gy - ay - ab[1] * u); Z = np.maximum(Z, H - .1 - .82 * (np.sqrt(dist ** 2 + .1) - .31))
    def noise(s, seed):
        rng = np.random.default_rng(seed); G = rng.uniform(-1, 1, (64, 64)); a, b = (gx + 12) / s, (gy + 12) / s; i, j = a.astype(int), b.astype(int); f, e = a - i, b - j; f, e = f * f * (3 - 2 * f), e * e * (3 - 2 * e); return (G[i, j] * (1 - f) + G[i + 1, j] * f) * (1 - e) + (G[i, j + 1] * (1 - f) + G[i + 1, j + 1] * f) * e
    Z = Z + (.16 * noise(1.1, 3) + .07 * noise(.45, 5)) * (Z > 0); bite = np.hypot(gx + 7.6, gy + 10.6); Z = np.minimum(Z, np.maximum(0, (bite - 1.5) * 1.6)); Z = np.maximum(Z, -.02); gz, gw = np.gradient(Z, g); N = np.stack([-gw, -gz, np.ones_like(Z)], -1); N /= np.linalg.norm(N, axis=-1)[..., None]; nx = len(xs)
    F = [t for j in range(len(ys) - 1) for i in range(nx - 1) if Z[j:j + 2, i:i + 2].max() > .0 for o in (j * nx + i,) for t in ((o, o + 1, o + nx + 1), (o, o + nx + 1, o + nx))]; k.add(np.stack([gx, gy, Z + .2], -1).reshape(-1, 3), N.reshape(-1, 3), np.stack([gx, gy], -1).reshape(-1, 2) + 20, F, YELLOW)
    if not k.lod:
        rng = np.random.default_rng(8)
        for _ in range(46): q = V(rng.uniform(X0 + .6, X1 - .3), rng.uniform(Y0 + .2, -9.4), .24); s = rng.uniform(.08, .24); k.box(q, (s, s * .8, s * .7), YELLOW, yaw=rng.uniform(0, 90), bevel=.03)
    loader(k, -7.7, -10.35, 90)


def loader(k, x, y, yaw):
    """Small orange wheel loader with a bucket of sulfur."""
    k.tag = 'loader'; d, z = polar(1, yaw), V(0, 0, 1); n = V(-d[1], d[0], 0); at = lambda a, b, h: V(x, y, .2) + d * a + n * b + z * h; M = lambda t: np.array([d * math.cos(t) + z * math.sin(t), n, -d * math.sin(t) + z * math.cos(t)])
    for a in (-.62, .5):
        for s in (-1, 1): c = at(a, s * .5, .36); k.lathe([(.12, -.13), (.3, -.14), (.36, -.09), (.36, .09), (.3, .14), (.12, .13)], c, n, 'black', seg=[16, 9, 6][k.lod]); k.cyl(c - n * .135, c + n * .135, .15, 'rail', seg=[10, 6, 5][k.lod])
    k.box(at(-.62, 0, .72), (.95, .72, .5), 'orange', yaw=yaw, bevel=.05); k.box(at(.3, 0, .6), (.8, .5, .34), 'orange', yaw=yaw); k.box(at(-.12, 0, 1.2), (.62, .66, .74), 'black', yaw=yaw); k.box(at(-.12, 0, 1.6), (.76, .78, .08), 'orange', yaw=yaw)
    for a in (-.42, .18): [k.box(at(a, s * .34, 1.2), (.06, .06, .76), 'orange', yaw=yaw, bevel=0) for s in (-1, 1)]
    k.cyl(at(-.85, .22, .95), at(-.85, .22, 1.4), .04, 'dark', seg=6); k.box(at(-1.12, 0, .55), (.12, .7, .3), 'dark', yaw=yaw)
    for s in (-1, 1): k.box(at(.85, s * .27, .62), (.95, .08, .14), 'orange', axes=M(-.35), bevel=0)
    b = at(1.35, 0, .32); k.box(b - d * .2, (.06, 1.15, .5), 'dark', yaw=yaw, bevel=0); k.box(b - z * .22 + d * .08, (.6, 1.15, .05), 'dark', yaw=yaw, bevel=0); [k.box(b + n * s * .56 + d * .05, (.5, .04, .42), 'dark', yaw=yaw, bevel=0) for s in (-1, 1)]; k.box(b + d * .06 - z * .02, (.42, 1.05, .32), YELLOW, axes=M(.35), bevel=.1)


def incinerator(k):
    k.tag = 'incinerator'; y, z = 8.6, 2.6; k.lathe([(0, 0), (.55, 0), (.55, .4), (1.05, .8), (1.05, 1.7), (1.05, 2.6), (.75, 3.), (.75, 3.6)], (4.9, y, z), (1, 0, 0), 'casing', CASING); [k.lathe([(1.05, -.07), (1.18, -.07), (1.18, .07), (1.05, .07)], (4.9 + q, y, z), (1, 0, 0), 'red') for q in (.9, 1.7, 2.5)]; k.box((6.3, y, .85), (.45, 1.8, 1.5), 'concrete', CONCRETE); k.disc((4.89, y, z), (-1, 0, 0), .2, 'fire', FIRE)
    k.pipe([(5.1, y - .5, z), (5.1, y - .95, z), (5.1, y - .95, .5), (5.1, y - 1.9, .5)], .08, 'orange', PAINT, bend=.2)
    k.box((9., y, .5), (2.6, 2.6, .8), 'concrete', CONCRETE, bevel=.05); tall_stack(k, 9., y, .9, 31, .86, 16.); core(k, .85, 2., (6.6, y, z), '#ffb24a', '#ff7a2a', True)


def utilities(k):
    k.tag = 'amine tank'; x, y, r = 10.35, -9.4, 1.01; k.cyl((x, y, .15), (x, y, .5), r + .15, 'concrete', CONCRETE); k.lathe([(r, 0), (r, 1.), (r, 2.), (r, 3.)] + [(a, 3. + b) for a, b in k.head(r, .35)[1:]], (x, y, .5), (0, 0, 1), 'white'); k.lathe([(r + .003, 0), (r + .03, 0), (r + .03, .3), (r + .003, .3)], (x, y, 2.9), (0, 0, 1), 'green'); k.ladder((x, y - r - .12, .3), 3.3, (0, -1, 0), cage=False)
    s = .7; k.tag = 'pumps'; [k.pump(q, -7.05, 90, s, ('blue', 'green')[i], lift=1.9) for i, q in enumerate((9.75, 10.95))]
    yy = -7.05 + 1.9 * s; k.pipe([(10.95, yy, .15 + 2.5 * s), (9.75, yy, .15 + 2.5 * s), (9.15, yy, .15 + 2.5 * s), (9.15, y, .15 + 2.5 * s), (x - r + .05, y, .15 + 2.5 * s)], .13, 'steel', GALV, bend=.3, caps=True); yy = -7.05 + .86 * s; k.pipe([(9.75, yy, .15 + 2.5 * s + .3), (10.95, yy, .15 + 2.5 * s + .3)], .12, 'steel', GALV, caps=True); [k.pipe([(q, yy, 1.8), (q, yy, 2.2)], .11, 'steel', GALV) for q in (9.75, 10.95)]; k.pipe([(10.35, yy, 2.2), (10.35, -5.5, 2.2)], .12, 'steel', GALV)


def build(lod):
    k = site(lod, 3, 3); amine(k); bridge(k); claus(k); converters(k); yard(k); incinerator(k); utilities(k)
    lamps(k, [(-5, -5.2, 6.5), (4.5, -5.4, 5.5)]); poles(k, ((-11.4, -1.75), (11.2, -11.1), (-11.3, 11.)))
    k.tag = 'site'; k.lamp(-1.2, -10.9, .15, 6., arm=(-1, 0)); monitor(k, .2, -11., 150); return k
