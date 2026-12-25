"""Assemblies shared by several units: towers, furnaces, coolers, racks, compressors, buildings.

The camera looks from the south, so ladders, doors, and platforms face south (-90 degrees) by default.
"""
import math
import numpy as np
from kit import Kit, V, polar, unit, PAINT, CLAD, CONCRETE, CASING, HOT, FIRE, GALV, DECK, LAMP

PORT_Z = 2.56


def site(lod, w, h):
    """Start a unit of w x h tiles on its slab."""
    k = Kit(lod); k.tag = 'pad'; k.W, k.H = w * 4., h * 4.; k.pad(w * 8 - .6, h * 8 - .6); return k

def row(k, i): return k.H - 4 - 8 * i

def core(k, r, h, p, hot, cool, lying=False): k.cores.append(dict(r=r, h=h, p=p, hot=hot, cool=cool, lying=lying))

def port(k, side, i, path, r=.26, color='steel', cls=GALV, valve=True):
    """Connection on the west (-1) or east (1) edge at row i, with its line in to `path` (points after the edge)."""
    tag, k.tag = k.tag, 'connections'; y = row(k, i); X = side * (k.W - 1.85); a = V(X, y, PORT_Z); d = V(side, 0, 0)
    k.lathe([(r + .04, 0), (1.0, .75), (1.0, .95), (1.42, .95), (1.42, 1.2), (1.05, 1.2), (1.05, 1.9)], a, d, 'steel', GALV, wear=.3); k.bolts(a + d * 1.2, d, 1.25, 16, .07, .1); k.box((X + side * .8, y, .85), (.3, 1.5, 1.4), 'concrete', CONCRETE)
    k.pipe([a] + [V(*q) for q in path], r, color, cls, bend=r * 2.2)
    if valve: k.valve(a - d * .75, d, r)
    k.tag = tag

def lamps(k, pts): k.lamps += [V(*p) for p in pts]

def poles(k, pts, h=7.):
    k.tag = 'site'
    for x, y in pts: k.lamp(x, y, .15, h, arm=(-np.sign(x), 0))

def monitor(k, x, y, a=-40):
    """Red firewater monitor."""
    k.tag = 'site'; o = polar(1, a); k.cyl((x, y, .15), (x, y, 1.3), .14, 'red'); k.torus((x, y, 1.), (0, 0, 1), .2, .03, 'red', seg=12); p = V(x, y, 1.6) + o * .5; k.tube([(x, y, 1.3), (x, y, 1.55), p + V(0, 0, .3)], .09, 'red', seg=8); k.cyl(p + V(0, 0, .3), p + o * .55 + V(0, 0, .55), .09, 'red', r2=.05)

def reliefs(k, x, y, z, r, angles=(-20, 20)):
    for a in angles: p = V(x, y, z) + polar(r, a); k.cyl(p - V(0, 0, .5), p + V(0, 0, .8), .13, 'steel', GALV); k.lathe([(.2, 0), (.2, .42), (.13, .58), (.13, 1.), (0, 1.05)], p + V(0, 0, .8), (0, 0, 1), 'red'); k.pipe([p + V(0, 0, 1), p + V(0, 0, 1) + polar(1.1, a)], .1, 'steel', GALV)

