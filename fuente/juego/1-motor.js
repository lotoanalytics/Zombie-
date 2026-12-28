'use strict';
/* ===== 1. MOTOR: matemática, texturas, mallas, luces y sombras ===== */
const PI=Math.PI,TAU=PI*2,$=i=>document.getElementById(i);
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,sst=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const hyp=Math.hypot,angD=(a,b)=>{let d=(b-a)%TAU;if(d>PI)d-=TAU;if(d<-PI)d+=TAU;return d};
function RNG(s){s=s>>>0||1;const f=()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
  f.r=(a,b)=>a+f()*(b-a);f.i=(a,b)=>Math.floor(a+f()*(b-a+1));f.p=a=>a[Math.floor(f()*a.length)];return f}
const R=Math.random,rr=(a,b)=>a+R()*(b-a);

/* matrices 4x4 por columnas */
const M4={
  mul(o,a,b){const r=M4._t;for(let c=0;c<4;c++)for(let i=0;i<4;i++)r[c*4+i]=a[i]*b[c*4]+a[4+i]*b[c*4+1]+a[8+i]*b[c*4+2]+a[12+i]*b[c*4+3];o.set(r);return o},
  _t:new Float32Array(16),
  id(){return new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1])},
  trs(o,x,y,z,ry=0,rx=0,rz=0,s=1){const a=Math.sin(ry),b=Math.cos(ry),c=Math.sin(rx),d=Math.cos(rx),e=Math.sin(rz),f=Math.cos(rz);
    o[0]=(b*f+a*c*e)*s;o[1]=d*e*s;o[2]=(-a*f+b*c*e)*s;o[3]=0;o[4]=(-b*e+a*c*f)*s;o[5]=d*f*s;o[6]=(a*e+b*c*f)*s;o[7]=0;
    o[8]=a*d*s;o[9]=-c*s;o[10]=b*d*s;o[11]=0;o[12]=x;o[13]=y;o[14]=z;o[15]=1;return o},
  persp(f,a,n,r){const t=1/Math.tan(f/2),k=1/(n-r);return new Float32Array([t/a,0,0,0,0,t,0,0,0,0,(r+n)*k,-1,0,0,2*r*n*k,0])},
  ortho(w,h,n,f){return new Float32Array([1/w,0,0,0,0,1/h,0,0,0,0,-2/(f-n),0,0,0,-(f+n)/(f-n),1])},
  look(e,c,u){let z=[e[0]-c[0],e[1]-c[1],e[2]-c[2]],l=hyp(...z);z=z.map(v=>v/l);
    let x=[u[1]*z[2]-u[2]*z[1],u[2]*z[0]-u[0]*z[2],u[0]*z[1]-u[1]*z[0]];l=hyp(...x);x=x.map(v=>v/l);
    const y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]],d=(a)=>-(a[0]*e[0]+a[1]*e[1]+a[2]*e[2]);
    return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,d(x),d(y),d(z),1])}
};
const s2l=v=>v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);
const _hc=new Map();
function hex(c){if(Array.isArray(c))return c;let r=_hc.get(c);if(!r){const n=parseInt(c.length===4?c[1]+c[1]+c[2]+c[2]+c[3]+c[3]:c.slice(1,7),16);r=[s2l((n>>16)/255),s2l((n>>8&255)/255),s2l((n&255)/255)];_hc.set(c,r)}return r}

/* capas de textura */
const L={liso:0,hormigon:1,zinc:2,madera:3,ladrillo:4,tela:5,solar:6,estuco:7,pasto:8,tierra:9,asfalto:10,chapa:11,hoja:12,vidrio:13,letra:14};
const TS=[.25,.25,.25,.25,.25,.9,.5,.25,.25,.25,.25,.3,.4,.25,.25];

