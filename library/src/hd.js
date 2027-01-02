// High-detail pass for the film: asphalt with cracks, patches and mirror puddles, rooms behind every window, cloth folds and skin glow.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
const NO = `float H1(float n){return fract(sin(n*12.9898)*43758.5453);}float H2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float N2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(H2(i),H2(i+vec2(1,0)),f.x),mix(H2(i+vec2(0,1)),H2(i+vec2(1,1)),f.x),f.y);}float F2(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*N2(p);p=p*2.07+5.3;a*=.5;}return s;}
vec3 bmp(vec3 n,vec3 vp,float h,float k){vec3 a=dFdx(vp),b=dFdy(vp);vec3 r1=cross(b,n),r2=cross(n,a);float d=dot(a,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2)*k;float m=length(g),l=abs(d)*.55;g*=m>l?l/m:1.;return normalize(abs(d)*n-g);}\n`;
const patch = (m, key, f) => { if (m.userData.hd) return; m.userData.hd = 1; const o = m.onBeforeCompile; m.onBeforeCompile = (q, r) => { o?.call(m, q, r); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\n' + NO); f(q); }; const k0 = m.name === 'skin' ? m.customProgramCacheKey() : ''; m.customProgramCacheKey = () => 'hd' + key + k0; m.needsUpdate = true; };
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
export function asphalt(m, R, wet) { const FR = m.userData.fresh ? '.0' : '1.'; patch(m, 'road' + FR, q => { q.uniforms.tR = { value: null }; q.uniforms.mR = { value: new THREE.Matrix4() }; q.uniforms.wet = { value: wet }; m.userData.u = q.uniforms; if (R) { q.uniforms.tR.value = R.getRenderTarget().texture; q.uniforms.mR = R.material.uniforms.textureMatrix; }
  rep(q, 'vertexShader', '#include <common>', '#include <common>\nvarying vec3 vG;'); rep(q, 'vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\nvG=(modelMatrix*vec4(position,1.)).xyz;');
  rep(q, 'fragmentShader', '#include <common>', '#include <common>\nvarying vec3 vG;uniform sampler2D tR;uniform mat4 mR;uniform float wet;float pud,hA,tr,seal,hole,pnt,man;');
  rep(q, 'fragmentShader', '#include <map_fragment>', `vec2 p=vG.xz;float ds=length(vViewPosition),far=clamp(ds/38.,0.,1.),ax=abs(p.x);float big=F2(p*.16),mid=F2(p*.9+7.),fine=smoothstep(.32,.04,far);
  // stones set in bitumen
  vec2 sp=p*46.,si=floor(sp);float sd=9.,sh=0.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 o=vec2(i,j);vec2 k=vec2(H2(si+o),H2(si+o+17.3));float e=length(o+k-fract(sp));if(e<sd){sd=e;sh=H2(si+o+5.1);}}float st=(1.-smoothstep(.28,.62,sd))*fine,gr=mix(.5,.25+.75*(1.-sd)*(.5+.5*sh),fine);
  vec3 c=mix(vec3(.046,.047,.051),vec3(.108,.104,.098),mid*.5+big*.65);c*=.72+.5*gr;c=mix(c,mix(vec3(.15,.145,.14),vec3(.085,.08,.082),sh)*(.7+.6*sh),st*.5);c+=vec3(.15)*step(.965,sh)*st;
  // wheel tracks polished, lane centre oily
  tr=exp(-pow((abs(ax-2.6)-.78)*2.6,2.));c*=1.-.24*tr*(.5+mid);float oil=exp(-pow((ax-2.6)*2.1,2.))*smoothstep(.35,.75,F2(vec2(p.x*1.3,p.y*.35)+31.));c*=1.-.5*oil;
  // utility cuts refilled with newer asphalt, sealed at the edge
  vec2 pc=floor(vec2((p.x+8.)/3.4,p.y/9.)),pf=(fract(vec2((p.x+8.)/3.4,p.y/9.))-.5)*vec2(3.4,9.)+.05*(vec2(N2(p*5.),N2(p*5.+9.))-.5);float ph=${FR}*step(.74,H2(pc+3.)),pb=max(abs(pf.x)-(.7+.6*H2(pc)),abs(pf.y)-(1.1+2.4*H2(pc+8.)));float pt=ph*smoothstep(.02,-.02,pb),seam=ph*smoothstep(.05,.02,abs(pb));c=mix(c,c*.55+.003,pt);
  // crack network, fine map cracking in tired areas, tar seal
  vec2 cw=p+1.1*vec2(F2(p*.7),F2(p*.7+9.));float cr=1.-abs(2.*F2(cw*.55)-1.),tired=smoothstep(.45,.62,F2(p*.13+4.));float ck=smoothstep(.975,.992,cr)*tired;
  vec2 ap=p*2.6+.6*vec2(F2(p*2.),F2(p*2.+4.)),ai=floor(ap);float d1=9.,d2=9.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 o=vec2(i,j);float e=length(o+vec2(H2(ai+o),H2(ai+o+3.7))-fract(ap));if(e<d1){d2=d1;d1=e;}else d2=min(d2,e);}float al=smoothstep(.05,.0,d2-d1)*smoothstep(.56,.68,F2(p*.3+50.))*(1.-pt)*smoothstep(.7,.15,far);ck=max(ck,al*.8)*${FR};
  float tar=smoothstep(.985,.993,1.-abs(2.*F2(p*vec2(.34,.2)+60.+.3*F2(p*1.5))-1.))*(1.-pt)*${FR};seal=max(tar,seam);c=mix(c,vec3(.012),seal*.85);
  // skid marks
  float sk=0.;for(int i=0;i<2;i++){float f=float(i),zc=mod(p.y+f*31.+9.,62.)-31.,u=zc/11.;float xs=(f<.5?-2.2:1.9)+1.1*u*u*(f<.5?1.:-1.)+.12*sin(zc*.6);float w=smoothstep(1.,.75,abs(u))*(.55+.45*N2(vec2(p.x*60.,p.y*.7)));sk=max(sk,w*max(smoothstep(.13,.07,abs(p.x-xs-.72)),smoothstep(.13,.07,abs(p.x-xs+.72))));}c*=1.-.62*${FR}*sk;
  // pot holes: broken rim, loose gravel floor
  vec2 hc=floor(p/vec2(3.1,11.)),hp=(fract(p/vec2(3.1,11.))-.5)*vec2(3.1,11.)-vec2(.5,3.)*(vec2(H2(hc+1.),H2(hc+2.))-.5);float hr=(.34+.42*H2(hc+6.))*step(.62,H2(hc+4.))*step(ax,4.5)*${FR},he=length(hp*vec2(1.,.72))+.22*(F2(p*3.3)-.5)*2.-hr;hole=hr>0.?smoothstep(.035,-.05,he):0.;float deep=hr>0.?smoothstep(.0,-.3,he):0.,rim=hr>0.?smoothstep(.1,.0,abs(he)):0.;float gv=N2(p*34.)*.6+N2(p*71.)*.4;c=mix(c,mix(vec3(.09,.075,.058),vec3(.2,.172,.135),gv)*(1.-.35*deep),hole);c*=1.-.45*rim*(1.-hole);ck*=1.-hole;
  c*=1.-.75*ck;
  // painted markings, worn by tyres
  float zz=mod(p.y+37.,46.)-23.,aa=.006+ds*.0011,wr=F2(p*3.4+20.)*.75+.35*N2(p*27.)+.14*tr;
  #define LN(d) smoothstep(aa,-aa,d)
  float pa=LN(max(ax-.075,abs(mod(p.y-99.5,5.)-2.5)-1.2))*step(4.6,abs(zz));pa=max(pa,LN(abs(ax-4.78)-.055)*step(2.2,abs(zz)));pa=max(pa,LN(max(max(abs(zz)-1.75,ax-4.55),abs(mod(p.x+.45,.9)-.45)-.235)));pa=max(pa,LN(max(abs(abs(zz)-3.)-.17,abs(ax-2.4)-2.15))*step(0.,-p.x*zz));
  {vec2 q=vec2(ax-2.5,(abs(zz)-11.5));float s2=step(0.,-p.x*zz);float a1=max(abs(q.x)-.075,abs(q.y-.35)-1.25),y=q.y+1.75;float a2=max(abs(q.x)-.42*clamp(y/.95,0.,1.),max(-y,y-.95));pa=max(pa,s2*max(LN(a1),LN(a2)));}
  pnt=pa*smoothstep(.86,.5,wr)*(1.-hole)*(1.-pt*.8)*(1.-.8*ck);vec3 pcx=mix(vec3(.6,.585,.54),vec3(.62,.42,.06),step(4.6,ax));c=mix(c,pcx*(.75+.35*mid)*(1.-.3*sk)*(.86+.25*gr),pnt*.93);
  // man-hole covers
  float mz=floor(p.y/17.),mx=(H1(mz+.3)>.5?1.:-1.)*(1.3+.9*H1(mz+.7));vec2 mp=vec2(p.x-mx,(fract(p.y/17.)-.5)*17.);float mr=length(mp);man=smoothstep(.37+aa,.37-aa,mr);float ring=smoothstep(.5,.46,mr)*(1.-man),mg=step(.5,fract(mp.x*11.))*step(.5,fract(mp.y*11.))*step(mr,.3)+smoothstep(.02,.0,abs(mr-.335));c=mix(c,vec3(.16,.155,.145)*(.7+.5*gr),ring);c=mix(c,mix(vec3(.05,.042,.036),vec3(.17,.15,.13),mg)*(.7+.6*mid),man);c*=1.-.8*smoothstep(.025,.0,abs(mr-.375));
  // concrete gutter with grates, dust drifting in from the kerb
  float gut=smoothstep(5.02,5.05,ax),jt=smoothstep(.02,.006,abs(fract(p.y/1.5)-.5)*1.5);vec3 gc=vec3(.24,.23,.21)*(.6+.6*F2(p*vec2(3.,1.2)))*(1.-.6*jt);float gz=mod(p.y,11.5)-5.75,ga=step(abs(gz),.4)*step(abs(ax-5.24),.18),gb=ga*step(.42,fract(gz*12.));gc=mix(gc,mix(vec3(.004),vec3(.1,.085,.07),gb),ga);c=mix(c,gc,gut);float du=smoothstep(3.6,5.4,ax)*smoothstep(.3,.75,F2(p*vec2(1.6,.7)+14.)+.25*smoothstep(4.6,5.4,ax))*(1.-ga);c=mix(c,vec3(.25,.2,.145)*(.75+.5*N2(p*50.)),du*.62*(1.-.5*wet));
  pud=${FR}*(max(smoothstep(.655-.17*wet,.70-.15*wet,F2(p*vec2(.52,.3)+12.)+.05*(mid-.5)+.05*tr*wet),deep*.95)*step(.001,wet)*(1.-.9*pnt*(1.-wet)));float edge=pud*(1.-pud)*4.;c*=1.-.5*pud;c*=1.-.55*edge;c=mix(c,c*.7,wet*.5);hA=(gr*.2+st*.14)*(1.-pnt*.45)-ck*.9-hole*(2.6-gv*.9)+pnt*.18+seal*.3+pt*.15+man*(mg*.6-.2)-jt*gut;diffuseColor.rgb=c;`);
  rep(q, 'fragmentShader', '#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(.88-.3*wet-.16*tr-.1*pnt,.5,max(oil*.3,man*.6)),.05,smoothstep(.2,.42,pud));'); rep(q, 'fragmentShader', '#include <metalnessmap_fragment>', 'float metalnessFactor=.7*man*(1.-pud);');
  rep(q, 'fragmentShader', '#include <normal_fragment_maps>', 'normal=bmp(normal,-vViewPosition,hA,.013*(1.-smoothstep(0.,.3,pud))*(1.-far));');
  rep(q, 'fragmentShader', '#include <opaque_fragment>', `{vec4 rp=mR*vec4(vG,1.);vec2 ru=rp.xy/rp.w;vec3 vv=normalize(cameraPosition-vG);float fr=.03+.97*pow(1.-clamp(vv.y,0.,1.),5.);vec2 rip=(vec2(N2(vG.xz*9.),N2(vG.xz*9.+40.))-.5)*.006;
  vec3 rs=min(texture2D(tR,ru+rip).rgb,vec3(5.));vec3 rb=vec3(0.);for(int i=0;i<6;i++){float a=float(i)*2.4+H2(gl_FragCoord.xy)*6.28;rb+=min(texture2D(tR,ru+vec2(cos(a),sin(a)*2.4)*.011*sqrt(float(i)+.6)).rgb,vec3(4.));}rb/=6.;
  float a=pud*clamp(fr*1.5+.2,0.,.85),s=(1.-pud)*(.1+.5*wet)*fr*(.6+.6*gr);outgoingLight=mix(outgoingLight,rs*.92,a);outgoingLight=mix(outgoingLight,rb*.9,clamp(s,0.,.7));}
  #include <opaque_fragment>`);
}); }
export function person(m) { const n = m.name.toLowerCase(); if (/^(hair|eye|teeth|tongue|vest|kurta|churidar|jacket|placket|seam|button|hanky|pocket)/.test(n) || !m.map) return; const skin = /skin|body|^(male|female)/.test(n); patch(m, skin ? 'skin' : 'cloth', q => { rep(q, 'fragmentShader', '#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${skin ? 'normal=bmp(normal,-vViewPosition,F2(vMapUv*420.),.0006);' : 'normal=bmp(normal,-vViewPosition,F2(vMapUv*vec2(26.,15.)+2.*F2(vMapUv*9.)),.016);'}`);
  rep(q, 'fragmentShader', '#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n{float fr=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);${skin ? 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.34,.2)*(.07+.3*fr);roughnessFactor=min(roughnessFactor,.52);' : 'totalEmissiveRadiance+=(diffuseColor.rgb*.5+.012)*fr;roughnessFactor=max(roughnessFactor,.6);'}}`); }); }
/** pavement tiles with a tactile strip, and chipped kerb paint */
export function paving(m, kerb) { patch(m, 'pave' + !!kerb, q => {
  rep(q, 'vertexShader', '#include <common>', '#include <common>\nvarying vec3 vG,vO;'); rep(q, 'vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\nvG=(modelMatrix*vec4(position,1.)).xyz;vO=normal;'); rep(q, 'fragmentShader', '#include <common>', '#include <common>\nvarying vec3 vG,vO;float hP;');
  rep(q, 'fragmentShader', '#include <map_fragment>', kerb ? `#include <map_fragment>
  {vec2 p=vec2(vG.z,vG.y*1.4+abs(vG.x));float ch=smoothstep(.56,.6,F2(p*3.2)+.16*N2(p*19.)),rb=smoothstep(.16,.0,vG.y);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.3,.285,.26)*(.7+.5*N2(p*40.)),ch);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.09,.075,.06),rb*.6*F2(p*4.));float tb=exp(-pow(abs(fract(vG.z*1.3)-.5)*9.,2.))*step(.7,H1(floor(vG.z*1.3)));diffuseColor.rgb*=1.-.6*tb*step(abs(vO.y),.5);hP=F2(p*9.)*.5-ch*.5;}` : `#include <map_fragment>
  {vec2 p=vG.xz;float ds=length(vViewPosition),fd=smoothstep(34.,6.,ds),ax=abs(p.x);vec2 t=p/vec2(.3,.6);t.y+=.5*mod(floor(t.x),2.);vec2 i=floor(t),f=fract(t);float a=H2(i);vec2 e=min(f,1.-f)*vec2(.3,.6);float jn=smoothstep(.012,.004,min(e.x,e.y))*fd;
  vec3 c=mix(vec3(.3,.275,.24),vec3(.36,.345,.32),a);c=mix(c,vec3(.33,.19,.14),step(.74,H2(i+40.))*.75);c*=.72+.55*F2(p*1.3)+.12*(N2(p*60.)-.5)*fd;float brk=step(.9,H2(i+7.))*smoothstep(.03,.0,abs(f.x-f.y*.7-.2+.2*F2(p*9.)))*fd;
  float ta=smoothstep(.01,-.01,abs(ax-6.35)-.2);vec2 b=fract(p/.1)-.5;float db=smoothstep(.34,.24,length(b))*ta;c=mix(c,vec3(.55,.37,.05)*(.7+.4*F2(p*4.))*(1.+.25*db*fd),ta*(.8+.2*a));jn*=1.-ta;
  c*=1.-.6*jn;c*=1.-.6*brk;float spot=smoothstep(.1,.06,length(fract(p*1.7)-.2-.6*vec2(H2(floor(p*1.7)),H2(floor(p*1.7)+9.))))*step(.6,H2(floor(p*1.7)+3.));c*=1.-.5*spot*fd;float stn=smoothstep(.55,.75,F2(p*.8+70.));c*=1.-.35*stn;float moss=jn*smoothstep(.5,.7,F2(p*.9+5.));c=mix(c,vec3(.07,.1,.03),moss*.8);
  hP=(a*.5-jn*1.4-brk+db*fd*1.1+.25*N2(p*70.)*fd);diffuseColor.rgb=c;}`);
  rep(q, 'fragmentShader', '#include <normal_fragment_maps>', `normal=bmp(normal,-vViewPosition,hP,${kerb ? '.02' : '.01'}*smoothstep(32.,5.,length(vViewPosition)));`);
}); }
/** walk a finished scene and upgrade it. returns a hook to run before each render */
export function upgrade(s, { lit = .2, wet = .1 } = {}) {
  const roads = [], log = new Set(); s.scene.traverse(o => { for (const m of o.isMesh ? [o.material].flat() : []) { if (m.userData.facade) rooms(m, lit); else if (m.userData.pave) paving(m); else if (m.userData.kerb) paving(m, 1); else if (m.userData.road) { if (!roads.includes(o)) roads.push(o); } else if (o.isSkinnedMesh) { log.add(m.name); person(m); } } }); window.hdNames = [...log]; s.scene.traverse(o => { if (o.userData.dash) o.visible = false; });
  if (!roads.length) return () => {};
  const w = s.r.domElement.width, h = s.r.domElement.height, R = new Reflector(new THREE.PlaneGeometry(1, 1), { textureWidth: w * .6 | 0, textureHeight: h * .6 | 0, clipBias: .003, multisample: 2 }); R.rotation.x = -Math.PI / 2; R.position.y = .01; R.updateMatrixWorld(true); R.getRenderTarget().texture.generateMipmaps = false;
  asphalt(roads[0].material, R, wet); return () => { s.scene.updateMatrixWorld(true); s.cam.updateMatrixWorld(true); roads.forEach(o => { o.visible = false; }); R.onBeforeRender(s.r, s.scene, s.cam); roads.forEach(o => { o.visible = true; }); };
}
