// Lofted cars: one smooth body surface per type; glass, seals, door gaps, cladding, dirt and wheel arches are cut in the shader. Front = +z, wheels stand on y = 0.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { label, glow } from './mat.js';
const PI = Math.PI, h1 = n => { n = Math.sin(n * 12.9898) * 43758.5453; return n - Math.floor(n); }, C01 = x => Math.min(1, Math.max(0, x));
const TY = {
  sedan: { L: 2.2, W: .87, B: .24, belt: .95, r: .33, wz: [1.38, -1.32], door: [.78, -.18, -1.02], T: [[-2.2, .9], [-1.95, 1.0], [-1.4, 1.04], [-.75, 1.4], [-.2, 1.47], [.3, 1.43], [1.02, 1.03], [1.5, .95], [2.0, .83], [2.2, .74]] },
  hatch: { L: 1.92, W: .84, B: .25, belt: .98, r: .32, wz: [1.24, -1.22], door: [.7, -.22, -1.0], T: [[-1.92, .96], [-1.8, 1.14], [-1.42, 1.46], [-.6, 1.54], [.1, 1.49], [.84, 1.07], [1.3, .98], [1.75, .86], [1.92, .76]] },
  suv: { L: 2.25, W: .94, B: .34, belt: 1.15, r: .39, wz: [1.4, -1.36], door: [.72, -.24, -1.12], T: [[-2.25, 1.12], [-2.14, 1.36], [-1.86, 1.72], [-.6, 1.8], [.15, 1.76], [.82, 1.24], [1.3, 1.17], [2.0, 1.08], [2.25, .94]] },
  van: { L: 2.1, W: .86, B: .28, belt: 1.12, r: .32, wz: [1.35, -1.25], door: [.95, .05, -1.05], T: [[-2.1, 1.16], [-2.02, 1.55], [-1.8, 1.86], [-.5, 1.92], [.55, 1.89], [1.5, 1.2], [1.9, 1.04], [2.1, .84]] },
};
const prof = (P, z) => { const n = P.length; let i = 0; while (i < n - 2 && z > P[i + 1][0]) i++; const s = k => { const a = P[Math.max(0, k - 1)], b = P[Math.min(n - 1, k + 1)]; return (b[1] - a[1]) / (b[0] - a[0]); }, [x0, y0] = P[i], [x1, y1] = P[i + 1], w = x1 - x0, t = C01((z - x0) / w), a = t * t, b = a * t; return (2 * b - 3 * a + 1) * y0 + (b - 2 * a + t) * w * s(i) + (3 * a - 2 * b) * y1 + (b - a) * w * s(i + 1); };
const bodies = {};
function body(ty, wreck) {
  const key = ty + wreck; if (bodies[key]) return bodies[key]; const c = TY[ty], P = [], A = [], I = [], NS = 84, NV = 72, cr = (p, q) => { const i = Math.min(p.length - 2, Math.floor(q)), t = q - i, g = k => p[Math.max(0, Math.min(p.length - 1, k))], [a, b, d, e] = [g(i - 1), g(i), g(i + 1), g(i + 2)]; return [0, 1].map(k => .5 * (2 * b[k] + (d[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * d[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * d[k] + e[k]) * t * t * t)); };
  const rows = []; for (let i = 0; i <= NS; i++) { const u = i / NS * 2 - 1; rows.push([c.L * Math.sign(u) * (1 - Math.pow(1 - Math.abs(u), 1.25)), 1]); } rows.unshift([-c.L - .01, .55], [-c.L - .012, .02]); rows.sort((a, b) => a[0] - b[0]); rows.push([c.L + .012, .55], [c.L + .015, .02]);
  for (const [z, cap] of rows) {
    const zz = Math.max(-c.L, Math.min(c.L, z)), T = prof(c.T, zz), sl = (prof(c.T, zz + .02) - prof(c.T, zz - .02)) / .04, b = Math.min(c.belt, T - .05), h = T - b, g = C01((h - .05) / .4), W = c.W * (1 - .05 * Math.pow(Math.abs(zz) / c.L, 2)), Wt = W * (.9 - .17 * g), B = c.B, R = .3, d = c.L - Math.abs(zz), e = d < R ? 1 - Math.sqrt(Math.max(0, 1 - ((R - d) / R) ** 2)) : 0, kx = (1 - .24 * e) * cap, ky = (1 - .2 * e) * cap, my = (B + T) / 2;
    const S = [[W * .9, B], [W * .965, B + .07], [W, B + (b - B) * .5], [W * .992, b - .1], [W * .955, b], [W * .955 + (Wt - W * .955) * .5, b + h * .5], [Wt, T - .045 - .03 * g], [Wt * .9, T - .014], [Wt * .5, T + .004], [0, T + .012]];
    for (let j = 0; j <= NV; j++) { const s = j / NV * 18, v = 9 - Math.abs(s - 9), q = cr(S, Math.min(8.999, v)); let x = Math.max(0, q[0]) * kx * (s < 9 ? 1 : -1), y = my + (q[1] - my) * ky, zo = z; if (wreck) { const n = Math.sin(x * 3.1 + z * 2.3 + wreck) * Math.sin(y * 4.3 - z * 1.7 + wreck * 2), f = Math.max(0, n) ** 2 * .22 + .03 * Math.sin(x * 9 + y * 11 + z * 8); x *= 1 - f * .8; y -= f * (y > c.belt ? .9 : .3); zo *= 1 - f * .35; } P.push(x, y, zo); A.push(v, h, sl); }
  }
  const n = NV + 1; for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < NV; j++) { const a = i * n + j; I.push(a, a + 1, a + n, a + 1, a + n + 1, a + n); }
  const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); q.setAttribute('ca', new THREE.Float32BufferAttribute(A, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(P.filter((_, i) => i % 3 !== 0), 2)); q.setIndex(I); q.computeVertexNormals(); return bodies[key] = q;
}
const paints = {};
function paint(color, ty, wreck) {
  const k = color + ty + !!wreck; if (paints[k]) return paints[k]; const c = TY[ty], m = new THREE.MeshPhysicalMaterial({ color, roughness: .34, metalness: .25, clearcoat: 1, clearcoatRoughness: .05, side: THREE.DoubleSide, envMapIntensity: 1.1 });
  m.customProgramCacheKey = () => 'car'; m.onBeforeCompile = q => { Object.assign(q.uniforms, { uZ: { value: new THREE.Vector4(c.wz[0], c.wz[1], c.r, c.L) }, uD: { value: new THREE.Vector4(...c.door, wreck ? 1 : 0) }, uB: { value: new THREE.Vector3(c.B, c.belt, color === '#c9a227' ? 1 : 0) } });
    q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 ca;varying vec3 vC,vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvC=ca;vO=position;');
    q.fragmentShader = q.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vC,vO;uniform vec4 uZ,uD;uniform vec3 uB;float gG,gK,gM;float h_(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n_(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h_(i),h_(i+vec2(1,0)),f.x),mix(h_(i+vec2(0,1)),h_(i+vec2(1,1)),f.x),f.y);}float f_(vec2 p){return .5*n_(p)+.28*n_(p*2.1+3.)+.15*n_(p*4.3+7.)+.07*n_(p*9.1);}`)
    .replace('#include <map_fragment>', `{float v=vC.x,z=vO.z,y=vO.y;vec2 a1=vec2(z-uZ.x,y-uZ.z),a2=vec2(z-uZ.y,y-uZ.z);float ar=min(length(a1),length(a2)),R=uZ.z+.075;if(v<4.&&ar<R)discard;if(!gl_FrontFacing){diffuseColor.rgb=vec3(.012);}
  float aa=max(fwidth(v),.01),az=max(fwidth(z),.002);
  // glass: sides between belt and roof rail, and the steep parts of the roof line
  float top=smoothstep(.34,.4,abs(vC.z))*smoothstep(.075,.11,vC.y),pil=min(abs(z-uD.y),abs(z-uD.z));
  float sg=smoothstep(4.34-aa,4.34+aa,v)*smoothstep(5.72+aa,5.72-aa,v)*smoothstep(.13,.16,vC.y)*smoothstep(.035,.035+az*1.5,pil),sb=smoothstep(4.18-aa,4.18+aa,v)*smoothstep(5.88+aa,5.88-aa,v)*smoothstep(.1,.13,vC.y);
  float tg=smoothstep(6.55-aa,6.55+aa,v)*top,tb=smoothstep(6.3-aa,6.3+aa,v)*smoothstep(.3,.36,abs(vC.z))*smoothstep(.055,.08,vC.y);gG=max(sg,tg);float blk=max(sb,tb);
  vec2 p=vec2(z*2.+vO.x,y*2.2);float mud=f_(p*2.3+4.),low=smoothstep(uB.y*.92,uB.x,y);
  vec3 c=diffuseColor.rgb*(.94+.12*n_(vO.xz*900.));float two=uB.z*step(v,3.7);c=mix(c,vec3(.012),two);
  // door, bonnet and boot gaps
  float g=min(min(abs(z-uD.x),abs(z-uD.y)),abs(z-uD.z)),gap=smoothstep(.009+az,.004,g)*step(1.15,v)*step(v,4.2);gap=max(gap,smoothstep(.05+aa,.02,abs(v-1.15))*step(uD.z,z)*step(z,uD.x));gap=max(gap,smoothstep(.06+aa,.03,abs(v-6.25))*step(vC.y,.07)*step(abs(z),uZ.w-.12));c*=1.-.9*gap;
  float clad=max(step(v,.75),smoothstep(R+.045,R+.04,ar)*step(v,4.)*step(1.1,uB.y));gK=max(max(blk*(1.-gG),clad),two*0.);c=mix(c,vec3(.014,.014,.015),gK);
  float seat=smoothstep(.55,.35,abs(fract(z*.95+.3)-.5)*2.)*smoothstep(uB.y+.3,uB.y+.05,y);vec3 gc=mix(vec3(.012,.017,.02),vec3(.045,.04,.036),seat*.8);
  if(uD.w>.5){vec2 w=vec2(vO.x+z,y+z*.4)*5.;vec2 i=floor(w),f=fract(w);float d1=9.,d2=9.;for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++){vec2 o=vec2(a,b);float e=length(o+vec2(h_(i+o),h_(i+o+3.))-f);if(e<d1){d2=d1;d1=e;}else d2=min(d2,e);}gc+=.5*smoothstep(.05,.01,d2-d1);}
  c=mix(c,gc,gG);gM=clamp(low*(.25+.9*mud)*.8+smoothstep(.62,.8,mud)*.25+.35*smoothstep(R+.25,R,ar)*step(v,4.),0.,.85);c=mix(c,vec3(.16,.125,.09)*(.7+.5*mud),gM*(1.-.75*gG));if(gl_FrontFacing)diffuseColor.rgb=c;}`)
    .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(roughness,.62,gK),.9,gM);roughnessFactor=mix(roughnessFactor,.04+.3*gM,gG);')
    .replace('#include <metalnessmap_fragment>', 'float metalnessFactor=metalness*(1.-gK)*(1.-gM)*(1.-gG);')
    .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat*=(1.-gK*.85)*(1.-gM*.9);'); };
  return paints[k] = m;
}
const at = (g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s) => { g = g.index ? g.toNonIndexed() : g; if (s) g.scale(...s); g.rotateX(rx); g.rotateY(ry); g.rotateZ(rz); g.translate(x, y, z); g.deleteAttribute('uv'); return g; };
const B = (w, h, d, ...p) => at(new THREE.BoxGeometry(w, h, d), ...p), C = (a, b, h, n, ...p) => at(new THREE.CylinderGeometry(a, b, h, n), ...p), E = (x, y, z, s, n = 14) => at(new THREE.SphereGeometry(1, n, n * .7 | 0), x, y, z, 0, 0, 0, s);
const sets = {};
function parts(ty, color) {
  const taxi = color === '#c9a227', key = ty + taxi; if (sets[key]) return sets[key]; const c = TY[ty], L = c.L, W = c.W, r = c.r, dark = [], lens = [], chrome = [], white = [], red = [], amber = [], tyre = [], rim = [], ny = c.B + (prof(c.T, L) - c.B) * .62, ry = c.B + (prof(c.T, -L) - c.B) * .74;
  for (const wz of c.wz) for (const x of [-1, 1]) {
    const X = x * (W - .1), t = new THREE.LatheGeometry([[r * .62, -.1], [r * .9, -.112], [r * .985, -.085], [r, -.05], [r, .05], [r * .985, .085], [r * .9, .112], [r * .62, .1]].map(p => new THREE.Vector2(...p)), 36); tyre.push(at(t, X, r, wz, 0, 0, PI / 2)); for (let i = 0; i < 30; i++) { const a = i / 30 * 2 * PI; tyre.push(at(new THREE.BoxGeometry(.19, .012, .028), X, r + Math.cos(a) * r, wz + Math.sin(a) * r, a)); }
    const o = X + x * .085; rim.push(at(new THREE.TorusGeometry(r * .63, .016, 6, 32), o, r, wz, 0, PI / 2), C(r * .17, r * .2, .05, 14, o - x * .005, r, wz, 0, 0, PI / 2)); for (let i = 0; i < 5; i++) for (const k of [-.13, .13]) { const a = i / 5 * 2 * PI + k; rim.push(at(new THREE.BoxGeometry(.03, r * .56, .035), o - x * .012, r + Math.cos(a) * r * .36, wz + Math.sin(a) * r * .36, a)); } dark.push(C(r * .6, r * .6, .03, 24, X + x * .01, r, wz, 0, 0, PI / 2)); rim.push(C(r * .42, r * .42, .02, 24, X + x * .035, r, wz, 0, 0, PI / 2));
    dark.push(at(new THREE.CylinderGeometry(r + .08, r + .08, .36, 20, 1, true, 0, PI), x * (W - .2), r, wz, 0, 0, PI / 2), B(.1, r * 1.9, r * 2.1, x * (W - .38), r + .03, wz)); dark.push(B(.03, .2, .2, x * (W - .12), r * .75, wz - r - .1));
  }
  dark.push(B(W * 1.62, .1, L * 1.86, 0, c.B + .03, 0), B(.26, .12, L * 1.3, 0, c.B - .04, 0), C(.07, .07, .5, 10, .3, c.B - .04, -L + .45, PI / 2)); for (const z of c.wz) dark.push(C(.04, .04, W * 1.7, 8, 0, r, z, 0, 0, PI / 2)); chrome.push(C(.032, .032, .16, 12, W * .5, c.B, -L + .03, PI / 2));
  dark.push(B(W * 1.02, .13, .06, 0, ny - .03, L + .0), B(W * 1.25, .12, .08, 0, c.B + .1, L - .02)); for (let i = 0; i < 3; i++) chrome.push(B(W * 1.0, .011, .02, 0, ny - .075 + i * .045, L + .035)); chrome.push(E(0, ny - .03, L + .045, [.05, .05, .012]));
  for (const x of [-1, 1]) {
    lens.push(E(x * W * .7, ny + .035, L - .09, [.19, .08, .1])); white.push(E(x * W * .66, ny + .035, L - .005, [.062, .052, .045]), E(x * W * .8, ny + .035, L - .045, [.05, .045, .045])); amber.push(E(x * W * .74, c.B + .12, L - .02, [.045, .04, .03]));
    if (ty === 'suv' || ty === 'hatch' || ty === 'van') red.push(at(new THREE.BoxGeometry(.12, .34, .1), x * (W * .76), ry + .03, -L + .045)); else red.push(E(x * W * .7, ry + .02, -L + .06, [.2, .075, .1])); amber.push(at(new THREE.BoxGeometry(.1, .05, .1), x * W * .7, ry - .17, -L + .03));
    const mz = c.door[0] + .04; dark.push(B(.14, .03, .04, x * (W + .0), c.belt + .03, mz)); dark.push(E(x * (W + .12), c.belt + .07, mz, [.1, .075, .06])); chrome.push(at(new THREE.PlaneGeometry(.15, .1), x * (W + .12), c.belt + .07, mz - .062, 0, PI));
    for (const z of [c.door[1] + .1, c.door[2] + .1]) chrome.push(B(.022, .024, .17, x * (W * .992 + .012), c.belt - .13, z)); if (ty === 'suv') chrome.push(at(new THREE.CylinderGeometry(.018, .018, 2.1, 8), x * W * .66, 1.83, -.75, PI / 2)); dark.push(B(.5, .012, .014, x * .28, prof(c.T, c.door[0] + .2) + .035, c.door[0] + .2, 0, .1 * x, -.02 * x));
  }
  dark.push(C(.006, .01, .32, 6, 0, prof(c.T, -L * .5) + .16, -L * .5, -.5), B(W * 1.3, .1, .08, 0, c.B + .1, -L + .0));
  const plate = label((g, w, h) => { g.fillStyle = taxi ? '#e8b81c' : '#f2f0e8'; g.fillRect(0, 0, w, h); g.strokeStyle = '#111'; g.lineWidth = 8; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = '#111'; g.font = '900 78px "Liberation Sans",Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText({ sedan: 'MH12 AB 4071', hatch: 'DL3C XY 1670', suv: 'RJ14 KP 0042', van: 'UP32 GT 7788' }[ty], w / 2, h / 2 + 4, w - 50); }, 512, 112), pg = [1, -1].map(k => { const g = new THREE.PlaneGeometry(.5, .11); if (k < 0) g.rotateY(PI); g.translate(0, k > 0 ? c.B + .17 : ry - .1, k * (L + .05)); return g; });
  const M = (L, m) => L.length && [mergeGeometries(L), m], S = (color, roughness, metalness, o) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...o }), sh = sets.m ||= { dark: S('#121314', .8, .1, { side: THREE.DoubleSide }), chrome: S('#cfd3d6', .16, 1), lens: S('#56606a', .05, .7), rim: S('#a9adb1', .3, .9), tyre: S('#161617', .92, 0), red: S('#8a0a08', .18, .1, { emissive: '#ff1208', emissiveIntensity: .9 }), amber: S('#b8560c', .25, .1, { emissive: '#ff7a10', emissiveIntensity: .25 }), white: glow('#fff1d6', 2.2) };
  const out = [M(dark, sh.dark), M(lens, sh.lens), M(chrome, sh.chrome), M(rim, sh.rim), M(tyre, sh.tyre), M(red, sh.red), M(amber, sh.amber), M(white, sh.white), [mergeGeometries(pg), plate]].filter(Boolean);
  if (taxi) { const t = prof(c.T, 0) + .09; out.push([at(new THREE.BoxGeometry(.5, .14, .16), 0, t, 0), S('#f4e9c0', .4, 0, { emissive: '#ffcf50', emissiveIntensity: .6 })]); const q = label((g, w, h) => { g.fillStyle = '#f6d23c'; g.fillRect(0, 0, w, h); g.fillStyle = '#111'; g.font = '900 100px "Liberation Sans",Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TAXI', w / 2, h / 2 + 5); }, 400, 112), a = new THREE.PlaneGeometry(.48, .13), b = a.clone().rotateY(PI); a.translate(0, t, .083); b.translate(0, t, -.083); out.push([mergeGeometries([a, b]), q]); }
  return sets[key] = out;
}
const pick = { '#c9a227': 'hatch', '#d9d6cf': 'suv', '#2a62b8': 'sedan', '#c62a20': 'hatch', '#26384f': 'van', '#8c1f1a': 'sedan', '#4a4d50': 'suv' };
/** wreck > 0: dented body and cracked glass */
export function car(color, { type = pick[color] || 'sedan', wreck = 0 } = {}) {
  const g = new THREE.Group(), add = (q, m) => { const o = new THREE.Mesh(q, m); o.castShadow = o.receiveShadow = true; g.add(o); return o; }; add(body(type, wreck), paint(color, type, wreck)); for (const [q, m] of parts(type, color)) add(q, m); return g;
}