def tower(k, x, y, secs, decks, skirt=3., color='alu', cls=CLAD, hot='#ff6a2b', cool='#5fb7d6', arc=(-185, 30), top_deck=True, wide=1.3, drops=(), manways=True):
    """Column: skirt, stacked (radius, height) sections, platforms at heights `decks`, ladders, manways, drop lines.

    drops: (angle, radius, from height, to height). Returns the height of the top nozzle."""
    r0 = secs[0][0]; k.skirt(x, y, r0 * .99, skirt); z0 = .75 + skirt; k.shell(x, y, z0, secs, color, cls); H = sum(h for _, h in secs) + sum(abs(a[0] - b[0]) * 1.6 for a, b in zip(secs, secs[1:])); rt = secs[-1][0]; zt = z0 + H + rt * .5
    if k.lod < 2: k.lathe([(a, -b) for a, b in k.head(r0 * .97)[::-1]], (x, y, z0 + .02), (0, 0, 1), color, cls)
    def rad(z):
        q = z0
        for i, (r, h) in enumerate(secs):
            if i: q += abs(secs[i - 1][0] - r) * 1.6
            q += h
            if z <= q: return max(r, secs[max(0, i - 1)][0] if z < q - h else r)
        return rt
    levels = list(decks) + ([zt - rt * .22] if top_deck else [])
    for i, z in enumerate(levels):
        top = top_deck and i == len(levels) - 1; r = rad(z); t = -115 if i % 2 else -65
        k.ring_deck((x, y, z), r + .05, r + wide, -240 if top else arc[0], 120 if top else arc[1] + (i % 2) * 22, brackets=not top)
        if manways and not top: k.manway(V(x, y, z + 1.1) + polar(r, -35), polar(1, -35), min(.45, r * .4))
        lo = levels[i - 1] if i else .3; k.ladder(V(x, y, lo) + polar(max(r, rad(lo) if i else r) + .62, t), z - lo, polar(1, t)); 
        if i % 2 == 0: k.lamps.append(V(x, y - r - wide, z + 2.3))
    for a, r, zf, zl in drops:
        R = rad(zf); Rm = max(rad(q) for q in (zf, zl, (zf + zl) / 2)); o = polar(1, a); p = V(x, y, zf); k.pipe([p + o * R, p + o * (Rm + r + .45), V(x, y, zl) + o * (Rm + r + .45)], r, color, cls, bend=r * 2, flanges=(.02,))
        for h in np.arange(zl + 2.5, zf - 1.5, 5.): k.box(V(x, y, h) + o * (Rm + .25), (.6, .12, .12), 'dark', yaw=a, bevel=0)
    b = V(x, y, z0 + 1) + polar(rad(z0 + 1) + .4, -92); k.cyl(b, b + V(0, 0, 2), .09, 'steel', GALV); k.box(b + V(.16, 0, 1), (.1, .1, 1.5), 'dark')
    core(k, max(r for r, _ in secs) * .86, H * .94, (x, y, z0 + H / 2), hot, cool); return zt

def vapour(k, x, y, zt, r, pts, up=1.6, **kw):
    """Overhead line leaving the top of a tower."""
    k.pipe([(x, y, zt - .25), (x, y, zt + up)] + [tuple(p) for p in pts], r, bend=r * 1.9, flanges=(.015,), **kw)

def stack(k, x, y, z0, z1, r, bands=True, deck=None, color='steel'):
    n = [40, 18, 11][k.lod]; k.cyl((x, y, z0), (x, y, z1), r, color, HOT, r2=r * .87, step=1.3, seg=n, caps=False); rt = r * .87; k.lathe([(rt, -.05), (rt + .1, -.05), (rt + .1, .4), (rt * .86, .4), (rt * .86, -1.8)], (x, y, z1 - .3), (0, 0, 1), 'dark', HOT, seg=n); k.disc((x, y, z1 - 1.6), (0, 0, 1), rt * .9, 'black')
    for z in np.arange(z0 + 3.5, z1 - 4, 4.): k.lathe([(rt, -.1), (r + .16, -.1), (r + .16, .1), (rt, .1)], (x, y, z), (0, 0, 1), 'dark', HOT)
    if bands:
        for i, c in enumerate(('red', 'white', 'red')): q = rt + .05 + (r - rt) * (1.7 + i) / (z1 - z0); k.lathe([(q - .03, -.5), (q, -.5), (q, .5), (q - .03, .5)], (x, y, z1 - 1.2 - i), (0, 0, 1), c)
    if deck: k.ring_deck((x, y, deck), r + .03, r + 1.1, 0, 360, gaps=((-108, -72),)); k.ladder((x, y - r - .55, z0), deck - z0, (0, -1, 0)); k.lamps.append(V(x, y - r - .8, deck + 2))
    k.stacks.append(V(x, y, z1 + .2))

