"""Sculpt smooth shapes from formulas, for people and vehicle bodies.

A shape is a function: points (n, 3) in metres -> distance to its surface, negative inside. Shapes combine with
`join`, `cut`, and `both`, each with a blend radius, so edges come out rounded instead of razor sharp.
`mesh` turns a shape into triangles: a fine grid first, then Blender's decimator keeps the triangles where the form needs them.
"""
import math
import numpy as np

# ---- shapes ---------------------------------------------------------------
def V(*a): return np.array(a, float)
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def join(*f, k=0.):
    def g(p):
        d = f[0](p)
        for q in f[1:]: d = smin(d, q(p), k)
        return d
    return g
def both(*f, k=0.): return lambda p: -join(*[(lambda p, q=q: -q(p)) for q in f], k=k)(p)
def cut(f, *g, k=0.): return both(f, *[(lambda p, q=q: -q(p)) for q in g], k=k)
def grow(f, r): return lambda p: f(p) - r
def ball(c, r): c = np.asarray(c, float); return lambda p: np.linalg.norm(p - c, axis=1) - r
def egg(c, r, rot=None):
    """Ellipsoid. rot: 3x3, rows are its own axes."""
    c, r = np.asarray(c, float), np.asarray(r, float)
    def f(p):
        q = p - c; q = q if rot is None else q @ rot.T; a = np.linalg.norm(q / r, axis=1); b = np.linalg.norm(q / (r * r), axis=1); return np.where(b < 1e-6, -r.min(), a * (a - 1) / np.maximum(b, 1e-6))
    return f
def block(c, s, r=.01, rot=None):
    """Box of full size s with corner radius r."""
    c, h = np.asarray(c, float), np.asarray(s, float) / 2 - r
    def f(p):
        q = p - c; q = q if rot is None else q @ rot.T; q = np.abs(q) - h; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    return f
def pill(a, b, r0, r1=None):
    a, b = np.asarray(a, float), np.asarray(b, float); r1 = r0 if r1 is None else r1; d = b - a; L = d @ d
    def f(p): t = np.clip((p - a) @ d / L, 0, 1); return np.linalg.norm(p - a - t[:, None] * d, axis=1) - r0 - (r1 - r0) * t
    return f
def rod(a, b, r, e=.004):
    """Cylinder with flat ends."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; m = (a + b) / 2
    def f(p): q = p - m; t = q @ d; x = np.linalg.norm(q - t[:, None] * d, axis=1) - r + e; y = np.abs(t) - L / 2 + e; return np.minimum(np.maximum(x, y), 0) + np.hypot(np.maximum(x, 0), np.maximum(y, 0)) - e
    return f
def plane(n, d): n = np.asarray(n, float); n = n / np.linalg.norm(n); return lambda p: p @ n - d
def span(axis, a, b): return lambda p: np.maximum(a - p[:, axis], p[:, axis] - b)
def ring(c, axis, R, r):
    c, n = np.asarray(c, float), np.asarray(axis, float); n = n / np.linalg.norm(n)
    def f(p): q = p - c; t = q @ n; return np.hypot(np.linalg.norm(q - t[:, None] * n, axis=1) - R, t) - r
    return f
def poly(axes, pts, r=0.):
    """Prism without ends: a polygon in the plane of two axes, corners rounded by r."""
    P = np.asarray(pts, float)
    def f(p):
        q = p[:, axes]; best = np.full(len(q), 1e9); inside = np.zeros(len(q), bool)
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; e = b - a; w = q - a; t = np.clip(w @ e / (e @ e), 0, 1); best = np.minimum(best, ((w - t[:, None] * e) ** 2).sum(1))
            c = (a[1] > q[:, 1]) != (b[1] > q[:, 1]); inside ^= c & (q[:, 0] < e[0] * (q[:, 1] - a[1]) / (e[1] if e[1] else 1e-12) + a[0])
        return np.where(inside, -1, 1) * np.sqrt(best) - r
    return f
def loft(a, b, tab, side=(1, 0, 0), n=2.2):
    """Tube from a to b with a changing oval section. tab rows: t, half width along `side`, half depth, shift along depth."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; s = np.asarray(side, float); s = s - (s @ d) * d; s /= np.linalg.norm(s); u = np.cross(d, s); u = u if u[1] > 0 or abs(u[1]) < 1e-6 else -u; T = np.asarray(tab, float); x = np.linspace(0, 1, 65); C = np.stack([smooth(T[:, 0], T[:, i], x) for i in (1, 2, 3)], 1)
    def f(p):
        q = p - a; t = q @ d / L; k = np.clip(t, 0, 1); w, h, o = (np.interp(k, x, C[:, i]) for i in range(3)); X, Y = np.abs(q @ s), np.abs(q @ u - o); g = ((X / w) ** n + (Y / h) ** n) ** (1 / n); m = np.sqrt((X * w) ** 2 + (Y * h) ** 2) / np.maximum(np.hypot(X, Y), 1e-6)
        e = np.where(np.hypot(X, Y) < 1e-5, -np.minimum(w, h), (g - 1) * np.maximum(m, np.minimum(w, h))); z = np.abs(t - .5) * L - L / 2; return np.where(z > 0, np.hypot(np.maximum(e, 0), z), np.maximum(e, z))
    return f
