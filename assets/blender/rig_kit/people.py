"""Refinery workers: coveralls with real folds, safety gear, gloved hands, and faces. They stand facing north, arms out at 45 degrees."""
import math
import numpy as np
from .base import *
from sculpt import V, ball, block, both, cut, egg, grow, join, loft, mirror, noise, pill, plane, poly, ring, rod, smin, smooth, span

def skeleton(p):
    s, h, L = p['shoulder'], p['hip'], [('hips', None, (0, 0, .96)), ('spine', 'hips', (0, -.005, 1.07)), ('chest', 'spine', (0, -.01, 1.24)), ('neck', 'chest', (0, -.03, 1.475)), ('head', 'neck', (0, -.012, 1.565))]
    for n, x in (('L', -1), ('R', 1)):
        a = V(x * s, -.02, 1.425); d = V(x * .7071, 0, -.7071); L += [('clav' + n, 'chest', (x * .03, -.01, 1.43)), ('arm' + n, 'clav' + n, a), ('fore' + n, 'arm' + n, a + d * .285), ('hand' + n, 'fore' + n, a + d * .54), ('grip' + n, 'hand' + n, a + d * .625)]
        L += [('thigh' + n, 'hips', (x * h, 0, .925)), ('shin' + n, 'thigh' + n, (x * h * 1.06, .004, .5)), ('foot' + n, 'shin' + n, (x * h * 1.1, -.02, .095)), ('toe' + n, 'foot' + n, (x * h * 1.16, .118, .03))]
    return [(n, q, tuple(float(v) for v in c)) for n, q, c in L]

def weights(r, limb_only=None):
    """How strongly each point follows each bone. Limbs hand over smoothly across each joint."""
    at = r.at; ss = lambda x, w: np.clip(x / w + .5, 0, 1) ** 2 * (3 - 2 * np.clip(x / w + .5, 0, 1))
    def f(p):
        W = np.zeros((len(p), len(r.bones))); z = p[:, 2]; left = p[:, 0] < 0
        spine = [('hips', None, 0), ('spine', 1.09, .14), ('chest', 1.25, .16), ('neck', 1.485, .06), ('head', 1.56, .05)]; rest = np.ones(len(p))
        for i in range(len(spine) - 1, 0, -1): n, h, w = spine[i]; a = ss(z - h, w) * rest; W[:, r.id[n]] = a; rest = rest - a
        W[:, r.id['hips']] = rest
        for n, side in (('L', left), ('R', ~left)):
            A, E, H, G = (at[b + n] for b in ('arm', 'fore', 'hand', 'grip')); d = unit(E - A); t = (p - A) @ d; off = np.linalg.norm(p - A - t[:, None] * d, axis=1); armness = ss(t - .015 - np.maximum(0, off - .075) * 3., .13) * side
            if limb_only == 'arm': armness = side * 1.
            if limb_only == 'trunk': armness = armness * .35
            W *= (1 - armness)[:, None]; fore = ss(t - .285, .1); hand = ss(t - .54, .05); grip = ss(t - .628, .03) if limb_only == 'hand' else 0 * t
            W[:, r.id['arm' + n]] += armness * (1 - fore); W[:, r.id['fore' + n]] += armness * fore * (1 - hand); W[:, r.id['hand' + n]] += armness * hand * (1 - grip); W[:, r.id['grip' + n]] += armness * hand * grip
            cl = ss(np.abs(p[:, 0]) - .085, .1) * ss(z - 1.36, .12) * side * .75; k = W[:, r.id['chest']] * cl; W[:, r.id['chest']] -= k; W[:, r.id['clav' + n]] += k
            T, K, F, B = (at[b + n] for b in ('thigh', 'shin', 'foot', 'toe')); leg = ss(T[2] - .035 + np.maximum(0, np.abs(p[:, 0]) - .06) * .5 - z, .17) * ss(p[:, 0] * (1 if n == 'R' else -1), .05); 
            if limb_only in ('trunk', 'vest'): leg = leg * .6
            leg = leg * (1 - armness); W *= (1 - leg)[:, None]; shin = ss(K[2] - z, .1); foot = ss(F[2] + .035 - z, .06); toe = ss(p[:, 1] - B[1] - .01, .05) * foot
            W[:, r.id['thigh' + n]] += leg * (1 - shin); W[:, r.id['shin' + n]] += leg * shin * (1 - foot); W[:, r.id['foot' + n]] += leg * foot * (1 - toe); W[:, r.id['toe' + n]] += leg * toe
        j = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, j, 1); return j, w / w.sum(1)[:, None]
    return f