def box_heater(k, x, y, w, d, h, zs, conv=3., legs=2.3, front=True):
    """Cabin furnace: ribbed casing on legs, burners, sloped arch, convection bank, stack to height zs."""
    z0, z1 = legs, legs + h; cw = w * .4; cz = z1 + (w - cw) * .32; nl = max(2, round(d / 3.6)); ny = max(2, round(d / 1.5)); nx = max(2, round(w / 1.6))
    for sx in (-1, 1):
        for i in range(nl + 1): k.box((x + sx * (w / 2 - .3), y - d / 2 + .35 + i * (d - .7) / nl, legs / 2 + .1), (.5, .5, legs), 'concrete', CONCRETE)
    k.box((x, y, (z0 + z1) / 2), (w, d, h), 'casing', CASING, bevel=.05, grid=.9)
    for i in range(ny + 1): yy = y - d / 2 + d * i / ny; [k.beam((x + s * (w / 2 + .09), yy, z0), (x + s * (w / 2 + .09), yy, z1), .2, 'frame', up=(0, 1, 0)) for s in (-1, 1)]
    for i in range(nx + 1): xx = x - w / 2 + w * i / nx; [k.beam((xx, y + s * (d / 2 + .09), z0), (xx, y + s * (d / 2 + .09), z1), .2, 'frame', up=(1, 0, 0)) for s in (-1, 1)]
    for z in np.linspace(z0, z1, 3 if h < 7 else 4):
        for s in (-1, 1): k.beam((x - w / 2 - .1, y + s * (d / 2 + .1), z), (x + w / 2 + .1, y + s * (d / 2 + .1), z), .18, 'frame'); k.beam((x + s * (w / 2 + .1), y - d / 2, z), (x + s * (w / 2 + .1), y + d / 2, z), .18, 'frame')
    m = [8, 4, 2][k.lod]
    for s in (-1, 1):
        a, b = V(x + s * w / 2, 0, z1), V(x + s * cw / 2, 0, cz); n = unit(V(s * (cz - z1), 0, (w - cw) / 2)); P, UV, F = [], [], []
        for i, yy in enumerate(np.linspace(y - d / 2, y + d / 2, m + 1)):
            for j in range(4): q = a + (b - a) * j / 3; P.append((q[0], yy, q[2])); UV.append((yy + 30, j))
            if i: o = (i - 1) * 4; F += [t for j in range(3) for t in ((o + j, o + j + 1, o + j + 5), (o + j, o + j + 5, o + j + 4))]
        k.add(P, [n] * len(P), UV, F, 'casing', CASING); Y = y + s * d / 2; k.add([(x - w / 2, Y, z1), (x + w / 2, Y, z1), (x + cw / 2, Y, cz), (x - cw / 2, Y, cz)], [(0, s, 0)] * 4, [(0, 0), (w, 0), (w * .7, 2), (w * .3, 2)], [(0, 1, 2), (0, 2, 3)], 'casing', CASING)
        for i in range(0, ny + 1, 2): yy = y - d / 2 + d * i / ny; k.beam((a[0], yy, z1 + .08), (b[0], yy, cz + .08), .14, 'frame', up=(0, 1, 0))
    ct = cz + conv; k.box((x, y, (cz + ct) / 2), (cw, d - 1, conv), 'casing', CASING, grid=.9); k.box((x, y, ct + .08), (cw + .3, d - .8, .18), 'frame')
    for s in (-1, 1):
        for rr in range(max(2, int(conv / .75))):
            for c in range(max(2, int(cw / .75))): k.torus((x - cw / 2 + .5 + c * .7, y + s * (d / 2 - .45), cz + .5 + rr * .7), (0, 1, 0), .24, .09, 'rust', HOT, seg=9)
    R = min(cw * .36, 1.1); k.lathe([(R * 1.6, 0), (R, 1.4), (R, 1.8)], (x, y, ct), (0, 0, 1), 'casing', CASING, seg=[32, 16, 11][k.lod]); stack(k, x, y, ct + 1.7, zs, R, deck=ct + (zs - ct) * .5)
    nb = max(2, round(d / 2.2))
    for i in range(nb):
        for s in (-1, 1): q = V(x + s * w * .22, y - d / 2 + d * (i + .5) / nb, z0); k.lathe([(.5, 0), (.5, -.65), (.36, -.8), (.36, -1.1), (0, -1.1)], q, (0, 0, 1), 'dark'); k.disc(q - V(0, 0, 1.11), (0, 0, -1), .26, 'fire', FIRE); yd = q[1]; z = z0 + h * .3; e = V(x + s * (w / 2 + .03), yd, z); k.box(e, (.1, .46, .58), 'dark'); k.box(e + V(s * .055, 0, 0), (.02, .22, .28), 'fire', FIRE, bevel=0)
    for i in range(nx - 1): e = V(x - w / 2 + w * (i + 1.5) / nx, y - d / 2 - .03, z0 + h * .3); k.box(e, (.46, .1, .58), 'dark'); k.box(e + V(0, -.055, 0), (.22, .02, .28), 'fire', FIRE, bevel=0)
    for s in (-1, 1): k.pipe([(x + s * w * .42, y - d / 2 + .3, 1.1), (x + s * w * .42, y + d / 2 - .3, 1.1)], .12, 'orange', PAINT)
    if front:
        zp = z0 + h * .52; k.deck(x - w / 2 - .1, y - d / 2 - 1.35, x + w / 2 + .1, y - d / 2 - .22, zp, rails='swe'); k.ladder((x + w / 2 - .6, y - d / 2 - 1.75, .15), zp - .15, (0, -1, 0)); [k.beam((xx, y - d / 2 - 1.25, .15), (xx, y - d / 2 - 1.25, zp - .1), .2, 'frame') for xx in (x - w / 2 + .1, x + w / 2 - .1)]; k.lamps.append(V(x, y - d / 2 - 1.1, zp + 2.3))
    core(k, min(w, d) * .38, h * .9, (x, y, z0 + h / 2), '#ffd24a', '#ff5a1f'); return cz

