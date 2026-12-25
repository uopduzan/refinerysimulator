"""Vacuum distillation, 32 x 32 m.

Flow: residue enters west, is heated in the furnace, and boils in the fat transfer line on its way to the column.
The column is very wide because the vapour is so thin. Steam ejectors, on their own tower, pull the vacuum; their
condensers drain down long legs to the hot well. Gas oil leaves from the side, cooled by the air coolers.
"""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *
from .reformer import ORANGE, bank, bridle, climb, eyewash, furnace, gantry, hose, outlet, post, radius, sheets, sleeve, station, tray

CX, CY, R = 1.8, 2., 5.                       # the column
BOOT, SECS = 6.1, [(2.1, 3.4), (R, 13.2), (3., 5.2)]


def column(k):
    k.tag = 'column'; x, y = CX, CY; rad, zc = radius(BOOT, SECS); zt = zc + 1.5; m = len(k.UV); k.shell(x, y, BOOT, SECS); sheets(k, m, .27, .6)
    k.skirt(x, y, 2.08, BOOT - .75)
    if k.lod < 2: k.lathe([(a, -b) for a, b in k.head(2.05)[::-1]], (x, y, BOOT + .02), (0, 0, 1), 'alu', CLAD)
    # concrete table under the belly: eight legs, a ring beam, and steel struts up to the shell
    for i in range(8):
        a = 22.5 + 45 * i; o = polar(1, a); p = V(x, y, 0) + o * 4.35; k.box(p + V(0, 0, 5.35), (.75, .75, 10.5), 'concrete', CONCRETE, yaw=a, grid=2.6); k.box(p + V(0, 0, .35), (1.3, 1.3, .5), 'concrete', CONCRETE, yaw=a)
        for t in (-9, 9): q = V(x, y, 11.1) + polar(4.35, a + t); e = V(x, y, 14.1) + polar(4.9, a + t); d = unit(e - q); s = polar(1, a + t + 90); k.box((q + e) / 2, (.22, .3, np.linalg.norm(e - q)), 'steel', bevel=0, grid=1., axes=np.array([np.cross(s, d), s, d]))
    k.lathe([(3.8, 0), (4.9, 0), (4.9, .75), (3.8, .75), (3.8, 0)], (x, y, 10.4), (0, 0, 1), 'concrete', CONCRETE)
    # stiffening rings keep the thin shell round against the outside air
    for z in (14.3, 18.9, 20.6, 24.6, 26.6): k.lathe([(R, -.2), (R + .1, -.2), (R + .1, -.06), (R + .3, -.06), (R + .3, .06), (R + .1, .06), (R + .1, .2), (R, .2)], (x, y, z), (0, 0, 1), 'steel', CLAD)
    for z in (31.6, 34.6): k.lathe([(3., -.08), (3.2, -.08), (3.2, .08), (3., .08)], (x, y, z), (0, 0, 1), 'steel', CLAD)
    top = zt - .55; climb(k, x, y, [(11.17, 4.85, 6.35, False), (17.2, R + .05, R + 1.6, False), (22.3, R + .05, R + 1.6, False), (27.4, R + .05, R + 1.6, False), (30.6, 3.05, 5.75, False), (top, 3.02, 4.5, True)], rad, even=(-168, -62), odd=(-134, 34), manways=False)
    if k.lod < 2:
        for z, a in ((18.4, -20), (18.4, -86), (23.5, -88), (23.5, -152), (28.4, 5), (31.8, -90)): k.manway(V(x, y, z) + polar(rad(z), a), polar(1, a), .48)
    reliefs(k, x, y, top, 2.4, (20, 60, 100)); k.tube([(x - 2.2, y - 1.8, top), (x - 2.2, y - 1.8, top + 3.), (x - 4.5, y - 3.4, top + 3.)], .11, 'rail', seg=8, caps=True); k.cyl((x - 4.35, y - 3.3, top + 2.2), (x - 4.35, y - 3.3, top + 3.), .025, 'dark', seg=4)
    for z, a in ((14.6, -76), (18.6, -50), (23.6, -72)): bridle(k, x, y, z, rad(z), a, 2.2)
    if k.lod < 2:
        [k.nozzle(V(x, y, z) + polar(R, a), polar(1, a), .1, .45, blind=True, color='steel') for z in (15.4, 21.4, 25.6) for a in (-155, -45, 8)]; [k.tube([V(x, y, .6) + polar(4.95, a), V(x, y, 11.3) + polar(4.95, a), V(x, y, 13.) + polar(5.34, a), V(x, y, 27.) + polar(5.34, a)], .035, 'galv', GALV, seg=4) for a in (39, 41, 43)]
    k.lamps += [V(x, y - 7., z + 2.2) for z in (11.2, 16.8, 27.4)] + [V(x, y - 4.6, top + 2.2)]; core(k, 4.3, 26, (x, y, 23), '#ff6a2b', '#b07a2e')
    # overhead line across to the ejector tower
    k.tag = 'ejectors'; X, Y = 8.7, 4.9; k.lathe([(1.5, 0), (.95, .8), (.95, 1.1)], (x, y, zt - .3), (0, 0, 1), 'alu', CLAD); m = len(k.UV); k.pipe([(x, y, zt + .5), (x, y, zt + 2.8), (X, Y, zt + 2.8), (X, Y, 20.1), (13.4, Y, 20.1)], .85, bend=1.7, flanges=(.012, .72), caps=True); sheets(k, m, .8, .8)
    o = unit(V(X - x, Y - y, 0)); s = V(-o[1], o[0], 0)
    for z in (21, 25.6, 33.4): r = rad(z); [k.beam(V(x, y, z) + o * r * .97 + s * q, V(X, Y, z) + s * q * .9, .2, 'dark') for q in (-1, 1)]; k.lathe([(.85, -.12), (1., -.12), (1., .12), (.85, .12)], (X, Y, z), (0, 0, 1), 'dark')
    # residue off the bottom, to the pumps
    k.tag = 'pumps'; k.pipe([(x, y - 1.7, 2.35), (x, -7.6, 2.35), (5.2, -7.6, 2.35), (5.2, -11.86, 2.35), (6., -11.86, 2.35)], .36, bend=.8, flanges=(.1, .5)); sleeve(k, (x, y - 2.16, 2.35), (0, -1, 0), .36); k.valve((x, -3.2, 2.35), (0, 1, 0), .34)


