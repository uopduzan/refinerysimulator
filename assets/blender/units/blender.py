"""In-line fuel blender: four metered component lines into a header and static mixer."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 3, 4); cols = ('red', 'rail', 'blue', 'green'); k.tag = 'component lines'
    for i in range(4):
        y = row(k, i); c = cols[i]; port(k, -1, i, [(-6, y, PORT_Z), (-6, y, 1.3), (4.6, y, 1.3)], .26, c, PAINT)
        k.cyl((-4.7, y, .8), (-4.7, y, 2.3), .45, c); k.flange((-4.7, y, 2.2), (0, 0, 1), .45, c, PAINT, blind=True); k.lathe([(.26, -.6), (.48, -.42), (.48, .42), (.26, .6)], (-1.4, y, 1.3), (1, 0, 0), 'white'); k.box((-1.4, y, 2.1), (.5, .4, .55), 'white'); k.control_valve((.6, y, 1.3), (1, 0, 0), .26, c); k.valve((2.6, y, 1.3), (1, 0, 0), .26); k.valve((-3.2, y, 1.3), (1, 0, 0), .26); [k.box((q, y, .6), (.25, .8, .8), 'concrete', CONCRETE) for q in (-5.4, -2.3, 1.6, 3.6)]
        # component day tank behind its line, in the component's colour
        t = V(-8.2, y + 3.7, 0); k.cyl(t + V(0, 0, .15), t + V(0, 0, 5.4), 1.7, 'white', step=1.1); k.lathe([(1.7, 0), (1.72, 0), (1.72, .8), (1.7, .8)], t + V(0, 0, 3.6), (0, 0, 1), c); k.lathe([(1.75, 0), (.3, .55), (0, .6)], t + V(0, 0, 5.4), (0, 0, 1), c); k.rail([t + polar(1.65, a, 5.45) for a in range(0, 360, 36)], closed=True, kick=False); k.ladder(t + V(0, -1.95, .15) if False else t + V(1.95, 0, .15), 5.3, (1, 0, 0)); k.pipe([t + V(1.2, -1.3, .8), t + V(1.2, -2.3, .8), t + V(1.2, -2.3, 1.3)], .15, c, PAINT); k.cyl(t + V(.6, .6, 5.6), t + V(.6, .6, 6.4), .12, 'galv', GALV)
        core(k, 1.45, 4.8, tuple(t + V(0, 0, 2.7)), ('#ff7d6b', '#ffc94d', '#7fb0e0', '#8fd08a')[i], ('#ffc9bf', '#fff0c0', '#cfe6ff', '#d5f5d0')[i])
    k.tag = 'mixer'; k.pipe([(4.6, -12.4, 1.3), (4.6, 12.4, 1.3)], .42, 'alu', CLAD, caps=True); k.pipe([(4.6, 9, 1.3), (4.6, 9, 2.4), (6.9, 9, 2.4), (6.9, 9, 2.0)], .36, bend=.6)
    k.lathe([(.36, 0), (.62, .5), (.62, 4.2), (.36, 4.7)], (6.9, 9.2, 1.9), (0, -1, 0), 'orange'); [k.torus((6.9, 9.2 - .9 - i * .75, 1.9), (0, 1, 0), .63, .05, 'dark') for i in range(5)]; k.pipe([(6.9, 4.5, 1.9), (6.9, 4, 1.9), (6.9, 4, PORT_Z), (8, 4, PORT_Z)], .36, bend=.4); port(k, 1, 1, [(7.4, 4, PORT_Z)], .36); [k.box((6.9, q, .7), (.9, .35, 1.1), 'concrete', CONCRETE) for q in (8.2, 5.6)]
    k.cyl((9.6, 9.4, .15), (9.6, 9.4, 2.4), .8, 'red'); k.cyl((9.6, 11.8, .15), (9.6, 11.8, 2.4), .8, 'blue'); k.cyl((9.6, 7, .15), (9.6, 7, 2.4), .8, 'rail')
    building(k, 8.3, -4.2, 5, 4.6, 3.1, 'blue'); building(k, 8.3, -11.4, 5, 4., 2.8, 'red', 'casing'); k.tag = 'walkway'; k.deck(-1, -13.4, .1, 13.4, 3.6, rails='we'); [k.beam((x, y, .15), (x, y, 3.4), .2, 'frame') for x in (-1, .1) for y in (-13.2, -8, 0, 8, 13.2)]; k.stairs((-.45, -14.9, .15), (-.45, -13.4, 3.6)) if False else k.ladder((-.45, -13.7, .15), 3.45, (0, -1, 0))
    pumps(k, (1.6,), -14 + .3, ('green',), .7, False) if False else None; lamps(k, [(-.4, y, 6) for y in (-10, -2, 6, 12)] + [(-6, y, 5.5) for y in (-12, -4, 4, 12)]); poles(k, ((-10.9, -14.9), (10.9, 14.6))); monitor(k, 5.6, -14.4, 120); return k