def smooth(x, y, q):
    """Curve through points without overshoot."""
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.diff(y) / np.diff(x); m = np.r_[d[0], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0), d[-1]]; i = np.clip(np.searchsorted(x, q) - 1, 0, len(d) - 1); h = x[i + 1] - x[i]; t = np.clip((q - x[i]) / h, 0, 1)
    return y[i] * (1 + 2 * t) * (1 - t) ** 2 + h * m[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + h * m[i + 1] * t * t * (t - 1)
def mirror(f): return lambda p: f(np.c_[np.abs(p[:, 0]), p[:, 1:]])
def mirror_y(f): return lambda p: f(np.c_[p[:, 0], np.abs(p[:, 1]), p[:, 2]])
def noise(p, seed=0):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); out = 0.
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                h = ((i[:, 0] + x) * 73856093) ^ ((i[:, 1] + y) * 19349663) ^ ((i[:, 2] + z) * 83492791) ^ (seed * 2654435761); h = (h ^ (h >> 13)) * 1274126177 & 0x7fffffff; v = ((h ^ (h >> 16)) & 0xffff) / 65535.
                out = out + v * (f[:, 0] if x else 1 - f[:, 0]) * (f[:, 1] if y else 1 - f[:, 1]) * (f[:, 2] if z else 1 - f[:, 2])
    return out
def grad(f, p, e=1e-3):
    k = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], float); g = sum(k[i] * f(p + k[i] * e)[:, None] for i in range(4)); return g / np.maximum(np.linalg.norm(g, axis=1)[:, None], 1e-12)

# ---- to triangles ---------------------------------------------------------
def nets(f, lo, hi, h, slack=1.5):
    """Surface nets on a grid of step h. Only blocks near the surface are worked out."""
    lo = np.asarray(lo, float); B = 8; nb = np.ceil((np.asarray(hi) - lo) / (h * B)).astype(int); n = nb * B + 1; val = np.empty(n, np.float32)
    c = np.stack(np.meshgrid(*[np.arange(k) for k in nb], indexing='ij'), -1).reshape(-1, 3); d = f(lo + (c + .5) * B * h); far = np.abs(d) > B * h * .87 * slack
    for s in (True, False):
        for q, v in zip(c[far], d[far]): 
            if (v > 0) == s: val[tuple(slice(a * B, a * B + B + 1) for a in q)] = v
    o = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), -1).reshape(-1, 3); near = c[~far]
    for i in range(0, len(near), 400):
        q = near[i:i + 400]; g = (q[:, None] * B + o[None]).reshape(-1, 3); val[g[:, 0], g[:, 1], g[:, 2]] = f(lo + g * h)
    s = val < 0; cnt = sum(s[x:n[0] - 1 + x, y:n[1] - 1 + y, z:n[2] - 1 + z].astype(np.int8) for x in (0, 1) for y in (0, 1) for z in (0, 1)); cell = np.argwhere((cnt > 0) & (cnt < 8)); ids = np.full(np.array(n) - 1, -1, np.int32); ids[tuple(cell.T)] = np.arange(len(cell))
    # One point per cell, placed where the surface planes that cross it meet. That keeps edges and corners crisp.
    m = len(cell); P = np.zeros((m, 3)); w = np.zeros(m); F = []; e = np.eye(3, dtype=int); hits = []
    for ax in range(3):
        a1, a2 = (ax + 1) % 3, (ax + 2) % 3; sl = [slice(None)] * 3; sl[ax] = slice(0, -1); s0 = s[tuple(sl)]; sl[ax] = slice(1, None); q = np.argwhere(s0 != s[tuple(sl)]); q = q[(q[:, a1] > 0) & (q[:, a2] > 0) & (q[:, a1] < n[a1] - 1) & (q[:, a2] < n[a2] - 1)]
        u, v = val[tuple(q.T)], val[tuple((q + e[ax]).T)]; x = lo + (q + (u / (u - v))[:, None] * e[ax]) * h; g = grad(f, x, h * .1); x = x - np.clip(f(x), -h, h)[:, None] * g
        c4 = [ids[tuple((q - i * e[a1] - j * e[a2]).T)] for i, j in ((1, 1), (0, 1), (0, 0), (1, 0))]; flip = ~s0[tuple(q.T)]; Q = np.stack(c4, 1); hits += [(i, x, g) for i in c4]; Q[flip] = Q[flip][:, ::-1]; F.append(Q)
    I = np.concatenate([i for i, _, _ in hits]); X = np.concatenate([x for _, x, _ in hits]); G = np.concatenate([g for _, _, g in hits]); ok = I >= 0; I, X, G = I[ok], X[ok], G[ok]; w = np.maximum(np.bincount(I, minlength=m), 1); P = np.stack([np.bincount(I, X[:, k], m) for k in range(3)], 1) / w[:, None]
    A = np.stack([np.bincount(I, G[:, i] * G[:, j], m) for i in range(3) for j in range(3)], 1).reshape(-1, 3, 3) + np.eye(3) * .06; r = (G * (X - P[I])).sum(1); y = np.stack([np.bincount(I, G[:, k] * r, m) for k in range(3)], 1); P = P + np.clip(np.linalg.solve(A, y[..., None])[..., 0], -h * .8, h * .8)
    Q = np.concatenate(F); return P, Q[(Q >= 0).all(1)]