def folds(p, r, amt=1.):
    """Cloth wrinkles: stacked at the ankles and wrists, crossing at elbows, knees, and waist."""
    z = p[:, 2]; g = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
    def crease(q, sharp=2.2): n = noise(q, 3) * .68 + noise(q * 1.9 + 7, 5) * .32; return np.clip(1 - np.abs(n * 2 - 1) * sharp, 0, 1) ** 1.4 - .3
    # Creases run across a limb, tilted a little, so the pattern is stretched round it and squeezed along it.
    tilt = z + p[:, 0] * .35 + p[:, 1] * .3; legs = g(z, .19, .08) * .0115 + g(z, .49, .09) * .008 + g(z, .86, .08) * .0085 + g(z, 1.05, .06) * .006 + .0022
    out = legs * crease(np.c_[p[:, 0] * 7, p[:, 1] * 7, tilt * 30])
    for n in 'LR':
        A, E = r.at['arm' + n], r.at['fore' + n]; d = unit(E - A); u = np.cross(d, V(0, 1, 0)); t = (p - A) @ d; on = np.exp(-(np.linalg.norm(p - A - t[:, None] * d, axis=1) / .13) ** 4)
        out = out * (1 - on) + on * (g(t, .285, .08) * .0095 + g(t, .48, .05) * .0085 + g(t, .05, .07) * .007 + .002) * crease(np.c_[(t + p[:, 1] * .4) * 32, p[:, 1] * 8 + (4 if n == 'L' else 0), p @ u * 8])
    return (out + (noise(p * V(10, 10, 5), 5) - .5) * .008 + (noise(p * 30, 8) - .5) * .0012) * amt

def body(p, r):
    """Coverall over the whole body, without folds."""
    s, h, ch, wa, hi, g = p['shoulder'], p['hip'], p['chest'], p['waist'], p['hips'], p['girth']
    trunk = loft((0, 0, .86), (0, 0, 1.52), [(0, .125 * hi, .1, .0), (.1, .158 * hi, .122 * hi, -.012), (.22, .16 * hi, .118 * hi, -.008), (.36, .142 * wa, .108 * wa, .004), (.52, .152 * wa, .112 * wa, .004), (.7, .168 * ch, .122 * ch, .0), (.82, .162 * ch, .112 * ch, -.012), (.92, .125, .088, -.026), (1, .072, .07, -.032)], n=2.35)
    f = [trunk]
    if p['bust']: f.append(mirror(egg((.075, .085, 1.265), (.075, .055, .07))))
    f.append(mirror(egg((.075, -.075, .92), (.085, .065, .09))))
    arms = []
    for x in (-1, 1):
        n = 'L' if x < 0 else 'R'; A, E, H = (r.at[b + n] for b in ('arm', 'fore', 'hand')); d = unit(H - A)
        arms.append(loft(A - d * .03, H + d * .012, [(0, .05, .052, 0), (.1, .067 * g, .066 * g, 0), (.3, .059 * g, .061 * g, .002), (.5, .052 * g, .054 * g, -.003), (.62, .053 * g, .052 * g, .002), (.85, .043, .041, 0), (1, .038, .035, 0)], side=(0, 1, 0), n=2.1))
        f.append(egg(A + V(-x * .018, 0, -.012), (.064, .062, .058))); f.append(pill((x * .04, -.035, 1.485), A + V(-x * .02, -.005, .0), .042, .048))
        T, K, F = (r.at[b + n] for b in ('thigh', 'shin', 'foot')); f.append(loft(T + V(x * .005, 0, .03), F + V(0, .008, .0), [(0, .088 * hi, .1 * hi, .0), (.16, .09 * hi, .1 * hi, .0), (.34, .077 * g, .086 * g, .004), (.51, .064 * g, .07 * g, .006), (.64, .064 * g, .07 * g, -.012), (.82, .06, .064, -.004), (1, .064, .07, .004)], n=2.15))
    return join(join(f[0], *[q for q in f[1:]], k=.055), *arms, k=.05)