def ejector(k, p, s, h=6.2):
    """Steam ejector standing on a condenser: steam chest on top, suction chamber, throat, spreading tail."""
    k.lathe([(q * s, z * s) for q, z in ((.62, 0), (.62, .16), (.42, .16), (.42, .3), (.2, 2.5), (.2, 2.9), (.56, 4.), (.56, 5.05), (.72, 5.05), (.72, 5.3), (.2, 5.3), (.15, 5.7), (.15, h))], p, (0, 0, 1), 'blue')
    k.bolts(p + V(0, 0, 5.3 * s), (0, 0, 1), .62 * s, 10, .04, .08); k.flange(p + V(0, 0, (h - .05) * s), (0, 0, 1), .13 * s)


def ejectors(k):
    k.tag = 'ejectors'; x0, x1, y0, y1, z = 9., 14.8, 4.4, 10.2, 13.2; xm = 11.9
    for a in (x0, x1):
        for b in (y0, y1): k.beam((a, b, .15), (a, b, z - .1), .36, 'frame', up=(0, 1, 0)); k.box((a, b, .35), (.9, .9, .42), 'concrete', CONCRETE)
    for i, q in enumerate((4.6, 8.9, z - .2)):
        for b in (y0, y1): k.beam((x0, b, q), (x1, b, q), .28, 'frame')
        for a in (x0, x1): k.beam((a, y0, q), (a, y1, q), .28, 'frame')
        lo = (.3, 4.6, 8.9)[i]; f = i % 2
        for a in (x0, x1): k.beam((a, (y0, y1)[f], lo + .2), (a, (y1, y0)[f], q - .2), .18, 'frame', 'L')
        k.beam(((x0, x1)[f], y1, lo + .2), ((x1, x0)[f], y1, q - .2), .18, 'frame', 'L')
    k.deck(x0 - .25, y0 - .3, x1 + .25, y1 + .25, z, rails='nwe'); k.rail([V(x0 - .25, y0 - .3, z), V(11.9, y0 - .3, z)]); k.rail([V(12.7, y0 - .3, z), V(x1 + .25, y0 - .3, z)])
    # resting platform halfway, so neither ladder is too long
    k.deck(11.4, 2.7, 14.95, 4.1, 6.8, rails='we'); k.rail([V(11.4, 2.7, 6.8), V(13.2, 2.7, 6.8)]); k.rail([V(14., 2.7, 6.8), V(14.95, 2.7, 6.8)]); k.ladder((13.6, 2.42, .15), 6.65, (0, -1, 0)); k.ladder((12.3, 3.82, 6.8), z - 6.8, (0, -1, 0)); [k.beam((q, y0, 5.3), (q, 2.85, 6.6), .16, 'dark', 'L') for q in (11.6, 14.75)]
    # three condensers side by side, each fed by its own ejectors
    C = ((6., .8, 4.9), (7.95, .62, 4.6), (9.4, .5, 4.3))
    for i, (y, r, l) in enumerate(C):
        c = z + r + .45; k.lathe([(a, -l / 2 - b) for a, b in k.head(r)[::-1]] + [(r, l * .3)], (xm, y, c), (1, 0, 0), 'green'); k.flange((xm + l * .3, y, c), (1, 0, 0), r * .98, 'green', PAINT); k.cyl((xm + l * .3, y, c), (xm + l * .47, y, c), r, 'green', caps=False); k.flange((xm + l * .47, y, c), (1, 0, 0), r * .98, 'green', PAINT, blind=True)
        for q in (-.3, .2): k.box((xm + l * q, y, z + .3), (.3, r * 1.6, .6), 'dark', bevel=0)
    top = [z + 2 * r + .4 for _, r, _ in C]; EJ = ((10.7, 0, 1.), (12.5, 0, 1.), (11.2, 1, .72), (12.7, 2, .52))
    for x, i, s in EJ: ejector(k, V(x, C[i][0], top[i]), s)
    for x in (10.7, 12.5): k.pipe([(x, 4.9, 20.1), (x, 6., 20.1)], .5, flanges=(.45,))
    k.pipe([(13.75, 6., top[0] - .1), (13.75, 6., top[1] + 3.25), (13.75, 7.95, top[1] + 3.25), (11.3, 7.95, top[1] + 3.25)], .3, bend=.6, flanges=(.08,)); k.pipe([(10., 7.95, top[1] - .1), (10., 7.95, top[2] + 2.35), (10., 9.4, top[2] + 2.35), (12.6, 9.4, top[2] + 2.35)], .2, bend=.4, flanges=(.06,)); k.pipe([(13.4, 9.4, top[2] - .1), (13.4, 9.4, 19.6)], .13, 'steel', GALV)
    # frame that carries the suction header and the two big ejectors
    for x in (9.5, 14.35): k.beam((x, 6.9, z), (x, 6.9, 21.2), .24, 'frame', up=(0, 1, 0)); k.beam((x, 6.9, 18.9), (x, 4.2, 18.9), .24, 'frame'); k.beam((x, 6.9, 17.2), (x, 4.4, 18.8), .14, 'frame', 'L')
    k.beam((9.5, 6.9, 19.3), (14.35, 6.9, 19.3), .22, 'frame'); k.beam((9.5, 6.9, 21.1), (14.35, 6.9, 21.1), .22, 'frame'); k.beam((9.5, 4.3, 19.), (14.35, 4.3, 19.), .22, 'frame')
    # motive steam: one riser, one header, a valved drop to every ejector
    hs = 22.6; X = 14.55; k.pipe([(X, 3.9, 5.2), (X, 4.75, 5.2), (X, 4.75, hs), (10.7, 4.75, hs), (10.7, 6., hs), (10.7, 6., top[0] + 6.2)], .14, bend=.3, **ORANGE); k.pipe([(12.5, 4.75, hs), (12.5, 6., hs), (12.5, 6., top[0] + 6.2)], .11, bend=.3, **ORANGE)
    for x, i, s in EJ[2:]: zz = top[i] + 6.2 * s; k.pipe([(X, 4.75, zz + .7), (X, C[i][0], zz + .7), (x, C[i][0], zz + .7), (x, C[i][0], zz)], .09, bend=.25, **ORANGE); k.valve((X - .7, C[i][0], zz + .7), (1, 0, 0), .09)
    [k.valve((x, 5.4, hs), (0, 1, 0), .11) for x in (10.7, 12.5)]
    # long drain legs, sealed in the hot well; cooling water risers on the back
    for x, y, r, zz in ((10.6, 6., .2, 7.), (11.9, 7.95, .17, 5.8), (13.2, 9.4, .14, 4.4)): k.pipe([(x, y, z + .5), (x, y, zz), (x, 7.4, zz - abs(y - 7.4)), (x, 7.4, 2.9)], r, 'steel', GALV, bend=.4)
    ground_drum(k, 11.9, 7.4, 5., .95, hot='#b07a2e', cool='#9fd6f0', z=2.15); k.pipe([(11.9, 6.6, 1.5), (11.9, 5.6, 1.5), (11.9, 5.6, .8), (9.6, 5.6, .8)], .14, 'steel', GALV, bend=.3); k.pump(9.4, 1.6, 90, .8, 'green', lift=1.3); k.pipe([(9.4, 3.1, 1.6), (9.4, 5.6, .8)], .12, 'steel', GALV)
    for x, r in ((10.2, .22), (13.6, .22)): k.pipe([(x, 10.72, .15), (x, 10.72, 14.5), (x, 9.8, 14.5)], r, 'green', PAINT, bend=.5); k.valve((x, 10.72, 1.6), (0, 0, 1), r, up=(0, 1, 0))
    k.lamps += [V(xm, 4., z + 2.4), V(xm, 4., 20.6)]


