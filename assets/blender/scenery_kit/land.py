"""Trees, plants, rocks, and what you see in the distance."""
from .base import *
from .yard import mesh_fence

def leaves(k, rng, blobs, n, size, colors):
    """Cards of leaves on the skin of a few overlapping balls. The shader cuts the leaf shapes."""
    n = [n, n * 2 // 5, n // 7][k.lod]; size *= [1, 1.5, 2.35][k.lod]; vol = np.array([b[3] ** 2 for b in blobs]); mid = np.average([b[:3] for b in blobs], 0, vol)
    for i in range(n):
        b = blobs[rng.choice(len(blobs), p=vol / vol.sum())]; d = rng.normal(size=3); d /= np.linalg.norm(d); d[2] = abs(d[2]) * .95 - .3 if rng.random() < .75 else d[2]; p = V(*b[:3]) + d * b[3] * rng.uniform(.72, 1.02) * V(1, 1, .72)
        nn = unit(unit(p - mid + V(0, 0, 1.2)) + rng.normal(size=3) * .25); u = unit(np.cross(rng.normal(size=3), d)); v = unit(np.cross(d + rng.normal(size=3) * .5, u)); s = size * rng.uniform(.75, 1.25) / 2
        k.add([p - u * s - v * s, p + u * s - v * s, p + u * s + v * s, p - u * s + v * s], [nn] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], colors[rng.integers(len(colors))], LEAF)

def trunk(k, pts, r, r2):
    n = [9, 6, 4][k.lod]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): t = lambda j: r + (r2 - r) * j / (len(pts) - 1); k.cyl(a, b, t(i), '#5a4a3a', BARK, r2=t(i + 1), seg=n, caps=False)

GREEN = ('#4d6230', '#5a6f36', '#435729', '#667a3f')
def live_oak(k, seed, h, wide):
    g = np.random.default_rng(seed); top = V(g.uniform(-.4, .4), g.uniform(-.4, .4), h * .38); trunk(k, [V(0, 0, -.3), V(0, 0, h * .12), top], .042 * h, .03 * h); blobs = [(0, 0, h * .72, h * .3)]
    for i in range(7): a = i * 51 + g.uniform(-15, 15); q = polar(wide * g.uniform(.5, .72), a, h * g.uniform(.5, .74)); trunk(k, [top, (top + q) / 2 + V(0, 0, h * .05), q], .02 * h, .006 * h); blobs.append((*q, h * g.uniform(.2, .27)))
    leaves(k, g, blobs, 1500, .95, GREEN)
@asset(12, 12, solid=False)
def oak(k): live_oak(k, 3, 9, 6)
@asset(9, 9, solid=False)
def oak2(k): live_oak(k, 8, 11, 4.4)

@asset(6, 6, solid=False)
def pine(k):
    g = np.random.default_rng(5); h = 17; trunk(k, [V(0, 0, -.3), V(.1, 0, h * .5), V(0, .1, h * .97)], .24, .05); blobs = []
    for i in range(16): t = i / 15; q = polar((1 - t) * 2.3 + .3, i * 137.5, h * (.5 + .46 * t)); trunk(k, [V(0, 0, q[2] - .3), q], .05, .02); blobs.append((*q, (1 - t) * .9 + .75))
    leaves(k, g, blobs, 1100, .85, ('#3a5130', '#445c35', '#33482b'))

@asset(3, 3, solid=False)
def shrub(k): g = np.random.default_rng(2); leaves(k, g, [(0, 0, .55, .85), (.8, .3, .4, .6), (-.7, .4, .45, .65), (.1, -.7, .35, .55)], 330, .5, GREEN + ('#77783f',))

@asset(3, 3, solid=False)
def reeds(k):
    g = np.random.default_rng(4)
    for i in range([90, 40, 14][k.lod]):
        p = V(*(g.normal(size=2) * .55), -.4); a = g.uniform(0, 360); h = g.uniform(1.3, 2.5); u = polar([.035, .06, .13][k.lod], a); t = p + V(*(g.normal(size=2) * .3), h); k.add([p - u, p + u, t + u * .3, t - u * .3], [unit(V(0, 0, 1) + polar(.4, a))] * 4, [(9, 0), (9, 0), (9, 1), (9, 1)], [(0, 1, 2), (0, 2, 3)], ('#7c7d45', '#8f8650', '#66733b')[i % 3], LEAF)

