"""Support areas: tanks, cooling, power, and the buildings people work in."""
from .base import *
from units.common import coolers, monitor, pumps, stack, reliefs, controls
import units.common as U

def closed_tank(k, R, H, color='white', x=0., y=0., band=None):
    seg = [80, 40, 22][k.lod]; n = [8, 4, 2][k.lod]; o = V(x, y, .3); k.lathe([(R + .6, 0), (R + .6, .28), (R, .3)], (x, y, .05), (0, 0, 1), 'concrete', CONCRETE, seg=seg)
    k.lathe([(R, z) for z in np.linspace(0, H, n + 1)], o, (0, 0, 1), color, seg=seg); k.lathe([(R + .08, H - .05), (R + .08, H + .06), (R * .5, H + R * .055), (0, H + R * .11)], o, (0, 0, 1), color, seg=seg)
    if band: k.lathe([(R + .02, H * .72), (R + .02, H * .82)], o, (0, 0, 1), band, seg=seg)
    if k.lod < 2:
        for i in range(1, 6): k.lathe([(R, -.03), (R + .03, -.03), (R + .03, .03), (R, .03)], o + V(0, 0, H * i / 6), (0, 0, 1), color, seg=seg)
    k.rail([o + polar(R - .15, 360 * i / [36, 20, 10][k.lod], H + .1) for i in range([36, 20, 10][k.lod])], closed=True); sweep = min(150, math.degrees(H * 1.45 / R)); ns = [int(H / .24), 26, 10][k.lod]
    f = lambda t, r, dz=0: o + polar(r, -90 - sweep * (1 - t), H * t + dz)
    for i in range(1, ns + 1): k.box(f(i / ns, R + .5), (.8, 1.05 * math.radians(sweep) * R / ns, .05), 'galv', DECK, bevel=0, yaw=-90 - sweep * (1 - i / ns))
    g = [26, 13, 6][k.lod]; k.tube([f(i / g, R + .92, -.05) for i in range(g + 1)], .06, 'rail', seg=4); k.rail([f(i / g, R + .92) for i in range(g + 1)], h=1.05, kick=False)
    k.pipe([o + V(R - .1, 0, .9), o + V(R + 1.4, 0, .9), o + V(R + 1.4, 0, .35), o + V(R + 2.6, 0, .35)], .25, 'steel', GALV, bend=.4); k.valve(o + V(R + .8, 0, .9), (1, 0, 0), .25)
    for a in (40, 160, 280): k.pipe([o + polar(R + .22, a, .2), o + polar(R + .22, a, H + .5), o + polar(R - .4, a, H + .5)], .07, 'red')
    for a in (15, 195): k.lathe([(.25, 0), (.25, .5), (.45, .55), (.45, .75), (0, .85)], o + polar(R * .7, a, H + R * .03), (0, 0, 1), 'galv', GALV)
    k.lamps.append(o + V(0, -R - .8, H + 1.4))

def bund(k, w, d, h=1.1, gap=0):
    for s in (-1, 1): k.box((0, s * d / 2, h / 2), (w, .3, h), 'concrete', CONCRETE, grid=2.5); k.box((s * w / 2, 0, h / 2), (.3, d, h), 'concrete', CONCRETE, grid=2.5)
    # Steps over the wall on the south side.
    for s in (-1, 1): k.stairs((w * .3, -d / 2 + s * 1.7, 0), (w * .3, -d / 2 + s * .35, h + .1))
    k.box((w * .3, -d / 2, h + .1), (.9, .8, .06), 'galv', DECK, bevel=0)

@asset(40, 40)
def bigtank(k):
    closed_tank(k, 14.5, 14); bund(k, 38, 38); k.box((-17.5, -17.5, .1), (1.2, 1.2, .2), 'concrete', CONCRETE); monitor(k, -17.5, -17.5, 45); k.lamp(17.6, -17.6, 0, 9, arm=(-1, 0))

@asset(24, 24)
def midtank(k):
    closed_tank(k, 8.2, 11, 'white', band='green'); bund(k, 22, 22); k.lamp(-9.6, 9.6, 0, 8, arm=(1, 0))

@asset(24, 16)
def daytanks(k):
    slab(k, 23, 15); bund(k, 22.4, 14.4, .8)
    for i, (x, c) in enumerate(((-7, 'white'), (0, 'alu'), (7, 'white'))): closed_tank(k, 2.7, 7.5, c, x, 1.4, ('blue', 'red', 'rail')[i])
    pumps(k, (-5, -2.5, 3), -4.6, header=False, s=.75)

