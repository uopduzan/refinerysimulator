"""Gas plant, 24 x 32 m: three light-ends towers in falling height, propane bullets under red deluge pipes.

Flow: mixed gas enters west through a knockout drum. The first tower boils off fuel gas, the second propane,
the third butanes. Each has a kettle reboiler in front, two cooler bays behind, and a reflux drum past the rack.

The first half of this file holds parts the hydrotreater and alkylation units also use.
"""
import math
from types import SimpleNamespace
import numpy as np
from kit import V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP
from .common import *

KIND = dict(alu=CLAD, steel=GALV, galv=GALV)


# ---- shared by light-ends units ------------------------------------------
def line(k, pts, r, color='alu', ends='', **kw):
    """Process line whose surface follows its colour. `ends` puts a flange near the start (a) or the finish (b)."""
    kw.setdefault('bend', r * 2.4)
    if len(pts) == 2: kw.setdefault('step', max(.3, min(4., math.dist(*pts) / 4)))  # short stubs need a lit middle: both ends are buried
    k.pipe(pts, r, color, KIND.get(color, PAINT), **kw); p = [V(*q) for q in pts]
    for e, a, b in (('a', p[0], p[1]), ('b', p[-1], p[-2])):
        if e in ends: k.flange(a + unit(b - a) * .22, b - a, r)

def bright_steel(k):
    """Shading is stored at the ends of a beam, which sit inside footings and joints and would turn the whole length black. Split long beams so the middle is lit."""
    plain = k.beam
    def beam(a, b, size=.3, color='frame', kind='H', **kw):
        a, b = V(*a), V(*b); L = float(np.linalg.norm(b - a)); e = (b - a) / max(L, 1e-9) * (size + .3)
        if L < 3.5 or k.lod == 2 or kind == 'L' or (k.lod and size < .3): return plain(a, b, size, color, kind, **kw)
        for p, q in ((a, a + e), (a + e, b - e), (b - e, b)): plain(p, q, size, color, kind, **kw)
    k.beam = beam; return k

def post(k, x, y, z, across='x', w=.8):
    """T-shaped pipe support; the pipe rests at height z."""
    d = V(w / 2, 0, 0) if across == 'x' else V(0, w / 2, 0); p = V(x, y, 0); k.beam(p + V(0, 0, .15), p + V(0, 0, z - .1), .18, 'frame'); k.beam(p - d + V(0, 0, z - .08), p + d + V(0, 0, z - .08), .16, 'frame'); k.box((x, y, .28), (.5, .5, .28), 'concrete', CONCRETE)

def sleepers(k, pts, top):
    """Low concrete blocks under pipes that run near the ground."""
    for x, y in pts: k.box((x, y, .15 + (top - .15) / 2), (.42, .42, top - .15), 'concrete', CONCRETE)

def ring(k, c, r0, r1, a0, a1, gate=None):
    """Platform arc with one continuous handrail; the end at angle `gate` is left open for its ladder."""
    c = V(*c); k.ring_deck(c, r0, r1, a0, a1, rails=False); n = max(3, round((a1 - a0) / [13, 24, 40][k.lod])); p = [c + polar(r1 - .04, a) for a in np.linspace(a0, a1, n + 1)]
    if gate != a0: p = [c + polar(r0 + .12, a0)] + p
    if gate != a1: p = p + [c + polar(r0 + .12, a1)]
    k.rail(p)

