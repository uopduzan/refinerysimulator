/** Simple generated sound: plant hum, the hiss of a leak that grows as you approach, and drone motors. */
export class Sound {
  on = true; private ctx?: AudioContext; private g: Record<string, GainNode> = {};
  start() {
    if (this.ctx) { void this.ctx.resume().catch(() => {}); return; }
    try {
      const c = (this.ctx = new AudioContext()), b = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      const voice = (name: string, type: BiquadFilterType, f: number, q: number) => { const s = c.createBufferSource(), k = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; s.loop = true; k.type = type; k.frequency.value = f; k.Q.value = q; g.gain.value = 0; s.connect(k).connect(g).connect(c.destination); s.start(); this.g[name] = g; };
      voice('hum', 'lowpass', 150, 1); voice('hiss', 'highpass', 3200, 0.7); voice('road', 'bandpass', 95, 1.4); voice('roar', 'lowpass', 420, 0.6); voice('water', 'bandpass', 1500, 0.5); const o = c.createOscillator(), g = c.createGain(), k = c.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.value = 210; k.type = 'bandpass'; k.frequency.value = 640; g.gain.value = 0; o.connect(k).connect(g).connect(c.destination); o.start(); this.g.drone = g;
    } catch { /* no sound available */ }
  }
  /** Fire and water nearby, 0 to 1. */
  fire(roar: number, water: number) { if (!this.ctx) return; const t = this.ctx.currentTime, k = this.on ? 1 : 0; this.g.roar?.gain.setTargetAtTime(roar * 0.75 * k, t, 0.2); this.g.water?.gain.setTargetAtTime(water * 0.12 * k, t, 0.08); }
  /** An explosion: a crack, then a long low rumble. It arrives late from far away, as real sound does. */
  boom(size: number, dist: number) {
    const c = this.ctx; if (!c || !this.on) return; const t = c.currentTime + Math.min(1.2, dist / 340), loud = Math.min(1, size) / (1 + dist / 90), b = c.createBuffer(1, c.sampleRate * 4, c.sampleRate), d = b.getChannelData(0); let low = 0; for (let i = 0; i < d.length; i++) { const s = i / c.sampleRate, n = Math.random() * 2 - 1; low += (n - low) * 0.035; d[i] = low * 5 * Math.exp(-s * 1.4) + n * 0.7 * Math.exp(-s * 26); }
    const s = c.createBufferSource(), g = c.createGain(), k = c.createBiquadFilter(), o = c.createOscillator(), og = c.createGain(); s.buffer = b; k.type = 'lowpass'; k.frequency.value = 6000 / (1 + dist / 40); g.gain.value = loud * 0.9; s.connect(k).connect(g).connect(c.destination); s.start(t); o.frequency.setValueAtTime(75, t); o.frequency.exponentialRampToValueAtTime(24, t + 1.1); og.gain.setValueAtTime(loud * 0.8, t); og.gain.exponentialRampToValueAtTime(0.001, t + 1.5); o.connect(og).connect(c.destination); o.start(t); o.stop(t + 1.6);
  }
  /** Loudness from 0 to 1. */
  mix(hum: number, hiss: number, drone: number, engine = 0) { if (!this.ctx) return; const t = this.ctx.currentTime, k = this.on ? 1 : 0; for (const [n, v] of [['hum', hum * 0.3], ['hiss', hiss * 0.16], ['drone', drone * 0.05], ['road', engine * 0.8]] as const) this.g[n]?.gain.setTargetAtTime(v * k, t, 0.15); }
  /** One footstep: a dull thud on concrete, or a ring on steel grating. */
  step(speed: number, steel: boolean) { const c = this.ctx; if (!c || !this.on) return; const t = c.currentTime, b = c.createBuffer(1, 1800, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (steel ? 420 : 260)); const s = c.createBufferSource(), k = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; k.type = steel ? 'bandpass' : 'lowpass'; k.frequency.value = (steel ? 1500 : 420) * (0.9 + Math.random() * 0.2); k.Q.value = steel ? 3 : 0.7; g.gain.value = Math.min(0.3, 0.08 + speed * 0.018); s.connect(k).connect(g).connect(c.destination); s.start(t); }
}
