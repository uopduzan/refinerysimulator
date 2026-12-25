"""Things you find beside the road, and everything with wheels."""
from .base import *
from .yard import mesh_fence
from units.common import monitor as red_monitor
from units.dock import truck

@asset(1, 1)
def streetlight(k): k.lamp(0, 0, 0, 9, arm=(0, -1))

@asset(3, 3)
def mast(k):
    """Floodlight mast."""
    k.box((0, 0, .3), (2, 2, .6), 'concrete', CONCRETE); k.cyl((0, 0, .5), (0, 0, 26), .32, 'galv', GALV, r2=.14); k.torus((0, 0, 25.4), (0, 0, 1), 1., .06, 'galv', GALV)
    for i in range(6): p = polar(1.1, 60 * i, 25.4); k.box(p, (.5, .7, .5), 'grey', yaw=60 * i); k.box(p + polar(.24, 60 * i, -.12), (.06, .6, .36), 'lamp', LAMP, bevel=0, yaw=60 * i)
    k.lamps += [polar(1.6, a, 25) for a in (0, 120, 240)]; k.ladder((0, -.4, .6), 23, (0, -1, 0), cage=False)

@asset(1.5, 1.5)
def monitor(k):
    """Firewater monitor. The game turns it into a working one: the nozzle points south."""
    k.box((0, 0, .1), (1.3, 1.3, .2), 'concrete', CONCRETE); red_monitor(k, 0, 0, -90); k.torus((0, .28, 1.25), (0, 1, 0), .18, .025, 'black', seg=12)

@asset(1, 1)
def hydrant(k):
    k.cyl((0, 0, 0), (0, 0, .75), .15, 'red', CLEAN); k.lathe([(.2, 0), (.2, .06), (.16, .08), (.12, .2), (0, .26)], (0, 0, .75), (0, 0, 1), 'red', CLEAN); k.cyl((-.32, 0, .5), (.32, 0, .5), .09, 'red', CLEAN); k.cyl((0, -.32, .5), (0, 0, .5), .12, 'red', CLEAN); [k.cyl((x, -.9, 0), (x, -.9, .9), .07, 'rail') for x in (-.6, .6)]

@asset(1.5, 1)
def hosebox(k): k.box((0, 0, .75), (1.1, .5, 1.1), 'red', CLEAN); k.box((0, 0, 1.33), (1.2, .6, .06), 'red', CLEAN); [k.box((x, 0, .1), (.08, .4, .2), 'dark') for x in (-.45, .45)]; k.box((0, -.26, .85), (.5, .02, .3), 'white', CLEAN, bevel=0)

@asset(1.5, 1.5)
def shower(k):
    """Safety shower and eyewash."""
    k.cyl((0, 0, 0), (0, 0, 2.4), .05, 'green'); k.tube([(0, 0, 2.35), (0, -.6, 2.35), (0, -.6, 2.2)], .035, 'green'); k.lathe([(.04, .1), (.16, 0)], (0, -.6, 2.1), (0, 0, 1), 'rail'); k.lathe([(.05, -.15), (.2, 0)], (0, -.3, 1.05), (0, 0, 1), 'rail'); k.box((0, 0, 2.75), (.6, .06, .6), 'green', CLEAN, bevel=0); k.box((0, -.04, 2.75), (.36, .02, .1), 'white', CLEAN, bevel=0); k.box((0, -.04, 2.75), (.1, .02, .36), 'white', CLEAN, bevel=0); k.box((0, -.3, .03), (1.2, 1.2, .06), 'concrete', CONCRETE)

@asset(2, 1)
def warning(k): 
    [k.cyl((x, 0, 0), (x, 0, 2.2), .04, 'galv', GALV) for x in (-.6, .6)]; k.box((0, -.04, 1.65), (1.5, .04, 1.1), 'white', CLEAN); k.box((0, -.07, 2.05), (1.4, .02, .24), 'red', CLEAN, bevel=0); s = .7071; k.box((-.38, -.07, 1.5), (.42, .02, .42), 'rail', CLEAN, bevel=0, axes=np.array([[s, 0, s], [0, 1, 0], [-s, 0, s]])); [k.box((.3, -.07, 1.66 - i * .14), (.62, .02, .05), 'black', CLEAN, bevel=0) for i in range(4)]

@asset(1, 1)
def speedlimit(k): k.cyl((0, 0, 0), (0, 0, 2.3), .035, 'galv', GALV); k.lathe([(0, .03), (.36, .03), (.36, 0)], (0, -.03, 2.1), (0, -1, 0), 'red', CLEAN); k.disc((0, -.065, 2.1), (0, -1, 0), .27, 'white', CLEAN); [k.box((x, -.075, 2.1), (.1, .01, .24), 'black', CLEAN, bevel=0) for x in (-.09, .09)]