@asset(24, 24)
def sphere(k):
    slab(k, 23, 23); R, z = 7.4, 10.2; n = [18, 10, 6][k.lod]; k.lathe([(R * math.sin(t), -R * math.cos(t)) for t in np.linspace(0, math.pi, n + 1)], (0, 0, z), (0, 0, 1), 'white', seg=[64, 34, 18][k.lod])
    if k.lod < 2: k.lathe([(R + .01, -.05), (R + .05, -.05), (R + .05, .05), (R + .01, .05)], (0, 0, z), (0, 0, 1), 'white', seg=48); k.lathe([(R + .02, -.9), (R + .02, .9)], (0, 0, z), (0, 0, 1), 'red', seg=[64, 34, 18][k.lod])
    P = [polar(R * .98, 36 * i) for i in range(10)]
    for i, p in enumerate(P):
        q = P[(i + 1) % 10]; k.cyl((p[0], p[1], .1), (p[0], p[1], z), .36, 'white'); k.box((p[0], p[1], .3), (1.1, 1.1, .5), 'concrete', CONCRETE); k.tube([p + V(0, 0, 1), q + V(0, 0, z - 1.6)], .06, 'galv', GALV); k.tube([q + V(0, 0, 1), p + V(0, 0, z - 1.6)], .06, 'galv', GALV)
    k.deck(-1.7, -1.7, 1.7, 1.7, z + R + .15); top = z + R + .15; m = [60, 26, 10][k.lod]; f = lambda t, r: V(0, 0, 0) + polar(r, -140 + 190 * t, .15 + (z + 1.2) * t); 
    for i in range(1, m + 1): k.box(f(i / m, R + .95), (.9, .55 * 60 / m, .05), 'galv', DECK, bevel=0, yaw=-140 + 190 * i / m)
    g = [30, 14, 6][k.lod]; k.rail([f(i / g, R + 1.4) for i in range(g + 1)], kick=False); k.tube([f(i / g, R + 1.4) - V(0, 0, .05) for i in range(g + 1)], .06, 'rail', seg=4)
    reliefs(k, 0, 0, top, 1., (20, 160)); k.pipe([(0, 0, z - R + .1), (0, 0, 1.2), (9.5, 0, 1.2)], .3, 'steel', GALV, bend=.6, flanges=(.3,)); k.valve((5, 0, 1.2), (1, 0, 0), .3); monitor(k, -10, -10, 45); monitor(k, 10, 10, 225); k.lamp(10.2, -10.2, 0, 9, arm=(-1, 0))

@asset(24, 16)
def bullets(k):
    slab(k, 23, 15)
    for y in (-3.6, 0, 3.6): k.drum((0, y, 2.9), 17, 1.35, 'white', PAINT); reliefs(k, 3, y, 4.2, .01, (0,)); k.nozzle((-3, y, 4.1), (0, 0, 1), .16, .4)
    k.deck(-7.5, -5.6, 7.5, -5.1, 3.4, rails='s'); k.pipe([(-8.8, -5, 1), (-8.8, 5, 1)], .2, 'rail', caps=True); k.box((0, 0, 4.55), (14, .7, .06), 'galv', DECK, bevel=0); k.lamp(-10.5, 6.5, 0, 7, arm=(1, 0)); monitor(k, 10.3, -6, 160)