class MB{ // constructor de mallas
  constructor(){this.v=[];this.T=M4.id();this.st=[];this.rnd=RNG(7);this.ex=0;this.k=1}
  push(x,y,z,ry,rx,rz,s){this.st.push(this.T);this.T=M4.mul(new Float32Array(16),this.T,M4.trs(new Float32Array(16),x,y,z,ry,rx,rz,s));return this}
  pop(){this.T=this.st.pop();return this}
  vt(x,y,z,nx,ny,nz,c,u,v,l,ex){const T=this.T;let a=T[0]*nx+T[4]*ny+T[8]*nz,b=T[1]*nx+T[5]*ny+T[9]*nz,d=T[2]*nx+T[6]*ny+T[10]*nz;const q=hyp(a,b,d)||1;
    this.v.push(T[0]*x+T[4]*y+T[8]*z+T[12],T[1]*x+T[5]*y+T[9]*z+T[13],T[2]*x+T[6]*y+T[10]*z+T[14],a/q,b/q,d/q,c[0]*this.k,c[1]*this.k,c[2]*this.k,u,v,l,ex)}
  quad(p,c,l,us,o={}){c=hex(c);const[a,b,d,e]=p,ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=e[0]-a[0],vy=e[1]-a[1],vz=e[2]-a[2];
    let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,q=hyp(nx,ny,nz)||1;nx/=q;ny/=q;nz/=q;
    const s=o.us||TS[l],W=hyp(ux,uy,uz)*s,H=hyp(vx,vy,vz)*s,ou=us?0:this.rnd(),ov=us?0:this.rnd(),ex=o.ex??this.ex;
    const U=us||(o.rot?[[ou,ov],[ou,ov+W],[ou+H,ov+W],[ou+H,ov]]:[[ou,ov],[ou+W,ov],[ou+W,ov+H],[ou,ov+H]]);
    for(const i of[0,1,2,0,2,3])this.vt(p[i][0],p[i][1],p[i][2],nx,ny,nz,c,U[i][0],U[i][1],l,ex);
    return this}
  tri(a,b,d,c,l,o={}){c=hex(c);const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=d[0]-a[0],vy=d[1]-a[1],vz=d[2]-a[2];
    let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,q=hyp(nx,ny,nz)||1;const s=TS[l];
    for(const p of[a,b,d])this.vt(p[0],p[1],p[2],nx/q,ny/q,nz/q,c,(p[0]+p[2])*s,p[1]*s,l,o.ex??this.ex);return this}
  box(x,y,z,w,h,d,c,l=0,o={}){return this.tbox(x,y,z,w,h,d,w,d,c,l,o)}
  tbox(x,y,z,w,h,d,tw,td,c,l=0,o={}){ // caja con techo de otro tamaño; base en y
    c=hex(c);const j=1+(this.rnd()-.5)*(o.j??.12);c=[c[0]*j,c[1]*j,c[2]*j];
    this.push(x,y+h/2,z,o.ry||0,o.rx||0,o.rz||0);const a=w/2,b=d/2,p=tw/2,q=td/2,k=h/2,ox=o.ox||0,oz=o.oz||0;
    const A=[-a,-k,b],B=[a,-k,b],C=[a,-k,-b],D=[-a,-k,-b],E=[-p+ox,k,q+oz],F=[p+ox,k,q+oz],G=[p+ox,k,-q+oz],H=[-p+ox,k,-q+oz],u=null;
    this.quad([A,B,F,E],c,l,u,o).quad([C,D,H,G],c,l,u,o).quad([B,C,G,F],c,l,u,o).quad([D,A,E,H],c,l,u,o).quad([E,F,G,H],o.top||c,o.tl??l,u,o);
    if(o.bot)this.quad([D,C,B,A],c,l,u,o);return this.pop()}
  cyl(x,y,z,r,h,n,c,l=0,o={}){c=hex(c);const rt=o.rt??r,ex=o.ex??this.ex,s=TS[l],j=1+(this.rnd()-.5)*.1;c=[c[0]*j,c[1]*j,c[2]*j];
    if(o.ax==='x')this.push(x,y,z,0,0,PI/2).push(0,-h/2,0);else if(o.ax==='z')this.push(x,y,z,0,PI/2,0).push(0,-h/2,0);else this.push(x,y,z,o.ry||0,o.rx||0,o.rz||0).push(0,0,0);
    const sl=(r-rt)/h,P=2*PI*r*s;const nu=Math.max(1,Math.round(P));
    for(let i=0;i<n;i++){const a=i/n*TAU,b=(i+1)/n*TAU,ca=Math.cos(a),sa=Math.sin(a),cb=Math.cos(b),sb=Math.sin(b),ua=i/n*nu,ub=(i+1)/n*nu;
      const V=[[ca*r,0,sa*r,ca,sa,ua,0],[ca*rt,h,sa*rt,ca,sa,ua,h*s],[cb*rt,h,sb*rt,cb,sb,ub,h*s],[cb*r,0,sb*r,cb,sb,ub,0]];
      for(const k of[0,1,2,0,2,3]){const q=V[k];this.vt(q[0],q[1],q[2],q[3],sl,q[4],c,q[5],q[6],l,ex)}
      if(!o.open){const t=o.top?hex(o.top):c,m=o.tl??l;
        for(const q of[[0,0],[cb*rt,sb*rt],[ca*rt,sa*rt]])this.vt(q[0],h,q[1],0,1,0,t,q[0]*s,q[1]*s,m,ex);
        if(o.bot||o.ax)for(const q of[[0,0],[ca*r,sa*r],[cb*r,sb*r]])this.vt(q[0],0,q[1],0,-1,0,t,q[0]*s,q[1]*s,m,ex)}}
    return this.pop().pop()}
  sph(x,y,z,r,c,l=0,o={}){c=hex(c);const n=o.n||8,m=o.m||6,ex=o.ex??this.ex,s=TS[l],jt=o.jit||0,sd=this.rnd()*99,sy=o.sy||1,sz=o.sz||1,sx=o.sx||1;
    const P=(i,k)=>{const a=(i%n)/n*TAU,b=k/m*(o.half?PI/2:PI),q=1+jt*(Math.sin(a*3+sd+b*5)*.5+Math.sin(a*5+b*7+sd*2)*.5),sb=Math.sin(b);return[Math.cos(a)*sb*r*q*sx,Math.cos(b)*r*q*sy,Math.sin(a)*sb*r*q*sz,Math.cos(a)*sb/sx,Math.cos(b)/sy,Math.sin(a)*sb/sz,i/n*TAU*r*s,b*r*s]};
    this.push(x,y,z,o.ry||0,o.rx||0,o.rz||0);
    for(let k=0;k<m;k++)for(let i=0;i<n;i++){const A=P(i,k),B=P(i+1,k),C=P(i+1,k+1),D=P(i,k+1);for(const q of[A,B,C,A,C,D]){const g=jt?.62+.45*sst(-r,r,q[1]):1;this.vt(q[0],q[1],q[2],q[3],q[4],q[5],[c[0]*g,c[1]*g,c[2]*g],q[6],q[7],l,ex)}}
    return this.pop()}
  beam(a,b,t,c,l=0,o={}){const dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],q=hyp(dx,dy,dz);
    this.push(a[0],a[1],a[2],Math.atan2(dx,dz),Math.acos(clamp(dy/q,-1,1)),0);this.tbox(0,0,0,t,q,t,o.t2??t,o.t2??t,c,l,o);return this.pop()}
  gable(x,y,z,w,h,d,c,l,wc,wl,ov=.4){ // techo a dos aguas, cumbrera en x
    const s=hyp(d/2+ov,h*(1+2*ov/d)),a=Math.atan2(h,d/2);
    for(const k of[1,-1]){this.push(x,y+h,z,k>0?0:PI,a,0);this.box(0,-.05,s/2,w+ov*2,.1,s,c,l,{bot:1,j:.2});this.pop()}
    const X=w/2,Z=d/2;this.tri([x+X,y,z+Z],[x+X,y,z-Z],[x+X,y+h-.05,z],wc,wl);this.tri([x-X,y,z-Z],[x-X,y,z+Z],[x-X,y+h-.05,z],wc,wl);return this}
}

