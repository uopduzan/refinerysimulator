/**
 * How people move. Every pose is worked out from what the person is doing: feet stay planted because the step length follows the speed,
 * and hands reach the exact thing they hold. No recorded animation. Model space: metres, x to the right, y up, and forward is -z.
 */
import { Quaternion, Vector3 } from 'three';

export interface Bones { names: string[]; parent: number[]; at: Vector3[] }
export class Pose { p = new Vector3(); q: Quaternion[]; constructor(n: number) { this.q = Array.from({ length: n }, () => new Quaternion()); } reset() { this.p.set(0, 0, 0); for (const q of this.q) q.identity(); return this; } }
type Side = 'L' | 'R';
/** Everything a pose can depend on. Points are in the person's own space. */
export interface Act {
  /** Seconds, for breathing and gestures. A different start per person keeps them out of step. */ t: number;
  /** Speed over the ground, negative when walking backward, and position in the step, 0 to 1. */ v: number; phase: number;
  /** Height on a ladder. */ climb: number;
  /** What the hands work on, and how far the work has come. */ at: Vector3; done: number;
  /** Driving. */ seat: { hip: number; floor: number; helm: { ahead: number; y: number; r: number; tilt: number } }; turn: number;
  /** Ground height under a foot, relative to the person. */ floor?: (x: number, z: number) => number;
}
export type Clip = 'idle' | 'gait' | 'climb' | 'valve' | 'clamp' | 'panel' | 'monitor' | 'drive' | 'talk' | 'wave' | 'point' | 'inspect' | 'fall';

const { sin, cos, PI, min, max, abs, hypot, exp } = Math, X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), FWD = new Vector3(0, 0, -1), BACK = new Vector3(0, 0, 1), rx = (a: number) => new Quaternion().setFromAxisAngle(X, a), ry = (a: number) => new Quaternion().setFromAxisAngle(Y, a), rz = (a: number) => new Quaternion().setFromAxisAngle(BACK, a);
export const ease = (x: number) => { x = min(1, max(0, x)); return x * x * (3 - 2 * x); }, table = (x: number, t: [number, number][]) => { if (x <= t[0][0]) return t[0][1]; for (let i = 1; i < t.length; i++) if (x < t[i][0]) { const [a, p] = t[i - 1], [b, q] = t[i]; return p + ((q - p) * (x - a)) / (b - a); } return t.at(-1)![1]; };
const mix = (a: number, b: number, k: number) => a + (b - a) * k, fract = (x: number) => x - Math.floor(x);
/** Metres covered in one full step cycle, and the share of the cycle each foot is on the ground, from measured walking and running. */
export const stride = (v: number) => table(abs(v), [[0, 0.5], [0.6, 0.95], [1.35, 1.42], [2.2, 1.9], [3, 2.1], [4.6, 2.7], [7, 3.5], [11, 4.5]]), duty = (v: number) => table(abs(v), [[0, 0.7], [1.35, 0.62], [2.2, 0.54], [3, 0.42], [4.6, 0.34], [7, 0.27], [11, 0.2]]);

/** Rotation that turns the rest directions (along the bone, and the way the next joint bends) into new ones. */
function turned(u0: Vector3, b0: Vector3, u: Vector3, b: Vector3) {
  const f = (u: Vector3, b: Vector3) => { const y = b.clone().addScaledVector(u, -b.dot(u)).normalize(), z = new Vector3().crossVectors(u, y); return [u.x, u.y, u.z, y.x, y.y, y.z, z.x, z.y, z.z]; }, A = f(u0, b0), B = f(u, b), m = (r: number, c: number) => B[r] * A[c] + B[3 + r] * A[3 + c] + B[6 + r] * A[6 + c];
  const [a, d, g, e, h, k, i, j, l] = [m(0, 0), m(0, 1), m(0, 2), m(1, 0), m(1, 1), m(1, 2), m(2, 0), m(2, 1), m(2, 2)], tr = a + h + l, q = new Quaternion();
  if (tr > 0) { const s = 0.5 / Math.sqrt(tr + 1); q.set((j - k) * s, (g - i) * s, (e - d) * s, 0.25 / s); } else if (a > h && a > l) { const s = 2 * Math.sqrt(1 + a - h - l); q.set(0.25 * s, (d + e) / s, (g + i) / s, (j - k) / s); } else if (h > l) { const s = 2 * Math.sqrt(1 + h - a - l); q.set((d + e) / s, 0.25 * s, (k + j) / s, (g - i) / s); } else { const s = 2 * Math.sqrt(1 + l - a - h); q.set((g + i) / s, (k + j) / s, 0.25 * s, (e - d) / s); }
  return q.normalize();
}

