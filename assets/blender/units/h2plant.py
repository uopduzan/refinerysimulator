"""Hydrogen plant, 24 x 24 m: steam-methane reformer and pressure-swing adsorbers.

Flow: natural gas enters from the ground at the west, is cleaned of sulfur in two small vessels, mixed with
steam, and cracked in the catalyst tubes of the box furnace. The hot gas raises steam in a boiler, goes
through the shift reactor and the cooler, drops its water, and is purified in the adsorbers. Hydrogen
leaves east; the tail gas goes back to the furnace burners. Flue gas heats a coil duct on its way to the stack.
"""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *

FX, FY, FW, FD, Z0, ZT = -6.4, 5.4, 8.4, 8.6, 2.6, 12.  # furnace centre, size, floor, roof


def tall_stack(k, x, y, z0, z1, r, deck):
    """Stack whose warning bands are part of the shaft, with a rain cap ring and one platform."""
    n = [44, 20, 11][k.lod]; at = lambda z: r + (r * .86 - r) * (z - z0) / (z1 - z0); top = z1 - 4.4
    k.lathe([(at(z), z - z0) for z in np.linspace(z0, top, [20, 9, 3][k.lod])], (x, y, z0), (0, 0, 1), 'steel', HOT, seg=n)
    for i, c in enumerate(('red', 'white', 'red')): a = top + i * 1.3; k.lathe([(at(a), 0), (at(a + .65), .65), (at(a + 1.3), 1.3)], (x, y, a), (0, 0, 1), c, seg=n)
    rt = at(z1); k.lathe([(rt, -.5), (rt + .1, -.5), (rt + .1, 0), (rt * .86, 0), (rt * .86, -2)], (x, y, z1), (0, 0, 1), 'dark', HOT, seg=n); k.disc((x, y, z1 - 1.8), (0, 0, 1), rt * .9, 'black')
    for z in np.arange(z0 + 4, top - 1, 4.2): k.lathe([(at(z), -.1), (at(z) + .12, -.1), (at(z) + .12, .1), (at(z), .1)], (x, y, z), (0, 0, 1), 'dark', HOT, seg=n); k.bolts((x, y, z + .1), (0, 0, 1), at(z) + .07, 20, .03, .05)
    k.lathe([(r + .45, 0), (r + .45, .1), (r + .02, .1)], (x, y, z0), (0, 0, 1), 'steel', seg=n); k.bolts((x, y, z0 + .1), (0, 0, 1), r + .28, 16, .06, .18)
    for i in range(8 if k.lod < 2 else 0): a = 45 * i + 22; k.box(V(x, y, z0 + .4) + polar(r + .2, a), (.4, .05, .7), 'steel', bevel=0, yaw=a)
    k.ring_deck((x, y, deck), r + .03, r + 1.15, 0, 360, gaps=((-105, -75),)); f = .15 if z0 < 1 else z0; k.ladder((x, y - r - 1.2, f), deck - f, (0, -1, 0)); [k.beam((x + s * .27, y - r - 1.18, z), (x + s * .27, y - r + .1, z), .08, 'dark', 'L') for z in np.arange(z0 + 2.6, deck - 1, 3.) for s in (-1, 1)] if k.lod < 2 else None
    for a in (30, 150): p = V(x, y, deck + 1.2) + polar(at(deck), a); k.nozzle(p, polar(1, a), .09, .35, blind=True, color='steel')
    k.lamps.append(V(x, y - r - .9, deck + 2.2)); k.stacks.append(V(x, y, z1 + .2))


