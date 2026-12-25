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

# ---- facing east. Cars and trucks are in rig_kit -------------------------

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

def gauge(k, c, face=(0, -1, 0), r=.055):
    """Pressure gauge with a dial, ticks, and a needle."""
    c, f = V(*c), V(*face); k.lathe([(r * 1.12, -.035), (r * 1.12, .012), (r, .016), (r, .004)], c, f, 'steel', GALV); k.disc(c + f * .005, f, r, 'white', CLEAN); a = np.cross(V(0, 0, 1), f)
    if k.lod: return
    for i in range(9): t = math.radians(-130 + i * 32.5); d = a * math.sin(t) + V(0, 0, 1) * math.cos(t); k.box(c + f * .007 + d * r * .82, (r * .05, .002, r * .2), 'black', CLEAN, bevel=0, axes=np.array([np.cross(d, f), f, d]))
    d = a * -.5 + V(0, 0, 1) * .866; k.box(c + f * .009 + d * r * .3, (r * .07, .002, r * .85), 'red', CLEAN, bevel=0, axes=np.array([np.cross(d, f), f, d]))
def button(k, c, color, r=.022, mushroom=False):
    c = V(*c); k.lathe([(r * 1.35, 0), (r * 1.35, .012), (r, .014)], c, (0, -1, 0), 'steel', GALV, seg=[20, 10, 6][k.lod]); k.lathe([(r * (1.6 if mushroom else .95), .012), (r * (1.7 if mushroom else .95), .03), (r * .8, .042), (0, .045)], c, (0, -1, 0), color, CLEAN, seg=[20, 10, 6][k.lod])

def fine(k):
    """Rounder pipes and edges, for things seen from arm's length."""
    f = k.seg; k.seg = lambda r, lo=6, hi=72: max(lo, min(hi, int(f(r, lo, hi) * [3, 1.8, 1][k.lod])))