@asset(40, 16)
def cooling(k):
    """Four-cell cooling tower over its basin."""
    k.box((0, 0, .5), (37, 11.6, 1.), 'concrete', CONCRETE, grid=2.5, bevel=0); k.box((0, 0, 1.02), (36.2, 10.8, .06), '#2f4a4c', GLASS, bevel=0)
    for i in range(4):
        x = -13.5 + 9 * i; k.box((x, 0, 7), (8.9, 9, 4.8), '#a8b0a4', grid=1.5); 
        for sx in (-4.3, 4.3):
            for y in (-5, 0, 5): k.beam((x + sx, y, .9), (x + sx, y, 9.4), .24, 'frame')
        for j in range([12, 6, 3][k.lod]):  # louvres
            n = [12, 6, 3][k.lod]; z = 1.7 + 3. * j / n
            for s in (-1, 1): k.box((x, s * 5, z), (8.4, .75, .06), '#8f9a8c', bevel=0, axes=np.array([[1, 0, 0], [0, .77, s * .64], [0, -s * .64, .77]]))
        k.lathe([(3.5, 0), (3.1, .8), (3.05, 1.6), (3.35, 3.2), (3.25, 3.2), (2.95, 1.6), (3.0, .8), (3.4, 0)], (x, 0, 9.45), (0, 0, 1), 'casing', seg=[40, 22, 12][k.lod]); k.disc((x, 0, 10.6), (0, 0, 1), 2.95, 'black')
        for b in range(6 if k.lod < 2 else 3): p = polar(1.5, b * 360 / (6 if k.lod < 2 else 3)); k.box((x + p[0], p[1], 11.1), (2.8, .5, .06), 'steel', yaw=b * 360 / (6 if k.lod < 2 else 3), bevel=0)
        k.cyl((x, 0, 10.4), (x, 0, 11.4), .3, 'grey'); k.stacks.append(V(x, 0, 12.8)); k.pipe([(x + 2, 6.6, .3), (x + 2, 6.6, 8.6), (x + 2, 4.4, 8.6)], .4, 'green', bend=.8)
    k.box((0, 0, 9.42), (36.6, 10, .1), 'galv', DECK, bevel=0, grid=2.); k.rail([(-18.3, -5, 9.45), (18.3, -5, 9.45), (18.3, 5, 9.45), (-18.3, 5, 9.45)], closed=True); k.pipe([(-18.4, 6.6, .75), (18.4, 6.6, .75)], .55, 'green', caps=True); k.stairs((19.2, 5.2, 0), (19.2, -4.2, 9.45)); k.box((18.9, -4.5, 9.42), (1.2, 1, .08), 'galv', DECK, bevel=0)
    for x in (-6, 0, 6): k.cyl((x, -6.8, .3), (x, -6.8, 1.6), .45, 'blue'); k.cyl((x, -6.8, 1.6), (x, -6.8, 2.7), .34, 'blue'); k.pipe([(x + .4, -6.8, 1.1), (x + 2, -6.8, 1.1)], .22, 'green', caps=True)
    k.lamps += [V(-9, -5.6, 8.6), V(9, -5.6, 8.6)]

@asset(16, 16)
def substation(k):
    k.box((0, 0, .06), (15, 15, .16), '#8b8880', ROCK, grid=1.5, bevel=0)
    for x in (-3.4, 3.4):
        k.box((x, 1.6, .3), (4.4, 3.6, .5), 'concrete', CONCRETE); k.box((x, 1.6, 1.8), (2.7, 1.9, 2.5), 'grey', bevel=.06)
        for s in (-1, 1): [k.box((x + q, 1.6 + s * 1.35, 1.8), (.1, .75, 2.1), 'grey', bevel=0) for q in np.linspace(-1.15, 1.15, [12, 6, 3][k.lod])]
        k.cyl((x - 1.3, 1.6, 3.65), (x + 1.3, 1.6, 3.65), .38, 'grey')
        for q in (-.8, 0, .8): p = V(x + q, .95, 3.05); k.lathe([(.12, 0)] + [(r, .1 + i * .11) for i in range([8, 4, 2][k.lod]) for r in (.2, .11)] + [(.05, 1.1)], p, (0, 0, 1), 'rust', CLEAN); k.tube([p + V(0, 0, 1.1), p + V(0, 3.5, 3.9)], .025, 'dark', seg=3)
    for x in (-6.4, 0, 6.4): k.beam((x, 5.2, 0), (x, 5.2, 8.4), .3, 'galv', 'H', cls=GALV)
    k.beam((-6.6, 5.2, 7.2), (6.6, 5.2, 7.2), .3, 'galv', cls=GALV); [k.lathe([(.05, 0)] + [(r, -.1 - i * .1) for i in range([7, 4, 2][k.lod]) for r in (.16, .08)], (x, 5.2, 7.), (0, 0, 1), '#7a5a48', CLEAN) for x in np.linspace(-5.4, 5.4, 7)]
    k.box((0, -4.6, 1.6), (10, 3., 2.9), 'casing', grid=1.5); k.box((0, -4.6, 3.12), (10.5, 3.5, .16), 'white'); [k.box((x, -6.12, 1.4), (1.1, .06, 2.2), 'green') for x in (-3.4, -1.1, 1.1, 3.4)]; k.box((4.6, -6.14, 2.2), (.5, .04, .5), 'rail', bevel=0)
    for a, b in (((-7.4, -7.4), (7.4, -7.4)), ((7.4, -7.4), (7.4, 7.4)), ((7.4, 7.4), (-7.4, 7.4)), ((-7.4, 7.4), (-7.4, -2.2))): mesh_fence(k, a, b)
    k.lamp(-6.8, -6.8, 0, 7, arm=(1, 0))

