"""Three light-ends towers with reboilers and reflux drums, plus a pair of propane bullets."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 3, 4); specs = ((-7.2, 6.2, [(1.35, 5), (1.15, 27)], (9, 17, 25, 32)), (.2, 7., [(1.3, 24)], (9, 17, 24)), (7., 5.6, [(1.1, 18.5)], (8.6, 15.4)))
    for i, (x, y, s, d) in enumerate(specs): k.tag = 'towers'; zt = tower(k, x, y, s, d, 3.2, 'white' if i != 1 else 'alu', PAINT if i != 1 else CLAD, '#6fb7ff', '#e8f6ff', drops=((35, .18, 14 + i, 4.6), (155, .16, 10, 3.4))); vapour(k, x, y, zt, .3, [(x + 2.2, y + 2.2, zt + 1.6), (x + 2.2, y + 2.2, 9.6), (x + 1., 10.6, 9.6)]); k.tag = 'reboilers'; kettle(k, x + .3, y - 5.4, 4.6, .68, 0); k.pipe([(x, y, 3), (x, y - 3.4, 2.4), (x, y - 5.4, 2.4)], .22)
    k.tag = 'coolers'; coolers(k, 0, 13., 4, 4.6, 4.8, 7.2, fans=1, walk=False); rack(k, -10, 10, -3., 2.6, 4.8, two=False); k.tag = 'reflux drums'
    for i, x in enumerate((-6.6, .4, 7.2)): ground_drum(k, x, -6.6, 5.4, .9, 'steel', PAINT, '#6fb7ff', '#e8f6ff', z=2.2)
    k.tag = 'bullets'; [ground_drum(k, -4.8, y, 12.4, 1.35, 'white', PAINT, '#6fb7ff', '#ffffff', z=2.6) for y in (-10.2, -13.7)]; k.deck(-10, -12.5, .6, -11.4, 4.4, rails='nswe'); k.ladder((.9, -12, .15), 4.2, (1, 0, 0)); [k.box((-4.8, y, 2.6), (8., 2.74, .28), 'red', bevel=0) for y in (-10.2, -13.7)]
    pumps(k, (3.6, 5.8, 8.), -12.6, s=.85); port(k, -1, 1, [(-9.8, 4, PORT_Z), (-8.4, 5.4, PORT_Z)], .26, 'orange', PAINT); port(k, 1, 0, [(9.4, 12, PORT_Z), (9.4, 9, PORT_Z), (9.4, 9, 9.6), (9, 9, 9.6)], .22, 'orange', PAINT); port(k, 1, 1, [(9.2, 4, PORT_Z), (9.2, -3, PORT_Z), (9.2, -3, 5)], .22, 'white', PAINT); port(k, 1, 2, [(8.4, -4, PORT_Z), (8.4, -4, 5)], .22, 'white', PAINT)
    poles(k, ((-10.9, -15), (10.9, -15), (10.9, 8.2))); monitor(k, 2.6, -14.9, 140); monitor(k, -10.6, -7.6, -30); return k
