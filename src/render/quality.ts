/** Picture quality. Auto starts at the top and steps down until the game runs smoothly. */
export type Level = 'low' | 'medium' | 'high';
export interface Quality { pixels: number; shadow: number; detail: number; lights: number; steam: boolean; haze: number }
export const QUALITY: Record<Level, Quality> = {
  low: { pixels: 0.75, shadow: 0, detail: 30, lights: 1, steam: false, haze: 450 },
  medium: { pixels: 1.25, shadow: 1024, detail: 90, lights: 3, steam: true, haze: 800 },
  high: { pixels: 2, shadow: 4096, detail: 260, lights: 6, steam: true, haze: 1100 },
};
const ORDER: Level[] = ['low', 'medium', 'high'];
export class Governor {
  choice: Level | 'auto' = 'auto'; level: Level = 'high'; private time = 0; private frames = 0; private settle = 1.5;
  set(c: Level | 'auto') { this.choice = c; this.level = c === 'auto' ? 'high' : c; this.pause(); }
  /** Ignore the next moments, for example after switching views, when a slow frame means nothing. */
  pause() { this.time = this.frames = 0; this.settle = 1.5; }
  /** Feed every frame. Returns true when the level changed. */
  frame(sec: number): boolean {
    if (this.choice !== 'auto' || this.level === 'low' || sec > 0.5) return false;
    if (this.settle > 0) { this.settle -= sec; return false; }
    this.time += sec; this.frames++; if (this.time < 2.5) return false; const avg = this.time / this.frames; this.time = this.frames = 0;
    if (avg < 1 / 42) return false; this.level = ORDER[ORDER.indexOf(this.level) - 1]; this.settle = 1.5; return true;
  }
}
