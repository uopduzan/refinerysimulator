import { CRUDES, PRODUCTS, SLOP_PRICE, crudeMaterial, passes, productById } from '../sim/data';
import { GOALS } from '../sim/goals';
import { Material, add, describe, empty, fracBelow, mass, props, scaled, vol } from '../sim/material';
import { coach } from '../sim/coach';
import type { Command, apply, Drill } from '../sim/commands';
import { UNITS, unit } from '../sim/units';
import { Disaster, FIRE_CREW_COST, describeDisaster, repairCost, strainOn } from '../sim/disaster';
import { CREW_COST, Incident, Link, Machine, World } from '../sim/world';

type Kid = Node | string | null | undefined | false;
/** Small element helper. Text is always text, never markup. */
export function h(tag: string, attrs: Record<string, any> = {}, ...kids: Kid[]): HTMLElement {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'style') e.style.cssText = v; else if (k in e && k !== 'list') (e as any)[k] = v; else e.setAttribute(k, String(v)); }
  for (const c of kids) if (c != null && c !== false) e.append(c); return e;
}
export const money = (k: number, sign = false) => { const a = Math.abs(k), s = a >= 1000 ? `$${(a / 1000).toFixed(2)}M` : `$${a.toFixed(0)}k`; return (k < -0.5 ? '−' : sign && k > 0.5 ? '+' : '') + s; };
const n1 = (x: number) => x.toFixed(1), ppm = (x: number) => (x >= 10000 ? `${(x / 10000).toFixed(1)}%` : x < 10 ? `${x.toFixed(1)} ppm` : `${x.toFixed(0)} ppm`);
/** The one or two numbers that matter for a stream. */
export function gist(m: Material): string {
  const p = props(m); if (p.vol < 1e-6) return ''; if (p.gas > 0.6) return p.h2s > 0.002 ? `${(p.h2s * 100).toFixed(1)}% hydrogen sulfide` : 'Sulfur free';
  const q = p.t90 < 420 ? `octane ${n1(p.octane)}, ` : p.t90 < 760 && p.cetane ? `cetane ${p.cetane.toFixed(0)}, ` : ''; return `${q}sulfur ${ppm(p.sulfurPpm)}`;
}
export interface Actions {
  act: (c: Command) => ReturnType<typeof apply>; visit: (i: Incident) => void; fight: (d: Disaster) => void; /** Start a practice job and go to it. */ drill: (k: Drill) => true | string; quality: (v?: string) => string; sound: (v?: boolean) => boolean;
  world: () => World; select: (s: Machine | Link | null) => void; tool: (t: string | null) => void; current: () => string | null; speed: (n?: number) => number; xray: (v?: boolean) => boolean; remove: () => void; selection: () => Machine | Link | null; start: (kind: string) => void; hasSave: () => boolean; walk: (v?: boolean) => boolean; refresh: () => void; focus: (m: Machine) => void;
}
const SPEEDS = [0, 1, 3, 8];

export class UI {
  root = document.getElementById('ui')!; badgeRoot = document.getElementById('badges')!;
  private live: (() => void)[] = []; private side = h('aside', { className: 'panel', id: 'side' }); private goal = h('section', { className: 'panel', id: 'goal' }); private log = h('div', { id: 'log', role: 'status' }); private tip = h('div', { className: 'panel', id: 'tip' }); private hoverBox = h('div', { className: 'panel', id: 'hover' });
  private bar = h('nav', { className: 'panel', id: 'build' }); private top = h('header', { className: 'panel', id: 'top' }); private modal: HTMLElement | null = null; private topLive: (() => void)[] = []; private badges = new Map<number, { el: HTMLElement; dot: HTMLElement; txt: HTMLElement }>(); private goalKey = ''; private logKey = ''; private barKey = '';
  constructor(private a: Actions, private icons: Record<string, string>) { this.root.append(this.top, this.goal, this.side, this.log, this.bar, this.tip, this.hoverBox); this.tip.hidden = this.side.hidden = this.hoverBox.hidden = true; this.buildTop(); }