def heater(k):
    k.tag = 'heater'; x, y, w, d = -8.6, -6., 6.8, 9.; z1, cz, ct = furnace(k, x, y, w, d, 8., 30., conv=3.2, foot=10.4); S = y - d / 2; z = 6.2; a, b = x - w / 2 - .1, x + w / 2 + .1
    # front platforms, with stairs to the lower one
    k.deck(a, S - 1.45, b, S - .24, z, rails=''); k.rail([V(a, S - .24, z), V(a, S - 1.45, z), V(a + .5, S - 1.45, z)]); k.rail([V(a + 1.6, S - 1.45, z), V(b, S - 1.45, z), V(b, S - .24, z)]); k.deck(a + .45, S - 2.5, a + 1.55, S - 1.45, z, rails='sw', beams=False); k.stairs((b + .2, S - 2., .15), (a + 1.5, S - 2., z))
    k.deck(a, S - 1.45, b, S - .24, z1, rails='w'); k.rail([V(a, S - 1.45, z1), V(b, S - 1.45, z1)]); k.ladder((b + .28, S - .85, z), z1 - z, (1, 0, 0)); k.deck(b, S - 1.45, b + 1., S - .24, z, rails='nse', beams=False)
    [k.beam((q, S - 1.38, .15), (q, S - 1.38, z1 - .2), .22, 'frame') for q in (a + .12, x, b - .12)]; k.beam((b + .9, S - .85, .15), (b + .9, S - .85, z - .1), .2, 'frame'); k.lamps += [V(x, S - 1.3, z + 2.2), V(x, S - 1.3, z1 + 2.2)]
    # residue in: through its control valve, up the wall, and into the convection bank
    port(k, -1, 2, [(-13., -4, PORT_Z), (-13., -4, 13.4), (x - 1.2, -4, 13.4)], .32); k.tag = 'heater'; [k.beam((-12.1, -4, q), (-13., -4, q), .14, 'dark') for q in (5., 8.8)]
    k.pipe([(x + 3.4 * .84, S - .3, 1.1), (x + 3.4 * .84, S - .3, .8), (-4.2, S - .3, .8), (-4.2, -6.9, .8), (-4.2, -6.9, 4.9)], .13, bend=.3, **ORANGE)
    k.pipe([(x - 3.4 * .84, -.6, 1.1), (x + 3.4 * .84, -.6, 1.1)], .12, caps=True, **ORANGE)
    for i in range(4): q = x + (i - 1.5) * .7; k.pipe([(q, -1.95, cz + .6 + i % 2), (q, -.75, cz + .6 + i % 2), (x + (i - 1.5) * 1.5, -.75, 9.), (x + (i - 1.5) * 1.5, -1.6, 9.)], .16, bend=.4)   # crossovers, convection to radiant
    # transfer line: starts fat, gets fatter, enters just above the bottom cone
    k.tag = 'transfer'; Y = -6.2; outlet(k, (-5.2, Y, 8.4), (1, 0, 0), .75, .7); m = len(k.UV); k.pipe([(-4.6, Y, 8.4), (-2.6, Y, 8.4)], .75); k.lathe([(.75, 0), (1.1, 1.)], (-2.65, Y, 8.4), (1, 0, 0), 'alu', CLAD); ye = CY - math.sqrt(R * R - 1.6 ** 2); k.pipe([(-1.7, Y, 8.4), (.2, Y, 8.4), (.2, Y, 15.), (.2, ye + .5, 15.)], 1.1, bend=1.75, flanges=(.93,)); sheets(k, m, .8, .7)
    k.lathe([(1.1, 0), (1.45, 0), (1.45, .12), (1.1, .12)], (.2, ye - .1, 15.), (0, -1, 0), 'steel', GALV)
    for q in (-3.6, .2): [k.beam((q, yy, .15), (q, yy, 7.), .3, 'frame') for yy in (-7.6,)]; k.beam((q, -7.6, 7.), (q, -4., 7.), .3, 'frame'); k.box((q, -7.6, .3), (.65, .65, .32), 'concrete', CONCRETE); k.box((q, Y, 7.2), (.5, .9, .2), 'dark', bevel=0)


