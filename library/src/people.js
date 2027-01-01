// Loads the generated people and poses them: two-bone arm/leg IK, palm orientation, finger curls, grips.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { gear } from './props.js';
const L = new GLTFLoader(), V = (...a) => new THREE.Vector3(...a), Q = () => new THREE.Quaternion();
export class Person {
  static async load(name) { const g = await L.loadAsync(`/models/people/${name}.glb`); return new Person(name, g); }
  constructor(name, g) {
    this.name = name; this.root = new THREE.Group(); this.root.add(g.scene); this.b = {}; this.rest = {};
    g.scene.updateMatrixWorld(true);
    g.scene.traverse(o => {
      if (o.isBone) { this.b[o.name] = o; this.rest[o.name] = o.getWorldPosition(V()); }
      if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; const m = o.material; if (m.map) m.map.anisotropy = 8; if (m.name === 'vest') { m.customProgramCacheKey = () => 'vest'; m.onBeforeCompile = h => { h.vertexShader = h.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>\n{ vec4 fw = projectionMatrix * (mvPosition + vec4(0., 0., .022, 0.)); gl_Position.z = fw.z / fw.w * gl_Position.w; }`); }; } /* and the vest 2 cm in front of the shirt */ if (m.name.startsWith('hair')) { m.alphaTest = .25; m.alphaToCoverage = true; m.side = THREE.DoubleSide; } if (/^eye(br|la)/.test(m.name)) { m.transparent = true; m.alphaTest = .02; m.depthWrite = false; } if (m.name === 'skin') { const H = g.scene.getObjectByName('root').userData.head[0][1] - .13; m.customProgramCacheKey = () => 'skin' + H.toFixed(5); m.onBeforeCompile = h => { h.vertexShader = h.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>\nif (position.y < ${H.toFixed(5)}) { vec4 bk = projectionMatrix * (mvPosition + vec4(0., 0., -.03, 0.)); gl_Position.z = bk.z / bk.w * gl_Position.w; }`); }; } /* skin sits 3 cm deeper than it is, so it never pokes through cloth */ if (m.name.startsWith('eyes:')) { m.envMapIntensity = 1.6; } if (m.name.startsWith('eyel') || m.name.startsWith('eyeb')) o.castShadow = false; }
    });
    const u = this.b.root.userData; this.height = u.height; this.head = u.head.map(a => V(...a));
  }
  wq(n) { return this.b[n].getWorldQuaternion(Q()).premultiply(this.root.getWorldQuaternion(Q()).invert()); }
  wp(n) { return this.root.worldToLocal(this.b[n].getWorldPosition(V())); }
  setW(n, q) { this.root.updateMatrixWorld(true); const p = this.b[n].parent.isBone ? this.wq(this.b[n].parent.name) : Q(); this.b[n].quaternion.copy(p.invert().multiply(q)); this.root.updateMatrixWorld(true); }
  rot(n, x = 0, y = 0, z = 0) { this.b[n].quaternion.setFromEuler(new THREE.Euler(x, y, z)); this.root.updateMatrixWorld(true); return this; }
  /** lean/twist spread along the spine */
  spine(x = 0, y = 0, z = 0) { for (const n of ['spine04', 'spine03', 'spine02', 'spine01']) this.rot(n, x / 4, y / 4, z / 4); return this; }
  look(x = 0, y = 0, z = 0) { for (const n of ['neck01', 'neck02', 'head']) this.rot(n, x / 3, y / 3, z / 3); return this; }
  limb(a, b, e, target, pole, swing = 1) {
    this.root.updateMatrixWorld(true); const S = this.wp(a), l1 = this.rest[a].distanceTo(this.rest[b]), l2 = this.rest[b].distanceTo(this.rest[e]); const d = target.clone().sub(S); const D = Math.min(d.length(), (l1 + l2) * .999); d.normalize();
    const c = (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), h = Math.sqrt(Math.max(0, 1 - c * c)) * l1; const p = pole.clone().addScaledVector(d, -pole.dot(d)).normalize(); const K = S.clone().addScaledVector(d, c * l1).addScaledVector(p, h), T = S.clone().addScaledVector(d, D);
    this.setW(a, Q().setFromUnitVectors(this.rest[b].clone().sub(this.rest[a]).normalize(), K.clone().sub(S).normalize()));
    const f = T.sub(K).normalize(); this.setW(b, Q().setFromUnitVectors(this.rest[e].clone().sub(this.rest[b]).normalize(), f)); return f;
  }
  /** s: 'L' | 'R'. fingers = direction the fingers point, palm = direction the palm faces */
  arm(s, target, pole, fingers, palm, curl = .25) {
    const f = this.limb(`upperarm01_${s}`, `lowerarm01_${s}`, `wrist_${s}`, target, pole);
    if (fingers) {
      const w = this.rest[`wrist_${s}`], F = this.rest[`finger3-1_${s}`].clone().sub(w).normalize(), A = this.rest[`finger2-1_${s}`].clone().sub(this.rest[`finger5-1_${s}`]).normalize();
      const N = (s === 'L' ? V().crossVectors(A, F) : V().crossVectors(F, A)).normalize(); // rest palm normal
      const B = (x, n) => { const z = n.clone().addScaledVector(x, -n.dot(x)).normalize(); return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, z, V().crossVectors(x, z))); };
      const R0 = B(F, this.palmFix(s, N)), R1 = B(fingers.clone().normalize(), palm.clone()), q = R1.multiply(R0.invert());
      // share the forearm twist so the sleeve does not collapse at the wrist
      const fq = this.wq(`lowerarm01_${s}`), dl = q.clone().multiply(fq.clone().invert()), pr = V(dl.x, dl.y, dl.z).dot(f); const tw = new THREE.Quaternion(f.x * pr, f.y * pr, f.z * pr, dl.w).normalize();
      this.setW(`lowerarm02_${s}`, Q().slerp(tw, .6).multiply(fq)); this.setW(`wrist_${s}`, q);
    }
    this.curl(s, curl); return this;
  }
  palmFix(s, N) { const t = this.rest[`finger1-2_${s}`].clone().sub(this.rest[`finger3-1_${s}`]); return N.dot(V(0, -1, 0)) + N.dot(t) * 4 < 0 ? N.negate() : N; }
  curl(s, c, idx = c, th = c * .6) {
    const ax = this.rest[`finger2-1_${s}`].clone().sub(this.rest[`finger5-1_${s}`]).normalize(), F = this.rest[`finger3-1_${s}`].clone().sub(this.rest[`wrist_${s}`]).normalize(); let N = V().crossVectors(ax, F).normalize(); N = this.palmFix(s, N); const sg = V().crossVectors(ax, F).dot(N) > 0 ? 1 : -1;
    for (let f = 2; f < 6; f++) for (let j = 1; j < 4; j++) this.b[`finger${f}-${j}_${s}`].quaternion.setFromAxisAngle(ax, sg * (f === 2 ? idx : c) * [1, 1.25, .8][j - 1]);
    for (let j = 2; j < 4; j++) this.b[`finger1-${j}_${s}`].quaternion.setFromAxisAngle(ax, sg * th * .8); return this;
  }
  leg(s, foot, pole = V(0, 0, 1), yaw = 0) { this.limb(`upperleg01_${s}`, `lowerleg01_${s}`, `foot_${s}`, foot, pole); this.setW(`foot_${s}`, Q().setFromAxisAngle(V(0, 1, 0), yaw)); return this; }
  ankle(s) { return this.rest[`foot_${s}`].clone(); }
  attach(bone, o, local) { this.root.updateMatrixWorld(true); this.b[bone].add(o); o.position.copy(local).sub(this.rest[bone]); return o; }
  /** relaxed standing; sw gives each person a slightly different weight shift */
  idle(sw = 1, arms = 1) {
    const k = this.height / 1.75; this.b.root.position.x += .018 * sw * k; this.b.root.position.y -= .012 * k; this.spine(.02, .05 * sw, -.03 * sw); this.look(.03, -.12 * sw, .03 * sw);
    for (const s of ['L', 'R']) { const q = s === 'L' ? 1 : -1, a = this.ankle(s); a.x *= q * sw > 0 ? .78 : 1.05; a.z += q * sw > 0 ? 0 : .06 * k; this.leg(s, a, V(q * .12, 0, 1), q * (q * sw > 0 ? .1 : .32)); if (arms) { const sh = this.wp(`upperarm01_${s}`); this.arm(s, sh.clone().add(V(q * .1, -.5, .05 + .03 * sw * q).multiplyScalar(k)), V(q * .5, 0, -1), V(q * -.02, -1, .18), V(-q, 0, -.1), .32); } } return this;
  }
  wear(kind, color) { const [a, b] = this.head, c = a.clone().add(b).multiplyScalar(.5), w = (b.x - a.x) / 2, d = (b.z - a.z) / 2; const h = gear[kind](Math.min(w, .1) + .018, .125, d + .02, color); return this.attach('head', h, V(c.x, b.y - .1, c.z - .006)); }
  /** put a gun in both hands. pos = bore origin in person space, dir = aim direction */
  hold(gun, pos, dir, { two = true, roll = 0 } = {}) {
    gun.position.copy(pos); gun.quaternion.setFromUnitVectors(V(0, 0, 1), dir.clone().normalize()); gun.rotateZ(roll); this.root.add(gun); gun.updateMatrix(); const u = gun.userData, P = a => V(...a).applyMatrix4(gun.matrix), D = (x, y, z) => V(x, y, z).applyQuaternion(gun.quaternion), k = this.handLen('R');
    const g = P(u.grip); this.arm('R', g.clone().add(D(-.022, .03, -k * .82)), V(-.75, -1, -.25), D(.12, -.18, 1), D(1, -.1, .05), 1.02); this.curl('R', 1.05, .55, .5);
    if (two) { const f = P(u.fore); if (u.fore[2] < 0) { this.arm('L', f.clone().add(D(.045, -.005, -k * .7)), V(.75, -1, -.2), D(-.3, -.1, 1), D(-1, .1, -.1), .95); } else { this.arm('L', f.clone().add(D(.03, -.034, -k * .72)), V(.55, -1, 0), D(-.22, .08, 1), D(-.25, 1, .1), 1.15); } } return this;
  }
  handLen(s) { return this.rest[`wrist_${s}`].distanceTo(this.rest[`finger3-1_${s}`]); }
}
