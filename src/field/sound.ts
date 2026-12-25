/** Simple generated sound: plant hum, the hiss of a leak that grows as you approach, and drone motors. */
export class Sound {
  on = true; private ctx?: AudioContext; private g: Record<string, GainNode> = {};
  start() {
    if (this.ctx) { void this.ctx.resume().catch(() => {}); return; }
    try {
      const c = (this.ctx = new AudioContext()), b = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      const voice = (name: string, type: BiquadFilterType, f: number, q: number) => { const s = c.createBufferSource(), k = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; s.loop = true; k.type = type; k.frequency.value = f; k.Q.value = q; g.gain.value = 0; s.connect(k).connect(g).connect(c.destination); s.start(); this.g[name] = g; };
      voice('hum', 'lowpass', 150, 1); voice('fire', 'lowpass', 520, 0.5); voice('road', 'bandpass', 95, 1.4); voice('hiss', 'highpass', 3200, 0.7); const o = c.createOscillator(), g = c.createGain(), k = c.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.value = 210; k.type = 'bandpass'; k.frequency.value = 640; g.gain.value = 0; o.connect(k).connect(g).connect(c.destination); o.start(); this.g.drone = g;
    } catch { /* no sound available */ }
  }
  /** Loudness from 0 to 1. */
  mix(hum: number, hiss: number, drone: number, fire = 0, engine = 0) { if (!this.ctx) return; const t = this.ctx.currentTime, k = this.on ? 1 : 0; for (const [n, v] of [['hum', hum * 0.3], ['hiss', hiss * 0.16], ['drone', drone * 0.05], ['fire', fire * 0.5], ['road', engine * 0.8]] as const) this.g[n]?.gain.setTargetAtTime(v * k, t, 0.15); }
  /** One footstep: a dull thud on concrete, or a ring on steel grating. */
  step(speed: number, steel: boolean) { const c = this.ctx; if (!c || !this.on) return; const t = c.currentTime, b = c.createBuffer(1, 1800, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (steel ? 420 : 260)); const s = c.createBufferSource(), k = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; k.type = steel ? 'bandpass' : 'lowpass'; k.frequency.value = (steel ? 1500 : 420) * (0.9 + Math.random() * 0.2); k.Q.value = steel ? 3 : 0.7; g.gain.value = Math.min(0.3, 0.08 + speed * 0.018); s.connect(k).connect(g).connect(c.destination); s.start(t); }
}