def column(k, x, y, secs, decks, skirt=3.2, color='alu', cls=CLAD, hot='#ff6a2b', cool='#5fb7d6', wide=1.8, band=None, valves=(150, 190), bridle=-128):
    """Tower with staggered platforms. Every ladder stands on one platform and lands beside the open end of the next, so none runs through a deck."""
    r0, rt = secs[0][0], secs[-1][0]; k.skirt(x, y, r0 * .99, skirt); z0 = .75 + skirt; k.shell(x, y, z0, secs, color, cls); H = sum(h for _, h in secs) + sum(abs(a[0] - b[0]) * 1.6 for a, b in zip(secs, secs[1:])); zt = z0 + H + rt * .5; ends = []; q = z0
    for i, (r, h) in enumerate(secs): q += (abs(secs[i - 1][0] - r) * 1.6 if i else 0) + h; ends.append((q, r))
    rad = lambda z: next((r for e, r in ends if z <= e), rt); wall = lambda z, a: V(x, y, z) + polar(rad(z), a)
    if k.lod < 2: k.lathe([(a, -b) for a, b in k.head(r0 * .97)[::-1]], (x, y, z0 + .02), (0, 0, 1), color, cls)
    zs = list(decks) + [zt - rt * .2]; lo = .15
    for i, z in enumerate(zs):
        R = max(rad(lo + .5), rad(z)); s = math.degrees(math.asin(.47 / (R + .75))); last = i == len(zs) - 1; a0, a1 = (-118, 22) if i % 2 else (-202, -62); t = a0 - s if i % 2 else a1 + s
        if last: ring(k, (x, y, z), rt * .88, rt + wide + .1, t + s, t + 360 - s, gate=t + 360 - s if i % 2 == 0 else t + s)
        else:
            ring(k, (x, y, z), rad(z) + .05, rad(z) + wide, a0, a1, gate=a0 if i % 2 else a1); m = -18 if i % 2 else -164; k.manway(wall(z + 1.05, m), polar(1, m), min(.4, rad(z) * .33), color)  # past the next ladder, out of the way
            for a, h in ((-184, 1.6), (-196, .7)) if i % 2 == 0 else ((4, 1.6), (16, .8)): k.nozzle(wall(z + h, a), polar(1, a), .08, .35, color='steel')
        k.ladder(V(x, y, lo) + polar(R + .66, t), z - lo, polar(1, t)); lo = z
        if i % 2 == 0: k.lamps.append(V(x, y, z + 2.2) + polar(rad(z) + wide, -90))
    k.cyl((x, y, zt - .15), (x, y, zt + .5), min(.62, rt * .45), color, cls, caps=False); reliefs(k, x, y, zt - rt * .1, rt * .66, valves); d = V(x, y, zt - rt * .2) + polar(rt + .55, 250); k.tube([d, d + V(0, 0, 3), d + V(0, 0, 3) + polar(1.5, 215)], .08, 'rail', seg=8); k.cyl(d + V(0, 0, 2.35) + polar(1.45, 215), d + V(0, 0, 3) + polar(1.45, 215), .025, 'dark', seg=4)
    b = V(x, y, z0 + .7) + polar(r0 + .42, bridle); k.cyl(b, b + V(0, 0, 2.2), .09, 'steel', GALV); k.box(b + V(.15, 0, 1.1), (.1, .1, 1.6), 'dark'); [k.tube([b + V(0, 0, h), b + V(0, 0, h) - polar(.5, bridle)], .05, 'steel', GALV, seg=6) for h in (.2, 2.)]
    for a in (-146, 24): p = V(x, y, 0) + polar(max(r for r, _ in secs) + .07, a); k.tube([p + V(0, 0, .2), p + V(0, 0, zs[-2] + 1)], .035, 'galv', GALV, seg=5)
    for zz in band or (): k.lathe([(rad(zz), -.45), (rad(zz) + .045, -.45), (rad(zz) + .045, .45), (rad(zz), .45)], (x, y, zz), (0, 0, 1), k.accent)
    core(k, max(r for r, _ in secs) * .86, H * .94, (x, y, z0 + H / 2), hot, cool); return SimpleNamespace(x=x, y=y, zt=zt, z0=z0, rad=rad, wall=wall, r=max(r for r, _ in secs))

def drop(k, T, a, zf, zl, r, rest=(), color='alu', off=.5, **kw):
    """Line from a nozzle at height zf down the tower to zl, clipped to the shell, then on through `rest`."""
    o = polar(1, a); D = T.r + off + r; b = V(T.x, T.y, 0) + o * D; line(k, [T.wall(zf, a), b + V(0, 0, zf), b + V(0, 0, zl)] + list(rest), r, color, 'a', **kw); guides(k, T, b, np.arange(max(zl, T.z0) + 1.5, zf - 1.5, 5.5), r)

def guides(k, T, b, zs, r=.2):
    """Brackets that hold a vertical line to its tower."""
    d = V(b[0] - T.x, b[1] - T.y, 0); L = float(np.linalg.norm(d)); a = math.degrees(math.atan2(d[1], d[0]))
    for z in zs: R = T.rad(z); k.box(V(T.x, T.y, z) + polar((R + L) / 2, a), (L - R + r, .14, .14), 'frame', yaw=a, bevel=0); k.torus((b[0], b[1], z), (0, 0, 1), r + .03, .035, 'dark', seg=12, side=4)

