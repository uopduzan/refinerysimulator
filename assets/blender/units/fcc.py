"""Cat cracker: regenerator, reactor with riser, sloped catalyst lines, cyclone, main fractionator, blower, catalyst silos."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 6, 5); k.tag = 'regenerator'; x, y, R = -11., -1., 5.6; z0 = 7.6
    for a in range(0, 360, 30): p = V(x, y, 0) + polar(R - .4, a); k.beam(p + V(0, 0, .15), p + V(0, 0, z0 + 1), .45, 'frame', up=polar(1, a)); k.box(p + V(0, 0, .35), (1, 1, .45), 'concrete', CONCRETE, yaw=a)
    n = [7, 4, 2][lod]; prof = [(.9, -4.2), (.9, -3.2), (R * .8, -.4), (R, .6)] + [(R, .6 + 13 * i / n) for i in range(1, n + 1)] + [(R * math.cos(t), 13.6 + R * .62 * math.sin(t)) for t in np.linspace(0, 1.35, [9, 6, 4][lod])]; k.lathe(prof, (x, y, z0), (0, 0, 1), 'casing', CASING, seg=[84, 40, 24][lod])
    [k.lathe([(R, -.2), (R + .28, -.2), (R + .28, .2), (R, .2)], (x, y, z0 + q), (0, 0, 1), 'frame', seg=[84, 40, 24][lod]) for q in (1., 5, 9, 13.2)]; core(k, 4.8, 13, (x, y, z0 + 7), '#ff4a1f', '#ffb24a')
    lv = (z0 + 1.6, z0 + 7.6, z0 + 13.2)
    for i, z in enumerate(lv): k.ring_deck((x, y, z), R + .3, R + 1.9, -195, 20 + i * 8); k.ladder(V(x, y, .3 if not i else lv[i - 1]) + polar(R + 1.1, -112 if i % 2 else -68), z - (.3 if not i else lv[i - 1]), polar(1, -112 if i % 2 else -68)); [k.manway(V(x, y, z + 1.2) + polar(R, a), polar(1, a), .55) for a in (-140, -40)]; k.lamps.append(V(x, y - R - 1.8, z + 2.4))
    zr = z0 + 13.6 + R * .6; k.ring_deck((x, y, zr - .7), 2.4, 4.9, -230, 130, brackets=False); k.ladder(V(x, y, lv[2]) + polar(4.3, -90), zr - lv[2] - .7, polar(1, -90))
    k.tag = 'reactor'; X, Y = -.6, .4; zR = tower(k, X, Y, [(1.55, 9), (3.05, 10.5)], (17.4, 24, 30.4), 13., 'alu', CLAD, '#ff8a3a', '#ffe08a', wide=1.5)
    for a in (45, 135, 225, 315): p = V(X, Y, 0) + polar(3.2, a); k.beam(p + V(0, 0, .15), p + V(0, 0, 24), .45, 'frame'); k.box(p + V(0, 0, .35), (1, 1, .45), 'concrete', CONCRETE)
    for z in (6.4, 12): k.deck(X - 3.2, Y - 3.2, X + 3.2, Y - 1.9, z, rails='swe'); [k.beam(V(X, Y, z) + polar(3.2, a), V(X, Y, z) + polar(3.2, a + 90), .26, 'frame') for a in (45, 135, 225, 315)]
    k.ladder((X + 2.2, Y - 3.6, .15), 6.3, (0, -1, 0)); k.ladder((X - 2.2, Y - 3.6, 6.4), 5.6, (0, -1, 0))
    k.tag = 'catalyst lines'; o = lambda pts, r, **q: k.pipe(pts, r, 'casing', CASING, **q)
    o([(X - 1.2, Y - .6, 15.5), (X - 4.2, Y - .9, 11.4), (x + R * .86, y, 9.4)], .72, bend=1.6, flanges=(.35, .8)); k.box((X - 3.4, Y - .8, 12.6), (1.5, 1.7, 1.3), 'grey', bevel=.08)  # spent catalyst standpipe and slide valve
    o([(x + R * .9, y - 2, 12), (X - 4.4, Y - 3.8, 6.4), (X - 1., Y - 5., 3.4), (X + .4, Y - 5., 3.4)], .7, bend=1.6, flanges=(.3, .72)); k.box((X - 3.4, Y - 4.2, 5.4), (1.5, 1.7, 1.3), 'grey', bevel=.08)
    o([(X + .4, Y - 5., 2.4), (X + .4, Y - 5., 26.6), (X + .4, Y - 2.6, 26.6)], .82, bend=1.6, flanges=(.2, .5, .76)); k.box((X + .4, Y - 5, 1.3), (2, 2, 2.3), 'concrete', CONCRETE); k.pipe([(X + 3.4, Y - 5.6, 3.2), (X + 1.1, Y - 5.1, 3.2)], .26)
    k.tag = 'flue gas'; k.pipe([(x, y, zr - .5), (x, y, zr + 2.4), (x - 1., y + 8.6, zr + 2.4), (x - 1., y + 8.6, 20.5)], 1.05, 'casing', CASING, bend=2., flanges=(.05, .6)); k.lathe([(0, 0), (1.9, 0), (1.9, -4.6), (.6, -9), (.6, -10.6)], (x - 1, y + 8.6, 20.6), (0, 0, 1), 'casing', CASING); k.lathe([(1.9, -.15), (2.15, -.15), (2.15, .15), (1.9, .15)], (x - 1, y + 8.6, 17.4), (0, 0, 1), 'frame'); [k.beam((x - 1 + a, y + 8.6 + b, .15), (x - 1 + a, y + 8.6 + b, 17), .3, 'frame') for a in (-2, 2) for b in (-2, 2)]; k.box((x - 1, y + 15.2, 4.4), (8., 6.4, 6.4), 'casing', CASING, grid=.9); [k.beam((x - 5 + 1.6 * i, y + 11.9, 1), (x - 5 + 1.6 * i, y + 11.9, 7.7), .2, 'frame') for i in range(6)]; k.pipe([(x - 1, y + 8.6, 10), (x - 1, y + 8.6, 8.8), (x - 1, y + 12.4, 6)], .6, 'casing', CASING, bend=.8); k.box((x - 1, y + 15.2, .7), (7, 5.6, 1.1), 'concrete', CONCRETE); stack(k, -20.4, 15.4, .3, 41, 1.35, deck=24); k.box((-17.6, 14.2, 4.4), (3.2, 2.4, 3.), 'casing', CASING); k.box((-20.4, 15.4, .5), (3.6, 3.6, .7), 'concrete', CONCRETE)
    k.tag = 'fractionator'; zf = tower(k, 9.4, 1.6, [(2.2, 6), (2.9, 24), (2.4, 5)], (10, 17.4, 24.8, 32, 38.6), 4., hot='#ff8a3a', cool='#ffe08a', wide=1.6, drops=((30, .3, 32, 6), (44, .22, 25, 6), (58, .28, 18, 6), (-206, .24, 28, 6))); k.pipe([(X, Y, zR - .3), (X, Y, zR + 2.2), (4.6, 5.4, zR + 2.2), (4.6, 5.4, 12.6), (7.4, 3.4, 12.6)], .95, bend=1.8, flanges=(.03, .55)); vapour(k, 9.4, 1.6, zf, .7, [(13.8, 5.4, zf + 1.9), (13.8, 5.4, 12), (13.8, 10.2, 12)], up=1.9)
    k.tag = 'gas concentration'; zt = tower(k, 18.6, 3.6, [(1.25, 26)], (9, 17, 25), 3.2, 'white', PAINT, '#ffb24a', '#e8f6ff', drops=((40, .18, 18, 5),)); vapour(k, 18.6, 3.6, zt, .3, [(20.6, 5.8, zt + 1.6), (20.6, 5.8, 10.6), (19, 11, 10.6)]); tower(k, 18.6, -3.6, [(1.1, 18)], (8.4, 15.6), 3., 'white', PAINT, '#ffb24a', '#e8f6ff')
    k.tag = 'coolers'; coolers(k, 9.2, 14.4, 5, 5., 7., 8.2, walk=False); k.tag = 'overhead drum'; raised_drum(k, -1.8, 9.2, 5.8, 7., 1.4)
    k.tag = 'catalyst silos'
    for i, c in enumerate(('white', 'casing', 'white')):
        sx, sy = -20.6, 8.2 - i * 5.2; k.shell(sx, sy, 6.6, [(1.75, 8.6)], c, PAINT); k.lathe([(1.75, 0), (.3, -3.2), (.3, -4)], (sx, sy, 6.6), (0, 0, 1), c); [k.beam((sx + a, sy + b, .15), (sx + a, sy + b, 7), .24, 'frame') for a in (-1.35, 1.35) for b in (-1.35, 1.35)]; k.pipe([(sx, sy, 2.8), (sx, sy, 1.7), (sx + 3.2, sy, 1.7)], .14, 'steel', GALV); k.pipe([(sx, sy, 16), (sx, sy, 17.2), (sx + 1.8, sy, 17.2), (sx + 1.8, sy, 2)], .12, 'steel', GALV); k.ring_deck((sx, sy, 15.4), 1.2, 2.3, 0, 360, brackets=False)
    k.ladder((-20.6, -4.3 - .3, .15), 15.2, (0, -1, 0)); k.tag = 'blower'; compressor(k, -13.6, -14.2, 11., 6.6); k.pipe([(-9.4, -11, 6), (-9.4, -8.4, 6), (-11, -4, 2.4), (-11, -1, 2.4), (-11, -1, 4)], .75, bend=1.2, flanges=(.2,))
    exchangers(k, (-3.4, -.4, 2.6), -13.4, 7., .78, ('green', 'casing')); pumps(k, (6.8, 9.4, 12., 14.6), -15.2); rack(k, 4.6, 21, -8., 3., 5.); compressor(k, 14., -11 + .1, 1, 1, False) if False else None; controls(k, ((8.2, -11.4), (12.6, -11.4)))
    port(k, -1, 2, [(-21.4, 0, PORT_Z), (-21.4, -9.4, PORT_Z), (2.8, -9.4, PORT_Z), (2.8, -5.2, PORT_Z)], .34); port(k, 1, 0, [(21.4, 16, PORT_Z), (21.4, 16, 9)], .3, 'orange', PAINT); port(k, 1, 1, [(20.9, 8, PORT_Z), (18.8, 8, PORT_Z), (18.8, 5, PORT_Z)], .3); port(k, 1, 3, [(20, -8, PORT_Z), (20, -8, 5)], .28); port(k, 1, 4, [(20.4, -16, PORT_Z), (20.4, -10, PORT_Z), (20.4, -10, 5)], .28, 'alu', CLAD)
    poles(k, ((-22.8, -18.6), (22.8, -12), (22.8, 12), (2, 18.8)), 8); monitor(k, -22.4, -9.6, 0); monitor(k, 17.6, -18.6, 120); return k
