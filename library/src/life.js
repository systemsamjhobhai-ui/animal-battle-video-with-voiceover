// Frightened people: faces (scream, fear, sob), key poses as plain numbers, and actions that blend them over time: trip, fall back, crawl, kneel, plead, cower, get up, look back, flee.
import * as THREE from 'three';
const V = (...a) => new THREE.Vector3(...a), E = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z)), { sin, cos, abs, max, min, PI } = Math;
export const ss = (x, a, b) => { x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const FB = ['oculi01', 'oculi02', 'orbicularis03', 'orbicularis04', 'levator05', 'levator03', 'risorius03', 'oris03', 'oris07', 'temporalis02'].flatMap(n => [n + '_L', n + '_R']).concat(['oris05', 'oris01', 'levator06_L', 'levator06_R', 'eye_L', 'eye_R', 'tongue00']);
/** teeth and a dark throat, hidden until the mouth opens */
function mouth(p) {
  p._m = 1; const k = p.height / 1.75, up = p.rest.oris05, lo = p.rest.oris01, m = mouth.m ||= new THREE.MeshStandardMaterial({ color: '#e6ddc9', roughness: .35, side: THREE.DoubleSide }), d = mouth.d ||= new THREE.MeshBasicMaterial({ color: '#2a0807' }), row = (h, y, r) => { const g = new THREE.CylinderGeometry(r * k, r * .96 * k, h * k, 40, 1, true, -.95, 1.9), a = g.attributes.position; for (let i = 0; i < a.count; i++) if (a.getY(i) * y < 0) a.setY(i, a.getY(i) - y * .0011 * k * abs(sin(i % 41 / 40 * 8 * PI)) ** .5 * -1); g.computeVertexNormals(); return new THREE.Mesh(g, m); };
  const a = row(.0085, 1, .0215), b = row(.0075, -1, .0195), t = new THREE.Mesh(new THREE.SphereGeometry(.019 * k, 14, 10), d); t.scale.set(1.15, .95, .5); p.attach('head', a, V(0, up.y - .0098 * k, up.z - .0325 * k)); p.attach('jaw', b, V(0, lo.y + .0095 * k, lo.z - .031 * k)); p.attach('head', t, V(0, up.y - .016 * k, up.z - .066 * k));
}
/** scream, fear, sob, blink: 0..1. gaze [yaw, pitch] in rad */
export function face(p, { scream = 0, fear = 0, sob = 0, blink = 0, smile = 0, gaze = [0, 0], shut = 0, t = 0, sd = 0 } = {}) {
  p._f ||= Object.fromEntries(FB.filter(n => p.b[n]).map(n => [n, p.b[n].position.clone()])); const k = p.height / 1.75, mv = (n, x, y, z = 0) => { for (const [s, q] of [['_L', 1], ['_R', -1]]) { const b = p.b[n + s]; if (b) b.position.copy(p._f[n + s]).add(V(q * x, y, z).multiplyScalar(k)); } }, one = (n, x, y, z) => { if (p.b[n]) p.b[n].position.copy(p._f[n]).add(V(x, y, z).multiplyScalar(k)); };
  if (!p._m && p.rest.oris05 && scream + sob > .05) mouth(p); const tr = scream * .04 * sin(t * 31 + sd) + sob * .03 * sin(t * 17 + sd), e = max(scream * .8, fear), sq = max(sob * .7, scream * .25 * (1 + sin(t * 2.3 + sd * 3)) * .5 * (1 - min(1, smile)), smile * .22); p.rot('jaw', .04 - .07 * shut + .43 * scream + .1 * fear + .17 * sob + tr);
  mv('oculi01', -.0015 * e - .001 * sob, .0085 * e + .008 * sob, .001); mv('oculi02', .001, .0045 * e - .004 * sob); mv('levator05', .0055 * scream - .001 * fear + .004 * sob + .002 * smile, .003 * smile - .003 * scream - .004 * fear - .006 * sob, -.002 * scream); mv('risorius03', .005 * scream + .004 * sob + .0075 * smile, .001 * scream + .0055 * smile, -.002 * smile); mv('levator03', .002 * scream + .001 * sob, .0045 * scream + .003 * sob); mv('oris03', .0015 * scream + .002 * smile, .005 * scream + .002 * sob + .0022 * smile); mv('oris07', .002 * scream, -.004 * scream - .001 * sob, .001); one('oris05', 0, .005 * scream + .002 * sob, 0); one('oris01', 0, -.004 * scream, .001); one('levator06_L', .001 * scream, .003 * scream, 0); one('levator06_R', -.001 * scream, .003 * scream, 0);
  const lid = -.17 * e + .5 * sq + .62 * blink; for (const s of ['_L', '_R']) { if (p.b['orbicularis03' + s]) p.b['orbicularis03' + s].quaternion.copy(E(lid + .35 * gaze[1], 0, 0)); if (p.b['orbicularis04' + s]) p.b['orbicularis04' + s].quaternion.copy(E(.05 * e - .22 * sq - .12 * blink, 0, 0)); if (p.b['eye' + s]) p.b['eye' + s].quaternion.copy(E(gaze[1], gaze[0], 0)); } p.b.tongue00.position.copy(p._f.tongue00).add(V(0, -.004 * scream, -.006 * scream)); return p;
}
// A pose in numbers, metres for a 1.75 m person, feet on y = 0, facing +z. Lists are [x, y, z]; x points away from the body's midline on each side.
// h hip height, z/x hip shift, r hip [pitch, yaw, roll], s spine, l look, A(rm) offset from the shoulder, or from the ground when G = 1, e elbow pole, f fingers, m palm, c curl, F(oot) ankle, K knee pole, t toe pitch. A list of two is [left, right].
const two = a => Array.isArray(a[0]) ? a : [a, a], D = { h: .925, z: 0, x: 0, r: [0, 0, 0], s: [.02, 0, 0], l: [0, 0, 0], A: [.1, -.5, .05], G: 0, e: [.5, 0, -1], f: [-.02, -1, .18], m: [-1, 0, -.1], c: .3, F: [.11, .08, 0], K: [.12, 0, 1], t: 0 };
export const mk = o => { const q = { ...D, ...o }; for (const k of ['A', 'e', 'f', 'm', 'F', 'K']) q[k] = two(q[k]); for (const k of ['G', 'c', 't']) q[k] = Array.isArray(q[k]) ? q[k] : [q[k], q[k]]; return q; };
const mix = (a, b, k) => typeof a === 'number' ? a + (b - a) * k : a.map((x, i) => mix(x, b[i], k));
export const lerp = (a, b, k) => Object.fromEntries(Object.keys(D).map(n => [n, mix(a[n], b[n], k)]));
export function pose(p, q) {
  p._r ||= p.b.root.position.clone(); const k = p.height / 1.75, R = p.b.root; R.position.copy(p._r).add(V(q.x * k, 0, q.z * k)); R.position.y = p._r.y + (q.h - .925) * k; R.quaternion.copy(E(...q.r)); p.spine(...q.s); p.look(...q.l);
  ['L', 'R'].forEach((s, i) => { const u = i ? -1 : 1, W = (a, n = k) => V(a[0] * u * n, a[1] * n, a[2] * n); const f = W(q.F[i]); f.x += (p.ankle(s).x - .11 * k * u) * .0; p.limb(`upperleg01_${s}`, `lowerleg01_${s}`, `foot_${s}`, f, W(q.K[i], 1)); p.setW(`foot_${s}`, E(q.t[i], u * .12, 0)); p.rot(`clavicle_${s}`, 0, 0, u * .32 * (1 - q.G[i]) * ss(q.A[i][1], -.1, .3)); const sh = p.wp(`upperarm01_${s}`), h = sh.add(W(q.A[i])).lerp(W(q.A[i]), q.G[i]); p.arm(s, h, W(q.e[i], 1), W(q.f[i], 1).normalize(), W(q.m[i], 1).normalize(), q.c[i]); }); return p;
}
const back = [.13, .09, -.42]; // ankle when the knee is on the ground under the hip
export const P = {
  stand: mk({}),
  // hands to the face / on the head, standing
  scream: mk({ h: .9, s: [.1, 0, 0], l: [-.22, 0, 0], A: [-.045, .2, .12], e: [1, -.5, -.1], f: [-.25, 1, -.15], m: [-1, 0, -.35], c: .2, F: [[.14, .08, .06], [.14, .08, -.08]] }),
  ears: mk({ h: .82, r: [.2, 0, 0], s: [.35, 0, 0], l: [.1, 0, 0], A: [-.055, .12, .1], e: [1, -.1, .5], f: [-.35, 1, -.35], m: [-1, -.1, -.1], c: .22, F: [[.16, .08, .1], [.16, .08, -.1]], K: [.3, 0, 1] }),
  point: mk({ h: .9, r: [0, .25, 0], s: [-.05, .3, 0], l: [-.35, .35, 0], A: [[.38, .3, .2], [.16, .08, .24]], e: [[1, -.6, -.4], [.6, -1, 0]], f: [[.75, .6, .3], [-.5, .9, .1]], m: [[0, -1, .3], [-.6, 0, 1]], c: [.1, .3], F: [[.16, .08, .12], [.18, .08, -.12]] }),
  kneel: mk({ h: .49, z: -.02, r: [-.08, 0, 0], s: [-.1, 0, 0], l: [-.5, 0, 0], A: [-.02, .17, -.02], e: [1, .05, .1], f: [-.5, 1, -.3], m: [-1, -.2, -.2], c: .35, F: back, t: 1.45 }),
  plead: mk({ h: .4, z: -.14, r: [.1, 0, 0], s: [.05, 0, 0], l: [-.55, 0, 0], A: [-.145, .0, .36], e: [.7, -1, 0], f: [0, 1, .28], m: [-1, 0, 0], c: .04, F: back, t: 1.5 }),
  cower: mk({ h: .36, z: -.2, r: [.95, 0, 0], s: [.75, 0, 0], l: [.5, 0, 0], A: [-.08, .16, .16], e: [1, -.2, .5], f: [-.5, .5, -.7], m: [-.2, -1, -.4], c: .25, F: [.13, .09, -.4], t: 1.5 }),
  reach: mk({ h: .84, r: [.35, 0, 0], s: [.3, 0, 0], l: [-.25, 0, 0], A: [[.02, -.28, .42], [.16, -.3, .1]], e: [[.4, -1, 0], [1, 0, -1]], f: [[0, -.4, 1], [0, -.3, 1]], m: [[-.5, .8, .2], [-1, 0, 0]], c: [.15, .5], F: [[.14, .08, .3], [.16, .1, -.34]], t: [0, .45] }),
  // tripping
  stumble: mk({ h: .86, z: .1, r: [.5, .1, .05], s: [.3, .1, 0], l: [-.45, 0, 0], A: [[.3, .05, .36], [.34, -.08, .2]], e: [.8, -.2, -1], f: [[.2, .5, 1], [.3, .1, 1]], m: [0, -1, .4], c: .06, F: [[.1, .22, -.52], [.11, .1, .2]], t: [1.1, .1] }),
  dive: mk({ h: .56, z: .32, r: [1.05, 0, .05], s: [.05, 0, 0], l: [-.75, 0, 0], A: [[.2, .1, .98], [.24, .16, .9]], G: 1, e: [1, .1, -.4], f: [0, .35, 1], m: [0, -1, .4], c: .02, F: [[.13, .5, -.42], [.14, .26, -.5]], K: [.1, -.7, .6], t: 1.5 }),
  prone: mk({ h: .15, z: .5, r: [1.47, 0, 0], s: [-.12, 0, 0], l: [-.35, .25, 0], A: [[.3, .05, 1.2], [.36, .05, 1.0]], G: 1, e: [1, .3, -.6], f: [-.1, 0, 1], m: [0, -1, 0], c: .1, F: [[.16, .09, -.34], [.13, .09, -.32]], K: [.2, -1, 0], t: 1.55 }),
  pushup: mk({ h: .25, z: .46, r: [1.2, 0, 0], s: [-.5, 0, 0], l: [-.8, 0, 0], A: [[.24, .05, .98], [.24, .05, .94]], G: 1, e: [1, .2, -.7], f: [.05, 0, 1], m: [0, -1, 0], c: .05, F: [[.15, .09, -.35], [.16, .09, -.3]], K: [.25, -1, .1], t: 1.5 }),
  fours: mk({ h: .5, z: .3, r: [1.15, 0, 0], s: [.0, 0, 0], l: [-.85, 0, 0], A: [[.17, .05, .88], [.17, .05, .72]], G: 1, e: [.5, .1, -1], f: [0, 0, 1], m: [0, -1, 0], c: .05, F: [[.13, .09, -.1], [.13, .09, -.22]], t: 1.45 }),
  lunge: mk({ h: .6, z: .3, r: [.55, 0, 0], s: [.2, 0, 0], l: [-.55, 0, 0], A: [[.2, .1, .78], [.24, -.3, .1]], G: [1, 0], e: [.6, 0, -1], f: [[0, -.3, 1], [0, -.6, 1]], m: [[0, -1, 0], [-1, 0, 0]], c: [.05, .5], F: [[.13, .09, -.2], [.14, .08, .56]], t: [1.1, 0] }),
  // falling back, looking up at it
  tip: mk({ h: .62, z: -.28, r: [-.55, 0, 0], s: [.3, 0, 0], l: [-.1, 0, 0], A: [[.35, .1, .25], [.4, -.05, .1]], e: [1, -.5, -.4], f: [[.5, .6, .6], [.7, .2, .5]], m: [0, -.3, 1], c: .05, F: [[.16, .2, .36], [.17, .1, .2]], t: [-.35, -.2] }),
  sit: mk({ h: .13, z: -.42, r: [-.55, 0, 0], s: [.15, 0, 0], l: [-.1, 0, 0], A: [[.34, .05, -.82], [.36, .05, -.78]], G: 1, e: [.6, .2, -1], f: [.6, 0, -.6], m: [0, -1, 0], c: .08, F: [[.2, .08, .14], [.19, .08, .3]], K: [.35, 1, .2] }),
  shield: mk({ h: .13, z: -.42, r: [-.42, .2, 0], s: [.1, .1, .05], l: [-.15, .3, 0], A: [[.08, .24, .34], [.36, .05, -.76]], G: [0, 1], e: [[1, -.3, .2], [.6, .2, -1]], f: [[-.5, .9, .1], [.6, 0, -.6]], m: [[0, .1, 1], [0, -1, 0]], c: [.06, .08], F: [[.2, .08, .06], [.19, .08, .3]], K: [.35, 1, .2] }),
};
const seq = (L, t) => { let i = 0; while (i < L.length - 2 && t > L[i + 1][0]) i++; const [a, A, ea] = L[i], [b, B] = L[i + 1]; return lerp(A, B, ss(t, a, b)); };
const shiver = (q, t, sd, a = 1) => { const n = (f, d) => sin(t * f + sd * 1.7 + d) * a; q.h += .006 * n(13, 0); q.s = [q.s[0] + .025 * n(11, 1), q.s[1] + .03 * n(5, 2), q.s[2] + .02 * n(7, 3)]; q.l = [q.l[0] + .05 * n(9, 1), q.l[1] + .09 * n(4.3, 2), q.l[2] + .03 * n(6, 0)]; q.A = q.A.map((h, i) => q.G[i] > .5 ? h : [h[0] + .008 * n(15, i), h[1] + .01 * n(17, 2 + i), h[2] + .008 * n(14, 4 + i)]); return q; };
/** hold a pose, shaking with fear */
export const hold = (p, name, t, sd = 0, a = 1) => pose(p, shiver(lerp(P[name], P[name], 0), t, sd, a));
/** from a to b at t0..t1, then trembling */
export const to = (p, a, b, t, t0, t1, sd = 0) => pose(p, shiver(lerp(P[a], P[b], ss(t, t0, t1)), t, sd, .4 + .6 * ss(t, t0, t1)));
// run as numbers, so that every action can blend out of it
export function stride(ph, { lean = .26, arms = 'pump', back = 0, limp = 0, narrow = 0 } = {}) {
  const w = sin(ph), o = { h: .865 + .02 * narrow + .05 * abs(cos(ph)) - limp * .03 * max(0, w), z: .0, r: [lean * .35, .12 * w, .03 * cos(ph)], s: [lean * .7, -.3 * w + .55 * back, 0], l: [-.28 + .1 * back, .12 * w + .85 * back, 0], F: [], t: [], A: [], e: [], f: [], m: [], c: .8, K: [.06, 0, 1] };
  for (const i of [0, 1]) { const a = ph + i * PI, n = 1 - .6 * narrow, sw = sin(a) * n, up = max(0, cos(a)) * n, l = i ? 1 - limp * .5 : 1, b = -sw * .5 + .5; o.F.push([.085, .1 + .38 * up * l + .14 * max(0, -sw) * l, sw * .46 * l]); o.t.push(sw < 0 ? -sw * .95 + up * .35 : up * .5 - .15);
    if (arms === 'up') { o.A.push([.2 + .07 * sin(a * 1.3), .34 + .1 * cos(a), .1 + .1 * sw]); o.e.push([1, -.4, -.3]); o.f.push([.25, 1, .1 + .3 * sw]); o.m.push([-.2, 0, 1]); } else if (arms === 'head') { o.A.push([-.04, .22 + .015 * w, .03]); o.e.push([1, .15, .3]); o.f.push([-.6, .8, -.3]); o.m.push([-.8, -.5, -.1]); } else { o.A.push([.1 - .07 * b, -.34 + .28 * b, -.25 + .6 * b]); o.e.push([.5, -.5, -1]); o.f.push([-.12, -.1 + b, 1 - b * .5]); o.m.push([-1, 0, 0]); } }
  if (arms === 'up') o.c = .1; if (arms === 'head') o.c = .3; return mk(o);
}
const SK = { woman: 1, dadi: 1 }; // skirts only stretch so far
export const flee = (p, ph, o) => pose(p, stride(ph, { narrow: SK[p.name] || 0, ...o }));
/** run, catch a foot at t0, dive, hit the road, look up, scramble on. Returns the ground covered since t0 (add to the run's own travel before it) */
export function trip(p, t, t0, ph, { v = 5, up = 1.35, sd = 0 } = {}) {
  const q = t - t0; if (q < 0) { pose(p, stride(ph)); return v * q; }
  const c = ph - (t - t0) * 14.5, r0 = stride(c); pose(p, q < .95 ? seq([[0, r0], [.17, P.stumble], [.4, P.dive], [.56, P.prone], [.95, P.pushup]], q) : q < up ? shiver(lerp(P.pushup, P.fours, ss(q, .95, up)), t, sd, .6) : seq([[up, P.fours], [up + .35, P.lunge], [up + .62, stride((q - up) * 14.5 + .5)]], q));
  const sl = q < .56 ? v * q * (1 - .25 * q) : v * .56 * .86 + .5 * (1 - Math.exp(-(q - .56) * 6)); return sl + (q > up ? 2.6 * (q - up) ** 2 : 0);
}
/** scrambling away on hands and knees; ph advances about 9 rad/s */
export function crawl(p, ph, t = 0, sd = 0) { const q = lerp(P.fours, P.fours, 0), w = sin(ph), up = a => max(0, cos(a)); q.h += .015 * cos(ph * 2); q.r = [1.15, .1 * w, .07 * w]; q.l = [-.8, .25 * sin(ph * .5 + sd), 0]; q.A = [[.18, .05 + .12 * up(ph), .78 + .17 * w], [.18, .05 + .12 * up(ph + PI), .78 - .17 * w]]; q.F = [[.13, .09 + .03 * up(ph + PI), -.16 - .15 * w], [.13, .09 + .03 * up(ph), -.16 + .15 * w]]; return pose(p, q); }
/** steps back staring up, sits down hard, shuffles backwards, one arm up. Moves about -.5 m/s after the fall */
export function fallBack(p, t, t0, sd = 0) { const q = t - t0; if (q < .6) return pose(p, shiver(seq([[-.3, P.scream], [0, P.scream], [.28, P.tip], [.5, P.sit]], q), t, sd, .6)); const ph = t * 9, a = lerp(P.sit, P.shield, ss(q, 1.0, 1.35)), k = 1 - ss(q, 1.0, 1.3), w = sin(ph) * k; a.F = a.F.map((f, i) => [f[0], f[1] + .07 * k * max(0, cos(ph + i * PI)), f[2] + .11 * w * (i ? -1 : 1)]); a.A = a.A.map((h, i) => a.G[i] > .5 ? [h[0], h[1] + .05 * k * max(0, cos(ph + PI + i * PI)), h[2] - .08 * w * (i ? -1 : 1)] : h); return pose(p, shiver(a, t, sd, .8)); }
