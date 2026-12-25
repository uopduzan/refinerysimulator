/** A camera you fly: keys and mouse, or a stick and a finger on a touch screen. Distances are in tiles of 8 m. */
import * as THREE from 'three';
const KEYS: Record<string, [number, number, number]> = { KeyW: [0, 0, 1], ArrowUp: [0, 0, 1], KeyS: [0, 0, -1], ArrowDown: [0, 0, -1], KeyA: [-1, 0, 0], ArrowLeft: [-1, 0, 0], KeyD: [1, 0, 0], ArrowRight: [1, 0, 0], KeyE: [0, 1, 0], Space: [0, 1, 0], KeyQ: [0, -1, 0], KeyC: [0, -1, 0] };
export class Fly {
  on = false; yaw = 0; pitch = 0; speed = 2; private keys = new Set<string>(); private v = new THREE.Vector3(); private stick = { id: -1, x: 0, y: 0, dx: 0, dy: 0 }; private look = { id: -1, x: 0, y: 0 }; private lift = 0; private fast = false;
  constructor(private cam: THREE.PerspectiveCamera, private el: HTMLCanvasElement, private changed: (on: boolean) => void, private ui: { stick: HTMLElement; up: HTMLElement; down: HTMLElement }) {
    addEventListener('keydown', e => { if (!this.on || e.ctrlKey || e.metaKey || e.altKey) return; if (e.code === 'Escape') { this.stop(); return; } this.fast = e.shiftKey; if (KEYS[e.code] && !(e.target instanceof HTMLButtonElement && e.code === 'Space')) { this.keys.add(e.code); e.preventDefault(); } });
    addEventListener('keyup', e => { this.keys.delete(e.code); this.fast = e.shiftKey; }); addEventListener('blur', () => this.rest());
    el.addEventListener('pointerdown', e => {
      if (!this.on) return; if (e.pointerType === 'mouse') this.lock(); try { el.setPointerCapture(e.pointerId); } catch { /* the pointer is already gone */ }
      if (e.pointerType === 'touch' && e.clientX < innerWidth * 0.45 && this.stick.id < 0) Object.assign(this.stick, { id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, dy: 0 }); else if (this.look.id < 0) Object.assign(this.look, { id: e.pointerId, x: e.clientX, y: e.clientY });
    });
    el.addEventListener('pointermove', e => {
      if (!this.on) return; if (document.pointerLockElement === el) { if (Math.hypot(e.movementX, e.movementY) < 250) this.turn(e.movementX, e.movementY, 0.0022); return; } // browsers sometimes report one huge false move
      if (e.pointerId === this.stick.id) { const x = (e.clientX - this.stick.x) / 55, y = (e.clientY - this.stick.y) / 55, n = Math.max(1, Math.hypot(x, y)); this.stick.dx = x / n; this.stick.dy = y / n; this.knob(); } else if (e.pointerId === this.look.id) { this.turn(e.clientX - this.look.x, e.clientY - this.look.y, e.pointerType === 'touch' ? 0.005 : 0.0035); this.look.x = e.clientX; this.look.y = e.clientY; }
    });
    const end = (e: PointerEvent) => { if (e.pointerId === this.stick.id) { Object.assign(this.stick, { id: -1, dx: 0, dy: 0 }); this.knob(); } if (e.pointerId === this.look.id) this.look.id = -1; }; el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
    el.addEventListener('wheel', e => { if (this.on) { e.preventDefault(); this.speed = THREE.MathUtils.clamp(this.speed * Math.exp(-e.deltaY * 0.0012), 0.3, 14); } }, { passive: false });
    for (const [b, d] of [[ui.up, 1], [ui.down, -1]] as const) { b.addEventListener('pointerdown', () => { this.lift = d; }); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(n, () => { this.lift = 0; }); }
  }
  private knob() { (this.ui.stick.firstElementChild as HTMLElement).style.transform = `translate(${this.stick.dx * 35}px,${this.stick.dy * 35}px)`; }
  private turn(x: number, y: number, k: number) { this.yaw -= x * k; this.pitch = THREE.MathUtils.clamp(this.pitch - y * k, -1.5, 1.5); }
  /** Hide the mouse pointer and use its movement. Where the page may not, dragging still works. */
  private lock() { try { (this.el.requestPointerLock() as unknown as Promise<void> | undefined)?.catch?.(() => {}); } catch { /* dragging still works */ } }
  private rest() { this.keys.clear(); this.fast = false; this.lift = 0; this.v.set(0, 0, 0); this.stick.id = this.look.id = -1; this.stick.dx = this.stick.dy = 0; this.knob(); }
  start(from: THREE.Vector3) { const fresh = !this.on; this.rest(); this.cam.position.copy(from); this.yaw = 0; this.pitch = 0; this.on = true; if (fresh) { this.changed(true); if (matchMedia('(pointer: fine)').matches) this.lock(); } this.aim(); }
  stop() { if (!this.on) return; this.on = false; this.rest(); if (document.pointerLockElement) document.exitPointerLock(); this.changed(false); }
  private aim() { this.cam.rotation.set(this.pitch, this.yaw, 0, 'YXZ'); this.cam.updateMatrixWorld(); }
  step(dt: number) {
    const w = new THREE.Vector3(this.stick.dx, this.lift, -this.stick.dy); for (const k of this.keys) w.add(new THREE.Vector3(...KEYS[k])); if (w.length() > 1) w.normalize();
    const f = new THREE.Vector3(-Math.sin(this.yaw) * Math.cos(this.pitch), Math.sin(this.pitch), -Math.cos(this.yaw) * Math.cos(this.pitch)), side = new THREE.Vector3(Math.cos(this.yaw), 0, -Math.sin(this.yaw)), go = f.multiplyScalar(w.z).addScaledVector(side, w.x); go.y += w.y; go.multiplyScalar(this.speed * (this.fast ? 4 : 1));
    this.v.lerp(go, 1 - Math.exp(-dt * 9)); const p = this.cam.position.addScaledVector(this.v, dt); p.y = THREE.MathUtils.clamp(p.y, 0.12, 40); p.x = THREE.MathUtils.clamp(p.x, -90, 90); p.z = THREE.MathUtils.clamp(p.z, -90, 90); this.aim();
  }
}
