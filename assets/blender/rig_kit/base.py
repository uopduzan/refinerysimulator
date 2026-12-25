"""A model with moving parts: every vertex belongs to one to four bones. People bend, vehicles have wheels and booms."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import Kit, V, polar, unit, rgb, C, PAINT, CLAD, DECK, CONCRETE, CASING, HOT, FAN, LAMP, FIRE, FINS, GALV
from scenery_kit.base import GLASS, SCREEN, LEAF, BARK, CLEAN, ROCK, RUBBER, hull
import sculpt as S
SKIN, CLOTH, HAIR, HAT, EYE, FABRIC, TAPE, BODY, TAIL, CHROME, HEAD = range(18, 29)
KEEP, GRID = (1, .24, .055), (1, 1.6, 2.8)
ALL = {}; made = {}

class Rig:
    def __init__(self, lod, bones):
        """bones: name, parent, joint position in metres."""
        self.lod = lod; self.bones = bones; self.id = {b[0]: i for i, b in enumerate(bones)}; self.at = {b[0]: V(*b[2]) for b in bones}; self.parts = []; self.lamps = []; self.stats = {}
    def put(self, m, joints, weights, name=''):
        self.parts.append({**m, 'JO': joints, 'WE': weights}); self.stats[name] = self.stats.get(name, 0) + len(m['F'])
    def rigid(self, n, bone): j = np.zeros((n, 4), int); j[:, 0] = self.id[bone]; w = np.zeros((n, 4)); w[:, 0] = 1; return j, w
    def kit(self, bone, make, name='kit'):
        """Parts made with the unit kit, fixed to one bone."""
        k = Kit(self.lod); make(k); self.lamps += k.lamps
        if not k.P: return
        m = k.mesh(); self.put({a: m[a] for a in ('P', 'N', 'UV', 'COL', 'SURF', 'F')}, *self.rigid(len(m['P']), bone), name)
    def sculpt(self, f, lo, hi, h, tris, color, cls, bone, keep=None, name='', most=2, crisp=.94, reuse=None, at=0):
        """bone: a name, or a function points -> (joints, weights). most: skip from this detail level down."""
        if self.lod > most: return
        # `reuse` names a shape that repeats, such as a wheel: made once about the origin, then moved to `at`.
        got = made.get((reuse, self.lod)) if reuse else None
        if got is None: got = S.mesh(f, lo, hi, h * GRID[self.lod], max(40, int(tris * KEEP[self.lod])), keep, crisp)
        if reuse: made[reuse, self.lod] = got
        q, n = got[0] + at, got[1]; c = color(q) if callable(color) else np.tile(rgb(color) if isinstance(color, str) else color, (len(q), 1)); s = np.zeros((len(q), 2)); s[:, 0] = cls
        a = np.abs(n); uv = np.where((a[:, 2] > .7)[:, None], q[:, :2], np.where((a[:, 0] > a[:, 1])[:, None], q[:, 1:], q[:, [0, 2]])) + 8
        self.put(dict(P=q, N=n, UV=uv, COL=np.asarray(c, float), SURF=s, F=np.arange(len(q)).reshape(-1, 3)), *(self.rigid(len(q), bone) if isinstance(bone, str) else bone(q)), name)
    def mesh(self):
        o, F = 0, []; 
        for p in self.parts: F.append(p['F'] + o); o += len(p['P'])
        return {**{a: np.concatenate([p[a] for p in self.parts]) for a in ('P', 'N', 'UV', 'COL', 'SURF', 'JO', 'WE')}, 'F': np.concatenate(F)}
def rig(f): ALL[f.__name__] = f; return f
