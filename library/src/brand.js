// Channel art: half real / half X-ray portrait, and the cast banner.
import * as THREE from 'three';
import { createStage } from './stage.js';
import { Person } from './people.js';
import { beach } from './beach.js';
export async function pfp({ W, H, dress }) {
  const s = createStage({ w: W, h: H, golden: false, sun: [-.75, .55, .8], fog: 0, bloom: .28, envI: .5, sunI: 2.9, shadow: 1.5, ao: 0 }); s.r.localClippingEnabled = true;
  s.scene.children.filter(c => c.geometry?.type === 'SphereGeometry').forEach(c => c.visible = false);
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d'); g.fillStyle = '#ff8a14'; g.fillRect(0, 0, 512, 1024); g.fillStyle = '#06202e'; g.fillRect(512, 0, 512, 1024); const a = g.createRadialGradient(512, 480, 60, 512, 480, 620); a.addColorStop(0, 'rgba(255,220,120,.9)'); a.addColorStop(1, 'rgba(225,70,0,.35)'); g.fillStyle = a; g.fillRect(0, 0, 512, 1024); const b = g.createRadialGradient(512, 480, 60, 512, 480, 560); b.addColorStop(0, 'rgba(10,120,160,.95)'); b.addColorStop(1, 'rgba(2,14,30,.6)'); g.fillStyle = b; g.fillRect(512, 0, 512, 1024);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; s.scene.background = t;
  const rim = new THREE.DirectionalLight('#ffd28a', 3.5); rim.position.set(-4, 2, -3); s.scene.add(rim);
  const p = await Person.load('worker'); dress(p); p.look(.02, 0, 0); p.spine(0, 0, 0); s.scene.add(p.root); p.root.updateMatrixWorld(true);
  const box = p.head.map(v => v.clone()), hc = p.wp('head'), x0 = hc.x, L = new THREE.Plane(new THREE.Vector3(-1, 0, 0), x0), R = new THREE.Plane(new THREE.Vector3(1, 0, 0), -x0), add = [];
  const dark = new THREE.MeshBasicMaterial({ color: '#03222f', clippingPlanes: [R], polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2, side: THREE.DoubleSide }), wire = new THREE.MeshBasicMaterial({ color: new THREE.Color('#25d8ff').multiplyScalar(1.25), wireframe: true, clippingPlanes: [R] });
  p.root.traverse(o => { if (!o.isMesh) return; const skip = /^eye(br|la)|^hair/.test(o.material.name); o.material = o.material.clone(); o.material.clippingPlanes = [L]; if (!skip) add.push(o); });
  for (const o of add) for (const m of [dark, wire]) { const n = o.isSkinnedMesh ? new THREE.SkinnedMesh(o.geometry, m) : new THREE.Mesh(o.geometry, m); if (o.isSkinnedMesh) n.bind(o.skeleton, o.bindMatrix); n.position.copy(o.position); n.quaternion.copy(o.quaternion); n.scale.copy(o.scale); n.frustumCulled = false; o.parent.add(n); }
  const y = (box[0].y + box[1].y) / 2 + .0; s.cam.fov = 14; s.cam.updateProjectionMatrix(); s.cam.position.set(x0, y + .0, 1.95); s.cam.lookAt(x0, y - .03, 0); return s;
}
export async function banner({ W, H, dress }) {
  const s = await beach({ W, H, dress, cast: [['guard', -1.62, -.9, .25], ['girl', -1.02, .1, .2], ['worker', 1.08, -.3, -.2], ['dadi', 1.52, .2, -.3], ['fisherman', -2.3, -.7, .3], ['businessman', 2.15, -.8, -.3]] });
  const f = new THREE.DirectionalLight('#fff0e0', 3.6); f.position.set(1.5, 3, 9); s.scene.add(f); s.update = null; s.cam.fov = 18.5; s.cam.updateProjectionMatrix(); s.cam.position.set(0, 1.86, 9.2); s.cam.lookAt(0, 1.69, -.3); return s;
}