def pumparound(k):
    """Gas oil is drawn from the side, pumped through the air coolers, and part of it goes back in."""
    x, y = -8.8, 10.2; k.tag = 'coolers'; l, z = 6.4, 6.6; coolers(k, x, y, 2, 5., l, z, fans=2, walk=False, lines=False); k.deck(x - 5.2, y - l / 2 - 1.4, x + 5.2, y - l / 2 - .05, z, rails='sw'); k.rail([V(x + 5.2, y - l / 2 - 1.4, z), V(x + 5.2, y - l / 2 - 1.1, z)]); k.ladder((x + 5.48, y - l / 2 - .7, .15), z - .15, (1, 0, 0)); [k.beam((q, y - l / 2 - 1.3, .15), (q, y - l / 2 - 1.3, z - .2), .2, 'frame') for q in (x - 5, x, x + 5)]; k.lamps.append(V(x, y - l / 2 - 1.2, z + 2.2))
    ya, yb = y - l / 2 + .3, y + l / 2 - .3; k.pipe([(-14.6, ya, 8.6), (x + 4.9, ya, 8.6)], .36, caps=True); k.pipe([(x - 4.9, yb, 8.2), (-1.7, yb, 8.2)], .32, caps=True)
    for i in (-1, 1): [k.pipe([(x + i * 2.5 + q, ya, 8.6), (x + i * 2.5 + q, ya, z + .7)], .16) for q in (-1.2, 1.2)]; k.pipe([(x + i * 2.5 - 1.2, yb, 8.2), (x + i * 2.5 - 1.2, yb, z + .7)], .16)
    # draw, pumps, and the riser to the cooler header
    k.tag = 'column'; P = V(CX, CY, 0); o = polar(1, 173); q = P + o * (R + .85); sy = 1.2 + 1.83 * .95; k.pipe([P + o * R + V(0, 0, 25.4), q + V(0, 0, 25.4), q + V(0, 0, 3.6), (q[0], sy, 3.6), (q[0], sy, 2.35), (-7.4, sy, 2.35)], .32, bend=.6, flanges=(.02, .5)); pumps(k, (-12.2, -10.2, -8.2), 1.2); k.tag = 'column'
    k.pipe([(-12.9, 1.2 + .83 * .95, 2.45), (-14.6, 1.2 + .83 * .95, 2.45), (-14.6, 1.2 + .83 * .95, 8.6), (-14.6, ya, 8.6)], .3, bend=.6, flanges=(.1,))
    # cold return, high on the shell, and the product line round the back
    e = polar(1, 125); q = P + e * (R + .85); k.pipe([(-1.7, yb, 8.2), (-1.7, 9., 8.2), (q[0], q[1], 8.2), q + V(0, 0, 26.), P + e * R + V(0, 0, 26.)], .28, bend=.6, flanges=(.98,)); k.control_valve((-1.7, 11.2, 8.2), (0, 1, 0), .22)
    for a, r, zf, pts in ((150, .24, 20., [(-3.26, 4.9, 2.35), (-5.6, 4.9, 2.35), (-5.6, sy, 2.35)]), (100, .3, 21., [(.78, 7.76, 5.2), (.78, yb, 5.2)])): e = polar(1, a); q = P + e * (R + .85); k.pipe([P + e * R + V(0, 0, zf), q + V(0, 0, zf)] + [V(q[0], q[1], pts[0][2])] + [V(*p) for p in pts[1:]], r, bend=.5, flanges=(.03,)); k.valve(q + V(0, 0, 7.), (0, 0, 1), r, up=e)
    for a, r, tops in ((173, .32, (15., 20.)), (125, .28, (14.6, 19., 23.)), (150, .24, (15., 18.)), (100, .3, (15., 18.))): e = polar(1, a); [k.box(P + e * (R + .42) + V(0, 0, q), (.9, .14, .14), 'dark', yaw=a, bevel=0) for q in tops]
    k.tag = 'products'; port(k, 1, 0, [(12.9, 12, PORT_Z), (12.9, yb, PORT_Z), (12.9, yb, 5.2), (-2.4, yb, 5.2), (-2.4, yb, 8.2)], .28); k.tag = 'products'; [post(k, q, yb, 4.8, .8) for q in (-.6, 6.6, 11.6)]