def can_heater(k, x, y, r, h, zs, legs=2.3):
    """Vertical cylindrical furnace."""
    z0, z1 = legs, legs + h; n = max(6, round(r * 4))
    for i in range(n): p = V(x, y, 0) + polar(r * .92, 360 * i / n); k.box(p + V(0, 0, legs / 2 + .1), (.42, .42, legs), 'concrete', CONCRETE, yaw=360 * i / n)
    m = max(2, round(h / 1.4)); cr = r * .5; k.lathe([(0, 0), (r, 0)] + [(r, h * i / m) for i in range(1, m + 1)] + [(cr, h + r * .45), (cr, h + r * .45 + 2.6), (r * .28, h + r * .45 + 3.6)], (x, y, z0), (0, 0, 1), 'casing', CASING)
    if k.lod < 2:
        for i in range(n * 2): a = 180 * i / n; p = V(x, y, z0) + polar(r + .07, a); k.beam(p, p + V(0, 0, h), .16, 'frame', up=polar(1, a))
    for z in np.linspace(z0 + .1, z1, 4): k.lathe([(r, -.09), (r + .2, -.09), (r + .2, .09), (r, .09)], (x, y, z), (0, 0, 1), 'frame')
    for i in range(6): p = V(x, y, z0) + polar(r * .55, 60 * i); k.lathe([(.45, 0), (.45, -.6), (.34, -.75), (.34, -1.05), (0, -1.05)], p, (0, 0, 1), 'dark'); k.disc(p - V(0, 0, 1.06), (0, 0, -1), .25, 'fire', FIRE); a = 60 * i + 30; e = V(x, y, z0 + h * .28) + polar(r + .02, a); k.box(e, (.12, .46, .58), 'dark', yaw=a); k.box(e + polar(.065, a), (.02, .22, .28), 'fire', FIRE, bevel=0, yaw=a)
    k.torus((x, y, 1.1), (0, 0, 1), r * .8, .1, 'orange', side=6); zp = z0 + h * .5; k.ring_deck((x, y, zp), r + .22, r + 1.4, -190, 10); k.ladder(V(x, y, .15) + polar(r + .9, -70), zp - .15, polar(1, -70)); k.ring_deck((x, y, z1 + .1), r * .8, r + 1.1, -170, -10, brackets=False); k.ladder(V(x, y, zp) + polar(r + .75, -120), z1 - zp, polar(1, -120)); k.lamps.append(V(x, y - r - 1.2, zp + 2.3))
    zt = z1 + r * .45 + 3.5; stack(k, x, y, zt, zs, r * .28, deck=None); core(k, r * .8, h * .9, (x, y, z0 + h / 2), '#ffd24a', '#ff5a1f'); return zt