def furnace(k):
    k.tag = 'furnace'; x, y, w, d = FX, FY, FW, FD; x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    for a in (-1, 0, 1):
        for b in (-1, -.33, .33, 1): k.box((x + a * (w / 2 - .35), y + b * (d / 2 - .35), Z0 / 2 + .1), (.55, .55, Z0), 'concrete', CONCRETE)
    k.box((x, y, (Z0 + ZT) / 2), (w, d, ZT - Z0), 'casing', CASING, bevel=.05, grid=.9)
    n = 6
    for i in range(n + 1):
        for s in (-1, 1): q = x0 + w * i / n; k.beam((q, y + s * (d / 2 + .1), Z0), (q, y + s * (d / 2 + .1), ZT), .24, 'red', up=(1, 0, 0)); q = y0 + d * i / n; k.beam((x + s * (w / 2 + .1), q, Z0), (x + s * (w / 2 + .1), q, ZT), .24, 'red', up=(0, 1, 0))
    for z in (Z0, 5.7, 8.9, ZT):
        for s in (-1, 1): k.beam((x0 - .1, y + s * (d / 2 + .12), z), (x1 + .1, y + s * (d / 2 + .12), z), .22, 'red'); k.beam((x + s * (w / 2 + .12), y0, z), (x + s * (w / 2 + .12), y1, z), .22, 'red')
    # catalyst tubes stand through the roof in four rows, each fed by pigtails from the header beside it
    m = [15, 9, 5][k.lod]; rows = [y - 3., y - 1., y + 1., y + 3.]; zh = ZT + 2.
    for yy in rows:
        k.box((x, yy, ZT + .06), (w - .5, .55, .14), 'dark', HOT, bevel=0); k.pipe([(x0 + .3, yy + .62, zh), (-1.1, yy + .62, zh)], .17, flanges=(.93,)); k.disc((x0 + .3, yy + .62, zh), (-1, 0, 0), .17, 'alu', CLAD)
        for i in range(m):
            q = x0 + .5 + i * (w - 1.) / (m - 1); k.cyl((q, yy, ZT), (q, yy, ZT + 1.05), .13, 'rust', HOT, caps=False); k.lathe([(.13, 0), (.22, 0), (.22, .16), (0, .16)], (q, yy, ZT + 1.0), (0, 0, 1), 'steel', GALV, seg=[12, 7, 5][k.lod]); k.bolts((q, yy, ZT + 1.16), (0, 0, 1), .17, 6, .022, .05)
            if k.lod < 2: k.tube([(q, yy + .1, ZT + .72), (q, yy + .34, ZT + .72), (q, yy + .34, zh + .42), (q, yy + .62, zh + .42), (q, yy + .62, zh + .1)], .035, 'steel', GALV, bend=.13, seg=6)
            if i % 2 == 0 and k.lod == 0: k.cyl((q, yy, ZT + 1.16), (q, yy, ZT + 3.1), .022, 'galv', GALV, seg=4, caps=False); k.lathe([(0, 0), (.09, 0), (.09, .5), (0, .5)], (q, yy, ZT + 2.4), (0, 0, 1), 'rail', seg=8)  # spring hanger
        k.beam((x0 - .1, yy, ZT + 3.2), (x1 + .1, yy, ZT + 3.2), .18, 'red')
    for q in (x0, x, x1):  # hanger frame over the tubes
        for yy in (y0, y1): k.beam((q, yy, ZT), (q, yy, ZT + 3.5), .24, 'red', up=(1, 0, 0))
        k.beam((q, y0 - .1, ZT + 3.42), (q, y1 + .1, ZT + 3.42), .26, 'red'); [k.beam((q, yy, ZT + 2.2), (q, yy - s * 1.2, ZT + 3.35), .12, 'red', 'L') for yy, s in ((y0, -1), (y1, 1))]
    for yy in (y0, y1): k.beam((x0, yy, ZT + 3.42), (x1, yy, ZT + 3.42), .22, 'red')
    # roof burners between the rows, fed with orange fuel lines
    nb = [6, 6, 3][k.lod]
    for yy in (y - 2.05, y, y + 2.05):
        k.pipe([(x0 + .5, yy - .3, ZT + .95), (-1.7, yy - .3, ZT + .95)], .09, 'orange', PAINT)
        for i in range(nb):
            q = x0 + .9 + i * (w - 1.8) / (nb - 1); k.lathe([(.36, 0), (.36, .3), (.24, .42), (.24, .62), (0, .62)], (q, yy, ZT), (0, 0, 1), 'dark', seg=[14, 9, 6][k.lod]); k.lathe([(.37, .06), (.4, .06), (.4, .16), (.37, .16)], (q, yy, ZT), (0, 0, 1), 'fire', FIRE, seg=14) if not k.lod else None
            if k.lod < 2: k.tube([(q + .2, yy - .3, ZT + .95), (q + .2, yy - .3, ZT + .52), (q + .1, yy, ZT + .52)], .035, 'orange', seg=6)
    k.rail([V(x1, y1 + .02, ZT + .12), V(x0, y1 + .02, ZT + .12), V(x0, y0, ZT + .12)])
    # feed header (high) and fuel header (low) along the east edge of the roof
    k.tag = 'feed header'; k.pipe([(-1.1, -1.0, 1.1), (-1.1, .1, 1.1), (-1.1, .1, zh), (-1.1, y1 + .3, zh)], .28, bend=.6, flanges=(.2,), caps=True); k.pipe([(8.8, -6.2, 8.4), (8.8, -6.2, 9.), (8.8, -4.1, 9.), (8.8, -4.1, 4.87), (-.3, -4.1, 4.87), (-.3, -.4, 4.87), (-.3, -.4, ZT + .95), (-1.7, -.4, ZT + .95), (-1.7, y + 2.4, ZT + .95)], .2, 'orange', PAINT, bend=.45, caps=True); k.valve((-1.1, .1, 4.), (0, 0, 1), .26, up=(0, -1, 0))
    for z in (5.7, 8.9): k.beam((x1 + .2, y0 + .2, z), (-.0, .2, z), .14, 'dark', 'L'); k.beam((x1 + .2, y0 + .9, z), (-.0, .25, z), .12, 'dark', 'L')
    # platforms, stairs, peep doors on the south face
    k.tag = 'furnace access'; za, zb = 6.5, ZT; yd = y0 - 1.4
    for z in (za, zb): k.deck(x0 - .1, yd, x1 + .1, y0 - .24, z, rails='swe' if z == zb else 'we')
    k.rail([V(x0 + 1., yd, za), V(x1 + .1, yd, za)])  # open at the head of the stairs
    for q in (x0, x, x1): k.beam((q, yd + .1, .15), (q, yd + .1, ZT - .3), .22, 'frame'); k.box((q, yd + .1, .3), (.6, .6, .3), 'concrete', CONCRETE); [k.beam((q, yd + .1, z - .35), (q, y0 - .1, z - .35), .16, 'frame') for z in (za, zb)]
    k.stairs((x1 - .4, yd - .5, .15), (x0 + 1., yd - .5, za)); k.box((x0 + .5, yd - .5, za - .04), (1.1, .95, .08), 'galv', DECK, bevel=0); k.rail([V(x0, yd - .02, za), V(x0, yd - .95, za), V(x0 + 1., yd - .95, za)]); k.beam((x0 + .1, yd - .9, .15), (x0 + .1, yd - .9, za - .1), .18, 'frame')
    k.ladder((x1 - .7, y0 - .75, za), ZT - za, (-1, 0, 0))
    for i in range(6):
        for z in (4.4, 7.7): e = V(x0 + w * (i + .5) / 6, y0 - .03, z); k.box(e, (.5, .1, .62), 'dark'); k.box(e - V(0, .055, 0), (.24, .02, .3), 'fire', FIRE, bevel=0)
    for i in range(6):
        for z in (4.4, 7.7): e = V(x0 - .03, y0 + d * (i + .5) / 6, z); k.box(e, (.1, .5, .62), 'dark'); k.box(e - V(.055, 0, 0), (.02, .24, .3), 'fire', FIRE, bevel=0)
    k.box((x, y0 - .06, 10.3), (1.1, .12, 1.7), 'frame'); k.box((x + .3, y0 - .14, 10.3), (.08, .08, .3), 'rail'); k.lamps += [V(x, yd + .2, za + 2.3), V(x - 2, yd + .2, ZT + 2.3), V(x, y + 1, ZT + 3.1), V(x + 2, yd + .2, ZT + 2.3)]
    # hot gas collectors below the floor, out to the boiler
    k.tag = 'transfer'; [k.pipe([(x0 + .6, yy, 1.75), (-1.75, yy, 1.75)], .24, 'rust', HOT, caps=True) for yy in rows]; k.pipe([(-1.75, rows[0] - .3, 1.75), (-1.75, rows[3] + .4, 1.75)], .42, 'steel', HOT, caps=True, bend=.5)
    core(k, 3.4, ZT - Z0 - 1, (x, y, (Z0 + ZT) / 2), '#ffd24a', '#ff5a1f')
    # combustion air fan at the back
    k.tag = 'air fan'; k.box((1.1, 10.4, .4), (3.6, 1.7, .5), 'concrete', CONCRETE); k.lathe([(0, -.45), (1.05, -.45), (1.05, .45), (0, .45)], (.4, 10.4, 1.75), (1, 0, 0), 'galv', GALV); k.cyl((.85, 10.4, 1.75), (1.2, 10.4, 1.75), .5, 'dark'); k.cyl((1.2, 10.4, 1.75), (1.6, 10.4, 1.75), .1, 'galv', GALV); k.cyl((1.6, 10.4, 1.75), (2.7, 10.4, 1.75), .48, 'blue', step=.3); k.box((2.1, 10.4, .95), (1.1, .8, .7), 'dark')
    k.box((-1.9, 10.55, 1.25), (4.2, .8, .9), 'galv', GALV, grid=1.); k.box((-4.4, 10.4, 3.1), (1.3, 1.1, 4.6), 'galv', GALV, grid=1.); [k.box((q, 10.55, 1.25), (.08, .96, 1.06), 'galv', GALV, bevel=0) for q in (-3.2, -2., -.8)]