def head(p, r):
    """Face and neck. Origin of the numbers is the middle of the head."""
    c = V(0, .008, 1.664); w, j, br, no, li = p['face'], p['jaw'], p['brow'], p['nose'], p['lips']; o = lambda *a: c + V(*a); m = lambda f: (lambda q: f(np.c_[np.abs(q[:, 0]), q[:, 1:]]))
    skull = join(egg(o(0, -.014, .034), (.076 * w, .097, .084)), egg(o(0, .022, -.038), (.0565 * w, .062, .072)), k=.045)
    f = join(skull, m(egg(o(.0405 * w * j, .008, -.062), (.0165, .034, .024))), ball(o(0, .066, -.093), .0165 * j), m(ball(o(.0105 * j, .064, -.094), .014)), m(egg(o(.033 * w, .042, -.05), (.023, .03, .03))), k=.03)
    f = join(f, m(pill(o(.012, .083, .0195), o(.047, .067, .021), .0095 * br, .008 * br)), m(egg(o(.0405, .054, -.022), (.019, .0185, .014))), k=.02)
    f = cut(f, m(egg(o(.0315, .092, .001), (.0185, .0135, .0118))), k=.014)
    f = join(f, pill(o(0, .0835, .012), o(0, .101 + .004 * no, -.025), .0062 * no, .0078 * no), k=.014); f = join(f, ball(o(0, .1045 + .003 * no, -.0305), .0076 * no), m(ball(o(.0098 * no, .093, -.0335), .0062 * no)), k=.009)
    f = cut(f, m(egg(o(.0053 * no, .0995, -.0385), (.0027, .005, .0026))), k=.004); f = cut(f, pill(o(0, .101, -.045), o(0, .0985, -.054), .0022), k=.006)
    f = join(f, m(pill(o(.004, .0898, -.0588), o(.0215, .0805, -.0628), .0039 * li, .0022)), pill(o(0, .0888, -.0597), o(0, .0892, -.0597), .003 * li), k=.007); f = join(f, m(pill(o(0, .0875, -.0682), o(.0185, .0805, -.0655), .0048 * li, .0024)), k=.007)
    f = cut(f, m(join(pill(o(0, .0945, -.0633), o(.013, .0905, -.063), .0009), pill(o(.013, .0905, -.063), o(.025, .0805, -.0642), .0009))), k=.0045); f = cut(f, m(pill(o(.021, .0945, -.034), o(.0335, .0795, -.058), .0012)), k=.009)
    for s in (-1, 1):  # Eyelids round the eyeball, with an almond opening.
        e = o(s * .0315, .0715, .0005); lid = both(ball(e, .0142), lambda q, e=e, s=s: -np.maximum(np.abs(q[:, 0] - e[0]) / .0125, 0) ** 2 * .0046 + .0044 - np.abs(q[:, 2] - e[2] - .0004 - s * (q[:, 0] - e[0]) * .09), k=.0015); f = join(f, lid, k=.0035)
    a = math.radians(14); R = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
    ear = join(cut(egg(o(.0785 * w, -.008, -.002), (.0085, .0185, .0315), R), egg(o(.0865 * w, -.004, .002), (.0075, .0115, .0205), R), k=.004), egg(o(.079 * w, -.004, -.004), (.007, .006, .009)), k=.004); f = join(f, m(ear), k=.007)
    neck = join(loft(o(0, -.045, -.2), o(0, -.018, -.04), [(0, .066 * p['neck'], .064 * p['neck'], 0), (.5, .056 * p['neck'], .058 * p['neck'], 0), (1, .054 * p['neck'], .06 * p['neck'], 0)]), m(pill(o(.05, -.03, -.07), o(.013, .012, -.19), .0115)), k=.02); f = join(f, neck, k=.022)
    return f, c

def hand(r, n):
    """Work glove, half closed."""
    x = -1 if n == 'L' else 1; H, G = r.at['hand' + n], r.at['grip' + n]; d = unit(G - H); fw = V(0, 1, 0); out = np.cross(fw, d) * x; out = out if out[0] * x > 0 else -out  # d along the hand, fw toward the thumb, out = back of the hand
    q = lambda a, b, c: H + d * a + fw * b + out * c; f = [loft(q(-.06, 0, 0), q(.02, 0, 0), [(0, .045, .042, 0), (.75, .034, .03, 0), (1, .034, .025, 0)], side=(0, 1, 0)), block(q(.05, 0, 0), (.075, .078, .03), .014, np.stack([d, fw, out]))]
    for i, (b, L) in enumerate(((.031, .92), (.0105, 1.), (-.0105, .95), (-.031, .8))):
        a0 = q(.083, b, .003); a1 = a0 + (d * .9 - out * .43) * .04 * L; a2 = a1 + (d * .45 - out * .9) * .027 * L; a3 = a2 + (-d * .12 - out * 1.) * .02 * L; f += [join(pill(a0, a1, .0112, .0106), pill(a1, a2, .0106, .0098), pill(a2, a3, .0098, .009), k=.004)]
    t0, t1, t2, t3 = q(.012, .028, -.004), q(.045, .052, -.012), q(.072, .06, -.025), q(.092, .055, -.036); th = join(pill(t0, t1, .0165, .0135), pill(t1, t2, .0125, .0115), pill(t2, t3, .0115, .0098), k=.006); return join(join(*f[:2], k=.015), *f[2:], k=.006), th, q

