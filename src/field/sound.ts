/** Simple generated sound: plant hum, the hiss of a leak that grows as you approach, and drone motors. */
export class Sound {
  on = true; private ctx?: AudioContext; private g: Record<string, GainNode> = {};
  start() {
    if (this.ctx) { void this.ctx.resume().catch(() => {}); return; }
    try {
      const c = (this.ctx = new AudioContext()), b = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      const voice = (name: string, type: BiquadFilterType, f: number, q: number) => { const s = c.createBufferSource(), k = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; s.loop = true; k.type = type; k.frequency.value = f; k.Q.value = q; g.gain.value = 0; s.connect(k).connect(g).connect(c.destination); s.start(); this.g[name] = g; };
      voice('hum', 'lowpass', 150, 1); voice('hiss', 'highpass', 3200, 0.7); const o = c.createOscillator(), g = c.createGain(), k = c.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.value = 210; k.type = 'bandpass'; k.frequency.value = 640; g.gain.value = 0; o.connect(k).connect(g).connect(c.destination); o.start(); this.g.drone = g;
    } catch { /* no sound available */ }
  }
  /** Loudness from 0 to 1. */
  mix(hum: number, hiss: number, drone: number) { if (!this.ctx) return; const t = this.ctx.currentTime, k = this.on ? 1 : 0; for (const [n, v] of [['hum', hum * 0.3], ['hiss', hiss * 0.16], ['drone', drone * 0.05]] as const) this.g[n]?.gain.setTargetAtTime(v * k, t, 0.15); }
}
