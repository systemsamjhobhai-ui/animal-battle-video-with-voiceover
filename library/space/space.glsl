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
 
#if SC==7
float run=smoothstep(.1,.0,ld)*0.;vec3 mud=mix(vec3(.20,.13,.07),vec3(.34,.23,.13),q);float fld=smoothstep(.42,.58,fb(n*6.+2.,5));c=mix(c,mix(mud,vec3(.05,.09,.10),fld),ld*.92);c=mix(c,vec3(.10,.12,.10),(1.-ld)*.55);
#endif
vec3 cw=n*3.2;
#if SC==7
cw=vec3(atan(n.x,n.z)*1.1,n.y*6.,2.);cw+=vec3(2.2*fb(vec3(cw.xy*.9,1.),5),1.9*fb(vec3(cw.xy*.9,7.),5),0.);
#endif
cw+=1.6*vec3(fb(cw+1.,4),fb(cw+5.,4)*.5,fb(cw+9.,4));float cl=smoothstep(.50,.74,fb(cw*vec3(1.,1.7,1.)*1.35,7)+.05*q2);
#if SC==7
cl=max(cl*1.1,smoothstep(.40,.66,fb(cw*vec3(1.,1.5,1.)*1.1+3.,7))*.95);cl=min(cl,1.);
#endif
float day=smoothstep(-.06,.28,nl);
 vec3 o=(c*max(nl,0.)*1.5+(1.-ld)*pow(max(dot(n,H),0.),90.)*vec3(1.,.85,.65)*1.1*(1.-cl))*day;o=mix(o,
#if SC==7
mix(vec3(.42,.28,.17),vec3(.95,.80,.62),smoothstep(.35,.75,fb(cw*2.3,6)))
#else
vec3(1.02,1.,.98)
#endif
*(max(nl,0.)*1.35+.01),cl*.88*day);
 float ci=pow(smoothstep(.52,.78,fb(n*40.,4)),2.)*smoothstep(.4,.62,fb(n*9.+4.,3));o+=ld*ci*vec3(1.,.62,.25)*1.6*(1.-smoothstep(-.16,.04,nl))*(1.-cl*.8);
 float f=pow(1.-max(dot(n,-v),0.),3.2);o+=vec3(.18,.45,1.)*f*1.1*smoothstep(-.25,.35,nl)+vec3(1.,.35,.12)*f*.4*exp(-pow(nl/.1,2.));return o;}
vec3 ringc(float r,out float a){a=0.;float g=fb(vec3(r*42.,1.,1.),5),g2=n3(vec3(r*190.,2.,2.));if(r>1.24&&r<1.53)a=.16+.22*g;if(r>1.53&&r<1.95)a=.72+.5*(g-.4);if(r>1.95&&r<2.03)a=.05;if(r>2.03&&r<2.27)a=.55+.25*(g-.5);a*=1.-.9*smoothstep(.006,.002,abs(r-2.214));a*=.82+.3*g2;a=clamp(a,0.,.97);return mix(vec3(.62,.50,.36),vec3(.95,.86,.70),g+.2*g2);}
// ---- scenes, u: x in -.5..+.5, y up
vec3 cam(vec2 u,float f){return normalize(vec3(u,-f));}
vec3 sEarth(vec2 u){vec3 d=cam(u,2.2),o=vec3(.06,.12,6.3),L=normalize(vec3(-.72,.42,.62));vec3 bg=stars(d,.03);float t=sph(o,d,1.);vec3 c=bg;float b=length(o-d*dot(o,d));vec3 cp=normalize(o-d*dot(o,d));if(t<0.)c+=vec3(.16,.42,1.)*exp(-(b-1.)*34.)*smoothstep(-.45,.5,dot(cp,L))*1.0;
 if(t>0.){vec3 n=o+d*t;n.yz=ro(-.30)*n.yz;vec3 l=L,v=d;l.yz=ro(-.30)*l.yz;v.yz=ro(-.30)*v.yz;float a=-1.36;n.xz=ro(a)*n.xz;l.xz=ro(a)*l.xz;v.xz=ro(a)*v.xz;c=earth(n,l,v);}
 vec3 mo=o-vec3(.66,2.02,-3.4);t=sph(mo,d,.27);if(t>0.){vec3 n=(mo+d*t)/.27;float m=smoothstep(.42,.6,fb(n*2.1+2.,5)),k=fb(n*14.,5);vec3 e=normalize(n+.35*(vec3(fb(n*18.,4),fb(n*18.+7.,4),fb(n*18.+3.,4))-.47));c=mix(vec3(.62,.60,.57),vec3(.25,.25,.26),m)*(.7+.6*k)*max(dot(e,L),0.)*1.3;}return c;}