def overhead(k, T, b, r, rest, up=1.7, **kw):
    """Vapour line from the top nozzle, over the platform, and down a clipped riser at b."""
    line(k, [(T.x, T.y, T.zt + .3), (T.x, T.y, T.zt + up), (b[0], b[1], T.zt + up)] + list(rest), r, bend=r * 2, flanges=(.012,), **kw); guides(k, T, b, np.arange(rest[0][2] + 2.5, T.zt - 1, 6.), r)

def finfans(k, x0, w, y, l, z, groups, fans=1, rin=.3, rout=.2, ladder=1):
    """Air coolers on steelwork with a walkway. Each group of bays has an inlet header south and an outlet header north; returns their middles."""
    n = sum(groups); x1 = x0 + n * w; coolers(k, (x0 + x1) / 2, y, n, w, l, z, fans=fans, walk=False, lines=False); ys = y - l / 2; k.deck(x0 - .1, ys - 1.35, x1 + .1, ys - .05, z, rails='sw' if ladder > 0 else 'se'); k.ladder((x1 + .15 if ladder > 0 else x0 - .15, ys - .7, .15), z - .15, (ladder, 0, 0)); out, i = [], 0
    for j in range(n + 1): k.beam((x0 + j * w, ys - 1.25, .15), (x0 + j * w, ys - 1.25, z - .2), .2, 'frame'); k.box((x0 + j * w, ys - 1.25, .28), (.5, .5, .28), 'concrete', CONCRETE)
    k.lamps.append(V((x0 + x1) / 2, ys - 1, z + 2.3))
    for g in groups:
        bx = [x0 + (i + j + .25) * w for j in range(g)]; i += g
        for yy, zz, r, rb in ((ys + .3, z + 2, rin, .16), (y + l / 2 - .3, z + 1.65, rout, .13)):
            line(k, [(bx[0] - .7, yy, zz), (bx[-1] + .7, yy, zz)], r, caps=True); [line(k, [(b, yy, zz), (b, yy, z + .95)], rb) for b in bx]
            if yy < y: c = [V((bx[0] + bx[-1]) / 2, yy, zz)]
            else: c.append(V((bx[0] + bx[-1]) / 2, yy, zz))
        out.append(c)
    return out

def vessel(k, x, y, z, l, r, color='white', yaw=0., hot='#6fb7ff', cool='#ffffff', nozzles=(-.25, .02), boot=True, relief=.24, r_n=.16):
    """Lying drum on saddles with manway, relief valve, level glass, and water boot."""
    d = polar(1, yaw); s = V(d[1], -d[0], 0); c = V(x, y, z); k.drum(c, l, r, color, KIND.get(color, PAINT), yaw=yaw); k.manway(c - d * (l / 2 - .05), -d, min(.42, r * .5), color); reliefs(k, *(c + d * l * relief)[:2], z + r, .01, (yaw + 90,)); [k.nozzle(c + d * q * l + V(0, 0, r * .95), (0, 0, 1), r_n, .35, blind=True) for q in nozzles]
    g = c + d * l * .12 + s * (r + .22); k.cyl(g - V(0, 0, r * .75), g + V(0, 0, r * .75), .07, 'steel', GALV); k.box(g + s * .1, (.1, .1, r), 'dark'); [k.tube([g + V(0, 0, h * r), g + V(0, 0, h * r) - s * (r * .55 + .22)], .04, 'steel', GALV, seg=6) for h in (-.65, .65)]
    if boot and z - r > .9: q = c + d * l * .34 - V(0, 0, r * .8); k.cyl(q, q - V(0, 0, min(.9, z - r - .25) + r * .2), r * .32, color, KIND.get(color, PAINT))
    core(k, r * .86, l * .9, (x, y, z), hot, cool, True)