@asset(.6, .6)
def cone(k): k.box((0, 0, .02), (.42, .42, .05), 'orange', CLEAN); k.lathe([(.15, .04), (.03, .7), (0, .7)], (0, 0, 0), (0, 0, 1), 'orange', CLEAN); k.lathe([(.108, .32), (.078, .48)], (0, 0, 0), (0, 0, 1), 'white', CLEAN)

@asset(3.2, .7)
def barrier(k): hull(k, [[(x, -.3, 0), (x, .3, 0), (x, .28, .12), (x, .1, .4), (x, .08, .82), (x, -.08, .82), (x, -.1, .4), (x, -.28, .12)] for x in (-1.5, 1.5)], 'concrete', CONCRETE)

@asset(1, 1)
def bollard(k): k.cyl((0, 0, 0), (0, 0, 1.05), .11, 'rail'); k.lathe([(.115, .7), (.115, .85)], (0, 0, 0), (0, 0, 1), 'black')

@asset(3, 2)
def dumpster(k): hull(k, [[(x, -.6, .2), (x, .6, .2), (x, .85, 1.4), (x, -.85, 1.4)] for x in (-1.2, 1.2)], 'green', PAINT); k.box((0, 0, 1.44), (2.5, 1.8, .06), 'dark', RUBBER); [wheel(k, x, y, .1, .08) for x in (-1, 1) for y in (-.5, .5)]

@asset(1.4, 1.4)
def toilet(k): k.box((0, 0, 1.12), (1.1, 1.1, 2.1), 'blue', CLEAN); k.box((0, 0, 2.25), (1.2, 1.2, .16), 'white', CLEAN); k.box((0, -.56, 1.05), (.75, .04, 1.8), '#5c8fb5', CLEAN)