  private buildTop() {
    const stat = (label: string, f: () => [string, string?], hide = false) => { const b = h('b'), s = h('span', {}, label); this.topLive.push(() => { const [t, c] = f(); b.textContent = t; b.className = c ?? ''; }); return h('div', { className: 'stat' + (hide ? ' hide' : '') }, b, s); }, w = () => this.a.world();
    const speeds = SPEEDS.map((n, i) => { const b = h('button', { title: n ? `${n}x speed` : 'Pause (Space)', 'aria-label': n ? `${n}x speed` : 'Pause', onclick: () => this.a.speed(n) }, n ? `${n}x` : 'Pause'); this.topLive.push(() => b.classList.toggle('on', this.a.speed() === SPEEDS[i])); return b; });
    const xr = h('button', { title: 'See inside the units (V)', onclick: () => this.a.xray(!this.a.xray()) }, 'X-ray'); this.topLive.push(() => xr.classList.toggle('on', this.a.xray()));
    const wk = h('button', { title: 'Switch between the blueprint and the site (Tab)', onclick: () => { this.a.walk(!this.a.walk()); (document.activeElement as HTMLElement)?.blur(); } }); this.topLive.push(() => { const t = this.a.walk() ? 'Blueprint' : 'Walk the site'; if (wk.textContent !== t) wk.textContent = t; wk.classList.toggle('on', this.a.walk()); });
    this.top.append(stat('Cash', () => [money(w().cash), w().cash < 0 ? 'bad' : '']), stat('Profit per day, now', () => [money(w().rate, true), w().rate < 0 ? 'bad' : 'ok']), stat('Time', () => [`Day ${Math.floor(w().day) + 1}, ${String(Math.floor(w().hour)).padStart(2, '0')}:00`]),
      ...CRUDES.map(c => stat(c.name, () => [`$${w().crudePrice[c.id].toFixed(2)}`], true)), h('div', { className: 'gap' }), h('div', { className: 'set' }, ...speeds), h('div', { className: 'set' }, wk, xr, h('button', { title: 'Where the money goes (F)', onclick: () => this.finance() }, 'Finances'), h('button', { onclick: () => this.menu() }, 'Menu')));
  }
  private buildBar() {
    const w = this.a.world(), cur = this.a.current(), next = w.goal === 0 && !w.sandbox && !cur ? coach(w).build : undefined, key = [cur, next, [...w.unlocked].join(), w.sandbox, UNITS.map(u => w.cash >= u.cost).join()].join('|'); if (key === this.barKey) return; this.barKey = key;
    this.bar.replaceChildren(...UNITS.map((u, i) => { const open = w.canBuild(u.type), k = '1234567890-='[i]; return h('button', { className: [cur === u.type ? 'on' : '', open ? '' : 'locked', next === u.type ? 'next' : ''].join(' '), disabled: !open || w.cash < u.cost, 'aria-label': `${u.name}, ${money(u.cost)}`, onclick: () => this.a.tool(cur === u.type ? null : u.type), onpointerenter: (e: PointerEvent) => this.hover(e.clientX, 0, [h('b', {}, `${u.name}, ${money(u.cost)}`), h('p', { className: 'soft' }, open ? u.blurb : 'Locked. Complete goals to unlock it.')], true), onpointerleave: () => this.hover(0, 0, null) }, h('img', { src: this.icons[u.type], alt: '' }), h('span', {}, u.name), k ? h('kbd', {}, k) : null); }));
  }
  hover(x: number, y: number, kids: Kid[] | null, bar = false) { this.hoverBox.hidden = !kids; if (!kids) return; this.hoverBox.replaceChildren(...(kids.filter(Boolean) as Node[])); const s = this.hoverBox.style; s.left = `${Math.max(8, Math.min(innerWidth - 310, x + (bar ? -140 : 16)))}px`; if (bar) { s.top = 'auto'; s.bottom = '124px'; } else { s.bottom = 'auto'; s.top = `${Math.min(innerHeight - 110, y + 16)}px`; } }
  hint(t: string | null, bad = false) { this.tip.hidden = !t; if (t) { this.tip.textContent = t; this.tip.className = 'panel' + (bad ? ' warn' : ''); } }