@asset(3, 3)
def rock(k):
    g = np.random.default_rng(1)
    for c, s in (((0, 0, .3), 1.), ((1., .4, .15), .55), ((-.8, .7, .1), .45)):
        n, m = [(12, 8), (8, 5), (6, 3)][k.lod]; P = np.array([[(math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)] for b in np.linspace(.01, math.pi - .01, m)]); ph = g.uniform(0, 6, 3)
        r = s * (1 + .22 * np.sin(P[..., 0] * 3 + ph[0]) + .18 * np.sin(P[..., 1] * 4 + ph[1]) + .12 * np.sin(P[..., 2] * 5 + ph[2])); Q = P * r[..., None] * V(1.1, .85, .7) + V(*c); F = [t for i in range(m - 1) for j in range(n) for t in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + j), (i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]; k.add(Q.reshape(-1, 3), P.reshape(-1, 3), P.reshape(-1, 3)[:, :2] * 2 + 3, F, '#8d877a', ROCK)

@asset(12, 12)
def pylon(k):
    """High-voltage tower. Wires leave along x, from the ends of the arms."""
    H = 42; w = lambda z: 4.2 * (1 - z / H) ** 1.35 + .55; zs = [0, 7, 13.5, 19.5, 25, 30, 34, 38, H]; S = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for a, b in zip(zs, zs[1:]):
        for i in range(4):
            p, q = S[i], S[(i + 1) % 4]; A = lambda s, z: V(s[0] * w(z), s[1] * w(z), z); k.beam(A(p, a), A(p, b), .22, 'galv', 'L', cls=GALV)
            if k.lod < 2: k.beam(A(p, a), A(q, b), .1, 'galv', 'L', cls=GALV); k.beam(A(q, a), A(p, b), .1, 'galv', 'L', cls=GALV)
            k.beam(A(p, b), A(q, b), .1, 'galv', 'L', cls=GALV)
    for z, l in ((26, 8.5), (32, 7), (38, 5.5)):
        for s in (-1, 1): [k.beam((q, s * .8, z + (1.2 if u else 0)), (0, s * l, z), .12, 'galv', 'L', cls=GALV) for q in (-.8, .8) for u in (0, 1)]; k.lathe([(.05, 0)] + [(r, -.2 - i * .28) for i in range([7, 3, 1][k.lod]) for r in (.17, .07)], (0, s * l, z), (0, 0, 1), '#7a5a48', CLEAN)