vec3 sStop(vec2 u){vec3 d=cam(u,2.35),o=vec3(0.,-.10,5.6),L=normalize(vec3(-.55,.35,.85));vec3 c=stars(d,.03);float t=sph(o,d,1.);vec3 cp=normalize(o-d*dot(o,d));float b=length(o-d*dot(o,d));
#if SC==7
 vec3 ac=vec3(.95,.48,.20);
#else
 vec3 ac=vec3(.16,.42,1.);
#endif
 if(t<0.)c+=ac*exp(-(b-1.)*30.)*smoothstep(-.6,.5,dot(cp,L));
 if(t>0.){vec3 n=o+d*t;n.yz=ro(-.22)*n.yz;vec3 l=L,v=d;l.yz=ro(-.22)*l.yz;v.yz=ro(-.22)*v.yz;float a=-1.25;l.xz=ro(a)*l.xz;v.xz=ro(a)*v.xz;n.xz=ro(a)*n.xz;c=earth(n,l,v);
#if SC==7
 vec3 w=n*9.;float fl=pow(smoothstep(.66,.80,fb(w*2.2,5)),2.)*land(n);c+=vec3(1.6,.45,.08)*fl*1.4;c=mix(c,c*vec3(1.1,.9,.72),.6);
#endif
 }return c;}
vec3 sSaturn(vec2 u){u=ro(.36)*u;vec3 d=cam(u,2.5);float e=.33;vec3 o=vec3(0.,0.,12.6);d.yz=ro(e)*d.yz;o.yz=ro(e)*o.yz;vec3 L=normalize(vec3(-.62,.30,.85));vec3 c=stars(d,.03);const float ob=.902;vec3 sc=vec3(1.,1./ob,1.);vec3 O=o*sc,D=d*sc;float l=length(D),t=sph(O,D/l,1.)/l;
 if(t>0.){vec3 p=o+d*t,n=normalize(p*sc*sc),m=normalize(p*sc);float nl=max(dot(n,L),0.);vec3 s=pow(surf(5,m),vec3(1.7))*1.2;float k=-p.y/L.y;float sh=1.;if(k>0.){vec3 r=p+L*k;float a;ringc(length(r),a);sh=1.-a*.85;}c=s*(pow(nl,.8)*1.35*sh+.006);c+=vec3(.9,.75,.5)*.05*pow(1.-max(dot(n,-d),0.),3.)*nl;}
 float k=-o.y/d.y;if(k>0.&&(t<0.||k<t)){vec3 p=o+d*k;float a;vec3 r=ringc(length(p),a);vec3 P=p*sc,S=L*sc;float ls=length(S),b=dot(P,S/ls),q=dot(P,P)-b*b;float sh=(b<0.)?smoothstep(.975,1.01,sqrt(q)):1.;c=mix(c,r*1.08*sh+.002,a);}
 return c;}
vec3 sSun(vec2 u){vec2 p=(u-vec2(0.,-.02))/.36;float r=length(p),an=atan(p.y,p.x);vec3 c=stars(cam(u,1.5),.015)*.6;float st=fb(vec3(cos(an)*2.4,sin(an)*2.4,r*.35),5),s2=fb(vec3(cos(an)*9.,sin(an)*9.,r*.6),4);
 if(r>1.){float e=r-1.;c+=vec3(1.,.42,.10)*(exp(-e*4.2)*.55+exp(-e*22.)*1.5)*(.35+1.5*st*s2*1.5);float q=fb(vec3(p*5.5,1.)+2.*fb(vec3(p*4.,4.),4),6),w=smoothstep(.53,.70,fb(vec3(cos(an)*1.9+4.,sin(an)*1.9,1.),3));float arch=smoothstep(.50,.66,q)*smoothstep(.34*w+.02,.0,e);c+=vec3(1.,.20,.03)*arch*3.;}
 else{float z=sqrt(1.-r*r);vec3 n=vec3(p,z);n.xz=ro(.4)*n.xz;vec3 w=n*5.+1.4*vec3(fb(n*6.,5),fb(n*6.+4.,5),fb(n*6.+8.,5));float g=fb(w*1.7,6),f=1.-abs(2.*fb(n*15.+g*2.,5)-1.),b=fb(n*55.,3);float act=smoothstep(.52,.72,fb(n*2.7+6.,4))*smoothstep(.75,.3,abs(n.y));float i=.35+.75*g+.35*pow(f,6.)+.35*(b-.5);float sp=smoothstep(.66,.74,fb(n*6.5+13.,5))*smoothstep(.55,.25,abs(n.y));i*=1.-.85*sp;c=mix(vec3(.75,.10,.01),vec3(1.5,.62,.12),smoothstep(.35,1.05,i))*i*1.5;c+=vec3(1.6,1.1,.5)*act*pow(g+.25,4.)*1.8;c*=.45+.55*pow(z,.55);c+=vec3(1.,.35,.06)*pow(1.-z,3.)*.8;}return c;}