def coolers(k, x, y, n, w=5., l=8., z=7.6, fans=2, walk=True, lines=True):
    """Row of n air-cooler bays on steelwork, centred on x, y."""
    xs = [x + (i - n / 2) * w for i in range(n + 1)]; ya, yb = y - l * .44, y + l * .44
    for q in xs:
        for yy in (ya, yb): k.beam((q, yy, .15), (q, yy, z), .32, 'frame'); k.box((q, yy, .3), (.7, .7, .32), 'concrete', CONCRETE)
        k.beam((q, ya, z - .2), (q, yb, z - .2), .34, 'frame'); k.beam((q, ya, z * .55), (q, yb, z * .55), .26, 'frame')
    for yy in (ya, yb): k.beam((xs[0], yy, z - .2), (xs[-1], yy, z - .2), .34, 'frame'); k.beam((xs[0], yy, z * .55), (xs[-1], yy, z * .55), .26, 'frame')
    for s in (0, 1): k.beam((xs[0], (ya, yb)[s], .3), (xs[0], (yb, ya)[s], z * .53), .14, 'frame', 'L'); k.beam((xs[0], ya, (.3, z * .53)[s]), (xs[1], ya, (z * .53, .3)[s]), .14, 'frame', 'L')
    for i in range(n): k.fan_bay(x + (i - (n - 1) / 2) * w, y, z, w - .15, l, fans=fans)
    if walk: k.deck(xs[0] - .2, y - l / 2 - 1.4, xs[-1] + .2, y - l / 2 - .05, z, rails='swe'); k.ladder((xs[-1] - .5, y - l / 2 - 1.75, .15), z - .15, (0, -1, 0)); [k.beam((q, y - l / 2 - 1.3, .15), (q, y - l / 2 - 1.3, z - .2), .2, 'frame') for q in xs]; k.lamps.append(V(x, y - l / 2 - 1, z + 2.3))
    if lines: k.pipe([(xs[0] - .2, y - l / 2 + .3, z + 2), (xs[-1] + .2, y - l / 2 + .3, z + 2)], .36, caps=True); [k.pipe([(x + (i - (n - 1) / 2) * w - w * .25, y - l / 2 + .3, z + 2), (x + (i - (n - 1) / 2) * w - w * .25, y - l / 2 + .3, z + .7)], .17) for i in range(n)]
    return V(x, y - l / 2 + .3, z + 2)