def mesh_fence(k, a, b, h=2.4, wire=False):
    a, b = V(*a, 0), V(*b, 0); L = np.linalg.norm(b - a); n = max(1, round(L / 2.7)); u = unit(b - a)
    for i in range(n + 1): p = a + (b - a) * i / n; k.cyl(p, p + V(0, 0, h), .035, 'galv', GALV, seg=6); (wire and k.tube([p + V(0, 0, h), p + V(-u[1], u[0], 0) * .3 + V(0, 0, h + .35)], .025, 'galv', GALV, seg=4))
    for z in (.08, h): k.tube([a + V(0, 0, z), b + V(0, 0, z)], .028, 'galv', GALV, seg=5)
    if wire: [k.tube([a + V(-u[1], u[0], 0) * q + V(0, 0, h + q * 1.15), b + V(-u[1], u[0], 0) * q + V(0, 0, h + q * 1.15)], .012, 'dark', seg=3) for q in (.1, .2, .3)]
    n2 = [int(L / .3), int(L / .9), 0][k.lod]  # diagonal mesh, drawn as thin strips
    N = V(-u[1], u[0], 0)
    for s in (-1, 1):
        for i in range(n2):
            x0 = i * L / max(1, n2); p = a + u * x0 + V(0, 0, 0 if s > 0 else h); q = a + u * min(L, x0 + h * .7) + V(0, 0, h if s > 0 else 0)
            if x0 + h * .7 > L: q = p + (q - p) * 1.; q[2] = (L - x0) / .7 if s > 0 else h - (L - x0) / .7
            w = u * [.012, .02, .03][k.lod]; k.add([p - w, p + w, q + w, q - w], [N] * 4, [(0, 0), (.03, 0), (.03, 3), (0, 3)], [(0, 1, 2), (0, 2, 3)], 'galv', GALV)

