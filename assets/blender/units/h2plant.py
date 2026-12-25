"""Steam-methane reformer: tube furnace with headers on top, steam drum, and a skid of adsorbers."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 3, 3); k.tag = 'furnace'; x, y, w, d, z0, h = -4.2, 4.2, 9., 8., 1.6, 10.4
    [k.box((x + a * (w / 2 - .4), y + b * (d / 2 - .4), .9), (.6, .6, 1.5), 'concrete', CONCRETE) for a in (-1, 0, 1) for b in (-1, 1)]; k.box((x, y, z0 + h / 2), (w, d, h), 'casing', CASING, grid=.9, bevel=.05)
    for i in range(7): [k.beam((x - w / 2 + w * i / 6, y + s * (d / 2 + .1), z0), (x - w / 2 + w * i / 6, y + s * (d / 2 + .1), z0 + h), .22, 'red', up=(1, 0, 0)) for s in (-1, 1)]; [k.beam((x + s * (w / 2 + .1), y - d / 2 + d * i / 6, z0), (x + s * (w / 2 + .1), y - d / 2 + d * i / 6, z0 + h), .22, 'red', up=(0, 1, 0)) for s in (-1, 1)]
    for z in (z0, z0 + h * .5, z0 + h): [(k.beam((x - w / 2, y + s * (d / 2 + .12), z), (x + w / 2, y + s * (d / 2 + .12), z), .2, 'red'), k.beam((x + s * (w / 2 + .12), y - d / 2, z), (x + s * (w / 2 + .12), y + d / 2, z), .2, 'red')) for s in (-1, 1)]
    zt = z0 + h
    for r in range(4):  # rows of catalyst tubes with pigtails to a header
        yy = y - 2.7 + r * 1.8; k.pipe([(x - w / 2 + .2, yy + .7, zt + 1.5), (x + w / 2 - .2, yy + .7, zt + 1.5)], .17, 'alu', CLAD, caps=True)
        for i in range([15, 8, 4][lod]): q = x - 3.9 + i * 7.8 / ([15, 8, 4][lod] - 1); k.cyl((q, yy, zt), (q, yy, zt + .8), .12, 'rust', HOT); k.flange((q, yy, zt + .75), (0, 0, 1), .1); k.tube([(q, yy, zt + .6), (q, yy + .35, zt + 1.), (q, yy + .7, zt + 1.4)], .04, 'steel', HOT, seg=5)
    k.pipe([(x - w / 2 - .5, y + 4, zt + 1.8), (x - w / 2 - .5, y - 3, zt + 1.8)], .3, caps=True); [k.pipe([(x - w / 2 - .5, y - 2. + r * 1.8, zt + 1.8), (x - w / 2 + .3, y - 2. + r * 1.8, zt + 1.5)], .15) for r in range(4)]
    k.deck(x - w / 2 - .1, y - d / 2 - 1.3, x + w / 2 + .1, y - d / 2 - .2, zt, rails='swe'); k.deck(x - w / 2 - .1, y - d / 2 - 1.3, x + w / 2 + .1, y - d / 2 - .2, z0 + h * .45, rails='swe'); k.ladder((x + 3.6, y - d / 2 - 1.65, .15), z0 + h * .45, (0, -1, 0)); k.ladder((x - 3.6, y - d / 2 - .7, z0 + h * .45), h * .55, (0, -1, 0)); [k.beam((q, y - d / 2 - 1.2, .15), (q, y - d / 2 - 1.2, zt - .2), .22, 'frame') for q in (x - w / 2, x + w / 2)]
    for i in range(5): e = V(x - 3.6 + i * 1.8, y - d / 2 - .03, z0 + h * .28); k.box(e, (.5, .1, .6), 'dark'); k.box(e - V(0, .055, 0), (.24, .02, .3), 'fire', FIRE, bevel=0)
    core(k, 3.4, 9, (x, y, z0 + h / 2), '#ffd24a', '#ff5a1f'); k.tag = 'flue'; k.box((3.2, 5.6, 5.4), (5.6, 3., 3.4), 'casing', CASING, grid=.9); [k.beam((q, 5.6 - 1.6, .15), (q, 5.6 - 1.6, 7.2), .2, 'red') for q in (1.2, 5.4)]; stack(k, 8.4, 6., .3, 29, 1.05, deck=16); k.box((6.8, 5.6, 5.4), (1.8, 2., 2.4), 'casing', CASING); k.box((8.4, 6, .5), (3, 3, .7), 'concrete', CONCRETE)
    k.tag = 'steam drum'; k.drum((3., 5.6, 8.9), 5.2, .85, z0=7.1); k.tag = 'shift reactor'; tower(k, 4.4, .2, [(1.15, 6.4)], (), 2., 'alu', CLAD, '#ffb24a', '#e8f6ff', top_deck=True)
    # pressure-swing adsorbers: white with blue caps
    k.tag = 'adsorbers'; k.box((-1.6, -7.2, .45), (16.4, 6.2, .5), 'concrete', CONCRETE, grid=1.5)
    for i in range(6):
        X = -8.2 + i * 2.65; k.cyl((X, -6.4, .7), (X, -6.4, 1.3), .95, 'grey'); k.shell(X, -6.4, 1.3, [(1.02, 5.2)], 'white', PAINT, top=False); k.lathe(k.head(1.03), (X, -6.4, 6.5), (0, 0, 1), 'blue'); k.lathe([(1.02, 0), (1.04, 0), (1.04, .35), (1.02, .35)], (X, -6.4, 5.4), (0, 0, 1), 'blue'); k.pipe([(X, -6.4, 7), (X, -6.4, 7.6), (X, -8.6, 7.6), (X, -8.6, 1.2)], .13, 'white', PAINT, bend=.3); core(k, .88, 5, (X, -6.4, 4), '#7fb7ff', '#ffffff')
        for z in (1.6, 2.7, 3.8): k.control_valve((X, -8.6, z), (0, 0, 1), .1, 'blue') if False else k.box((X, -8.75, z), (.35, .4, .4), 'blue')
    [k.pipe([(-9.6, -8.6 - .35, z), (6.4, -8.95, z)], .15, 'white', PAINT, caps=True) for z in (1.5, 2.6, 3.7)]; [k.beam((q, -9.3, .6), (q, -9.3, 4.2), .16, 'frame') for q in (-9.4, -4.2, 1, 6.2)]
    k.pipe([(6.4, -8.95, 2.6), (7.6, -8.95, 2.6), (7.6, 0, 2.6)], .24, 'white', PAINT); port(k, 1, 1, [(7.6, 0, PORT_Z)], .24, 'white', PAINT)
    k.shell(9.6, -5.2, 1., [(1., 6)], 'white', PAINT); k.cyl((9.6, -5.2, .15), (9.6, -5.2, 1.1), .9, 'concrete', CONCRETE); pumps(k, (-9.6 + 19.4,), -9.6, s=.7); k.tag = 'gas inlet'; k.pipe([(-10.6, -1.8, .2), (-10.6, -1.8, 1.5), (-3, -1.8, 1.5), (-3, -1.8, 3)], .2, 'rail', PAINT); k.valve((-9, -1.8, 1.5), (1, 0, 0), .2); k.control_valve((-7, -1.8, 1.5), (1, 0, 0), .2)
    lamps(k, [(-4, 4, zt + 3), (-4, -1.4, 8.6), (-2, -9.6, 5.5), (4, -9.6, 5.5)]); poles(k, ((-10.9, -10.9), (10.9, -1.8))); return k
