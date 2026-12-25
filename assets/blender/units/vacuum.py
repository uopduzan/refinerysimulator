"""Wide-bellied vacuum column with steam ejectors on top, fed by its own furnace through a fat transfer line."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 4, 4); k.tag = 'column'; x, y = 2.8, 1.6; secs = [(2.2, 3.4), (5., 13.5), (2.9, 4.6)]
    zt = tower(k, x, y, secs, (11.2, 16.8, 22.4, 30.4), 5.4, hot='#ff6a2b', cool='#b07a2e', wide=1.6, drops=((38, .32, 24, 6), (52, .24, 18, 6), (-205, .3, 25, 6), (-218, .22, 14, 5)))
    for a in range(-170, 180, 45): p = V(x, y, 0) + polar(4.4, a); k.beam(p + V(0, 0, .15), p + V(0, 0, 10.6), .42, 'frame', up=polar(1, a)); k.box(p + V(0, 0, .35), (.9, .9, .45), 'concrete', CONCRETE, yaw=a)
    [k.lathe([(5., -.16), (5.22, -.16), (5.22, .16), (5., .16)], (x, y, z), (0, 0, 1), 'alu', CLAD) for z in (14.2, 19.6)]
    k.tag = 'ejectors'  # three-stage steam ejectors and their condensers
    vapour(k, x, y, zt, .85, [(x + 6.6, y + 4.4, zt + 2.4), (x + 6.6, y + 4.4, 19.5)], up=2.4); ex, ey = x + 7.4, y + 6.4; k.deck(ex - 3.6, ey - 3.4, ex + 2.6, ey + 2.6, 13.6, rails='nswe'); [k.beam((ex + a, ey + b, .15), (ex + a, ey + b, 13.4), .3, 'frame') for a in (-3.4, 2.4) for b in (-3.2, 2.4)]; [k.beam((ex - 3.4, ey + b, z), (ex + 2.4, ey + b, z), .22, 'frame') for b in (-3.2, 2.4) for z in (5, 9.4)]; k.ladder((ex + 1.4, ey - 3.8, .15), 13.4, (0, -1, 0))
    for i in range(3): p = V(ex - 1.9 + i * 1.6, ey - 1.6, 18.6); k.lathe([(.5, 0), (.5, -.9), (.17, -2.2), (.17, -2.7), (.36, -4.1)], p, (0, 0, 1), 'steel', GALV); k.pipe([p + V(0, 0, -.3), p + V(0, 0, .5)], .5, 'steel', GALV, caps=True); k.pipe([p + V(0, -.5, -.3), p + V(0, -1.3, -.3), p + V(0, -1.3, -4.4)], .1)
    k.pipe([(ex - 2.6, ey - 1.6, 19.2), (ex + 1.9, ey - 1.6, 19.2)], .55, caps=True); [k.exchanger((ex - .6, ey + .1 + i * 1.7, 15.), 5.2, .66, 0, 'green', stack=True) for i in range(2)]; [k.pipe([(ex - 1.5 + i * 1.6, ey + 1., 14), (ex - 1.5 + i * 1.6, ey + 1., 1.6)], .2, 'steel', GALV) for i in range(3)]; ground_drum(k, ex - .4, ey + .4, 5.2, .95, 'steel', PAINT, '#b07a2e', '#9fd6f0', z=2.1)
    k.tag = 'heater'; box_heater(k, -9.8, -6., 7.2, 9., 8., 30); k.tag = 'transfer'; k.pipe([(-6.2, -4, 8.6), (-4.4, -4, 8.6), (-4.4, -4, 13.6), (-4.4, 1.6, 13.6), (-2.2, 1.6, 13.6)], 1., bend=1.7, flanges=(.08, .9))
    k.tag = 'coolers'; coolers(k, -8.8, 10.4, 2, 5., 6.6, 6.8, walk=True); exchangers(k, (.4, 3.2), -9.6, 6.2, .72, ('casing', 'green')); pumps(k, (6.8, 9.2, 11.6), -11.4); rack(k, -5, 13.4, -5.2, 2.4, 4.6, two=False)
    port(k, -1, 2, [(-14, -4 + .0, PORT_Z), (-14, -11.6, PORT_Z), (-9.8, -12.8, PORT_Z), (-9.8, -12.8, 5)], .34); port(k, 1, 0, [(13.7, 12, PORT_Z), (13.7, 3.4, PORT_Z), (9.4, 3.4, PORT_Z)], .3); port(k, 1, 3, [(13.6, -12, PORT_Z), (13.6, -8, PORT_Z), (12, -8, PORT_Z)], .36, 'alu', CLAD)
    poles(k, ((-14.8, -14.8), (14.8, -14.8), (-14.8, 4))); monitor(k, -3., -14.6, 60); monitor(k, 14.6, -1.6, 180); return k
