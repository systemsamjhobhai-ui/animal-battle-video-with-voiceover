import * as THREE from 'three';
import { createStage, glossyFloor } from './stage.js';
import { mat, rnd, reseed, glow } from './mat.js';
import { guns, objects, gear } from './props.js';
import { more } from './props2.js';
import { Person } from './people.js';
const q = new URLSearchParams(location.search), W = +q.get('w') || 1080, H = +q.get('h') || 1920, scn = q.get('s') || 'people', V = (...a) => new THREE.Vector3(...a);
const studio = (o = {}) => { const s = createStage({ w: W, h: H, golden: false, sun: [-.5, .75, .62], fog: .006, fogH: 3, bloom: .22, envI: .5, sunI: 3.4, cloud: 0, shadow: 6, ...o }); s.scene.children.filter(c => c.geometry?.type === 'SphereGeometry').forEach(c => c.visible = false); s.scene.background = new THREE.Color(o.bg || '#3b4650');
  const rim = new THREE.DirectionalLight('#9cc4ff', 2.2); rim.position.set(5, 4, -6); const warm = new THREE.DirectionalLight('#ffb37a', 1.5); warm.position.set(-6, 3, -5); s.scene.add(rim, warm);
  glossyFloor(s, W, H, new THREE.MeshStandardMaterial({ color: '#59626a', roughness: .62 }), 70, .4); s.scene.fog = new THREE.Fog(o.bg || '#3b4650', 9, 34); return s; };