def flue(k):
    """Coil duct, boiler drum on its frame, and stack."""
    k.tag = 'flue'; ya, yb, za, zb = 5.3, 8.3, 3.5, 7.; ym = (ya + yb) / 2; xe = 5.; x0 = FX + FW / 2
    k.box(((x0 + xe) / 2, ym, (za + zb) / 2), (xe - x0, yb - ya, zb - za), 'casing', CASING, grid=.9)
    n = 7
    for i in range(n + 1):
        q = x0 + .15 + (xe - x0 - .15) * i / n
        for yy in (ya - .08, yb + .08): k.beam((q, yy, za - .1), (q, yy, zb + .1), .18, 'red', up=(1, 0, 0))
        for z in (za - .08, zb + .08): k.beam((q, ya - .1, z), (q, yb + .1, z), .18, 'red')
    for q in (x0 + 1.1, 1.4, xe - .15):
        for yy in (ya + .2, yb - .2): k.beam((q, yy, .15), (q, yy, za - .15), .28, 'frame'); k.box((q, yy, .3), (.65, .65, .32), 'concrete', CONCRETE)
        k.beam((q, ya + .2, .4), (q, yb - .2, za - .3), .12, 'frame', 'L')
    for c in range(3):  # coil headers on the south wall with their return bends
        q = x0 + 1.55 + c * 2.05; k.box((q, ya - .1, (za + zb) / 2), (1.5, .16, 2.9), 'dark', bevel=0)
        for i in range([4, 4, 2][k.lod]):
            for j in range([6, 4, 3][k.lod]): k.torus((q - .55 + i * [.36, .36, .9][k.lod], ya - .19, za + .55 + j * [.46, .7, 1.1][k.lod]), (0, 1, 0), .13, .07, 'rust', HOT, seg=9)
        k.pipe([(q - .7, ya - .35, za + .35), (q + .7, ya - .35, za + .35)], .1, 'alu', CLAD, caps=True)
    # taper, expansion joint, damper, and breech into the stack
    sx, sy = 9.1, 8.7; A = [(xe, ya, za), (xe, yb, za), (xe, yb, zb), (xe, ya, zb)]; B = [(6.6, 7.7, 4.), (6.6, 9.3, 4.), (6.6, 9.3, 6.4), (6.6, 7.7, 6.4)]; mid = V(5.8, 7.6, 5.2)
    m = [5, 3, 1][k.lod]
    for i in range(4):
        a, b, c, d = V(*A[i]), V(*A[(i + 1) % 4]), V(*B[(i + 1) % 4]), V(*B[i]); e = unit(np.cross(b - a, d - a)); e = e if e @ ((a + b + c + d) / 4 - mid) > 0 else -e; T = np.linspace(0, 1, m + 1)
        k.add([(a + (b - a) * u) * (1 - v) + (d + (c - d) * u) * v for v in T for u in T], [e] * (m + 1) ** 2, [(3 * u, 1.7 * v) for v in T for u in T], [t for v in range(m) for u in range(m) for o in (v * (m + 1) + u,) for t in ((o, o + 1, o + m + 2), (o, o + m + 2, o + m + 1))], 'casing', CASING)
    k.box((7.4, 8.5, 5.2), (1.7, 1.6, 2.4), 'casing', CASING, grid=.9); [k.box((6.62 + i * .13, 8.5, 5.2), (.07, 1.84, 2.64), 'dark', bevel=0) for i in range(4)]; k.beam((7.6, 7.62, 3.95), (7.6, 7.62, 6.5), .16, 'red', up=(1, 0, 0)); k.cyl((7.9, 7.72, 5.2), (7.9, 7.3, 5.2), .09, 'galv', GALV); k.box((7.9, 7.22, 5.2), (.34, .24, .6), 'blue')
    for yy in (7.9, 9.1): k.beam((6.9, yy, .15), (6.9, yy, 4.), .26, 'frame'); k.box((6.9, yy, .3), (.6, .6, .3), 'concrete', CONCRETE)
    k.box((sx, sy, .5), (3., 3., .8), 'concrete', CONCRETE, bevel=.06); tall_stack(k, sx, sy, .9, 29.5, 1.08, 15.5)
    # steam drum above the duct
    k.tag = 'steam drum'; cx, zd, r, l = 1.7, 10., .95, 6.2; zf = 8.4; k.drum((cx, ym, zd), l, r, z0=zf)
    for q in (cx - 2.3, cx + 2.3):
        for yy in (ya - .45, yb + .45): k.beam((q, yy, .15), (q, yy, zf - .1), .3, 'frame'); k.box((q, yy, .3), (.7, .7, .32), 'concrete', CONCRETE)
        k.beam((q, ya - .45, zf - .17), (q, yb + .45, zf - .17), .32, 'frame')
    for yy in (ya - .45, yb + .45): k.beam((cx - 2.9, yy, zf - .17), (cx + 2.9, yy, zf - .17), .3, 'frame'); k.beam((cx - 2.3, yy, 7.5), (cx - 1.4, yy, zf - .3), .12, 'frame', 'L'); k.beam((cx + 2.3, yy, 7.5), (cx + 1.4, yy, zf - .3), .12, 'frame', 'L')
    for q in (cx - 1.52, cx + 1.52): k.beam((q, ya - .45, zf - .15), (q, yb + .45, zf - .15), .28, 'frame')
    k.deck(cx - 2.9, ya - 1.2, cx + 2.9, ya + .45, zf, rails='swe'); k.ladder((cx + 2.95, ya - .5, .15), zf - .15, (1, 0, 0)); k.manway((cx + l / 2 - .06, ym, zd), (1, 0, 0), .42); reliefs(k, cx + 1.9, ym, zd + r, .01, (0,)); reliefs(k, cx + 1.1, ym, zd + r, .01, (0,)); core(k, r * .86, l * .9, (cx, ym, zd), '#e8f6ff', '#7fb7e8', True); k.lamps.append(V(cx, ya - 1, zf + 2.3))
    for q in (-1.5, .1, 1.6): k.pipe([(cx + q, ym, zb - .1), (cx + q, ym, zd - r + .1)], .16)  # risers from the coils
    for q in (cx - 2.75, cx + 2.75): k.pipe([(q, ym + .3, zd - .8), (q, ym + .3, 8.), (q, yb + .75, 8.), (q, yb + .75, 4.2), (q, yb - .1, 4.2)], .13, bend=.3)
    b = V(cx + 2.2, ym - r - .3, zd - .7); k.cyl(b, b + V(0, 0, 1.4), .08, 'steel', GALV); k.box(b + V(0, -.12, .7), (.12, .1, 1.1), 'dark'); [k.tube([b + V(0, 0, q), b + V(0, .5, q)], .04, 'steel', GALV, seg=6) for q in (.2, 1.2)]
    k.pipe([(cx - .8, ym, zd + r - .1), (cx - .8, ym, ZT + 2.), (-1.1, ym, ZT + 2.)], .2, bend=.45, flanges=(.1,)); k.control_valve((-.1, ym, ZT + 2.), (1, 0, 0), .17)


