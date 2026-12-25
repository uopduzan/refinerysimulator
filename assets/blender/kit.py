"""Reusable refinery parts, built as plain triangle meshes.

Units are metres: x east, y north, z up. One game tile is 8 m. Every vertex carries what the shader
needs: a base colour, a surface class, an edge-wear amount, and a UV in metres (u around or across,
v along). Ambient occlusion is added later by bake.py.

`lod` 0 is the full model; 1 and 2 use fewer sides and leave out small parts.
"""
import math
import numpy as np

TILE = 8.0
# Surface classes. Keep in step with src/render/hero.ts.
PAINT, CLAD, DECK, CONCRETE, GALV, CASING, HOT, FAN, LAMP, FIRE, FINS = range(11)

C = dict(
    white='#d9d7cf', alu='#c3c6c8', steel='#a3a6a6', dark='#54575a', galv='#a7adb0', rail='#e2ad12', concrete='#a09c92', pad='#8f8c84',
    green='#4d7862', blue='#33658c', red='#a53a2a', grey='#7d8285', casing='#9b958a', black='#26282a', rust='#7a4a30', frame='#6f7f7a', fire='#ff8a2a', lamp='#fff0cf', orange='#c86a24')

def rgb(h):
    h = C.get(h, h).lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def V(*a): return np.array(a, float)
def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v
def basis(d):
    """Two directions square to d."""
    d = unit(np.asarray(d, float)); a = V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0)
    u = unit(np.cross(a, d)); return u, np.cross(d, u)
def polar(r, deg, z=0.): a = math.radians(deg); return V(r * math.cos(a), r * math.sin(a), z)