vec3 sGalaxy(vec2 u){u=ro(-.5)*(u-vec2(0.,.0));vec3 d=cam(u,1.5),o=vec3(0.,0.,4.1);d.yz=ro(.72)*d.yz;o.yz=ro(.72)*o.yz;vec3 c=stars(d,.05),S=vec3(0.);float T=1.;float t0=(.28-o.y)/d.y,t1=(-.28-o.y)/d.y;float a=max(min(t0,t1),0.),b=max(t0,t1),j=h1(vec3(u*917.,1.));const int N=70;float dt=(b-a)/float(N);
 for(int i=0;i<N;i++){vec3 p=o+d*(a+(float(i)+j)*dt);float r=length(p.xz);if(r>1.35)continue;float an=atan(p.z,p.x),ph=2.*an+6.6*log(r+.05),n=fb(p*vec3(7.,9.,7.)+2.,5),n2=fb(p*26.,4);ph+=(n-.5)*1.7;float arm=pow(.5+.5*cos(ph),3.2)+.35*pow(.5+.5*cos(ph+3.1),8.),dl=pow(.5+.5*cos(ph+.85),5.);float h=.022+.02*r,ver=exp(-abs(p.y)/h),env=exp(-r*2.)*smoothstep(1.35,.7,r);
  float bu=exp(-length(p*vec3(1.,1.5,1.))*12.);float ds=ver*env*(.10+2.9*arm*n*n*2.);vec3 col=mix(vec3(1.,.74,.45),vec3(.42,.62,1.25),smoothstep(.12,.55,r));S+=T*dt*(col*ds*13.+vec3(1.,.72,.42)*bu*22.);S+=T*dt*ver*arm*env*vec3(1.,.16,.34)*smoothstep(.56,.70,n2)*60.*smoothstep(.2,.35,r);S+=T*dt*ver*arm*env*vec3(.6,.8,1.4)*pow(smoothstep(.55,.85,n3(p*95.)),4.)*130.*smoothstep(.15,.3,r);
  T*=exp(-dt*exp(-abs(p.y)/.014)*(dl*n*1.7+.1*n2)*smoothstep(1.2,.5,r)*smoothstep(.05,.2,r)*75.);}
 return S+c*(.4+.6*T);}
vec3 sNebula(vec2 u){vec3 d=cam(u,1.62),o=vec3(0.,0.,3.2);vec3 c=stars(d,.05)*1.3,S=vec3(0.),lp=vec3(.28,.95,.1);float T=1.,j=h1(vec3(u*911.,3.));const int N=80;float dt=4./float(N);
 for(int i=0;i<N;i++){if(T<.02)break;float t=1.2+(float(i)+j)*dt;vec3 p=o+d*t;vec3 w=p+.35*vec3(fb(p*1.6+1.,4),fb(p*1.6+6.,4),fb(p*1.6+11.,4))-.16;float n=fb(w*2.3,6);
  float pil=1e9;for(int k=0;k<3;k++){float f=float(k);vec3 b=vec3(-.52+f*.50,0.,-.25+.3*mod(f,2.));float top=.72-f*.36,wd=.15-.02*f;float y=w.y;vec2 q=w.xz-b.xz-vec2(.10*sin(y*2.3+f*2.),0.);float rr=wd*(1.+.45*smoothstep(top,-1.3,y));pil=min(pil,max(length(q)-rr,y-top));}
  float den=smoothstep(.10,-.10,pil+(n-.5)*.62);float fl=smoothstep(-1.0,-1.9,w.y+(n-.5)*1.5);den=max(den,fl);vec3 l=lp-p;float ld=length(l);l/=ld;
  float gas=smoothstep(.40,.72,n)*.5;vec3 glow_=mix(vec3(.05,.34,.46),vec3(.60,.10,.13),smoothstep(.4,2.,ld+(n-.5)*1.3))*gas*1.15/(.35+ld*ld*.55);S+=T*glow_*dt*1.5;
  if(den>.01){float s=0.;for(int k=1;k<4;k++){vec3 q=p+l*.07*float(k);float m=fb(q*2.3,3),pp=1e9;for(int e=0;e<3;e++){float f=float(e);vec3 b=vec3(-.52+f*.50,0.,-.25+.3*mod(f,2.));float top=.72-f*.36;pp=min(pp,max(length(q.xz-b.xz-vec2(.10*sin(q.y*2.3+f*2.),0.))-(.15-.02*f)*(1.+.45*smoothstep(top,-1.3,q.y)),q.y-top));}s+=max(smoothstep(.10,-.10,pp+(m-.5)*.62),smoothstep(-1.0,-1.9,q.y+(m-.5)*1.5));}
   float li=exp(-s*1.35);vec3 k=mix(vec3(.05,.022,.02),vec3(1.15,.58,.26),li)*(.16+1.35*li)*(.55+.9*fb(w*9.,4));S+=T*den*dt*k*11.*(.35+.9/(.5+ld*ld));T*=exp(-den*dt*17.);}
  T*=exp(-gas*dt*.35);}
 vec3 pr=vec3(lp.xy,0.);vec2 q=u-lp.xy/(3.2-lp.z)*1.62;float r=length(q);S+=vec3(.75,.88,1.2)*(.00022/(r*r+.00004)+.0011*exp(-r*6.)*(1./(abs(q.x)+.004)*exp(-abs(q.y)*260.)+1./(abs(q.y)+.004)*exp(-abs(q.x)*260.))*1.1);return S+c*T;}
