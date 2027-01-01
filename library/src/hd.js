// High-detail pass for the film: asphalt with cracks, patches and mirror puddles, rooms behind every window, cloth folds and skin glow.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
const NO = `float H1(float n){return fract(sin(n*12.9898)*43758.5453);}float H2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float N2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(H2(i),H2(i+vec2(1,0)),f.x),mix(H2(i+vec2(0,1)),H2(i+vec2(1,1)),f.x),f.y);}float F2(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*N2(p);p=p*2.07+5.3;a*=.5;}return s;}
vec3 bmp(vec3 n,vec3 vp,float h,float k){vec3 a=dFdx(vp),b=dFdy(vp);vec3 r1=cross(b,n),r2=cross(n,a);float d=dot(a,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-k*g);}\n`;
const patch = (m, key, f) => { if (m.userData.hd) return; m.userData.hd = 1; const o = m.onBeforeCompile; m.onBeforeCompile = (q, r) => { o?.call(m, q, r); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\n' + NO); f(q); }; m.customProgramCacheKey = () => 'hd' + key; m.needsUpdate = true; };
const rep = (q, k, a, b) => { if (!q[k].includes(a)) throw Error('hd: no ' + a); q[k] = q[k].replace(a, b); };
/** window mask comes from the metalness map; each box cell holds one ray-traced room */
export function rooms(m, lit) { lit = m.userData.lit ?? lit; const mir = m.userData.mirror ? 1 : 0; patch(m, 'room' + lit + mir, q => {
  rep(q, 'vertexShader', '#include <common>', '#include <common>\nvarying vec3 vL,vE;varying float vI;');
  rep(q, 'vertexShader', '#include <begin_vertex>', `#include <begin_vertex>\nvL=position;{mat4 w=modelMatrix;vI=modelMatrix[3].x*.37+modelMatrix[3].z*.11;\n#ifdef USE_INSTANCING\nw=modelMatrix*instanceMatrix;vI+=float(gl_InstanceID)*1.618;\n#endif\nvE=(inverse(w)*vec4(cameraPosition,1.)).xyz;}`);
  rep(q, 'fragmentShader', '#include <common>', '#include <common>\nvarying vec3 vL,vE;varying float vI;');
  rep(q, 'fragmentShader', '#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  {float id=floor(vI*64.+.5)/64.,k=smoothstep(.28,.52,metalnessFactor);float wv=.84+.3*H1(id+9.);diffuseColor.rgb*=mix(vec3(wv),vec3(.05),k);
  if(k>.01){vec3 b=vec3(1.5,1.55,1.5),d=normalize(vL-vE);d+=vec3(1e-4);vec3 tt=(sign(d)*b-vL)/d;float t=min(tt.x,min(tt.y,tt.z));vec3 p=vL+d*t;float side=abs(vL.x)>1.49?p.z:p.x,dep=clamp(t/3.4,0.,1.);
  float on=step(${(1 - lit).toFixed(2)},H1(id+3.));vec3 wall=mix(vec3(.62,.55,.45),vec3(.42,.52,.55),H1(id+5.));wall=mix(wall,vec3(.66,.42,.33),step(.8,H1(id+6.)));vec3 c=wall;
  if(tt.y<=t+1e-4)c=d.y>0.?vec3(.75)+on*vec3(5.,4.,2.6)*step(max(abs(p.x),abs(p.z)),.34):vec3(.2,.13,.08);
  else{float f=step(p.y,-.55+.55*H1(id+7.))*step(abs(side-.9*(H1(id+8.)-.5)),.42+.5*H1(id+11.));c=mix(c,vec3(.12,.08,.06)*(1.+H1(id+12.)*2.),f);float pic=step(abs(p.y-.45),.28)*step(abs(side+.5),.34);c=mix(c,.2+.6*vec3(H1(id+13.),H1(id+14.),H1(id+15.)),pic*(1.-f));}
  ${m.userData.lit ? 'if(tt.y>t+1e-4){float sd2=tt.x<tt.z?p.z:p.x;vec2 g=vec2(sd2*5.5,(p.y+1.55)*2.6);float sh=step(.13,fract(g.y));vec2 i=vec2(floor(g.x*(1.+step(.5,H2(vec2(floor(g.y),id))))),floor(g.y));float hh=.45+.5*H2(i+id);float bx=step(fract(g.y),hh)*step(.1,fract(g.x*(1.+step(.5,H2(vec2(floor(g.y),id))))));vec3 pc=.42+.3*cos(6.28*(H2(i+id*3.)+vec3(0.,.33,.62)));pc=mix(vec3(dot(pc,vec3(.33))),pc,.6)*(.6+.6*H2(i+7.));pc=mix(pc,vec3(.62,.58,.5),step(.6,H2(i+id+2.)));c=mix(vec3(.32,.2,.12),mix(vec3(.14,.1,.08),pc*.85,bx),sh)*step(p.y,.95)+wall*step(.95,p.y);}' : ''}
  c*=mix(vec3(.16,.19,.23)*(1.25-dep),vec3(1.5,1.12,.7)*(1.2-.45*dep),on);
  float u=abs(vL.x)>1.49?vL.z:vL.x,cu=step(.45,H1(id+17.))*${m.userData.lit ? '0.' : '1.'},w=.55+.8*H1(id+18.);float cm=cu*smoothstep(-.02,.02,abs(u)-w*.75);vec3 cc=.25+.6*vec3(H1(id+19.),H1(id+20.),H1(id+21.));cc*=.6+.4*sin(u*46.);float bl=step(.82,H1(id+22.))*${m.userData.lit ? '0.' : '1.'}*step(.15,vL.y);cc=mix(cc,vec3(.7,.66,.56)*(.7+.3*step(.3,fract(vL.y*14.))),bl);cm=max(cm,bl);c=mix(c,cc*(.3+on*.55),cm);
  totalEmissiveRadiance+=c*k*${mir ? '.3' : '.62'};metalnessFactor=mix(metalnessFactor,${mir ? '.8' : '0.'},k);${mir ? 'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.3,.45,.52),k);' : ''}roughnessFactor=mix(roughnessFactor,.07,k);normal=normalize(normal+k*.035*(vec3(H1(id+30.),H1(id+31.),H1(id+32.))-.5));}
  else{float g=F2(vec2(vL.x+vL.z,vL.y*.35)*2.3+id);diffuseColor.rgb*=.78+.42*g;float fa=clamp(length(vViewPosition)/45.,0.,1.);vec2 w2=vec2(vL.x+vL.z,vL.y);float run=smoothstep(.55,.8,F2(vec2(w2.x*5.+id*3.,w2.y*.5)))*smoothstep(-1.6,.4,-w2.y+.2);diffuseColor.rgb*=1.-.28*run;float pe=smoothstep(.66,.7,F2(w2*1.7+id*7.));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.33,.29)*(.7+.5*N2(w2*40.)),pe*.55*step(.5,H1(id+40.)));normal=bmp(normal,-vViewPosition,F2(w2*16.)*.5-pe*.5,.02*(1.-fa));}}`);
}); }
/** asphalt in world space. wet 0..1 sets how much of it is puddle */
export function asphalt(m, R, wet) { patch(m, 'road', q => { q.uniforms.tR = { value: null }; q.uniforms.mR = { value: new THREE.Matrix4() }; q.uniforms.wet = { value: wet }; m.userData.u = q.uniforms; if (R) { q.uniforms.tR.value = R.getRenderTarget().texture; q.uniforms.mR = R.material.uniforms.textureMatrix; }
  rep(q, 'vertexShader', '#include <common>', '#include <common>\nvarying vec3 vG;'); rep(q, 'vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\nvG=(modelMatrix*vec4(position,1.)).xyz;');
  rep(q, 'fragmentShader', '#include <common>', '#include <common>\nvarying vec3 vG;uniform sampler2D tR;uniform mat4 mR;uniform float wet;float pud,hA;');
  rep(q, 'fragmentShader', '#include <map_fragment>', `vec2 p=vG.xz;float far=clamp(length(vViewPosition)/38.,0.,1.);float big=F2(p*.16),mid=F2(p*.9+7.),gr=mix(N2(p*55.)*.6+N2(p*130.)*.4,.5,smoothstep(.1,.5,far));
  vec3 c=mix(vec3(.052,.054,.058),vec3(.115,.112,.106),mid*.55+big*.6);c*=.62+.78*gr;c+=vec3(.16,.15,.14)*smoothstep(.83,.95,N2(p*70.+3.))*(1.-far);
  vec2 cw=p+1.1*vec2(F2(p*.7),F2(p*.7+9.));float cr=1.-abs(2.*F2(cw*.55)-1.);float ck=smoothstep(.972,.992,cr)*smoothstep(.42,.6,F2(p*.13+4.));c*=1.-.72*ck;
  vec2 pc=floor(vec2((p.x+8.)/3.4,p.y/7.)),pf=fract(vec2((p.x+8.)/3.4,p.y/7.));float pt=step(.8,H2(pc+3.))*step(.12,pf.x)*step(pf.x,.82)*step(.2,pf.y)*step(pf.y,.66);c=mix(c,c*.52+.004,pt);
  float tr=exp(-pow((abs(abs(p.x)-2.7)-.78)*3.2,2.));c*=1.-.3*tr*(.5+mid);float oil=smoothstep(.62,.74,F2(vec2(p.x*.8,p.y*.45)+31.))*exp(-pow((abs(p.x)-2.7)*1.2,2.));c*=1.-.55*oil;
  pud=smoothstep(.60-.2*wet,.66-.17*wet,F2(p*vec2(.34,.2)+12.)+.05*mid)*step(.001,wet);c*=1.-.5*pud;c=mix(c,c*.72,wet*.5);hA=gr*.5-ck*1.6+mid*.3;diffuseColor.rgb=c;`);
  rep(q, 'fragmentShader', '#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.86-.3*wet-.2*tr*.5,.06,pud);'); rep(q, 'fragmentShader', '#include <metalnessmap_fragment>', 'float metalnessFactor=0.;');
  rep(q, 'fragmentShader', '#include <normal_fragment_maps>', 'normal=bmp(normal,-vViewPosition,hA,.011*(1.-pud)*(1.-far));');
  rep(q, 'fragmentShader', '#include <opaque_fragment>', `{vec4 rp=mR*vec4(vG,1.);vec2 ru=rp.xy/rp.w;vec3 vv=normalize(cameraPosition-vG);float fr=.03+.97*pow(1.-clamp(vv.y,0.,1.),5.);vec2 rip=(vec2(N2(vG.xz*9.),N2(vG.xz*9.+40.))-.5)*.006;
  vec3 rs=min(texture2D(tR,ru+rip).rgb,vec3(5.));vec3 rb=vec3(0.);for(int i=0;i<6;i++){float a=float(i)*2.4+H2(gl_FragCoord.xy)*6.28;rb+=min(texture2D(tR,ru+vec2(cos(a),sin(a)*2.4)*.011*sqrt(float(i)+.6)).rgb,vec3(4.));}rb/=6.;
  float a=pud*clamp(fr*1.5+.2,0.,.85),s=(1.-pud)*(.1+.5*wet)*fr*(.6+.6*gr);outgoingLight=mix(outgoingLight,rs*.92,a);outgoingLight=mix(outgoingLight,rb*.9,clamp(s,0.,.7));}
  #include <opaque_fragment>`);
}); }
export function person(m) { const n = m.name.toLowerCase(); if (/^(hair|eye|teeth|tongue)/.test(n) || !m.map) return; const skin = /skin|body|^(male|female)/.test(n); patch(m, skin ? 'skin' : 'cloth', q => { rep(q, 'fragmentShader', '#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${skin ? 'normal=bmp(normal,-vViewPosition,F2(vMapUv*420.),.0006);' : 'normal=bmp(normal,-vViewPosition,F2(vMapUv*vec2(26.,15.)+2.*F2(vMapUv*9.)),.016);'}`);
  rep(q, 'fragmentShader', '#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n{float fr=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);${skin ? 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.34,.2)*(.07+.3*fr);roughnessFactor=min(roughnessFactor,.52);' : 'totalEmissiveRadiance+=(diffuseColor.rgb*.5+.012)*fr;roughnessFactor=max(roughnessFactor,.6);'}}`); }); }
/** walk a finished scene and upgrade it. returns a hook to run before each render */
export function upgrade(s, { lit = .2, wet = .1 } = {}) {
  const roads = [], log = new Set(); s.scene.traverse(o => { for (const m of o.isMesh ? [o.material].flat() : []) { if (m.userData.facade) rooms(m, lit); else if (m.userData.road) { if (!roads.includes(o)) roads.push(o); } else if (o.isSkinnedMesh) { log.add(m.name); person(m); } } }); window.hdNames = [...log];
  if (!roads.length) return () => {};
  const w = s.r.domElement.width, h = s.r.domElement.height, R = new Reflector(new THREE.PlaneGeometry(1, 1), { textureWidth: w * .6 | 0, textureHeight: h * .6 | 0, clipBias: .003, multisample: 2 }); R.rotation.x = -Math.PI / 2; R.position.y = .01; R.updateMatrixWorld(true); R.getRenderTarget().texture.generateMipmaps = false;
  asphalt(roads[0].material, R, wet); return () => { s.scene.updateMatrixWorld(true); s.cam.updateMatrixWorld(true); roads.forEach(o => { o.visible = false; }); R.onBeforeRender(s.r, s.scene, s.cam); roads.forEach(o => { o.visible = true; }); };
}