/* ----- WebGL ----- */
const cv=$('gl'),gl=cv.getContext('webgl2',{antialias:true,alpha:false,powerPreference:'high-performance'});
const GLSL='#version 300 es\nprecision highp float;precision highp int;precision highp sampler2DArray;precision highp sampler2DShadow;\n';
/* FLU = gráficos fluidos: menos texturas por punto, pocas luces y sombras livianas. Es lo normal en el teléfono */
let FLU=1;
function prog(vs,fs){const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const o=gl.createShader(t);gl.shaderSource(o,GLSL+(FLU?'#define FLU 1\n':'')+s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
  const u={};for(let i=0,n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i<n;i++){const k=gl.getActiveUniform(p,i).name.replace('[0]','');u[k]=gl.getUniformLocation(p,k)}return{p,u}}
const VS=`layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;layout(location=2)in vec3 aC;layout(location=3)in vec2 aU;layout(location=4)in vec2 aL;
uniform mat4 uVP,uM,uSM;uniform mat4 uB[11];uniform int uSk;uniform float uT;
out vec3 vW,vN,vC;out vec2 vU;flat out float vL,vE;out vec4 vS;
void main(){vec4 p;vec3 n;vE=0.;
 if(uSk==1){mat4 b=uB[int(aL.y+.5)];p=b*vec4(aP,1.);n=mat3(b)*aN;}
 else{p=uM*vec4(aP,1.);n=mat3(uM)*aN;vE=aL.y;if(aL.y>2.5&&aL.y<3.5){float k=clamp(aP.y*.12,0.,.35);p.x+=sin(uT*1.6+p.x*.6+p.z*.4)*k*.35;p.z+=cos(uT*1.3+p.x*.4)*k*.25;}
  if(aL.y>3.5){float k=aU.x;p.xyz+=normalize(n)*sin(uT*5.+k*7.)*.14*k;}}
 vW=p.xyz;vN=normalize(n);vC=aC;vU=aU;vL=aL.x;vS=uSM*vec4(p.xyz+vN*.07,1.);gl_Position=uVP*p;}`;
const LIT=`uniform sampler2DArray uA,uN;uniform sampler2DShadow uS;uniform vec3 uSun,uSunC,uSky,uGnd,uFog,uEye,uFoc;uniform vec2 uFd;uniform vec4 uPL[8];uniform vec3 uPC[8];uniform float uNight;uniform vec4 uTint;uniform float uAl;uniform int uNL;
out vec4 O;
float shad(vec4 s){vec3 p=s.xyz/s.w*.5+.5;if(p.x<0.||p.y<0.||p.x>1.||p.y>1.||p.z>1.)return 1.;p.z-=.0006;float t=1./float(textureSize(uS,0).x);
#ifdef FLU
 return mix(texture(uS,p),1.,smoothstep(.40,.49,max(abs(p.x-.5),abs(p.y-.5))));}
#else
 return(texture(uS,p+vec3(-.7,-.4,0)*t)+texture(uS,p+vec3(.7,-.6,0)*t)+texture(uS,p+vec3(-.5,.8,0)*t)+texture(uS,p+vec3(.6,.6,0)*t))*.25;}
#endif
vec3 lit(vec3 a,vec3 n,vec3 w,vec4 sh,float gl,float ao){float d=max(dot(n,uSun),0.);float s=d>0.?shad(sh):0.;vec3 v=normalize(uEye-w);
 vec3 c=a*(uSunC*d*s+mix(uGnd,uSky,n.y*.5+.5)*ao);
#ifndef FLU
 vec3 h=normalize(uSun+v);c+=uSunC*s*gl*pow(max(dot(n,h),0.),42.)*1.4+uSky*gl*pow(1.-max(dot(n,v),0.),4.)*.5;
#endif
 for(int i=0;i<uNL;i++){vec3 q=uPL[i].xyz-w;float r=length(q),f=clamp(1.-r/uPL[i].w,0.,1.);c+=a*uPC[i]*f*f*(.35+.65*max(dot(n,q/r),0.));}
 return c;}
vec3 fin(vec3 c,vec3 w){float f=smoothstep(uFd.x,uFd.y,distance(w.xz,uFoc.xz));c=mix(c,uFog,f*.93);
 c*=1.12;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));float g=dot(c,vec3(.3,.59,.11));c=mix(vec3(g),c,1.);return mix(c,uTint.rgb,uTint.a);}
vec3 bump(vec3 N,vec3 P,vec2 uv,vec3 t){vec3 a=dFdx(P),b=dFdy(P);vec2 c=dFdx(uv),d=dFdy(uv);vec3 p=cross(b,N),q=cross(N,a);vec3 T=p*c.x+q*d.x,B=p*c.y+q*d.y;float m=max(dot(T,T),dot(B,B));if(m<1e-12)return N;float i=inversesqrt(m);return normalize(T*i*t.x+B*i*t.y+N*t.z);}
`;
const FS=`in vec3 vW,vN,vC;in vec2 vU;flat in float vL,vE;in vec4 vS;uniform int uSk;`+LIT+`
void main(){vec4 a=texture(uA,vec3(vU,vL));vec3 N=normalize(vN);
#ifdef FLU
 vec4 t=vec4(0);vec3 n=N;
#else
 vec4 t=texture(uN,vec3(vU,vL));vec3 n=bump(N,vW,vU,t.xyz*2.-1.);
#endif

 vec3 c=a.rgb*vC;float ao=uSk==1?mix(.6,1.,smoothstep(0.,1.1,vW.y)):mix(.5,1.,smoothstep(-.1,1.5,vW.y+N.y*.6));
 if(uSk==0&&vE<.5){float g=1.-smoothstep(0.,.9,vW.y)*1.;c=mix(c,c*vec3(.62,.52,.4),g*.55*(1.-abs(N.y)));}
 vec3 r=lit(c,n,vW,vS,t.w,ao);
 if(vE>.5&&vE<1.5)r=vC*1.7;else if(vE>1.5&&vE<2.5)r=mix(r*vec3(.32,.42,.52),vC*2.,uNight);
 O=vec4(fin(r,vW),uAl);}`;
const GVS=`layout(location=0)in vec3 aP;uniform mat4 uVP,uSM;out vec3 vW;out vec4 vS;void main(){vW=aP;vS=uSM*vec4(aP+vec3(0,.05,0),1.);gl_Position=uVP*vec4(aP,1.);}`;
const GFS=`in vec3 vW;in vec4 vS;uniform sampler2D uMk,uDc;uniform float uWs;`+LIT+`
#ifdef FLU
void main(){vec2 p=vW.xz,q=p/uWs+.5;vec4 m=texture(uMk,q);vec2 u=p*.17;vec4 g=texture(uA,vec3(u,8.)),d=texture(uA,vec3(u*.8,9.)),k=texture(uA,vec3(p*.13,10.));float big=texture(uA,vec3(mat2(.8,.6,-.6,.8)*p*.071,8.)).a;
 vec3 cg=g.rgb*mix(vec3(1.18,1.02,.72),vec3(.8,.95,.75),smoothstep(.35,.65,big));cg=mix(vec3(dot(cg,vec3(.33))),cg,.72)*vec3(.64,.62,.62);
 float fd=smoothstep(.36,.64,m.g+(d.a-.5)*.7+(big-.5)*.5),fk=smoothstep(.42,.58,m.r+(k.a-.5)*.35),fh=smoothstep(.45,.55,m.b);
 vec3 c=mix(cg,d.rgb*vec3(.8,.78,.77),fd);c=mix(c,k.rgb*.62,fk);c=mix(c,vec3(.30,.29,.27)*(.7+.6*k.a),fh);
 vec4 dc=texture(uDc,q);c=mix(c,dc.rgb,dc.a*mix(1.,smoothstep(.25,.55,k.a+.12),step(.35,dc.r)));O=vec4(fin(lit(c,vec3(0,1,0),vW,vS,0.,1.),vW),1.);}
#else
void main(){vec2 p=vW.xz,q=p/uWs+.5;vec4 m=texture(uMk,q);vec2 u=p*.17,v=mat2(.8,.6,-.6,.8)*p*.071;
 vec4 g=texture(uA,vec3(u,8.)),g2=texture(uA,vec3(v,8.)),d=texture(uA,vec3(u,9.)),d2=texture(uA,vec3(v,9.)),k=texture(uA,vec3(p*.13,10.)),h=texture(uA,vec3(u*1.4,1.));
 vec4 ng=texture(uN,vec3(u,8.)),nd=texture(uN,vec3(u,9.)),nk=texture(uN,vec3(p*.13,10.)),nh=texture(uN,vec3(u*1.4,1.));
 float big=g2.a;vec3 cg=mix(g.rgb,g2.rgb,.45)*mix(vec3(1.18,1.02,.72),vec3(.8,.95,.75),smoothstep(.35,.65,big)),cd=mix(d.rgb,d2.rgb,.4);
 float fd=smoothstep(.36,.64,m.g+(d.a-.5)*.7+(big-.5)*.5),fk=smoothstep(.42,.58,m.r+(k.a-.5)*.35+(d2.a-.5)*.25),fh=smoothstep(.45,.55,m.b+(h.a-.5)*.2);
 cg=mix(vec3(dot(cg,vec3(.33))),cg,.72)*vec3(.64,.62,.62);cd*=vec3(.8,.78,.77);vec3 c=mix(cg,cd,fd);vec3 n=mix(ng.xyz,nd.xyz,fd);c=mix(c,k.rgb*.66*mix(vec3(1),vec3(.88,.8,.68),smoothstep(.45,.7,d2.a)),fk);n=mix(n,nk.xyz,fk);c=mix(c,h.rgb*vec3(.52,.5,.46),fh);n=mix(n,nh.xyz,fh);
 vec4 dc=texture(uDc,q);float wear=smoothstep(.25,.55,k.a+.12);c=mix(c,dc.rgb,dc.a*mix(1.,wear,step(.35,dc.r)));
 n=n*2.-1.;vec3 N=normalize(vec3(n.x,n.z*1.1,n.y));O=vec4(fin(lit(c,N,vW,vS,0.,1.),vW),1.);}
#endif
`;
const PVS=`layout(location=0)in vec3 aP;layout(location=1)in vec2 aU;layout(location=2)in vec4 aC;uniform mat4 uVP;out vec2 vU;out vec4 vC;void main(){vU=aU;vC=aC;gl_Position=uVP*vec4(aP,1.);}`;
const PFS=`in vec2 vU;in vec4 vC;out vec4 O;void main(){float d=length(vU);float a=smoothstep(1.,.15,d);O=vC*a;}`;

const KVS=`out vec2 vP;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);vP=p;gl_Position=vec4(p,1.,1.);}`;
const KFS=`in vec2 vP;uniform vec3 uR,uU,uF;uniform vec2 uTa;uniform float uT;`+LIT+`
void main(){vec3 d=normalize(uF+uR*vP.x*uTa.x+uU*vP.y*uTa.y);float h=max(d.y,0.),day=1.-uNight,sd=max(dot(d,uSun),0.);
 vec3 ze=mix(vec3(.012,.02,.05),vec3(.13,.26,.5),day),ho=uFog*1.12+vec3(.05,.05,.04)*day;vec3 c=mix(ho,ze,1.-exp(-h*4.2));
 float ta=smoothstep(.0,.6,uSunC.r-uSunC.b-.7);c+=uSunC*(pow(sd,6.)*.10+pow(sd,60.)*.25)*mix(.5,1.,ta)*day;c+=vec3(1.,.9,.7)*smoothstep(.9988,.9994,sd)*3.*day+vec3(.8,.85,1.)*smoothstep(.9990,.9994,sd)*uNight;
 if(d.y>.01){vec2 q=d.xz/(d.y+.12);float n=textureLod(uA,vec3(q*.045+uT*.0012,8.),1.).a*.62+textureLod(uA,vec3(q*.13-uT*.0009,9.),1.).a*.38;float k=smoothstep(.50,.68,n)*smoothstep(.01,.16,d.y);vec3 cl=mix(ho*1.25,uSunC*.30+uSky*.75,.6);c=mix(c,cl,k*.8*(.25+.75*day));
  vec2 g=floor(q*90.);float s=fract(sin(dot(g,vec2(12.9898,78.233)))*43758.5453);c+=vec3(.8,.85,1.)*step(.9975,s)*uNight*(1.-k)*smoothstep(.22,.5,d.y)*.7;}
 O=vec4(fin(c,uFoc),1.);}`;
const G={vp:M4.id(),eye:[0,0,0],foc:[0,0,0],sh:null,draws:0};
let P,PG,PP,PS,PK;
function initGL(){
  P=prog(VS,FS);PG=prog(GVS,GFS);PP=prog(PVS,PFS);PK=prog(KVS,KFS);G.nva=gl.createVertexArray();PS=prog(VS,'in vec3 vW;void main(){}');
  gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);
  G.pb=gl.createBuffer();G.pva=gl.createVertexArray();gl.bindVertexArray(G.pva);gl.bindBuffer(gl.ARRAY_BUFFER,G.pb);
  [[0,3,0],[1,2,12],[2,4,20]].forEach(([i,n,o])=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,36,o)});
}
function shadowMap(n){if(G.sh){gl.deleteTexture(G.st);gl.deleteFramebuffer(G.sh)}
  G.sn=n;G.st=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,G.st);gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,n,n);
  for(const[k,v]of[[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
  G.sh=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,G.sh);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,G.st,0);gl.drawBuffers([gl.NONE]);gl.bindFramebuffer(gl.FRAMEBUFFER,null)}
