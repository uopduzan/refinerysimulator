import { readFileSync, readdirSync } from 'fs';
import { readHero } from '../src/render/hero';
import type { Model } from '../src/render/models';
const dir = new URL('../assets/models/', import.meta.url).pathname;
export const files = readdirSync(dir).filter(f => f.endsWith('.glbz')).map(f => f.slice(0, -5));
/** Read a delivered model straight from the folder, the way the game does. */
export async function load(type: string): Promise<Model> { const b = readFileSync(`${dir}${type}.glbz`); return readHero(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer); }
