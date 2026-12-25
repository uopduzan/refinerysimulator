import * as THREE from 'three';
import { shared } from './shaders';

/** Set sun, sky light, and reflections for an hour of the day. Returns daylight from 0 to 1. */
export function sunlight(h: number, sun: THREE.DirectionalLight, hemi: THREE.HemisphereLight, scene: THREE.Scene, focus: THREE.Vector3) {
  const day = THREE.MathUtils.smoothstep(h, 5, 8) * (1 - THREE.MathUtils.smoothstep(h, 18, 21)), a = ((h - 6) / 12) * Math.PI, low = 1 - Math.min(1, Math.abs(h - 13) / 7); shared.uDay.value = day;
  sun.position.set(focus.x - Math.cos(a) * 34 * day - 14, 34, focus.z + 16); sun.target.position.copy(focus); sun.target.updateMatrixWorld();
  sun.color.setHSL(0.09 + 0.02 * low, 0.75 - 0.35 * low, 0.72 + 0.12 * low); sun.intensity = 0.35 + 2.5 * day; if (day < 0.05) sun.color.set('#7f9bd0');
  hemi.intensity = 0.32 + 0.46 * day; scene.environmentIntensity = 0.06 + 0.62 * day; return day;
}