def gas_path(k):
    """Boiler, shift reactor, cooler, and water knockout between the furnace and the adsorbers."""
    k.tag = 'boiler'; y, z = 3.4, 1.75; k.lathe([(.44, -.5), (.6, -.3), (.85, 0), (.85, 1.), (.85, 2.), (.85, 3.)] + [(a, 3. + b) for a, b in k.head(.85)[1:]], (-.9, y, z), (1, 0, 0), 'casing', CASING); [k.lathe([(.85, -.07), (.99, -.07), (.99, .07), (.85, .07)], (q, y, z), (1, 0, 0), 'red') for q in (-.8, 1.9)]; [k.box((q, y, .55), (.4, 1.5, .9), 'concrete', CONCRETE) for q in (-.2, 1.5)]; k.tube([(-1.75, y, z), (-1.3, y, z)], .43, 'steel', HOT); k.manway((2.45, y - .15, z), (1, 0, 0), .32)
    k.pipe([(-.35, y, 2.5), (-.35, y, 3.1), (-1.5, y, 3.1), (-1.5, y, 9.7), (-1.5, 6.8, 9.7), (-1.3, 6.8, 9.7)], .2, bend=.4, flanges=(.03,)); core(k, .7, 2.8, (.6, y, z), '#ff9a3a', '#ffd9a0', True)
    k.tag = 'shift reactor'; x, y2 = 4.7, 2.7; zt = tower(k, x, y2, [(1.2, 6.2)], (6.6,), 2., 'alu', CLAD, '#ffb24a', '#e8f6ff', arc=(-185, 10), manways=False); k.manway(V(x, y2, 7.7) + polar(1.2, -140), polar(1, -140), .42)
    k.pipe([(1.5, y, 2.5), (1.5, y, zt + 1.5), (x, y2, zt + 1.5), (x, y2, zt - .1)], .3, bend=.6, flanges=(.06, .92)); k.box((1.5, 4.2, 7.9), (.14, 1.3, .14), 'dark', bevel=0); [k.lathe([(1.205, -.09), (1.25, -.09), (1.25, .09), (1.205, .09)], (x, y2, q), (0, 0, 1), 'orange') for q in (3.4, 8.4)]
    # cooler on steelwork, with a service deck on its south side
    cx, cy = 8.6, 3.2; coolers(k, cx, cy, 1, 4., 4.4, 5.6, fans=1, walk=False); yd = cy - 2.25
    k.deck(cx - 2.1, yd - .95, cx + 2.1, yd, 5.6, rails='swe'); [k.beam((q, yd + .1, 4.6), (q, yd - .85, 5.35), .14, 'frame', 'L') for q in (cx - 2, cx + 2)]; k.ladder((cx - 2.16, yd - .5, .15), 5.45, (-1, 0, 0)); k.lamps.append(V(cx, yd - .8, 7.9))
    k.tag = 'process lines'; yh = cy - 1.9; k.pipe([(5.7, y2, 1.8), (6.1, y2, 1.8), (6.1, yh, 1.8), (6.1, yh, 7.6), (6.5, yh, 7.6)], .26, bend=.4, flanges=(.3,))
    kx, ky = 2.6, -.9; k.pipe([(cx + 1., yh, 5.5), (cx + 1., yh, 3.7), (cx + 1., ky, 3.7), (kx + .6, ky, 3.7)], .24, bend=.4, flanges=(.8,)); [k.beam((q, ky, .15), (q, ky, 3.4), .18, 'dark') for q in (5.2, 9.2)]
    k.tag = 'knockout drum'; k.skirt(kx, ky, .72, 1.3); k.shell(kx, ky, 2.05, [(.72, 3.6)], 'white', PAINT); k.lathe([(a, -b) for a, b in k.head(.7)[::-1]], (kx, ky, 2.07), (0, 0, 1), 'white'); k.manway(V(kx, ky, 3.) + polar(.72, -60), polar(1, -60), .3); b = V(kx, ky, 2.6) + polar(1.05, 200); k.cyl(b, b + V(0, 0, 1.8), .08, 'steel', GALV); k.box(b + V(0, -.13, .9), (.12, .1, 1.4), 'dark'); [k.tube([b + V(0, 0, q), V(kx, ky, b[2] + q) + polar(.7, 200)], .045, 'steel', GALV, seg=6) for q in (.2, 1.6)]; core(k, .6, 3.4, (kx, ky, 3.9), '#7fd0e8', '#e8f6ff')
    k.pipe([(kx, ky, 5.9), (kx, ky, 6.8), (kx, -4.75, 6.8), (kx, -4.75, 4.97), (-10.7, -4.75, 4.97), (-10.7, -9.95, 4.97), (-10.7, -9.95, 1.35), (-9.4, -9.95, 1.35)], .24, bend=.45, flanges=(.02, .5))
    k.pipe([(kx, ky, 1.6), (kx + 1.6, ky, .8), (kx + 1.6, -3.6, .8), (kx + 1.6, -3.6, 4.75), (-9.8, -3.6, 4.75)], .1, 'blue', PAINT, bend=.25, caps=True); k.control_valve((kx + 1.6, -2.2, .8), (0, 1, 0), .1)