const tag = (s, text, x, y, z, size = .11) => { const c = document.createElement('canvas'); c.width = 768; c.height = 128; const g = c.getContext('2d'); g.font = '600 74px "Liberation Sans",Arial,sans-serif'; g.textAlign = 'center'; g.fillStyle = '#fff'; g.fillText(text, 384, 90); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(size * 6, size), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); m.position.set(x, y, z); s.tags.add(m); return m; };
const S = {
  async person() { // one person, full body (view=face for a close-up)
    const s = studio({ shadow: 2.2 }), n = q.get('n') || 'commando', p = await Person.load(n); dress(p); s.scene.add(p.root); const f = q.get('view') === 'face', y = p.head[0].y * .45 + p.head[1].y * .55; p.root.rotation.y = .3; s.cam.fov = f ? 14 : 24; s.cam.updateProjectionMatrix(); s.cam.position.set(0, f ? y : 1.25, f ? 2.1 : 5.6); s.cam.lookAt(0, f ? y : p.height * .5, 0); return s; },
  async people() {
    const s = studio({ shadow: 4.5 }); const rows = [['businessman', 'commando', 'guard', 'fisherman', 'worker'], ['woman', 'uncle', 'dadi', 'boy', 'girl']];
    for (let r = 0; r < 2; r++) for (let i = 0; i < 5; i++) { const p = await Person.load(rows[r][i]); dress(p, i % 2 ? 1 : -1); p.root.position.set((i - 2) * (r ? .78 : .84), r ? 0 : .42, r ? .8 : -.75); p.root.rotation.y = -(i - 2) * .1; s.scene.add(p.root); }
    const st = new THREE.Mesh(new THREE.BoxGeometry(5.4, .42, 1.3), mat('#353b41', { kind: 'plaster', rough: .6, rep: 3 })); st.position.set(0, .21, -.85); st.castShadow = st.receiveShadow = true; s.scene.add(st);
    s.cam.fov = 26; s.cam.updateProjectionMatrix(); s.cam.position.set(0, 1.75, W > H ? 6.6 : 11.5); s.cam.lookAt(0, 1.02, 0); return s; },
  async guns() {
    const s = studio({ bg: '#2a3037', shadow: 1.6, bloom: .15, envI: .9 }); const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), mat('#5d5548', { kind: 'cloth', rough: .95, dirt: .3, rep: 9 })); wall.receiveShadow = true; wall.position.set(0, 1, -.06); s.scene.children.filter(c => c.rotation.x < -1.5).forEach(c => c.visible = false); s.scene.add(wall);
    const names = { akRifle: 'AK rifle', carbine: 'Carbine', sniper: 'Sniper rifle', shotgun: 'Shotgun', smg: 'SMG', pistol: 'Pistol' }; let y = 2.06; for (const k in names) { const g = guns[k](); g.rotation.y = Math.PI / 2; const b = new THREE.Box3().setFromObject(g), c = b.getCenter(V()); const h = b.max.y - b.min.y; g.position.set(-c.x, y - h / 2 - c.y, .035); s.scene.add(g); tag(s, names[k], 0, y - h - .045, .05, .055); y -= h + .125; }
    s.cam.fov = 20; s.cam.updateProjectionMatrix(); s.cam.position.set(.1, .94, 7); s.cam.lookAt(0, .94, 0); return s; },
  async gun() { const s = studio({ bg: '#39424b', shadow: 1, bloom: .15, envI: .9 }), g = guns[q.get('n')](); g.position.y = .6; g.rotation.y = Math.PI / 2 - .45; s.scene.add(g); const b = new THREE.Box3().setFromObject(g), c = b.getCenter(V()), z = b.getSize(V()); g.position.x -= c.x; s.cam.fov = 18; s.cam.updateProjectionMatrix(); s.cam.position.set(0, c.y + .25, Math.max(z.x * 3.6 / (W / H), z.y * 5)); s.cam.lookAt(0, c.y, 0); return s; },
  async objects() {
    const s = studio({ shadow: 7 }), rows = [['streetLamp', 'hut', 'palm', 'liftDoor'], ['charpai', 'autoRickshaw', 'fishingBoat'], ['bench', 'drum', 'crate', 'sandbags', 'plantPot', 'dustbin'], ['suitcase', 'cone', 'tyre', 'lpgCylinder', 'matka', 'jerrycan', 'extinguisher'], ['cricket', 'drone', 'chai', 'torch', 'walkie']], zs = [-6.2, -2.6, .2, 1.9, 3.1], ws = [9.4, 7.2, 6, 4.5, 2.9], sc = [1, 1, 1, 1, 1.35];
    rows.forEach((r, i) => r.forEach((n, j) => { const o = n === 'palm' ? objects.palm(4.6, .7) : objects[n](); o.position.set(((j + .5) / r.length - .5) * ws[i], 0, zs[i]); o.scale.setScalar(sc[i]); o.rotation.y = { autoRickshaw: .6, fishingBoat: .9, charpai: 1.15, bench: .25, torch: .7, hut: .2 }[n] ?? .25 - j * .1; s.scene.add(o); }));
    s.cam.fov = 30; s.cam.updateProjectionMatrix(); s.cam.position.set(0, 4.6, W > H ? 11.5 : 17); s.cam.lookAt(0, 1.25, -1); return s; },
  async object() { const s = studio({ shadow: 4 }), o = (objects[q.get('n')] || more[q.get('n')])(); o.rotation.y = +(q.get('ry') || .6); s.scene.add(o); o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o), c = b.getCenter(V()), r = b.getSize(V()).length() / 2; s.cam.fov = 24; s.cam.updateProjectionMatrix(); s.cam.position.copy(c).add(V(0, r * .9, r * 5)); s.cam.lookAt(c); return s; },
  async objects2() {
    const s = studio({ shadow: 5 }), rows = [['rocket', 'trafficLight', 'bicycle', 'telescope', 'robot'], ['anchor', 'oldTV', 'treasureChest', 'tableFan'], ['tabla', 'pressureCooker', 'lantern', 'clock']], zs = [-2.6, .1, 1.7], ws = [7, 4.6, 3.4];
    rows.forEach((r, i) => r.forEach((n, j) => { const o = more[n](); o.position.set(((j + .5) / r.length - .5) * ws[i], 0, zs[i]); o.rotation.y = n === 'bicycle' ? 1.25 : .3 - j * .15; s.scene.add(o); }));
    s.cam.fov = 28; s.cam.updateProjectionMatrix(); s.cam.position.set(0, 3.3, 9.3); s.cam.lookAt(0, .88, -.4); return s; },
  async film() { return (await import('./film.js')).shot(q.get('n'), { W, H }); },
  async arch() { const { City, ORDER } = await import('./arch.js'), { upgrade } = await import('./hd.js'), { DAY } = await import('./stop.js'), one = q.get('n'), s = createStage({ w: W, h: H, golden: false, colors: DAY, sun: [.5, .62, .72], fog: .0015, fogH: 30, shadow: one ? 26 : 62, bloom: .18, envI: 1.3, sunI: 5 }), g = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), mat('#8b877e', { kind: 'plaster', rough: .95, dirt: .3, rep: 90 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; s.scene.add(g);
    const C = new City(), dim = { heritage: [5, 6, 4], flats: [5, 8, 4], brick: [5, 7, 4], tower: [4, 15, 5], deco: [5, 12, 5], modern: [5, 8, 4] }; (one ? [one] : ORDER).forEach((n, i, a) => C.add(n, ...dim[n], { pos: [(i - (a.length - 1) / 2) * 19, 0, 0], seed: +(q.get('seed') || 2) + i })); s.scene.add(C.build()); const pre = upgrade(s, { lit: .25 }), r = s.render; s.render = () => { pre(); r.call(s); };
    const h = one ? dim[one][1] * 3.1 + (one === 'tower' || one === 'deco' ? 10 : 5) : 40; s.cam.fov = one ? 32 : 26; s.cam.updateProjectionMatrix(); const d = one ? Math.max(h, 20 * H / W) * 1.95 : 118 * 2.25 * .5 * H / W / .46 * .93; s.cam.position.set(one ? d * .5 : 0, h * (one ? .42 : .6), d * (one ? .87 : 1)); s.cam.lookAt(0, h * .47, 0); if (q.get('close')) { s.cam.fov = 40; s.cam.updateProjectionMatrix(); s.cam.position.set(3, 3.2, 17); s.cam.lookAt(0, 5.4, 6); } s.sun.target.position.set(0, h * .4, 0); s.sun.position.copy(s.sd).multiplyScalar(45).add(s.sun.target.position); return s; },
  async stop() { return (await import('./stop.js')).shots[q.get('n')]({ W, H }); },
  async pfp() { return (await import('./brand.js')).pfp({ W, H, dress }); },
  async banner() { return (await import('./brand.js')).banner({ W, H, dress }); },
  async beach() { return (await import('./beach.js')).beach({ W, H, dress }); },
};
export function dress(p, sw = 1) {
  const n = p.name;
  if (n === 'commando') { p.wear('helmet'); const v = p.rest.spine02; p.idle(sw, 0); p.spine(.05, .32, 0).look(.0, -.2, 0); const ch = p.wp('spine01'); p.hold(guns.carbine(), ch.clone().add(V(-.03, -.1, .27)), V(.72, -.5, .42)); const po = gear.pouches(); p.attach('spine03', po, p.rest.spine03.clone().add(V(0, -.0, .2))); }
  else if (n === 'worker') { p.wear('hardHat'); p.idle(sw); }
  else if (n === 'guard') { p.idle(sw, 0); const sh = p.wp('upperarm01_L'); p.arm('L', sh.clone().add(V(.1, -.5, .04)), V(.5, 0, -1), V(0, -1, .15), V(-1, 0, 0), .35); const g = objects.walkie(), e = p.wp('spine01'); p.arm('R', e.clone().add(V(-.13, .05, .25)), V(-.7, -1, 0), V(.45, .75, .1), V(.3, 0, -1), .9); p.root.updateMatrixWorld(true); const w = p.wp('wrist_R'), f = p.wp('finger3-2_R'); g.position.copy(w.lerp(f, .75)).add(V(.01, -.05, -.03)); g.rotation.set(0, Math.PI - .3, -.2); p.root.add(g); }
  else if (n === 'girl') { p.idle(sw, 0); const sh = p.wp('upperarm01_L'), k = p.height / 1.75; p.arm('L', sh.clone().add(V(.1, -.5, .05).multiplyScalar(k)), V(.5, 0, -1), V(0, -1, .15), V(-1, 0, 0), .3); const r = p.wp('upperarm01_R'); p.arm('R', r.clone().add(V(-.24, .3, .1).multiplyScalar(k)), V(-1, -.7, 0), V(-.15, 1, .05), V(0, 0, 1), .08); }
  else p.idle(sw);
  return p;
}
window.ready = S[scn]().then(s => { window.stage = s; const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true });
  window.frame = t => { const n = s.sub || 1; if (n < 2) { s.update?.(t); s.render(); return s.r.domElement.toDataURL('image/jpeg', .94); }
    const A = new Float32Array(W * H * 4); for (let i = 0; i < n; i++) { s.first = s.r.shadowMap.autoUpdate = !i; s.cam.setViewOffset(W, H, [.25, -.25, .1, -.1][i % 4], [-.1, .1, .25, -.25][i % 4], W, H); s.update(Math.max(0, t + (i / n - .5 + .5 / n) * (n < 3 ? .1 : n < 4 ? .34 : .55) / 30)); s.render(); g.drawImage(s.r.domElement, 0, 0); const d = g.getImageData(0, 0, W, H).data; for (let k = 0; k < d.length; k++) A[k] += d[k] * d[k]; } // average in near-linear light
    const o = g.createImageData(W, H); for (let k = 0; k < A.length; k++) o.data[k] = Math.sqrt(A[k] / n); g.putImageData(o, 0, 0); return c.toDataURL('image/jpeg', .94); }; }).catch(e => { window.err = e.stack || String(e); });