function mesh(b){const d=new Float32Array(b.v),n=d.length/13;let x0=1e9,x1=-1e9,y1=0,z0=1e9,z1=-1e9;
  for(let i=0;i<d.length;i+=13){x0=Math.min(x0,d[i]);x1=Math.max(x1,d[i]);y1=Math.max(y1,d[i+1]);z0=Math.min(z0,d[i+2]);z1=Math.max(z1,d[i+2])}
  const va=gl.createVertexArray(),vb=gl.createBuffer();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,d,gl.STATIC_DRAW);
  [[0,3,0],[1,3,12],[2,3,24],[3,2,36],[4,2,44]].forEach(([i,k,o])=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,k,gl.FLOAT,false,52,o)});gl.bindVertexArray(null);
  return{va,vb,n,c:[(x0+x1)/2,y1/2,(z0+z1)/2],r:n?hyp(x1-x0,y1,z1-z0)/2:0,h:y1}}
const freeMesh=m=>{if(m){gl.deleteVertexArray(m.va);gl.deleteBuffer(m.vb)}};

/* ----- texturas procedurales ----- */
const TN=512;
function noiseT(f,seed){const r=RNG(seed),g=new Float32Array(f*f).map(()=>r()),o=new Float32Array(TN*TN);
  for(let y=0;y<TN;y++){const v=y/TN*f,y0=v|0,ty=(v-y0)*(v-y0)*(3-2*(v-y0)),a=y0*f,b=(y0+1)%f*f;for(let x=0;x<TN;x++){const u=x/TN*f,x0=u|0,t=u-x0,tx=t*t*(3-2*t),x1=(x0+1)%f;o[y*TN+x]=(g[a+x0]*(1-tx)+g[a+x1]*tx)*(1-ty)+(g[b+x0]*(1-tx)+g[b+x1]*tx)*ty}}return o}