// planets: sizes relative to each other are true (Jupiter = .2315 of the image width)
vec3 ball(vec3 c,vec2 u,vec2 m,float r,int id,float tilt,float spin){vec2 p=(u-m)/r;vec3 L=normalize(vec3(-.35,.62,.85));if(id==5){vec3 P=vec3(ro(tilt)*p,0.);float e=.30,se=sin(e);float ry=p.x;vec2 q=ro(-tilt)*p;vec2 rp=vec2(q.x,q.y/se);float rr=length(rp),a;vec3 k=ringc(rr,a);if(length(q)<1.&&q.y>0.)a=0.;if(rr<2.28)c=mix(c,k*.95,a);}
 float l=length(p);float aa=smoothstep(1.,1.-1.6/(r*R.x),l);if(l<1.&&aa>0.){vec3 n=vec3(p,sqrt(1.-l*l)),b=n;b.xy=ro(-tilt)*b.xy;b.yz=ro(id==5?-.30:-.12)*b.yz;b.xz=ro(spin)*b.xz;vec3 s;if(id==2){vec3 q=L;q.xy=ro(-tilt)*q.xy;q.yz=ro(-.12)*q.yz;q.xz=ro(spin)*q.xz;vec3 v=vec3(0.,0.,-1.);v.yz=ro(-.12)*v.yz;v.xz=ro(spin)*v.xz;s=earth(b,q,v);}else s=pow(surf(id,b),vec3(1.75))*1.25*(pow(max(dot(n,L),0.),.85)*1.35+.015);
  bool fr=false;if(id==5){vec2 q=ro(-tilt)*p;vec2 rp=vec2(q.x,q.y/sin(.30));float a;vec3 k=ringc(length(rp),a);if(q.y<0.&&a>0.)s=mix(s,k*.95,a);}c=mix(c,s,aa);}return c;}
vec3 sPlanets(vec2 u){vec3 c=stars(cam(u,1.5),.03)*.8;float J=.2315,A=R.y/R.x;vec2 s=u-vec2(0.,A*.5+1.50);float r=length(s)/1.62;if(r<1.){float z=sqrt(1.-r*r),g=fb(vec3(s*9.,1.)+fb(vec3(s*7.,3.),4)*1.5,6);c=mix(vec3(.9,.2,.02),vec3(1.7,.85,.25),g*1.3)*(.6+z)*1.5;}else c+=vec3(1.,.45,.12)*(exp(-(r-1.)*16.)*.9+exp(-(r-1.)*80.));
 #define PY(y) (A*.5-(y)*A)
 c=ball(c,u,vec2(-.36,PY(.205)),J*.0349*1.,0,0.,0.);c=ball(c,u,vec2(-.14,PY(.205)),J*.0866,1,0.,1.);c=ball(c,u,vec2(.10,PY(.205)),J*.0911,2,-.41,-1.36);c=ball(c,u,vec2(.34,PY(.205)),J*.0485,3,-.44,.5);
 c=ball(c,u,vec2(0.,PY(.395)),J,4,-.05,0.);c=ball(c,u,vec2(0.,PY(.665)),J*.833,5,.32,0.);c=ball(c,u,vec2(-.25,PY(.868)),J*.363,6,1.5,0.);c=ball(c,u,vec2(.25,PY(.868)),J*.352,7,-.49,0.);return c;}
vec3 scene(vec2 f){vec2 u=(f-.5*R)/R.x;
#if SC==0
return sEarth(u);
#elif SC==1
return sSaturn(u);
#elif SC==2
return sSun(u);
#elif SC==3
return sGalaxy(u);
#elif SC==4
return sNebula(u);
#elif SC>=6
return sStop(u);
#else
return sPlanets(u);
#endif
}
void main(){vec3 c=vec3(0.);for(int i=0;i<AA*AA;i++)c+=min(max(scene(gl_FragCoord.xy+(vec2(float(i%AA),float(i/AA))+.5)/float(AA)-.5),0.),vec3(30.));c/=float(AA*AA);o0=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.);o1=vec4(pow(clamp(c/12.,0.,1.),vec3(1./2.2)),1.);}
