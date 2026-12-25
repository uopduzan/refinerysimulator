"""Three fired heaters, each feeding a reactor; continuous catalyst regenerator; separator and stabiliser."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 5, 4)
    for i, x in enumerate((-13.4, -4.6, 4.2)):
        k.tag = 'heaters'; box_heater(k, x, 5.4, 6.6, 8., 7.4, 25 - i * 1.5, conv=2.4, front=False)
        k.tag = 'reactors'; X = x + .2; zt = tower(k, X, -4.6, [(1.75, 12.5)], (9.6,), 3.4, 'steel', PAINT, '#ff8a3a', '#ffd9a0', wide=1.3)
        k.pipe([(X, -4.6, zt - .2), (X, -4.6, zt + 1.5), (X, .2, zt + 1.5), (X, .2, 7.6), (X, 1.5, 7.6)], .5, bend=1., flanges=(.02, .85)); k.pipe([(X, -4.6, 3), (X, -4.6, 1.5), (X + 2.9, -4.6, 1.5), (X + 2.9, -.6, 1.5), (X + 4.6, -.6, 1.5), (X + 4.6, -.6, 4.4), (X + 4.6, 1.5 if i < 2 else -.6, 4.4)], .42, bend=.8)
    k.deck(-17, .2 - 1.6, 8, .2 - .5, 5.6, rails='nswe'); [k.beam((q, -1.9 + .6, .15), (q, -1.3, 5.4), .22, 'frame') for q in (-17, -9, -1, 8)]
    # catalyst regenerator: slim, tall, with lift lines
    k.tag = 'regenerator'; zt = tower(k, 12.4, 6., [(1.5, 9), (1.05, 6), (1.5, 6)], (9, 16, 21.5), 5., 'casing', CASING, '#ffb24a', '#ff8a3a', wide=1.4); [k.pipe([(12.4 + a, 6 + b, zt - 1), (12.4 + a * 1.9, 6 + b, zt + 1.4), (12.4 + a * 1.9, 6 + b, 1.6), (9, 2 + b, 1.6)], .16, 'steel', GALV, bend=.6) for a, b in ((-1.2, .6), (1.2, -.4))]
    k.tag = 'stabiliser'; zt = tower(k, 15.6, -4.6, [(1.15, 21)], (9, 15.5, 21), 3., hot='#ff8a3a', cool='#e8f6ff', drops=((60, .2, 17, 5), (150, .2, 12, 3))); vapour(k, 15.6, -4.6, zt, .3, [(17.6, -2.5, zt + 1.6), (17.6, -2.5, 9.6), (17.6, 10, 9.6)])
    k.tag = 'coolers'; coolers(k, 14.4, 12, 2, 4.6, 5.4, 6.6, fans=1, walk=False); k.tag = 'separator'; raised_drum(k, 13.6, -10.2, 5.4, 6.8, 1.2, 'steel', PAINT)
    compressor(k, 2.2, -11.6, 8.6, 5.4); exchangers(k, (-15.4, -12.8), -11.4, 6.2, .68); pumps(k, (-9.8, -7.4, -5.), -12.2); port(k, -1, 1, [(-17, 4, PORT_Z), (-17.4, 4, 6)], .3); rack(k, -17.6, 17, -1.3 + 14.2, 2.4, 5.2, two=False) if False else None
    port(k, 1, 0, [(16.6, 12, PORT_Z), (16.6, 12, 6)], .3, 'white', PAINT); port(k, 1, 1, [(17, 4, PORT_Z), (17, -1, PORT_Z), (17, -1, 9)], .24, 'orange', PAINT); port(k, 1, 3, [(16.9, -12, PORT_Z), (16.9, -7.4, PORT_Z), (15.6, -6, PORT_Z)], .3)
    k.tag = 'transfer'; k.pipe([(-17.6, 11.6, 6.2), (9, 11.6, 6.2), (9, 11.6, 9), (12, 11.6, 9)], .36); [k.beam((q, 11.6, .15), (q, 11.6, 5.8), .24, 'frame') for q in (-17, -9, -.2, 8.4)]; poles(k, ((-18.8, -14.6), (18.8, -14.6), (-18.8, 14.6))); monitor(k, -18.4, -7.5, 0); monitor(k, 8.4, -14.6, 120); return k