def raised_drum(k, x, y, z, l, r, color='alu', cls=CLAD, hot='#e8d06a', cool='#9fd6f0', rails='swe'):
    """Lying vessel along x on a steel frame, with a walkway in front."""
    zf = z - r - .75; k.drum((x, y, z), l, r, color, cls, z0=zf)
    for q in (x - l * .36, x + l * .36):
        for yy in (y - r, y + r): k.beam((q, yy, .15), (q, yy, zf - .1), .3, 'frame'); k.box((q, yy, .3), (.65, .65, .32), 'concrete', CONCRETE)
        k.beam((q, y - r, zf - .16), (q, y + r, zf - .16), .3, 'frame')
    for yy in (y - r, y + r): k.beam((x - l / 2, yy, zf - .16), (x + l / 2, yy, zf - .16), .3, 'frame')
    k.deck(x - l / 2, y - r - 1.3, x + l / 2, y - r + .1, zf, rails=rails); k.ladder((x + l / 2 - .7, y - r - 1.65, .15), zf - .15, (0, -1, 0)); reliefs(k, x + l * .2, y, z + r, .01, (0,)); k.manway((x - l / 2 + .05, y, z), (-1, 0, 0), min(.42, r * .5)); core(k, r * .86, l * .9, (x, y, z), hot, cool, True); k.lamps.append(V(x, y - r - 1.1, z + 1.8))

def ground_drum(k, x, y, l, r, color='alu', cls=CLAD, hot='#e8d06a', cool='#9fd6f0', z=None):
    z = z or r + 1.1; k.drum((x, y, z), l, r, color, cls); k.manway((x - l / 2 + .05, y, z), (-1, 0, 0), min(.42, r * .5)); reliefs(k, x + l * .22, y, z + r, .01, (0,)); [k.nozzle((x + q * l, y, z + r * .95), (0, 0, 1), .16, .4) for q in (-.25, 0)]; core(k, r * .86, l * .9, (x, y, z), hot, cool, True)

def kettle(k, x, y, l=5., r=.75, yaw=0., color='alu'):
    """Reboiler: tapered shell with a bolted channel."""
    d = polar(1, yaw); c = V(x, y, r + 1.2); h = l / 2; k.lathe([(0, -h - r * .4)] + [(a, -h - b) for a, b in k.head(r, .4)[::-1][1:]] + [(r, h * .25), (r * .66, h * .55), (r * .66, h * .75)], c, d, color, CLAD if color == 'alu' else PAINT); k.flange(c + d * h * .78, d, r * .66, 'green', PAINT); k.cyl(c + d * h * .8, c + d * h, r * .68, 'green', caps=False); k.flange(c + d * h, d, r * .66, 'green', PAINT, blind=True)
    for q in (-.6, .3): p = c + d * h * q; k.box((p[0], p[1], .15 + (r * .4 + .8) / 2), (.4, r * 1.7, r * .4 + .8), 'concrete', CONCRETE, yaw=yaw)

def rack(k, x0, x1, y, w=3., z=5., rows=((.28, 'alu', CLAD), (.18, 'steel', GALV), (.24, 'alu', CLAD), (.16, 'green', PAINT)), two=True, bay=5.5):
    """East-west pipe rack."""
    k.tag = 'pipe rack'; n = max(1, round((x1 - x0) / bay)); xs = np.linspace(x0, x1, n + 1); ya, yb = y - w / 2, y + w / 2; zs = (z, z + 1.8) if two else (z,)
    for q in xs:
        for yy in (ya, yb): k.beam((q, yy, .15), (q, yy, zs[-1] + .15), .3, 'frame'); k.box((q, yy, .3), (.65, .65, .32), 'concrete', CONCRETE)
        for zz in zs: k.beam((q, ya, zz), (q, yb, zz), .28, 'frame')
    for yy in (ya, yb): [k.beam((x0, yy, zz), (x1, yy, zz), .24, 'frame') for zz in zs]
    for j, zz in enumerate(zs):
        rs = rows if not j else rows[::-1][:3]
        for i, (r, c, s) in enumerate(rs): yy = ya + w * (i + .7) / (len(rs) + .4); k.pipe([(x0 - .5, yy, zz + .17 + r), (x1 + .5, yy, zz + .17 + r)], r, c, s, flanges=(.31,), caps=True); [k.shoe((q, yy, zz + .17 + r), r) for q in xs]
    k.lamps += [V(q, ya - .4, z + 1.2) for q in xs[1::3]]

