"""Shared by the scenery recipes. Same parts kit and metres as the units: x east, y north, z up, front to the south.

Scenery uses a few more surfaces than the units. Keep the numbers in step with src/field/scenery.ts.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import Kit, V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP, FINS
GLASS, SCREEN, LEAF, BARK, CLEAN, ROCK, RUBBER = range(11, 18)
ALL = {}

def asset(w, d, solid=True):
    """Register a recipe. w and d are the ground it needs, in metres."""
    def wrap(f):
        def build(lod):
            k = Kit(lod); f(k); return k
        ALL[f.__name__] = dict(build=build, w=w, d=d, solid=solid); return build
    return wrap

def window(k, c, w, h, face=(0, -1), frame='galv'):
    """Window set in a wall, facing `face`."""
    yaw = math.degrees(math.atan2(face[1], face[0])) + 90; o = V(*face, 0); c = V(*c)
    k.box(c, (w + .16, .1, h + .16), frame, GALV, yaw=yaw); k.box(c + o * .05, (w, .05, h), '#27333b', GLASS, bevel=0, yaw=yaw)
    if k.lod == 0: k.box(c + o * .08, (.05, .04, h), frame, GALV, bevel=0, yaw=yaw)

def slab(k, w, d, t=.15, color='pad'): k.box((0, 0, t / 2 - .02), (w, d, t + .04), color, CONCRETE, bevel=0, grid=2.)

def wheel(k, x, y, r=.38, w=.26, out=1):
    n = [20, 11, 7][k.lod]; k.cyl((x, y - w / 2, r), (x, y + w / 2, r), r, '#1b1c1d', RUBBER, seg=n)
    if k.lod < 2: k.cyl((x, y + out * (w / 2 - .02), r), (x, y + out * (w / 2 + .015), r), r * .58, 'galv', GALV, seg=max(7, n // 2))

def hull(k, rings, color, cls=CLEAN, uvs=1.):
    """Skin over a list of closed cross-sections with equal point counts. Flat shaded."""
    rings = [np.asarray(r, float) for r in rings]; mid = np.mean(np.concatenate(rings), 0)
    for a, b in zip(rings, rings[1:]):
        n = len(a); c = (a.mean(0) + b.mean(0)) / 2
        for i in range(n):
            j = (i + 1) % n; q = [a[i], a[j], b[j], b[i]]; nn = np.cross(q[2] - q[0], q[3] - q[1])
            if np.linalg.norm(nn) < 1e-9: continue
            nn = unit(nn); nn = nn if np.dot(nn, np.mean(q, 0) - c) > 0 else -nn; k.add(q, [nn] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], color, cls)
    for r, o in ((rings[0], rings[1]), (rings[-1], rings[-2])):
        c = r.mean(0); nn = unit(c - o.mean(0)); k.add(np.vstack([r, c]), [nn] * (len(r) + 1), [(0, 0)] * (len(r) + 1), [(i, (i + 1) % len(r), len(r)) for i in range(len(r))], color, cls)

def section(x, hw, z0, z1, ch=.12):
    """Car body cross-section at x, with softened corners."""
    return [(x, -hw + ch, z0), (x, hw - ch, z0), (x, hw, z0 + ch), (x, hw, z1 - ch), (x, hw - ch, z1), (x, -hw + ch, z1), (x, -hw, z1 - ch), (x, -hw, z0 + ch)]

def shed(k, w, d, h, wall='white', roof='blue', rise=1.6, open_front=(), y=0.):
    """Steel building with a ridged roof running east-west. open_front: (x, width, height) door openings."""
    t = .18; hw, hd = w / 2, d / 2; k.box((0, y + hd, h / 2 + .1), (w, t, h), wall, GALV if wall == 'galv' else PAINT, grid=2., bevel=0)
    for s in (-1, 1):
        k.box((s * hw, y, h / 2 + .1), (t, d, h), wall, grid=2., bevel=0)
        k.add([(s * hw, y - hd, h + .1), (s * hw, y + hd, h + .1), (s * hw, y, h + rise)], [(s, 0, 0)] * 3, [(0, 0), (d, 0), (hd, rise)], [(0, 1, 2)], wall); k.add([(s * (hw - .1), y - hd, h + .1), (s * (hw - .1), y + hd, h + .1), (s * (hw - .1), y, h + rise)], [(-s, 0, 0)] * 3, [(0, 0), (d, 0), (hd, rise)], [(0, 1, 2)], wall)
    x = -hw
    for cx, cw, ch in sorted(open_front) + [(hw + 1e3, 2e3, 0)]:
        a = min(cx - cw / 2, hw)
        if a - x > .05: k.box(((x + a) / 2, y - hd, h / 2 + .1), (a - x, t, h), wall, grid=2., bevel=0)
        if ch and h - ch > .1: k.box((cx, y - hd, (h + ch) / 2 + .1), (cw, t, h - ch), wall, grid=2., bevel=0); k.box((cx, y - hd - .12, ch + .3), (cw + .3, .3, .4), 'grey')
        x = cx + cw / 2
    L = math.hypot(hd + .5, rise); ang = math.atan2(rise, hd)
    for s in (-1, 1):
        ax = np.array([[1, 0, 0], [0, math.cos(ang), -s * math.sin(ang)], [0, s * math.sin(ang), math.cos(ang)]]); c = V(0, y + s * (hd + .4) / 2, h + .16 + rise / 2 - .1); k.box(c, (w + .8, L, .1), roof, axes=ax, grid=2.5, bevel=0)
        if k.lod == 0:
            for i in range(int(w / .9)): k.box(c + V(-w / 2 + i * .9 + .2, 0, .07), (.07, L, .06), roof, axes=ax, bevel=0)
    k.box((0, y, h + rise + .12), (w + .8, .5, .1), roof, bevel=0)