export class Motion {
  id: Record<string, number> = {}; private off: Vector3[]; /** Rotation and place of each bone in model space, after `solve`. */ R: Quaternion[]; M: Vector3[]; readonly n: number; readonly leg: number;
  constructor(public b: Bones) {
    this.n = b.names.length; b.names.forEach((n, i) => (this.id[n] = i)); this.off = b.at.map((p, i) => (b.parent[i] < 0 ? p.clone() : p.clone().sub(b.at[b.parent[i]]))); this.R = b.at.map(() => new Quaternion()); this.M = b.at.map(p => p.clone());
    this.leg = this.len('thighL', 'shinL') + this.len('shinL', 'footL');
  }
  at(n: string) { return this.b.at[this.id[n]]; }
  private len(a: string, b: string) { return this.at(a).distanceTo(this.at(b)); }
  /** Model-space place of every bone. Parents always come first. */
  solve(p: Pose) { for (let i = 0; i < this.n; i++) this.one(p, i); return this; }
  private one(p: Pose, i: number) { const q = this.b.parent[i]; if (q < 0) { this.R[i].copy(p.q[i]); this.M[i].copy(this.off[i]).add(p.p); } else { this.R[i].multiplyQuaternions(this.R[q], p.q[i]); this.M[i].copy(this.off[i]).applyQuaternion(this.R[q]).add(this.M[q]); } }
  private put(p: Pose, i: number, model: Quaternion) { p.q[i].copy(this.R[this.b.parent[i]]).invert().multiply(model); this.one(p, i); }
  private torso(p: Pose, hips: Quaternion, spine: Quaternion, chest: Quaternion, head: Quaternion) { const I = this.id; p.q[I.hips].copy(hips); p.q[I.spine].copy(spine); p.q[I.chest].copy(chest); p.q[I.neck].copy(head).slerp(new Quaternion(), 0.5); p.q[I.head].copy(p.q[I.neck]); for (const n of ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'clavR']) this.one(p, I[n]); }
  /** Two bones reach for a point. The joint between them points along `pole`. */
  private reach(p: Pose, up: string, low: string, end: string, goal: Vector3, pole: Vector3, bend: Vector3, last?: Quaternion) {
    const I = this.id, a = this.len(up, low), b = this.len(low, end); this.one(p, I[up]); const S = this.M[I[up]], d = goal.clone().sub(S), L = max(abs(a - b) + 0.02, min(d.length(), (a + b) * 0.9985)); d.normalize(); const e = pole.clone().addScaledVector(d, -pole.dot(d)); if (e.lengthSq() < 1e-6) e.set(0, 0, 1).addScaledVector(d, -d.z); e.normalize();
    const c = min(1, max(-1, (a * a + L * L - b * b) / (2 * a * L))), u = d.clone().multiplyScalar(c).addScaledVector(e, Math.sqrt(1 - c * c)), v = S.clone().addScaledVector(d, L).sub(S).addScaledVector(u, -a).normalize(); this.limb(p, up, low, end, u, v, e.negate(), bend); if (last) this.put(p, I[end], last); else this.one(p, I[end]);
  }
  private limb(p: Pose, up: string, low: string, end: string, u: Vector3, v: Vector3, bend: Vector3, rest: Vector3) {
    const I = this.id, u0 = this.at(low).clone().sub(this.at(up)).normalize(), v0 = this.at(end).clone().sub(this.at(low)).normalize(), h = new Vector3().crossVectors(u, bend).normalize(), h0 = new Vector3().crossVectors(u0, rest).normalize(); this.put(p, I[up], turned(u0, rest, u, bend)); this.put(p, I[low], turned(v0, new Vector3().crossVectors(h0, v0), v, h.cross(v)));
  }
  private foot(p: Pose, s: Side, ankle: Vector3, pitch: number, toe = 0, yaw = 0) { this.reach(p, 'thigh' + s, 'shin' + s, 'foot' + s, ankle, new Vector3((s === 'L' ? -1 : 1) * 0.06 - yaw * 0.3, 0.05, -1), BACK, ry(yaw).multiply(rx(pitch))); p.q[this.id['toe' + s]].copy(rx(toe)); this.one(p, this.id['toe' + s]); }
  private hand(p: Pose, s: Side, at: Vector3, pole: Vector3, grip = 0.35, twist?: Quaternion) { this.reach(p, 'arm' + s, 'fore' + s, 'hand' + s, at, pole, FWD); if (twist) { p.q[this.id['hand' + s]].copy(twist); this.one(p, this.id['hand' + s]); } this.curl(p, s, grip); }
  private curl(p: Pose, s: Side, k: number) { p.q[this.id['grip' + s]].setFromAxisAngle(BACK, (s === 'L' ? 1 : -1) * k); this.one(p, this.id['grip' + s]); }
  /** An arm by angles: how far forward and out it hangs, and the bend of the elbow. */
  private hang(p: Pose, s: Side, f: number, out: number, elbow: number, inward = 0.25, grip = 0.1) {
    const k = s === 'L' ? -1 : 1, C = this.R[this.id.chest], u = new Vector3(k * sin(out), -cos(out) * cos(f), -cos(out) * sin(f)), b = new Vector3(-k * inward, sin(f), -cos(f)); b.addScaledVector(u, -b.dot(u)).normalize(); const v = u.clone().multiplyScalar(cos(elbow)).addScaledVector(b, sin(elbow)); this.one(p, this.id['arm' + s]); for (const q of [u, v, b]) q.applyQuaternion(C); this.limb(p, 'arm' + s, 'fore' + s, 'hand' + s, u, v, b, FWD); this.one(p, this.id['hand' + s]); this.curl(p, s, grip);
  }
  /** Both feet flat, a little apart, with the weight drifting from one to the other. */
  private planted(p: Pose, a: Act, wide = 0.03, step = 0.05) { for (const s of ['L', 'R'] as const) { const k = s === 'L' ? -1 : 1, q = this.at('foot' + s), x = q.x + k * wide, z = q.z + k * step; this.foot(p, s, new Vector3(x, q.y + (a.floor?.(x, z) ?? 0), z), 0, 0, -k * 0.14); } }
  private drop(p: Pose, a: Act) { if (a.floor) p.p.y += min(0, a.floor(-0.12, 0), a.floor(0.12, 0)); }

  /** Fill a pose for one activity. */
  clip(c: Clip, p: Pose, a: Act) { p.reset(); (this as unknown as Record<string, (p: Pose, a: Act) => void>)[c](p, a); return p; }
  idle(p: Pose, a: Act) {
    const t = a.t, w = sin(t * 0.55), br = sin(t * 1.7), look = sin(t * 0.23) * sin(t * 0.31 + 2); p.p.set(0.022 * w, -0.014 - 0.006 * abs(w), 0.004 * br); this.drop(p, a); this.torso(p, rz(-0.03 * w), rz(0.025 * w).multiply(rx(-0.012 * br)), rx(0.015 * br - 0.02), ry(look * 0.5).multiply(rx(0.05 * sin(t * 0.4)))); this.planted(p, a);
    this.hang(p, 'L', 0.06 + 0.02 * br, 0.14, 0.3 + 0.02 * w); this.hang(p, 'R', 0.05 + 0.02 * br, 0.15, 0.32 - 0.02 * w);
  }
  gait(p: Pose, a: Act) {
    const v = abs(a.v), dir = a.v < 0 ? -1 : 1, D = duty(v), travel = stride(v) * D, run = ease((v - 2) / 2.2), fast = ease((v - 4.6) / 6), ph = fract(a.phase), low = this.at('footL').y, feet: { at: Vector3; pitch: number; toe: number; down: boolean }[] = [], ball = 0.138;
    // The heel leaves the ground first, and the foot rolls over the ball.
    const off = (h: number, z: number) => new Vector3(0, low - 0.03 + 0.03 + (ball * sin(h) - (low - 0.03) * (1 - cos(h))), z - ball * (1 - cos(h)) - (low - 0.03) * sin(h));
    for (const s of ['L', 'R'] as const) {
      const u = fract(ph + (s === 'R' ? 0.5 : 0)), front = -travel * mix(0.5, 0.42, run), back = front + travel, peel = mix(0.62, 0.85, run), strike = mix(0.3, -0.05, run) * min(1, v), q = this.at('foot' + s); let at: Vector3, pitch: number, toe = 0;
      if (u < D) { const k = u / D, z = front + travel * k, h = ease((k - 0.5) / 0.5) * peel * min(1, v + 0.2); at = off(h, z); pitch = -h; toe = h; const e = max(0, 1 - k / 0.18) * strike; if (e > 0) { at.y += 0.05 * e; pitch = e; } }
      else { const w = (u - D) / (1 - D), h = peel * min(1, v + 0.2), A = off(h, back), B = new Vector3(0, low + 0.05 * strike, front), e = ease(w) * 0.75 + w * 0.25; at = A.lerp(B, e); at.y += sin(PI * min(1, w * mix(1, 1.05, run))) ** mix(1.4, 1, run) * mix(0.05, 0.2, run) + run * mix(0.16, 0.36, fast) * sin(PI * ease(min(1, w * 1.35))) ; pitch = mix(-h - run * mix(0.5, 1, fast) * sin(PI * min(1, w * 1.5)), strike, ease(w * mix(1.15, 1, run))); toe = h * (1 - ease(w * 3)); }
      const x = q.x * mix(0.8, 0.45, run); at.x = x; at.z = at.z * dir + q.z; if (dir < 0) { pitch *= -0.4; toe *= 0.3; } at.y += a.floor?.(x, at.z) ?? 0; feet.push({ at, pitch, toe, down: u < D });
    }
    const bob = cos(4 * PI * (ph - (run > 0.5 ? D / 2 : 0))), hz = this.at('hips').y - this.at('thighL').y; let h = this.at('hips').y - mix(0.03, 0.075, run) - bob * mix(0.016, 0.035, run) * min(1, v); for (const f of feet) if (f.down) h = min(h, f.at.y + Math.sqrt(max(0.05, (this.leg * 0.998) ** 2 - f.at.z ** 2)) + hz);
    const sw = cos(2 * PI * ph) * dir, side = sin(2 * PI * (ph - 0.06)); p.p.set(-side * mix(0.022, 0.01, run) * min(1, v), h - this.at('hips').y, 0); const lean = (mix(0.02, 0.1, run) + fast * 0.12) * (dir > 0 ? 1 : -0.4), yaw = sw * mix(0.09, 0.16, run) * min(1, v);
    this.torso(p, ry(yaw).multiply(rx(-lean * 0.5)).multiply(rz(side * 0.03 * (1 - run))), ry(-yaw * 0.9).multiply(rx(-lean * 0.3)), ry(-yaw * 1.1).multiply(rx(-lean * 0.2)), ry(yaw).multiply(rx(lean * 0.9)));
    feet.forEach((f, i) => { f.at.x += p.p.x * 0.4; this.foot(p, i ? 'R' : 'L', f.at, f.pitch, f.toe); }); const amp = mix(0.36, 0.72, run) * min(1, v / 1.1) + fast * 0.25, mid = mix(0.02, -0.12, run), el = mix(0.34, 1.62, run); this.hang(p, 'L', mid - sw * amp, mix(0.13, 0.2, run), el + 0.22 * -sw * mix(1, 0.6, run), mix(0.2, 0.45, run), mix(0.15, 0.6, run)); this.hang(p, 'R', mid + sw * amp, mix(0.13, 0.2, run), el + 0.22 * sw * mix(1, 0.6, run), mix(0.2, 0.45, run), mix(0.15, 0.6, run));
  }
  /** Hands and feet move one after the other and rest on the rungs, which are 30 cm apart. */
  climb(p: Pose, a: Act) {
    const rung = 0.3, y = a.climb, hold = (u: number, from: number) => { const k = Math.floor(u), f = u - k, s = ease((f - 0.55) / 0.45); return { y: (k + s) * rung * 2 - y + from, off: sin(PI * s) }; }, u = y / (rung * 2), sway = sin(u * 2 * PI); p.p.set(0.025 * sway, -0.03, 0.02); this.torso(p, rx(0.05).multiply(rz(0.05 * sway)), rx(-0.06), rx(-0.04), rx(0.22));
    for (const s of ['L', 'R'] as const) { const k = s === 'L' ? -1 : 1, d = s === 'L' ? 0 : 0.5, h = hold(u + d, 1.5 - d * rung * 2), f = hold(u + 0.5 - d, 0.42 - (0.5 - d) * rung * 2); this.foot(p, s, new Vector3(k * 0.12, f.y + 0.07, -0.2 + 0.1 * f.off), 0.1 - 0.35 * f.off); this.hand(p, s, new Vector3(k * 0.2, h.y, -0.31 + 0.1 * h.off), new Vector3(k * 0.7, -1, 0.35), 0.9 * (1 - h.off)); }
  }
  /** Turning a flat handwheel: each hand pulls a third of a turn, lets go, and takes a new hold. */
  valve(p: Pose, a: Act) {
    const w = a.done * 4 * PI, R = 0.3, c = a.at, g = sin(w * 1.5), lo = max(-0.16, min(0, c.y - 1.45)); p.p.set(0.03 * g, -0.045 + lo * 0.5, 0.015); this.torso(p, ry(0.14 * g).multiply(rx(-0.05)), ry(0.1 * g).multiply(rx(-0.08)), ry(0.1 * g).multiply(rx(-0.05)), rx(-0.16)); this.planted(p, a, 0.08, 0.14);
    for (const s of ['L', 'R'] as const) { const k = s === 'L' ? 1 : 0, f = fract(w / (PI * 0.66) + k * 0.5), pull = f < 0.62, th = (pull ? mix(-0.95, 0.95, f / 0.62) : mix(0.95, -0.95, ease((f - 0.62) / 0.38))) * (s === 'L' ? 1 : -1), side = s === 'L' ? -1 : 1, lift = pull ? 0 : sin(PI * (f - 0.62) / 0.38) * 0.07; this.hand(p, s, new Vector3(c.x + side * R * cos(th), c.y + 0.03 + lift, c.z - R * sin(th) + 0.06), new Vector3(side * 0.9, -0.7, 0.4), pull ? 0.95 : 0.2); }
  }
  /** Pushing a long clamp up to an overhead pipe. `at` is the pipe. */
  clamp(p: Pose, a: Act) {
    const push = sin(a.t * 5) * 0.035 * (a.done > 0.45 ? 1 : 0), base = new Vector3(0.1, 1.02 + push, -0.27), d = a.at.clone().sub(base).normalize(), up = Math.atan2(d.y, hypot(d.x, d.z)); p.p.set(0, -0.05 + push * 0.4, 0); this.torso(p, ry(0.2), rx(0.07), rx(0.08), rx(min(0.7, up * 0.55))); this.planted(p, a, 0.09, 0.16);
    this.hand(p, 'R', base, new Vector3(0.8, -0.5, 0.8), 0.9); this.hand(p, 'L', base.clone().addScaledVector(d, 0.52), new Vector3(-0.8, -0.8, 0.2), 0.9);
  }
  /** Working at a control panel: `at` is the button. */
  panel(p: Pose, a: Act) {
    const tap = max(0, sin(a.t * 3.4)) ** 3, c = a.at, low = max(-0.12, min(0, c.y - 1.3) * 0.4); p.p.set(0, -0.02 + low, 0); this.torso(p, ry(0.08), rx(-0.05 + low * 0.5), ry(0.06), rx(-0.22)); this.planted(p, a, 0.04, 0.07); this.hand(p, 'R', new Vector3(c.x + 0.02 + 0.05 * sin(a.t * 0.9), c.y - 0.03 + 0.04 * sin(a.t * 0.7), c.z + 0.17 + 0.05 * (1 - tap)), new Vector3(0.6, -1, 0.3), 0.55); this.hang(p, 'L', 0.55, 0.12, 1.35, 0.6, 0.4);
  }
  /** Both hands on the firewater monitor, leaning into the push of the water. `turn` looks up and down. */
  monitor(p: Pose, a: Act) { const k = sin(a.t * 21) * 0.004, c = a.at; p.p.set(k, -0.07, -0.03); this.torso(p, rx(-0.14), rx(-0.05), rx(0.02), rx(0.12)); this.planted(p, a, 0.07, 0.2); for (const s of ['L', 'R'] as const) { const x = s === 'L' ? -1 : 1; this.hand(p, s, new Vector3(c.x + x * 0.17 + k, c.y + a.turn * -0.08, c.z), new Vector3(x * 0.8, -0.8, 0.5), 0.95); } }
  drive(p: Pose, a: Act) {
    const { hip, floor, helm: h } = a.seat, bump = sin(a.t * 9) * 0.004 * min(1, abs(a.v) / 6), back = 0.16; p.p.set(0, hip - this.at('hips').y + bump, 0); this.torso(p, rx(back), rx(-0.04), ry(-a.turn * 0.05).multiply(rx(-0.05)), ry(-a.turn * 0.45).multiply(rx(-0.08)));
    for (const s of ['L', 'R'] as const) { const k = s === 'L' ? -1 : 1; this.foot(p, s, new Vector3(k * 0.13, max(floor + 0.1, hip - 0.68), -min(0.66, h.ahead + 0.14) - (k > 0 ? 0.03 : 0)), 0.45); const g = -0.75 * sin(a.turn * 0.9), th = k > 0 ? 0.25 + g : PI - 0.25 + g, up = sin(th) * h.r; this.hand(p, s, new Vector3(cos(th) * h.r, h.y + up * cos(h.tilt) + 0.01, -h.ahead - up * sin(h.tilt) + 0.07), new Vector3(k * 0.7, -1, 0.35), 0.95); }
  }
  talk(p: Pose, a: Act) { this.idle(p, a); const t = a.t * 0.8, g = ease(sin(t * 0.7) * 1.6); this.hang(p, 'R', 0.2 + 0.45 * g + 0.12 * g * sin(t * 5.1), 0.16 + 0.12 * g, 0.5 + 1.0 * g + 0.25 * g * sin(t * 4.3), 0.1, 0.1); p.q[this.id.head].multiply(rx(0.06 * sin(t * 3.1) * g)); }
  wave(p: Pose, a: Act) { this.idle(p, a); this.hang(p, 'R', 1.1, 1.15, 1.55 + 0.32 * sin(a.t * 8), -1.1, -0.15); p.q[this.id.handR].copy(rz(0.45)); this.one(p, this.id.handR); this.curl(p, 'R', -0.25); }
  /** Points at `at`. */
  point(p: Pose, a: Act) { this.idle(p, a); const S = this.M[this.id.armR], d = a.at.clone().sub(S).normalize(); this.hand(p, 'R', S.clone().addScaledVector(d, 0.52), new Vector3(0.5, -1, 0.3), 0.3); }
  inspect(p: Pose, a: Act) { const up = ease(sin(a.t * 0.45) * 2); p.p.set(0, -0.015, 0); this.torso(p, rz(0.02), rx(-0.03), rx(-0.03), ry(0.3 * (1 - up) * sin(a.t * 0.8)).multiply(rx(-0.42 * up + 0.12))); this.planted(p, a, 0.04, 0.04); this.hand(p, 'L', new Vector3(-0.1, 1.14, -0.31), new Vector3(-0.8, -1, 0.3), 0.6); this.hand(p, 'R', new Vector3(0.06 + 0.03 * sin(a.t * 3.3) * up, 1.19 + 0.02 * sin(a.t * 4.7) * up, -0.27 + 0.04 * (1 - up)), new Vector3(0.8, -1, 0.3), 0.6); }
  fall(p: Pose, a: Act) { p.p.set(0, -0.03, 0); this.torso(p, rx(-0.1), rx(-0.05), rx(0), rx(0.1)); this.foot(p, 'L', new Vector3(-0.1, 0.24, -0.16), -0.35); this.foot(p, 'R', new Vector3(0.1, 0.14, 0.14), -0.6); const k = sin(a.t * 7) * 0.08; this.hang(p, 'L', 0.5 + k, 0.75, 0.7, 0.3); this.hang(p, 'R', 0.45 - k, 0.75, 0.75, 0.3); }
}