def pumps(k, xs, y, colors=('blue', 'green'), s=.95, header=True, yaw=90.):
    k.tag = 'pumps'
    for i, x in enumerate(xs): k.pump(x, y, yaw, s, colors[i % len(colors)], lift=1.7)
    if header and len(xs) > 1: sy = 1 if yaw > 0 else -1; k.pipe([(xs[0] - .8, y + sy * 1.83 * s, 2.35), (xs[-1] + .8, y + sy * 1.83 * s, 2.35)], .19, 'steel', GALV, caps=True); k.pipe([(xs[0] - .8, y + sy * .83 * s, 2.45), (xs[-1] + .8, y + sy * .83 * s, 2.45)], .17, caps=True)

def exchangers(k, xs, y, l=6.5, r=.65, colors=('green', 'casing'), stack=True, yaw=-90):
    k.tag = 'exchangers'
    for i, x in enumerate(xs):
        c = colors[i % len(colors)]; k.exchanger((x, y, r + 1.25), l, r, yaw, c); d = polar(1, yaw); f = V(x, y, 0) + d * l * .37; b = V(x, y, 0) - d * l * .37; zt = r + 1.25
        if stack: zt += r * 2.9; k.exchanger((x, y, zt), l, r, yaw, c, stack=True)
        k.pipe([f + V(0, 0, zt + r * 1.5), f + V(0, 0, zt + r * 2.6), f + V(r * 1.65, 0, zt + r * 2.6), f + V(r * 1.65, 0, .9), b + V(r * 1.65, 0, .9)], r * .26, bend=.35, flanges=(.25,)); k.valve(f + V(r * 1.65, 0, 2.6), (0, 0, 1), r * .26, up=d); k.pipe([b + V(0, 0, zt + r * 1.4), b + V(0, 0, zt + r * 2.6), b + V(0, 0, zt + r * 2.6) - d * 1.4], r * .28, bend=.35)

def controls(k, pts, l=3.2):
    """Control-valve stations along x, each with its bypass."""
    k.tag = 'control stations'
    for x, y in pts: a, b = x - l / 2, x + l / 2; k.pipe([(a, y, 2.7), (a, y, 1.05), (b, y, 1.05), (b, y, 2.7)], .14, 'steel', GALV, bend=.28); k.control_valve((x, y, 1.05), (1, 0, 0), .14); [k.valve((q, y, 1.05), (1, 0, 0), .13) for q in (x - l * .27, x + l * .27)]; k.pipe([(a + .3, y, 1.05), (a + .3, y, 1.8), (b - .3, y, 1.8), (b - .3, y, 1.05)], .1, 'steel', GALV, bend=.22); [k.beam((q, y, .15), (q, y, 1), .1, 'dark', 'L') for q in (a + .5, b - .5)]

def building(k, x, y, w, d, h, roof='blue', wall='white', door=True):
    """Site hut with door, windows, gutter, and rooftop air conditioning."""
    k.tag = 'building'; c = V(x, y, .15 + h / 2); k.box(c, (w, d, h), wall, bevel=.04, grid=1.5); k.box((x, y, .15 + h + .08), (w + .4, d + .4, .18), roof, grid=2.); k.box((x, y, .15 + h + .2), (w + .1, d + .1, .1), roof)
    if door: k.box((x + w * .28, y - d / 2 - .03, 1.2), (.95, .08, 2.1), 'frame'); k.box((x + w * .28, y - d / 2 - .5, .22), (1.3, .9, .14), 'concrete', CONCRETE); k.box((x + w * .28, y - d / 2 - .45, 2.5), (1.4, .9, .08), roof)
    n = max(1, int(w * .5 / 1.5))
    for i in range(n): q = V(x - w * .32 + i * 1.5, y - d / 2 - .02, 1.75); k.box(q, (1.1, .07, .9), 'galv', GALV); k.box(q - V(0, .03, 0), (.95, .04, .75), 'black')
    q = V(x - w * .2, y + d * .12, .15 + h + .6); k.box(q, (1.3, 1., .75), 'galv', GALV); k.cyl(q + V(0, 0, .37), q + V(0, 0, .45), .36, 'dark'); k.pipe([(x + w * .3, y + d * .25, .15 + h), (x + w * .3, y + d * .25, h + 1.1)], .1, 'steel', GALV, caps=True); k.lamps.append(V(x + w * .28, y - d / 2 - .8, 2.6))