def boot(r, n):
    F, B = r.at['foot' + n], r.at['toe' + n]; x = F[0]; u = lambda px, y, z: V(x + (B[0] - x) * (y - F[1]) / .138 + px, y, z)
    up = join(loft((x, -.03, .075), (x, -.028, .215), [(0, .043, .055, 0), (.5, .044, .05, 0), (1, .049, .054, 0)]), loft(u(0, -.082, .052), u(0, .182, .045), [(0, .024, .026, 0), (.14, .037, .044, 0), (.4, .038, .045, .004), (.66, .046, .035, .0), (.86, .044, .031, -.001), (1, .026, .021, -.004)], n=2.4), k=.04)
    up = both(up, plane((0, 0, -1), -.024), k=.004); laces = join(*[pill(u(-.021, y, z), u(.021, y, z), .0032) for y, z in ((.085, .087), (.066, .1), (.048, .116), (.034, .135), (.026, .156), (.023, .177))])
    outline = grow(loft(u(0, -.09, .03), u(0, .19, .03), [(0, .024, .2, 0), (.14, .038, .2, 0), (.42, .035, .2, 0), (.68, .047, .2, 0), (.88, .044, .2, 0), (1, .024, .2, 0)], n=2.3), .003); lug = lambda p: .003 * (np.sin(p[:, 1] * 330) > .1) * (p[:, 2] < .012)
    return up, laces, lambda p: np.maximum(np.maximum(outline(p), p[:, 2] - .028), .002 - p[:, 2]) + lug(p)