def feed(k):
    k.tag = 'gas inlet'; y = -2.35; xs = (-3.6, -1.1)  # metering run, then two sulfur-removal vessels in series
    k.box((-10.9, y, .35), (.9, .9, .4), 'concrete', CONCRETE); k.pipe([(-10.9, y, .4), (-10.9, y, 1.35), (-4.75, y, 1.35), (-4.75, y, 6.9), (xs[0], y, 6.9), (xs[0], y, 6.1)], .2, 'rail', PAINT, bend=.4, flanges=(.09, .3, .37, .985)); k.valve((-9.9, y, 1.35), (1, 0, 0), .2); k.control_valve((-6.9, y, 1.35), (1, 0, 0), .2); k.valve((-5.8, y, 1.35), (1, 0, 0), .2)
    k.box((-8.5, y, 2.05), (.5, .34, .5), 'grey'); k.cyl((-8.5, y, 1.35), (-8.5, y, 1.9), .06, 'galv', GALV); k.box((-8.5, y - .18, 2.1), (.32, .03, .26), 'black', bevel=0); [k.beam((q, y, .15), (q, y, 1.15), .16, 'dark') for q in (-9.2, -7.7, -5.1)]
    for i, q in enumerate(xs):
        k.tag = 'sulfur guard'; k.skirt(q, y, .7, 1.2); k.shell(q, y, 1.95, [(.7, 3.7)], 'white', PAINT); k.lathe([(.703, 0), (.73, 0), (.73, .35), (.703, .35)], (q, y, 4.6), (0, 0, 1), 'rail'); k.manway(V(q, y, 2.8) + polar(.7, -50), polar(1, -50), .3); core(k, .58, 3.4, (q, y, 3.8), '#e8d06a', '#ffffff')
    k.pipe([(xs[0] + .6, y, 1.35), (xs[0] + 1.25, y, 1.35), (xs[0] + 1.25, y, 6.9), (xs[1], y, 6.9), (xs[1], y, 6.1)], .2, 'rail', PAINT, bend=.4, flanges=(.985,)); k.pipe([(xs[1], y + .5, 1.1), (xs[1], -.9, 1.1)], .28)