@asset(24, 16)
def control(k):
    """Blast-resistant control room. The door is open: the game puts live screens on the back wall."""
    w, d, h, t = 19., 11., 4.2, .5; slab(k, 22.5, 14.5); z = .12; k.box((0, 0, .1), (w, d, .1), '#5d6468', CLEAN, bevel=0, grid=2.)
    k.box((0, d / 2, z + h / 2), (w, t, h), 'casing', CONCRETE, grid=2.); k.box((0, d / 2 - .27, z + h / 2), (w - .5, .05, h), '#aeb6b8', CLEAN, bevel=0, grid=2.); [k.box((s * (w / 2 - .27), 0, z + h / 2), (.05, d - .6, h), '#aeb6b8', CLEAN, bevel=0, grid=2.) for s in (-1, 1)]; [k.box((s * w / 2, 0, z + h / 2), (t, d + t, h), 'casing', CONCRETE, grid=2.) for s in (-1, 1)]
    dx, dw, dh = 5.6, 2.0, 2.6; a, b = -w / 2, dx - dw / 2; k.box(((a + b) / 2, -d / 2, z + h / 2), (b - a, t, h), 'casing', CONCRETE, grid=2.); a, b = dx + dw / 2, w / 2; k.box(((a + b) / 2, -d / 2, z + h / 2), (b - a, t, h), 'casing', CONCRETE, grid=2.); k.box((dx, -d / 2, z + (h + dh) / 2), (dw, t, h - dh), 'casing', CONCRETE)
    k.box((0, 0, z + h + .25), (w + 1.2, d + 1.4, .5), 'concrete', CONCRETE, grid=2.); k.box((0, 0, z + h - .06), (w - .5, d - .5, .1), '#d8dadb', CLEAN, bevel=0, grid=2.); k.box((dx, -d / 2 - 1.1, z + dh + .35), (4, 2.2, .2), 'blue'); [k.beam((dx + s * 1.8, -d / 2 - 2., 0), (dx + s * 1.8, -d / 2 - 2., z + dh + .3), .16, 'frame') for s in (-1, 1)]
    k.box((dx - 1.95, -d / 2 - .33, z + dh / 2), (1.7, .1, dh - .1), 'blue', CLEAN)  # sliding door, open
    for x in (-7, -4, -1): window(k, (x, -d / 2 - .23, 2.5), 1.9, .9)
    k.box((0, d / 2 - .34, 2.35), (13.2, .16, 3.1), '#15191c', CLEAN)
    for i, x in enumerate((-5.2, 0, 5.2)):  # operator desks, facing the wall
        k.box((x, .9, .82), (3.6, 1., .06), '#c7b391', CLEAN); k.box((x, 1.25, .47), (3.4, .08, .65), 'dark', CLEAN); [k.box((x + s * 1.6, .9, .45), (.08, .9, .7), 'dark', CLEAN) for s in (-1, 1)]
        for j in (-1.1, 0, 1.1): k.box((x + j, 1.15, 1.3), (1., .05, .58), '#111315', CLEAN, yaw=-j * 12); k.box((x + j, 1.12, 1.3), (.92, .03, .5), '#2b7f9a', SCREEN, bevel=0, yaw=-j * 12); k.box((x + j, 1.2, .95), (.1, .1, .25), 'dark', CLEAN)
        k.box((x + .1, -.35, .5), (.6, .6, .1), '#2e3338', RUBBER); k.box((x + .1, -.65, .95), (.55, .08, .75), '#2e3338', RUBBER); k.cyl((x + .1, -.35, .1), (x + .1, -.35, .5), .05, 'galv', GALV); k.box((x - .5, .75, .86), (.45, .16, .03), '#22262a', CLEAN)
    for x in (-8.6, -7.7): k.box((x, -3.6, 1.15), (.8, 1.4, 2.), 'grey', CLEAN); k.box((x + .41, -3.6, 1.3), (.02, .9, 1.2), '#3d8f5b', SCREEN, bevel=0)
    for x in (-5, 0, 5): k.box((x, -.5, z + h - .13), (2.4, .5, .06), '#fff3d8', LAMP, bevel=0); k.lamps.append(V(x, -.5, z + h - .5))
    for x in (-6, -2.5): q = V(x, 1.5, z + h + 1.1); k.box(q, (2.2, 1.8, 1.2), 'galv', GALV); k.cyl(q + V(0, 0, .6), q + V(0, 0, .7), .6, 'dark')
    k.cyl((8, 4, z + h + .4), (8, 4, z + h + 7), .06, 'red'); k.lathe([(0, 0), (.6, .16), (.9, .45)], (6.4, 3.4, z + h + 1.2), unit(V(.5, -.7, .5)), 'white', CLEAN); [k.cyl((x, -7, 0), (x, -7, 1), .11, 'rail') for x in (1.5, 3, 8.2, 9.7)]; k.lamps.append(V(dx, -d / 2 - 1.5, z + dh))

@asset(24, 16)
def office(k):
    """Two-storey office and laboratory."""
    slab(k, 23, 15); w, d, h = 20, 11, 7.4; k.box((0, .6, h / 2 + .1), (w, d, h), '#cfc8b8', grid=1.8); k.box((0, .6, h + .2), (w + .5, d + .5, .5), 'frame', grid=3.); k.box((0, .6 - d / 2 - .04, 3.75), (w + .1, .1, .5), 'blue')
    for z in (2., 5.5):
        for x in np.arange(-8.4, 8.6, 2.4):
            if z > 3 or abs(x - 1.2) > 1.5: window(k, (x, .6 - d / 2 - .03, z), 1.7, 1.5)
            window(k, (x, .6 + d / 2 + .03, z), 1.7, 1.5, (0, 1))
        for y in (-2.6, .6, 3.8): [window(k, (s * (w / 2 + .03), y, z), 1.7, 1.5, (s, 0)) for s in (-1, 1)]
    k.box((1.2, .6 - d / 2 - .05, 1.4), (2.2, .1, 2.5), '#27333b', GLASS); k.box((1.2, .6 - d / 2 - 1.1, 3.), (4., 2.2, .18), 'blue'); [k.cyl((1.2 + s * 1.7, .6 - d / 2 - 2., 0), (1.2 + s * 1.7, .6 - d / 2 - 2., 3), .07, 'galv', GALV) for s in (-1, 1)]
    for x in (-6, -2, 5): k.box((x, 2, h + .95), (2.2, 1.7, 1.), 'galv', GALV); k.cyl((x, 2, h + 1.45), (x, 2, h + 1.6), .6, 'dark')
    for x in (7.4, 8.2, 9): k.cyl((x, 3.6, h + .4), (x, 3.6, h + 2.4), .16, 'galv', GALV)
    k.cyl((-10.6, -6.6, 0), (-10.6, -6.6, 10), .07, 'galv', GALV); k.box((-9.7, -6.6, 9.3), (1.7, .03, 1.), 'red', CLEAN, bevel=0); k.lamps += [V(1.2, -6, 2.8), V(-9, -5.8, 6.8), V(9, -5.8, 6.8)]

