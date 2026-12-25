"""Truck loading rack: two road tankers either side of a raised gantry with loading arms."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def truck(k, x, y, cab='red', tank='white', s=1.):
    """Road tanker facing east."""
    k.tag = 'trucks'; k.box((x - .6, y, 1.05), (11., 1., .28), 'black'); n = 28 if not k.lod else [0, 14, 10][k.lod]
    for q in (-5.4, -4.1, 1., 2.2, 5.6): [(k.cyl((x + q, y + e * .75, .68), (x + q, y + e * 1.2, .68), .52, 'black', seg=max(8, n // 2)), k.cyl((x + q, y + e * 1.2, .68), (x + q, y + e * 1.23, .68), .28, 'galv', GALV, seg=max(6, n // 3))) for e in (-1, 1)]; [k.box((x + q, y + e * .98, 1.3), (1.2, .55, .06), 'dark') for e in (-1, 1)]
    k.lathe([(0, -4.55), (.7, -4.5), (1.1, -4.3), (1.18, -4.1)] + [(1.18, z) for z in np.linspace(-3, 3, 5)] + [(1.18, 4.1), (1.1, 4.3), (.7, 4.5), (0, 4.55)], (x - 1.7, y, 2.35), (1, 0, 0), tank, PAINT); [k.torus((x - 1.7 + q, y, 2.35), (1, 0, 0), 1.19, .04, 'galv', GALV) for q in (-2.8, -1.4, 0, 1.4, 2.8)]
    k.box((x - 1.7, y, 3.56), (7.6, .7, .06), 'galv', DECK, bevel=0, grid=1.5); [(k.cyl((x - 1.7 + q, y, 3.5), (x - 1.7 + q, y, 3.75), .32, 'dark'), k.torus((x - 1.7 + q, y, 3.76), (0, 0, 1), .26, .04, 'galv')) for q in (-2.8, -.9, 1., 2.9)]; k.box((x - 1.7, y - 1.2, 2.35), (7.4, .04, .32), cab)
    k.box((x + 4.9, y, 2.15), (1.9, 2.3, 2.), cab, bevel=.14); k.box((x + 6.3, y, 1.5), (1.2, 1.9, .95), cab, bevel=.12); k.box((x + 5.87, y, 2.6), (.06, 2., .8), 'black', bevel=0); k.box((x + 5.1, y - 1.17, 2.55), (1., .04, .7), 'black', bevel=0); k.box((x + 5.1, y + 1.17, 2.55), (1., .04, .7), 'black', bevel=0); k.box((x + 6.95, y, 1.0), (.2, 2.3, .4), 'galv', GALV); [k.box((x + 6.92, y + e * .7, 1.45), (.06, .35, .22), 'lamp', LAMP, bevel=0) for e in (-1, 1)]; [k.cyl((x + 3.85, y + e * .9, 1.4), (x + 3.85, y + e * .9, 3.9), .09, 'galv', GALV) for e in (-1, 1)]; k.box((x + 4.7, y, 3.3), (1.2, 1.9, .35), cab, bevel=.12)


def build(lod):
    k = site(lod, 3, 3); k.tag = 'gantry'; y0 = 1.2; k.box((0, y0, .3), (17, 2.6, .35), 'concrete', CONCRETE, grid=1.5)
    for s in (-1, 1): k.box((0, y0 + s * 1.36, .3), (17, .1, .3), 'rail', bevel=0, grid=2.)
    for x in (-7.5, -2.5, 2.5, 7.5): k.beam((x, y0, .4), (x, y0, 8.), .34, 'rail'); k.beam((x, y0 - 2.4, 7.7), (x, y0 + 2.4, 7.7), .26, 'rail')
    k.deck(-8.2, y0 - .85, 8.2, y0 + .85, 4.3, rails='we'); k.stairs((12.6 - 1.4, y0, .15), (8.3, y0, 4.3))
    for a, b in ((-8.2, -5.4), (-3.4, -.6), (1.4, 4.2), (6.2, 8.2)): [k.rail([(a, y0 + s * .85, 4.3), (b, y0 + s * .85, 4.3)]) for s in (-1, 1)]
    k.beam((-8, y0, 7.9), (8, y0, 7.9), .3, 'rail')
    for s in (-1, 1): k.box((0, y0 + s * 1.55, 8.1), (17.4, 1.7, .09), 'rail', grid=2., axes=np.array([[1, 0, 0], [0, .98, s * .2], [0, -s * .2, .98]]))  # split canopy, open in the middle and over the trucks
    cols = ('red', 'rail', 'green', 'blue')
    for i, x in enumerate((-6.4, -3.4 - .1, -.0, 3.4)):
        for s in (-1, 1): c = cols[(i + (s > 0)) % 4]; ty = y0 + s * 4.1; k.pipe([(x, y0 + s * .5, .5), (x, y0 + s * .5, 5.6), (x, y0 + s * 2.2, 6.1), (x + .3, ty, 5.4), (x + .3, ty, 3.9)], .13, c, PAINT, bend=.3, flanges=(.35,)); k.cyl((x, y0 + s * .5, 5.4), (x, y0 + s * .5, 5.9), .2, 'grey'); k.box((x + .7, y0 + s * .55, 5.1), (.45, .3, .7), 'white')
    truck(k, 1.2, y0 - 4.1, 'red', 'white'); truck(k, .4, y0 + 4.1, 'blue', 'steel')
    k.tag = 'supply'; k.pipe([(-9.4, 0, PORT_Z), (-9.4, 0, .9), (-9.4, y0, .9), (8, y0, .9)], .3, 'steel', GALV, bend=.5); port(k, -1, 1, [(-9.3, 0, PORT_Z)], .3)
    for x in (-5.4, -.8, 4.): k.pipe([(x, y0 - .4, .9), (x + 1.4, y0 - .4, .9)], .18, 'steel', GALV, caps=True); k.cyl((x + .7, y0 - .4, .7), (x + .7, y0 - .4, 1.7), .28, 'blue')
    building(k, -6.6, -8.6, 6.5, 4., 3., 'blue'); k.tag = 'additives'
    for i in range(3): x = 1. + i * 2.6; k.cyl((x, -9, .15), (x, -9, 2.7), .95, cols[i], step=1.); k.lathe(k.head(.95, .25), (x, -9, 2.7), (0, 0, 1), cols[i]); k.pipe([(x, -7.9, .5), (x, -7.2, .5), (x + 1, -7.2, .5)], .07, 'steel', GALV)
    k.box((3.6, -9, .4), (8.6, .2, .5), 'concrete', CONCRETE); k.box((9.8, -8.8, .9), (1.6, 3.2, .06), 'galv', DECK); core(k, 1.05, 8.4, (-.5, y0 - 4.1, 2.35), '#e3b21c', '#f3dc8a', True); core(k, 1.05, 8.4, (-1.3, y0 + 4.1, 2.35), '#e3b21c', '#f3dc8a', True)
    for i, (x, y) in enumerate(((-8.8, 9.8), (8.6, 9.8), (9.9, -4.8))): k.cyl((x, y, .15), (x, y, 1.1), .12, 'rail')
    lamps(k, [(x, y0 + s * 1.8, 7.4) for x in (-5, 0, 5) for s in (-1, 1)]); poles(k, ((-10.8, 10.6), (10.8, -10.6))); monitor(k, -10.6, -4.6, 0); return k