  // ---- inspector ----
  inspect(sel: Machine | Link | null) { const at = this.side.scrollTop; this.live = []; this.side.hidden = !sel; if (!sel) return; this.side.replaceChildren(h('h2', {}, 'path' in sel ? 'Pipe' : unit(sel.type).name, h('button', { 'aria-label': 'Close', onclick: () => this.a.select(null) }, '×')), h('div', { className: 'body' }, ...('path' in sel ? this.pipe(sel) : this.machine(sel)))); this.live.forEach(f => f()); this.side.scrollTop = at; }
  private text(tag: string, f: () => string, cls?: () => string, attrs = {}) { const e = h(tag, attrs); this.live.push(() => { e.textContent = f(); if (cls) e.className = cls(); }); return e; }
  /** Stress, and the repair button once a unit is damaged. */
  private harm(m: Machine) {
    const t = h('p', { className: 'warn' }), b = h('button', { className: 'main', style: 'margin-top:6px', onclick: () => { const r = this.a.act({ do: 'repair', id: m.id }); if (typeof r === 'string') this.hint(r, true); } }), box = h('div', { style: 'margin-top:6px' }, t, b);
    this.live.push(() => { const fire = this.a.world().disasters.some(d => d.machine === m.id); box.hidden = m.damage <= 0 && m.strain < 0.05; t.textContent = m.damage > 0 ? `Damage ${Math.round(m.damage * 100)}%` : `Stress ${Math.round(m.strain * 100)}%. ${strainOn(m)?.why ?? 'Easing off.'}`; b.hidden = m.damage <= 0 || m.mend > 0 || fire; const s = `Repair, ${money(repairCost(m))}`; if (b.textContent !== s) b.textContent = s; }); return box;
  }
  private jamLine(m: Machine) { const t = h('p', { className: 'warn' }), b = h('button', { style: 'margin-top:6px', onclick: () => { const j = this.a.world().jam(m); if (j) this.a.focus(j.at); } }, 'Show me'), box = h('div', { style: 'margin-top:6px' }, t, b); this.live.push(() => { const j = m.limit ? this.a.world().jam(m) : null; box.hidden = !j; if (j) { t.textContent = j.text; b.hidden = j.at === m; } }); return box; }
  private meter(f: () => number, cls: () => string = () => '') { const i = h('i'), b = h('div', { className: 'bar' }, i); this.live.push(() => { i.style.width = `${Math.max(0, Math.min(100, f() * 100))}%`; b.className = `bar ${cls()}`; }); return b; }
  private check(label: string, help: string, get: () => boolean, set: (v: boolean) => void) { return h('label', { className: 'row', style: 'justify-content:flex-start;align-items:flex-start;cursor:pointer' }, h('input', { type: 'checkbox', checked: get(), style: 'width:20px;height:20px;accent-color:var(--go);flex:none;margin:0', onchange: (e: Event) => set((e.target as HTMLInputElement).checked) }), h('span', {}, label, h('small', { className: 'soft', style: 'display:block;font-size:13px' }, help))); }
  private stream(name: string, flow: () => number, mat: () => Material, linked: () => boolean) { const dot = h('span', { className: 'dot' }); this.live.push(() => { dot.style.background = vol(mat()) > 1e-6 ? describe(mat()).color : '#55524b'; }); return h('div', { className: 'port' }, dot, h('span', {}, name), this.text('b', () => (linked() ? `${n1(flow())} kb/d` : 'Not connected'), () => 'num' + (linked() ? '' : ' warn')), this.text('small', () => { const d = describe(mat()); return d.name === 'Empty' ? 'Empty' : `${d.name}, ${gist(mat())}`; })); }
  private specs(p: { check: (m: Material) => { label: string; ok: boolean; have: string; need: string }[] }, mat: () => Material) { const box = h('div', { className: 'slot spec' }); this.live.push(() => { box.replaceChildren(...(vol(mat()) < 1e-6 ? [h('span', { style: 'grid-column:1/5' }, 'No product to test yet')] : p.check(mat()).flatMap(s => [h('b', { className: s.ok ? 'ok' : 'bad' }, s.ok ? '✓' : '✗'), h('span', {}, s.label), h('b', { className: 'num ' + (s.ok ? '' : 'bad') }, s.have), h('span', { className: 'num soft' }, s.need)]))); }); return box; }
  private pipe(l: Link): Kid[] {
    const w = this.a.world(); return [h('p', {}, `${unit(w.byId(l.a).type).name} to ${unit(w.byId(l.b).type).name}`), h('div', { className: 'slot' }, this.stream('Contents', () => l.flow, () => l.sample, () => true)),
      this.check('Overflow only', 'Carries only what the source’s other pipes cannot take. Good for sending surplus to a dock.', () => !!l.overflow, v => this.a.act({ do: 'overflow', id: l.id, on: v })), h('button', { onclick: () => this.a.remove() }, 'Remove pipe (Del)')];
  }
  private machine(m: Machine): Kid[] {
    const w = this.a.world(), u = unit(m.type), out: Kid[] = [], put = (key: string, value: number | string | boolean) => this.a.act({ do: 'set', id: m.id, key, value }), linked = (o: boolean, i: number) => () => w.links.some(l => (o ? l.a === m.id && l.ap === i : l.b === m.id && l.bp === i));
    out.push(h('p', { className: 'soft' }, u.blurb), h('div', { className: 'slot' }, this.text('div', () => m.text, () => `status ${m.level}`), h('div', { className: 'row', style: 'margin-top:6px' }, this.meter(() => (m.built < 1 ? m.built : m.util), () => m.level === 'idle' ? '' : m.level), this.text('span', () => (m.built < 1 ? 'Drones at work' : m.type === 'tank' ? `${vol(m.ins[0].m).toFixed(0)} of 150 kb` : `${(m.util * 100).toFixed(0)}% of ${u.cap} kb/d`), () => 'num')), h('style', {}, '#side .slot>.row>.bar{flex:1}'), this.jamLine(m), this.harm(m)));
    if (m.type === 'terminal') {
      const cut = [['Gas', 90, '#a9c4ff'], ['Naphtha', 315, '#ffc94d'], ['Kerosene', 500, '#5fd6b0'], ['Diesel', 670, '#4fae5a'], ['Residue', 9999, '#5a3a2c']] as const;
      out.push(h('div', { className: 'pick' }, ...CRUDES.map(c => { const p = props(crudeMaterial(c.id)); let prev = 0; const bars = cut.map(([n, t, col]) => { const f = fracBelow(crudeMaterial(c.id), t), v = f - prev; prev = f; return h('i', { title: `${n} ${(v * 100).toFixed(0)}%`, style: `width:${v * 100}%;background:${col}` }); }); return h('button', { className: m.set.crude === c.id ? 'on' : '', onclick: () => { put('crude', c.id); this.inspect(m); } }, h('b', {}, c.name), this.text('span', () => `$${w.crudePrice[c.id].toFixed(2)}`, () => 'num'), h('small', {}, `${c.note} ${p.api.toFixed(0)}° API, sulfur ${ppm(p.sulfurPpm)}`), h('span', { className: 'crude' }, ...bars)); })), h('p', { className: 'soft', style: 'font-size:13px' }, 'Bars show gas, naphtha, kerosene, diesel, and residue, left to right.'));
    }
    if (m.type === 'dock') {
      const cur = productById(String(m.set.product)); if (cur) out.push(h('b', {}, `${cur.name} specification`), this.specs(cur, () => m.ins[0].m));
      out.push(h('div', { className: 'pick' }, ...PRODUCTS.map(p => { const s = h('small'); this.live.push(() => { const b = m.ins[0].m; if (vol(b) < 1e-4) { s.textContent = 'Nothing to test yet'; s.className = 'soft'; } else { const bad = p.check(b).filter(x => !x.ok); s.textContent = bad.length ? `Fails: ${bad.map(x => x.label[0].toLowerCase() + x.label.slice(1)).join(', ')}` : 'Meets specification'; s.style.color = m.set.product === p.id ? '' : bad.length ? '#d0a79f' : 'var(--ok)'; } }); return h('button', { className: m.set.product === p.id ? 'on' : '', onclick: () => { put('product', p.id); put('auto', false); this.inspect(m); } }, h('span', {}, p.name), this.text('span', () => `$${w.netPrice(p.id).toFixed(0)}`, () => 'num'), s); })), this.check('Pick the best grade for me', 'Sells as the highest-priced product it qualifies for. Choosing a product above turns this off.', () => !!m.set.auto, v => put('auto', v)), this.check('Hold off-spec product', `Off, it sells as slop for about $${SLOP_PRICE}. On, it backs up instead.`, () => !!m.set.hold, v => put('hold', v)));
    }
    if (m.type === 'tank') out.push(this.check('Outlet open', 'Close it to store product and sell later.', () => !!m.set.open, v => put('open', v)));
    if (m.type === 'reformer') {
      const b = h('button', { onclick: () => { this.a.act({ do: 'regenerate', id: m.id }); this.inspect(m); } }, 'Regenerate for $150k, 24 h offline') as HTMLButtonElement; this.live.push(() => { b.disabled = m.offline > 0 || w.cash < 150; });
      out.push(h('div', { className: 'slot' }, h('div', { className: 'row' }, h('span', {}, 'Catalyst life used'), this.text('b', () => `${(m.age * 100).toFixed(0)}%`)), this.meter(() => m.age, () => (m.age > 1 ? 'bad' : m.age > 0.75 ? 'warn' : 'ok'))), b, this.check('Regenerate automatically', 'When the catalyst reaches 100%.', () => !!m.set.auto, v => put('auto', v)));
    }
    if (m.type === 'blender') {
      const mix = () => { const r = empty(); m.ins.forEach((b, i) => { const v = vol(b.m); if (v > 1e-6) add(r, scaled(b.m, 1 / v), m.set.mix ? Math.max(0, m.inFlow[i]) : Number(m.set[`r${i}`])); }); return r; };
      out.push(this.check('Use whatever arrives', 'Ignores the recipe and blends every stream as it comes, so nothing backs up.', () => !!m.set.mix, v => { put('mix', v); this.inspect(m); }), h('b', {}, 'This blend against Gasoline 87'), this.specs(PRODUCTS[0], mix));
      if (!m.set.mix) out.push(h('button', { onclick: () => { const r = suggest(w, m, put); if (r) this.inspect(m); else this.hint('No recipe from these components makes on-spec gasoline.', true); } }, 'Suggest a gasoline recipe'));
    }
    if (!(m.type === 'blender' && m.set.mix)) for (const c of u.controls) {
      const v = h('b', {}, `${m.set[c.key]}${c.unit}`), name = m.type === 'blender' ? this.text('span', () => { const b = m.ins[Number(c.key[1])].m; return `${c.label}: ${describe(b).name}`; }) : h('span', {}, c.label);
      out.push(h('label', { className: 'ctl', style: 'display:block' }, h('div', { className: 'row' }, name, v), h('input', { type: 'range', min: c.min, max: c.max, step: c.step, value: m.set[c.key], oninput: (e: Event) => { put(c.key, Number((e.target as HTMLInputElement).value)); v.textContent = `${m.set[c.key]}${c.unit}`; } }), c.help ? h('p', { className: 'soft' }, c.help) : null));
    }
    if (m.ins.length) out.push(h('div', { className: 'slot' }, ...u.ins.map((p, i) => this.stream(p.name, () => m.inFlow[i], () => m.ins[i].m, linked(false, i)))));
    if (m.outs.length) out.push(h('div', { className: 'slot' }, ...u.outs.map((p, i) => this.stream(p.name, () => m.outFlow[i], () => m.outs[i].m, linked(true, i)))));
    out.push(h('button', { onclick: () => this.a.remove() }, `Demolish, refund ${money(u.cost * 0.8)} (Del)`)); return out;
  }