def standing(k, x, y, r, h, color='white', legs=1.1, hot='#6fb7ff', cool='#ffffff'):
    """Small upright drum on legs with a level glass. Returns the height of its top."""
    z0 = .15 + legs; k.lathe([(a, -b) for a, b in k.head(r)[::-1]] + [(r, h * i / 3) for i in range(1, 4)] + [(a, h + b) for a, b in k.head(r)[1:]], (x, y, z0), (0, 0, 1), color, KIND.get(color, PAINT))
    for a in (45, 135, 225, 315): p = V(x, y, 0) + polar(r * .96, a); k.beam(p + V(0, 0, .15), p + V(0, 0, z0 + .5), .16, 'dark', 'L')
    k.box((x, y, .2), (r * 2.4, r * 2.4, .14), 'concrete', CONCRETE); [k.lathe([(r, -.05), (r + .04, -.05), (r + .04, .05), (r, .05)], (x, y, z0 + q * h), (0, 0, 1), 'dark') for q in (.06, .94)]; b = V(x, y, z0 + .3) + polar(r + .25, -60); k.cyl(b, b + V(0, 0, h - .6), .06, 'steel', GALV); [k.tube([b + V(0, 0, q), b + V(0, 0, q) - polar(.3, -60)], .04, 'steel', GALV, seg=6) for q in (.15, h - .75)]; k.manway(V(x, y, z0 + h * .5) + polar(r, -115), polar(1, -115), min(.34, r * .42), color); core(k, r * .84, h, (x, y, z0 + h / 2), hot, cool); return z0 + h + r * .5

def reboiler(k, T, x, y, l, steam=None, r=.7):
    """Kettle reboiler in front of its tower: liquid in from the skirt, vapour back up, and steam from the rack line at (y, z)."""
    kettle(k, x, y, l, r); c = r + 1.2; zs = .75 + 1.4; line(k, [(T.x, T.y - T.rad(4) - .1, zs), (T.x, y + r * .7, zs)], .2, flanges=(.5,)); line(k, [(T.x, y, c + r * .9), (T.x, y, T.z0 + 1.6), (T.x, T.y - T.rad(T.z0 + 1.6), T.z0 + 1.6)], .3, 'alu', 'ab'); xc = x + l * .455
    if steam:
        Y, Z = steam; line(k, [(xc, Y, Z), (xc, Y, 3.7), (xc, y, 3.7), (xc, y, c + r * .5)], .13, flanges=(.85,)); k.control_valve((xc, (Y + y) / 2 + .7, 3.7), (0, 1, 0), .13); k.valve((xc, (Y + y) / 2 - .7, 3.7), (0, 1, 0), .12); line(k, [(xc, y, c - r * .5), (xc, y, .55), (xc, Y + .5, .55), (xc, Y + .5, Z)], .09, 'steel')

def pumpset(k, xs, y, s=.85, z=2.5, colors=('blue', 'green')):
    """Pumps whose suction and discharge legs meet their headers. Returns the y of each header."""
    k.tag = 'pumps'; ys, yd = y + 1.9 * s, y + .86 * s
    for i, x in enumerate(xs): k.pump(x, y, 90, s, colors[i % len(colors)], lift=(z - .15) / s - .6)
    if len(xs) > 1:
        for yy, r in ((ys, .19), (yd, .16)): line(k, [(xs[0] - .3, yy, z), (xs[-1] + .3, yy, z)], r, 'steel', caps=True)
    return ys, yd

def steelrack(k, xs, y, w, zs):
    """Rack frames only; the lines are routed one by one."""
    k.tag = 'pipe rack'; ya, yb = y - w / 2, y + w / 2
    for q in xs:
        for yy in (ya, yb): k.beam((q, yy, .15), (q, yy, zs[-1] + .15), .3, 'frame'); k.box((q, yy, .3), (.65, .65, .32), 'concrete', CONCRETE)
        for z in zs: k.beam((q, ya, z), (q, yb, z), .28, 'frame')
    for yy in (ya, yb):
        for z in zs: k.beam((xs[0], yy, z - .3), (xs[-1], yy, z - .3), .22, 'frame')
        k.beam((xs[0], yy, .4), (xs[1], yy, zs[0] - .4), .12, 'frame', 'L'); k.beam((xs[1], yy, .4), (xs[0], yy, zs[0] - .4), .12, 'frame', 'L')
    k.lamps += [V(q, ya - .4, zs[0] - .4) for q in xs[1::2]]