@asset(3.4, 1.8)
def pumpset(k):
    """Feed pump with its start station on the south side. Used by the pump job."""
    fine(k)
    x0, z = -.75, .78; k.box((0, .1, .09), (3.3, 1.5, .18), 'concrete', CONCRETE, bevel=.03); k.box((-.35, .15, .24), (2.05, .74, .12), 'dark', bevel=.012)
    for y in (-.21, .51): k.box((-.35, y, .3), (2.05, .05, .1), 'dark', bevel=.006)
    m = V(x0, .15, z); k.cyl(m - V(.34, 0, 0), m + V(.34, 0, 0), .235, 'blue', step=.2)
    for i in range([28, 14, 0][k.lod]): t = 2 * math.pi * i / [28, 14, 1][k.lod]; e = V(0, math.cos(t), math.sin(t)); k.box(m + e * .25, (.62, .012, .055), 'blue', bevel=0, axes=np.array([V(1, 0, 0), np.cross(V(1, 0, 0), e), e]))
    k.lathe([(.25, 0), (.265, .02), (.265, .06), (.2, .09), (0, .09)], m + V(.33, 0, 0), (1, 0, 0), 'blue'); k.lathe([(.265, 0), (.265, .16), (.235, .2), (.1, .21)], m - V(.33, 0, 0), (-1, 0, 0), 'blue'); k.lathe([(.18, .212), (0, .212)], m - V(.33, 0, 0), (-1, 0, 0), 'black', DECK)
    k.box(m + V(0, -.27, .12), (.26, .14, .2), 'blue', bevel=.015); k.box(m + V(0, -.345, .12), (.2, .012, .15), 'blue', bevel=.004); [k.box(m + V(q, .0, -.36), (.09, .5, .14), 'blue', bevel=.01) for q in (-.22, .22)]; k.torus(m + V(0, 0, .3), (0, 1, 0), .035, .01, 'steel', GALV, seg=14)
    k.tube([m + V(0, -.27, .02), m + V(0, -.27, -.2), (-1.0, -.42, .3), (-1.0, -.55, .24), (-1.0, -.55, .4)], .018, 'black', RUBBER, bend=.06)
    c = V(-.16, .15, z); k.cyl(c - V(.2, 0, 0), c + V(.3, 0, 0), .035, 'galv', GALV); k.lathe([(.12, 0), (.145, .01), (.145, .26), (.12, .27)], c - V(.14, 0, 0), (1, 0, 0), 'rail'); [k.lathe([(.147, q), (.152, q + .008), (.147, q + .016)], c - V(.14, 0, 0), (1, 0, 0), 'black', CLEAN) for q in (.06, .12, .18)] if k.lod == 0 else None; k.box(c + V(-.01, 0, -.26), (.24, .16, .3), 'rail', bevel=.01)
    b = V(.17, .15, z); k.lathe([(.07, 0), (.115, .02), (.115, .2), (.15, .24), (.15, .28)], b, (1, 0, 0), 'grey'); k.bolts(b + V(.285, 0, 0), (1, 0, 0), .125, 8, .011, .03); k.box(b + V(.14, 0, -.27), (.2, .22, .26), 'grey', bevel=.015); k.lathe([(0, 0), (.022, 0), (.022, .05), (0, .055)], b + V(.1, 0, .115), (0, 0, 1), 'rail', CLEAN)
    v = V(.47, .15, z); k.lathe([(.15, 0), (.225, .02), (.25, .06), (.25, .16), (.2, .21), (.1, .24)], v, (1, 0, 0), 'grey'); k.box(v + V(.1, 0, -.32), (.16, .42, .2), 'grey', bevel=.015)
    for i in range([10, 6, 0][k.lod]): k.lathe([(.013, 0), (.013, .02), (0, .024)], v + V(.02, 0, 0) + .235 * V(0, math.cos(i * .628), math.sin(i * .628)), (-1, 0, 0), 'galv', GALV, seg=6)
    k.pipe([v + V(.22, 0, 0), (1.42, .15, z), (1.42, .15, -.1)], .085, 'steel', GALV); k.flange((.76, .15, z), (1, 0, 0), .085); k.valve((1.02, .15, z), (1, 0, 0), .085); k.lathe([(.16, 0), (.16, .05), (.12, .07)], (1.42, .15, .17), (0, 0, 1), 'dark')
    k.pipe([v + V(.11, 0, .2), (.58, .15, 1.72), (.58, .62, 1.72), (.58, .62, -.1)], .065, 'steel', GALV); k.flange((.58, .15, 1.06), (0, 0, 1), .065); k.valve((.58, .15, 1.36), (0, 0, 1), .065, up=(0, -1, 0)); k.lathe([(.14, 0), (.14, .05), (.1, .07)], (.58, .62, .17), (0, 0, 1), 'dark')
    k.tube([(.58, .09, 1.14), (.58, -.02, 1.14), (.58, -.02, 1.2)], .01, 'steel', GALV); gauge(k, (.58, -.03, 1.26)); k.tube([(.86, .15, z + .08), (.86, .15, z + .24)], .01, 'steel', GALV); gauge(k, (.86, .13, z + .3))
    k.cyl((.2, .5, .3), (.2, .5, 1.2), .02, 'galv', GALV); k.lathe([(0, 0), (.06, .02), (.07, .06), (.07, .24), (.06, .28), (0, .3)], (.2, .5, 1.15), (0, 0, 1), 'steel', GALV); [k.tube([(.2, .5 - .06, 1.15 + q), (.2 + q * .3, .34, 1.1), (.36, .3, .88 + q)], .007, 'steel', GALV) for q in (.05, .2)] if k.lod < 2 else None
    # The start station.
    s = V(-1.0, -.56, 0); k.box(s + V(0, 0, .19), (.2, .16, .02), 'galv', GALV, bevel=0); k.box(s + V(0, 0, .72), (.07, .07, 1.1), 'galv', GALV, bevel=.006); k.box(s + V(0, -.02, 1.3), (.24, .13, .38), 'grey', bevel=.014); k.box(s + V(0, -.088, 1.3), (.205, .008, .345), 'grey', bevel=.003); k.box(s + V(0, -.06, 1.51), (.3, .22, .014), 'galv', GALV, bevel=0)
    button(k, s + V(-.045, -.092, 1.36), '#1f9a4a'); button(k, s + V(.045, -.092, 1.36), '#c8261b', mushroom=True); k.box(s + V(0, -.094, 1.44), (.15, .004, .035), 'white', CLEAN, bevel=0); gauge(k, s + V(0, -.092, 1.23), r=.045); k.box(s + V(0, -.05, .98), (.2, .02, .13), 'rail', CLEAN, bevel=0); k.box(s + V(0, -.062, 1.0), (.16, .004, .03), 'black', CLEAN, bevel=0)