function fbm(f,n,seed){const o=new Float32Array(TN*TN);let a=.5,s=0;for(let k=0;k<n;k++){const q=noiseT(f,seed+k*13);for(let i=0;i<o.length;i++)o[i]+=q[i]*a;s+=a;a*=.55;f=Math.min(256,f*2)}for(let i=0;i<o.length;i++)o[i]/=s;return o}
async function makeTextures(prog){
  const A=gl.createTexture(),N=gl.createTexture(),lv=Math.log2(TN)+1,NL=14,NT2=15;
  for(const[t,f]of[[A,gl.SRGB8_ALPHA8],[N,gl.RGBA8]]){gl.bindTexture(gl.TEXTURE_2D_ARRAY,t);gl.texStorage3D(gl.TEXTURE_2D_ARRAY,lv,f,TN,TN,NT2)}
  const n1=fbm(4,6,1),n2=fbm(8,6,55),n3=fbm(32,4,99),n4=fbm(3,4,140),fi=noiseT(256,7);await prog(.15);
  const crack=(i,w=.012)=>{const a=Math.abs(n1[i]-.5),b=Math.abs(n2[i]-.47);return Math.max(1-sst(0,w,a),(1-sst(0,w*.8,b))*sst(.5,.6,n4[i]))};
  const mix=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t];
  const rust=i=>mix([.36,.17,.08],[.62,.33,.16],n3[i]);
  // cada función devuelve [r,g,b,altura,brillo]
  const F=[
    (i)=>{const v=.9+(n2[i]-.5)*.25+(fi[i]-.5)*.05;return[v,v,v,n3[i]*.2,.06]},
    (i,x,y)=>{const c=crack(i,.007),st=sst(.5,.75,n4[i])*.22+sst(.55,.8,n1[i])*.15,j=(y%256<4)?.25:0,v=.84-st+(n3[i]-.5)*.28+(fi[i]-.5)*.1-c*.35-j;return[v,v*.985,v*.95,n3[i]*.5+fi[i]*.15-c*.8-j*2,.02]},
    (i,x)=>{const w=.5+.5*Math.cos(x/TN*TAU*16),k=sst(.5,.66,n1[i]*.6+n2[i]*.4),v=.72+w*.25+(n3[i]-.5)*.12;return[...mix([v,v,v],rust(i).map(q=>q*(.7+w*.45)),k*.9),w*2.2+n3[i]*.2,.25*(1-k)]},
    (i,x,y)=>{const p=y/32|0,f=y%32,e=f<2||f>30?1:0,o=(p*137)%256,g=n3[((y>>2)*TN+((x>>3)+o)%TN)%(TN*TN)],b=.72+((p*7919)%13)/13*.25,v=b*(.75+g*.45)*(e?.35:1);return[v,v*.93,v*.84,(e?-1.4:0)+g*.5,.02]},
    (i,x,y)=>{const ro=y/16|0,xx=(x+(ro%2)*16)%TN,e=y%16<2||xx%32<2,id=(ro*31+(xx/32|0)*17)%11/11,v=.7+id*.35+(n3[i]-.5)*.3;return e?[.72,.68,.62,-1,0]:[v,v*(.9+id*.1),v*.88,.4+n3[i]*.4,.02]},
    (i,x,y)=>{const w=.5+.25*Math.sin(x*PI/2)+.25*Math.sin(y*PI/2),v=.86+(n2[i]-.5)*.35+(w-.5)*.14;return[v,v,v,w*.35+n2[i]*1.2,0]},
    (i,x,y)=>{const e=x%128<5||y%128<5,f=x%32<1||y%64<1,v=e?.8:f?.42:.0;return e?[.72,.74,.76,.6,.3]:[.07+v*.5,.12+v*.5,.27+v*.5,0,.3]},
    (i)=>{const p=sst(.56,.6,n1[i]*.7+n3[i]*.3),st=sst(.5,.8,n4[i])*.25,c=crack(i,.005),v=.96-st+(n2[i]-.5)*.15-c*.35;return[...mix([v,v,v],[.62,.58,.52].map(q=>q+(n3[i]-.5)*.2),p),-p*.8-c+fi[i]*.12,.02]},
    (i)=>{const a=n3[i],b=n2[i],d=fi[i],k=.55+a*.6+(d-.5)*.35;return[...mix([.36*k,.42*k,.2*k],[.56*k,.5*k,.29*k],sst(.42,.62,b)),a*1.2+d*.9+n1[i]*0+.0,0]},
    (i)=>{const p=sst(.7,.78,fi[i])*.6,v=.75+(n2[i]-.5)*.55+(n3[i]-.5)*.35+p*.15;return[.56*v,.45*v,.32*v,n3[i]*1.1+p,0]},
    (i)=>{const c=crack(i,.011),v=.36+(n2[i]-.5)*.12+(fi[i]-.5)*.12+(n3[i]-.5)*.1-c*.2;return[v,v*.985,v*.95,fi[i]*.45-c*1.6+n3[i]*.2,.02]},
    (i)=>{const k=sst(.52,.64,n1[i]*.55+n3[i]*.45),v=.95+(n2[i]-.5)*.12;return[...mix([v,v,v],rust(i),k),-k*.3+n3[i]*k*.6,.4*(1-k)+.04]},
    (i)=>{const v=.45+n3[i]*.75+(fi[i]-.5)*.5;return[v,v,v*.95,n3[i]*2.5+fi[i],0]},
    (i)=>{const v=.7+(n4[i]-.5)*.6+crack(i,.004)*.7;return[v*.75,v*.9,v,0,1]}
  ];
  const a=new Uint8Array(TN*TN*4),b=new Uint8Array(TN*TN*4),h=new Float32Array(TN*TN),gs=new Float32Array(TN*TN),B=v=>v<0?0:v>1?255:v*255,noH=[8,9,10,1];
  for(let l=0;l<NL;l++){const f=F[l];for(let y=0,i=0;y<TN;y++)for(let x=0;x<TN;x++,i++){const q=f(i,x,y);a[i*4]=B(q[0]);a[i*4+1]=B(q[1]);a[i*4+2]=B(q[2]);a[i*4+3]=B(l===8?n1[i]:l===9?n2[i]:n3[i]);h[i]=q[3];gs[i]=q[4]}
    for(let y=0,i=0;y<TN;y++)for(let x=0;x<TN;x++,i++){const dx=(h[y*TN+(x+511)%TN]-h[y*TN+(x+1)%TN])*.8,dy=(h[(y+511)%TN*TN+x]-h[(y+1)%TN*TN+x])*.8,q=1/Math.sqrt(dx*dx+dy*dy+1);b[i*4]=B(dx*q*.5+.5);b[i*4+1]=B(dy*q*.5+.5);b[i*4+2]=B(q*.5+.5);b[i*4+3]=B(gs[i])}
    gl.bindTexture(gl.TEXTURE_2D_ARRAY,A);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,l,TN,TN,1,gl.RGBA,gl.UNSIGNED_BYTE,a);gl.bindTexture(gl.TEXTURE_2D_ARRAY,N);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,l,TN,TN,1,gl.RGBA,gl.UNSIGNED_BYTE,b);
    if(l%2)await prog(.15+.6*l/NL)}
  { // letreros de las calles
    const c=document.createElement('canvas');c.width=c.height=TN;const x=c.getContext('2d');const T=[['COLMADO EL PRIMO','#e8b52c','#8c1f16'],['FARMACIA','#e9e6da','#23784a'],['HOSPITAL','#e9e6da','#1f4e86'],['BOMBA DE GAS','#c03423','#f4ead0'],['ALMACÉN 7','#4b5a63','#e6e0cc'],['BANCA LA SUERTE','#1f5b93','#f4d64a'],['SALÓN YUDELKA','#b9467c','#fbe9f0'],['NO HAY AGUA','#cfc7b2','#9b1d14']];
    T.forEach((t,i)=>{const y=i*64;x.fillStyle=t[1];x.fillRect(0,y,TN,64);x.fillStyle=t[2];x.fillRect(0,y,TN,4);x.fillRect(0,y+60,TN,4);x.font='900 44px Impact,"Arial Narrow",sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(t[0],TN/2,y+34,TN-36)});
    const d=x.getImageData(0,0,TN,TN).data;for(let i=0;i<TN*TN;i++){const k=sst(.6,.68,n1[i]*.5+n3[i]*.5)*.7;for(let q=0;q<3;q++)d[i*4+q]=lerp(d[i*4+q]*(.75+n2[i]*.4),[90,55,35][q],k)}
    const nn=new Uint8Array(TN*TN*4);for(let i=0;i<nn.length;i+=4){nn[i]=nn[i+1]=128;nn[i+2]=255;nn[i+3]=40}
    gl.bindTexture(gl.TEXTURE_2D_ARRAY,A);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,14,TN,TN,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(d.buffer));gl.bindTexture(gl.TEXTURE_2D_ARRAY,N);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,14,TN,TN,1,gl.RGBA,gl.UNSIGNED_BYTE,nn)}
  const an=gl.getExtension('EXT_texture_filter_anisotropic');
  for(const t of[A,N]){gl.bindTexture(gl.TEXTURE_2D_ARRAY,t);gl.generateMipmap(gl.TEXTURE_2D_ARRAY);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);if(an)gl.texParameterf(gl.TEXTURE_2D_ARRAY,an.TEXTURE_MAX_ANISOTROPY_EXT,FLU?2:4)}
  G.tA=A;G.tN=N}