def south(k):
    """Low equipment in front: rack, preheat exchangers, pumps, control stations, steam generator."""
    k.tag = 'pipe rack'; ya, yb = -6.2, -4.; xs = np.linspace(-1.9, 13.6, 4); gantry(k, xs, ya + .25, yb, (4.4,)); zz = 4.55
    for y, r, c, s, x0, x1 in ((-5.55, .26, 'alu', CLAD, -2.2, 13.9), (-5., .17, 'green', PAINT, -2.2, 13.9), (-4.55, .2, 'alu', CLAD, -2.2, 13.9)): k.pipe([(x0, y, zz + r), (x1, y, zz + r)], r, c, s, flanges=(.42,), caps=True); [k.shoe((q, y, zz + r), r) for q in xs]
    tray(k, -2.2, 13.9, -4.2 + .02, 5.3, .5); [k.box((q, -4.18, 4.9), (.1, .5, .7), 'dark', bevel=0) for q in xs]
    k.pipe([(-4.2, -6.9, 4.9), (-4.2, -5.0, 4.9), (-2.2, -5., 4.72)], .13, bend=.3, **ORANGE); [station(k, q, -5.2, 4.7) for q in (6.4, 11.2)]
    for x, c in ((-2.2, 'green'), (.6, 'casing'), (3.4, 'green')): bank(k, x, -11.3, 6., .7, c, [(x, -9.02, 6.5), (x, -5.55, 6.5), (x, -5.55, 5.)], [(x, -13.52, 6.3), (x + 1.2, -13.52, 6.3), (x + 1.2, -13.52, .9), (x + 1.2, -8.4, .9), (x + 1.2, -8.4, 5.6), (x + 1.2, -4.55, 5.6), (x + 1.2, -4.55, 4.9)]); k.valve((x + 1.2, -13.52, 3.1), (0, 0, 1), .2, up=(0, -1, 0))
    pumps(k, (6.6, 8.8, 11.), -13.6); port(k, 1, 3, [(12.7, -12, PORT_Z), (12.7, -12.81, PORT_Z), (11.6, -12.81, 2.45)], .36)
    k.tag = 'slop drum'; ground_drum(k, 9.4, -8.7, 5.2, .95, 'steel', PAINT, '#7a4a26', '#b07a2e'); k.lathe([(.32, 0), (.32, .1), (0, .1)], (9.4, -8.7, 3.4), (0, 0, 1), 'steel', GALV); k.pipe([(8.1, -8.7, 3.), (8.1, -8.7, 3.8), (8.1, -5.55, 3.8), (8.1, -5.55, 4.6)], .15, 'steel', GALV, bend=.3)
    # residue heat makes the steam that drives the ejectors
    k.tag = 'steam generator'; kettle(k, 11.2, -.6, 5.4, .85, 0); k.pipe([(10.4, -.6, 2.8), (10.4, -.6, 5.2), (14.55, -.6, 5.2), (14.55, 4., 5.2)], .17, bend=.4, flanges=(.06,), **ORANGE); k.control_valve((12.6, -.6, 5.2), (1, 0, 0), .15); post(k, 14.55, 1.6, 4.95, .6, along='x'); reliefs(k, 9., -.6, 2.75, .01, (0,)); bridle(k, 11., -.6, 1.4, .84, -90, 1.5); k.pipe([(13.6, -.6, 1.4), (13.6, -.6, .9), (13., -4.55, .9), (13., -4.55, 4.6)], .2, bend=.35)
    building(k, 3.4, 11., 6., 3., 3., roof='green')
    poles(k, ((-15.2, -14.9), (15.2, -8.4), (-15.2, 14.9), (7.4, 14.9))); monitor(k, 4.7, -14.7, 160); monitor(k, -14.6, -9.6, -60); monitor(k, 14.7, 1.4, 180); hose(k, 6.8, -10.4); hose(k, -6., 3.6); eyewash(k, 13.4, -10.2)


def build(lod):
    k = site(lod, 4, 4); column(k); ejectors(k); heater(k); pumparound(k); south(k); return k