@asset(2.2, 1.4)
def burnerpanel(k):
    """Burner control panel and its gas valves. Used by the furnace job: start button, flame lamps, and a sight glass."""
    fine(k)
    k.box((0, .1, .07), (2.1, 1.2, .14), 'concrete', CONCRETE, bevel=.02); o = V(-.35, .1, 0); k.box(o + V(0, 0, .2), (1.0, .42, .12), 'dark', bevel=.008); k.box(o + V(0, 0, 1.03), (.98, .4, 1.56), 'casing', bevel=.016); k.box(o + V(0, -.02, 1.86), (1.12, .6, .035), 'galv', GALV, bevel=.006); [k.box(o + V(q, -.207, 1.03), (.455, .014, 1.48), 'casing', bevel=.005) for q in (-.237, .237)]
    [k.cyl(o + V(q, -.222, z - .05), o + V(q, -.222, z + .05), .009, 'steel', GALV) for q in (-.478, .478) for z in (.5, 1.05, 1.6)] if k.lod < 2 else None; [k.box(o + V(q, -.226, .98), (.018, .03, .14), 'black', CLEAN, bevel=.004) for q in (-.03, .03)]
    d = o + V(-.237, -.216, 1.5); k.box(d, (.34, .014, .22), 'black', CLEAN, bevel=.004); k.box(d - V(0, .008, 0), (.3, .004, .18), '#2f8f9a', SCREEN, bevel=0)
    for i in range(6): p = o + V(.09 + (i % 3) * .145, -.214, 1.6 - (i // 3) * .11); k.lathe([(.024, 0), (.024, .012), (.018, .014)], p, (0, -1, 0), 'steel', GALV, seg=[16, 8, 6][k.lod]); k.lathe([(.018, .012), (.013, .024), (0, .027)], p, (0, -1, 0), ('#2fbf5a', '#2fbf5a', '#ffb02e')[i % 3], CLEAN, seg=[16, 8, 6][k.lod]); k.box(p + V(0, -.002, -.042), (.07, .003, .016), 'white', CLEAN, bevel=0) if k.lod < 2 else None
    button(k, o + V(.1, -.214, 1.28), '#1f9a4a', .026); button(k, o + V(.235, -.214, 1.28), '#e8b21a', .026); button(k, o + V(.38, -.214, 1.28), '#c8261b', .028, True); [k.box(o + V(q, -.216, 1.345), (.1, .003, .022), 'white', CLEAN, bevel=0) for q in (.1, .235, .38)]
    k.box(o + V(-.237, -.216, .62), (.3, .004, .22), 'rail', CLEAN, bevel=0); [k.box(o + V(-.237, -.219, .68 - i * .04), (.24, .003, .014), 'black', CLEAN, bevel=0) for i in range(4)] if k.lod < 2 else None; [k.box(o + V(.237, -.216, .5 + i * .035), (.3, .012, .012), 'dark', bevel=0) for i in range(8)] if k.lod < 2 else None
    k.cyl(o + V(-.4, 0, 1.87), o + V(-.4, 0, 1.96), .035, 'dark'); k.lathe([(.05, 0), (.05, .09), (.03, .12), (0, .125)], o + V(-.4, 0, 1.96), (0, 0, 1), '#ffb02e', CLEAN)
    # Gas train: shut-off valves, a control valve, gauges, and the pilot line.
    for x, r, c in ((.42, .045, 'rail'), (.72, .06, 'rail')):
        k.pipe([(x, .32, -.05), (x, .32, 1.5), (x, .62, 1.5)], r, c, PAINT); k.valve((x, .32, .55), (0, 0, 1), r, up=(0, -1, 0)); k.flange((x, .32, 1.28), (0, 0, 1), r)
    k.control_valve((.72, .32, .98), (0, 0, 1), .06); [k.box((x, .42, .85), (.05, .06, 1.4), 'galv', GALV, bevel=.004) for x in (.32, .86)]; k.box((.59, .42, 1.2), (.6, .04, .05), 'galv', GALV, bevel=0)
    k.tube([(.42, .28, .86), (.42, .1, .86), (.42, .1, .94)], .008, 'steel', GALV); gauge(k, (.42, .09, 1.0)); [k.tube([o + V(q, .1, .3), o + V(q, .3, .3), (.5 + q * .2, .5, .24), (.5 + q * .2, .5, .7)], .016, 'black', RUBBER, bend=.05) for q in (.1, .3)] if k.lod < 2 else None