function canvasTex(c,srgb){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,srgb?gl.SRGB8_ALPHA8:gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t}

/* ----- hora del día ----- */
const SKY=[ // t, sol, cielo, suelo, niebla, noche
  [0,[.16,.22,.42],[.075,.1,.19],[.035,.04,.06],[.022,.03,.055],1],[.2,[.16,.22,.42],[.085,.11,.2],[.04,.045,.06],[.03,.036,.06],1],
  [.28,[2.1,1.25,.75],[.38,.4,.52],[.2,.16,.13],[.36,.32,.32],.25],[.4,[2.6,2.2,1.65],[.46,.52,.62],[.27,.23,.17],[.42,.44,.42],0],
  [.62,[2.65,2.1,1.45],[.45,.49,.58],[.28,.23,.17],[.42,.42,.38],0],[.74,[2.4,1.15,.5],[.4,.36,.46],[.2,.15,.12],[.4,.27,.2],.3],
  [.82,[.3,.26,.42],[.11,.12,.22],[.05,.05,.07],[.05,.05,.085],1],[1,[.16,.22,.42],[.075,.1,.19],[.035,.04,.06],[.022,.03,.055],1]];
const env={t:.42,sun:[0,1,0],sc:[1,1,1],sky:[1,1,1],gnd:[0,0,0],fog:[0,0,0],night:0};
function setSky(t){env.t=t;let i=0;while(i<SKY.length-2&&SKY[i+1][0]<=t)i++;const a=SKY[i],b=SKY[i+1],k=(t-a[0])/(b[0]-a[0]),m=j=>a[j].map((v,q)=>lerp(v,b[j][q],k));
  env.sc=m(1);env.sky=m(2);env.gnd=m(3);env.fog=m(4);env.night=lerp(a[5],b[5],k);
  const q=sst(.25,.75,t),an=lerp(-2.75,-1.45,q),el=lerp(.62,.72,Math.sin(q*PI));const c=Math.cos(el);env.sun=[Math.sin(an)*c,Math.sin(el),Math.cos(an)*c]}

/* ----- partículas y destellos ----- */
const PT=[];let sprN=0;const SPR=new Float32Array(2600*54),CR=[.7071,0,-.7071],CU=[0,1,0];
function spr(x,y,z,s,r,g,b,a,flat,add){if(sprN>=2600)return;let u,v;if(flat){u=[s,0,0];v=[0,0,-s*(flat>1?.7:1)]}else{u=[CR[0]*s,CR[1]*s,CR[2]*s];v=[CU[0]*s,CU[1]*s,CU[2]*s]}quadS(x,y,z,u,v,r,g,b,a,add)}
function quadS(x,y,z,u,v,r,g,b,a,add){if(sprN>=2600)return;let o=sprN++*54;const al=add?0:a;r*=a;g*=a;b*=a;for(const[i,j]of[[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]]){SPR[o]=x+u[0]*i+v[0]*j;SPR[o+1]=y+u[1]*i+v[1]*j;SPR[o+2]=z+u[2]*i+v[2]*j;SPR[o+3]=i;SPR[o+4]=j;SPR[o+5]=r;SPR[o+6]=g;SPR[o+7]=b;SPR[o+8]=al;o+=9}}
function part(o){if(PT.length<700)PT.push(Object.assign({vx:0,vy:0,vz:0,g:0,l:1,t:0,s:.2,s1:null,r:1,gr:1,b:1,a:1,add:0},o))}
const blood=[];
function splat(x,z,s){blood.push({x,z,s,t:0});if(blood.length>70)blood.shift()}
function fxBlood(x,y,z,n,dx=0,dz=0){for(let i=0;i<n;i++)part({x,y,z,vx:dx*3+rr(-2,2),vy:rr(.5,3),vz:dz*3+rr(-2,2),g:9,l:rr(.3,.6),s:rr(.06,.16),r:.35,gr:.03,b:.02,a:.95})}
function fxDust(x,z,n=10,s=1){for(let i=0;i<n;i++)part({x:x+rr(-1,1)*s,y:.3,z:z+rr(-1,1)*s,vx:rr(-1,1),vy:rr(.4,1.4),vz:rr(-1,1),l:rr(.6,1.4),s:.35,s1:1.3,r:.55,gr:.48,b:.38,a:.4})}
function fxBoom(x,z){for(let i=0;i<26;i++)part({x,y:.8,z,vx:rr(-6,6),vy:rr(1,7),vz:rr(-6,6),g:3,l:rr(.3,.7),s:rr(.5,1),s1:.1,r:2.4,gr:1.1,b:.3,a:.9,add:1});for(let i=0;i<16;i++)part({x,y:1,z,vx:rr(-2,2),vy:rr(1,3),vz:rr(-2,2),l:rr(1,2),s:.8,s1:2.6,r:.13,gr:.12,b:.11,a:.6});flash(x,2,z,16,[6,3,1],.35)}
const FL=[];function flash(x,y,z,r,c,l){FL.push({x,y,z,r,c,l,t:0})}
function stepFx(dt){for(let i=PT.length;i--;){const p=PT[i];p.t+=dt;if(p.t>=p.l){PT[i]=PT[PT.length-1];PT.pop();continue}p.vy-=p.g*dt;p.x+=p.vx*dt;p.y=Math.max(.05,p.y+p.vy*dt);p.z+=p.vz*dt}
  for(let i=FL.length;i--;)if((FL[i].t+=dt)>FL[i].l)FL.splice(i,1);for(const b of blood)b.t+=dt}