def tray(k, x0, x1, y, z):
    """Cable tray along x with its cables."""
    for s in (-1, 1): k.box(((x0 + x1) / 2, y + s * .3, z + .08), (x1 - x0, .04, .18), 'galv', GALV, bevel=0)
    if not k.lod: [k.box((x0 + .2 + i * .5, y, z + .02), (.05, .6, .03), 'galv', GALV, bevel=0) for i in range(int((x1 - x0) / .5))]
    m = 5 if not k.lod else 2; [k.tube([(x0, y - .2 + i * .4 / (m - 1), z + .09), (x1, y - .2 + i * .4 / (m - 1), z + .09)], .04 if not k.lod else .1, 'black', seg=6) for i in range(m)]

def condenser(k, x, y, l, r, re=.5, yaw=0., color='white', hot='#6fb7ff', cool='#ffffff'):
    """Reflux drum with a water-cooled condenser on a frame above it. Water lines go underground. Returns vapour inlet, drum vapour and drum liquid points."""
    d = polar(1, yaw); s = V(-d[1], d[0], 0); z = r + 1.15; ze = z + r + 1.1 + 1.4 * re; at = lambda q, h, b=0.: V(x, y, h) + d * q * l + s * b
    k.drum((x, y, z), l, r, color, KIND.get(color, PAINT), yaw=yaw); k.manway(at(-.5, z) + d * .05, -d, min(.36, r * .5), color); g = at(.05, z, -r - .2); k.cyl(g - V(0, 0, r * .7), g + V(0, 0, r * .7), .06, 'steel', GALV); k.exchanger((x, y, ze), l, re, yaw, 'green', stack=True); b = r + .32; zf = ze - 1.4 * re
    for q in (-.32, .12):
        for t in (-b, b): k.beam(at(q, .15, t), at(q, zf - .1, t), .2, 'frame'); k.box(at(q, .28, t), (.45, .45, .28), 'concrete', CONCRETE, yaw=yaw)
        k.beam(at(q, zf - .1, -b), at(q, zf - .1, b), .2, 'frame')
    for t in (-b, b): k.beam(at(-.4, zf - .1, t), at(.4, zf - .1, t), .18, 'frame')
    line(k, [at(.18, ze - 1.4 * re), at(.18, z + r * .95)], .13); top = ze + 1.4 * re
    for h, o in ((top, b + .35), (ze - 1.4 * re, -b - .35)): zz = h + (.35 if o > 0 else -.25); line(k, [at(.37, h), at(.37, zz), at(.37, zz, o), at(.37, .15, o)], .14, 'green'); k.valve(at(.37, 1.3, o), (0, 0, 1), .13, up=s * np.sign(o))
    line(k, [at(-.3, z + r * .9), at(-.3, z + r + .45)], .12, 'alu'); core(k, r * .86, l * .9, (x, y, z), hot, cool, True); return at(-.38, top), at(-.3, z + r + .4), at(.0, z - r)

def station(k, x, y, z, d, r=.14):
    """Control valve between two block valves on a run through x, y, z along d."""
    c = V(x, y, z); d = unit(V(*d)); k.control_valve(c, d, r); [k.valve(c + d * q, d, r * .95) for q in (-.95, .95)]

def stand(k, x, y, yaw=-90):
    """Instrument stand: two transmitters and a dial."""
    d = polar(1, yaw); s = V(-d[1], d[0], 0); p = V(x, y, .15); k.cyl(p, p + V(0, 0, 1.45), .045, 'galv', GALV, seg=6); k.box(p + V(0, 0, .05), (.35, .35, .1), 'concrete', CONCRETE); k.cyl(p - s * .32 + V(0, 0, 1.2), p + s * .32 + V(0, 0, 1.2), .04, 'galv', GALV, seg=6)
    for q in (-.28, .28): k.cyl(p + s * q + V(0, 0, 1.28) - d * .12, p + s * q + V(0, 0, 1.28) + d * .16, .11, 'blue', seg=10)
    k.cyl(p + V(0, 0, 1.55) - d * .04, p + V(0, 0, 1.55) + d * .05, .15, 'white', seg=14)

def hose(k, x, y):
    """Utility station: post, red hose reel, and two taps."""
    k.beam((x, y, .15), (x, y, 1.9), .14, 'frame'); k.box((x, y, .2), (.4, .4, .12), 'concrete', CONCRETE); [k.torus((x, y - .16 - i * .07, 1.25), (0, 1, 0), .3 - .02 * i, .05, 'red', seg=16, side=6) for i in range(3)]; k.cyl((x, y - .06, 1.25), (x, y - .4, 1.25), .07, 'dark'); [k.tube([(x + q, y + .1, .15), (x + q, y + .1, 1.7), (x + q, y - .15, 1.7)], .035, c, seg=6) for q, c in ((-.18, 'galv'), (.18, 'green'))]