  // ---- panels ----
  private goals() {
    const w = this.a.world(), g = w.sandbox ? undefined : GOALS[w.goal], c = w.contract, key = [w.goal, c?.product, c?.accepted, c?.volume, w.sandbox].join('|');
    if (key !== this.goalKey) {
      this.goalKey = key; const kids: Kid[] = [h('h2', {}, g ? g.title : w.sandbox ? 'Free build' : 'All goals complete')];
      const body = h('div', { className: 'body' }, g && w.goal === 0 ? h('div', { className: 'slot', id: 'coach' }, h('b', { className: 'ok' }, 'Do this next'), h('p')) : null, g ? h('ol', {}, ...g.steps.map(s => h('li', {}, s))) : h('p', {}, w.sandbox ? 'Every unit is unlocked and there are no goals. Change anything.' : 'Keep improving the plant, or try the sandbox.'), g ? h('div', {}, h('div', { className: 'bar' }, h('i')), h('span', { className: 'soft' })) : null, g ? h('p', { className: 'soft' }, [g.reward ? `Reward ${money(g.reward)}` : '', g.unlock.length ? `unlocks ${g.unlock.map(u => unit(u).name).join(', ')}` : ''].filter(Boolean).join(', ')) : null);
      if (c) body.append(h('div', { className: 'slot', id: 'contract' }, h('b', {}, `Contract: ${c.volume} kb of ${productById(c.product)!.name}`), h('p', { className: 'soft' }), c.accepted ? h('div', { className: 'bar ok' }, h('i')) : h('button', { className: 'main', style: 'margin-top:6px', onclick: () => { this.a.act({ do: 'contract' }); this.goalKey = ''; } }, 'Accept'))); kids.push(body); this.goal.replaceChildren(...(kids.filter(Boolean) as Node[]));
    }
    if (g && w.goal === 0) this.goal.querySelector('#coach p')!.textContent = coach(w).text;
    if (g) { (this.goal.querySelector('.bar i') as HTMLElement).style.width = `${Math.min(100, g.progress(w) * 100)}%`; this.goal.querySelector('.bar + .soft')!.textContent = g.count(w); }
    if (c) { const e = this.goal.querySelector('#contract')!; e.querySelector('p')!.textContent = c.accepted ? `${c.done.toFixed(0)} kb delivered, ${Math.max(0, c.due - w.day).toFixed(1)} days left, bonus ${money(c.bonus)}` : `Deliver in ${c.due} days for a ${money(c.bonus)} bonus. Missing it costs ${money(c.bonus * 0.3)}.`; const i = e.querySelector('.bar i') as HTMLElement | null; if (i) i.style.width = `${Math.min(100, (c.done / c.volume) * 100)}%`; }
  }
  private hud = h('div', { id: 'hud' }, h('div', { id: 'job' }), h('section', { id: 'tour', hidden: true }), h('i', { id: 'cross' }), h('div', { id: 'aim' }), h('p', { id: 'walkkeys' }));
  /** Swap between blueprint panels and the walking view. */
  field(on: boolean) { document.body.classList.toggle('field', on); if (on) this.root.append(this.hud); else this.hud.remove(); }
  aim(kids: Kid[] | null, keys: string) { this.hud.querySelector('#aim')!.replaceChildren(...((kids ?? []).filter(Boolean) as Node[])); const k = this.hud.querySelector('#walkkeys')!; if (k.textContent !== keys) k.textContent = keys; }
  tour(kids: Kid[] | null) { const e = this.hud.querySelector('#tour') as HTMLElement; e.hidden = !kids; e.replaceChildren(...((kids ?? []).filter(Boolean) as Node[])); }
  job(kids: Kid[] | null) { this.hud.querySelector('#job')!.replaceChildren(...((kids ?? []).filter(Boolean) as Node[])); }
  private alerts = h('section', { className: 'panel', id: 'alerts' }); private alertKey = '-';
  private incidents() {
    const w = this.a.world(), hurt = w.machines.filter(m => m.damage > 0 && !w.disasters.some(d => d.machine === m.id)), tense = w.machines.filter(m => m.strain >= 0.4 && m.damage <= 0), key = [...w.disasters.map(d => `${d.id}${d.kind}${d.crew ? (w.day >= d.crew ? 'here' : 'c') : ''}${d.blown}`), ...hurt.map(m => `h${m.id}${m.mend > 0}`), ...tense.map(m => `t${m.id}${strainOn(m)?.why}`), ...w.incidents.map(i => `${i.id}${i.crew ? 'c' : ''}`)].join();
    for (const d of w.disasters) { const e = this.alerts.querySelector(`[data-fire="${d.id}"]`); if (!e) continue; (e.querySelector('.bar i') as HTMLElement).style.width = `${d.heat * 100}%`; e.querySelector('.risk')!.textContent = d.boom > 0.02 ? `${d.machine ? 'Explosion' : 'Spread'} risk ${Math.round(d.boom * 100)}%` : ''; }
    for (const m of tense) { const e = this.alerts.querySelector(`[data-tense="${m.id}"] .bar i`) as HTMLElement | null; if (e) e.style.width = `${m.strain * 100}%`; } if (key === this.alertKey) return; this.alertKey = key; if (!this.alerts.parentNode) this.goal.after(this.alerts); this.alerts.hidden = !w.incidents.length && !w.disasters.length && !hurt.length && !tense.length; const send = (c: Command) => () => { const r = this.a.act(c); if (typeof r === 'string') this.hint(r, true); };
    this.alerts.replaceChildren(
      ...w.disasters.map(d => h('div', { className: 'body fire', 'data-fire': d.id }, h('b', { className: 'bad' }, describeDisaster(w, d)), h('div', { className: 'bar bad' }, h('i')), d.drill ? h('p', { className: 'soft' }, 'A drill. Nothing is damaged and nothing is lost.') : null, h('p', { className: 'warn risk' }), h('div', { className: 'acts' }, h('button', { className: 'main', onclick: () => this.a.fight(d) }, 'Fight it on site'), d.crew ? h('p', { className: 'info' }, w.day >= d.crew ? 'Fire crew is spraying water.' : 'Fire crew is on the way.') : h('button', { onclick: send({ do: 'firecrew', id: d.id }) }, d.drill ? 'Send the fire crew' : `Send the fire crew, $${FIRE_CREW_COST}k`)))),
      ...hurt.map(m => h('div', { className: 'body' }, h('b', { className: 'bad' }, `${unit(m.type).name} is damaged`), m.mend > 0 ? h('p', { className: 'info' }, 'Drones are repairing it.') : h('div', { className: 'acts' }, h('button', { className: 'main', onclick: send({ do: 'repair', id: m.id }) }, `Repair, ${money(repairCost(m))}`), h('button', { onclick: () => this.a.focus(m) }, 'Show me')))),
      ...tense.map(m => h('div', { className: 'body', 'data-tense': m.id }, h('b', { className: 'warn' }, `${unit(m.type).name} is under stress`), h('div', { className: 'bar warn' }, h('i')), h('p', { className: 'soft' }, strainOn(m)?.why ?? 'It is cooling down.'), h('button', { onclick: () => this.a.focus(m) }, 'Show me'))),
      ...w.incidents.map(i => h('div', { className: 'body' }, h('b', { className: 'warn' }, w.describeIncident(i)), h('p', { className: 'soft' }, i.drill ? 'A drill. Nothing is damaged and nothing is lost.' : { leak: 'Losing 10% of the flow, plus $40k a day in fines. Left alone for a day, it can catch fire.', valve: 'The line is choked to under a third of its flow.', furnace: 'Without heat the unit runs at a third of its feed.', pump: 'The unit gets only a third of its feed.' }[i.kind]), i.crew ? h('p', { className: 'info' }, 'A crew is working on it.') : h('div', { className: 'acts' }, h('button', { className: 'main', onclick: () => this.a.visit(i) }, 'Fix it on site'), h('button', { onclick: () => { const r = this.a.act({ do: 'crew', id: i.id }); if (typeof r === 'string') this.hint(r, true); } }, `Send a crew, $${CREW_COST}k`)))));
  }
  private messages() { const w = this.a.world(), show = w.messages.filter(m => w.day - m.t < 0.5).slice(-4), key = show.map(m => m.t + m.text).join(); if (key === this.logKey) return; this.logKey = key; this.log.replaceChildren(...show.map(m => h('p', { className: m.level }, m.text))); }
  private open(title: string, ...kids: Kid[]) { this.close(); this.modal = h('div', { className: 'modal', onclick: (e: Event) => { if (e.target === this.modal) this.close(); } }, h('section', { className: 'panel', role: 'dialog', 'aria-label': title }, h('h2', {}, title, h('button', { 'aria-label': 'Close', onclick: () => this.close() }, '×')), h('div', { className: 'body' }, ...kids))); this.root.append(this.modal); (this.modal.querySelector('.body button.main, .body button') as HTMLElement | null)?.focus(); }
  close() { this.modal?.remove(); this.modal = null; }
  get busy() { return !!this.modal; }
  menu() {
    const go = (label: string, kind: string, cls = '') => h('button', { className: cls, onclick: () => { this.a.start(kind); this.close(); } }, label);
    this.open('Refinery Simulator', h('h1', {}, 'Build a refinery that makes money'), h('p', {}, 'Buy crude oil, separate it, upgrade the parts nobody wants, and blend fuels that meet the specification. Every unit follows real refining chemistry, so what works in the game works for the same reason in a real plant.'),
      h('div', { className: 'acts' }, this.a.hasSave() ? go('Continue', 'continue', 'main') : null, go('New game', 'new', this.a.hasSave() ? '' : 'main'), go('Sandbox', 'sandbox'), go('Look at a simple refinery', 'simple'), go('Look at a complex refinery', 'complex'), go('Tour a complete refinery on foot', 'tour')),
      h('div', { className: 'acts', id: 'opts' }, h('span', { style: 'align-self:center' }, 'Picture quality'), ...['auto', 'low', 'medium', 'high'].map(q => h('button', { className: this.a.quality() === q ? 'on' : '', onclick: (e: Event) => { this.a.quality(q); for (const b of (e.target as HTMLElement).parentElement!.querySelectorAll('button[data-q]')) b.classList.toggle('on', b === e.target); }, 'data-q': q }, q[0].toUpperCase() + q.slice(1))), this.check('Sound', 'Plant noise while you walk.', () => this.a.sound(), v => this.a.sound(v))),
      this.a.world().machines.some(m => m.built >= 1) ? h('div', { className: 'acts', id: 'drills' }, h('span', { style: 'align-self:center' }, 'Practice on site'), ...([['fire', 'Fight a fire'], ['furnace', 'Light a furnace'], ['pump', 'Start a pump'], ['leak', 'Clamp a leak'], ['valve', 'Free a valve']] as const).map(([k, t]) => h('button', { onclick: () => { const r = this.a.drill(k); if (typeof r === 'string') this.hint(r, true); this.close(); } }, t))) : null,
      h('p', { className: 'soft' }, 'New game unlocks units step by step. Sandbox gives you every unit and plenty of cash. Your game saves in this browser.'),
      h('div', { className: 'slot keys' }, ...([['Click ports', 'connect orange output to blue input'], ['Right-click', 'cancel, or put down a tool'], ['Drag', 'move the view (or W A S D)'], ['Wheel', 'zoom'], ['R', 'rotate a unit before placing it'], ['Del', 'remove what is selected'], ['V', 'X-ray view'], ['Space', 'pause'], ['F', 'finances'], ['1 to 9', 'pick a unit'], ['Tab', 'walk the site, or return']] as const).map(([k, t]) => h('span', {}, h('b', {}, k), t))));
  }
  finance() {
    const w = this.a.world(), d = w.days.at(-1), crude = d ? -(d.crude ?? 0) : 0, op = d ? w.operating(d) : 0, sold = Object.entries(w.soldLast).sort((a, b) => b[1].money - a[1].money), kb = sold.reduce((a, [, v]) => a + v.v, 0);
    const spark = (id: string, base: number) => { const hs = w.history[id], lo = Math.min(...hs, base * 0.92), hi = Math.max(...hs, base * 1.08), s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'polyline'); s.setAttribute('width', '110'); s.setAttribute('height', '22'); p.setAttribute('points', hs.map((v, i) => `${hs.length > 1 ? (i / (hs.length - 1)) * 108 + 1 : 1},${20 - ((v - lo) / (hi - lo)) * 18}`).join(' ')); p.setAttribute('fill', 'none'); p.setAttribute('stroke', '#f2b51d'); p.setAttribute('stroke-width', '1.6'); s.append(p); return s; };
    const line = (n: string, v: number, q = '', pr = '', cls = '') => h('tr', { className: cls }, h('td', {}, n), h('td', {}, q), h('td', {}, pr), h('td', { className: v < 0 ? 'bad' : '' }, money(v)));
    this.open('Finances', d ? h('table', {}, h('tr', {}, h('th', {}, 'Yesterday'), h('th', {}, 'kb'), h('th', {}, '$ per barrel'), h('th', {}, 'Total')), ...sold.map(([id, v]) => line(productById(id)?.name ?? 'Slop (off spec)', v.money, n1(v.v), (v.money / v.v).toFixed(2))), line('Crude oil', -crude), line('Running costs', d.opex ?? 0), line('Fines', d.fines ?? 0), line('Operating profit', op, n1(kb), '', 'sum')) : h('p', {}, 'Finish the first day to see where the money goes.'),
      h('table', {}, h('tr', {}, h('th', {}, 'Market'), h('th', {}, 'Trend'), h('th', {}, 'Price'), h('th', {}, 'You get')), ...[...PRODUCTS.map(p => [p.id, p.name, p.price] as const), ...CRUDES.map(c => [c.id, c.name, c.price] as const)].map(([id, n, b]) => h('tr', {}, h('td', {}, n), h('td', {}, spark(id, b)), h('td', {}, `$${(w.price[id] ?? w.crudePrice[id]).toFixed(2)}`), h('td', {}, w.price[id] ? `$${w.netPrice(id).toFixed(2)}` : 'you pay')))), h('p', { className: 'soft' }, 'Selling a lot of one product pushes its price down by up to 25%.'));
  }
  tick() { this.topLive.forEach(f => f()); this.live.forEach(f => f()); this.buildBar(); this.goals(); this.incidents(); this.messages(); }
  drawBadges(w: World, at: (m: Machine) => { x: number; y: number }, names: boolean) {
    const ids = new Set(w.machines.map(m => m.id)); for (const [id, b] of this.badges) if (!ids.has(id)) { b.el.remove(); this.badges.delete(id); }
    for (const m of w.machines) {
      let b = this.badges.get(m.id); if (!b) { const dot = h('i'), txt = h('b'); b = { el: h('div', { className: 'badge' }, dot, txt), dot, txt }; this.badgeRoot.append(b.el); this.badges.set(m.id, b); }
      const p = at(m), prod = m.type === 'dock' ? (productById(String(m.set.product))?.name ?? (m.set.product === 'slop' ? 'Slop' : 'Sales dock')) : unit(m.type).name; b.el.style.left = `${p.x}px`; b.el.style.top = `${p.y}px`; b.dot.className = m.level; const t = names ? prod : ''; if (b.txt.textContent !== t) b.txt.textContent = t; b.txt.hidden = !names;
    }
  }
  reset() { this.goalKey = this.logKey = this.barKey = ''; this.alertKey = '-'; for (const b of this.badges.values()) b.el.remove(); this.badges.clear(); }
}
/** Cheapest recipe, in 5% steps, that meets the gasoline specification with a little margin. */
export function suggest(w: World, m: Machine, put: (k: string, v: number) => void = (k, v) => { m.set[k] = v; }): boolean {
  const unitMix = m.ins.map(b => (vol(b.m) > 1e-5 ? scaled(b.m, 1 / vol(b.m)) : null)), worth = unitMix.map(x => (x ? Math.max(SLOP_PRICE, ...PRODUCTS.filter(p => p.id !== 'gasoline' && passes(p, x)).map(p => w.price[p.id])) + Math.max(0, props(x).octane - 87) * 1.2 : 0));
  let best = Infinity, pick: number[] | null = null;
  for (let a = 0; a <= 20; a++) for (let b = 0; a + b <= 20; b++) for (let c = 0; a + b + c <= 20; c++) {
    const r = [a, b, c, 20 - a - b - c]; if (r.some((x, i) => x && !unitMix[i])) continue; const cost = r.reduce((t, x, i) => t + x * worth[i], 0); if (cost >= best) continue;
    const mix = empty(); r.forEach((x, i) => { if (x) add(mix, unitMix[i]!, x / 20); }); if (props(mix).octane >= 87.6 && passes(PRODUCTS[0], mix)) { best = cost; pick = r; }
  }
  if (!pick) return false; pick.forEach((x, i) => put(`r${i}`, x * 5)); return true;
}
void mass;