def person(lod, p):
    r = Rig(lod, skeleton(p)); f0 = body(p, r); W, Wv = weights(r), weights(r, 'vest'); lod0 = lod == 0
    cuffs = join(*[plane(unit(r.at['hand' + n] - r.at['fore' + n]), unit(r.at['hand' + n] - r.at['fore' + n]) @ r.at['hand' + n] - .004) for n in 'LR']); cuff = lambda q: np.maximum(*[((q - r.at['hand' + n]) @ unit(r.at['hand' + n] - r.at['fore' + n]) + .004) * 1. - 1e3 * (q[:, 0] * (1 if n == 'R' else -1) < .3) for n in 'LR'])
    suit = lambda q: np.maximum(np.maximum(f0(q) - folds(q, r), cuff(q)), np.maximum(.098 - q[:, 2], q[:, 2] - 1.53 - np.maximum(0, -q[:, 1]) * .25)); vestbox = cut(lambda q: np.maximum(np.maximum(.93 - q[:, 2], q[:, 2] - 1.56), np.abs(q[:, 0]) - .212), mirror(pill((p['shoulder'] + .045, -.3, 1.36), (p['shoulder'] + .045, .3, 1.36), .088)), egg((0, .1, 1.49), (.08, .14, .15)), egg((0, -.03, 1.54), (.098, .1, .09)), block((0, .2, 1.15), (.007, .4, .6), .001), k=.012); drape = lambda q: .002 * np.sin(q[:, 0] * 48 + noise(q * 9, 2) * 6) * np.clip((1.3 - q[:, 2]) * 4, 0, 1)
    big = lambda t: grow(f0, t); inside = lambda t: (lambda q: f0(q) > t); hide = lambda q: (vestbox(q) > -.02) if p['vest'] else np.ones(len(q), bool)
    r.sculpt(suit, (-.66, -.24, .06), (.66, .24, 1.56), .0065, 26000, '#ffffff', CLOTH, W, keep=lambda q: hide(q) & (q[:, 2] < 1.526), name='coverall')
    collar = both(cut(loft((0, -.036, 1.47), (0, -.024, 1.556), [(0, .097, .094, 0), (1, .078, .082, 0)]), loft((0, -.036, 1.455), (0, -.024, 1.59), [(0, .087, .084, 0), (1, .068, .073, 0)]), k=.003), lambda q: -(np.abs(q[:, 0]) + (q[:, 1] < 0) * 1 - np.maximum(0, q[:, 2] - 1.485) * .75 - .004), k=.004); r.sculpt(collar, (-.13, -.16, 1.45), (.13, .12, 1.58), .003, 1500, '#ffffff', CLOTH, W, name='collar', most=1)
    if p['vest']:
        v = lambda q: np.maximum(f0(q) - .0135 - drape(q), vestbox(q)); r.sculpt(v, (-.3, -.24, .9), (.3, .26, 1.57), .0042, 10000, p['vest'], FABRIC, Wv, keep=inside(.003), name='vest')
        def bands(w, z0): return join(span(2, z0 - w, z0 + w), both(lambda q: np.abs(np.abs(q[:, 0]) - .105) - w, plane((0, 0, -1), -z0)))
        for w, c, cls, t in ((.036, '#ff6a13' if p['vest'] != '#ff6a13' else '#d7f23c', FABRIC, .0148), (.024, '#dfe3e6', TAPE, .0162)):
            r.sculpt(lambda q: np.maximum(np.maximum(f0(q) - t - drape(q), vestbox(q)), join(bands(w, 1.1), lambda q: 9 + 0 * q[:, 0])(q)), (-.3, -.24, .9), (.3, .26, 1.57), .0042, 4600, c, cls, Wv, keep=inside(.011), name='tape')
    for z0 in (.36,):
        r.sculpt(lambda q: np.maximum(f0(q) - folds(q, r) - .0025, span(2, z0 - .024, z0 + .024)(q)), (-.3, -.2, z0 - .05), (.3, .2, z0 + .05), .005, 1500, '#dfe3e6', TAPE, W, keep=inside(-.012), name='tape')
    for n in 'LR':
        A, E = r.at['arm' + n], r.at['fore' + n]; d = unit(E - A); r.sculpt(lambda q: np.maximum(f0(q) - folds(q, r) - .0025, np.abs((q - A) @ d - .175) - .022), A + d * .175 - .1, A + d * .175 + .1, .0045, 800, '#dfe3e6', TAPE, W, keep=inside(-.012), name='tape')
        g, th, q = hand(r, n); lo, hi = np.minimum(r.at['hand' + n], r.at['grip' + n]) - .11, np.maximum(r.at['hand' + n], r.at['grip' + n]) + .11; r.sculpt(join(g, th, k=.012), lo, hi, .0028, 6500, lambda z: np.where((((z - q(.05, 0, 0)) @ unit(q(0, 0, -1) - q(0, 0, 0)) > .004) | (((z - q(.05, 0, 0)) @ d) > .055))[:, None], rgb('#30343a'), rgb(p['glove'])), FABRIC, weights(r, 'hand'), name='gloves')
        up, laces, sole = boot(r, n); lo, hi = V(r.at['foot' + n][0] - .08, -.13, -.01), V(r.at['foot' + n][0] + .09, .22, .24); r.sculpt(lambda q: up(q) - .0016 * (noise(q * 40, 6) - .5) - .0015 * (np.abs(q[:, 1] - .118) < .0035) * (q[:, 2] > .03), lo, hi, .0032, 4200, p['boot'], RUBBER, W, name='boots', keep=lambda q: q[:, 2] < .2); r.sculpt(laces, lo, hi, .0022, 900, '#1a1714', RUBBER, W, most=0, name='boots'); r.sculpt(sole, lo, hi, .003, 2200, '#191817', RUBBER, W, name='boots')
    # Pockets, zip, and a name tag, raised from the cloth.
    patch = lambda x, z, w, h, t: (lambda q: np.maximum(np.maximum(f0(q) - folds(q, r) - t, block((x, .15, z), (w, .3, h), .006)(q)), -q[:, 1]))
    for x in (-1, 1): r.sculpt(patch(x * .1, .985, .1, .002, .004), (x * .1 - .07, -.01, .9), (x * .1 + .07, .2, 1.05), .003, 300, '#c9c9c9', CLOTH, W, keep=inside(-.01), most=0, name='pockets')
    for x in (-1, 1):
        t = lambda q, x=x: np.maximum(f0(q) - folds(q, r) - .006, block((x * (p['hip'] + .1), .0, .7), (.12, .13, .17), .008)(q)); r.sculpt(t, (x * .19 - .12, -.12, .58), (x * .19 + .12, .12, .82), .004, 900, '#e8e8e8', CLOTH, W, keep=inside(-.008), name='pockets', most=1)
    face, c = head(p, r); HW = weights(r); o = lambda *a: c + V(*a)
    def tone(q):
        k = np.ones((len(q), 3)) * 255; z = q - c; ax = np.abs(z[:, 0]); g = lambda a, b, w: np.exp(-((ax - a) / w) ** 2 - ((z[:, 2] - b) / w) ** 2) * (z[:, 1] > .02); mul = lambda a, col: k.__imul__(1 - a[:, None] * (1 - V(*col))); mul(np.clip(g(.042, -.03, .022) * .2 + g(0, -.033, .012) * .28 + np.exp(-((ax - .08) / .012) ** 2) * .5, 0, 1), (1, .72, .68)); lip = np.exp(-(ax / .021) ** 4 - ((z[:, 2] + .0635) / .0085) ** 4) * (z[:, 1] > .076); mul(lip * p['lip'], (.86, .52, .5)); mul(g(.0315, -.006, .013) * .3, (.8, .7, .72))
        if p['stubble']: mul(np.clip((-.028 - z[:, 2]) / .02, 0, 1) * np.clip(z[:, 1] / .03, 0, 1) * (z[:, 2] > -.125) * p['stubble'] * (1 - lip), (.62, .6, .62))
        return k
    r.sculpt(face, o(-.11, -.13, -.17), o(.11, .13, .125), .00185, 21000, tone, SKIN, HW, keep=lambda q: (q[:, 2] < c[2] + .068), name='head')
    for s in (-1, 1):
        e = o(s * .0315, .0715, .0005)
        def eye(q, e=e): t = np.linalg.norm((q - e)[:, [0, 2]] - V(0, -.0003), axis=1); front = q[:, 1] > e[1]; return np.where((front & (t < .0023))[:, None], V(8, 8, 9), np.where((front & (t < .0057))[:, None], rgb(p['iris']) * np.clip(1.25 - t / .0095, .4, 1.2)[:, None], V(226, 219, 212)))
        r.sculpt(ball(e, .0127), e - .016, e + .016, .0011, 1800, eye, EYE, 'head', keep=lambda q, e=e: q[:, 1] > e[1] + .002, name='eyes', most=1)
        r.sculpt(lambda q, s=s: np.maximum(face(q) - .0016 - .0009 * np.sin(q[:, 0] * 2600 + q[:, 2] * 1500), join(pill(o(s * .0125, .09, .0215), o(s * .034, .085, .0285 * p['browhigh']), .0042 * p['browthick'], .0036 * p['browthick']), pill(o(s * .034, .085, .0285 * p['browhigh']), o(s * .0485, .068, .0225), .0036 * p['browthick'], .0016), k=.004)(q)), o(s * .031 - .03, .05, .005), o(s * .031 + .03, .115, .045), .0013, 900, '#ffffff', HAIR, 'head', keep=lambda q: face(q) > .0004, name='brows', most=1)
    strands = lambda q, f=1.: .0022 * np.sin(np.arctan2(q[:, 0], q[:, 1] - c[1]) * 70 * f + noise(q * 40, 3) * 5) + .003 * (noise(q * 55, 7) - .5)
    if p['hair'] == 'short': r.sculpt(lambda q: np.maximum(face(q) - .0065 - strands(q), cut(egg(o(0, -.03, .035), (.1, .088, .085)), mirror(egg(o(.085, .01, -.012), (.03, .028, .045))), k=.01)(q)), o(-.11, -.14, -.08), o(.11, .09, .13), .0028, 5000, '#ffffff', HAIR, 'head', keep=lambda q: (face(q) > .001) & (q[:, 2] < c[2] + .075), name='hair')
    if p['hair'] == 'bun':
        r.sculpt(lambda q: np.maximum(face(q) - .009 - strands(q, .7), cut(egg(o(0, -.032, .03), (.1, .095, .1)), mirror(egg(o(.088, .012, -.012), (.03, .03, .034))), k=.01)(q)), o(-.11, -.15, -.1), o(.11, .09, .13), .0028, 5000, '#ffffff', HAIR, 'head', keep=lambda q: (face(q) > .001) & (q[:, 2] < c[2] + .075), name='hair')
        r.sculpt(lambda q: join(egg(o(0, -.122, -.042), (.036, .03, .034)), ring(o(0, -.105, -.035), (0, 1, .3), .017, .007), k=.008)(q) - .0022 * np.sin(np.arctan2(q[:, 0], q[:, 2] - c[2] + .042) * 3 + np.linalg.norm((q - o(0, -.122, -.042))[:, [0, 2]], axis=1) * 420), o(-.06, -.18, -.1), o(.06, -.07, .02), .0026, 2600, '#ffffff', HAIR, 'head', name='hair')
    if p['hair'] == 'beard' or p['beard']: r.sculpt(lambda q: np.maximum(face(q) - .0068 - strands(q, 1.4) - .004 * np.exp(-((q[:, 2] - c[2] + .1) / .03) ** 2), cut(join(egg(o(0, .035, -.085), (.082, .085, .052)), mirror(pill(o(.074, .012, -.05), o(.076, .004, .005), .012)), k=.02), egg(o(0, .105, -.0655), (.0245, .03, .0085)), mirror(egg(o(.036, .095, -.03), (.027, .05, .025))), egg(o(0, .11, -.03), (.02, .04, .0215)), k=.006)(q)), o(-.1, -.06, -.17), o(.1, .13, .02), .0024, 6000, '#ffffff', HAIR, HW, keep=lambda q: face(q) > .0008, name='beard')
    # Hard hat: shell with a raised crown, brim, and peak, plus band and chin strap.
    hc = o(0, -.006, .046); dome = lambda t: egg(hc, (.1055 + t, .128 + t, .104 + t)); up = lambda z: plane((0, 0, -1), -(c[2] + z))
    crown = both(join(dome(0), *[pill(hc + V(x, -.085, .062 - abs(x) * .3), hc + V(x, .07, .076 - abs(x) * .3), .012) for x in (-.034, 0, .034)], k=.016), up(.043), k=.002); brim = both(egg(o(0, .008, .043), (.123, .158, .02)), up(.043), k=.002); hat = cut(join(crown, brim, k=.012), both(dome(-.004), up(.03)), k=.001)
    r.sculpt(hat, o(-.14, -.17, .03), o(.14, .19, .17), .0028, 6500, '#ffffff', HAT, 'head', keep=lambda q: dome(-.002)(q) > 0, name='hat'); r.sculpt(both(dome(-.003), span(2, c[2] + .044, c[2] + .05)), o(-.12, -.15, .03), o(.12, .14, .06), .003, 300, '#17181a', RUBBER, 'head', name='hat'); r.sculpt(cut(both(egg(o(0, -.006, .036), (.091, .112, .06)), lambda q: np.abs(q[:, 2] - c[2] - .038) - .011), egg(o(0, -.006, .036), (.087, .108, .06))), o(-.12, -.14, .02), o(.12, .14, .06), .003, 1200, '#24262a', RUBBER, 'head', name='hat', most=1)
    r.sculpt(lambda q: np.maximum(hat(q) - .0013, block(o(0, .13, .083), (.036, .1, .022), .004)(q)), o(-.03, .06, .06), o(.03, .15, .11), .0022, 400, '#1f6f8b', CLEAN, 'head', name='hat', most=1)
    r.kit('head', lambda k: safety(k, o, p), 'glasses'); r.kit('chest', lambda k: gear(k, r, f0), 'gear')
    if p['radio']: r.kit('hips', lambda k: belt(k, f0), 'belt')
    return r