/* ----- dibujar un cuadro -----
   scn: {ground,mk,dc,ws,items:[{m,x,z,ry,...}],chars,lights} */
const IDM=M4.id(),TM=new Float32Array(16),FR=[];
function planes(m){for(let i=0;i<6;i++){const s=i%2?-1:1,k=i>>1,p=[m[3]+s*m[k],m[7]+s*m[4+k],m[11]+s*m[8+k],m[15]+s*m[12+k]],l=hyp(p[0],p[1],p[2]);FR[i]=p.map(v=>v/l)}}
function vis(x,y,z,r){for(let i=0;i<6;i++){const p=FR[i];if(p[0]*x+p[1]*y+p[2]*z+p[3]<-r)return false}return true}
function cam(foc,dist,pitch,yaw,fov,asp){const c=Math.cos(pitch);G.eye=[foc[0]+Math.sin(yaw)*c*dist,foc[1]+Math.sin(pitch)*dist,foc[2]+Math.cos(yaw)*c*dist];G.foc=foc;
  const v=M4.look(G.eye,foc,[0,1,0]);CR[0]=v[0];CR[1]=v[4];CR[2]=v[8];CU[0]=v[1];CU[1]=v[5];CU[2]=v[9];M4.mul(G.vp,M4.persp(fov,asp,G.cielo?.35:1,G.cielo?420:dist*3+90),v);G.fw=[-v[2],-v[6],-v[10]];G.ta=[Math.tan(fov/2)*asp,Math.tan(fov/2)];G.dist=dist}
function drawItems(scn,u,sh,time){let n=0;
  gl.uniform1i(u.uSk,0);
  const li=sh?scn.items:scn.items.slice().sort((a,b)=>hyp(a.x-G.eye[0],a.z-G.eye[2])-hyp(b.x-G.eye[0],b.z-G.eye[2]));
  for(const o of li){const m=o.m;if(!m||!m.n||o.hide||sh&&FLU&&m.r<.8)continue;const s=Math.sin(o.ry||0),c=Math.cos(o.ry||0),cx=o.x+m.c[0]*c+m.c[2]*s,cz=o.z-m.c[0]*s+m.c[2]*c;
    if(!vis(cx,m.c[1]+(o.y||0),cz,m.r))continue;if(o.gh&&sh)continue;
    M4.trs(TM,o.x,o.y||0,o.z,o.ry||0);if(o.sy!=null&&o.sy!==1){TM[4]*=o.sy;TM[5]*=o.sy;TM[6]*=o.sy}
    gl.uniformMatrix4fv(u.uM,false,TM);if(!sh)gl.uniform4fv(u.uTint,o.tint||NT);gl.bindVertexArray(m.va);gl.drawArrays(gl.TRIANGLES,0,m.n);n++}
  gl.uniform1i(u.uSk,1);
  for(const c of scn.chars){if(c.per||!c.bones||!vis(c.x,1+(c.base||0)+(c.y||0),c.z,2.4)||sh&&FLU&&hyp(c.x-G.foc[0],c.z-G.foc[2])>14)continue;gl.uniformMatrix4fv(u.uB,false,c.bones);
    if(!sh){if(c.sil&&!G.cielo){gl.uniform4f(u.uTint,.45,.95,1,1);gl.uniform1f(u.uAl,.38);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthFunc(gl.GREATER);gl.depthMask(false);gl.bindVertexArray(c.m.va);gl.drawArrays(gl.TRIANGLES,0,c.m.n);gl.depthFunc(gl.LESS);gl.depthMask(true);gl.disable(gl.BLEND);gl.uniform1f(u.uAl,1)}
      gl.uniform4fv(u.uTint,c.hit>0?[1,.85,.8,Math.min(.6,c.hit*5)]:NT)}
    if(c.tapa&&!sh){luego.push(c);continue}gl.bindVertexArray(c.m.va);gl.drawArrays(gl.TRIANGLES,0,c.m.n);n++}
  return n}
/* zombis que quedan entre la cámara y el personaje: se ven transparentes para que no lo tapen */
const luego=[];function dibujaTapan(u){if(!luego.length)return;gl.uniform1i(u.uSk,1);gl.uniform4fv(u.uTint,NT);gl.uniform1f(u.uAl,.26);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE);gl.depthMask(false);for(const c of luego){gl.uniformMatrix4fv(u.uB,false,c.bones);gl.bindVertexArray(c.m.va);gl.drawArrays(gl.TRIANGLES,0,c.m.n)}gl.depthMask(true);gl.disable(gl.BLEND);gl.uniform1f(u.uAl,1);luego.length=0}
function dibujaArmas(scn,u,sh){gl.uniform1i(u.uSk,0);if(!sh)gl.uniform4fv(u.uTint,NT);
  const pon=(k,parte,M)=>{const m=mallaArma(k,parte);gl.uniformMatrix4fv(u.uM,false,M);gl.bindVertexArray(m.va);gl.drawArrays(gl.TRIANGLES,0,m.n)};
  for(const c of scn.chars)if(c.per&&c.wm&&c.arma){const k=c.armaD||c.arma;pon(k,'s',c.wm);if(c.wc)pon(k,'c',c.wc);for(const e of c.wb||[])pon(e.k,'',e.M)}
  for(const q of scn.tirados||[])pon(q.k,'c',q.M)
}
const NT=[0,0,0,0];
function commonU(u,scn){gl.uniformMatrix4fv(u.uVP,false,G.vp);gl.uniformMatrix4fv(u.uSM,false,G.sm);gl.uniform3fv(u.uSun,env.sun);gl.uniform3fv(u.uSunC,env.sc);gl.uniform3fv(u.uSky,env.sky);gl.uniform3fv(u.uGnd,env.gnd);gl.uniform3fv(u.uFog,env.fog);gl.uniform3fv(u.uEye,G.eye);gl.uniform3fv(u.uFoc,G.foc);
  G.cielo?gl.uniform2f(u.uFd,26,215):gl.uniform2f(u.uFd,G.dist*.75+12,G.dist*1.5+42);gl.uniform4fv(u.uPL,G.pl);gl.uniform1i(u.uNL,G.nl|0);gl.uniform3fv(u.uPC,G.pc);gl.uniform1f(u.uNight,env.night);gl.uniform4fv(u.uTint,NT);gl.uniform1f(u.uAl,1);
  gl.uniform1i(u.uA,0);gl.uniform1i(u.uN,1);gl.uniform1i(u.uS,2)}