def rack_line(k):
    k.tag = 'pipe rack'; x0, x1, ya, yb, z = -10., 5.2, -5.1, -3.3, 4.55
    for q in np.linspace(x0, x1, 4):
        for yy in (ya, yb): k.beam((q, yy, .15), (q, yy, z + (1.5 if yy == yb else .1)), .26, 'frame'); k.box((q, yy, .3), (.6, .6, .32), 'concrete', CONCRETE)
        k.beam((q, ya, z), (q, yb, z), .24, 'frame'); k.beam((q, yb, z + 1.4), (q, yb - .9, z + 1.4), .16, 'frame'); [k.shoe((q, yy, zz), r) for yy, zz, r in ((-4.75, 4.97, .24), (-4.1, 4.87, .2))]
    for yy in (ya, yb): k.beam((x0, yy, z - .3), (x1, yy, z - .3), .2, 'frame')
    for a, b in ((x0, .3), (x1, z - .5)): k.beam((x0, ya, .4 if a == x0 else z - .5), (x0, yb, z - .5 if a == x0 else .4), .1, 'frame', 'L')
    y = yb - .45  # cable tray
    for s in (-1, 1): k.box(((x0 + x1) / 2, y + s * .34, z + 1.58), (x1 - x0 + .6, .04, .16), 'galv', GALV, bevel=0)
    if not k.lod: [k.box((x0 - .2 + i * .5, y, z + 1.52), (.05, .66, .03), 'galv', GALV, bevel=0) for i in range(32)]
    for i in range(6 if not k.lod else 2): k.tube([(x0 - .3, y - .25 + i * (.1 if not k.lod else .45), z + 1.6), (x1 + .3, y - .25 + i * (.1 if not k.lod else .45), z + 1.6)], .04 if not k.lod else .1, 'black', seg=6)
    k.lamps.append(V(-3, yb - .5, z + 1.2))