def surface(f0, x, z, y0=.0, front=1):
    """Depth of the body's front, or back, at a point."""
    y = np.linspace(0, .3, 200) * front; d = f0(np.c_[np.full(200, x), y, np.full(200, z)]); return y[np.argmax(d > 0)]
def safety(k, o, p):
    """Wraparound safety glasses, ear defender clips, and hat badge."""
    if k.lod < 2:
        a = np.radians(np.linspace(18, 162, [25, 9][k.lod])); lens = lambda z, R=1.: [o(.0665 * math.cos(t) * R, .0265 + .0725 * math.sin(t) * R, z) for t in a]; hi, lo = lens(.019), lens(-.014, .985)
        for i in range(len(a) - 1 if p['shades'] else 0):
            if abs(math.degrees((a[i] + a[i + 1]) / 2) - 90) < 4: continue
            n = unit(V(math.cos(a[i]), math.sin(a[i]), 0)); k.add([hi[i], hi[i + 1], lo[i + 1], lo[i]], [n] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], '#30363a', GLASS)
        k.tube([q + V(0, 0, .001) for q in hi], .0024, '#17191c', CLEAN, seg=6)
        for s in (-1, 1): k.tube([o(s * .064, .049, .018), o(s * .074, .03, .014), o(s * .0815, -.012, .012), o(s * .083, -.035, .0)], .0022, '#17191c', CLEAN, seg=5); k.tube([o(s * .008, .1015, -.004), o(s * .0045, .108, .006)], .0016, '#17191c', CLEAN, seg=5) if k.lod == 0 else None
        for s in (-1, 1): k.box(o(s * .1045, -.006, .062), (.012, .03, .022), '#2a2c30', CLEAN, bevel=.003)
