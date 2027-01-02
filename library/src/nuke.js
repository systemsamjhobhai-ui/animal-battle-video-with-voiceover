// A nuclear explosion over an invented city: flash, fireball and mushroom cloud, shockwave, fallout. Illustrative scale, no real place.
import * as THREE from 'three';
import { createStage } from './stage.js';
import { mat, rnd, reseed } from './mat.js';
import { street, car, bus, debris, put, view, cloud } from './stop.js';
import { dressStreet, tearing, shake, sunAt, rubble } from './film.js';
import { puffs, blasts, sparks, glass, lens } from './fx.js';
import { City, ORDER } from './arch.js';
import { upgrade } from './hd.js';
import { actor, run } from './act.js';
import { pose, P, face, mk, flee } from './life.js';
const V = (...a) => new THREE.Vector3(...a), R = (a, b) => a + rnd() * (b - a), { sin, cos, exp, min, max, sqrt, PI } = Math, ss = THREE.MathUtils.smoothstep;
/** ray-marched mushroom cloud standing on y = 0. size = metres per unit (the cloud is about 2.5 units high). set({ t, grow 0..1, heat 0..1 }) */
export function mushroom(s, { pos = [0, 0, -420], size = 110, steps = 84, sun = [-.5, .45, .6], amb = [.2, .21, .28], lit = [1.25, .86, .6], alb = [.6, .5, .44] } = {}) {
  const u = { t: { value: 0 }, gr: { value: 1 }, ht: { value: 1 }, o: { value: V(...pos) }, k: { value: size }, sd: { value: V(...sun).normalize() }, am: { value: V(...amb) }, li: { value: V(...lit) }, al: { value: V(...alb) } };
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, uniforms: u, vertexShader: 'varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}', fragmentShader: `#define N ${steps}
varying vec3 w;uniform float t,gr,ht,k;uniform vec3 o,sd,am,li,al;
float h(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p,int c){float a=.5,s=0.;for(int i=0;i<c;i++){s+=a*abs(2.*n(p)-1.);p=p*2.07+3.1;a*=.5;}return s;}
// signed shape: x = distance (negative inside), y = heat
vec2 sh(vec3 p){float r=length(p.xz),H=.35+1.35*gr,c=.35+.65*gr;vec2 q=vec2(r-.47*c,(p.y-H)*1.12);float cap=length(q)-.40*c;cap=min(cap,length(vec3(p.x,(p.y-H-.1*c)*1.25,p.z))-.62*c);
 float col=r-(.13+.16*smoothstep(.55,0.,p.y)+.13*smoothstep(H-.5,H,p.y));col=max(col,p.y-H);float ring=length(vec2(r-.34*c,(p.y-H+.50*c)*2.2))-.085*c;
 float sk=length(vec2(max(r-.85*gr,0.),(p.y-.03)*1.3))-.15;float d=min(min(cap,col),min(sk,ring));
 float e=smoothstep(.05*c,-.22*c,q.y)*smoothstep(.75*c,.1*c,r)*1.05+.55*smoothstep(.3,.05,r)*smoothstep(.1,.9,p.y/H);return vec2(d,e);}
float den(vec3 p,int c,out float e){vec2 s=sh(p);e=s.y;if(s.x>.2)return 0.;float r=length(p.xz),H=.35+1.35*gr;vec3 q=p*3.9;float roll=t*.16;q.y-=roll*(r<.35?1.6:-.7);q.xz*=1.-.05*sin(t*.2);float f=fb(q+vec3(0.,0.,1.7),c);float d=s.x+(.30-f)*.52;e*=.35+2.1*(.5-f);return smoothstep(.012,-.06,d);}
void main(){vec3 rd=normalize(w-cameraPosition),ro=(cameraPosition-o)/k;vec3 a=(vec3(-1.35,-.02,-1.35)-ro)/rd,b=(vec3(1.35,2.75,1.35)-ro)/rd,lo=min(a,b),hi=max(a,b);float t0=max(max(lo.x,lo.y),max(lo.z,0.)),t1=min(hi.x,min(hi.y,hi.z));if(t1<=t0)discard;
 float dt=(t1-t0)/float(N),x=t0+dt*fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))),T=1.,g=0.;vec3 C=vec3(0.);
 for(int i=0;i<N;i++){vec3 p=ro+rd*x;float e;float d=den(p,5,e);if(d>.01){float z=0.,y;for(int j=1;j<5;j++)z+=den(p+sd*float(j)*float(j)*.03,4,y);float l=exp(-z*1.35),up=.55+.45*clamp(p.y/2.,0.,1.);
   vec3 c=al*(li*(l*.95+.05)+am*up);float q=clamp(e*ht*1.25+max(ht-1.,0.)*.75,0.,1.6);vec3 f=mix(vec3(.9,.10,.015),vec3(3.4,1.15,.2),smoothstep(.25,.75,q));f=mix(f,vec3(6.,3.9,1.7),smoothstep(.75,1.25,q));c=mix(c,f,smoothstep(.08,.55,q));float aa=1.-exp(-d*dt*34.);C+=T*aa*c;T*=1.-aa;if(T<.02)break;}x+=dt;}
 if(T>.995)discard;gl_FragColor=vec4(C,1.-T);}` });
  const b = new THREE.Mesh(new THREE.BoxGeometry(2.7 * size, 2.77 * size, 2.7 * size), m); b.position.set(pos[0], pos[1] + 1.365 * size, pos[2]); b.userData.fx = 1; b.frustumCulled = false; s.scene.add(b);
  const g = new THREE.PointLight('#ff8a3a', 0, 0, 0); g.position.set(pos[0], pos[1] + size * 1.2, pos[2]); s.scene.add(g); b.set = ({ t = 0, grow = 1, heat = 1, glow = 1 }) => { u.t.value = t; u.gr.value = grow; u.ht.value = heat; g.intensity = 2.6 * heat * glow; }; return b;
}
/** city of blocks with streets; skip(x, z) leaves a gap */
export function blocks(s, x0, x1, z0, z1, skip = () => 0, hi = 7) { const C = new City(); let i = 0; for (let z = z1; z >= z0; z -= 23) for (let x = x0; x <= x1; x += 22) { const q = rnd(), jx = R(-1, 1); if (skip(x, z)) continue; const st = ORDER[(i++ * 5 + (q * 3 | 0)) % 6], tall = st === 'tower' || st === 'deco'; C.add(st, 4, (tall ? 8 : 3) + (q * hi | 0), 4, { pos: [x + jx, 0, z], seed: i * 1.3, faces: [0, x > 0 ? 3 : 1] }); } s.scene.add(C.build()); return C; }
export const ground = (s, c = '#57544e') => { const g = new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400), mat(c, { kind: 'plaster', rough: .95, dirt: .4, rep: 90 })); g.rotation.x = -PI / 2; g.receiveShadow = true; s.scene.add(g); return g; };
export const man = async (s, n, x, z, ry, p, f = {}, sd = 0) => { const g = await actor(s, n, 0); g.position.set(x, 0, z); g.rotation.y = ry; g.sd = sd; pose(g.p, P[p] || p); face(g.p, { t: 1, sd, ...f }); return g; };
export const shade = mk({ h: .88, r: [0, -.15, 0], s: [-.12, -.1, 0], l: [-.05, -.35, 0], A: [[.0, .22, .34], [.22, -.2, .24]], e: [[1, -.4, .2], [1, -.5, -.4]], f: [[-.8, .5, .1], [.1, .5, .9]], m: [[0, .2, 1], [0, -.3, 1]], c: [.08, .15], F: [[.15, .08, .12], [.16, .08, -.16]] });
export const mouth = mk({ h: .9, s: [.14, .05, 0], l: [.1, .1, 0], A: [[-.13, .1, .17], [.1, -.44, .12]], e: [[1, -.9, .2], [.6, 0, -1]], f: [[-1, .25, .1], [0, -1, .3]], m: [[0, .1, -1], [-1, 0, 0]], c: [.18, .35], F: [[.12, .08, .2], [.12, .08, -.18]], t: [0, .25] });
const S = {
  // the sky turns white before any sound arrives
  async flash({ W, H }) {
    reseed(5); const s = createStage({ w: W, h: H, golden: false, colors: { top: '#3a4d72', mid: '#dfb27c', hor: '#fff0cc', gnd: '#6b6257', sunC: '#fff2cf' }, sun: [.02, .17, -1], fog: .0032, fogH: 26, shadow: 26, bloom: .62, envI: .55, sunI: 15, exposure: .84, fogC: '#e9c793' });
    street(s, { z0: 30, rows: 12 }); dressStreet(s, { z0: 24, z1: -95 }); const ball = new THREE.Mesh(new THREE.SphereGeometry(13, 40, 24), new THREE.MeshBasicMaterial({ color: new THREE.Color(14, 12.5, 9.5), fog: false })); ball.position.set(1.5, 36, -210); ball.userData.fx = 1; s.scene.add(ball);
    const A = [await man(s, 'businessman', -1.15, -1.1, PI + .25, shade, { fear: 1 }, 1), await man(s, 'woman', 1.15, -2.0, .35, 'ears', { scream: .7, fear: 1 }, 2), await man(s, 'boy', .2, -3.6, PI - .2, shade, {}, 3), await man(s, 'uncle', -3.1, -5.2, 2.6, 'scream', { fear: 1 }, 4), await man(s, 'worker', 2.9, -6.4, PI, 'point', { fear: 1 }, 5)];
    s.update = t => { view(s, 50, [.1, 1.35, 4.6], [.15, 3.0, -8]); sunAt(s, 0, 2, -9); s.lens.fl.value = 0; s.lens.bl.value = .03; s.lens.c.value.set(.52, .62); s.lens.ca.value = .004; }; return s; },
  // fireball rising into the cap, seen over the roofs
  async fireball({ W, H }) {
    reseed(9); const s = createStage({ w: W, h: H, golden: false, colors: { top: '#1c2740', mid: '#6b5560', hor: '#f0a060', gnd: '#4a4038', sunC: '#ffc48a' }, sun: [-.62, .3, .5], fog: .0035, fogH: 26, shadow: 90, bloom: .42, envI: .5, sunI: 2.2, fogC: '#c98d62' });
    ground(s); blocks(s, -165, 165, -330, -6, (x, z) => Math.abs(x) < 6 && z > -170, 9); const m = mushroom(s, { pos: [4, 0, -400], size: 104, steps: 130, sun: [-.6, .5, .55] }), back = new THREE.DirectionalLight('#ff8a3a', 11); back.position.set(0, 60, -120); back.target.position.set(0, 0, 0); s.scene.add(back, back.target);
    s.update = t => { m.set({ t: 3 + t, grow: .96, heat: .78 }); view(s, 46, [0, 44, 52], [2, 84, -260]); sunAt(s, 0, 10, -60); s.lens.ca.value = .002; }; return s; },
  // the blast front comes down the street and takes the buildings with it
  async shockwave({ W, H }) {
    reseed(23); const s = createStage({ w: W, h: H, golden: false, colors: { top: '#2b2f3c', mid: '#8a6a52', hor: '#ffb168', gnd: '#55483c', sunC: '#ffc88a' }, sun: [-.34, .46, .6], fog: .006, fogH: 30, shadow: 30, bloom: .4, envI: 1, sunI: 5, fogC: '#c0936a' });
    street(s, { z0: 30, rows: 12, cut: i => i < 4 ? 9 : i < 6 ? R(.55, .8) : R(.25, .5), force: 9 }); dressStreet(s, { z0: 24, z1: -30, cars: false }); const m = mushroom(s, { pos: [2, 0, -330], size: 74, steps: 90, sun: [-.5, .5, .6] });
    const T = [[5, 11, 4, 'brick', -13.5, -29, [0, 1]], [5, 12, 4, 'flats', 14.5, -33, [0, 3]]].map(([a, b, c, st, x, z, f]) => { const g = tearing(a, b, c, st, 8, f); g.position.set(x, 0, z); s.scene.add(g); return g; });
    reseed(31); const W0 = Array.from({ length: 330 }, () => [R(-11, 11), Math.pow(rnd(), 1.5) * 13, R(-20, 0), R(2.4, 5.2), R(0, 6)]), dust = puffs(s, W0.length, (i, t) => { const [x, y, z, k, a] = W0[i], f = 1 - y / 15; return [x + .6 * sin(t * 2 + a), .4 + y * (.8 + .4 * sin(a)), -23 + z + 9 * f * f + 14 * t, k, .62, max(0, (y < 2.5 ? .32 : .05) - z * -.01)]; }, { color: '#4d3d30', lit: '#e0b888' });
    const ru = rubble(s, 620, () => ({ p: [R(-10, 10), R(.3, 20), R(-30, -14)], v: [R(-3, 3), R(0, 5), R(8, 22)], t: 0 }), [.03, .2]), g = glass(s, 520, () => { const x = rnd() > .5 ? 1 : -1; return { p: [x * 10.2, R(1, 16), R(-20, -2)], v: [-x * R(2, 9), R(-1, 3), R(4, 14)], t: 0 }; }, [.06, .26]), sp = sparks(s, Array.from({ length: 220 }, () => ({ p: [R(-9, 9), R(.5, 9), R(-22, -12)], v: [R(-4, 4), R(0, 6), R(8, 20)], t: R(-.2, .5), l: R(.5, 1.1) })), { w: .03 });
    const c1 = put(s, car('#c62a20'), -3.2, 3.1, -12.5, .9, .5, .7), c2 = put(s, bus(), 4.0, 2.6, -18.5, .35, -.25, -.55), c3 = put(s, car('#d9d6cf'), 1.2, 5.6, -17, 2.1, .9, -.4);
    const A = [[await actor(s, 'businessman', 0), -.95, 0, .4], [await actor(s, 'woman', 0), .95, -1.0, 2.2], [await actor(s, 'worker', 0), -2.5, -3.4, 3.6], [await actor(s, 'girl', 0), .1, -3.3, 1.2], [await actor(s, 'uncle', 0), 2.9, -4.4, 5]];
    s.update = t => { const q = .5 + t; m.set({ t: 5, grow: .95, heat: .95 }); T.forEach((g, i) => g.set(.95 + .2 * i + t)); dust(q * .3); ru(q); g(q * .7); sp(q); A.forEach(([a, x, z, ph]) => { a.position.set(x, 0, z + 5 * t); flee(a.p, ph + 11 * t, { lean: .3 }); face(a.p, { scream: .85, fear: 1, t }); }); view(s, 56, [.1, 1.05, 5.4], [0, 5.3, -12], -.05); shake(s, t, .01); sunAt(s, 0, 5, -8); s.lens.bl.value = .02; s.lens.c.value.set(.5, .45); s.lens.ca.value = .005; }; return s; },
  // ash like snow: the quiet, invisible danger
  async fallout({ W, H }) {
    reseed(41); const s = createStage({ w: W, h: H, golden: false, colors: { top: '#2a2c2c', mid: '#55544c', hor: '#8f8468', gnd: '#33312d', sunC: '#b8a070' }, sun: [.35, .5, .6], fog: .012, fogH: 22, shadow: 20, bloom: .25, envI: .75, sunI: 1.7, cloud: 1, fogC: '#857a62' });
    street(s, { z0: 30, rows: 12, cut: i => i < 3 ? R(.6, .9) : R(.3, .65), force: 10 }); const m = mushroom(s, { pos: [-6, 0, -300], size: 64, steps: 80, amb: [.13, .13, .12], lit: [.62, .55, .42], alb: [.5, .47, .42] }); debris(s, 420, () => { const x = R(-9.5, 9.5), z = R(-45, 3); return [x, .05, Math.abs(x) < 1.6 && z > -8 ? z - 12 : z]; }, [.05, .5], '#77716a');
    for (const [o, x, y, z, rx, ry, rz] of [[car('#5b5650', ), -3.9, 0, -7.5, 0, .5, 0], [car('#4a4642'), 3.7, 1.42, -12, 0, .8, PI], [bus(), -3.2, 1.2, -24, 0, .25, PI / 2 - .12]]) { o.traverse(q => { if (q.isMesh) q.material = [q.material].flat().map(k => { const c = k.clone(); c.color?.lerp(new THREE.Color('#2f2b27'), .72); c.roughness = .95; c.metalness = 0; if (c.clearcoat) c.clearcoat = 0; return c; }), q.material.length === 1 && (q.material = q.material[0]); }); put(s, o, x, y, z, rx, ry, rz); }
    await man(s, 'woman', -.62, -1.3, .12, mouth, { fear: .8, sob: .3 }, 1); await man(s, 'girl', .18, -1.15, -.1, mouth, { fear: .9 }, 2); await man(s, 'uncle', 1.35, -3.2, -.3, mouth, { fear: .7 }, 3); await man(s, 'worker', -2.2, -5.2, .5, 'kneel', { fear: 1 }, 4);
    const F = Array.from({ length: 2400 }, () => [R(-7, 7), R(0, 9), R(-26, 4.2), R(.012, .034), R(0, 6.3)]), im = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, .7), new THREE.MeshBasicMaterial({ color: '#e6e0d0', side: THREE.DoubleSide }), F.length), O = new THREE.Object3D(); im.userData.fx = 1; im.frustumCulled = false; s.scene.add(im);
    const sm = puffs(s, 60, (i, t) => { const q = (i / 60 + t * .09) % 1, a = i % 2; return [(a ? 3.9 : -3.8) + sin(i * 3.3) * .7 + q * 2.4, .9 + q * 8, (a ? -12 : -7.6) + cos(i * 2.1) * .5, .7 + q * 3.2, .5 * (1 - q) * min(1, q * 8), q < .1 ? .55 : 0]; }, { color: '#1d1b19', lit: '#5a544b' });
    s.update = t => { m.set({ t: 9, grow: 1, heat: .12, glow: .4 }); F.forEach(([x, y, z, k, a], i) => { O.position.set(x + .25 * sin(t + a), (y - .55 * t + 90) % 9, z); O.rotation.set(a + t, a * 2 + t, a); O.scale.setScalar(k); O.updateMatrix(); im.setMatrixAt(i, O.matrix); }); im.instanceMatrix.needsUpdate = true; sm(t); view(s, 40, [.1, 1.25, 4.5], [0, 2.0, -6]); sunAt(s, 0, 1, -5); s.lens.ca.value = .002; }; return s; },
};
export async function shot(n, o) {
  const s = await S[n](o); lens(s); const e = new URLSearchParams(location.search).get('dbg'); if (e) { const u = s.update; s.update = t => { u(t); const [a, b, c] = e.split(';'); view(s, +a, b.split(',').map(Number), c.split(',').map(Number)); }; }
  const pre = upgrade(s, { lit: n === 'fireball' ? .3 : n === 'fallout' ? 0 : .2, wet: .05 }), r = s.render; s.render = () => { if (s.first !== false) pre(); r.call(s); };
  const g = s.gt, r2 = g.render.bind(g); g.render = (...a) => { const L = []; s.scene.traverse(x => { if ((x.userData.fx || x.isPoints) && x.visible) { L.push(x); x.visible = false; } }); r2(...a); L.forEach(x => { x.visible = true; }); };
  return s;
}