class Kit:
    def __init__(self, lod=0):
        self.lod = lod; self.P, self.N, self.UV, self.COL, self.SURF, self.F = [], [], [], [], [], []; self.n = 0
        self.stats = {}; self.tag = 'misc'
        self.cores, self.stacks, self.lamps = [], [], []

    # ---- raw geometry -------------------------------------------------
    def add(self, p, n, uv, f, color, cls=PAINT, wear=0.):
        p = np.asarray(p, float).reshape(-1, 3); m = len(p); f = np.asarray(f, int).reshape(-1, 3)
        # Wind every triangle to agree with its normals, so no part can end up inside out.
        n = np.asarray(n, float).reshape(-1, 3); face = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
        area = np.linalg.norm(face, axis=1); flip = np.einsum('ij,ij->i', face, n[f].sum(1)) < 0; f = f.copy(); f[flip] = f[flip][:, ::-1]; f = f[area > 1e-9]
        self.P.append(p); self.N.append(n); self.UV.append(np.asarray(uv, float).reshape(-1, 2))
        self.COL.append(np.tile(rgb(color), (m, 1))); w = np.broadcast_to(np.asarray(wear, float), (m,))
        self.SURF.append(np.stack([np.full(m, cls), w], 1)); self.F.append(f + self.n); self.n += m
        self.stats[self.tag] = self.stats.get(self.tag, 0) + len(f)

    def seg(self, r, lo=6, hi=72):
        """Sides for a round part: more for bigger radii, fewer at lower detail."""
        k = 8.1 * math.sqrt(r * 2.2) + 3; lo = max(lo, [22, 16, 11][self.lod]) if r > 1 else lo
        return int(max([lo, max(4, lo - 2), lo if r > 1 else 3][self.lod], min(hi, k * [1, .52, .24][self.lod])))

    # ---- basic shapes -------------------------------------------------
    def box(self, c, s, color, cls=PAINT, bevel=.03, yaw=0., grid=0., axes=None):
        """Box centred at c. Bevelled at full detail. `grid` splits big faces so shading has somewhere to live."""
        c = np.asarray(c, float); h = np.asarray(s, float) / 2; b = min(bevel, h.min() * .5) if self.lod == 0 and h.min() > .13 else 0.
        a = math.radians(yaw); M = np.asarray(axes) if axes is not None else np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1.]])
        P, N, UV, F, W = [], [], [], [], []
        def quad(p, n, uv, w):
            k = len(P); P.extend(p); N.extend([n] * len(p) if np.ndim(n) == 1 else n); UV.extend(uv); W.extend([w] * len(p)); F.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)] if len(p) == 4 else [(k, k + 1, k + 2)])
        for ax in range(3):
            i, j = (ax + 1) % 3, (ax + 2) % 3
            if ax == 0: i, j = 1, 2
            if ax == 1: i, j = 0, 2
            if ax == 2: i, j = 0, 1
            for sg in (-1, 1):
                n = np.zeros(3); n[ax] = sg; g = grid * [1, 2, 4][self.lod]; ni = max(1, round(2 * h[i] / g)) if grid else 1; nj = max(1, round(2 * h[j] / g)) if grid else 1
                us = np.linspace(-h[i] + b, h[i] - b, ni + 1); vs = np.linspace(-h[j] + b, h[j] - b, nj + 1); k = len(P)
                for v in vs:
                    for u in us:
                        q = np.zeros(3); q[ax] = sg * h[ax]; q[i] = u; q[j] = v; P.append(q); N.append(n); UV.append((u + h[i], v + h[j])); W.append(0.)
                for y in range(nj):
                    for x in range(ni): o = k + y * (ni + 1) + x; F.extend([(o, o + 1, o + ni + 2), (o, o + ni + 2, o + ni + 1)])
        if b:
            for ax in range(3):  # twelve edge strips, tagged as worn
                i, j = [(1, 2), (0, 2), (0, 1)][ax]
                for si in (-1, 1):
                    for sj in (-1, 1):
                        pts, ns = [], []
                        for t, e in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                            q = np.zeros(3); q[ax] = t * (h[ax] - b); q[i] = si * (h[i] - b * e); q[j] = sj * (h[j] - b * (1 - e)); n = np.zeros(3); n[i if e == 0 else j] = si if e == 0 else sj; pts.append(q); ns.append(n)
                        quad(pts, ns, [(0, 0), (1, 0), (1, .1), (0, .1)], 1.)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        g = V(sx, sy, sz); quad([g * (h - V(0, b, b)), g * (h - V(b, 0, b)), g * (h - V(b, b, 0))], [V(sx, 0, 0), V(0, sy, 0), V(0, 0, sz)], [(0, 0)] * 3, 1.)
        self.add(np.array(P) @ M + c, np.array(N) @ M, UV, F, color, cls, W)

    def lathe(self, prof, origin, axis, color, cls=PAINT, seg=None, wear=0., crease=32., arc=(0, 360)):
        """Spin a profile of (radius, height) around an axis. Sharp corners split; gentle ones stay smooth."""
        prof = [np.asarray(q, float) for q in prof]; prof = [prof[0]] + [b for a, b in zip(prof, prof[1:]) if np.linalg.norm(b - a) > 1e-6]; o = np.asarray(origin, float); d = unit(np.asarray(axis, float)); u, w = basis(d)
        if abs(d[2]) > .999: u, w = V(1, 0, 0), V(0, 1, 0) * np.sign(d[2])
        sg = seg or self.seg(max(q[0] for q in prof)); t = np.radians(np.linspace(arc[0], arc[1], sg + 1)); ring = np.outer(np.cos(t), u) + np.outer(np.sin(t), w); R = max(q[0] for q in prof)
        dirs = [unit(prof[i + 1] - prof[i]) for i in range(len(prof) - 1)]; nrm = [V(e[1], -e[0]) for e in dirs]
        P, N, UV, F, W = [], [], [], [], []; L = 0.; prev = None; k = 0
        def emit(q, n, l):
            nonlocal k
            P.append(o + ring * q[0] + d * q[1]); nn = ring * n[0] + d * n[1]; N.append(nn / np.linalg.norm(nn, axis=1)[:, None]); UV.append(np.stack([t * R, np.full(sg + 1, l)], 1)); k += sg + 1; return k - sg - 1
        for i, e in enumerate(dirs):
            soft = lambda a, b: math.degrees(math.acos(max(-1, min(1, float(a @ b))))) < crease
            n0 = unit(nrm[i] + nrm[i - 1]) if i and soft(dirs[i], dirs[i - 1]) else nrm[i]; n1 = unit(nrm[i] + nrm[i + 1]) if i + 1 < len(dirs) and soft(dirs[i], dirs[i + 1]) else nrm[i]
            a = prev if prev is not None and i and soft(dirs[i], dirs[i - 1]) else emit(prof[i], n0, L); L += float(np.linalg.norm(prof[i + 1] - prof[i])); b = emit(prof[i + 1], n1, L); prev = b
            x = np.arange(sg); 
            if prof[i][0] > 1e-6: F.append(np.stack([a + x, a + x + 1, b + x + 1], 1))
            if prof[i + 1][0] > 1e-6: F.append(np.stack([a + x, b + x + 1, b + x], 1))
        self.add(np.concatenate(P), np.concatenate(N), np.concatenate(UV), np.concatenate(F), color, cls, wear)

    def cyl(self, a, b, r, color, cls=PAINT, r2=None, seg=None, caps=True, step=0., wear=0.):
        """Cylinder from a to b, split lengthwise every `step` metres."""
        a, b = np.asarray(a, float), np.asarray(b, float); h = float(np.linalg.norm(b - a)); r2 = r if r2 is None else r2
        k = max(1, round(h / (step * [1, 2, 4][self.lod]))) if step else 1; body = [(r + (r2 - r) * i / k, h * i / k) for i in range(k + 1)]
        self.lathe(([(0, 0)] if caps else []) + body + ([(0, h)] if caps else []), a, b - a, color, cls, seg, wear)

    def tube(self, pts, r, color, cls=PAINT, bend=None, seg=None, step=0., wear=0., caps=False):
        """Pipe along a path, with real elbows at the corners."""
        pts = [np.asarray(p, float) for p in pts]; bend = bend if bend is not None else r * 3; path = [pts[0]]
        for i in range(1, len(pts) - 1):
            a, p, b = pts[i - 1], pts[i], pts[i + 1]; d0, d1 = unit(p - a), unit(b - p); ang = math.acos(max(-1, min(1, float(d0 @ d1))))
            if ang < .02: continue
            t = min(bend * math.tan(ang / 2), np.linalg.norm(p - a) * .49, np.linalg.norm(b - p) * .49); R = t / math.tan(ang / 2); s = p - d0 * t; ctr = s + unit(d1 - d0 * float(d0 @ d1)) * R; x0 = s - ctr; m = max(1, math.ceil(ang / math.radians([20, 45, 91][self.lod])))
            for j in range(m + 1): th = ang * j / m; path.append(ctr + x0 * math.cos(th) + d0 * R * math.sin(th))
        path.append(pts[-1])
        if step and self.lod < 2:
            q = [path[0]]
            for a, b in zip(path, path[1:]): k = max(1, round(np.linalg.norm(b - a) / (step * (1 + self.lod)))); q += [a + (b - a) * j / k for j in range(1, k + 1)]
            path = q
        path = [path[0]] + [b for a, b in zip(path, path[1:]) if np.linalg.norm(b - a) > 1e-4]
        sg = seg if seg and self.lod == 0 else (max(3, (seg or 99) - 2 * self.lod) if seg else self.seg(r)); T = [unit(b - a) for a, b in zip(path, path[1:])]; tan = [T[0]] + [unit(a + b) for a, b in zip(T, T[1:])] + [T[-1]]; u, _ = basis(tan[0]); P, N, UV, F = [], [], [], []; L = 0.; t = np.linspace(0, 2 * math.pi, sg + 1)
        for i, p in enumerate(path):
            u = unit(u - tan[i] * float(u @ tan[i])); w = np.cross(tan[i], u); ring = np.outer(np.cos(t), u) + np.outer(np.sin(t), w)
            if i: L += float(np.linalg.norm(p - path[i - 1]))
            P.append(p + ring * r); N.append(ring); UV.append(np.stack([t * r, np.full(sg + 1, L)], 1))
            if i: x = np.arange(sg); a, b = (i - 1) * (sg + 1), i * (sg + 1); F += [np.stack([a + x, a + x + 1, b + x + 1], 1), np.stack([a + x, b + x + 1, b + x], 1)]
        self.add(np.concatenate(P), np.concatenate(N), np.concatenate(UV), np.concatenate(F), color, cls, wear)
        if caps: self.disc(path[0], -tan[0], r, color, cls, sg); self.disc(path[-1], tan[-1], r, color, cls, sg)

    def disc(self, c, axis, r, color, cls=PAINT, seg=None): self.lathe([(r, 0), (0, 0)], c, axis, color, cls, seg)

    def torus(self, c, axis, R, r, color, cls=PAINT, seg=None, side=5, arc=(0, 360), wear=0.):
        side = max(3, side - 2 * self.lod)
        if self.lod == 2 and R < .4: return
        sg = seg or self.seg(R, 8); u, w = basis(axis); d = unit(np.asarray(axis, float))
        if abs(d[2]) > .999: u, w = V(1, 0, 0), V(0, 1, 0)
        a = np.radians(np.linspace(*arc, max(2, round(sg * (arc[1] - arc[0]) / 360)) + 1)); b = np.linspace(0, 2 * math.pi, side + 1); rad = np.outer(np.cos(a), u) + np.outer(np.sin(a), w)
        n = rad[:, None] * np.cos(b)[None, :, None] + d * np.sin(b)[None, :, None]; p = np.asarray(c, float) + rad[:, None] * R + n * r; m = side + 1; F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1) for i in range(len(a) - 1) for j in range(side)] + [(i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(a) - 1) for j in range(side)]
        uv = np.stack(np.broadcast_arrays((a * R)[:, None], (b * r)[None]), -1); self.add(p, n, uv, F, color, cls, wear)

    def beam(self, a, b, size=.3, color='frame', kind='H', up=(0, 0, 1), cls=PAINT):
        """Rolled steel section: H beam, or L angle."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); up = np.asarray(up, float); up = up if abs(float(d @ unit(up))) < .95 else V(0, 1, 0); s = unit(np.cross(d, up)); v = np.cross(s, d); L = float(np.linalg.norm(b - a)); h = size / 2; f = size * .1; w = size * .08
        if self.lod == 2 or (kind == 'L' and self.lod): poly = [(-h, -h), (h, -h), (h, h), (-h, h)]
        elif kind == 'L': poly = [(-h, -h), (h, -h), (h, -h + 2 * f), (-h + 2 * f, -h + 2 * f), (-h + 2 * f, h), (-h, h)]
        else: poly = [(-h, -h), (h, -h), (h, -h + f), (w, -h + f), (w, h - f), (h, h - f), (h, h), (-h, h), (-h, h - f), (-w, h - f), (-w, -h + f), (-h, -h + f)]
        P, N, UV, F = [], [], [], []; k = len(poly); step = max(1, round(L / 9)) if self.lod == 0 else 1
        for i in range(k):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % k]; n = unit(s * (y1 - y0) - v * (x1 - x0)); o = len(P)
            for j in range(step + 1): q = a + d * L * j / step; P += [q + s * x0 + v * y0, q + s * x1 + v * y1]; N += [n, n]; UV += [(0, L * j / step), (math.hypot(x1 - x0, y1 - y0), L * j / step)]
            for j in range(step): m = o + 2 * j; F += [(m, m + 1, m + 3), (m, m + 3, m + 2)]
        for q, sg in ((a, -1), (b, 1)) if kind != 'L' else ():  # end caps; angles are always butted against something
            rects = [(-h, -h, h, h)] if len(poly) == 4 else ([(-h, -h, h, -h + 2 * f), (-h, -h + 2 * f, -h + 2 * f, h)] if kind == 'L' else [(-h, -h, h, -h + f), (-h, h - f, h, h), (-w, -h + f, w, h - f)])
            for x0, y0, x1, y1 in rects: o = len(P); P += [q + s * x + v * y for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; N += [d * sg] * 4; UV += [(0, 0)] * 4; F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        self.add(P, N, UV, F, color, cls)

    def bolts(self, c, axis, R, n, r=.045, h=.09, color='galv'):
        if self.lod: return
        u, w = basis(axis); d = unit(np.asarray(axis, float)); c = np.asarray(c, float)
        for i in range(n): t = 2 * math.pi * (i + .5) / n; p = c + (u * math.cos(t) + w * math.sin(t)) * R; self.lathe([(r, 0), (r, h), (0, h)], p, d, color, GALV, 5)

    # ---- piping ------------------------------------------------------------
    def flange(self, c, axis, r, color='steel', cls=GALV, blind=False):
        """A bolted pair of flanges centred at c."""
        d = unit(np.asarray(axis, float)); c = np.asarray(c, float); R = r * 1.55 + .05; t = max(.05, r * .28)
        if self.lod == 2 and r < .25: return
        for s in (-1, 1):
            if self.lod and s == 1: continue
            if self.lod: self.lathe([(r, 0), (R, 0), (R, t * 2), (r, t * 2)], c - d * t, d, color, cls, wear=.4); continue
            # Only the outer face and rim: the mating faces are never seen.
            self.lathe([(R, 0), (R, t * .9), (0 if blind and s == 1 else r, t * .9)], c + d * s * t * .1, d * s, color, cls, wear=.4)
        n = max(4, min(16, int(R * 10) // 4 * 4))
        if r > .19: self.bolts(c + d * t * 1, d, r * 1.28 + .03, n, max(.022, r * .1), t * .35)
        if r > .5: self.bolts(c - d * t * 1, -d, r * 1.28 + .03, n, max(.022, r * .1), t * .35)

    def valve(self, c, axis, r, color='grey', up=(0, 0, 1), wheel='red'):
        """Gate valve with bonnet, stem, and handwheel."""
        c = np.asarray(c, float); d = unit(np.asarray(axis, float)); up = unit(np.asarray(up, float)); l = r * 2.2 + .1
        if self.lod == 2: self.cyl(c - d * l, c + d * l, r * 1.5, color); return
        self.lathe([(r, -l), (r * 1.55 + .04, -l), (r * 1.55 + .04, -l * .78), (r * 1.1, -l * .72), (r * 1.5, -l * .3), (r * 1.5, l * .3), (r * 1.1, l * .72), (r * 1.55 + .04, l * .78), (r * 1.55 + .04, l), (r, l)], c, d, color)
        h = r * 3.2 + .3; self.cyl(c, c + up * h * .62, r * .95, color, r2=r * .6); self.cyl(c + up * h * .6, c + up * h * .7, r * 1.15, color); self.cyl(c + up * h * .7, c + up * h * 1.25, max(.02, r * .16), 'galv', GALV, seg=6); R = max(.16, r * 1.45)
        self.torus(c + up * h * 1.12, up, R, max(.02, r * .1), wheel, seg=12 if not self.lod else 7, side=4); a, b = basis(up)
        for v in (a, b): self.cyl(c + up * h * 1.12 - v * R, c + up * h * 1.12 + v * R, max(.012, r * .06), wheel, seg=4, caps=False)

    def control_valve(self, c, axis, r, color='grey'):
        """Globe valve with the round diaphragm actuator that marks an automatic loop."""
        c = np.asarray(c, float); d = unit(np.asarray(axis, float)); l = r * 2 + .1
        if self.lod == 2: return self.cyl(c, c + V(0, 0, r * 4 + .6), r * 1.6, 'green')
        self.lathe([(r, -l), (r * 1.6, -l), (r * 1.6, -l * .8), (r * 1.2, -l * .7), (r * 1.7, 0), (r * 1.2, l * .7), (r * 1.6, l * .8), (r * 1.6, l), (r, l)], c, d, color); z = V(0, 0, 1)
        self.cyl(c, c + z * (r * 2 + .3), r * .7, 'steel'); q = c + z * (r * 2 + .3)
        if self.lod < 2:
            for s in (-1, 1): self.cyl(q + d * s * r * .5, q + d * s * r * .5 + z * .3, .025, 'galv', GALV, seg=5, caps=False)
        R = r * 1.7 + .12; self.lathe([(0, 0), (R * .6, 0), (R, R * .3), (R * 1.08, R * .33), (R * 1.08, R * .43), (R, R * .46), (R * .55, R * .78), (0, R * .85)], q + z * .28, z, 'green')

    def pipe(self, pts, r, color='alu', cls=CLAD, flanges=(), **kw):
        """Process line. `flanges` are fractions along the straight-line path."""
        self.tube(pts, r, color, cls, step=kw.pop('step', 4.), **kw); q = [np.asarray(p, float) for p in pts]; L = [float(np.linalg.norm(b - a)) for a, b in zip(q, q[1:])]; tot = sum(L)
        for f in flanges:
            s = f * tot
            for a, b, l in zip(q, q[1:], L):
                if s <= l: self.flange(a + (b - a) * s / l, b - a, r); break
                s -= l

    def shoe(self, p, r):
        """Pipe support under a line at p."""
        if self.lod < 2: self.box(np.asarray(p, float) - V(0, 0, r + .06), (.16, .16, .12), 'dark', bevel=.0)

    # ---- access steelwork --------------------------------------------------
    def rail(self, pts, closed=False, h=1.1, r=.035, color='rail', kick=True):
        """Handrail along points at deck level: posts, top rail, mid rail, toe plate."""
        r = r * [1, 1.3, 1.7][self.lod]; pts = [np.asarray(p, float) for p in pts] + ([np.asarray(pts[0], float)] if closed else []); z = V(0, 0, 1); sg = [5, 3, 3][self.lod]
        for f in ((1, .52) if self.lod < 2 else (1,)): self.tube([p + z * h * f for p in pts], r if f == 1 else r * .8, color, seg=sg if f == 1 else min(sg, 3), bend=.05)
        gap = [1.6, 2.4, 5][self.lod]; since = gap
        for a, b in zip(pts, pts[1:]):
            l = float(np.linalg.norm(b - a)); s = gap - since if since < gap else 0.
            while s <= l + 1e-6: p = a + (b - a) * min(1, s / l); self.cyl(p, p + z * h, r, color, seg=min(sg, 4), caps=False); s += gap
            since = l - (s - gap)
            if kick and self.lod == 0: self.strip(a, b, .1, color)
    def strip(self, a, b, h, color):
        a, b = np.asarray(a, float), np.asarray(b, float); z = V(0, 0, h); n = unit(np.cross(b - a, z))
        for s in (1, -1): o = n * s * .008; self.add([a + o, b + o, b + z + o, a + z + o], [n * s] * 4, [(0, 0), (1, 0), (1, h), (0, h)], [(0, 1, 2), (0, 2, 3)], color)

    def ring_deck(self, c, r0, r1, a0, a1, color='galv', rails=True, gaps=(), brackets=True):
        """Curved platform round a vessel, from angle a0 to a1. `gaps` are angle ranges with no rail, for ladders."""
        c = np.asarray(c, float); full = a1 - a0 >= 359.9; self.lathe([(r0, -.06), (r1, -.06), (r1, .0), (r0, .0), (r0, -.06)], c, (0, 0, 1), color, DECK, seg=max(6, round(self.seg(r1) * (a1 - a0) / 360)), arc=(a0, a1)); self.lathe([(r1, -.24), (r1 + .05, -.24), (r1 + .05, .1), (r1, .1), (r1, -.24)], c, (0, 0, 1), 'dark', seg=max(6, round(self.seg(r1) * (a1 - a0) / 360)), arc=(a0, a1))
        if brackets and self.lod < 2:
            n = max(2, round((a1 - a0) / [30, 60, 120][self.lod]))
            for i in range(n + (0 if full else 1)):
                a = a0 + (a1 - a0) * i / n; p, q = c + polar(r0 - .05, a, -.15), c + polar(r1, a, -.15); self.beam(p, q, .14, 'dark', 'L')
                if self.lod < 2: self.beam(c + polar(r0 - .05, a, -1.25), c + polar(r1 - .15, a, -.2), .1, 'dark', 'L')
        if rails:
            st = [15, 24, 40][self.lod] * 3.5 / max(3.5, r1); runs, cur = [], []
            for i in range(int(math.ceil((a1 - a0) / st)) + 1):
                a = min(a1, a0 + i * st)
                if any(g0 < a < g1 or g0 < a + 360 < g1 or g0 < a - 360 < g1 for g0, g1 in gaps):
                    if cur: runs.append(cur)
                    cur = []
                else: cur.append(c + polar(r1, a))
            if cur: runs.append(cur)
            for run in runs:
                if len(run) > 1: self.rail(run)
            if not full:
                for a in (a0, a1): self.rail([c + polar(r0 + .1, a), c + polar(r1, a)])

    def deck(self, x0, y0, x1, y1, z, color='galv', rails='nsew', beams=True):
        """Rectangular platform. `rails` names the sides that get a handrail."""
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, z - .04), (x1 - x0, y1 - y0, .08), color, DECK, bevel=0, grid=1.5)
        if beams:
            for y in (y0, y1): self.beam((x0, y, z - .22), (x1, y, z - .22), .24, 'dark')
            n = max(1, round((x1 - x0) / 2.2)) if self.lod < 2 else 1
            for i in range(n + 1): x = x0 + (x1 - x0) * i / n; self.beam((x, y0, z - .2), (x, y1, z - .2), .18, 'dark')
        for k, a, b in (('s', (x0, y0), (x1, y0)), ('n', (x0, y1), (x1, y1)), ('w', (x0, y0), (x0, y1)), ('e', (x1, y0), (x1, y1))):
            if k in rails: self.rail([V(*a, z), V(*b, z)])

    def ladder(self, base, h, out, cage=True, w=.55):
        """Vertical ladder going up from base; `out` points away from the wall."""
        base = np.asarray(base, float); o = unit(np.asarray(out, float)); s = V(-o[1], o[0], 0); z = V(0, 0, 1); top = h + 1.1
        for k in (-1, 1): self.box(base + s * k * w / 2 + z * top / 2, (.03 if self.lod < 2 else .1, .08, top), 'rail', bevel=0, yaw=math.degrees(math.atan2(s[1], s[0])))
        if self.lod < 2:
            step = .36 * (1 + self.lod)
            for i in range(int(h / step)): p = base + z * (i + .5) * step; self.cyl(p - s * w / 2, p + s * w / 2, .02 * (1 + .5 * self.lod), 'rail', seg=5 - self.lod, caps=False)
        if cage and h > 3:
            R = .42; c = base + o * R * .86; a = math.degrees(math.atan2(o[1], o[0])); zs = np.arange(2.3, h + 1.0, [1.15, 2.2, 7][self.lod])
            for q in zs: self.torus(c + z * q, z, R, .03 if self.lod < 2 else .05, 'rail', seg=[13, 7, 5][self.lod], side=3, arc=(a - 140, a + 140))
            for t in ((-120, -60, 0, 60, 120) if self.lod == 0 else (-90, 0, 90) if self.lod == 1 else (0,)): p = c + polar(R, a + t); self.box(p + z * (2.3 + zs[-1]) / 2, (.02, .06, zs[-1] - 2.3), 'rail', bevel=0, yaw=a + t)

    def stairs(self, a, b, w=.9):
        """Flight of stairs from a up to b, with rails."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; flat = unit(V(d[0], d[1], 0)); s = V(-flat[1], flat[0], 0); n = max(2, round(d[2] / (.21 * [1, 2, 4][self.lod]))); ax = np.array([unit(d), s, np.cross(unit(d), s)])
        for k in (-1, 1): self.box((a + b) / 2 + s * k * w / 2, (np.linalg.norm(d), .05, .26), 'rail', bevel=0, axes=ax); self.rail([a + s * k * w / 2, b + s * k * w / 2], h=1.05, kick=False)
        for i in range(1, n): self.box(a + d * i / n, (.28, w, .04), 'galv', DECK, bevel=0, yaw=math.degrees(math.atan2(flat[1], flat[0])))

    # ---- equipment ---------------------------------------------------------
    def nozzle(self, p, out, r, l=.7, blind=False, color='alu'):
        """Flanged connection on a vessel wall."""
        p = np.asarray(p, float); o = unit(np.asarray(out, float))
        if self.lod == 2 and r < .3: return p + o * l
        self.cyl(p - o * .2, p + o * l, r, color, CLAD, caps=False); self.flange(p + o * l, o, r, blind=blind); return p + o * l

    def manway(self, p, out, r=.42, color='steel'):
        """Bolted access door with its swing davit."""
        p = np.asarray(p, float); o = unit(np.asarray(out, float))
        if color == 'steel': self.nozzle(p, o, r, .5, blind=True, color=color)
        elif self.lod < 2 or r >= .3: self.lathe([(r, 0), (r, .16), (r, .34), (r, .5)], p, o, color); self.flange(p + o * .5, o, r, color, PAINT, blind=True)
        if self.lod: return
        s = V(-o[1], o[0], 0); q = p + o * .5 + s * (r * 1.75); self.tube([q - V(0, 0, .3), q + V(0, 0, r * 2.2), q + V(0, 0, r * 2.2) - s * r * 1.75 + o * .1, p + o * .62 + V(0, 0, r)], .035, 'dark', seg=4); self.torus(p + o * .72, s, .13, .018, 'dark', seg=10, side=4)

    def head(self, r, k=.5, steps=None):
        """Profile of a 2:1 dished end, from the rim to the centre."""
        n = steps or [8, 5, 3][self.lod]; return [(r * math.cos(t), r * k * math.sin(t)) for t in np.linspace(0, math.pi / 2, n + 1)]

    def shell(self, x, y, z0, parts, color='alu', cls=CLAD, step=1.5, top=True):
        """Upright vessel from stacked (radius, height) sections; radius changes become cones."""
        prof = [(parts[0][0], 0.)]; z = 0.
        for i, (r, h) in enumerate(parts):
            if abs(prof[-1][0] - r) > 1e-6: z += abs(prof[-1][0] - r) * 1.6; prof.append((r, z))
            k = max(1, round(h / (step * [1, 1.8, 4][self.lod]))); prof += [(r, z + h * j / k) for j in range(1, k + 1)]; z += h
        r = parts[-1][0]; prof += [(a, z + b) for a, b in self.head(r)[1:]] if top else [(0, z)]
        self.lathe(prof, (x, y, z0), (0, 0, 1), color, cls)
        if self.lod < 2:  # insulation support rings stand proud of the sheeting
            z = z0
            for i, (R, h) in enumerate(parts):
                if i: z += abs(parts[i - 1][0] - R) * 1.6
                for j in range(1, int(h // 3.05)): self.lathe([(R, -.05), (R + .035, -.05), (R + .035, .05), (R, .05)], (x, y, z + 3.05 * j), (0, 0, 1), color, cls)
                z += h

    def skirt(self, x, y, r, h):
        """Fireproofed support skirt, base ring, anchor bolts, and access opening."""
        self.cyl((x, y, .15), (x, y, .75), r * 1.2, 'concrete', CONCRETE, seg=8 if r < 1.4 else None); self.lathe([(r * 1.1, 0), (r * 1.1, .12), (r + .06, .12), (r + .06, h), (r, h)], (x, y, .75), (0, 0, 1), 'concrete', CONCRETE); self.bolts((x, y, .87), (0, 0, 1), r * 1.075, max(8, int(r * 8)), .06, .22)
        if self.lod < 2: d = V(0, -1, 0); self.lathe([(.3, 0), (.45, 0), (.45, .14), (.3, .14)], (x, y - r - .02, .75 + min(h * .5, 1.4)), d, 'dark'); self.disc((x, y - r - .1, .75 + min(h * .5, 1.4)), d, .32, 'black')

    def drum(self, c, l, r, color='alu', cls=CLAD, saddles=True, z0=.15, yaw=0., k=.5):
        """Lying vessel with dished ends on two saddles."""
        c = np.asarray(c, float); d = polar(1, yaw); s = V(-d[1], d[0], 0); h = l / 2 - r * k; n = max(1, round(2 * h / (1.3 * [1, 2, 4][self.lod]))); hd = self.head(r, k); prof = [(a, -h - b) for a, b in hd[::-1]] + [(r, -h + 2 * h * i / n) for i in range(1, n)] + [(a, h + b) for a, b in hd]; self.lathe(prof, c, d, color, cls)
        if self.lod < 2:
            for q in np.linspace(-h, h, max(2, int(2 * h / 2.6) + 1)): self.lathe([(r, -.05), (r + .03, -.05), (r + .03, .05), (r, .05)], c + d * q, d, color, cls)
        if saddles:
            for q in (-.58, .58):
                p = c + d * h * q; hh = c[2] - z0; self.box(V(p[0], p[1], z0 + (hh - r * .72) / 2), (.42, r * 1.9, hh - r * .72), 'concrete', CONCRETE, yaw=yaw, bevel=.04); self.lathe([(r + .02, -.15), (r + .1, -.15), (r + .1, .15), (r + .02, .15)], p, d, 'dark'); 
                for t in (-.7, 0, .7): self.box(V(p[0], p[1], c[2] - r * .86) + s * r * t, (.34, .06, r * .62), 'dark', yaw=yaw, bevel=0)

    def exchanger(self, c, l, r, yaw=0., color='green', stack=False):
        """Shell-and-tube heat exchanger: shell, bolted channel, bolted cover, four nozzles."""
        c = np.asarray(c, float); d = polar(1, yaw); a = c - d * l / 2; z = V(0, 0, 1); self.lathe([(a_, r * .5 * 0 - b) for a_, b in self.head(r)[::-1]] + [(r, l * .2), (r, l * .4), (r, l * .6), (r, l * .78)], a, d, color); j = a + d * l * .78; self.flange(j, d, r * .98, color); self.cyl(j + d * .1, a + d * l * .97, r * 1.02, color, caps=False); self.flange(a + d * l * .97, d, r * 1.0, color, blind=True)
        for f, s in ((.12, 1), (.68, -1), (.87, 1), (.87, -1)): self.nozzle(a + d * l * f + z * s * r * .9, z * s, r * .28, r * .55, color='steel')
        for f in (.18, .62):
            p = a + d * l * f; h = c[2] - r * .8 - .15; self.box((p[0], p[1], c[2] - r * 1.05), (.12, r * 1.5, r * .7), 'dark', yaw=yaw, bevel=0)
            if not stack: self.box((p[0], p[1], .15 + (h - .35) / 2), (.45, r * 1.9, max(.1, h - .35)), 'concrete', CONCRETE, yaw=yaw)

    def pump(self, x, y, yaw=90., s=1., color='blue', lift=1.7):
        """Motor-driven pump on a grouted base, with suction and discharge lines and their valves."""
        d = polar(1, yaw); n = V(-d[1], d[0], 0); o = V(x, y, .15); z = V(0, 0, 1); at = lambda a, b, h: o + d * a * s + n * b * s + z * h * s
        self.box(at(0, 0, .16), (3.1 * s, 1.15 * s, .32 * s), 'concrete', CONCRETE, yaw=yaw, bevel=.04); self.box(at(0, 0, .39), (2.8 * s, .85 * s, .14 * s), 'dark', yaw=yaw); a, b = at(-1.2, 0, .95), at(-.1, 0, .95); self.cyl(a, b, .36 * s, color, step=.3); 
        if self.lod == 0:
            for i in range(16): t = i * math.pi / 8; e = n * math.cos(t) + z * math.sin(t); self.box((a + b) / 2 + e * .38 * s, (.95 * s, .03 * s, .09 * s), color, bevel=0, axes=np.array([d, np.cross(d, e), e]))
        self.cyl(a - d * .22 * s, a, .33 * s, color); self.box(at(-.62, .42, 1.1), (.4 * s, .22 * s, .3 * s), color, yaw=yaw)
        for q in (-1.0, -.3): self.box(at(q, 0, .52), (.12 * s, .6 * s, .2 * s), color, yaw=yaw, bevel=0)
        self.cyl(b, at(.38, 0, .95), .07 * s, 'galv', GALV); self.lathe([(.2 * s, 0), (.2 * s, .32 * s)], at(-.02, 0, .95), d, 'orange'); self.cyl(at(.36, 0, .95), at(.66, 0, .95), .19 * s, 'steel'); self.lathe([(0, 0), (.3, 0), (.46, .08), (.46, .3), (.3, .4), (0, .4)] if s == 1 else [(q * s, w * s) for q, w in ((0, 0), (.3, 0), (.46, .08), (.46, .3), (.3, .4), (0, .4))], at(.66, 0, .95), d, 'grey'); self.box(at(.86, 0, .6), (.3 * s, .5 * s, .3 * s), 'grey', yaw=yaw)
        r = .16 * s; suc = at(1.05, 0, .95); self.pipe([suc, at(1.9, 0, .95), at(1.9, 0, lift + .6)], r * 1.2, 'steel', GALV, step=0); self.valve(at(1.45, 0, .95), d, r * 1.1); dis = at(.86, 0, 1.35); self.pipe([dis, at(.86, 0, lift + .6)], r, 'steel', GALV, step=0); self.flange(dis + z * .1, z, r); self.valve(at(.86, 0, 2.0), z, r, up=n)

    def fan_bay(self, x, y, z, w, l, motors=True, fans=1):
        """Air-cooled exchanger bay: finned bundle, header boxes with plugs, plenum, fan ring, blades."""
        self.box((x, y, z + .3), (w - .12, l - 1.0, .42), 'alu', FINS, bevel=0, grid=1.2)
        for s in (-1, 1):
            self.box((x, y + s * (l / 2 - .3), z + .3), (w - .1, .42, .62), 'green', bevel=.02); self.nozzle((x - w * .25, y + s * (l / 2 - .3), z + .55), (0, 0, 1), .16, .4)
            if self.lod == 0:
                for i in range(int(w / .3)):
                    for zz in (.15, .42): self.lathe([(.05, 0), (.05, .07), (0, .07)], (x - w / 2 + .25 + i * .3, y + s * (l / 2 - .09), z + zz), (0, s, 0), 'galv', GALV, 6)
        for s in (-1, 1): self.box((x + s * (w / 2 - .04), y, z + .32), (.08, l - .1, .7), 'galv', GALV, bevel=0, grid=2.)
        for i in range(fans):
            cy = y + (i - (fans - 1) / 2) * (l - 1.) / fans; R = min(w * .44, (l - 1.) / fans * .46); top = z + 1.35; self.lathe([(R * 1.12, 0), (R * 1.0, .45), (R * 1.0, .85), (R * 1.05, .9), (R * 1.05, .95), (R * .97, .95), (R * .97, .3)], (x, cy, top - .82), (0, 0, 1), 'galv', GALV); hw, hl = w / 2 - .08, (l - 1.) / fans / 2
            # sloping plenum from the bundle up to the ring
            for (ax, ay), (bx, by), nn in (((-1, -1), (1, -1), (0, -1)), ((1, -1), (1, 1), (1, 0)), ((1, 1), (-1, 1), (0, 1)), ((-1, 1), (-1, -1), (-1, 0))):
                q = .78; p = [V(x + ax * hw, cy + ay * hl, z + .5), V(x + bx * hw, cy + by * hl, z + .5), V(x + bx * R * q, cy + by * R * q, top - .75), V(x + ax * R * q, cy + ay * R * q, top - .75)]; n = unit(np.cross(p[1] - p[0], p[2] - p[0])); n = n if n @ V(*nn, .3) > 0 else -n; self.add(p, [n] * 4, [(0, 0), (hw, 0), (hw, .6), (0, .6)], [(0, 1, 2), (0, 2, 3)], 'galv', GALV)
            hub = V(x, cy, top - .15); self.cyl(hub - V(0, 0, .15), hub + V(0, 0, .14), .22, 'dark'); self.disc((x, cy, top - .62), (0, 0, 1), R * .97, 'black')
            for b in range(6):
                a = math.radians(b * 60); e, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0); P, UV = [], []
                for q, c0, tw in ((.2, .15, .5), (R * .5, .24, .34), (R * .93, .2, .2)):
                    for s in (-1, 1): v = e * q + t * s * c0; P.append(hub + v + V(0, 0, s * c0 * tw)); UV.append((v[0] + 50, v[1] + 50))
                for s in (1, -1): self.add(np.array(P) + V(0, 0, .012 * s), [V(0, 0, s)] * 6, UV, [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)], 'white', FAN)
            if self.lod < 2:  # guard rings
                for q in (.35, .68): self.torus((x, cy, top + .1), (0, 0, 1), R * q, .018, 'rail', side=4)
                for a in (0, 60, 120): e = polar(R, a); self.cyl(V(x, cy, top + .1) - e, V(x, cy, top + .1) + e, .02, 'rail', seg=4, caps=False)

    def lamp(self, x, y, z, h=0., arm=(0, -1)):
        """Work light, on its own pole when h is given."""
        p = V(x, y, z + h); a = V(*arm, 0)
        if h: self.cyl((x, y, z), p, .09, 'galv', GALV, r2=.06); self.box((x, y, z + .1), (.45, .45, .2), 'concrete', CONCRETE)
        self.tube([p, p + V(0, 0, .3), p + a * .7 + V(0, 0, .3)], .04, 'galv', GALV, seg=6); q = p + a * .8 + V(0, 0, .27); self.box(q, (.5, .36, .14), 'grey', bevel=.03, yaw=math.degrees(math.atan2(a[1], a[0]))); self.box(q - V(0, 0, .09), (.42, .3, .05), 'lamp', LAMP, bevel=0, yaw=math.degrees(math.atan2(a[1], a[0]))); self.lamps.append(q - V(0, 0, .15))

    def pad(self, w, d, thick=.15):
        """Kerbed concrete slab with drains."""
        self.box((0, 0, thick / 2 - .02), (w, d, thick + .04), 'pad', CONCRETE, bevel=0, grid=1.15)
        for s in (-1, 1): self.box((0, s * (d / 2 - .15), thick + .1), (w, .3, .2), 'concrete', CONCRETE, grid=3.); self.box((s * (w / 2 - .15), 0, thick + .1), (.3, d - .6, .2), 'concrete', CONCRETE, grid=3.)

    def mesh(self):
        return dict(P=np.concatenate(self.P), N=np.concatenate(self.N), UV=np.concatenate(self.UV), COL=np.concatenate(self.COL), SURF=np.concatenate(self.SURF), F=np.concatenate(self.F))