def decimate(P, F, target):
    """Fewer triangles, kept where the surface bends."""
    import bpy
    tris = F if F.shape[1] == 3 else np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    if len(tris) <= target: return P, tris
    me = bpy.data.meshes.new('d'); me.from_pydata(P.tolist(), [], F.tolist()); ob = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = target / len(tris); m.use_collapse_triangulate = True
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); p = np.empty(len(ev.vertices) * 3, np.float32); ev.vertices.foreach_get('co', p); ev.calc_loop_triangles(); t = np.empty(len(ev.loop_triangles) * 3, np.int32); ev.loop_triangles.foreach_get('vertices', t); bpy.data.objects.remove(ob); return p.reshape(-1, 3).astype(float), t.reshape(-1, 3)

def mesh(f, lo, hi, h, tris, keep=None, crisp=.94):
    """Triangles, corner normals, and points for a shape. keep(points) drops faces that are never seen."""
    P, F = nets(f, lo, hi, h)
    if keep is not None: ok = keep(P); F = F[ok[F].any(1)]; used = np.unique(F); m = np.full(len(P), -1); m[used] = np.arange(len(used)); P, F = P[used], m[F]
    P, F = decimate(P, F, tris); N = grad(f, P, h * .25); c = P[F].mean(1)[:, None]; q = P[F]; e = c - q; L = np.linalg.norm(e, axis=2, keepdims=True); s = q + e * np.minimum(.3, .015 / np.maximum(L, 1e-9)); g = grad(f, s.reshape(-1, 3), h * .25).reshape(-1, 3, 3); n0 = N[F]; sharp = (g * n0).sum(2) < crisp
    fn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ar = np.linalg.norm(fn, axis=1); fn /= np.maximum(ar[:, None], 1e-12); thin = ar < .12 * (np.linalg.norm(q - q[:, [1, 2, 0]], axis=2).max(1)) ** 2; n = np.where(sharp[..., None], g, n0); bad = ((n * fn[:, None]).sum(2) < .1) & ~thin[:, None]; n = np.where(thin[:, None, None], n0, n); n = np.where(bad[..., None], fn[:, None], n)
    # A large face takes its light from its own middle, so an edge or a groove beside it cannot bend the reflection across it.
    unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); big = np.linalg.norm(q - q[:, [1, 2, 0]], axis=2).max(1) > 5 * h; half = unit(grad(f, (q * .55 + c * .45).reshape(-1, 3), h * .25).reshape(-1, 3, 3)); mid = unit(grad(f, c[:, 0], h * .25))[:, None]; o = unit(mid + (half - mid) / .55); calm = ((half * mid).sum(2).min(1) > .97) & (((mid[:, 0] * fn).sum(1) > .9) | thin) & big; n = np.where(calm[:, None, None], o, n)
    return q.reshape(-1, 3), n.reshape(-1, 3)