@asset(3, 2)
def drums(k):
    for i in range(8): x, y = -1 + (i % 4) * .64, -.32 + (i // 4) * .64; k.cyl((x, y, .14), (x, y, 1.04), .29, ('blue', 'blue', 'rust', 'green')[i % 4], CLEAN, seg=[16, 9, 6][k.lod], step=.3); (k.lod < 2 and [k.torus((x, y, .14 + z), (0, 0, 1), .29, .015, 'dark', seg=14, side=3) for z in (.3, .6)])
    k.box((0, 0, .07), (2.8, 1.4, .13), '#8a6b43', CLEAN)

@asset(3, 1.2)
def bottles(k):
    k.box((0, .3, .9), (2.4, .05, 1.8), 'galv', GALV); k.box((0, 0, 2.15), (2.7, 1.1, .06), 'galv', GALV); [k.cyl((x, 0, .05), (x, 0, 1.45), .115, c, CLEAN, seg=[12, 7, 5][k.lod]) for x, c in zip(np.linspace(-1, 1, 8), ('green', 'green', 'red', 'red', 'black', 'black', 'rail', 'rail'))]; [k.box((s * 1.2, 0, 1.05), (.06, .9, 2.1), 'frame') for s in (-1, 1)]

@asset(6, 4)
def scaffold(k):
    for x in (-2.4, 0, 2.4):
        for y in (-.8, .8): k.cyl((x, y, 0), (x, y, 6.6), .025, 'galv', GALV, seg=5); k.box((x, y, .03), (.3, .3, .05), '#8a6b43', CLEAN)
        for z in (.4, 2., 4., 5.1): k.cyl((x, -.8, z), (x, .8, z), .025, 'galv', GALV, seg=5)
    for z in (2., 4., 5.1, 6.):
        for y in (-.8, .8): k.cyl((-2.5, y, z), (2.5, y, z), .025, 'galv', GALV, seg=5)
    for z in (2.05, 4.05): [k.box((0, y, z), (5, .3, .05), '#a58455', CLEAN) for y in (-.6, -.2, .2, .6)]
    for s in (-1, 1): k.cyl((-2.4 * s, -.8, .3), (0, -.8, 4), .025, 'rail', seg=5)

@asset(8, 1)
def fence(k): mesh_fence(k, (-4, 0), (4, 0), 2.6, wire=True)

@asset(16, 10)
def gatehouse(k):
    """Security post. The road runs past its south side; the game adds the moving arm."""
    k.box((0, 1.2, .12), (4.4, 3.6, .24), 'concrete', CONCRETE); k.box((0, 1.2, .7), (3.6, 2.8, 1.), 'white'); k.box((0, 1.2, 1.75), (3.5, 2.7, 1.2), '#27333b', GLASS); [k.box((sx * 1.75, 1.2 + sy * 1.35, 1.75), (.12, .12, 1.2), 'white') for sx in (-1, 1) for sy in (-1, 1)]; k.box((0, .8, 2.5), (5, 4.6, .3), 'blue'); k.box((-1.86, 1.2, 1.2), (.06, .9, 2.), 'frame'); [k.cyl((x, -.9, 0), (x, -.9, 1), .11, 'rail') for x in (-2.6, 2.6)]; k.lamps.append(V(0, -1.4, 2.3)); k.box((3.2, -1.1, .55), (.45, .45, 1.1), 'rail')

# ---- vehicles, facing east ------------------------------------------------
def glass(k, r): hull(k, r, '#1d262c', GLASS)

@asset(5.6, 2.2)
def pickup(k):
    c = '#e8e6de'; hull(k, [section(-2.7, .92, .48, .98), section(-.7, .95, .42, 1.02), section(1.1, .95, .42, 1.06), section(2.3, .92, .45, .98), section(2.68, .8, .55, .88)], c); glass(k, [section(-.62, .82, 1.0, 1.02, .01), section(-.5, .78, 1., 1.7, .1), section(.75, .76, 1., 1.72, .1), section(1.45, .84, 1., 1.05, .01)]); k.box((.12, 0, 1.75), (1.2, 1.44, .07), c, CLEAN, bevel=.03); [k.box((-.02, s * .8, 1.36), (.09, .05, .7), c, CLEAN, bevel=0) for s in (-1, 1)]
    k.box((-1.72, 0, 1.0), (1.86, 1.6, .06), 'black', RUBBER, bevel=0); [k.box((-1.72, s * .87, 1.12), (1.96, .12, .32), c, CLEAN) for s in (-1, 1)]; k.box((-2.66, 0, 1.1), (.1, 1.8, .34), c, CLEAN); k.box((-1.72, .42, 1.12), (.8, .5, .22), 'orange', CLEAN); k.box((-1.4, -.4, 1.14), (.5, .5, .25), 'grey')
    for x in (-1.75, 1.72): [wheel(k, x, s * .86, .39, .27, s) for s in (-1, 1)]
    k.box((2.72, 0, .55), (.14, 1.7, .22), 'dark', RUBBER); k.box((-2.78, 0, .52), (.12, 1.7, .2), 'galv', GALV); [k.box((2.66, s * .66, .8), (.06, .32, .16), 'lamp', LAMP, bevel=0) for s in (-1, 1)]; [k.box((-2.73, s * .82, .95), (.04, .12, .24), 'red', CLEAN, bevel=0) for s in (-1, 1)]; k.box((.1, 0, 1.84), (.35, 1., .11), 'orange', CLEAN); k.cyl((-2.4, .8, 1.2), (-2.4, .8, 3.1), .015, 'orange', seg=4); k.box((-2.2, .8, 2.95), (.4, .02, .28), 'orange', CLEAN, bevel=0); [k.box((.9, s * 1.02, 1.12), (.12, .16, .14), 'black', RUBBER) for s in (-1, 1)]; [k.box((.2, s * .955, .75), (.9, .01, .2), 'blue', CLEAN, bevel=0) for s in (-1, 1)]

def saloon(k, c):
    hull(k, [section(-2.2, .82, .45, .88), section(-1.5, .88, .32, .95), section(1.2, .88, .32, .92), section(2.05, .84, .36, .8), section(2.25, .7, .42, .7)], c); glass(k, [section(-1.6, .7, .92, .94, .01), section(-.9, .68, .9, 1.38, .12), section(.35, .68, .9, 1.4, .12), section(1.15, .74, .9, .93, .01)]); k.box((-.28, 0, 1.41), (1.2, 1.24, .05), c, CLEAN)
    for x in (-1.35, 1.4): [wheel(k, x, s * .8, .33, .22, s) for s in (-1, 1)]
    [k.box((2.2, s * .55, .62), (.05, .3, .12), 'lamp', LAMP, bevel=0) for s in (-1, 1)]; [k.box((-2.22, s * .6, .72), (.03, .3, .12), 'red', CLEAN, bevel=0) for s in (-1, 1)]
@asset(4.8, 2)
def car(k): saloon(k, '#7e8a92')
@asset(4.8, 2)
def carred(k): saloon(k, '#8e3226')

@asset(14, 2.8)
def tanker(k): truck(k, 0, 0, 'red', 'steel')

@asset(9, 2.8)
def fireengine(k):
    c = '#b3241a'; k.box((-.2, 0, .75), (8.2, 1.1, .3), 'black'); k.box((-1.3, 0, 1.85), (5.6, 2.4, 2.), c, CLEAN, bevel=.08); hull(k, [section(1.7, 1.2, .6, 2.9), section(3.3, 1.2, .6, 2.85), section(3.95, 1.15, .65, 1.7)], c); glass(k, [section(2., 1.21, 1.75, 2.6, .05), section(3.36, 1.18, 1.75, 2.6, .05), section(3.75, 1.1, 1.74, 1.8, .01)]); k.box((-1.3, 0, 1.5), (5.62, 2.42, .16), 'white', CLEAN, bevel=0)
    for x in (-2.7, 2.6): [wheel(k, x, s * 1.05, .52, .34, s) for s in (-1, 1)]
    for q in (-3.2, -1.9, -.6, .7): [k.box((q, s * 1.21, 2.1), (1.1, .03, .85), 'galv', GALV) for s in (-1, 1)]
    for y in (-.35, .35): k.tube([(-4, y, 3.05), (2.2, y, 3.2)], .04, 'galv', GALV)
    [k.cyl((x, -.35, 3.07 + (x + 4) * .024), (x, .35, 3.07 + (x + 4) * .024), .025, 'galv', GALV, seg=4) for x in np.arange(-3.8, 2.2, .45)]; k.box((2.7, 0, 3.), (.4, 1.6, .2), '#2b62c9', CLEAN); [k.box((3.94, s * .8, 1.05), (.06, .4, .2), 'lamp', LAMP, bevel=0) for s in (-1, 1)]; k.cyl((-1.5, 0, 2.85), (-1.5, 0, 3.4), .1, c, CLEAN); k.cyl((-1.5, 0, 3.4), (-.5, 0, 3.6), .08, c, CLEAN)

@asset(3.6, 1.4)
def forklift(k):
    k.box((-.3, 0, .65), (1.8, 1.1, .7), 'rail', CLEAN, bevel=.08); k.box((-1.1, 0, .85), (.4, 1.1, .8), 'dark'); [k.beam((x, y, 1.), (x * .9, y, 2.15), .07, 'dark', 'L') for x in (-.8, .5) for y in (-.48, .48)]; k.box((-.15, 0, 2.17), (1.5, 1.1, .06), 'dark'); k.box((-.35, 0, 1.15), (.5, .5, .15), 'black', RUBBER); k.box((-.6, 0, 1.45), (.1, .5, .5), 'black', RUBBER)
    [k.box((.75, y, 1.3), (.1, .1, 2.4), 'dark') for y in (-.35, .35)]; [k.box((1.35, y, .1), (1.1, .12, .05), 'dark') for y in (-.28, .28)]; k.box((.83, 0, .4), (.05, .95, .55), 'dark'); [wheel(k, x, s * .5, r, .2, s) for x, r in ((.45, .33), (-.85, .25)) for s in (-1, 1)]

@asset(16, 7)
def crane(k):
    """Mobile crane with its lattice boom up."""
    k.box((0, 0, 1.15), (9.5, 2.4, .6), 'rail', CLEAN); k.box((4.4, 0, 1.75), (1.5, 2.4, 1.5), 'rail', CLEAN, bevel=.1); k.box((5.1, 0, 2.05), (.14, 2.1, .7), '#1d262c', GLASS)
    for x in (-3.6, -2.2, 1.6, 3.): [wheel(k, x, s * 1.05, .6, .4, s) for s in (-1, 1)]
    for x in (-4.4, 3.8): k.box((x, 0, .95), (.4, 6., .3), 'dark'); [(k.cyl((x, s * 2.9, .1), (x, s * 2.9, 1.1), .1, 'galv', GALV), k.box((x, s * 2.9, .06), (.8, .8, .12), 'dark')) for s in (-1, 1)]
    k.cyl((-1.6, 0, 1.4), (-1.6, 0, 1.9), 1., 'dark'); k.box((-2.2, 0, 2.6), (4., 2.3, 1.5), 'rail', CLEAN, bevel=.1); k.box((-.4, -1.1, 2.7), (1.5, .9, 1.7), '#1d262c', GLASS); k.box((-4.2, 0, 2.5), (.8, 2.4, 1.6), 'dark')
    a, b = V(-1, .2, 3.2), V(9, .2, 27); d = unit(b - a); L = np.linalg.norm(b - a); s1, s2 = V(0, .5, 0), np.cross(d, V(0, .5, 0)); C = [s1 + s2, s1 - s2, -s1 - s2, -s1 + s2]; n = [18, 9, 5][k.lod]
    for c in C: k.tube([a, a + d * 2 + c, b - d * 2 + c * .8, b], .055, 'rail', CLEAN, seg=5)
    for i in range(n):
        for j in range(4): p, q = C[j], C[(j + 1) % 4]; k.cyl(a + d * (2 + (L - 4) * i / n) + p * .95, a + d * (2 + (L - 4) * (i + 1) / n) + q * .95, .028, 'rail', CLEAN, seg=3, caps=False)
    k.cyl(b, b - V(0, 0, 14), .025, 'black', seg=4); k.box(b - V(0, 0, 14.4), (.5, .5, .8), 'rail', CLEAN); k.cyl(V(-3.6, .2, 3.4), b, .025, 'black', seg=4)