function render(scn,time){
  // sombras: el mapa sigue a la cámara y se ajusta a la rejilla para que no tiemble
  const fc=G.foc,f=G.cielo?[fc[0]+G.fw[0]*(FLU?9:13),0,fc[2]+G.fw[2]*(FLU?9:13)]:fc,ext=G.cielo?(FLU?17:25):clamp(G.dist*.62,G.dist<16?5:16,62),e=env.sun,up=[0,1,0];
  const lv=M4.look([e[0]*80,e[1]*80,e[2]*80],[0,0,0],up),px=2*ext/G.sn;let lx=lv[0]*f[0]+lv[8]*f[2],ly=lv[1]*f[0]+lv[9]*f[2],lz=lv[2]*f[0]+lv[10]*f[2];
  lx=Math.round(lx/px)*px;ly=Math.round(ly/px)*px;lv[12]-=lx;lv[13]-=ly;lv[14]-=lz;G.sm=M4.mul(new Float32Array(16),M4.ortho(ext,ext,1,190),lv);
  // luces puntuales más cercanas
  const ls=[];for(const l of FL)ls.push([-1,l.x,l.y,l.z,l.r,l.c,1-l.t/l.l]);
  for(const l of scn.lights){const k=l.fire?(.8+.2*Math.sin(time*11+l.x)*Math.sin(time*7.3))*lerp(.45,1,env.night):env.night;if(k<.03)continue;ls.push([hyp(l.x-f[0],l.z-f[2]),l.x,l.y,l.z,l.r,l.c,k])}
  ls.sort((a,b)=>a[0]-b[0]);G.pl=new Float32Array(32);G.pc=new Float32Array(24);const nl=G.nl=Math.min(ls.length,FLU?3:8);for(let i=0;i<nl;i++){const l=ls[i];G.pl.set([l[1],l[2],l[3],l[4]],i*4);G.pc.set(l[5].map(v=>v*l[6]),i*3)}
  gl.bindFramebuffer(gl.FRAMEBUFFER,G.sh);gl.viewport(0,0,G.sn,G.sn);gl.clear(gl.DEPTH_BUFFER_BIT);gl.useProgram(PS.p);gl.uniformMatrix4fv(PS.u.uVP,false,G.sm);gl.uniform1f(PS.u.uT,time);
  gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.5,3);planes(G.sm);let n=drawItems(scn,PS.u,1,time);dibujaArmas(scn,PS.u,1);pePasa(scn,1);gl.disable(gl.POLYGON_OFFSET_FILL);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,cv.width,cv.height);const fg=env.fog;gl.clearColor(fg[0],fg[1],fg[2],1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,G.tA);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D_ARRAY,G.tN);gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,G.st);
  gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,scn.mk);gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,scn.dc);gl.activeTexture(gl.TEXTURE5);
  if(G.cielo){const u=PK.u;gl.useProgram(PK.p);commonU(u,scn);gl.uniform3fv(u.uR,CR);gl.uniform3fv(u.uU,CU);gl.uniform3fv(u.uF,G.fw);gl.uniform2fv(u.uTa,G.ta);gl.uniform1f(u.uT,time);gl.disable(gl.DEPTH_TEST);gl.bindVertexArray(G.nva);gl.drawArrays(gl.TRIANGLES,0,3);gl.enable(gl.DEPTH_TEST)}
  planes(G.vp);gl.useProgram(P.p);commonU(P.u,scn);gl.uniform1f(P.u.uT,time);n+=drawItems(scn,P.u,0,time);pePasa(scn,0);gl.useProgram(P.p);dibujaArmas(scn,P.u,0);
  gl.useProgram(PG.p);commonU(PG.u,scn);gl.uniform1i(PG.u.uMk,3);gl.uniform1i(PG.u.uDc,4);gl.uniform1f(PG.u.uWs,scn.ws);gl.bindVertexArray(scn.ground.va);gl.drawArrays(gl.TRIANGLES,0,scn.ground.n);
  gl.useProgram(P.p);dibujaTapan(P.u);
  // partículas
  sprN=0;for(const b of blood){const k=clamp(b.t*4,0,1);spr(b.x,.04,b.z,b.s*k,.13,.012,.008,.75*(1-sst(30,45,b.t)),2)}
  if(scn.extra)scn.extra(time);
  for(const l of scn.lights)if(!l.fire&&env.night>.1&&!l.nh)spr(l.x,l.y,l.z,l.hs||1,l.c[0]*.3,l.c[1]*.3,l.c[2]*.3,.5*env.night,0,1);
  for(const p of PT){const k=p.t/p.l;spr(p.x,p.y,p.z,p.s1==null?p.s:lerp(p.s,p.s1,k),p.r,p.gr,p.b,p.a*(1-k*k),0,p.add)}
  if(sprN){gl.useProgram(PP.p);gl.uniformMatrix4fv(PP.u.uVP,false,G.vp);gl.bindVertexArray(G.pva);gl.bindBuffer(gl.ARRAY_BUFFER,G.pb);gl.bufferData(gl.ARRAY_BUFFER,SPR.subarray(0,sprN*54),gl.DYNAMIC_DRAW);
    gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.disable(gl.CULL_FACE);gl.drawArrays(gl.TRIANGLES,0,sprN*6);gl.enable(gl.CULL_FACE);gl.depthMask(true);gl.disable(gl.BLEND)}
  G.draws=n}
function proj(x,y,z){const r=projR(x,y,z);return r[2]<.4?[-9999,-9999,r[2]]:r}
function projR(x,y,z){const m=G.vp,w=m[3]*x+m[7]*y+m[11]*z+m[15];return[((m[0]*x+m[4]*y+m[8]*z+m[12])/w*.5+.5)*innerWidth,(.5-(m[1]*x+m[5]*y+m[9]*z+m[13])/w*.5)*innerHeight,w]}
function unproj(sx,sy){ // punto del suelo bajo el dedo
  const nx=sx/innerWidth*2-1,ny=1-sy/innerHeight*2,e=G.eye,m=G.vp;let f=[G.foc[0]-e[0],G.foc[1]-e[1],G.foc[2]-e[2]];const l=hyp(...f);f=f.map(v=>v/l);
  const th=Math.tan(G.fov/2),tw=th*innerWidth/innerHeight,d=[0,1,2].map(i=>f[i]+CR[i]*nx*tw+CU[i]*ny*th),t=-e[1]/d[1];return[e[0]+d[0]*t,e[2]+d[2]*t]}
