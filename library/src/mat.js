// Procedural PBR materials: colour, roughness and bump maps with wear, scratches, grain and grime.
import * as THREE from 'three';
let seed = 7; export const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
export const reseed = s => { seed = s; };
const N = 512;
function field(cells, oct = 4) { // tileable fractal value noise
  const o = new Float32Array(N * N); let amp = 1, tot = 0;
  for (let k = 0; k < oct; k++, cells *= 2, amp *= .5) {
    const g = new Float32Array(cells * cells).map(rnd); tot += amp;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const u = x / N * cells, v = y / N * cells, i = u | 0, j = v | 0, a = u - i, b = v - j, s = a * a * (3 - 2 * a), t = b * b * (3 - 2 * b);
      const q = (X, Y) => g[(Y % cells) * cells + X % cells];
      o[y * N + x] += amp * ((q(i, j) * (1 - s) + q(i + 1, j) * s) * (1 - t) + (q(i, j + 1) * (1 - s) + q(i + 1, j + 1) * s) * t);
    }
  }
  return o.map(v => v / tot);
}
let F; const fields = () => F ||= { a: field(5), b: field(14), c: field(60, 2) };
const hex = c => { const k = new THREE.Color(c); return [k.r, k.g, k.b].map(v => 255 * (v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055)); };
const cache = {};
/** kind: metal | paint | wood | cloth | rubber | clay | plaster | leaf */
export function mat(color, o = {}) {
  const key = color + JSON.stringify(o); if (cache[key]) return cache[key];
  const { kind = 'paint', rough = .6, metal = 0, wear = .3, wearColor = '#8b8884', dirt = .25, bump = 1, rep = 1, ...rest } = o;
  const f = fields(), C = hex(color), W = hex(wearColor), D = [62, 50, 38];
  const mk = () => { const c = document.createElement('canvas'); c.width = c.height = N; return c; };
  const cc = mk(), cr = mk(), cb = mk(), ims = [cc, cr, cb].map(c => c.getContext('2d').createImageData(N, N));
  const scr = new Float32Array(N * N);
  if (kind === 'metal' || kind === 'paint') for (let k = 0; k < 90; k++) {
    let x = rnd() * N, y = rnd() * N; const a = rnd() * 6.3, L = 10 + rnd() * 90, s = .3 + rnd() * .7;
    for (let i = 0; i < L; i++) scr[((y + Math.sin(a) * i + N * 4 | 0) % N) * N + (x + Math.cos(a) * i + N * 4 | 0) % N] = s;
  }
  for (let i = 0; i < N * N; i++) {
    const x = i % N, y = i / N | 0; let h = f.b[i], sh = .88 + .24 * f.b[i], r = rough + (f.a[i] - .5) * .35;
    if (kind === 'wood') { const m = y * N + (Math.abs(x - N / 2) >> 2), g = Math.sin((y / N * 22 + f.a[m] * 5 + f.b[m] * .8) * 6.283) * .5 + .5; sh = .78 + .2 * g + f.c[m] * .18; h = g * .5 + f.c[i] * .5; }
    if (kind === 'metal') sh = .94 + .1 * f.c[i];
    if (kind === 'cloth') { const w = ((x >> 1) + (y >> 1)) % 2; h = w * .6 + f.c[i] * .4; sh = .84 + w * .12 + f.b[i] * .16; }
    if (kind === 'rubber' || kind === 'plaster' || kind === 'clay') { h = f.c[i] * .6 + f.b[i] * .4; sh = .8 + .4 * f.b[i]; }
    let w = 0; if (kind === 'metal' || kind === 'paint') { w = Math.max(f.b[i] * .55 + f.c[i] * .45 > 1 - .46 * wear - .18 ? .9 : 0, scr[i] * wear * 1.3); w = Math.min(1, w); }
    const d = THREE.MathUtils.smoothstep(f.a[i], .5, .85) * dirt;
    for (let k = 0; k < 3; k++) ims[0].data[i * 4 + k] = (C[k] * sh * (1 - w) + W[k] * w) * (1 - d) + D[k] * d;
    r = THREE.MathUtils.clamp(r + d * .5 - (kind === 'metal' ? w * .15 : -w * .1), .06, 1);
    ims[1].data[i * 4 + 1] = r * 255; ims[1].data[i * 4 + 2] = 255 * (kind === 'metal' ? 1 : w * .6);
    ims[2].data[i * 4] = ims[2].data[i * 4 + 1] = ims[2].data[i * 4 + 2] = 255 * (h * .8 + .2 - w * .2);
    ims.forEach(m => m.data[i * 4 + 3] = 255);
  }
  const t = [cc, cr, cb].map((c, k) => { c.getContext('2d').putImageData(ims[k], 0, 0); const q = new THREE.CanvasTexture(c); q.wrapS = q.wrapT = THREE.RepeatWrapping; q.repeat.set(rep, rep); q.anisotropy = 8; if (!k) q.colorSpace = THREE.SRGBColorSpace; return q; });
  return cache[key] = new THREE.MeshPhysicalMaterial({ map: t[0], roughnessMap: t[1], metalnessMap: t[1], bumpMap: t[2], bumpScale: bump * ({ wood: .3, metal: .05, paint: .1, cloth: .5 }[kind] ?? .45), roughness: 1, metalness: kind === 'metal' || kind === 'paint' ? Math.max(metal, kind === 'metal' ? .95 : .5) : 0, ...rest });
}
export const glow = (c, i = 4) => new THREE.MeshStandardMaterial({ color: '#000', emissive: c, emissiveIntensity: i });
export const glass = (c = '#bcd2d6', o = .25) => new THREE.MeshPhysicalMaterial({ color: c, roughness: .05, metalness: 0, transparent: true, opacity: o, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false });
export function label(draw, w = 512, h = 256) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.MeshStandardMaterial({ map: t, roughness: .6, transparent: true }); }
