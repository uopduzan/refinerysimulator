"""Amine absorber and regenerator, Claus furnace and condensers, sulfur pit, incinerator stack."""
import math
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *


def build(lod):
    k = site(lod, 3, 3); k.tag = 'absorber'; zt = tower(k, -7.4, 5., [(1.15, 17)], (8, 14.5), 2.8, 'alu', CLAD, '#c6e03a', '#f3f7c0', drops=((50, .16, 13, 4),)); vapour(k, -7.4, 5, zt, .28, [(-7.4, 9.6, zt + 1.6), (-7.4, 9.6, 6.6), (9, 9.6, 6.6), (9, 0, 6.6), (9, 0, 3)])
    zt = tower(k, -2.4, 6.4, [(1.3, 13)], (7.6, 12.6), 2.6, 'white', PAINT, '#c6e03a', '#f3f7c0', drops=((30, .16, 10, 4),)); vapour(k, -2.4, 6.4, zt, .26, [(.6, 6.4, zt + 1.6), (.6, 6.4, 5), (.6, 3, 5)])
    k.tag = 'claus furnace'; X, Y, Z = -5.2, -2.4, 2.6; k.lathe([(0, 0), (.9, 0), (.9, .5), (1.45, 1.1)] + [(1.45, z) for z in (2.4, 3.8, 5.2)] + [(1.2, 5.8), (1.2, 9.4), (.8, 9.8), (0, 9.8)], (X - 4.4, Y, Z), (1, 0, 0), 'casing', CASING); [k.box((X + q, Y, 1.), (.45, 2.4, 1.8), 'concrete', CONCRETE) for q in (-2.6, .2, 3.6)]; k.cyl((X - 4.9, Y, Z), (X - 4.4, Y, Z), .6, 'dark'); k.disc((X - 4.92, Y, Z), (-1, 0, 0), .4, 'fire', FIRE); [k.lathe([(1.45, -.1), (1.62, -.1), (1.62, .1), (1.45, .1)], (X + q, Y, Z), (1, 0, 0), 'frame') for q in (-3., -1.6, -.2, .8)]; core(k, 1.2, 5, (X - 1., Y, Z), '#ffcf2a', '#ff7a2a', True)
    k.box((X - 1, Y - 1.44, Z), (.4, .08, .4), 'fire', FIRE)
    k.tag = 'converters'; raised_drum(k, 5.2, 2.6, 5.6, 8., 1.3, 'alu', CLAD, '#ffcf2a', '#c6e03a')
    for i in range(3): ground_drum(k, 5.4, -2.2 - i * 2.4 + .3, 6.2, .72, ('green', 'rail', 'green')[i], PAINT, '#ffe25a', '#c6e03a', z=1.9); k.pipe([(3.4 + i * 1.8, 2.6, 4.4), (3.4 + i * 1.8, 1, 3.6), (3.4 + i * 1.8, -1.9 - i * 2.4, 3.6), (3.4 + i * 1.8, -1.9 - i * 2.4, 2.6)], .24, bend=.5)
    k.tag = 'sulfur'; k.box((-3.4, -8.4, .45), (9.4, 4.6, .6), 'concrete', CONCRETE, grid=1.5); k.box((-3.4, -8.4, .78), (8.6, 3.8, .1), '#e8cf2e', bevel=0, grid=.9)
    rng = np.random.default_rng(4)
    for cx, cy, R, H in ((-5.6, -8.4, 1.75, 1.7), (-2.6, -8.7, 1.5, 1.4), (-.4, -8., 1.2, 1.1)):  # piles of solid sulfur
        n, m = [22, 12, 8][lod], [6, 4, 3][lod]; P = [V(cx, cy, .8 + H)]; F = []
        for j in range(1, m + 1):
            for i in range(n): a = 360 * i / n; f = j / m; P.append(V(cx, cy, .8 + H * (1 - f) ** 1.1 * rng.uniform(.9, 1.08)) + polar(R * f * rng.uniform(.93, 1.07), a))
        F += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        for j in range(m - 1):
            for i in range(n): a, b = 1 + j * n + i, 1 + j * n + (i + 1) % n; F += [(a, a + n, b + n), (a, b + n, b)]
        P = np.array(P); N = np.array([unit(np.append(p[:2] - (cx, cy), 0) * H + V(0, 0, R * .8)) for p in P]); k.add(P, N, P[:, :2] + 20, F, '#efd630')
    k.pipe([(3.4, -7, 1.2), (3.4, -9, 1.2), (.8, -9, 1.2), (.8, -9, 2.6), (-1, -8.6, 2.6)], .16, 'rail', PAINT, bend=.3)
    k.tag = 'incinerator'; k.cyl((6., 7.8, 2.2), (9., 7.8, 2.2), 1., 'casing', CASING, step=1.); k.box((8.9, 7.8, .5), (2.8, 2.8, .7), 'concrete', CONCRETE); stack(k, 9., 7.8, .7, 31, .8, deck=17); coolers(k, 3.6, 9.2, 1, 4., 4., 5.2, fans=1, walk=False, lines=False)
    port(k, -1, 1, [(-9.2, 0, PORT_Z), (-9.2, 3.4, PORT_Z)], .26, 'rail', PAINT); port(k, 1, 1, [(9, 0, PORT_Z), (9, 0, 5)], .26); pumps(k, (6.4, 8.6), -10., s=.7, header=False); building(k, -9., -7.4 - .8, 0.1, .1, .1, door=False) if False else None
    k.tag = 'site'; lamps(k, [(-3, -6, 5), (5, -5, 5)]); poles(k, ((-10.9, -10.9), (10.9, -10.9), (-10.9, 10.8))); monitor(k, -10.4, -5.2, -20); return k