@asset(32, 24)
def warehouse(k):
    slab(k, 31, 23); shed(k, 27, 16, 7, '#b9bfc0', 'blue', 2.2, ((-7, 5, 5), (3, 5, 5)), y=2.5)
    for x in (-11, -3.6, 8, 11.6):  # shelves with crates and drums
        for z in (.2, 2.1, 4.): k.box((x, 8.8, z), (3.2, 1.2, .08), 'orange'); [k.box((x + q, 8.8, z + .5), (.85, .9, .8), ('#a58455', '#8f7146', 'blue')[int(abs(q * 3 + z * 2 + x)) % 3], CLEAN) for q in (-1, 0, 1)]
        for s in (-1.6, 1.6): k.box((x + s, 8.8, 2.5), (.09, 1.2, 5), 'blue')
    k.box((9.8, -5.6, 1.2), (1, .1, 2.2), 'green'); k.box((-7, -8.2, .5), (5, 4., .9), 'concrete', CONCRETE); [k.box((x, -8.6, .45), (1.2, 1, .1), '#a58455', CLEAN) for x in (3, 4.6)]
    for i in range(9): k.cyl((8 + (i % 3) * .7, -8.8 + (i // 3) * .7, .15), (8 + (i % 3) * .7, -8.8 + (i // 3) * .7, 1.05), .29, ('blue', 'green', 'red')[i % 3], CLEAN, seg=[16, 9, 6][k.lod])
    for x in (-7, 3): k.box((x, -5.9, 5.7), (.6, .4, .15), 'lamp', LAMP); k.lamps.append(V(x, -6.4, 5.4)); k.lamps.append(V(x, 2, 6))

@asset(24, 16)
def workshop(k):
    slab(k, 23, 15); shed(k, 20, 10, 5.4, 'casing', 'red', 1.5, ((-5.5, 4.5, 4.2), (.6, 4.5, 4.2)), y=1.8); k.box((7, -3.3, 1.2), (1, .1, 2.2), 'green'); k.beam((-9, 1.8, 5.2), (9, 1.8, 5.2), .3, 'rail'); k.box((-2, 1.8, 4.8), (.8, .6, .5), 'rail')
    for x in (-8, -3, 2, 7): k.box((x, 6, .95), (3, .8, .08), '#8a6b43', CLEAN); [k.box((x + s * 1.4, 6, .55), (.08, .7, .8), 'dark') for s in (-1, 1)]; k.box((x - .5, 6, 1.2), (.5, .4, .4), 'blue')
    k.exchanger((-5.5, 1.2, 1.5), 5, .55, 90, 'green'); k.pump(1, 1.2, 90, .9, 'blue', lift=1.2); k.lamps += [V(-5.5, -4.2, 4.6), V(.6, -4.2, 4.6), V(-2, 2, 4.4)]
    for i in range(5): k.cyl((8.6 + .3 * (i % 3), -6 + .4 * (i // 3), .15), (8.6 + .3 * (i % 3), -6 + .4 * (i // 3), 1.6), .12, ('green', 'red', 'rail')[i % 3], CLEAN, seg=8)

@asset(24, 16)
def firehouse(k):
    slab(k, 23, 15); shed(k, 19, 10, 5.6, '#b8b2a6', 'red', 1.4, ((-5.4, 4.6, 4.6), (.4, 4.6, 4.6)), y=2.); window(k, (6.4, -3.1, 2), 2.4, 1.2); k.box((8.6, -3.1, 1.2), (1, .1, 2.2), 'red')
    for i in range(4): k.cyl((9 - i * .1, 7, 0), (9 - i * .1, 7, 8), .05, 'galv', GALV)
    k.box((-10.4, 3, 4.5), (1.8, 1.8, 9), '#b8b2a6', grid=2.); k.box((-10.4, 3, 9.1), (2.2, 2.2, .3), 'red'); k.lamps += [V(-5.4, -3.6, 5), V(.4, -3.6, 5)]

@asset(16, 16)
def firewater(k):
    slab(k, 15, 15); closed_tank(k, 4.2, 7.5, '#a53a2a', -2.2, 2.4)
    for x in (-3, 1.5): k.box((x, -5, .45), (3.4, 1.4, .6), 'concrete', CONCRETE); k.box((x - .7, -5, 1.25), (1.7, 1., 1.), 'red', CLEAN); k.cyl((x + .5, -5, 1.2), (x + 1.4, -5, 1.2), .42, 'red'); k.pipe([(x + 1.1, -5, 1.5), (x + 1.1, -5, 2.4), (x + 1.1, -6.6, 2.4), (x + 1.1, -6.6, .5)], .18, 'red', bend=.4); k.cyl((x - 1.2, -5, 1.7), (x - 1.2, -5, 3.1), .08, 'dark', HOT)
    k.pipe([(-6, -6.6, .5), (6.6, -6.6, .5), (6.6, 6, .5)], .24, 'red', bend=.5, caps=True); monitor(k, 6.4, 6.4, 220); k.lamp(-6.6, -3, 0, 7, arm=(1, 0))

@asset(16, 16)
def clarifier(k):
    """Round waste-water settler with its turning bridge."""
    R = 6.8; seg = [64, 34, 18][k.lod]; k.lathe([(R + .35, 0), (R + .35, 1.9), (R, 1.9), (R, .6)], (0, 0, 0), (0, 0, 1), 'concrete', CONCRETE, seg=seg); k.disc((0, 0, 1.35), (0, 0, 1), R, '#31443a', GLASS, seg); k.lathe([(R - .5, 1.2), (R - .5, 1.62), (R - .42, 1.62), (R - .42, 1.2)], (0, 0, 0), (0, 0, 1), 'galv', GALV, seg=seg)
    k.deck(-.6, -.6, R + .4, .6, 2.25, rails='ns'); k.cyl((0, 0, .5), (0, 0, 2.2), .8, 'concrete', CONCRETE); k.box((0, 0, 2.7), (.9, .9, .7), 'blue'); k.stairs((R + 2.8 - 2.2, -2.6, 0), (R - .1, -.6, 2.25)); k.lamp(-6.6, -6.6, 0, 6, arm=(1, 0)); k.box((-6.4, 6.4, .8), (1.6, 1.2, 1.4), 'green')

@asset(16, 16)
def laydown(k):
    """Pipe, plate, and crates waiting to be used."""
    k.box((0, 0, .03), (15, 15, .08), '#8b8880', ROCK, grid=1.5, bevel=0)
    for z, n in ((.35, 7), (.83, 6), (1.31, 5)):
        for i in range(n): k.cyl((-6.8, 2.4 + (i - (n - 1) / 2) * .56, z), (-.4, 2.4 + (i - (n - 1) / 2) * .56, z), .27, ('steel', 'rust', 'alu')[(i + n) % 3], GALV if i % 2 else HOT, seg=[18, 9, 6][k.lod], caps=False)
    for x in (-5.8, -1.4): k.box((x, 2.4, .05), (.2, 5, .12), '#8a6b43', CLEAN); [k.beam((x, 2.4 + s * 2.4, 0), (x, 2.4 + s * 2.4, 2.), .14, 'frame') for s in (-1, 1)]
    k.box((3.7, 4.6, 1.38), (6.05, 2.44, 2.6), 'blue', grid=.6); k.box((3.7, 4.6, 2.7), (6.1, 2.5, .08), 'blue'); k.box((3.7, 1.6, 1.38), (6.05, 2.44, 2.6), 'orange', grid=.6)
    if k.lod == 0: [k.box((3.7 - 2.9 + i * .29, y - 1.25, 1.38), (.12, .06, 2.4), c, bevel=0) for i in range(21) for y, c in ((4.6, 'blue'), (1.6, 'orange'))]
    for i, x in enumerate((-5.6, -3.6, -1.6)): k.torus((x, -4, .95), (0, 1, 0), .8, .12, '#8a6b43', CLEAN); k.torus((x, -3.1, .95), (0, 1, 0), .8, .12, '#8a6b43', CLEAN); k.cyl((x, -4, .95), (x, -3.1, .95), .6, ('black', 'red', 'black')[i], RUBBER)
    for x, y in ((2, -3), (3.6, -3.2), (5.6, -2.8), (2.6, -5.4), (4.8, -5.6)): k.box((x, y, .65), (1.3, 1.1, 1.1), '#a58455', CLEAN); k.box((x, y, .08), (1.4, 1.2, .1), '#8a6b43', CLEAN)

@asset(16, 8)
def trailers(k):
    for y, c in ((0, '#d6d2c6'),):
        k.box((0, y + .6, 1.95), (12.4, 3.2, 2.7), c, grid=1.5); k.box((0, y + .6, 3.36), (12.7, 3.5, .14), 'galv', GALV); k.box((0, y + .6, .4), (12.2, 3, .4), 'dark')
        for x in (-4.4, -1.6, 3.6): window(k, (x, y - 1.02, 2.2), 1.3, .9)
        k.box((1.2, y - 1.03, 1.65), (.95, .08, 2.05), 'frame'); k.deck(.4, y - 2.3, 2., y - 1.05, .62, rails='we', beams=False); k.stairs((1.2, y - 3.5, 0), (1.2, y - 2.3, .62)); k.box((5.6, y - 1.25, 2.1), (.9, .5, .7), 'galv', GALV); k.lamps.append(V(1.2, y - 1.5, 3))

@asset(8, 8)
def skid(k):
    """Metering and pump skid."""
    slab(k, 7, 7); controls(k, ((-.6, 1.6), (-.6, -.2)), 4.6); k.pump(-1.6, -2.2, 90, .7, 'blue', lift=1.1); k.pump(1., -2.2, 90, .7, 'green', lift=1.1); k.box((2.9, 1., 1.1), (.7, 1.8, 1.9), 'grey'); k.box((2.53, 1., 1.4), (.04, .8, .6), '#2b7f9a', SCREEN, bevel=0); k.pipe([(-3.2, 2.9, .5), (3.2, 2.9, .5)], .2, 'steel', GALV, caps=True)

@asset(8, 8)
def chemicals(k):
    slab(k, 7, 7); bund(k, 6.6, 6.6, .5)
    for x, y, c in ((-1.7, 1.4, 'white'), (1.4, 1.4, '#c9d3d6')): k.cyl((x, y, .15), (x, y, 2.9), 1.15, c); k.lathe(k.head(1.15, .25), (x, y, 2.9), (0, 0, 1), c)
    for x in (-2.1, -.7, .7): k.box((x, -1.7, .75), (1., 1., 1.), '#e6e8e4', CLEAN); k.box((x, -1.7, .2), (1.15, 1.15, .14), '#8a6b43', CLEAN); k.rail([(x - .55, -2.25, .25), (x + .55, -2.25, .25), (x + .55, -1.15, .25), (x - .55, -1.15, .25)], closed=True, h=1.05, r=.02, color='galv', kick=False)
    k.pump(2.3, -1.8, 90, .5, 'orange', lift=.9)

@asset(8, 8)
def analyzer(k):
    """Instrument shelter with gas bottles."""
    slab(k, 7, 7); k.box((0, .8, 1.6), (4.6, 2.8, 2.9), 'white', grid=1.5); k.box((0, .8, 3.12), (5, 3.2, .16), 'grey'); k.box((1.2, -.64, 1.3), (.95, .08, 2.1), 'blue'); window(k, (-.8, -.64, 1.9), .8, .6)
    for i in range(6): k.cyl((-1.9 + i * .3, -1., .15), (-1.9 + i * .3, -1., 1.6), .115, ('green', 'grey', 'red')[i % 3], CLEAN, seg=[10, 7, 5][k.lod])
    k.tube([(-2, 2.3, 2.4), (-2, 3, 2.4), (-2, 3, 5.2)], .1, 'steel', GALV); k.lamps.append(V(1.2, -1.1, 2.7)); k.box((2.7, .8, 2), (.7, 1.2, .9), 'galv', GALV)
