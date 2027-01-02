// node blackhole.mjs out.jpg [w h]   Ray-traced Schwarzschild black hole. Lengths are in units of the event-horizon radius.
import fs from 'fs'; import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
const [out, w = 1080, h = 1920] = process.argv.slice(2);
const FS = `#version 300 es
precision highp float; uniform vec2 R; uniform float ex; out vec4 o;
float h1(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n3(p);p=p*2.07+3.1;a*=.5;}return s;}
vec3 bb(float t){t/=100.;vec3 c;c.r=t<66.?1.:clamp(1.293*pow(t-60.,-.1332),0.,1.);c.g=t<66.?clamp(.39*log(t)-.632,0.,1.):clamp(1.13*pow(t-60.,-.0755),0.,1.);c.b=t>=66.?1.:(t<19.?0.:clamp(.543*log(t-10.)-1.196,0.,1.));return c*c;}
vec3 sky(vec3 d){vec3 c=vec3(0.);for(int k=0;k<3;k++){float s=90.*pow(1.9,float(k));vec3 p=d*s,i=floor(p);float r=h1(i+float(k)*31.);if(r>.955){vec3 q=vec3(h1(i+1.7),h1(i+5.3),h1(i+9.1))*.6+.2;float e=length(p-i-q),m=pow((r-.955)/.045,7.);c+=bb(mix(3200.,11000.,h1(i+2.2)))*exp(-e*e*90.)*(.12+2.6*m);}}
 vec3 ax=normalize(vec3(.5,.75,-.25));float b=exp(-pow(dot(d,ax)*3.1,2.)),n=fb(d*3.2+4.),m=fb(d*8.+1.);float du=smoothstep(.42,.72,fb(d*5.+11.));c+=b*(.25+n)*mix(vec3(.13,.07,.15),vec3(.06,.10,.22),m)*.55*(1.-.85*du);c+=b*b*pow(n,3.)*vec3(.55,.2,.25)*.35*(1.-du);return c;}
vec4 disk(vec3 p,vec3 v){float r=length(p.xz);if(r<3.||r>13.)return vec4(0.);
 float an=atan(p.z,p.x),sw=an+5.5*pow(r,-.5)*3.;vec3 q=vec3(cos(sw)*2.2,sin(sw)*2.2,r*2.4);float f=fb(q*vec3(1.,1.,1.5)),g2=fb(vec3(cos(sw)*.9,sin(sw)*.9,r*9.));
 float den=smoothstep(3.,3.5,r)*(1.-smoothstep(7.5,13.,r))*mix(.35,1.5,smoothstep(.25,.72,f*.6+g2*.4));
 float vel=sqrt(.5/(r-1.)),ga=1./sqrt(1.-vel*vel);vec3 t=normalize(vec3(-p.z,0.,p.x))*vel;float g=sqrt(1.-1./r)/(ga*(1.+dot(t,normalize(v))));
 float T=5200.*pow(3./r,.75)*pow(max(1.-sqrt(2.7/r),.02)*6.,.25);vec3 c=bb(clamp(T*g,1300.,14000.))*pow(3./r,1.9)*pow(g,3.)*2.6;return vec4(c*den,clamp(den*.9,0.,.96));}
vec3 trace(vec2 f){vec2 u=(f-.5*R)/R.x;float a=-.33;u=mat2(cos(a),sin(a),-sin(a),cos(a))*(u+vec2(0.,-.0));
 float el=.125;vec3 ro=23.*vec3(0.,sin(el),-cos(el)),F=normalize(-ro),X=normalize(cross(vec3(0,1,0),F)),Y=cross(F,X);vec3 v=normalize(F*.93+X*u.x+Y*u.y),p=ro;
 vec3 hv=cross(p,v);float h2=dot(hv,hv);vec3 C=vec3(0.);float T=1.;
 for(int i=0;i<700;i++){float r=length(p);if(r<1.005){return C;}if(r>26.&&dot(p,v)>0.)break;float dt=clamp(r*.045,.012,.6);if(abs(p.y)<.6&&r<14.)dt=min(dt,.06+abs(p.y)*.35);
  vec3 a1=-1.5*h2*p/pow(r,5.);vec3 vh=v+a1*dt*.5,q=p+vh*dt;float r2=length(q);vec3 v2=vh-1.5*h2*q/pow(r2,5.)*dt*.5;
  if(p.y*q.y<0.){float k=p.y/(p.y-q.y);vec4 d=disk(mix(p,q,k),vh);C+=T*d.rgb;T*=1.-d.a;if(T<.02)return C;}
  p=q;v=v2;}
 return C+T*sky(normalize(v));}
void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++)c+=min(trace(gl_FragCoord.xy+vec2(float(i&1),float(i>>1))*.5-.25),vec3(40.));o=vec4(pow(clamp(c*.25/ex,0.,1.),vec3(1./2.2)),1.);}`;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), run = async (ex, y0, y1) => { const p = await b.newPage(); p.setDefaultTimeout(0); const r = await p.evaluate(async ({ FS, w, h, ex, y0, y1 }) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('webgl2', { preserveDrawingBuffer: true }), P = g.createProgram(); for (const [t, s] of [[g.VERTEX_SHADER, '#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'], [g.FRAGMENT_SHADER, FS]]) { const q = g.createShader(t); g.shaderSource(q, s); g.compileShader(q); if (!g.getShaderParameter(q, g.COMPILE_STATUS)) return 'ERR ' + g.getShaderInfoLog(q); g.attachShader(P, q); } g.linkProgram(P); g.useProgram(P); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0); g.uniform2f(g.getUniformLocation(P, 'R'), w, h); g.uniform1f(g.getUniformLocation(P, 'ex'), ex); g.enable(g.SCISSOR_TEST);
  for (let y = y0; y < y1; y += 48) { g.scissor(0, y, w, Math.min(48, y1 - y)); g.drawArrays(g.TRIANGLES, 0, 3); g.finish(); await new Promise(r => setTimeout(r)); } return c.toDataURL('image/png'); }, { FS, w: +w, h: +h, ex, y0, y1 }); await p.close(); if (r.startsWith('ERR')) throw r; return Buffer.from(r.split(',')[1], 'base64'); };
const t = out.replace(/\.\w+$/, ''); fs.writeFileSync(t + '.lo.png', await run(1, 0, +h)); fs.writeFileSync(t + '.hi.png', await run(12, 0, +h)); await b.close();
