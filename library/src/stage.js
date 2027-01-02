// Shared look: sky lighting, soft shadows, AO, shadow-aware volumetric fog, bloom, filmic grade.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
const C = c => new THREE.Color(c);
const SKY = `uniform vec3 top,mid,hor,gnd,sunC,sunD; uniform float cloud; varying vec3 vD;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
void main(){vec3 d=normalize(vD);float e=max(d.y,0.),s=max(dot(d,sunD),0.);vec3 c=mix(hor,mid,smoothstep(0.,.22,e));c=mix(c,top,smoothstep(.15,.75,e));
c+=sunC*(pow(s,6.)*.22+pow(s,60.)*.35+pow(s,2500.)*14.);
if(cloud>0.&&d.y>.01){vec2 p=d.xz/(d.y+.12)*1.3;float q=smoothstep(.5,.82,fb(p*vec2(.7,1.6)+3.))*smoothstep(.01,.14,d.y)*cloud;vec3 cc=mix(mid*.75+.06,hor*1.15+sunC*.3*pow(s,3.),.35+.65*fb(p*2.+9.));c=mix(c,cc,q*.85);}
c=mix(c,gnd,smoothstep(0.,-.06,d.y));gl_FragColor=vec4(c,1.);}`;
const FILM = new URLSearchParams(location.search).has('film'); // lighter shadow map, AO and fog sampling for video frames
export function createStage({ w, h, sun = [-.55, .3, -.6], golden = true, fog = .02, fogH = 6, bloom = .35, exposure = 1, shadow = 9, envI = .55, sunI = 5, cloud = 1, ao = .9, colors = {}, fogC }) {
  const r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); r.setSize(w, h); document.body.append(r.domElement); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.NoToneMapping;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, w / h, .05, 900), sd = new THREE.Vector3(...sun).normalize();
  const pal = golden ? { top: '#3c6aa8', mid: '#c99a86', hor: '#ffb464', gnd: '#6b4d38', sunC: '#ffb060' } : { top: '#8fa6bd', mid: '#aebccb', hor: '#dfe3e6', gnd: '#55534f', sunC: '#fff0dc' };
  Object.assign(pal, colors);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(600, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { ...Object.fromEntries(Object.entries(pal).map(([k, v]) => [k, { value: C(v) }])), sunD: { value: sd }, cloud: { value: cloud } }, vertexShader: 'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: SKY }));
  const es = new THREE.Scene(); es.add(sky.clone()); const pm = new THREE.PMREMGenerator(r); scene.environment = pm.fromScene(golden || FILM ? es : new RoomEnvironment(), golden || FILM ? 0 : .03, .1, 1000).texture; scene.environmentIntensity = envI; scene.add(sky);
  const L = new THREE.DirectionalLight(golden ? '#ffb878' : '#fff1e0', sunI); L.position.copy(sd).multiplyScalar(40); L.castShadow = true; L.shadow.mapSize.setScalar(FILM ? 2048 : 4096); Object.assign(L.shadow.camera, { left: -shadow, right: shadow, top: shadow, bottom: -shadow, near: 1, far: 90 }); L.shadow.bias = -.0003; L.shadow.normalBias = .012; L.shadow.radius = 3; scene.add(L, L.target);
  scene.add(new THREE.HemisphereLight(golden ? '#c8b6c8' : '#dfe8f2', golden ? '#a86a3a' : '#8a8176', golden ? .55 : .5)); // sky and ground bounce
  const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 }), cp = new EffectComposer(r, rt); cp.addPass(new RenderPass(scene, cam));
  const gt = new GTAOPass(scene, cam, w, h); gt.blendIntensity = ao; gt.updateGtaoMaterial({ radius: .35, distanceExponent: 1.5, thickness: 1, scale: 1.1, samples: FILM ? 8 : 16 }); if (FILM) gt.updatePdMaterial({ samples: 8 }); cp.addPass(gt);
  const fp = new ShaderPass({ uniforms: { tDiffuse: { value: null }, tD: { value: null }, tS: { value: null }, iV: { value: new THREE.Matrix4() }, iP: { value: new THREE.Matrix4() }, sM: { value: new THREE.Matrix4() }, cp: { value: new THREE.Vector3() }, sd: { value: sd }, sc: { value: C(pal.sunC).multiplyScalar(golden ? 1.9 : 1) }, ac: { value: C(fogC || (golden ? '#c4917c' : '#aeb8c2')) }, den: { value: fog }, fh: { value: fogH } }, vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `#define NS ${FILM ? 18 : 36}
#include <packing>
    varying vec2 vUv;uniform sampler2D tDiffuse,tD,tS;uniform mat4 iV,iP,sM;uniform vec3 cp,sd,sc,ac;uniform float den,fh;
    bool bad(vec4 v){return !(dot(v.rgb,v.rgb)<900.);}
    void main(){vec4 c=texture2D(tDiffuse,vUv);if(bad(c)){vec2 px=1./vec2(textureSize(tDiffuse,0));vec3 s=vec3(0.);float n=0.;for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){vec4 v=texture2D(tDiffuse,vUv+vec2(x,y)*px);if(!bad(v)){s+=v.rgb;n+=1.;}}c=vec4(n>0.?s/n:vec3(min(c.r,14.)),1.);}float z=texture2D(tD,vUv).x;vec4 q=iP*vec4(vUv*2.-1.,z*2.-1.,1.);vec3 wp=(iV*vec4(q.xyz/q.w,1.)).xyz,rd=wp-cp;float D=min(length(rd),140.);rd=normalize(rd);
    float mu=dot(rd,sd),g=.72,ph=(1.-g*g)/pow(1.+g*g-2.*g*mu,1.5)*.25+.12;float T=1.;vec3 S=vec3(0.);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
    for(int i=0;i<NS;i++){float a=(float(i)+j)/float(NS),t=a*a*D,dt=2.*a*D/float(NS);vec3 p=cp+rd*t;float d=den*exp(-max(p.y,0.)/fh);vec4 s=sM*vec4(p,1.);s.xyz/=s.w;float l=1.;if(s.x>0.&&s.x<1.&&s.y>0.&&s.y<1.&&s.z<1.)l=step(s.z-.0008,unpackRGBAToDepth(texture2D(tS,s.xy)));S+=T*d*dt*(sc*ph*l+ac*.35);T*=exp(-d*dt);}
    if(z>=.99999){T=mix(T,1.,.75);S*=.3;}vec3 o=c.rgb*T+S;if(!(dot(o,o)<1e6))o=vec3(.2);gl_FragColor=vec4(min(o,vec3(14.)),1.);}` }); cp.addPass(fp);
  const bl = new UnrealBloomPass(new THREE.Vector2(w, h), bloom, .55, 1.1); bl.highPassUniforms.smoothWidth.value = .9; cp.addPass(bl);
  cp.addPass(new ShaderPass({ uniforms: { tDiffuse: { value: null }, ex: { value: exposure }, px: { value: new THREE.Vector2(1 / w, 1 / h) } }, vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 vUv;uniform sampler2D tDiffuse;uniform float ex;uniform vec2 px;
    vec3 aces(vec3 v){v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v;vec3 a=v*(v+.0245786)-.000090537,b=v*(.983729*v+.432951)+.238081;return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.);}
    void main(){vec3 c=texture2D(tDiffuse,vUv).rgb;vec3 b=(texture2D(tDiffuse,vUv+vec2(px.x,0)).rgb+texture2D(tDiffuse,vUv-vec2(px.x,0)).rgb+texture2D(tDiffuse,vUv+vec2(0,px.y)).rgb+texture2D(tDiffuse,vUv-vec2(0,px.y)).rgb)*.25;c=max(c+clamp((c-b)*.35,-.08,.08),0.);
    c=aces(c*ex*1.15);float l=dot(c,vec3(.21,.72,.07));c=mix(c,c*mix(vec3(.93,.98,1.07),vec3(1.05,1.,.94),smoothstep(.05,.7,l)),.8);c=mix(vec3(l),c,1.07);vec2 d=vUv-.5;c*=1.-dot(d,d)*.38;c=mix(c*12.92,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c));
    c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.23)))*43758.5)-.5)/170.;gl_FragColor=vec4(c,1.);}` }));
  const tags = new THREE.Scene();
  return { scene, tags, cam, r, sun: L, sd, cp, gt, fp, bl, render() {
    scene.updateMatrixWorld(true); cam.updateMatrixWorld(); const u = fp.uniforms; if (!L.shadow.map) r.render(scene, cam);
    u.tS.value = L.shadow.map.texture; L.shadow.updateMatrices(L); u.sM.value.copy(L.shadow.matrix); u.tD.value = gt.normalRenderTarget.depthTexture; u.iV.value.copy(cam.matrixWorld); u.iP.value.copy(cam.projectionMatrixInverse); u.cp.value.copy(cam.position); cp.render(); if (tags.children.length) { r.autoClear = false; r.setRenderTarget(null); r.clearDepth(); r.render(tags, cam); r.autoClear = true; } } };
}
/** polished floor: lit, shadow-receiving base plus a blurred planar reflection with fresnel */
export function glossyFloor(stage, w, h, base, size = 60, k = .5) {
  const b = new THREE.Mesh(new THREE.PlaneGeometry(size, size), base); b.rotation.x = -Math.PI / 2; b.receiveShadow = true; stage.scene.add(b);
  const R = new Reflector(new THREE.PlaneGeometry(size, size), { textureWidth: w, textureHeight: h, clipBias: .001, shader: { name: 'gloss', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, k: { value: k } }, vertexShader: 'uniform mat4 textureMatrix;varying vec4 u;varying vec3 w;void main(){u=textureMatrix*vec4(position,1.);w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}', fragmentShader: `uniform sampler2D tDiffuse;uniform float k;varying vec4 u;varying vec3 w;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    void main(){vec2 p=u.xy/u.w;float q=n(w.xz*1.7)*.6+n(w.xz*6.)*.4,b=mix(.0015,.009,q);vec3 s=vec3(0.);float a0=h(gl_FragCoord.xy)*6.28;for(int i=0;i<14;i++){float a=a0+float(i)*2.4,r=sqrt((float(i)+.5)/14.);s+=min(texture2D(tDiffuse,p+vec2(cos(a),sin(a)*1.8)*r*b).rgb,vec3(6.));}vec3 v=normalize(cameraPosition-w);float f=.06+.94*pow(1.-max(v.y,0.),4.);gl_FragColor=vec4(s/14.,clamp(f*k*mix(1.2,.6,q),0.,1.));}` } });
  R.material.transparent = true; R.material.depthWrite = false; R.rotation.x = -Math.PI / 2; R.position.y = .002; stage.scene.add(R); return R;
}
