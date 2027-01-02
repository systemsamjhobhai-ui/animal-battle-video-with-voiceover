// Moving people: run cycle, airborne flailing, blends between poses. All are pure functions of time.
import * as THREE from 'three';
import { Person } from './people.js';
import { face, hold, flee, trip, crawl, fallBack, to } from './life.js';
const V = (...a) => new THREE.Vector3(...a), quat = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z));
const base = p => { p._r ||= p.b.root.position.clone(); p.b.root.position.copy(p._r); p._k ||= p.height / 1.75; return p._k; };
/** open mouth with the whole face behind it: a = .32 is a full shout */
export const jaw = (p, a) => face(p, { scream: Math.min(1, Math.max(0, (a - .08) / .27)), fear: Math.min(1, a * 3.2) });
export function run(p, ph) {
  const k = base(p); p.spine(.26, .2 * Math.sin(ph), 0); p.look(-.3, -.16 * Math.sin(ph), 0);
  p.b.root.position.y += (-.07 + .05 * Math.abs(Math.cos(ph))) * k;
  for (const s of ['L', 'R']) { const q = s === 'L' ? 1 : -1, a = ph + (q > 0 ? 0 : Math.PI), sw = Math.sin(a), up = Math.max(0, Math.cos(a)), f = p.ankle(s).add(V(-q * .03, .03 + .36 * up + .12 * Math.max(0, -sw), sw * .44).multiplyScalar(k)); p.limb(`upperleg01_${s}`, `lowerleg01_${s}`, `foot_${s}`, f, V(q * .06, 0, 1)); p.setW(`foot_${s}`, quat(sw < 0 ? -sw * .95 + up * .35 : up * .5 - .15, 0, 0));
    const b = -sw * .5 + .5, h = p.wp(`upperarm01_${s}`).add(V(q * (.1 - .09 * b), -.33 + .27 * b, -.24 + .58 * b).multiplyScalar(k)); p.arm(s, h, V(q * .5, -.5, -1), V(-q * .12, -.1 + b, 1 - b * .5), V(-q, 0, 0), .95); }
  return p;
}
/** thrown forward, arms and legs thrashing. t in seconds, sd offsets each person */
export function fly(p, t = 0, sd = 0, amp = 1) {
  const k = base(p), o = (f, d = 0) => Math.sin(t * f + sd * 2.3 + d) * amp; p.spine(-.3 + .08 * o(6), .12 * o(5, 1), .08 * o(4)); p.look(-.7 + .1 * o(7), .16 * o(5), .05 * o(6));
  for (const s of ['L', 'R']) { const q = s === 'L' ? 1 : -1, a = q > 0 ? 0 : 2.1; p.arm(s, p.wp(`upperarm01_${s}`).add(V(q * .36, .28 + .2 * o(8, a), .14 + .14 * o(8, a + 1.5)).multiplyScalar(k)), V(q, -.3, -.5), V(q * .5, .9 + .3 * o(8, a + .6), .2), V(0, -.25, 1), .18); p.limb(`upperleg01_${s}`, `lowerleg01_${s}`, `foot_${s}`, p.ankle(s).add(V(q * .05, .22 + .1 * o(9, a), -.3 + .2 * o(9, a + 1)).multiplyScalar(k)), V(q * .1, 0, 1)); p.setW(`foot_${s}`, quat(.95, 0, 0)); }
  return p;
}
export function stand(p, t = 0, sw = 1) { base(p); p.idle(sw); p.spine(.02 + .01 * Math.sin(t * 2), .05 * sw, -.03 * sw); return p; }
/** hanging on to something overhead (local hand height y), legs streaming */
export function hang(p, t, y) { const k = base(p); p.spine(-.12 + .06 * Math.sin(t * 9), 0, .1 * Math.sin(t * 7)); p.look(-.45, .2 * Math.sin(t * 4), 0); for (const s of ['L', 'R']) { const q = s === 'L' ? 1 : -1; p.arm(s, V(q * .03, y + q * .05, .1), V(q, 0, .3), V(-q * .7, .6, .2), V(0, .2, -1), 1.1); p.limb(`upperleg01_${s}`, `lowerleg01_${s}`, `foot_${s}`, p.ankle(s).add(V(q * .04, .1 + .07 * Math.sin(t * 13 + q), -.16 + .22 * Math.sin(t * 13 + q * 1.3)).multiplyScalar(k)), V(0, 0, 1)); p.setW(`foot_${s}`, quat(.9, 0, 0)); } return p; }
export function blend(p, A, B, k) { A(p); const a = Object.entries(p.b).map(([n, b]) => [b, b.quaternion.clone(), b.position.clone()]); B(p); for (const [b, q, v] of a) { b.quaternion.copy(q.slerp(b.quaternion, k)); b.position.lerpVectors(v, b.position, k); } p.root.updateMatrixWorld(true); return p; }
/** person inside a group that pivots at mid-body (pivot .55 of height) or at the feet (pivot 0) */
export async function actor(s, n, pivot = .55, scale = 1) { const p = await Person.load(n), g = new THREE.Group(); g.add(p.root); p.root.position.y = -p.height * pivot; g.scale.setScalar(scale); g.p = p; (s.scene || s).add(g); return g; }

/** people with jobs. list: [name, act, x, z, heading, {ph, v, t0, arms, back}]. acts: run, trip, back, crawl, or any pose in life.js (held, trembling) */
export async function crowd(s, list) {
  const L = []; for (const [n, act, x, z, ry = 0, o = {}] of list) L.push([await actor(s, n, 0), act, x, z, ry, o]);
  return t => L.forEach(([g, act, x, z, ry, { ph = 0, v = 5.2, t0 = 0, scream, ...o }], i) => { const p = g.p; let d = 0; if (act === 'run') { flee(p, t * 14.5 + ph, o); d = v * t; } else if (act === 'trip') d = v * t0 + trip(p, t, t0, t * 14.5 + ph, { v, sd: i }); else if (act === 'crawl') { crawl(p, t * 8.5 + ph, t, i); d = .95 * t; } else if (act === 'back') { fallBack(p, t, t0, i); d = -.45 * Math.max(0, Math.min(t - t0, 1.1)); } else if (o.from) to(p, o.from, act, t, t0, t0 + .55, i); else hold(p, act, t, i);
    g.position.set(x + Math.sin(ry) * d, 0, z + Math.cos(ry) * d); g.rotation.y = ry; const breath = .5 + .5 * Math.sin(t * 5.2 + i * 2.1); face(p, { scream: scream ?? .62 + .38 * breath, fear: 1, sob: act === 'plead' || act === 'cower' ? .7 : 0, t, sd: i }); });
}
