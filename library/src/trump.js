// Stylised 3D figure of Donald Trump for the explainer about the 2024 Butler rally: looks (suit and tie, rally cap), lectern, stage.
import * as THREE from 'three';
import { mat } from './mat.js'; import { Person } from './people.js'; import { pose, mk, P, face, lerp } from './life.js';
const V = (...a) => new THREE.Vector3(...a), { sin, cos, PI, max, min, abs } = Math;
const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
export const canvas = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
/** combed-over strands on an ellipsoid head, lifted in front. w, h, d: half sizes */
function swoop(w, h, d) {
  const R = rnd(77), pos = [], col = [], idx = [], n = 1500, seg = 12, a = new THREE.Color('#9a6c2c'), b = new THREE.Color('#f0cd84'), c = new THREE.Color();
  for (let i = 0; i < n; i++) {
    const u = R() * 2 - 1, v = R() ** 1.2, t0 = .66 + .9 * v + .16 * u * u, len = 1.35 + .35 * R(), lift = .2 * (1 - v * .75) * (.82 + .18 * R()) * (1 - .55 * u * u), lay = .07 + .06 * R(), th = .0011 + .0012 * R(), pts = [];
    for (let j = 0; j <= seg; j++) { const s = j / seg, la = min(t0 + len * s, 2.75), ph = u * 1.0 - .5 * sin(s * PI * .5) * (1 - u * u * .6), k = 1 + lay + lift * sin(min(1, s * 2.4 + .25) * PI * .5) * (1 - s) + .012 * sin(s * 8 + u * 6), y = sin(la), z = cos(la); pts.push(V(sin(ph) * y * w * k * 1.0, cos(ph) * y * h * k, z * d * k + .014 * (1 - s) ** 3 * (1 - v))); }
    c.copy(a).lerp(b, .25 + .75 * R() ** .8); const B = pos.length / 3;
    for (let j = 0; j <= seg; j++) { const p = pts[j], q = pts[min(seg, j + 1)].clone().sub(pts[max(0, j - 1)]).normalize(), nn = p.clone().normalize(), sd = V().crossVectors(q, nn).normalize(), r = th * (1.25 - j / seg); for (const m of [-1, 0, 1]) { const o = p.clone().addScaledVector(sd, m * r).addScaledVector(nn, m ? 0 : r * .8); pos.push(o.x, o.y, o.z); const g = .78 + .22 * j / seg; col.push(c.r * g, c.g * g, c.b * g); } if (j < seg) { const e = B + j * 3; idx.push(e, e + 3, e + 1, e + 1, e + 3, e + 4, e + 1, e + 4, e + 2, e + 2, e + 4, e + 5); } }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; return m;
}
/** draws a hat slightly nearer than it is, so hair never pokes through */
export const nearer = (m, d = .03) => { m.customProgramCacheKey = () => 'near' + d; m.onBeforeCompile = h => { h.vertexShader = h.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>\n{ vec4 fw = projectionMatrix * (mvPosition + vec4(0., 0., ${d.toFixed(3)}, 0.)); gl_Position.z = fw.z / fw.w * gl_Position.w; }`); }; return m; };
export function cap(w, h, d) {
  const g = new THREE.Group(), red = nearer(new THREE.MeshStandardMaterial({ color: '#b3121c', roughness: .82, side: THREE.DoubleSide })), dome = new THREE.SphereGeometry(1, 64, 32, 0, PI * 2, 0, PI / 2), p = dome.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); p.setXYZ(i, x * w, y ** .92 * h * (z > 0 ? 1 + .07 * z : 1), z * d); } dome.computeVertexNormals(); g.add(new THREE.Mesh(dome, red));
  for (let i = 0; i < 6; i++) { const a = i / 6 * PI * 2 + PI / 6, L = []; for (let j = 0; j <= 12; j++) { const e = j / 12 * PI / 2; L.push(V(sin(a) * cos(e) * w * 1.004, sin(e) ** .92 * h * (cos(a) > 0 ? 1 + .06 * cos(a) * cos(e) : 1) * 1.004, cos(a) * cos(e) * d * 1.004)); } g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(L), 16, .0011, 5), red)); }
  const bt = new THREE.Mesh(new THREE.SphereGeometry(.007, 12, 8), red); bt.position.y = h; g.add(bt);
  const br = new THREE.PlaneGeometry(1, 1, 30, 14), q = br.attributes.position; for (let i = 0; i < q.count; i++) { const u = q.getX(i) * 2, s = q.getY(i) + .5, a = u * 1.12, r = 1 + s * .84 * max(0, 1 - abs(u) ** 2.6) ** .55; q.setXYZ(i, sin(a) * w * (1 + .1 * s), .002 - .016 * u * u * s - .012 * s * s, cos(a) * d * .99 + (r - 1) * d * 1.05); } br.computeVertexNormals(); for (const k of [0, -.004]) { const m = new THREE.Mesh(br, red); m.position.y = k; g.add(m); }
  const t = canvas(1024, 512, (x, W, H) => { x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = 'bold 128px "Liberation Serif",serif'; x.fillText('MAKE AMERICA', W / 2, 220); x.fillText('GREAT AGAIN', W / 2, 360); }), tg = new THREE.PlaneGeometry(1, 1, 24, 10), r = tg.attributes.position; for (let i = 0; i < r.count; i++) { const a = r.getX(i) * 1.25, e = .1 + (r.getY(i) + .5) * .95, ce = cos(e); r.setXYZ(i, sin(a) * ce * w * 1.012, sin(e) ** .92 * h * (1 + .07 * cos(a) * ce) * 1.01, cos(a) * ce * d * 1.014); } tg.computeVertexNormals(); g.add(new THREE.Mesh(tg, nearer(new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: .8 }), .033)));
  g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); return g;
}
/** look: 'tie' or 'rally' */
export async function trump(look = 'tie') {
  const p = await Person.load(look === 'tie' ? 'president' : 'president_rally'), [a, b] = p.head, k = p.height / 1.75, cy = a.y + (b.y - a.y) * .38, w = .079 * k, d = .099 * k, z = (a.z + b.z) / 2 - .004;
  p.root.traverse(o => { if (o.isMesh && o.material.name === 'skin') { o.material.color.set('#f7d3ba'); o.material.roughness = .62; } });
  // open collar: smooth the knot away by averaging heights and normals over the tie strip
  if (look === 'rally') p.root.traverse(o => { if (!o.isMesh || !o.material.name.includes('elegantsuit')) return; const u = o.geometry.attributes.uv, q = o.geometry.attributes.position, n = o.geometry.attributes.normal, S_ = []; for (let i = 0; i < u.count; i++) { const x = u.getX(i) * 512, y = u.getY(i) * 512; if (x > 182 && x < 213 && y > 41 && y < 96 && x < 213 - (y - 56) * .58 && x > 196 - (y - 41) * .3) S_.push(i); }
    let a0 = 0, sy = 0, sz = 0, yy = 0, yz = 0; for (const i of S_) { const y = q.getY(i), z = q.getZ(i); a0++; sy += y; sz += z; yy += y * y; yz += y * z; } const m = (a0 * yz - sy * sz) / (a0 * yy - sy * sy), c = (sz - m * sy) / a0; for (const i of S_) { q.setZ(i, q.getZ(i) * .15 + .85 * (m * q.getY(i) + c) - .004 * k); n.setXYZ(i, q.getX(i) * 4, .25, .95); } });
  const hair = swoop(w, b.y - cy, d); p.attach('head', hair, V(0, cy, z)); if (look === 'rally') { hair.visible = false; p.cap = p.attach('head', cap(w * 1.09, (b.y - cy) * .8, d * 1.07), V(0, cy + .034 * k, z + .001)); } p.hair = hair; return p;
}
export const T = {
  // the pinched finger-and-thumb gesture, arms by the side, raised fist
  talk: mk({ h: .92, s: [.03, .05, 0], l: [.02, .08, 0], A: [[.16, -.16, .34], [.24, -.18, .32]], e: [[1, -1, -.3], [1, -1, -.3]], f: [[-.1, .9, .5], [.15, .8, .6]], m: [[-.35, -.1, 1], [-.6, 0, .8]], c: [.45, .25], F: [[.13, .08, .02], [.13, .08, -.04]] }),
  stand: mk({ A: [.14, -.5, .04], F: [[.12, .08, .02], [.12, .08, -.02]] }),
  lectern: mk({ h: .92, s: [.06, .1, 0], l: [0, .2, 0], A: [[.12, -.3, .4], [.28, .04, .3]], e: [[1, -.8, -.5], [1, -1, 0]], f: [[-.2, -.2, 1], [.1, 1, .2]], m: [[0, -1, 0], [-.3, 0, 1]], c: [.3, .12], F: [[.14, .08, 0], [.14, .08, -.03]] }),
};
export { pose, face };
export function lectern() {
  const g = new THREE.Group(), blue = new THREE.MeshStandardMaterial({ color: '#12264f', roughness: .5 }), blk = new THREE.MeshStandardMaterial({ color: '#101114', roughness: .45, metalness: .3 }), add = (geo, m, x, y, z, rx = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.x = rx; o.castShadow = o.receiveShadow = true; g.add(o); return o; };
  add(new THREE.BoxGeometry(.66, 1.02, .42), blk, 0, .51, 0); add(new THREE.BoxGeometry(.8, .05, .54), blk, 0, 1.08, -.02, .22);
  const t = canvas(1024, 768, (x, W, H) => { const q = x.createLinearGradient(0, 0, 0, H); q.addColorStop(0, '#1b3a78'); q.addColorStop(1, '#0d1f45'); x.fillStyle = q; x.fillRect(0, 0, W, H); x.strokeStyle = '#d6212b'; x.lineWidth = 16; x.strokeRect(22, 22, W - 44, H - 44); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = 'bold 250px "Liberation Sans",Arial'; x.fillText('TRUMP', W / 2, 400); x.font = 'bold 96px "Liberation Sans",Arial'; x.fillText('RALLY  2024', W / 2, 560); for (let i = 0; i < 5; i++) { x.save(); x.translate(W / 2 + (i - 2) * 110, 130); x.beginPath(); for (let j = 0; j < 10; j++) { const a = j * PI / 5 - PI / 2, r = j % 2 ? 14 : 34; x.lineTo(cos(a) * r, sin(a) * r); } x.fill(); x.restore(); } });
  const pl = new THREE.Mesh(new THREE.BoxGeometry(.84, .62, .03), [blue, blue, blue, blue, new THREE.MeshStandardMaterial({ map: t, roughness: .45 }), blue]); pl.position.set(0, .74, .235); pl.castShadow = true; g.add(pl);
  for (const x of [-.07, .07]) { const c = new THREE.CatmullRomCurve3([V(x, 1.1, .05), V(x * 1.3, 1.24, .06), V(x * .8, 1.36, -.04)]); g.add(new THREE.Mesh(new THREE.TubeGeometry(c, 20, .006, 8), blk)); const m = new THREE.Mesh(new THREE.CapsuleGeometry(.017, .045, 6, 14), blk); m.position.set(x * .78, 1.38, -.065); m.rotation.x = -1.05; g.add(m); } return g;
}
export function flag(h = 2.9, sd = 0) {
  const g = new THREE.Group(), pole = new THREE.Mesh(new THREE.CylinderGeometry(.018, .022, h, 14), new THREE.MeshStandardMaterial({ color: '#c9a24a', metalness: .9, roughness: .3 })); pole.position.y = h / 2; const ball = new THREE.Mesh(new THREE.SphereGeometry(.045, 18, 12), pole.material); ball.position.y = h;
  const t = canvas(1140, 600, (x, W, H) => { for (let i = 0; i < 13; i++) { x.fillStyle = i % 2 ? '#f4f2ec' : '#b2202f'; x.fillRect(0, i * H / 13, W, H / 13 + 1); } x.fillStyle = '#26356b'; x.fillRect(0, 0, W * .4, H * 7 / 13); x.fillStyle = '#fff'; for (let r = 0; r < 9; r++) for (let c = 0; c < (r % 2 ? 5 : 6); c++) { const X = W * .4 * ((c * 2 + 1 + r % 2) / 12), Y = H * 7 / 13 * (r + 1) / 10; x.beginPath(); for (let j = 0; j < 10; j++) { const a = j * PI / 5 - PI / 2, q = j % 2 ? 6 : 15; x.lineTo(X + cos(a) * q, Y + sin(a) * q); } x.fill(); } });
  const f = new THREE.PlaneGeometry(1.5, .95, 60, 30), p = f.attributes.position; for (let i = 0; i < p.count; i++) { const u = p.getX(i) / 1.5 + .5, v = p.getY(i) / .95 + .5; p.setXYZ(i, u * .62 + .03 * sin(u * 20 + sd) * u, h - .12 - (1 - v) * .95 - u * (.55 + .25 * u), .075 * sin(u * 22 + v * 1.5 + sd) * min(1, u * 4)); } f.computeVertexNormals(); const m = new THREE.Mesh(f, new THREE.MeshStandardMaterial({ map: t, roughness: .8, side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; pole.castShadow = true; g.add(pole, ball, m); return g;
}
