"""Open-top storage tank. The game draws the floating roof, so it can rise and fall."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 3, 3); k.tag = 'shell'; R, H = 10., 14.2; seg = [96, 48, 26][lod]; n = [9, 5, 3][lod]
    k.lathe([(R + .7, 0), (R + .7, .3), (R, .34)], (0, 0, .15), (0, 0, 1), 'concrete', CONCRETE, seg=seg); zs = np.linspace(0, H, n + 1)
    k.lathe([(R, z) for z in zs], (0, 0, .3), (0, 0, 1), 'white', PAINT, seg=seg); k.lathe([(R - .05, z) for z in zs[::-1]], (0, 0, .3), (0, 0, 1), 'steel', GALV, seg=seg); k.lathe([(R - .05, H), (R, H)], (0, 0, .3), (0, 0, 1), 'galv', seg=seg); k.disc((0, 0, .5), (0, 0, 1), R - .05, 'dark', HOT, seg)
    if lod < 2:  # plate seams and wind girders
        for i in range(1, 6): k.lathe([(R, -.03), (R + .03, -.03), (R + .03, .03), (R, .03)], (0, 0, .3 + H * i / 6), (0, 0, 1), 'white', seg=seg)
    k.lathe([(R, -.1), (R + .95, -.1), (R + .95, .0), (R, .0)], (0, 0, H - .7), (0, 0, 1), 'galv', DECK, seg=seg); k.lathe([(R, -.08), (R + .4, -.08), (R + .4, .08), (R, .08)], (0, 0, H * .62), (0, 0, 1), 'white', seg=seg); m = [40, 22, 12][lod]; k.rail([polar(R + .92, 360 * i / m, H - .7) for i in range(m)], closed=True)
    k.tag = 'stairs'; a0, a1 = -168, -52; ns = [70, 30, 12][lod]; f = lambda i, r, dz=0: polar(r, a0 + (a1 - a0) * i / ns, .3 + (H - 1) * i / ns + dz)  # spiral stair
    for i in range(1, ns + 1): a = a0 + (a1 - a0) * i / ns; k.box(f(i, R + .52), (.85, .36 * 70 / ns, .05), 'galv', DECK, bevel=0, yaw=a)
    g = [35, 18, 8][lod]
    for r in (R + .1, R + .95): k.tube([f(ns * i / g, r, -.05) for i in range(g + 1)], .06, 'rail', seg=4)
    k.rail([f(ns * i / g, R + .95) for i in range(g + 1)], h=1.05, kick=False)
    k.tag = 'fittings'
    for a in (-30, 100, 215): k.nozzle(polar(R, a, 1.4), polar(1, a), .42, .6, blind=True, color='white')
    for a in (-20, 40, 140, 200): k.pipe([polar(R + .25, a, .4), polar(R + .25, a, H + .7), polar(R - .3, a, H + .7)], .07, 'red', PAINT); k.box(polar(R - .2, a, H + .65), (.3, .5, .35), 'red', yaw=a)
    p = polar(R - .7, -48, 0); k.cyl(p + V(0, 0, .5), p + V(0, 0, H + 1.4), .16, 'galv', GALV); k.box(p + V(0, 0, H + 1.5), (.5, .5, .4), 'grey'); k.deck(p[0] - .6, p[1] - 1.5, p[0] + 1.3, p[1] + .5, H + .35, rails='swe')
    q = polar(R + .12, -92, 7.6); k.box(q, (1.6, .06, 1.6), 'rail', bevel=0, axes=np.array([[.707, 0, .707], [0, 1, 0], [-.707, 0, .707]])); k.box(polar(R + .16, -92, 7.6), (1.1, .06, 1.1), 'red', bevel=0, axes=np.array([[.707, 0, .707], [0, 1, 0], [-.707, 0, .707]]))
    for s in (-1, 1): port(k, s, 1, [(s * (R - .1), 0, PORT_Z)], .4, valve=False)
    for x, y in ((9.9, -9.9), (-9.9, 9.9)): k.pump(x - np.sign(x) * .1, y, 90 if y < 0 else -90, .62, 'blue', lift=1.2)
    lamps(k, [polar(R + .9, a, H + 1.6) for a in (-90, 30, 150)] + [(-8, -9, 4), (8, -9, 4)]); poles(k, ((-10.9, -10.9), (10.9, 10.9)), 6); monitor(k, 10.6, 8.2, 200); return k