def shower(k, x, y):
    """Green emergency shower with an eyewash bowl."""
    k.tube([(x, y, .15), (x, y, 2.4), (x, y - .65, 2.4)], .05, 'green', seg=8); k.cyl((x, y - .65, 2.22), (x, y - .65, 2.4), .24, 'green', r2=.08); k.tube([(x, y, 1.1), (x, y - .35, 1.1)], .04, 'green', seg=6); k.lathe([(0, 0), (.2, .1), (.2, .14), (0, .05)], (x, y - .4, 1.08), (0, 0, 1), 'green'); k.box((x, y - .3, .2), (1., 1.1, .1), 'green', bevel=0)

def drain(k, x0, y0, x1, y1):
    """Grated trench in the slab."""
    k.box(((x0 + x1) / 2, (y0 + y1) / 2, .155), (max(.4, x1 - x0), max(.4, y1 - y0), .05), 'galv', DECK, bevel=0, grid=3.); w = V(x1 - x0, y1 - y0, 0); s = V(0, .23, 0) if w[0] > w[1] else V(.23, 0, 0)
    for t in (-1, 1): k.box(V((x0 + x1) / 2, (y0 + y1) / 2, .165) + s * t, (w[0] or .06, w[1] or .06, .06), 'dark', bevel=0)

def bund(k, x0, y0, x1, y1, h=.7, color='concrete'):
    """Low containment wall."""
    for y in (y0, y1): k.box(((x0 + x1) / 2, y, .15 + h / 2), (x1 - x0 + .22, .22, h), color, CONCRETE, grid=2.)
    for x in (x0, x1): k.box((x, (y0 + y1) / 2, .15 + h / 2), (.22, y1 - y0 - .22, h), color, CONCRETE, grid=2.)


# ---- the gas plant ---------------------------------------------------------
HOT_, COOL_ = '#6fb7ff', '#e8f6ff'
L1, L2 = 4.8, 6.6                                                  # rack levels
BUTANE, STEAM, PROPANE, FUEL = (-3.2, L1 + .39), (-2.6, L1 + .39), (-3.05, L2 + .37), (-3.72, L2 + .43)   # y and height of each line on the rack


def towers(k):
    k.tag = 'towers'; a = column(k, -7., 5., [(1.35, 5), (1.15, 27)], (9, 16.5, 24, 31.4), color='white', cls=PAINT, hot=HOT_, cool=COOL_, band=(34.6,)); b = column(k, 0., 5.2, [(1.3, 24)], (9, 16.4, 23), hot=HOT_, cool=COOL_, band=(26.2,)); c = column(k, 6.4, 5., [(1.1, 18.5)], (9, 15.6), color='white', cls=PAINT, hot=HOT_, cool=COOL_, band=(20.8,))
    k.tag = 'coolers'; g = finfans(k, -11.3, 3.1, 12.2, 5.6, 7.2, (2, 2, 2)); k.tag = 'overheads'
    for T, (i, o), r, lane, yy, xd, xr in ((a, g[0], .32, -3.47, 13.2, -5.3, -4.4), (b, g[1], .3, 3.3, 12.4, 1.5, 2.4), (c, g[2], .27, 9.4, 11.6, 8.3, 8.32)):
        v = V(i[0], T.y + 3.05, 0); overhead(k, T, v, r, [(v[0], v[1], i[2]), (i[0], i[1], i[2])]); x = o[0] + .9
        line(k, [(x, o[1], o[2]), (x, 15.3, o[2]), (x, 15.3, 5.72), (x, yy, 5.72), (lane, yy, 5.72), (lane, -6.8, 5.72), (xd, -6.8, 5.72), (xd, -6.8, 3.5)], .18, 'alu', 'b')
        line(k, [T.wall(T.zt - 3, 48), *(V(T.x, T.y, z) + polar(T.r + .62, 48) for z in (T.zt - 3, 6.3))] + [(xr, T.y + 1.4, 6.3), (xr, PROPANE[0], 6.3), (xr, *PROPANE)], .1, 'steel', 'a'); guides(k, T, V(T.x, T.y, 0) + polar(T.r + .62, 48), np.arange(8, T.zt - 4, 5.5), .1)
        drop(k, T, 125, T.zt * .55, T.z0 + 1.2, .16, [T.wall(T.z0 + 1.2, 125)])
    k.tag = 'reboilers'
    for T, x in ((a, -6.3), (b, .5), (c, 5.9)): reboiler(k, T, x, 1., 4.2, STEAM)
    # bottoms of one tower feed the next, through a control valve at grade
    for x, X, Y, r in ((-7.5, -.62, 4.05, .15), (-.7, 5.85, 4.05, .13)): line(k, [(x, 1., 1.25), (x, 1., .95), (x, -.55, .95), (X, -.55, .95), (X, -.55, 8.1), (X, Y + .1, 8.1)], r); station(k, (x + X) / 2, -.55, .95, (1, 0, 0), .13); sleepers(k, [(x + 1.6, -.55), (X - 1., -.55)], .8)
    # third tower's bottoms: natural gasoline out through a cooler to the rack
    line(k, [(5., 1., 1.25), (5., 1., .6), (5., -.7, .6), (3.9, -.7, .6), (3.9, -.7, L1 + .3), (3.9, -3.78, L1 + .3)], .11, 'steel')