def switch_valve(k, p, r=.13):
    """Fast on-off valve with an upright blue air cylinder, on a line running north-south."""
    p = V(*p); l = r * 1.9; k.lathe([(r, -l), (r * 1.6, -l), (r * 1.6, -l * .75), (r * 1.15, -l * .6), (r * 1.6, 0), (r * 1.15, l * .6), (r * 1.6, l * .75), (r * 1.6, l), (r, l)], p, (0, 1, 0), 'grey', seg=[12, 7, 5][k.lod])
    k.cyl(p, p + V(0, 0, .32), .05, 'galv', GALV, seg=6); k.lathe([(0, .3), (.15, .3), (.15, .36), (.12, .37), (.12, .66), (.15, .67), (.15, .73), (0, .73)], p, (0, 0, 1), 'blue', seg=[12, 7, 5][k.lod])
    if not k.lod: k.box(p + V(.17, 0, .5), (.1, .12, .2), 'rail', bevel=0)


def adsorbers(k):
    k.tag = 'adsorbers'; y, ys, yh, z0, r = -7.2, -9.05, -9.95, .7, 1.01; xs = [-8.4 + 2.4 * i for i in range(6)]; a, b = -9.4, 4.9
    k.box((-2.3, -8.3, .42), (15., 5., .56), 'concrete', CONCRETE, grid=1.5)
    for i, x in enumerate(xs):
        k.lathe([(r + .14, 0), (r + .14, .08), (r - .02, .08), (r - .02, .9)], (x, y, z0), (0, 0, 1), 'grey'); k.bolts((x, y, z0 + .08), (0, 0, 1), r + .08, 12, .04, .12); k.shell(x, y, 1.5, [(r, 4.3)], 'white', PAINT, top=False); k.lathe(k.head(r), (x, y, 5.8), (0, 0, 1), 'blue')
        for z, h in ((5.35, .4), (1.9, .18)): k.lathe([(r + .003, 0), (r + .03, 0), (r + .03, h), (r + .003, h)], (x, y, z), (0, 0, 1), 'blue')
        k.lathe([(r - .02, -.05), (r + .05, -.05), (r + .05, .05), (r - .02, .05)], (x, y, 5.8), (0, 0, 1), 'grey'); k.nozzle(V(x, y, 6.2) + polar(.66, 75, -.08), (0, 0, 1), .16, .35, blind=True, color='steel'); k.disc((x, y - r + .005, 1.05), (0, -1, 0), .2, 'black')
        for z in (3.1, 4.4): e = polar(1, -140); k.nozzle(V(x, y, z) + e * r, e, .05, .25, color='steel')
        core(k, .86, 4.2, (x, y, 3.7), '#7fb7ff', '#ffffff')
        # top line down to the product and equalising headers; bottom line up to the feed and tail-gas headers
        k.pipe([(x, y, 6.2), (x, y, 7.0), (x, ys, 7.), (x, ys, 3.5)], .14, 'white', PAINT, bend=.32, flanges=(.09, .55), caps=True); k.pipe([(x, y - .9, 1.0), (x, ys, 1.0), (x, ys, 2.5)], .14, 'white', PAINT, bend=.3, caps=True)
        for z in (4.4, 3.5, 2.4, 1.35): k.pipe([(x, ys, z), (x, yh, z)], .1, 'white', PAINT); switch_valve(k, (x, (ys + yh) / 2 - .02, z))
        if not k.lod: k.box((x + .45, ys + .15, 4.95), (.3, .2, .4), 'grey'); k.tube([(x + .45, ys + .15, 4.75), (x + .45, ys + .15, 1.7), (x + .2, ys - .3, 1.7)], .025, 'galv', GALV, seg=4)
    for z, r_, c in ((4.4, .17, 'blue'), (3.5, .13, 'white'), (2.4, .2, 'orange'), (1.35, .2, 'alu')): k.pipe([(a, yh, z), (b, yh, z)], r_, c, PAINT if c != 'alu' else CLAD, caps=True, flanges=(.42, .75))
    for i in range(7):
        q = xs[0] - 1.2 + i * 2.4; q = max(q, -9.25)
        for yy in (yh - .32, ys + .3): k.beam((q, yy, .7), (q, yy, 5.3), .16, 'frame')
        for z in (4.4 - .3, 2.4 - .32): k.beam((q, yh - .32, z), (q, ys + .3, z), .14, 'frame')
        k.beam((q, yh - .32, 5.25), (q, ys + .3, 5.25), .14, 'frame')
    for yy in (yh - .32, ys + .3): k.beam((-9.25, yy, 5.3), (4.8, yy, 5.3), .16, 'frame')
    # walkway behind the vessels
    k.deck(-9.5, -6.1, 4.8, -5.35, 5.2, rails='nw', beams=True); k.ladder((4.86, -5.72, .15), 5.05, (1, 0, 0)); [k.beam((q, -5.72, .15), (q, -5.72, 5.), .16, 'frame') for q in (-9.2, -4.8, 0., 4.6)]
    # local panel
    k.box((-10.8, -7.6, .3), (1.1, 1.8, .3), 'concrete', CONCRETE); k.box((-10.95, -7.6, 1.3), (.6, 1.5, 1.7), 'grey', bevel=.04); k.box((-10.63, -7.6, 1.6), (.05, 1.1, .6), 'black', bevel=0)
    # hydrogen out east; tail gas to its surge drum
    k.tag = 'product'; k.pipe([(b - .1, yh, 4.4), (6.3, yh, 4.4), (6.3, -2., 4.4), (6.3, -2., PORT_Z), (7.9, -2., PORT_Z), (7.9, 0, PORT_Z), (8.3, 0, PORT_Z)], .24, 'blue', PAINT, bend=.5, flanges=(.1, .5)); port(k, 1, 1, [(8.2, 0, PORT_Z)], .24, 'blue', PAINT); [k.beam((6.3, q, .15), (6.3, q, 4.1), .2, 'frame') for q in (-8.6, -5.9)]; k.beam((8.7, 0, .15), (8.7, 0, PORT_Z - .24), .18, 'dark')
    k.tag = 'tail gas drum'; x, y, r = 8.8, -6.2, 1.45; k.skirt(x, y, r, 1.); k.shell(x, y, 1.75, [(r, 5.8)], 'white', PAINT); k.lathe([(a_, -b_) for a_, b_ in k.head(r * .97)[::-1]], (x, y, 1.77), (0, 0, 1), 'white'); k.lathe([(r + .003, 0), (r + .03, 0), (r + .03, .5), (r + .003, .5)], (x, y, 6.4), (0, 0, 1), 'orange'); k.manway(V(x, y, 2.9) + polar(r, -70), polar(1, -70), .42); core(k, 1.2, 5.4, (x, y, 4.7), '#ffb27a', '#fff2e0')
    k.pipe([(b - .1, yh, 2.4), (6.9, yh, 2.4), (6.9, y, 2.4), (x - r + .1, y, 2.4)], .22, 'orange', PAINT, bend=.45, flanges=(.35, .97)); k.ring_deck((x, y, 6.9), r + .04, r + 1., -160, -20, gaps=((-103, -77),)); k.ladder(V(x, y, .15) + polar(r + 1.05, -90), 6.75, polar(1, -90)); reliefs(k, x, y, 8., .7, (-50,)); k.lamps += [V(x, y - 2.3, 9.), V(-6, -10.6, 6.4), V(0, -10.6, 6.4)]


