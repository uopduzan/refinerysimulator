"""Alkylation: three horizontal contactors with end motors, acid settlers above them, deisobutaniser, refrigeration."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 4, 4); k.tag = 'contactors'
    for i, y in enumerate((-12.4, -8.6, -4.8)):
        x = -6.4; k.drum((x, y, 2.5), 9.4, 1.2, 'green', PAINT); k.flange((x + 3.9, y, 2.5), (1, 0, 0), 1.2, 'green', PAINT); k.cyl((x + 4.6, y, 2.5), (x + 5.4, y, 2.5), .3, 'orange'); k.cyl((x + 5.4, y, 2.5), (x + 7.3, y, 2.5), .62, 'blue', step=.4); k.box((x + 6.3, y, 1.05), (2.2, 1.3, 1.8), 'concrete', CONCRETE); core(k, 1., 8.4, (x, y, 2.5), '#ff9ed2', '#8fd3f0', True)
        [k.lathe([(.62, -.03), (.7, -.03), (.7, .03), (.62, .03)], (x + 5.7 + j * .25, y, 2.5), (1, 0, 0), 'blue') for j in range(6 if lod < 2 else 0)]; [k.pipe([(x + q, y, 3.6), (x + q, y, 4.6), (x + q, y + 1.9, 4.6), (x + q, y + 1.9, .9 if q < 0 else 4.4)], .24, 'white', PAINT, bend=.5, flanges=(.08,)) for q in (-2.4, 1.8)]; k.nozzle((x, y, 3.65), (0, 0, 1), .3, .4, blind=True)
    k.tag = 'settlers'; [raised_drum(k, -6.6, y, 8.2, 12.6, 1.7, 'white', PAINT, '#ff9ed2', '#8fd3f0', rails='swe') for y in (1.2,)]; k.pipe([(-8.8, -2.9, 4.6), (-8.8, -.6, 4.6), (-8.8, 1.2, 6.4)], .3, 'white', PAINT); [k.lathe([(1.7, -.35), (1.72, -.35), (1.72, .35), (1.7, .35)], (-6.6 + q, 1.2, 8.2), (1, 0, 0), 'green') for q in (-3.4, 3.4)]
    k.tag = 'towers'; zt = tower(k, 8., 5.4, [(1.75, 30)], (9.6, 18, 26.4, 33), 3.6, 'alu', CLAD, '#ff9ed2', '#8fd3f0', drops=((38, .24, 25, 5), (56, .2, 18, 5), (-200, .22, 12, 4))); vapour(k, 8, 5.4, zt, .45, [(4.6, 8.4, zt + 1.7), (4.6, 8.4, 10.2), (0, 9.6, 10.2)], up=1.7); zt = tower(k, 12.8, -1.4, [(1.2, 19)], (8.8, 16.4), 3., 'white', PAINT, '#ff9ed2', '#8fd3f0'); vapour(k, 12.8, -1.4, zt, .26, [(12.8, 1.4, zt + 1.6), (12.8, 1.4, 8), (10, 10, 8)])
    k.tag = 'coolers'; coolers(k, -5.2, 11.6, 4, 4.7, 6.2, 7.6, walk=False); kettle(k, 6.6, -.4, 5.2, .8); compressor(k, 9., -8.6 + .2, 9., 6., color='green'); pumps(k, (4.8, 7.2, 9.6), -13.4, s=.85)
    k.tag = 'acid tanks'; [(k.cyl((q, 11.6, .15), (q, 11.6, 4.4), 1.4, 'rail', step=1.1), k.lathe([(1.42, 0), (0, .5)], (q, 11.6, 4.4), (0, 0, 1), 'rail'), k.rail([V(q, 11.6, 4.45) + polar(1.35, a) for a in range(0, 360, 40)], closed=True, kick=False)) for q in (7.6, 11.)]; k.box((9.3, 9.7, .55), (7.4, .25, .8), 'concrete', CONCRETE); k.box((9.3, 13.5, .55), (7.4, .25, .8), 'concrete', CONCRETE)
    port(k, -1, 1, [(-13.9, 4, PORT_Z), (-13.9, -2.6, PORT_Z), (-10, -2.6, PORT_Z), (-10, -4, 3.4)], .26, 'white', PAINT); port(k, 1, 0, [(13.4, 12, PORT_Z), (13.4, 7, PORT_Z), (9.6, 6.6, PORT_Z)], .28); port(k, 1, 2, [(13.6, -4, PORT_Z), (13.6, -3, PORT_Z)], .24, 'white', PAINT)
    k.tag = 'safety shower'; k.tube([(1.2, -15, .15), (1.2, -15, 2.4), (1.8, -15, 2.4)], .06, 'green', seg=8); k.cyl((1.8, -15, 2.2), (1.8, -15, 2.4), .24, 'green', r2=.08); poles(k, ((-14.8, -14.8), (14.8, -14.8), (14.8, 6.4))); monitor(k, -14.4, -6.6, 0); lamps(k, [(-6, -14, 6), (-6, -6.6, 6)]); return k