def compressor(k, x, y, w=8.5, d=6., roof=True, color='blue'):
    """Motor, gearbox, and barrel compressor on a block, under an open-sided shelter whose roof covers only the back half."""
    k.tag = 'compressor'; k.box((x, y - .4, .65), (w - 1.4, 2.6, 1.), 'concrete', CONCRETE, bevel=.06, grid=1.5); z = 2.15; Y = y - .4; m = x - w * .27
    k.cyl((m - 1.3, Y, z), (m + 1.1, Y, z), .85, color, step=.4); [k.lathe([(.85, -.04), (.92, -.04), (.92, .04), (.85, .04)], (m - 1.1 + i * .3, Y, z), (1, 0, 0), color) for i in range(8 if k.lod < 2 else 0)]; k.box((m, Y, z + .95), (1.5, 1.1, .5), color); k.box((m, Y, 1.3), (2, 1.5, .4), 'dark'); k.cyl((m + 1.1, Y, z), (m + 2, Y, z), .3, 'orange'); k.box((m + 2.5, Y, z - .1), (1., 1.4, 1.5), 'grey', bevel=.06); k.cyl((m + 3, Y, z), (m + 3.5, Y, z), .26, 'orange')
    c = m + 4.5; k.lathe([(0, -1.05), (.45, -1.05), (.6, -.85), (1., -.8), (1.05, -.5), (.95, -.4), (.95, .4), (1.05, .5), (1., .8), (.6, .85), (.45, 1.05), (0, 1.05)], (c, Y, z), (1, 0, 0), 'green'); k.bolts((c - .8, Y, z), (-1, 0, 0), .8, 12, .05, .1)
    for s in (-.45, .45): k.pipe([(c + s, Y, z + .9), (c + s, Y, z + 2.), (c + s, y + d / 2 + .6, z + 2.), (c + s, y + d / 2 + .6, z + 3)], .3 if s < 0 else .24, bend=.6, flanges=(.08,))
    k.box((m, y - d / 2 + .45, .75), (2.4, .7, .9), 'casing'); k.box((m + 2.2, y - d / 2 + .3, 1.05), (.9, .35, 1.6), 'grey')
    if roof:
        for a in (x - w / 2, x + w / 2): k.beam((a, y + .9, .15), (a, y + .9, 5.4), .26, 'frame'); k.beam((a, y + d / 2, .15), (a, y + d / 2, 5.9), .26, 'frame'); k.beam((a, y + .3, 5.4), (a, y + d / 2 + .2, 5.95), .22, 'frame')
        k.box((x, y + d / 4 + .45, 5.8), (w + .6, d / 2 - .1, .1), 'blue', axes=np.array([[1, 0, 0], [0, .985, .17], [0, -.17, .985]]), grid=1.6)
        for i in range(int(w / .55) if not k.lod else 0): k.box((x - w / 2 + i * .55, y + d / 4 + .45, 5.87), (.08, d / 2 - .1, .07), 'blue', axes=np.array([[1, 0, 0], [0, .985, .17], [0, -.17, .985]]), bevel=0)
    k.lamps.append(V(x, y, 4.6))
