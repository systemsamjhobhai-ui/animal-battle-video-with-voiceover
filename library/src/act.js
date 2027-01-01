// Moving people: run cycle, airborne flailing, blends between poses. All are pure functions of time.
import * as THREE from 'three';
import { Person } from './people.js';
const V = (...a) => new THREE.Vector3(...a), quat = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z));
const base = p => { p._r ||= p.b.root.position.clone(); p.b.root.position.copy(p._r); p._k ||= p.height / 1.75; return p._k; };
export const jaw = (p, a) => p.rot('jaw', a);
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
