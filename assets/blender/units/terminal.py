"""Pipeline receiving station: pig receiver, meter runs, booster pumps, control hut."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 3, 3); k.tag = 'receiver'
    # the buried pipeline comes up, past a pig receiver
    k.box((-8.9, -2.5, .3), (2.2, 2.2, .3), 'concrete', CONCRETE); k.pipe([(-8.9, -2.5, .2), (-8.9, -2.5, 2.1), (-3.5, -2.5, 2.1)], .55, 'green', PAINT, bend=1.1, flanges=(.45, .8)); k.valve((-6.3, -2.5, 2.1), (1, 0, 0), .5, 'green')
    k.lathe([(.55, 0), (.55, 1.2), (.8, 2), (.8, 5.4)], (-3.4, -2.5, 2.1), (1, 0, 0), 'green'); k.flange((2.05, -2.5, 2.1), (1, 0, 0), .82, 'green', PAINT, blind=True); k.torus((2.35, -2.5, 2.1), (1, 0, 0), .45, .05, 'red'); [k.box((q, -2.5, .75), (.4, 1.3, 1.2), 'concrete', CONCRETE) for q in (-5, -1.6, .8)]
    k.box((3.6, -2.5, 1.), (2., 1.4, .1), 'dark'); [k.beam((3.6 + a, -2.5 + b, .15), (3.6 + a, -2.5 + b, 1), .1, 'dark', 'L') for a in (-.9, .9) for b in (-.6, .6)]; k.cyl((3.2, -2.5, 1.35), (4.1, -2.5, 1.35), .3, 'orange')
    # three parallel meter runs between headers
    k.tag = 'meters'; k.pipe([(-5.2, -2.5, 2.1), (-5.2, .2, 2.1), (-5.2, .2, 1.3), (-5.2, 5.2, 1.3)], .4, 'steel', GALV); k.pipe([(5.4, 5.2, 1.3), (5.4, 0, 1.3), (5.4, 0, PORT_Z), (7, 0, PORT_Z)], .4, 'steel', GALV)
    for y in (1.2, 3., 4.8): k.pipe([(-5.2, y, 1.3), (5.4, y, 1.3)], .26, 'steel', GALV, flanges=(.12, .3, .52, .8)); k.valve((-4., y, 1.3), (1, 0, 0), .26); k.valve((4.3, y, 1.3), (1, 0, 0), .26); k.lathe([(.26, -.6), (.5, -.45), (.5, .45), (.26, .6)], (-.6, y, 1.3), (1, 0, 0), 'blue'); k.box((-.6, y, 2.15), (.45, .4, .55), 'white'); k.cyl((-2.4, y, 1.1), (-2.4, y, 2.2), .4, 'steel', GALV); k.control_valve((2.2, y, 1.3), (1, 0, 0), .26); [k.box((q, y, .6), (.25, .7, .8), 'concrete', CONCRETE) for q in (-3.2, 1., 3.4)]
    port(k, 1, 1, [(6.5, 0, PORT_Z)], .4); core(k, .65, 6.5, (-.6, -2.5, 2.1), '#7a4a26', '#b57a3f', True)
    pumps(k, (-7.2, -4.2, -1.2, 1.8), -8.2, ('blue',)); building(k, 7.4, -7.6, 6, 4.6, 3.1, 'red'); building(k, -8., 8.4, 5, 3.6, 2.8, 'blue', 'casing')
    k.tag = 'mast'; m = V(9.6, 8.8, 0)
    for i in range(3): k.beam(m + polar(.6, 120 * i, .15), m + polar(.18, 120 * i, 15), .1, 'red', 'L')
    for i, z in enumerate(np.arange(1.5, 14.6, 1.6)): q = .6 - .42 * z / 15; [k.tube([m + polar(q, 120 * j, z), m + polar(q - .04, 120 * j + 120, z + 1.4)], .025, 'white' if i % 2 else 'red', seg=4) for j in range(3)]
    k.cyl(m + V(0, 0, 15), m + V(0, 0, 17), .05, 'galv'); k.lathe([(0, 0), (.3, .12), (.5, .35)], m + V(0, -.3, 13), (0, -1, 0), 'white'); lamps(k, [(9.6, 8.8, 15), (0, -1, 5)])
    k.tag = 'surge drum'; ground_drum(k, 2.8, 8.6, 7., 1.3, 'white', PAINT, '#7a4a26', '#b57a3f'); monitor(k, 10.6, 3.4, 200); poles(k, ((-10.8, -10.6), (10.8, -4))); return k