def gear(k, r, f0):
    """Gas detector on the chest, radio with a coiled microphone, ID card."""
    y = surface(f0, .085, 1.3) + .022; k.box((.085, y + .012, 1.3), (.052, .026, .082), '#f0b21c', CLEAN, bevel=.006); k.box((.085, y + .026, 1.313), (.034, .004, .022), '#1c2a22', SCREEN, bevel=.001)
    if k.lod == 0: [k.box((.085 + x, y + .026, 1.282), (.009, .004, .009), '#25282b', CLEAN, bevel=.002) for x in (-.012, .012)]; k.box((.085, y + .012, 1.345), (.03, .018, .012), '#b3261c', CLEAN, bevel=.003); k.box((.085, y - .004, 1.31), (.018, .012, .05), 'steel', GALV, bevel=.002)
    y = surface(f0, -.09, 1.35) + .02; k.box((-.09, y + .012, 1.35), (.04, .024, .058), '#1b1d20', CLEAN, bevel=.007)
    if k.lod == 0:
        [k.box((-.09, y + .0245, 1.338 + i * .006), (.026, .003, .0022), '#3d4147', CLEAN, bevel=0) for i in range(5)]
        t = np.linspace(0, 1, 90); base = np.array([[-.09 - .05 * math.sin(math.pi * u) - .035 * u, surface(f0, -.1 - .03 * u, 1.32 - .28 * u) + .024, 1.32 - .29 * u] for u in np.linspace(0, 1, 9)]); q = np.stack([np.interp(t, np.linspace(0, 1, 9), base[:, i]) for i in range(3)], 1) + np.stack([.005 * np.cos(t * 150), .005 * np.sin(t * 150), 0 * t], 1); k.tube([V(*v) for v in q], .0017, '#1b1d20', RUBBER, seg=4)
    y = surface(f0, -.07, 1.23) + .017; k.box((-.07, y, 1.23), (.056, .003, .086), '#f4f4f0', CLEAN, bevel=.001); k.box((-.07, y + .002, 1.243), (.026, .002, .032), '#8a6a55', CLEAN, bevel=0); k.box((-.07, y + .002, 1.268), (.05, .002, .009), '#1f6f8b', CLEAN, bevel=0)
