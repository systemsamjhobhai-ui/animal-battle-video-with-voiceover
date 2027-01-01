// Golden-hour fishing beach: hydraulically eroded headland, reflective animated sea with foam, instanced grass and palms.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { createStage } from './stage.js';
import { mat, rnd, reseed } from './mat.js';
import { objects, leafGeo } from './props.js';
import { Person } from './people.js';
const V = (...a) => new THREE.Vector3(...a), N = 360, SZ = 150, CX = 18, CZ = -48; // grid cells, metres, centre
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, s = a * a * (3 - 2 * a), t = b * b * (3 - 2 * b); return (hash(i, j) * (1 - s) + hash(i + 1, j) * s) * (1 - t) + (hash(i, j + 1) * (1 - s) + hash(i + 1, j + 1) * s) * t; };
const fbm = (x, y, o = 5) => { let a = .5, s = 0; for (; o--; a *= .5, x = x * 2.03 + 5.2, y = y * 2.03 + 1.3) s += a * vn(x, y); return s; };
const ss = THREE.MathUtils.smoothstep;
function terrain() {
  const h = new Float32Array(N * N), c = SZ / (N - 1);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const x = CX - SZ / 2 + i * c, z = CZ - SZ / 2 + j * c, shore = z + 5 - 1.6 * Math.sin(x * .13) + Math.max(0, x - 6) * .35;
    let y = shore > 0 ? Math.min(shore * .062, 1.2 + shore * .012) : Math.max(shore * .07, -5); y += (fbm(x * .5, z * .5, 3) - .45) * .16 * ss(shore, -1, 4);
    const d = Math.min(Math.hypot((x - 48) / 32, (z + 42) / 27), Math.hypot((x - 9) / 21, (z + 78) / 20)), m = ss(1 - d, 0, .75), r = 1 - Math.abs(2 * fbm(x * .045 + 3, z * .045, 5) - 1) * 1.5; h[j * N + i] = y + m * (9 + 19 * r);
  }
  // hydraulic erosion: water droplets pick up, carry and drop sediment
  for (let n = 0; n < 90000; n++) {
    let x = rnd() * (N - 3) + 1, y = rnd() * (N - 3) + 1, dx = 0, dy = 0, sp = 1, wa = 1, se = 0; if (h[(y | 0) * N + (x | 0)] < 2) continue;
    for (let k = 0; k < 46; k++) {
      const i = x | 0, j = y | 0, u = x - i, v = y - j, o = j * N + i, a = h[o], b = h[o + 1], d = h[o + N], e = h[o + N + 1], gx = (b - a) * (1 - v) + (e - d) * v, gy = (d - a) * (1 - u) + (e - b) * u, H = a * (1 - u) * (1 - v) + b * u * (1 - v) + d * (1 - u) * v + e * u * v;
      dx = dx * .1 - gx * .9; dy = dy * .1 - gy * .9; const L = Math.hypot(dx, dy); if (L < 1e-5) break; dx /= L; dy /= L; x += dx; y += dy; if (x < 1 || y < 1 || x > N - 3 || y > N - 3) break;
      const i2 = x | 0, j2 = y | 0, u2 = x - i2, v2 = y - j2, q = j2 * N + i2, H2 = h[q] * (1 - u2) * (1 - v2) + h[q + 1] * u2 * (1 - v2) + h[q + N] * (1 - u2) * v2 + h[q + N + 1] * u2 * v2, dh = H2 - H, cap = Math.max(-dh, .012) * sp * wa * 5;
      const put = s => { h[o] += s * (1 - u) * (1 - v); h[o + 1] += s * u * (1 - v); h[o + N] += s * (1 - u) * v; h[o + N + 1] += s * u * v; };
      if (se > cap || dh > 0) { const s = dh > 0 ? Math.min(dh, se) : (se - cap) * .3; se -= s; put(s); } else { const s = Math.min((cap - se) * .3, -dh); se += s; put(-s); } sp = Math.sqrt(Math.max(.01, sp * sp - dh * 3)); wa *= .985; if (H2 < .6) break;
    }
  }
  const at = (x, z) => { const a = THREE.MathUtils.clamp((x - CX + SZ / 2) / c, 0, N - 2.01), b = THREE.MathUtils.clamp((z - CZ + SZ / 2) / c, 0, N - 2.01), i = a | 0, j = b | 0, u = a - i, v = b - j, o = j * N + i; return h[o] * (1 - u) * (1 - v) + h[o + 1] * u * (1 - v) + h[o + N] * (1 - u) * v + h[o + N + 1] * u * v; };
  const P = new Float32Array(N * N * 3), I = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { P.set([CX - SZ / 2 + i * c, h[j * N + i], CZ - SZ / 2 + j * c], (j * N + i) * 3); if (i < N - 1 && j < N - 1) { const o = j * N + i; I.push(o, o + N, o + 1, o + 1, o + N, o + N + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return { g, h, at };
}
const GN = `float hh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float nn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*nn(p);p=p*2.03+5.;a*=.5;}return s;}`;
function groundMat() {
  const m = new THREE.MeshStandardMaterial({ color: '#fff', roughness: 1 });
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;varying vec3 vNn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;vNn=normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW;varying vec3 vNn;float gW;${GN}`)
      .replace('#include <map_fragment>', `vec3 gn=normalize(vNn);float n1=fb(vW.xz*.6),n2=fb(vW.xz*7.),hi=smoothstep(1.7,3.,vW.y+n1);gW=(1.-smoothstep(.08,.42,vW.y+n1*.18))*(1.-hi);
      vec3 sand=mix(vec3(.50,.35,.20),vec3(.68,.51,.32),n1)*(.82+.36*nn(vW.xz*90.))*(.9+.2*n2);sand*=mix(1.,.42,gW);
      float st=fb(vec2(vW.y*.55+fb(vW.xz*.25)*3.,(vW.x+vW.z)*.12));vec3 rock=mix(vec3(.23,.15,.10),vec3(.46,.33,.23),st*.75+n2*.35);vec3 gr=mix(vec3(.10,.15,.035),vec3(.24,.25,.07),n1);
      vec3 hill=mix(rock,gr,smoothstep(.70,.86,gn.y+n2*.12-.05));diffuseColor.rgb=mix(sand,hill,hi);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.95,.16,gW);')
      .replace('#include <normal_fragment_maps>', `{float k=(1.-gW*.85);vec2 e=vec2(.02,0.);vec2 w=vW.xz;
      #define HF(p) (fb((p)*vec2(2.2,5.))*.05+nn((p)*26.)*.006)
      float a=HF(w);vec3 g=vec3(HF(w+e.xy)-a,0.,HF(w+e.yx)-a)/.02*k;normal=normalize(normal-mat3(viewMatrix)*g*.9);}`);
  }; return m;
}
function sea(W, H, T, sd) {
  const ht = new THREE.DataTexture(T.h, N, N, THREE.RedFormat, THREE.FloatType); ht.minFilter = ht.magFilter = THREE.LinearFilter; ht.needsUpdate = true;
  const R = new Reflector(new THREE.PlaneGeometry(1400, 1400), { textureWidth: W, textureHeight: H, clipBias: .01, shader: { name: 'sea', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, tH: { value: ht }, t: { value: 0 }, sd: { value: sd }, rc: { value: new THREE.Vector3(CX, CZ, SZ) } },
    vertexShader: 'uniform mat4 textureMatrix;varying vec4 u;varying vec3 w;void main(){u=textureMatrix*vec4(position,1.);w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}',
    fragmentShader: `uniform sampler2D tDiffuse,tH;uniform float t;uniform vec3 sd,rc;varying vec4 u;varying vec3 w;${GN}
    float wv(vec2 p){float s=0.,a=1.;vec2 d=vec2(.35,1.);for(int i=0;i<7;i++){d=mat2(.72,-.69,.69,.72)*d;s+=a*sin(dot(p,d)+t*(1.1+float(i)*.35)+nn(p*.3)*3.);p*=1.72;a*=.56;}return s*.045;}
    void main(){vec3 v=cameraPosition-w;float D=length(v);v/=D;float fa=exp(-D*.012);vec2 e=vec2(.03+D*.002,0.),p=w.xz*1.15;float c=wv(p);vec3 n=normalize(vec3((c-wv(p+e.xy))/e.x*fa*.55,1.,(c-wv(p+e.yx))/e.x*fa*.55));
    vec2 q=(w.xz-rc.xy)/rc.z+.5;float in_=step(0.,q.x)*step(q.x,1.)*step(0.,q.y)*step(q.y,1.),h=mix(-5.,texture2D(tH,q).r,in_);float sw=.07*sin(t*.9+nn(w.xz*.25)*4.);float dp=max(0.,sw+.02-h);if(sw+.02<h)discard;
    vec3 rf=texture2D(tDiffuse,u.xy/u.w+n.xz*vec2(.16,.5)*(.25+.75*fa)*vec2(1.,-1.)).rgb;float F=.03+.97*pow(1.-max(dot(n,v),0.),5.);
    vec3 body=mix(vec3(.36,.30,.19),mix(vec3(.05,.20,.20),vec3(.012,.07,.10),smoothstep(.6,3.,dp)),1.-exp(-dp*2.6));vec3 col=mix(body,min(rf,vec3(5.)),F);
    float sp=pow(max(dot(n,normalize(v+sd)),0.),700.);col+=vec3(1.,.62,.3)*sp*9.;
    float line=dp*6.-t*.22+fb(w.xz*.7)*1.7;float band=smoothstep(.72,.98,sin(line*3.2)*.5+.5)*exp(-dp*3.2)+(1.-smoothstep(.0,.05,dp))*.9;float fo=band*smoothstep(.34,.62,fb(w.xz*5.+vec2(0.,t*.15))+.12);col=mix(col,vec3(.95,.82,.70),clamp(fo,0.,1.)*.9);
    gl_FragColor=vec4(col,clamp(dp*16.+fo,0.,1.));}` } });
  R.material.transparent = true; R.rotation.x = -Math.PI / 2; return R;
}
export async function beach({ W, H, dress, cast }) {
  reseed(11); const s = createStage({ w: W, h: H, sun: [-.42, .2, -.9], fog: .0062, fogH: 8, bloom: .32, envI: .75, sunI: 6.5, shadow: 15, exposure: .95, ao: .8 }), T = terrain(); s.sun.target.position.set(1, 0, -2); s.sun.position.copy(s.sd).multiplyScalar(45).add(s.sun.target.position);
  const gm = new THREE.Mesh(T.g, groundMat()); gm.receiveShadow = gm.castShadow = true; s.scene.add(gm); const w = sea(W, H, T, s.sd); s.scene.add(w);
  const put = (o, x, z, ry = 0, dy = 0) => { o.position.set(x, T.at(x, z) + dy, z); o.rotation.y = ry; s.scene.add(o); return o; };
  const palms = [[-4.6, 1.2, 6.2, 1.5, .5], [5.8, -1.2, 7, -1.5, .2], [7.4, 1.8, 5.6, -1, 1.2], [9.5, -3.4, 6.6, 1.2, 2.5], [12.5, -1, 7.4, -1.2, .4], [15.5, -5, 6, 1, 1]].map(([x, z, h, l, r]) => put(objects.palm(h, l), x, z, r, -.1));
  for (let i = 0; i < 9; i++) { const f = i < 5, x = f ? -2 + rnd() * 20 : 24 + rnd() * 24, z = f ? -62 - rnd() * 8 : -18 - rnd() * 22; if (T.at(x, z) < .6 || T.at(x, z) > 7 || Math.abs(T.at(x + 1, z) - T.at(x - 1, z)) + Math.abs(T.at(x, z + 1) - T.at(x, z - 1)) > 1.6) continue; put(objects.palm(4 + rnd() * 3, rnd() * 2 - 1), x, z, rnd() * 6, -.2); }
  const hut = put(objects.hut(), 4.3, -3.1, -.75, -.06), pl = new THREE.PointLight('#ffa04a', 9, 9, 1.8); pl.position.set(...hut.userData.lamp); hut.add(pl);
  put(objects.fishingBoat(), -1.9, -4.1, .75, -.1).rotation.z = .1; put(objects.charpai(), 3.3, .5, .9); put(objects.matka(), 2.35, -1.5, 0, -.03); put(objects.crate(), 5.1, -.6, .4, -.03).scale.setScalar(.7); put(objects.drum(), 6, -.3, 0, -.04);
  // instanced grass tufts on the headland and dune edge
  const gg = leafGeo(.5, .035, .55), M = 15000, im = new THREE.InstancedMesh(gg, new THREE.MeshStandardMaterial({ color: '#fff', roughness: .7, side: THREE.DoubleSide }), M), o = new THREE.Object3D(); let k = 0; for (let g = 0; g < 60000 && k < M; g++) { const near = g % 3 === 0, x = near ? 4 + rnd() * 16 : -10 + rnd() * 74, z = near ? -6 + rnd() * 11 : -96 + rnd() * 84, y = T.at(x, z); if (y < (near ? .55 : 2.6) || Math.abs(T.at(x + .4, z) - y) + Math.abs(T.at(x, z + .4) - y) > .45 || (near && fbm(x * .7, z * .7, 3) < .47)) continue; for (let b = 0; b < 6 && k < M; b++) { o.position.set(x + (rnd() - .5) * .2, y - .03, z + (rnd() - .5) * .2); o.rotation.set(0, rnd() * 6.3, 0); o.scale.setScalar((near ? .7 : 1.3) * (.6 + rnd() * .8)); o.updateMatrix(); im.setMatrixAt(k, o.matrix); im.setColorAt(k++, new THREE.Color().setHSL(.17 + rnd() * .07, .45, .16 + rnd() * .14)); } } im.count = k; im.castShadow = im.receiveShadow = true; im.frustumCulled = false; s.scene.add(im);
  const ppl = []; for (const [n, x, z, r] of cast || [['fisherman', -.55, -2.3, -2.4], ['girl', .55, -.15, 2.75], ['boy', 1.25, -.5, 2.9], ['dadi', 2.15, -.35, -2.9]]) { const p = await Person.load(n); dress(p, x > 1 ? 1 : -1); if (n === 'girl' && !cast) { const h = p.wp('upperarm01_R'); p.arm('R', h.clone().add(V(.02, .08, .5)), V(-1, -.6, 0), V(.05, .1, 1), V(.1, -1, 0), 1.3); p.curl('R', 1.35, .05, .8); } put(p.root, x, z, r); ppl.push(p); }
  // drifting sand motes and sea spray, lit by the low sun
  const pn = 900, pg = new THREE.BufferGeometry(), pa = new Float32Array(pn * 3); for (let i = 0; i < pn; i++) pa.set([(rnd() - .5) * 18, rnd() * 4, 5 - rnd() * 18], i * 3); pg.setAttribute('position', new THREE.BufferAttribute(pa, 3)); const sp = document.createElement('canvas'); sp.width = sp.height = 32; { const c = sp.getContext('2d'), g = c.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, '#fff'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 32, 32); } const pts = new THREE.Points(pg, new THREE.PointsMaterial({ map: new THREE.CanvasTexture(sp), size: .028, color: '#ffcf96', transparent: true, opacity: .55, depthWrite: false, blending: THREE.AdditiveBlending })); s.scene.add(pts); const p0 = pa.slice();
  s.cam.fov = H > W ? 42 : 34; s.cam.updateProjectionMatrix();
  s.update = t => { w.material.uniforms.t.value = t; const a = THREE.MathUtils.smootherstep(t / 7, 0, 1); s.cam.position.set(1.9 - 1.5 * a, 2.05 - .35 * a, (H > W ? 7.6 : 7.4) - 1.5 * a); s.cam.lookAt(.75 + .15 * a, 1.45, -4);
    palms.forEach((p, i) => { p.rotation.z = Math.sin(t * .9 + i * 1.7) * .012; p.rotation.x = Math.sin(t * .7 + i) * .008; }); ppl.forEach((p, i) => { p.rot('spine02', .012 * Math.sin(t * 1.6 + i)); p.rot('neck02', 0, .05 * Math.sin(t * .6 + i * 2)); });
    for (let i = 0; i < pn; i++) { pa[i * 3] = ((p0[i * 3] + 9 + t * .25 + Math.sin(t + i) * .08) % 18) - 9; pa[i * 3 + 1] = p0[i * 3 + 1] + Math.sin(t * .8 + i * 2) * .1; } pg.attributes.position.needsUpdate = true; };
  s.people = ppl; s.update(0); return s;
}