def front(k):
    steelrack(k, [-10.4, -5.6, 0, 5.2, 8.], -2.9, 2.6, (L1, L2)); xs = [-10.4, -5.6, 0, 5.2, 8.]
    line(k, [(-10.9, *STEAM), (8.5, *STEAM)], .22, caps=True, flanges=(.31, .72)); line(k, [(-10.9, -3.78, L1 + .31), (8.4, -3.78, L1 + .31)], .14, 'green', caps=True); line(k, [(-10.9, -2.05, L1 + .28), (8.5, -2.05, L1 + .28)], .11, 'steel', caps=True); tray(k, -10.7, 8.3, -2.2, L2 + .16)
    for x in xs: [k.shoe((x, y, z), r) for y, z, r in ((*STEAM, .22), (*BUTANE, .22), (*PROPANE, .2), (*FUEL, .26), (-3.78, L1 + .31, .14))]
    # mixed gas in, through the knockout drum
    k.tag = 'feed'; top = standing(k, -9.9, .5, .85, 3.4, 'steel', hot=HOT_, cool=COOL_); port(k, -1, 1, [(-9.9, 4, PORT_Z), (-9.9, 1.3, PORT_Z)], .28, 'orange', PAINT, valve=False); k.valve((-9.9, 2.75, PORT_Z), (0, 1, 0), .28); line(k, [(-9.9, .5, top - .1), (-9.9, .5, 7.7), (-7.5, .5, 7.7), (-7.5, 3.85, 7.7)], .26, 'orange', 'ab'); line(k, [(-9.9, .5, .9), (-9.9, .5, .45), (-9.9, -1.2, .45), (-9.9, -1.2, .15)], .07, 'steel')
    k.tag = 'reflux drums'
    for x in (-6.8, .0, 6.8): vessel(k, x, -6.8, 2.35, 5., .9, 'steel', hot=HOT_, cool=COOL_, nozzles=(-.12, .3), relief=.08)
    # products: fuel gas from the first drum, propane and butanes from the pumps
    k.tag = 'products'; port(k, 1, 0, [(9.4, 12, PORT_Z), (9.4, 12, FUEL[1]), (9.4, *FUEL), (-7.4, *FUEL), (-7.4, -6.8, FUEL[1]), (-7.4, -6.8, 3.5)], .25, 'orange', PAINT, valve=False); k.valve((9.4, 12, 4.4), (0, 0, 1), .25, up=(0, -1, 0))
    for y in (8.6, 1.6): k.beam((9.85, y, .15), (9.85, y, 6.8), .2, 'frame'); k.box((9.85, y, .28), (.5, .5, .28), 'concrete', CONCRETE); [k.beam((9.1, y, z), (9.85, y, z), .16, 'frame') for z in (5.45, FUEL[1] - .34)]
    port(k, 1, 1, [(8.7, 4, PORT_Z), (8.7, -.9, PORT_Z), (8.7, -.9, PROPANE[1]), (8.7, *PROPANE), (-10.7, *PROPANE)], .2, 'white', PAINT); port(k, 1, 2, [(8.75, -4, PORT_Z), (8.75, -4, BUTANE[1]), (8.75, *BUTANE), (-10.7, *BUTANE)], .22, 'white', PAINT); [k.disc((-10.7, *q), (-1, 0, 0), r, 'white') for q, r in ((PROPANE, .2), (BUTANE, .22))]
    ys, yd = pumpset(k, (3.5, 5.1), -12.5, .82); pumpset(k, (7.2, 8.8), -12.5, .82, colors=('green', 'blue')); k.tag = 'pump lines'
    line(k, [(1.6, -6.8, 1.5), (1.6, -6.8, .6), (1.6, -8.7, .6), (2.6, -8.7, .6), (2.6, ys, .6), (2.6, ys, 2.5), (3.4, ys, 2.5)], .18, 'steel', 'a'); line(k, [(6.3, -6.8, 1.5), (6.3, -6.8, .6), (6.3, ys, .6), (6.3, ys, 2.5), (7.1, ys, 2.5)], .18, 'steel', 'a')
    line(k, [(4.3, yd, 2.5), (4.3, yd, 6.05), (4.3, PROPANE[0], 6.05), (4.3, *PROPANE)], .16, 'white', 'a'); post(k, 4.3, -9.2, 5.9); line(k, [(8.9, yd, 2.5), (10.1, yd, 2.5), (10.1, yd, 5.2), (10.1, *BUTANE), (8.75, *BUTANE)], .18, 'white'); post(k, 10.1, -8.4, 5.02)