def belt(k, f0):
    """Radio on the right hip, wrench loop and pouch on the left."""
    k.box((-.185, .02, 1.0), (.034, .06, .12), '#1b1d20', CLEAN, bevel=.007); k.cyl((-.185, .036, 1.055), (-.185, .036, 1.2), .0055, '#1b1d20', RUBBER, r2=.004); k.cyl((-.185, .004, 1.055), (-.185, .004, 1.075), .008, '#2c2f33', CLEAN); k.box((.185, .0, .985), (.04, .1, .11), '#5b3d25', RUBBER, bevel=.01)
    if k.lod == 0: k.tube([V(.187, .03, 1.02), V(.189, .03, 1.075)], .007, 'red', CLEAN, seg=8); k.tube([V(.187, .005, 1.02), V(.189, .004, 1.09)], .0055, 'steel', GALV, seg=8); k.box((.189, .004, 1.095), (.012, .03, .016), 'steel', GALV, bevel=.003)

MAN = dict(shoulder=.183, hip=.092, chest=1., waist=1., hips=1., girth=1., bust=0, face=1., jaw=1., brow=1., nose=1., lips=1., neck=1., lip=.5, stubble=.5, iris='#5b4630', browhigh=1., browthick=1., hair='short', beard=0, shades=1, vest='#d7f23c', glove='#c98f3b', boot='#5a3c22', radio=1)
@rig
def worker1(lod): return person(lod, MAN)
@rig
def worker2(lod): return person(lod, {**MAN, 'shoulder': .19, 'chest': 1.08, 'waist': 1.17, 'hips': 1.05, 'girth': 1.08, 'face': 1.05, 'jaw': 1.12, 'nose': 1.14, 'brow': 1.15, 'neck': 1.1, 'beard': 1, 'stubble': 0, 'iris': '#4b6a80', 'browthick': 1.25, 'vest': '#ff6a13', 'boot': '#2b2624'})
WOMAN = {**MAN, 'shoulder': .163, 'hip': .095, 'chest': .9, 'waist': .86, 'hips': 1.04, 'girth': .9, 'bust': 1, 'face': .95, 'jaw': .86, 'brow': .6, 'nose': .86, 'lips': 1.22, 'neck': .86, 'lip': .8, 'shades': 0, 'stubble': 0, 'browthick': .72, 'browhigh': 1.1, 'hair': 'bun', 'glove': '#4d5a63'}
@rig
def worker3(lod): return person(lod, WOMAN)
@rig
def worker4(lod): return person(lod, {**MAN, 'face': .98, 'jaw': .94, 'nose': 1.12, 'lips': 1.3, 'waist': .95, 'girth': .96, 'stubble': .2, 'shades': 0, 'iris': '#33241a', 'vest': 0, 'boot': '#7a5330', 'glove': '#30343a'})
