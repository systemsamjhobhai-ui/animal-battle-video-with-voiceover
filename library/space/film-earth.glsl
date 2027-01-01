uniform vec2 R;uniform sampler2D tx;uniform vec4 uE;uniform vec4 uC;uniform float uM,uS,uMix,uA,uB;vec3 CN;
float h1(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p,int o){float a=.5,s=0.;for(int i=0;i<o;i++){s+=a*n3(p);p=mat3(0.,.8,.6,-.8,.36,-.48,-.6,-.48,.64)*p*2.04+3.1;a*=.5;}return s;}
vec3 bb(float t){t/=100.;vec3 c;c.r=t<66.?1.:clamp(1.293*pow(t-60.,-.1332),0.,1.);c.g=t<66.?clamp(.39*log(t)-.632,0.,1.):clamp(1.13*pow(t-60.,-.0755),0.,1.);c.b=t>=66.?1.:(t<19.?0.:clamp(.543*log(t-10.)-1.196,0.,1.));return c*c;}
vec3 stars(vec3 d,float dens){vec3 c=vec3(0.);for(int k=0;k<3;k++){float s=70.*pow(1.9,float(k));vec3 p=d*s,i=floor(p);float r=h1(i+float(k)*31.),t=1.-dens;if(r>t){vec3 q=vec3(h1(i+1.7),h1(i+5.3),h1(i+9.1))*.6+.2;float e=length(p-i-q),m=pow((r-t)/dens,7.);c+=bb(mix(3200.,11000.,h1(i+2.2)))*exp(-e*e*80.)*(.1+2.4*m);}}return c;}
mat2 ro(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float sph(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;return h<0.?-1.:-b-sqrt(h);}
// ---- planet surfaces: n = body-fixed normal (y = pole)
float land(vec3 n){return texture(tx,vec2(atan(n.x,n.z)/6.28318+.5,.5-asin(clamp(n.y,-1.,1.))/3.14159)).r;}
vec3 bands(vec3 n,vec3 a,vec3 b,vec3 c,float f,float t){float w=fb(n*vec3(3.,9.,3.)+1.,5)-.5,l=n.y*f+w*t,k=fb(vec3(l*2.2,3.,7.),4);vec3 q=mix(a,b,smoothstep(.3,.62,k));return mix(q,c,smoothstep(.52,.75,fb(vec3(l*4.,9.,1.),3)));}
vec3 surf(int id,vec3 n){
 if(id==0){float q=fb(n*5.,6),z=fb(n*22.,4);return mix(vec3(.16,.14,.13),vec3(.46,.42,.38),q*.7+z*.4);}
 if(id==1)return mix(vec3(.62,.42,.18),vec3(.95,.82,.55),smoothstep(.25,.7,fb(n*vec3(2.,5.,2.)+fb(n*3.,4)*1.5,5)));
 if(id==3){float q=fb(n*2.6+3.,6);vec3 c=mix(vec3(.30,.11,.05),vec3(.78,.36,.16),smoothstep(.3,.62,q));c*=.8+.4*fb(n*16.,4);return mix(c,vec3(.95),smoothstep(.9,.95,abs(n.y)+.06*q));}
 if(id==4){vec3 c=bands(n,vec3(.80,.62,.44),vec3(.93,.85,.72),vec3(.55,.30,.17),7.,.55);vec3 s=normalize(vec3(.38,-.37,.85));vec3 d=n-s;float e=length(d*vec3(1.,1.75,1.));float sw=fb(vec3(ro(e*26.)*d.xy*16.,2.),4);return mix(c,mix(vec3(.72,.20,.09),vec3(.9,.45,.28),sw),smoothstep(.27,.2,e));}
 if(id==5)return bands(n,vec3(.80,.66,.42),vec3(.93,.84,.62),vec3(.68,.53,.32),5.,.14);
 if(id==6)return mix(vec3(.48,.76,.80),vec3(.66,.88,.90),smoothstep(-.3,1.,n.y)+.1*fb(n*vec3(1.,7.,1.),3));
 vec3 c=mix(vec3(.10,.24,.70),vec3(.22,.45,.92),fb(n*vec3(2.,9.,2.),4));float w=fb(n*vec3(5.,26.,5.)+2.,5);return mix(c,vec3(.9),smoothstep(.60,.74,w)*.6);}
vec3 earth(vec3 n,vec3 L,vec3 v){float nl=dot(n,L),ld=land(n),lat=abs(n.y),q=fb(n*9.,6),q2=fb(n*34.,4);
 float lon=atan(n.x,n.z)*57.3,la=asin(n.y)*57.3;float dry=exp(-pow((la-24.)/9.,2.))*smoothstep(78.,62.,lon)*smoothstep(-22.,-10.,lon)+exp(-pow((la+25.)/8.,2.))*smoothstep(112.,122.,lon)+exp(-pow((la-41.)/6.,2.))*smoothstep(72.,80.,lon)*smoothstep(115.,106.,lon)+.8*exp(-pow((la-33.)/4.,2.))*smoothstep(76.,80.,lon)*smoothstep(102.,96.,lon);
 vec3 g=mix(vec3(.045,.10,.025),vec3(.16,.19,.06),smoothstep(.35,.65,q));g=mix(g,mix(vec3(.50,.34,.17),vec3(.68,.52,.31),q),clamp(dry*1.1+(q-.5)*.6,0.,1.));g=mix(g,vec3(.20,.19,.12),smoothstep(.72,.85,lat));g*=.75+.5*q2;
 float him=exp(-pow((la-(33.-(lon-76.)*.38+6.*(smoothstep(84.,92.,lon)*.9)))/2.2,2.))*smoothstep(70.,74.,lon)*smoothstep(99.,95.,lon);g=mix(g,vec3(.85),clamp(him*smoothstep(.42,.6,q2)*1.1,0.,1.));g=mix(g,vec3(.9),smoothstep(.91,.95,lat+.04*q));
 vec3 oc=mix(vec3(.006,.035,.10),vec3(.012,.07,.14),q);vec3 H=normalize(L-v);vec3 c=mix(oc,g,ld);c=mix(c,vec3(.88,.92,.96),smoothstep(.955,.975,lat+.03*q));
 

vec3 cw=CN*3.2;

cw+=1.6*vec3(fb(cw+1.,4),fb(cw+5.,4)*.5,fb(cw+9.,4));float cl=smoothstep(.50,.74,fb(cw*vec3(1.,1.7,1.)*1.35,7)+.05*q2);

float day=smoothstep(-.06,.28,nl);
 vec3 o=(c*max(nl,0.)*1.5+(1.-ld)*pow(max(dot(n,H),0.),26.)*vec3(1.,.85,.65)*.16*(1.-cl))*day;o=mix(o,
vec3(1.02,1.,.98)
*(max(nl,0.)*1.35+.01),cl*.88*day);
 float ci=pow(smoothstep(.52,.78,fb(n*40.,4)),2.)*smoothstep(.4,.62,fb(n*9.+4.,3));o+=ld*ci*vec3(1.,.62,.25)*1.6*(1.-smoothstep(-.16,.04,nl))*(1.-cl*.8);
 float f=pow(1.-max(dot(n,-v),0.),3.2);o+=vec3(.18,.45,1.)*f*1.1*smoothstep(-.25,.35,nl)+vec3(1.,.35,.12)*f*.4*exp(-pow(nl/.1,2.));return o;}
vec3 earthR(vec3 n,vec3 L,vec3 v){float nl=dot(n,L),ld=land(n),lat=abs(n.y),q=fb(n*9.,6),q2=fb(n*34.,4);
 float lon=atan(n.x,n.z)*57.3,la=asin(n.y)*57.3;float dry=exp(-pow((la-24.)/9.,2.))*smoothstep(78.,62.,lon)*smoothstep(-22.,-10.,lon)+exp(-pow((la+25.)/8.,2.))*smoothstep(112.,122.,lon)+exp(-pow((la-41.)/6.,2.))*smoothstep(72.,80.,lon)*smoothstep(115.,106.,lon)+.8*exp(-pow((la-33.)/4.,2.))*smoothstep(76.,80.,lon)*smoothstep(102.,96.,lon);
 vec3 g=mix(vec3(.045,.10,.025),vec3(.16,.19,.06),smoothstep(.35,.65,q));g=mix(g,mix(vec3(.50,.34,.17),vec3(.68,.52,.31),q),clamp(dry*1.1+(q-.5)*.6,0.,1.));g=mix(g,vec3(.20,.19,.12),smoothstep(.72,.85,lat));g*=.75+.5*q2;
 float him=exp(-pow((la-(33.-(lon-76.)*.38+6.*(smoothstep(84.,92.,lon)*.9)))/2.2,2.))*smoothstep(70.,74.,lon)*smoothstep(99.,95.,lon);g=mix(g,vec3(.85),clamp(him*smoothstep(.42,.6,q2)*1.1,0.,1.));g=mix(g,vec3(.9),smoothstep(.91,.95,lat+.04*q));
 vec3 oc=mix(vec3(.006,.035,.10),vec3(.012,.07,.14),q);vec3 H=normalize(L-v);vec3 c=mix(oc,g,ld);c=mix(c,vec3(.88,.92,.96),smoothstep(.955,.975,lat+.03*q));
 
float run=smoothstep(.1,.0,ld)*0.;vec3 mud=mix(vec3(.20,.13,.07),vec3(.34,.23,.13),q);float fld=smoothstep(.42,.58,fb(n*6.+2.,5));c=mix(c,mix(mud,vec3(.05,.09,.10),fld),ld*.92*uM);c=mix(c,vec3(.10,.12,.10),(1.-ld)*.55*uM);
vec3 cw=CN*3.2;
cw=vec3(atan(CN.x,CN.z)*1.1,CN.y*6.,2.);cw+=vec3(2.2*fb(vec3(cw.xy*.9,1.),5),1.9*fb(vec3(cw.xy*.9,7.),5),0.);
cw+=1.6*vec3(fb(cw+1.,4),fb(cw+5.,4)*.5,fb(cw+9.,4));float cl=smoothstep(.50,.74,fb(cw*vec3(1.,1.7,1.)*1.35,7)+.05*q2);
cl=max(cl*1.1,smoothstep(.40,.66,fb(cw*vec3(1.,1.5,1.)*1.1+3.,7))*.95);cl=min(cl,1.);
float day=smoothstep(-.06,.28,nl);
 vec3 o=(c*max(nl,0.)*1.5+(1.-ld)*pow(max(dot(n,H),0.),26.)*vec3(1.,.85,.65)*.16*(1.-cl))*day;o=mix(o,
mix(mix(vec3(.55,.60,.66),vec3(.42,.28,.17),uS),mix(vec3(1.02,1.,.98),vec3(.95,.80,.62),uS),smoothstep(.35,.75,fb(cw*2.3,6)))
*(max(nl,0.)*1.35+.01),cl*.88*day);
 float ci=pow(smoothstep(.52,.78,fb(n*40.,4)),2.)*smoothstep(.4,.62,fb(n*9.+4.,3));o+=ld*ci*vec3(1.,.62,.25)*1.6*(1.-smoothstep(-.16,.04,nl))*(1.-cl*.8);
 float f=pow(1.-max(dot(n,-v),0.),3.2);o+=vec3(.18,.45,1.)*f*1.1*smoothstep(-.25,.35,nl)+vec3(1.,.35,.12)*f*.4*exp(-pow(nl/.1,2.));return o;}

// uE: land spin, cloud spin, spin speed per shutter, cloud speed per shutter. uC: centre x, y, distance, focal. uMix: ruined sweep 0..1. uA: arrow length 0..1. uB: tilt
vec3 film(vec2 u,float sh){vec3 d=normalize(vec3(u,-uC.w)),o=vec3(uC.xy,uC.z),L=normalize(vec3(-.55,.35,.85));vec3 c=stars(d,.03);float t=sph(o,d,1.);vec3 cp=normalize(o-d*dot(o,d));float b=length(o-d*dot(o,d));
 if(t<0.)c+=mix(vec3(.16,.42,1.),vec3(.95,.48,.20),uMix*uS)*exp(-(b-1.)*30.)*smoothstep(-.6,.5,dot(cp,L));
 else{vec3 n=o+d*t,l=L,v=d;n.yz=ro(-uB)*n.yz;l.yz=ro(-uB)*l.yz;v.yz=ro(-uB)*v.yz;vec3 m=n;float a=uE.x+uE.z*sh,a2=uE.y+uE.w*sh;CN=n;CN.xz=ro(a2)*CN.xz;n.xz=ro(a)*n.xz;l.xz=ro(a)*l.xz;v.xz=ro(a)*v.xz;
  float w=uMix<=0.?0.:smoothstep(-.18,.18,uMix*2.7-1.35-m.x+.22*(fb(m*4.,3)-.5));if(w<1.)c=earth(n,l,v);if(w>0.){vec3 r=earthR(n,l,v);float fl=pow(smoothstep(.66,.80,fb(n*19.8,5)),2.)*land(n);r+=vec3(1.6,.45,.08)*fl*1.4*uM;c=mix(c,r,w);c+=vec3(1.5,.6,.15)*w*(1.-w)*1.6*uM;}}
 if(uA>0.){float q=sph(o,d,1.09);if(q>0.){vec3 p=(o+d*q)/1.09;p.yz=ro(-uB)*p.yz;float lo=atan(p.x,p.z),e=mix(-1.25,1.05,uA),hd=e-lo;float w=hd>.26?.055:.13*clamp(hd/.26,0.,1.);if(lo>-1.25&&lo<e&&abs(p.y)<w&&p.z>0.)c=vec3(1.1,.72,.03)*(.55+.6*max(dot(p,vec3(-.3,.5,.8)),0.));else if(lo>-1.28&&lo<e+.03&&abs(p.y)<w+.014&&p.z>0.)c*=.25;}}
 return c;}
void main(){vec2 f=gl_FragCoord.xy;float j=h1(vec3(f,1.));vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 k=f+(vec2(float(i%2),float(i/2))+.5)/2.-.5;c+=min(max(film((k-.5*R)/R.x,(float(i)+j)/4.),0.),vec3(20.));}gl_FragColor=vec4(c/4.,1.);}