/** Follows what a person does and glides from one activity to the next. */
export class Animator {
  pose: Pose; private tmp: Pose; private w = new Map<Clip, number>([['idle', 1]]); phase = Math.random(); private yaw = 0; private pitch = 0;
  constructor(public m: Motion) { this.pose = new Pose(m.n); this.tmp = new Pose(m.n); }
  weight(c: Clip) { return this.w.get(c) ?? 0; }
  /** `look` is a direction for the head, in model space. */
  step(dt: number, want: Clip, a: Act, look?: Vector3 | null, snap = false) {
    this.phase = a.phase = fract(this.phase + (abs(a.v) * dt) / stride(a.v));
    // Standing and walking share the ground clip by speed, so slow steps are small steps.
    const goal = new Map<Clip, number>(); if (want === 'gait') { const k = ease((abs(a.v) - 0.04) / 0.5); goal.set('gait', k); goal.set('idle', 1 - k); } else goal.set(want, 1);
    let sum = 0; for (const c of new Set([...this.w.keys(), ...goal.keys()])) { const g = goal.get(c) ?? 0, x = this.w.get(c) ?? 0, n = snap ? g : x + (g - x) * (1 - exp(-dt * 9)); if (n < 0.004) this.w.delete(c); else { this.w.set(c, n); sum += n; } }
    let got = 0; for (const [c, w] of this.w) { this.m.clip(c, this.tmp, a); got += w / sum; const k = min(1, w / sum / got), P = this.pose; if (k >= 1) { P.p.copy(this.tmp.p); P.q.forEach((q, i) => q.copy(this.tmp.q[i])); } else { P.p.lerp(this.tmp.p, k); P.q.forEach((q, i) => q.slerp(this.tmp.q[i], k)); } }
    const ly = look ? max(-1.15, min(1.15, Math.atan2(-look.x, -look.z))) : 0, lp = look && abs(Math.atan2(-look.x, -look.z)) < 2.2 ? max(-0.6, min(0.7, Math.atan2(look.y, hypot(look.x, look.z)))) : 0, k = 1 - exp(-dt * 6); this.yaw += ((look && abs(Math.atan2(-look.x, -look.z)) < 2.2 ? ly : 0) - this.yaw) * k; this.pitch += (lp - this.pitch) * k;
    if (abs(this.yaw) + abs(this.pitch) > 0.002) { const q = ry(this.yaw * 0.45).multiply(rx(this.pitch * 0.45)); this.pose.q[this.m.id.neck].premultiply(q); this.pose.q[this.m.id.head].premultiply(q); }
    return this.pose;
  }
}