@asset(200, 34)
def ship(k):
    """Oil tanker, bow to the east. The waterline is at zero."""
    n = [40, 22, 11][k.lod]; L, B, D = 176, 27, 11; X = np.linspace(-L / 2, L / 2, n)
    def half(x, t): u = max(0, (x - 58) / 30); s = max(0, (-x - 70) / 18); return B / 2 * (1 - min(1, u) ** 2.2) ** .6 * (1 - .28 * s * s) * (1 - .07 * (1 - t))
    P = lambda x, y, z: (x + (z / D * 5 * max(0, (x - 58) / 30)), y, z)
    for lo, hi, c in ((-3, 1.2, '#7c2d22'), (1.2, D, '#20303c')):
        for s in (-1, 1):
            pts, uv, nn = [], [], []
            for x in X:
                for z in (lo, hi): t = max(0, z / D); pts.append(P(x, s * half(x, t), z)); uv.append(((x + 90) * .5, z + 4)); e = .5; nn.append(unit(V((half(x - e, t) - half(x + e, t)) / (2 * e), s, 0)))
            k.add(pts, nn, uv, [f for i in range(n - 1) for f in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))], c, PAINT)
    st = half(-L / 2, 1); k.add([(-L / 2, -st, -3), (-L / 2, st, -3), (-L / 2, st, D), (-L / 2, -st, D)], [(-1, 0, 0)] * 4, [(0, 0), (20, 0), (20, 10), (0, 10)], [(0, 1, 2), (0, 2, 3)], '#20303c'); dk = [P(x, s * half(x, 1), D) for x in X for s in (-1, 1)]; k.add(dk, [(0, 0, 1)] * len(dk), [(p[0] * .5 + 50, p[1] + 20) for p in dk], [f for i in range(n - 1) for f in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))], '#7a3a2c', PAINT)
    m = [44, 22, 8][k.lod]; [k.rail([P(x, s * (half(x, 1) - .15), D) for x in np.linspace(-86, 84, m)], kick=False) for s in (-1, 1)]
    w = '#e6e4da'; k.box((-68, 0, D + 6), (13, 23, 12), w, grid=3.); k.box((-67, 0, D + 13.4), (10, 25.6, 2.8), w); k.box((-61.9, 0, D + 13.6), (.2, 24, 1.3), '#1d262c', GLASS); k.box((-67, 0, D + 15), (11, 26.4, .3), w); [k.box((-61.4, 0, D + 2.2 + i * 3), (.1, 20, .9), '#27333b', GLASS) for i in range(4)]; k.box((-80, 0, D + 5), (7, 8, 10), '#20303c'); k.cyl((-80, 0, D + 10), (-80, 0, D + 15), 1.8, '#c86a24'); k.cyl((-67, 0, D + 15), (-67, 0, D + 24), .25, w); k.stacks.append(V(-80, 0, D + 15.5))
    for y, r, c in ((-2.4, .35, 'red'), (-1.2, .35, 'steel'), (0, .45, 'steel'), (1.3, .35, 'green'), (2.6, .3, 'rail')): k.cyl((-56, y, D + 1.3), (62, y, D + 1.3), r, c, seg=[12, 7, 5][k.lod])
    for x in np.arange(-54, 62, [5, 10, 30][k.lod]): k.box((x, 0, D + .5), (.3, 7, 1.), 'frame')
    for y in range(-10, 11, 2): k.cyl((0, y, D + 1.9), (3, y, D + 1.9), .28, 'galv', GALV)
    for x in np.arange(-48, 60, 13): [k.lathe([(1.1, 0), (1.1, .8), (0, .95)], (x, y, D), (0, 0, 1), '#7a3a2c') for y in (-7, 7)]
    k.cyl((4, -6, D), (4, -6, D + 13), .7, w); k.tube([(4, -6, D + 12.5), (20, -6, D + 15)], .4, w); k.cyl((74, 0, D), (74, 0, D + 12), .4, w); k.lamps += [V(0, 0, D + 9), V(40, 0, D + 7), V(-40, 0, D + 7)]