def bullets(k):
    k.tag = 'bullets'; ys = (-10.3, -13.8)
    for y in ys:
        vessel(k, -4.7, y, 2.6, 11.6, 1.35, 'white', hot=HOT_, nozzles=(-.3, .1), boot=False); [k.lathe([(1.35, -.32), (1.385, -.32), (1.385, .32), (1.35, .32)], (-4.8 + q, y, 2.6), (1, 0, 0), k.accent) for q in (-4.3, 4.5)]
        # firewater deluge: a pipe along the top with ribs that curl round the shell
        line(k, [(-10.4, y, 4.55), (.6, y, 4.55)], .07, 'red', caps=True)
        for x in np.linspace(-9.6, 0, 7): k.torus((x, y, 2.6), (1, 0, 0), 1.62, .04, 'red', seg=36, side=5, arc=(-5, 185)); k.cyl((x, y, 4.2), (x, y, 4.55), .04, 'red', seg=6)
        k.pipe([(.6, y, 4.55), (1.9, y, 4.55), (1.9, y, .15)], .08, 'red', PAINT); k.valve((1.9, y, 1.2), (0, 0, 1), .1, 'red', up=(0, -1, 0))
    k.deck(-10.2, -12.55, .9, -11.55, 4.45, rails='nsw'); k.ladder((1.05, -12.05, .15), 4.3, (1, 0, 0)); [k.beam((x, -12.05, .15), (x, -12.05, 4.2), .2, 'frame') for x in (-9.8, -4.8, .6)]; k.lamps.append(V(-4.8, -12, 6.6))
    line(k, [(4.3, ys[0] - .1, 6.05), (-3.5, ys[0], 6.05), (-3.5, ys[0], 4.25)], .13, 'white'); line(k, [(-2.2, ys[0], 6.05), (-2.2, ys[1], 6.05), (-3.5, ys[1], 6.05), (-3.5, ys[1], 4.25)], .13, 'white'); post(k, 2.3, ys[0], 5.92, 'y'); [k.valve((-3.5, y, 5.1), (0, 0, 1), .12, up=(0, 1 if y > -12 else -1, 0)) for y in ys]


def build(lod):
    k = bright_steel(site(lod, 3, 4)); k.accent = 'red'; towers(k); front(k); bullets(k); building(k, -7.6, 11.6, 5., 3.2, 2.7); k.tag = 'site'
    drain(k, -11., -8.35, 1., -8.35); drain(k, 10.9, -15., 10.9, -6.2); hose(k, 2.9, -8.); hose(k, 3.3, 8.4); [stand(k, *p) for p in ((-3.4, -7.9), (3.2, -5.4), (9.6, -8.), (-3.3, 2.4), (3.3, 2.6))]; poles(k, ((-11.2, -15.2), (11.2, -15.2), (11.2, 8.2), (-11.2, 7.6))); monitor(k, 3., -14.8, 140); monitor(k, -11., -6., -20); return k
