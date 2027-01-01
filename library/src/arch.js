// Architecture: six building designs made of room cells with real relief (arches, balconies, cornices, fire escapes, fins, roof gear).
// Every detail belongs to a cell, so it stays attached when that cell tears off.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mat, glow, label } from './mat.js';
import { facade, acM } from './stop.js';
const CW = 3, CH = 3.1, PI = Math.PI, h1 = n => { n = Math.sin(n * 12.9898) * 43758.5453; return n - Math.floor(n); };
const X = p => (p / 256 - .5) * CW, Y = p => (.5 - p / 256) * CH;
// geometry helpers: outward is +z, the wall face sits at z = 1.5, y is measured from the cell centre
const fin = (g, p = [0, 0, 0], r = [0, 0, 0]) => { g = g.index ? g.toNonIndexed() : g; g.rotateX(r[0]); g.rotateY(r[1]); g.rotateZ(r[2]); g.translate(...p); return g; };
const B = (w, h, d, x, y, z, r) => fin(new THREE.BoxGeometry(w, h, d), [x, y, z], r), C = (r1, r2, h, x, y, z, r, n = 10) => fin(new THREE.CylinderGeometry(r1, r2, h, n), [x, y, z], r), T = (R, r, arc, x, y, z, rot) => fin(new THREE.TorusGeometry(R, r, 6, 20, arc), [x, y, z], rot), S = (r, x, y, z, a = 10, b = 8, half) => fin(new THREE.SphereGeometry(r, a, b, 0, 2 * PI, 0, half ? PI / 2 : PI), [x, y, z]);
const M = (...a) => { a = a.flat(); if (a.some(g => g.attributes.color)) a.forEach(g => g.attributes.color || tint(g, '#8a8a84')); return mergeGeometries(a); }, N = (n, f) => Array.from({ length: n }, (_, i) => f(i));
const tint = (g, c) => { c = new THREE.Color(c); const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const frame = (x0, y0, x1, y1, w = .11, d = .1, z = 1.54) => [B(x1 - x0 + 2 * w, w, d, (x0 + x1) / 2, y1 + w / 2, z), B(w, y1 - y0, d, x0 - w / 2, (y0 + y1) / 2, z), B(w, y1 - y0, d, x1 + w / 2, (y0 + y1) / 2, z), B(x1 - x0 + 2 * w + .14, .1, d + .14, (x0 + x1) / 2, y0 - .05, z + .05)];
const railing = (w, d, y, h = .95, step = .16) => [B(w, .05, .05, 0, y + h, 1.5 + d), B(w, .035, .035, 0, y + .1, 1.5 + d), ...[-1, 1].flatMap(s => [B(.05, .05, d, s * w / 2, y + h, 1.5 + d / 2), B(.035, .035, d, s * w / 2, y + .1, 1.5 + d / 2), ...N(Math.floor(d / step / 1.4), i => B(.02, h, .02, s * w / 2, y + h / 2, 1.56 + i * step * 1.4))]), ...N(Math.floor(w / step) + 1, i => B(.02, h, .02, -w / 2 + i * step, y + h / 2, 1.5 + d))];
const clothes = k => M(C(.012, .012, 2.3, 0, .42, 2.62, [0, 0, PI / 2], 5), ...N(5, i => { const c = ['#d8d4cc', '#c23a34', '#2f62a8', '#e3b53a', '#3e8a5a', '#8d4d93', '#e8e6e0', '#db7a3a'][(i * 3 + k * 2) % 8], w = .26 + .16 * h1(i + k * 7), h = .45 + .4 * h1(i * 3 + k); return tint(B(w, h, .015, -.95 + i * .46, .41 - h / 2, 2.62, [0, .12 * (h1(i + k) - .5), .05 * (h1(i * 5 + k) - .5)]), c); }));
const leafy = (w, z, y, n, r) => M(...N(n * 34, i => { const c = i % n, a = h1(i * 1.7) * 2 * PI, e = h1(i * 2.9) * 1.9 - .35, k = r * (.35 + .75 * h1(i * 4.3)) * (.75 + .5 * h1(c * 7)), l = r * (.34 + .3 * h1(i * 6.1)), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, .3 * l, .55 * l, .12 * l, 0, 1.1 * l, 0, 0, 0, 0, 0, 1.1 * l, 0, -.3 * l, .55 * l, .12 * l], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Array(12).fill(0), 2)); g.computeVertexNormals(); return tint(fin(g, [-w / 2 + w * (c + .5) / n + Math.cos(a) * Math.cos(e) * k, y + Math.sin(e) * k, z + Math.sin(a) * Math.cos(e) * k], [1.2 * (h1(i * 8.3) - .2), a, 1.6 * (h1(i * 9.7) - .5)]), ['#27501f', '#386a26', '#1d4019', '#4f7a2c', '#5f8836'][(h1(i * 3.3) * 5) | 0]); }));
let L; const lib = () => L ||= (() => {
  const stone = (c, o = {}) => mat(c, { kind: 'plaster', rough: .88, dirt: .3, ...o }), iron = mat('#23262a', { kind: 'metal', rough: .5, wear: .3, wearColor: '#6a4026', dirt: .3 }), vc = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92, side: THREE.DoubleSide });
  const white = stone('#e9e2d2'), grey = stone('#a49d92'), cream = stone('#d9c59c'), dark = stone('#3b3f45', { rough: .5 }), gold = mat('#c79a3c', { kind: 'metal', rough: .32, wear: .15 }), wood = mat('#8a5228', { kind: 'wood', rough: .6, dirt: .2 }), green = mat('#2f5d50', { kind: 'wood', rough: .7, dirt: .3 }), black = mat('#17181a', { kind: 'rubber' }), alu = mat('#aeb6bb', { kind: 'metal', rough: .3, wear: .05, dirt: .05 }), red = stone('#9a4a34');
  const ax0 = X(64), ax1 = X(192), aw = (ax1 - ax0) / 2, ay = Y(104), P = {};
  const add = (k, m, g) => { if (!g.attributes.uv) throw Error(k); P[k] = [g, m]; };
  // heritage
  add('arch', white, M(T(aw + .09, .1, PI, 0, ay, 1.53), T(aw + .24, .05, PI, 0, ay, 1.52), B(.17, ay - Y(212), .13, ax0 - .09, (ay + Y(212)) / 2, 1.54), B(.17, ay - Y(212), .13, ax1 + .09, (ay + Y(212)) / 2, 1.54), B(.3, .12, .2, ax0 - .09, ay, 1.56), B(.3, .12, .2, ax1 + .09, ay, 1.56), B(.24, .36, .24, 0, ay + aw + .12, 1.56), B(2 * aw + .6, .13, .3, 0, Y(212) - .06, 1.6), ...[-.6, .6].map(x => B(.14, .2, .2, x, Y(212) - .22, 1.57))));
  add('shutter', green, M(...[-1, 1].flatMap(s => [B(.5, 1.28, .05, s * (aw + .46), Y(212) + .68, 1.55), ...N(9, i => B(.4, .035, .05, s * (aw + .46), Y(212) + .16 + i * .13, 1.585, [.5, 0, 0]))])));
  add('pil', white, M(B(.36, CH, .16, -1.5, 0, 1.55), B(.2, CH - .5, .06, -1.5, 0, 1.65), B(.5, .16, .28, -1.5, 1.42, 1.58), B(.44, .1, .22, -1.5, 1.28, 1.56), B(.46, .22, .24, -1.5, -1.42, 1.57)));
  add('band', white, M(B(3.06, .1, .26, 0, 1.5, 1.6), B(3.04, .14, .14, 0, 1.38, 1.55)));
  add('cornice', white, M(B(3.3, .16, .8, 0, 1.52, 1.8), B(3.2, .14, .6, 0, 1.37, 1.72), B(3.1, .2, .3, 0, 1.2, 1.62), ...N(9, i => B(.16, .18, .34, -1.33 + i * .333, 1.24, 1.82))));
  add('balus', white, M(B(3, .1, .28, 0, 2.5, 1.5), B(3, .12, .3, 0, 1.66, 1.5), ...N(10, i => C(.05, .085, .74, -1.35 + i * .3, 2.08, 1.5, [0, 0, 0], 8)), B(.32, 1.05, .34, -1.5, 2.1, 1.5), S(.17, -1.5, 2.78, 1.5)));
  add('hbal', white, M(B(2.3, .14, .95, 0, -1.42, 1.95), ...[-.8, .8].map(x => B(.16, .42, .6, x, -1.66, 1.78, [.45, 0, 0])), B(2.3, .09, .12, 0, -.55, 2.36), ...N(10, i => C(.04, .07, .8, -1.05 + i * .233, -.95, 2.36, [0, 0, 0], 7)), ...[-1, 1].flatMap(s => [B(.16, .95, .16, s * 1.1, -.92, 2.36), B(.1, .09, .85, s * 1.1, -.55, 1.94)])));
  add('dome', mat('#5f9a86', { kind: 'paint', rough: .5, wear: .2, wearColor: '#7a4c2c', dirt: .3 }), M(S(1.5, 0, 3.15, 0, 20, 10, true), C(.1, .22, .5, 0, 4.8, 0), C(.02, .05, 1.1, 0, 5.5, 0), ...N(8, i => T(1.5, .05, PI, 0, 3.15, 0, [0, i * PI / 8, 0]))));
  add('drum', white, M(C(1.55, 1.55, .22, 0, 3.08, 0, [0, 0, 0], 20), C(1.7, 1.6, .25, 0, 1.7, 0, [0, 0, 0], 20), ...N(8, i => C(.13, .15, 1.3, Math.cos(i * PI / 4) * 1.35, 2.4, Math.sin(i * PI / 4) * 1.35)), C(1.0, 1.0, 1.3, 0, 2.4, 0, [0, 0, 0], 16)));
  // flats
  add('bal', white, M(B(2.7, .14, 1.2, 0, -1.48, 2.1), B(2.7, .5, .08, 0, -1.2, 2.67), ...[-1, 1].map(s => B(.08, .5, 1.15, s * 1.31, -1.2, 2.1)), ...[-1, 1].map(s => B(.1, .1, .1, s * 1.3, -.93, 2.67))));
  add('balrail', iron, M(...railing(2.62, 1.17, -.98, .5, .17)));
  add('balpaint', null, B(2.72, .2, .1, 0, -1.2, 2.68));
  for (let k = 0; k < 3; k++) { const g = clothes(k); add('cloth' + k, vc, g); }
  add('pots', vc, M(leafy(1.5, 2.45, -.7, 4, .28), ...N(4, i => tint(C(.15, .11, .26, -.56 + i * .375, -1.08 + .1, 2.45), '#a8532f'))));
  add('chajja', grey, M(B(2.2, .07, .62, 0, 1.06, 1.8, [.1, 0, 0]), B(2.2, .12, .05, 0, 1.0, 2.1)));
  add('pipe', stone('#8d8f8c', { rough: .6 }), M(C(.07, .07, CH, 1.34, 0, 1.62, [0, 0, 0], 8), C(.1, .1, .12, 1.34, 1.2, 1.62, [0, 0, 0], 8), B(.3, .05, .1, 1.34, .2, 1.56), C(.045, .045, CH, 1.14, 0, 1.58, [0, 0, 0], 6)));
  add('tank', black, M(C(.75, .78, 1.25, 0, 2.75, 0, [0, 0, 0], 20), ...N(5, i => T(.79, .035, 2 * PI, 0, 2.3 + i * .22, 0, [PI / 2, 0, 0])), C(.25, .74, .28, 0, 3.5, 0, [0, 0, 0], 20), C(.24, .24, .12, 0, 3.68, 0)));
  add('tankbase', grey, M(B(1.9, .14, 1.9, 0, 2.06, 0), ...[[-.8, -.8], [.8, -.8], [-.8, .8], [.8, .8]].map(([x, z]) => B(.16, .5, .16, x, 1.8, z))));
  add('stair', cream, M(B(2.7, 2.4, 2.7, 0, 2.75, 0), B(3.1, .16, 3.1, 0, 4.02, 0))); add('stairdoor', green, M(B(.9, 1.9, .06, 0, 2.5, 1.37)));
  add('dish', alu, M(fin(new THREE.SphereGeometry(.55, 16, 8, 0, 2 * PI, 0, .9), [0, 2.5, 0], [.95, 0, 0]), C(.035, .035, .9, 0, 2.0, 0), C(.02, .02, .55, 0, 2.55, .28, [1.1, 0, 0])));
  add('mast', iron, M(C(.03, .04, 3, 0, 3.05, 0), ...N(6, i => C(.014, .014, 1.1 - i * .13, 0, 3.4 + i * .2, 0, [0, 0, PI / 2], 5))));
  add('parapet', null, M(B(3.1, .85, .16, 0, 1.97, 1.45), B(3.14, .09, .28, 0, 2.42, 1.45)));
  // glass tower
  add('fin', alu, M(...[-1.5, -.5, .5].map(x => B(.07, CH, .24, x, 0, 1.6)), B(3, .07, .12, 0, Y(214), 1.55), B(3, .05, .08, 0, Y(8), 1.54)));
  add('spand', dark, M(B(3, .52, .07, 0, -1.3, 1.53)));
  add('crown', alu, M(...N(7, i => B(.1, 2.6, .5, -1.5 + i * .5, 2.7, 1.45)), B(3.1, .12, .6, 0, 3.95, 1.45), B(3.1, .1, .5, 0, 2.6, 1.45)));
  add('spire', alu, M(C(.9, 1.3, .8, 0, 1.95, 0, [0, 0, 0], 8), C(.3, .7, 2.2, 0, 3.4, 0, [0, 0, 0], 8), C(.05, .22, 8, 0, 8.4, 0), ...N(4, i => T(.34 - i * .05, .04, 2 * PI, 0, 5 + i * 1.4, 0, [PI / 2, 0, 0])))); add('beacon', glow('#ff2a18', 9), S(.16, 0, 12.5, 0));
  add('chiller', alu, M(B(2.1, 1, 1.4, 0, 2.2, 0), ...[-.5, .5].map(x => C(.42, .42, .16, x, 2.78, 0, [0, 0, 0], 18)))); add('fans', black, M(...[-.5, .5].map(x => C(.35, .35, .02, x, 2.87, 0, [0, 0, 0], 18)), ...N(7, i => B(1.9, .04, .03, 0, 1.85 + i * .11, .71))));
  // art deco
  add('dpil', null, M(B(.62, CH + .01, .34, -1.5, 0, 1.62), B(.34, CH + .01, .14, -1.5, 0, 1.84), B(.12, CH + .01, .1, -1.5, 0, 1.94)));
  add('dspan', gold, M(...[-1, 1].flatMap(s => N(3, i => B(.5 - i * .06, .07, .07, s * .2, -1.38 + i * .17, 1.56, [0, 0, -s * .6]))), ...[-1, 1].flatMap(s => N(3, i => B(.34, .06, .06, s * .82, -1.38 + i * .17, 1.55)))));
  add('dcap', null, M(B(.8, 1.5, .5, -1.5, 2.2, 1.62), B(.5, 2.3, .36, -1.5, 2.6, 1.62), B(.24, 3.0, .22, -1.5, 2.95, 1.62))); add('dmid', null, M(B(2.4, .9, .24, 0, 1.95, 1.5), B(1.5, 1.35, .26, 0, 2.15, 1.5), B(.7, 1.8, .28, 0, 2.4, 1.5)));
  add('dgold', gold, M(B(2.44, .09, .3, 0, 2.42, 1.5), B(1.54, .09, .32, 0, 2.86, 1.5), B(.74, .09, .34, 0, 3.33, 1.5), ...N(7, i => B(.05, .8, .05, Math.sin((i - 3) * .36) * .5, 1.9 + Math.cos((i - 3) * .36) * .5, 1.68, [0, 0, -(i - 3) * .36]))));
  // brick walk-up
  const r = [X(56), Y(200), X(200), Y(50)];
  add('lintel', cream, M(B(r[2] - r[0] + .5, .3, .16, 0, r[3] + .15, 1.56), B(.26, .4, .22, 0, r[3] + .18, 1.57), B(r[2] - r[0] + .5, .15, .28, 0, r[1] - .07, 1.6)));
  add('quoin', cream, M(...N(5, i => B(i % 2 ? .5 : .76, .5, .1, -1.5 + (i % 2 ? .25 : .38), -1.22 + i * .62, 1.53))));
  add('bcorn', mat('#4a5a50', { kind: 'paint', rough: .6, wear: .3, dirt: .4 }), M(B(3.1, .18, .95, 0, 1.85, 1.85), B(3.1, .3, .7, 0, 1.62, 1.72), B(3.05, .5, .2, 0, 1.25, 1.58), ...N(4, i => B(.18, .55, .55, -1.2 + i * .8, 1.3, 1.8, [.25, 0, 0]))));
  add('escape', iron, M(B(2.9, .05, 1.15, 0, -1.3, 2.1), ...railing(2.9, 1.15, -1.28, .95, .2), ...[0, .5].flatMap(d => [B(.05, .12, 3.72, 0, 0, 0, [0, 0, 0])].map(g => { g.rotateX(-.98); g.rotateY(PI / 2); g.translate(0, .22, 1.85 + d); return g; })), ...N(11, i => B(.2, .03, .5, -.98 + i * .196, -1.2 + i * .29, 2.1))));
  add('wtower', wood, M(C(1.25, 1.25, 2.4, 0, 4.4, 0, [0, 0, 0], 20), ...N(24, i => B(.05, 2.4, .05, Math.cos(i * PI / 12) * 1.27, 4.4, Math.sin(i * PI / 12) * 1.27)), C(.05, 1.42, .95, 0, 6.05, 0, [0, 0, 0], 20))); add('wtleg', iron, M(...[[-.8, -.8], [.8, -.8], [-.8, .8], [.8, .8]].map(([x, z]) => C(.07, .07, 1.7, x, 2.4, z)), B(2.2, .1, 2.2, 0, 3.18, 0), ...[3.5, 4.4, 5.3].map(y => T(1.29, .03, 2 * PI, 0, y, 0, [PI / 2, 0, 0])), ...[-1, 1].flatMap(s => [B(2.2, .05, .05, 0, 2.4, s * .8, [0, 0, .7]), B(2.2, .05, .05, 0, 2.4, s * .8, [0, 0, -.7])])));
  // modern
  add('mslab', white, M(B(3.02, .34, 1.5, 0, -1.48, 2.2))); add('mglass', new THREE.MeshPhysicalMaterial({ color: '#a9c6cc', roughness: .05, metalness: .2, transparent: true, opacity: .32, envMapIntensity: 1.1, depthWrite: false }), M(B(2.96, .9, .03, 0, -.86, 2.9))); add('mrail', alu, M(B(3, .05, .07, 0, -.39, 2.9)));
  add('slats', wood, M(...N(9, i => B(.07, CH - .36, .16, -1.42 + i * .13, .15, 1.66)))); add('mplant', vc, M(leafy(2.7, 2.72, -.95, 8, .36), tint(B(2.8, .3, .42, 0, -1.16, 2.7), '#6b6f70')));
  add('solar', mat('#16233f', { kind: 'paint', rough: .15, wear: 0, dirt: .1, clearcoat: 1 }), M(...[-.9, .1].map(z => B(2.6, .06, 1.1, 0, 2.1, z + .2, [.45, 0, 0]))));
  // street level
  add('shopframe', dark, M(...frame(X(10), Y(236), X(246), Y(70), .1, .14, 1.55), B(.06, Y(70) - Y(236), .1, X(128), (Y(70) + Y(236)) / 2, 1.55))); add('led', stone('#8f897f'), B(2.7, .09, .3, 0, -.78, 1.58)); add('ac', null, B(.9, .56, .4, .7, -1.16, 1.72)); add('plinth', grey, B(3.04, .34, .2, 0, -1.38, 1.56));
  // second layer of detail
  const bar = (x0, x1, y0, y1, z, n, m) => [...N(n, i => B(.022, y1 - y0, .022, x0 + (x1 - x0) * i / (n - 1), (y0 + y1) / 2, z)), ...N(m, i => B(x1 - x0, .026, .026, (x0 + x1) / 2, y0 + (y1 - y0) * i / (m - 1), z))];
  add('grill', iron, M(...bar(X(30), X(226), Y(186), Y(46), 1.66, 11, 4), ...[X(30), X(226)].flatMap(x => [Y(186), Y(46)].map(y => B(.03, .03, .2, x, y, 1.58)))));
  add('frame0', white, M(...frame(X(30), Y(186), X(226), Y(46), .09, .09))); add('mull0', white, M(B(.07, Y(46) - Y(186), .07, 0, (Y(46) + Y(186)) / 2, 1.52), B(X(226) - X(30), .05, .06, 0, Y(88), 1.52)));
  add('sash', cream, M(B(X(200) - X(56), .07, .08, 0, Y(125), 1.53), B(.045, Y(50) - Y(200), .06, 0, Y(125), 1.52), B(.07, Y(50) - Y(200), .08, X(58), Y(125), 1.53), B(.07, Y(50) - Y(200), .08, X(198), Y(125), 1.53)));
  add('relief', white, M(T(.15, .035, 2 * PI, 0, 1.22, 1.55), S(.07, 0, 1.22, 1.55, 8, 6), ...[-1, 1].flatMap(q => [T(.16, .03, PI * 1.5, q * .36, 1.2, 1.54, [0, q > 0 ? 0 : PI, 0]), B(.5, .035, .05, q * .75, 1.2, 1.53), S(.045, q * 1.02, 1.2, 1.54, 6, 5)]), ...[-1, 1].map(q => S(.09, q * 1.02, .55, 1.53, 8, 6)), B(.14, .34, .22, 0, ay + aw + .14, 1.62)));
  add('lantern', iron, M(B(.05, .05, .42, 1.02, .18, 1.7), B(.22, .03, .22, 1.02, .1, 1.92), B(.22, .03, .22, 1.02, -.26, 1.92), C(.01, .15, .12, 1.02, .17, 1.92, [0, PI / 4, 0], 4), ...[[-.1, -.1], [.1, -.1], [-.1, .1], [.1, .1]].map(([a, b]) => B(.018, .36, .018, 1.02 + a, -.08, 1.92 + b)))); add('lampglow', glow('#ffc477', 3.2), B(.13, .26, .13, 1.02, -.09, 1.92));
  add('hoardleg', iron, M(...[-2.6, -.9, .9, 2.6].flatMap(x => [B(.09, 4, .09, x, 3.55, .78), B(.07, 3.2, .07, x, 3, .1, [.5, 0, 0])]), B(6.3, .08, .08, 0, 2.96, .8), B(6.3, .08, .08, 0, 5.64, .8), ...[-2, 0, 2].map(x => B(.06, .06, .7, x, 5.75, 1.2)))); 
  add('meter', stone('#8b9196', { rough: .5 }), M(B(.34, .44, .16, 1.1, -.55, 1.58), B(.2, .28, .14, .78, -.62, 1.57), C(.022, .022, 1.5, 1.1, .4, 1.55, [0, 0, 0], 5), C(.022, .022, 1.2, .78, -1.3 + .2, 1.54, [0, 0, 0], 5)));
  add('wires', black, M(...N(4, i => { const c = new THREE.CatmullRomCurve3(N(6, j => new THREE.Vector3(-1.5 + j * .6, 1.34 - i * .05 - Math.sin(j / 5 * PI) * (.1 + i * .07), 1.6 + i * .025))); return fin(new THREE.TubeGeometry(c, 10, .012, 4)); }), B(.16, .24, .12, -1.46, 1.3, 1.58)));
  add('wbox', vc, M(tint(B(1.5, .24, .3, 0, Y(200) - .05, 1.78), '#6d3b22'), leafy(1.45, 1.8, Y(200) + .16, 4, .19), ...N(22, i => tint(S(.035, -.68 + 1.36 * h1(i * 3.1), Y(200) + .2 + .16 * h1(i * 5.3), 1.72 + .22 * h1(i * 7.7), 5, 4), ['#d8365e', '#f0c23c', '#e8e4dc', '#c5351f'][i % 4]))));
  add('chair', vc, M(...[-.62, .58].flatMap(x => [tint(B(.44, .05, .42, x, -1.02, 2.1), '#b5532e'), tint(B(.44, .5, .05, x, -.78, 1.9), '#b5532e'), ...[[-.19, -.18], [.19, -.18], [-.19, .18], [.19, .18]].map(([a, b]) => tint(B(.035, .4, .035, x + a, -1.22, 2.1 + b), '#3a2a20'))]), tint(C(.24, .24, .04, 0, -.9, 2.2, [0, 0, 0], 14), '#d8d2c4'), tint(C(.03, .03, .5, 0, -1.16, 2.2), '#3a2a20')));
  add('strip', glow('#ffd9a0', 2.6), B(2.9, .03, .05, 0, -1.67, 2.86)); add('railpost', alu, M(...N(4, i => B(.04, 1, .05, -1.45 + i * .967, -.9, 2.92))));
  add('louvre', alu, M(...N(6, i => B(2.9, .03, .2, 0, 1.0 - i * .11, 1.66, [.5, 0, 0]))));
  add('dflute', null, M(...N(3, i => B(.05, CH, .09, -1.5 + (i - 1) * .17, 0, 1.97)), B(.5, .1, .3, -1.5, -1.5, 1.83)));
  add('dpanel', gold, M(...frame(X(46), Y(202), X(210), Y(30), .035, .05, 1.53).slice(0, 3), ...N(5, i => B(.05, .3 - Math.abs(i - 2) * .07, .05, (i - 2) * .11, 1.34, 1.55))));
  // street level: door, shutter, stall, steps
  add('door', wood, M(B(1.1, 2.2, .1, 0, -.42, 1.56), ...[-.27, .27].flatMap(x => [B(.38, .8, .05, x, -.9, 1.62), B(.38, .8, .05, x, .1, 1.62)]), B(.05, 2.2, .05, 0, -.42, 1.63))); add('doorcase', white, M(B(.2, 2.6, .24, -.68, -.25, 1.6), B(.2, 2.6, .24, .68, -.25, 1.6), B(1.8, .2, .46, 0, 1.0, 1.7), B(1.5, .12, .36, 0, 1.16, 1.66), B(2.0, .14, .9, 0, -1.5, 1.95), B(1.7, .13, .6, 0, -1.37, 1.8))); add('knob', gold, M(S(.05, .07, -.45, 1.69, 8, 6), S(.05, -.07, -.45, 1.69, 8, 6), B(.3, .2, .03, .68, .2, 1.73)));
  add('roller', alu, M(...N(19, i => B(2.72, .075, .05, 0, -1.28 + i * .108, 1.56 + (i % 2) * .018)), B(2.8, .3, .28, 0, .82, 1.64), B(2.78, 2.2, .03, 0, -.3, 1.535), B(.06, 2.1, .1, -1.38, -.3, 1.58), B(.06, 2.1, .1, 1.38, -.3, 1.58), B(.3, .05, .05, 0, -1.2, 1.64)));
  add('stall', vc, M(...[-.75, .0, .75].flatMap((x, c) => [tint(B(.66, .34, .5, x, -1.2, 1.95), '#8a5a30'), ...N(14, i => tint(S(.085, x - .24 + (i % 5) * .12, -1.0 + (i > 9 ? .1 : 0), 1.8 + ((i / 5) | 0) * .13, 7, 5), [['#d9481f', '#e4641f'], ['#6f9c2e', '#8fb53c'], ['#e2b428', '#f0cd45']][c][i % 2]))])));
  add('roofslab', stone('#9b948a', { rep: .5 }), B(3.02, .1, 3.02, 0, 1.58, 0)); return P;
})();
// wall: [colour, texture kind], trim colours, and which details each cell gets
export const STYLES = {
  heritage: { walls: [['#dcb878', 3], ['#c98a72', 3], ['#b9c3a8', 3]], shape: () => 1 },
  flats: { walls: [['#e2c9a0', 0], ['#a8c4cf', 0], ['#e0a48c', 0]], shape: () => 1, paint: ['#b4532e', '#2f6d8c', '#8c3f4b'] },
  tower: { walls: [['#7d8b93', 4], ['#5f7480', 4]], shape: (x, y, z, nx, ny, nz) => y / ny < .78 || (x > 0 && z > 0 && z < nz - 1) || ny < 7 },
  deco: { walls: [['#e3d3b4', 5], ['#d9b9a0', 5]], shape: (x, y, z, nx, ny, nz) => { const k = ny < 6 ? 0 : y / ny > .86 && nz > 4 ? 2 : y / ny > .66 ? 1 : 0; return z >= k && z < nz - k && (k < 1 || nx < 3 || (x >= 1 && x < nx - (nx > 3 ? 1 : 0)) || nx === 3); } },
  brick: { walls: [['#a4492f', 1], ['#8a4a38', 1], ['#b9764a', 1]], shape: () => 1 },
  modern: { walls: [['#eceae4', 2], ['#56595c', 2]], shape: () => 1 },
};
export const ORDER = ['heritage', 'flats', 'brick', 'tower', 'deco', 'modern'];
const ADS = [['COLD DRINK', '#c4161c', '#fff'], ['GOLD LOAN', '#123a8c', '#ffd21f'], ['HOTEL', '#7a1f6b', '#ffe9b0'], ['COACHING', '#0d7a3e', '#fff'], ['DENTIST', '#f2efe6', '#0b5c9e'], ['GYM', '#151515', '#ffb300'], ['CYBER CAFE', '#0f6f78', '#fff'], ['BIRYANI', '#e07b12', '#3a1206']];
const adM = [], ad = (i, tall) => adM[i * 2 + +tall] ||= (() => { const [t, bg, fg] = ADS[i], m = label((g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = fg; g.lineWidth = 10; g.strokeRect(12, 12, w - 24, h - 24); g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; if (tall) { const a = [...t.replace(' ', '')], q = (h - 50) / a.length; g.font = `900 ${Math.min(q * .95, w * .8)}px "Liberation Sans",Arial,sans-serif`; a.forEach((c, j) => g.fillText(c, w / 2, 28 + q * (j + .5))); } else { g.font = '900 150px "Liberation Sans",Arial,sans-serif'; g.fillText(t, w / 2, h * .42, w - 80); g.font = '700 54px "Liberation Sans",Arial,sans-serif'; g.fillText('24 x 7  OPEN', w / 2, h * .78); } g.fillStyle = 'rgba(60,40,20,.14)'; for (let k = 0; k < 26; k++) g.fillRect(h1(k + i) * w, h1(k * 3) * h * .5, 3 + h1(k * 7) * 8, h * .5 * h1(k * 9)); }, tall ? 192 : 768, tall ? 768 : 320); m.transparent = false; m.emissive = new THREE.Color('#fff'); m.emissiveMap = m.map; m.emissiveIntensity = .28; return m; })();
const geoB = {}, bx = (k, ...a) => geoB[k] ||= B(...a);
const wallM = {}, wm = (c, k) => wallM[c + k] ||= Object.assign(facade(c, k), { name: 'wall' }), shopM = () => wallM.shop ||= (() => { const m = facade('#8d8579', 6); m.userData.lit = .85; return m; })();
const FACE = [[0, 0, 1, 0], [1, 0, 0, PI / 2], [0, 0, -1, PI], [-1, 0, 0, -PI / 2]];
const plain = {}, paintM = c => plain[c] ||= mat(c, { kind: 'plaster', rough: .85, dirt: .3 });
/** collects buildings; build() makes one instanced mesh per part */
export class City {
  constructor() { this.cells = []; this.parts = new Map(); this.g = new THREE.Group(); }
  part(key, geo, m, cell, local) { if (!this.parts.has(key)) this.parts.set(key, { geo, m, I: [] }); this.parts.get(key).I.push([cell, local]); }
  /** pos: ground centre. faces: detailed sides (0 +z, 1 +x, 2 -z, 3 -x). warp(x, y, z) -> Matrix4 in building space, or null */
  add(style, nx, ny, nz, { pos = [0, 0, 0], seed = 1, faces = [0, 1, 2, 3], warp, shops = true, hollow = true } = {}) {
    const P = lib(), st = STYLES[style], wv = Math.floor(h1(seed * 3.7) * st.walls.length), W = st.walls[wv], wall = wm(...W), at = (x, y, z) => x >= 0 && x < nx && z >= 0 && z < nz && y >= 0 && y < ny && !!st.shape(x, y, z, nx, ny, nz), conc = paintM('#8f897f'), box = P.box ||= new THREE.BoxGeometry(CW, CH, CW), base = new THREE.Matrix4().makeTranslation(...pos), I4 = new THREE.Matrix4(), rot = FACE.map(f => new THREE.Matrix4().makeRotationY(f[3])), wallC = paintM(W[0]), first = this.cells.length;
    for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) for (let z = 0; z < nz; z++) {
      if (!at(x, y, z)) continue; const op = FACE.map(f => !at(x + f[0], y, z + f[2])), top = !at(x, y + 1, z); if (hollow && !top && !op.some(Boolean) && !warp) continue;
      const u = h1(seed * 9.1 + x * 3.1 + y * 17.3 + z * 5.7), id = this.cells.length, p0 = new THREE.Vector3((x - (nx - 1) / 2) * CW, (y + .5) * CH, (z - (nz - 1) / 2) * CW), m = warp?.(x, y, z, p0) || new THREE.Matrix4().makeTranslation(p0.x, p0.y, p0.z); m.premultiply(base); this.cells.push({ m, p0: p0.clone().add(new THREE.Vector3(...pos)), x, y, z, nx, ny, nz });
      const shop = y === 0 && shops; if (shop) this.part('W:shop', box, [shopM(), shopM(), conc, conc, shopM(), shopM()], id, I4); else this.part('W:' + W, box, [wall, wall, conc, conc, wall, wall], id, I4);
      const q = (k, l = I4, mm) => this.part(mm ? k + ':' + mm.uuid : k, P[k][0], mm || P[k][1], id, l);
      if (top) q('roofslab');
      op.forEach((o, f) => { if (!o || !faces.includes(f)) return; const l = rot[f], along = f % 2 ? z : x, n = f % 2 ? nz : nx, last = f === 0 || f === 3 ? along === n - 1 : along === 0, a = f === 0 || f === 3 ? along : n - 1 - along, uf = h1(u * 91 + f * 7.7), mir = new THREE.Matrix4().makeRotationY(FACE[f][3]).multiply(new THREE.Matrix4().makeTranslation(3, 0, 0));
        if (shop) { const e = a === (n >> 1) && f % 2 === 0, d = e ? 2 : uf < .2 ? 1 : 0; q('plinth', l); if (d === 2) { q('door', l); q('doorcase', l); q('knob', l); } else if (d === 1) q('roller', l); else { q('shopframe', l); if (uf > .72) q('stall', l); } if (uf > .45 && uf < .6) q('meter', l); q('wires', l); if (style === 'heritage') { q('pil', l); if (last) q('pil', mir); q('band', l); } if (style === 'deco') { q('dpil', l, wallC); if (last) q('dpil', mir, wallC); } return; }
        if (y > 1 && y < 5 && uf > .88 && style !== 'tower' && style !== 'deco') { const t = Math.floor(u * 8); this.part('blade' + t, bx('blade', .16, 2.5, .8, 1.3, .1, 2.0), ad(t, true), id, l); }
        if (style === 'heritage') { q('arch', l); if (y < ny - 1) q('relief', l); if (uf > .8) { q('lantern', l); q('lampglow', l); } if (uf < .62) q('shutter', l); q('pil', l); if (last) q('pil', mir); if (top) { q('cornice', l); q('balus', l); } else q('band', l); if (y > 1 && (a + y) % 2 === 0) q('hbal', l); }
        if (style === 'flats') { const b = a % 3 !== 1 && y > 1; if (b) { q('bal', l); q('balrail', l); q('balpaint', l, paintM(st.paint[wv])); if (uf < .42) q('cloth' + (uf * 7.1 | 0) % 3, l); else if (uf < .68) q('pots', l); if (uf > .5) q('chair', l); } else { q('chajja', l); q('led', l); q('grill', l); if (uf > .7) q('meter', l); if (y < 3) q('wires', l); if (uf < .5 && y > 0) q('ac', l, acM()); } q('frame0', l); q('mull0', l); if (a === 1) q('pipe', l); if (top) q('parapet', l, wallC); }
        if (style === 'brick') { q('lintel', l); q('sash', l); if (uf > .74 && uf < .93) q('wbox', l); if (y === 1) q('wires', l); if (a === 0) q('quoin', l); if (top) { q('bcorn', l); q('parapet', l, wallC); } if (y > 1 && a === (n > 3 ? 2 : 1) && f % 2) q('escape', l); else if (uf < .2) q('ac', l, acM()); }
        if (style === 'tower') { q('fin', l); q('spand', l); if (y % 4 === 3) q('louvre', l); if (top) q(y > ny - 2 ? 'crown' : 'parapet', l, y > ny - 2 ? undefined : paintM('#3b3f45')); }
        if (style === 'deco') { q('dpil', l, wallC); if (last) q('dpil', mir, wallC); q('dspan', l); q('dpanel', l); q('dflute', l, wallC); if (top) { q('dcap', l, wallC); q('dmid', l, wallC); if (last) q('dcap', mir, wallC); q('dgold', l); } }
        if (style === 'modern') { const b = (y + (a >> 1)) % 2 === 0 && y > 1; if (b) { q('mslab', l); q('strip', l); q('railpost', l); if (uf > .55) q('chair', l); q('mglass', l); q('mrail', l); if (uf < .6) q('mplant', l); } if ((a + y * 2) % 3 === 0) q('slats', l); if (top) { q('parapet', l, paintM('#eceae4')); if (!b && uf < .8) q('mplant', new THREE.Matrix4().makeTranslation(0, 3.3, 0).multiply(l).multiply(new THREE.Matrix4().makeTranslation(0, 0, -1.3))); } } });
      if (top && ['flats', 'brick', 'modern'].includes(style) && x === (nx >> 1) && z === nz - 1 && faces.includes(0) && h1(seed * 5.3) < .75) { const t = Math.floor(h1(seed * 7.9) * 8); this.part('hoard' + t, bx('hoard', 6.2, 2.6, .12, 0, 4.3, .9), ad(t, false), id, I4); q('hoardleg'); }
      if (top) { const mid = Math.floor(nx / 2) === x && Math.floor(nz / 2) === z, r = u; if (style === 'tower') { if (mid) { q('spire'); q('beacon'); } else if (r < .3 && !op.some(Boolean)) { q('chiller'); q('fans'); } } else if (style === 'heritage') { if ((x === 0 || x === nx - 1) && z === nz - 1) { q('drum'); q('dome'); } else if (r < .12) q('mast'); } else if (style === 'brick') { if (mid) { q('wtower'); q('wtleg'); } else if (r < .2) q('dish'); else if (r < .3) { q('chiller'); q('fans'); } } else if (style === 'flats') { if (mid) { q('stair'); q('stairdoor'); } else if (r < .3) { q('tank'); q('tankbase'); } else if (r < .5) q('dish'); else if (r < .62) q('mast'); } else if (style === 'modern') { if (r < .5 && !op.some(Boolean)) q('solar'); else if (r < .6) { q('chiller'); q('fans'); } } else if (style === 'deco' && mid && ny > 5) { q('spire'); q('beacon'); } }
    } return [first, this.cells.length]; }
  build(cast = true) { for (const p of this.parts.values()) { const m = p.im = new THREE.InstancedMesh(p.geo, p.m, p.I.length); m.castShadow = cast && !p.m.transparent; m.receiveShadow = true; m.frustumCulled = false; this.g.add(m); } this.sync(); return this.g; }
  /** push cell matrices to every part */
  sync() { const t = new THREE.Matrix4(); for (const p of this.parts.values()) { p.I.forEach(([c, l], i) => p.im.setMatrixAt(i, t.multiplyMatrices(this.cells[c].m, l))); p.im.instanceMatrix.needsUpdate = true; } }
}
