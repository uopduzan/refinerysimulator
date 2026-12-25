/** Pipe routing on the tile grid. Pipes may cross at right angles but may not run on top of each other. */
export interface Cell { x: number; y: number }
export interface Use { link: number; mask: number; a: string; b: string }
export const H = 1, VERT = 2;
const DIRS = [[1, 0], [0, 1], [-1, 0], [0, -1]];
export const dirOf = (dx: number, dy: number) => DIRS.findIndex(d => d[0] === dx && d[1] === dy);
const axis = (d: number) => (d % 2 === 0 ? H : VERT);

export interface RouteQuery {
  w: number; h: number; start: Cell; startDir: number; end: Cell; endDir: number; a: string; b: string;
  blocked: (x: number, y: number) => boolean; uses: (x: number, y: number) => Use[]; stub: (x: number, y: number) => string[]; /** Tiles just in front of a connection point, where a turn would block it. */ front?: (x: number, y: number) => boolean;
}
/** The turn mask a path leaves on each tile. */
export function masks(path: Cell[], startDir: number, endDir: number): number[] {
  return path.map((c, i) => {
    const i0 = i ? dirOf(c.x - path[i - 1].x, c.y - path[i - 1].y) : startDir;
    const o = i < path.length - 1 ? dirOf(path[i + 1].x - c.x, path[i + 1].y - c.y) : endDir;
    return axis(i0) | axis(o);
  });
}
export function route(q: RouteQuery): Cell[] | null {
  const key = (x: number, y: number, d: number) => (y * q.w + x) * 4 + d, size = q.w * q.h * 4;
  const cost = new Float64Array(size).fill(Infinity), from = new Int32Array(size).fill(-1), done = new Uint8Array(size);
  const heap: [number, number][] = [];
  const push = (f: number, k: number) => { heap.push([f, k]); let i = heap.length - 1; while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
  const pop = () => { const top = heap[0], last = heap.pop()!; if (heap.length) { heap[0] = last; let i = 0; for (;;) { const l = 2 * i + 1, r = l + 1; let s = i; if (l < heap.length && heap[l][0] < heap[s][0]) s = l; if (r < heap.length && heap[r][0] < heap[s][0]) s = r; if (s === i) break; [heap[s], heap[i]] = [heap[i], heap[s]]; i = s; } } return top; };
  const inside = (x: number, y: number) => x >= 0 && y >= 0 && x < q.w && y < q.h && !q.blocked(x, y);
  if (!inside(q.start.x, q.start.y) || !inside(q.end.x, q.end.y)) return null;
  /** Extra cost of passing a tile, or -1 if not allowed. */
  const pass = (x: number, y: number, dIn: number, dOut: number) => {
    const mask = axis(dIn) | axis(dOut); let c = dIn === dOut ? 0 : 0.7;
    for (const u of q.uses(x, y)) { if (u.a === q.a || u.b === q.b) continue; if (u.mask & mask) return -1; c += 1.5; }
    const st = q.stub(x, y);
    if (st.length && !st.includes(q.a) && !st.includes(q.b)) { if (mask !== VERT && mask !== H) return -1; c += 4; }
    if (dIn !== dOut && q.front?.(x, y)) c += 4;
    return c;
  };
  const est = (x: number, y: number) => Math.abs(x - q.end.x) + Math.abs(y - q.end.y);
  const s = key(q.start.x, q.start.y, q.startDir); cost[s] = 0; push(est(q.start.x, q.start.y), s);
  while (heap.length) {
    const [, k] = pop(); if (done[k]) continue; done[k] = 1;
    const d = k % 4, t = (k - d) / 4, x = t % q.w, y = (t - x) / q.w;
    if (x === q.end.x && y === q.end.y && (d + 2) % 4 !== q.endDir && pass(x, y, d, q.endDir) >= 0) {
      const path: Cell[] = []; let c = k;
      while (c >= 0) { const cd = c % 4, ct = (c - cd) / 4; path.push({ x: ct % q.w, y: Math.floor(ct / q.w) }); c = from[c]; }
      return path.reverse();
    }
    for (let o = 0; o < 4; o++) {
      if ((o + 2) % 4 === d) continue;
      const nx = x + DIRS[o][0], ny = y + DIRS[o][1]; if (!inside(nx, ny)) continue;
      const extra = pass(x, y, d, o); if (extra < 0) continue;
      const nk = key(nx, ny, o), nc = cost[k] + 1 + extra;
      if (nc < cost[nk]) { cost[nk] = nc; from[nk] = k; push(nc + est(nx, ny), nk); }
    }
  }
  return null;
}
