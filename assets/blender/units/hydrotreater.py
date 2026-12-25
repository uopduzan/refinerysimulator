"""Cylindrical furnace, heavy-wall reactor, high-pressure separator, stripper, hydrogen compressor."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 4, 4); k.tag = 'heater'; can_heater(k, -9.6, -6.2, 3.1, 8.6, 27)
    k.tag = 'reactor'; X, Y = -.6, .8; zt = tower(k, X, Y, [(2.15, 19)], (8.5, 15.5), 4.2, 'steel', PAINT, '#ffb24a', '#e8f6ff', wide=1.5); [k.lathe([(2.15, -.16), (2.32, -.16), (2.32, .16), (2.15, .16)], (X, Y, z), (0, 0, 1), 'steel') for z in (6.2, 12, 18, 23)]; k.flange((X, Y, zt + .2), (0, 0, 1), .7, 'steel', GALV); k.pipe([(X, Y, zt), (X, Y, zt + 1.7), (-9.6, Y, zt + 1.7), (-9.6, Y, 9), (-9.6, -3, 9)], .42, bend=1., flanges=(.5,)); k.pipe([(X, Y, 3.6), (X, Y, 1.6), (X, -4.4, 1.6), (X, -4.4, 5.2)], .38, bend=.8)
    k.tag = 'stripper'; zt = tower(k, 9.6, 2.2, [(1.35, 6), (1.1, 13)], (8.6, 14.6, 20.4), 3., 'white', PAINT, hot='#ffb24a', cool='#e8f6ff', drops=((40, .18, 16, 5), (160, .2, 11, 3))); vapour(k, 9.6, 2.2, zt, .3, [(5.4, 5, zt + 1.6), (5.4, 5, 10.2), (0, 7.4, 10.2)])
    k.tag = 'coolers'; coolers(k, -4.2, 11., 3, 4.8, 6.6, 7.4, walk=False); k.tag = 'separator'; raised_drum(k, 9.8, 10.4, 6., 7.4, 1.35, 'steel', PAINT, '#c9d06a', '#e8f6ff')
    exchangers(k, (.2, 2.9), -8, 6.6, .75, ('green',)); compressor(k, 9.4, -10.4, 8.6, 6., color='green'); pumps(k, (-3.6, -1.6), -13., s=.8, header=True); kettle(k, 9.8, -3., 4.8, .75); k.tag = 'chloride guard'; [(k.shell(-14 + i * 2.6, 6.2, 1.2, [(.85, 3.6)], 'white', PAINT), k.cyl((-14 + i * 2.6, 6.2, .15), (-14 + i * 2.6, 6.2, 1.25), .8, 'concrete', CONCRETE)) for i in range(2)]
    port(k, -1, 1, [(-13.6, 4, PORT_Z), (-6, 4, PORT_Z), (-6, -4, PORT_Z)], .3); port(k, -1, 3, [(-13, -12, PORT_Z), (-6, -12, PORT_Z), (-6, -14.6, PORT_Z), (6, -14.6, PORT_Z)], .24, 'white', PAINT); port(k, 1, 0, [(13.7, 12, PORT_Z), (13.7, 12, 7.8), (12.4, 11, 7.8)], .24, 'rail', PAINT); port(k, 1, 2, [(12.6, -4, PORT_Z), (12.6, 1, PORT_Z)], .3)
    poles(k, ((-14.8, -14.8), (14.8, -14.8), (14.8, 7))); monitor(k, -14.6, -9.4, 0); controls(k, ((-11.8, 1.4), (4.6, -1.6))); return k