def water(k):
    """Boiler feed water: tank and two pumps."""
    k.tag = 'feed water'; x, y, r = 10.1, -3., 1.01; k.cyl((x, y, .15), (x, y, .5), r + .2, 'concrete', CONCRETE); k.lathe([(r, 0), (r, 1.1), (r, 2.2), (r, 3.2)] + [(a, 3.2 + b) for a, b in k.head(r, .35)[1:]], (x, y, .5), (0, 0, 1), 'alu', CLAD); k.lathe([(r + .003, 0), (r + .03, 0), (r + .03, .3), (r + .003, .3)], (x, y, 3.2), (0, 0, 1), 'blue'); k.ladder((x - .4, y - r - .12, .3), 3.5, (0, -1, 0), cage=False)
    s = .7; xs = (9.75, 11.); yp = -10.2; k.tag = 'pumps'; [k.pump(q, yp, 90, s, ('blue', 'green')[i], lift=1.9) for i, q in enumerate(xs)]
    k.pipe([(xs[0] - .25, yp + 1.9 * s, .15 + 2.5 * s), (11.1, yp + 1.9 * s, .15 + 2.5 * s), (11.1, y, .15 + 2.5 * s), (x + r - .1, y, .15 + 2.5 * s)], .16, 'steel', GALV, bend=.35, caps=True); k.pipe([(xs[1] + .2, yp + .86 * s, .15 + 2.5 * s), (7.3, yp + .86 * s, .15 + 2.5 * s), (7.3, yp + .86 * s, .6), (7.3, -3.6, .6), (4.7, -3.6, .6), (4.7, -3.6, 4.55)], .13, 'steel', GALV, bend=.3, caps=True)


def build(lod):
    k = site(lod, 3, 3); furnace(k); flue(k); gas_path(k); feed(k); rack_line(k); adsorbers(k); water(k)
    poles(k, ((-11.2, -11.1), (11.3, -8.4))); monitor(k, 6.6, -11., 120); monitor(k, -11.2, -.4, -20); return k
