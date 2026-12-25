"""Derrick-supported elevated flare with knockout drum. The flame starts at the tip, 55.6 m up."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 2, 2); k.tag = 'derrick'; H, top = 47., 55.6; hw = lambda z: 3.3 - 2.35 * z / H; cor = ((-1, -1), (1, -1), (1, 1), (-1, 1)); levels = [.3, 6, 11.5, 17, 22.2, 27.2, 32, 36.6, 41, 44.2, H]; X, Y = 0., 0.
    for i, (a, b) in enumerate(zip(levels, levels[1:])):
        c = 'red' if i % 2 else 'white'
        for j, (sx, sy) in enumerate(cor):
            tx, ty = cor[(j + 1) % 4]; A, B, D, E = V(sx * hw(a), sy * hw(a), a), V(sx * hw(b), sy * hw(b), b), V(tx * hw(a), ty * hw(a), a), V(tx * hw(b), ty * hw(b), b); k.beam(A, B, .28 - .012 * i, c, 'L'); k.beam(B, E, .13, c, 'L')
            if lod < 2 or i % 2 == 0: k.beam(A, E, .1, c, 'L'); k.beam(D, B, .1, c, 'L')
    for s in cor: k.box((s[0] * 3.3, s[1] * 3.3, .4), (1., 1., .6), 'concrete', CONCRETE)
    k.tag = 'riser'; k.cyl((0, 0, .8), (0, 0, 49), .48, 'steel', HOT, step=2., caps=False); k.lathe([(.48, 0), (.95, .8), (.95, 3.), (.5, 3.8)], (0, 0, 46.2), (0, 0, 1), 'steel', HOT); k.lathe([(.5, 0), (.5, 3.6), (.62, 3.7), (.62, 5.5), (.52, 5.5), (.5, 3)], (0, 0, 50.), (0, 0, 1), 'dark', HOT); k.disc((0, 0, 54.6), (0, 0, 1), .5, 'black'); k.torus((0, 0, 54.7), (0, 0, 1), .8, .07, 'steel', HOT)
    for a in (0, 120, 240): k.pipe([polar(.75, a, 1.2), polar(.75, a, 54.2), polar(.62, a, 55.2)], .055, 'steel', GALV, step=6.); k.cyl(polar(.68, a, 54.8), polar(.62, a, 55.7), .11, 'dark', HOT)
    for a in (60, 180): k.pipe([polar(.72, a, 1.), polar(.72, a, 54.7)], .09, 'alu', CLAD, step=6.)
    for z in (17, 32, 46.4): r = hw(z) + 1.; k.deck(-r, -r, r, -.7, z, rails='swe', beams=False); k.deck(-r, .7, r, r, z, rails='nwe', beams=False)
    z = .3
    for i, q in enumerate((17, 32, 46.4)): k.ladder((1.05 if i % 2 else -1.05, -hw(q) - .15, z), q - z, (0, -1, 0)); z = q
    k.tag = 'knockout drum'; y = -4.; k.pipe([(-4.6, y, PORT_Z), (-3.4, y, PORT_Z)], .4, 'steel', GALV); port(k, -1, 1, [(-5, y, PORT_Z), (-5, -5.4, PORT_Z)], .4); ground_drum(k, .2, -5.5, 8.6, 1.15, 'steel', PAINT, '#c9a04a', '#e8f6ff', z=2.3); k.pipe([(3.2, -5.5, 3.3), (3.2, -5.5, 4.6), (3.2, 0, 4.6), (.4, 0, 4.6)], .42, 'steel', GALV, bend=.9)
    k.cyl((5.2, 4.6, .15), (5.2, 4.6, 3.4), .85, 'steel', step=1.2); k.lathe(k.head(.85), (5.2, 4.6, 3.4), (0, 0, 1), 'steel'); k.pump(5.6, -2, 90, .6, 'blue', lift=1.); k.box((-5.6, 3.6, 1.1), (.9, 1.6, 1.8), 'grey'); k.box((-5.1, 3.6, 1.4), (.05, 1.1, .8), 'black')
    [k.cyl((-5.8 + i * .5, 5.8, .15), (-5.8 + i * .5, 5.8, 1.8), .18, 'orange') for i in range(4)]
    k.flare = V(0, 0, 55.6); lamps(k, [(0, -3, 19), (0, -2, 34), (-5, -5, 5), (4, -6, 5)]); poles(k, ((6.8, 6.8),), 6); monitor(k, -6.6, -7, 40); return k