@asset(120, 60)
def jetty(k):
    """Loading berth. The approach runs north to the shore; ships lie along the south side. Deck at 3 m."""
    z = 3.; k.box((0, 0, z - .4), (46, 14, .8), 'concrete', CONCRETE, grid=3.); k.box((0, 27, z - .4), (7, 41, .8), 'concrete', CONCRETE, grid=3.)
    for x in np.arange(-20, 21, 8): [k.cyl((x, y, -8), (x, y, z - .8), .55, 'concrete', CONCRETE) for y in (-5, 5)]
    for y in np.arange(13, 47, 8): [k.cyl((x, y, -8), (x, y, z - .8), .5, 'concrete', CONCRETE) for x in (-2.6, 2.6)]
    for s in (-1, 1): k.rail([(s * 3.4, 7, z), (s * 3.4, 47.4, z)]); k.rail([(s * 3.4, 7, z), (s * 22.8, 7, z), (s * 22.8, -6.6, z)])
    for x in (-54, -34, 34, 54):  # mooring points with walkways
        k.box((x, 2, z - .6), (6, 6, 1.2), 'concrete', CONCRETE); [k.cyl((x + a, 2 + b, -8), (x + a, 2 + b, z - 1), .5, 'steel', HOT) for a in (-2, 2) for b in (-2, 2)]; k.lathe([(.45, 0), (.35, .5), (.6, .7), (.6, .85), (0, .9)], (x, 1, z), (0, 0, 1), 'rail'); s = np.sign(x); a = x - s * 3; b = a - s * (8 if abs(x) < 40 else 14); lo, hi = sorted((a, b if abs(x) > 40 else s * 23)); k.deck(lo, 1.4, hi, 2.6, z + .02, rails='ns')
    for x in (-18, -6, 6, 18): k.box((x, -7.4, z - 1.4), (2.6, .8, 3.4), 'black', RUBBER)
    for i, x in enumerate((-6, -1, 4)):  # loading arms
        k.cyl((x, -3.6, z), (x, -3.6, z + 9), .4, 'white'); k.tube([(x, -3.6, z + 9), (x, -9.5, z + 14), (x, -13.5, z + 9.8)], .24, ('red', 'blue', 'green')[i]); k.box((x, -1.8, z + 9.6), (1, 2.2, 1.), 'dark'); k.pipe([(x, -3.6, z + 1), (x, 2, z + 1), (x, 2, z + .7)], .24, 'steel', GALV, bend=.5)
    for i, (r, c) in enumerate(((.26, 'steel'), (.26, 'alu'), (.2, 'red'))): X = -2.7 + i * .75; k.pipe([(X, 47, z + .5), (X, 2, z + .5), (-8, 2, z + .5) if i == 0 else (X, -2, z + .5)], r, c, GALV, bend=.5)
    k.box((14, 3.5, z + 1.6), (6, 4, 3.2), 'white', grid=1.5); k.box((14, 3.5, z + 3.3), (6.6, 4.6, .2), 'blue'); window(k, (13, 1.47, z + 1.9), 2, 1); k.box((15.8, 1.46, z + 1.1), (1, .08, 2.1), 'frame'); k.deck(-18.5, -4.5, -13.5, .5, z + 10); [k.beam((x, y, z), (x, y, z + 10), .3, 'frame') for x in (-18.2, -13.8) for y in (-4.2, .2)]; k.ladder((-16, .85, z), 10, (0, 1, 0)); [k.lamp(x, 5.6, z, 8) for x in (-20, 0, 20)]; k.lamp(3, 26, z, 8, arm=(-1, 0)); k.lamp(3, 44, z, 8, arm=(-1, 0))

@asset(14, 14)
def watertower(k):
    k.lathe([(1.9, 0), (1.5, 3), (1.4, 24), (3, 27.5), (6.6, 30.5), (7.4, 33.5), (6.6, 36.5), (3.2, 38.8), (0, 39.4)], (0, 0, 0), (0, 0, 1), '#cfd6d8', seg=[48, 26, 14][k.lod]); k.lathe([(7.42, 32.6), (7.44, 34.4)], (0, 0, 0), (0, 0, 1), 'blue', seg=[48, 26, 14][k.lod])

@asset(16, 4)
def railcar(k):
    k.box((0, 0, 1.05), (14.6, 2.2, .3), 'black'); k.lathe([(0, -6.9)] + [(a, -6.3 - b) for a, b in k.head(1.45, .4)[::-1][1:]] + [(1.45, 6.3)] + [(a, 6.3 + b) for a, b in k.head(1.45, .4)[1:]], (0, 0, 2.7), (1, 0, 0), 'black', PAINT); k.cyl((0, 0, 4.1), (0, 0, 4.6), .5, 'black'); k.deck(-1.3, -1.2, 1.3, 1.2, 4.3); k.ladder((0, -1.6, .9), 3.4, (0, -1, 0), cage=False)
    for x in (-5.4, 5.4): k.box((x, 0, .7), (2.4, 2., .35), 'rust', HOT); [k.cyl((x + a, s * .72, .46), (x + a, s * .86, .46), .45, 'rust', HOT, seg=[18, 10, 6][k.lod]) for a in (-.9, .9) for s in (-1, 1)]

@asset(16, 4)
def track(k):
    k.box((0, 0, .02), (16, 3.6, .16), '#857f76', ROCK, grid=1.2, bevel=0); [k.box((x, 0, .13), (.24, 2.5, .14), '#5b4a3a', BARK, bevel=0) for x in np.arange(-7.8, 8, .6 if k.lod < 2 else 2.)]; [k.box((0, s * .75, .25), (16, .07, .16), 'rust', HOT, bevel=0) for s in (-1, 1)]
