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
const L={liso:0,hormigon:1,zinc:2,madera:3,ladrillo:4,tela:5,solar:6,estuco:7,pasto:8,tierra:9,asfalto:10,chapa:11,hoja:12,vidrio:13,letra:14,teja:15,piedra:16,roca:17,tablas:18,baldosa:19,vent:20,puerta:21,estucoV:22,tablasV:23,ventV:24,puertaV:25,hojas:26,fronda:27,calca:28,zincV:29,hojas2:30};
/* VEJ=1 mientras se construye un lugar arruinado: cambia cada material por su versión vieja */
let VEJ=0;const MV={7:22,18:23,20:24,21:25,2:29};let nCaja=0,FINO=0,FINA=0;const fina=(a,b,c)=>(a<.085)+(b<.085)+(c<.085)>1?1:0;/* FINO=1: piezas finas exactas (vehículos y accesorios); 2: armas y herramientas de mano */
const TS=[.25,.25,.25,.25,.25,.9,.5,.25,.25,.25,.25,.3,.3,.35,.25,.25,.25,.07,.4,.25,1,1,.25,.4,1,1,1,1,1,.25,1];

class MB{ // constructor de mallas
  constructor(){this.v=[];this.al=[];this.T=M4.id();this.st=[];this.rnd=RNG(7);this.ex=0;this.k=1}
  push(x,y,z,ry,rx,rz,s){this.st.push(this.T);this.T=M4.mul(new Float32Array(16),this.T,M4.trs(new Float32Array(16),x,y,z,ry,rx,rz,s));return this}
  pop(){this.T=this.st.pop();return this}
  /* leve=2: la versión de lejos. Hace las mismas cuentas, pero no guarda las piecitas que a esa distancia no se ven */
  vt(x,y,z,nx,ny,nz,c,u,v,l,ex){if(this.no)return;if(VEJ){const m=MV[l];if(m||l===15||!l){const g=(c[0]+c[1]+c[2])/3,k=l===15?.62:l?.80:.60,q=l===7||l===18?.30:l===15?.35:.22;c=[(c[0]+(g-c[0])*q)*k,(c[1]+(g-c[1])*q)*k,(c[2]+(g*.9-c[2])*q)*k];if(m)l=m}if(ex>=6&&ex<7)ex=6.8}const T=this.T;let a=T[0]*nx+T[4]*ny+T[8]*nz,b=T[1]*nx+T[5]*ny+T[9]*nz,d=T[2]*nx+T[6]*ny+T[10]*nz;const q=hyp(a,b,d)||1;
    (l>25&&l<29||l===30?this.al:this.v).push(T[0]*x+T[4]*y+T[8]*z+T[12],T[1]*x+T[5]*y+T[9]*z+T[13],T[2]*x+T[6]*y+T[10]*z+T[14],a/q,b/q,d/q,c[0]*this.k,c[1]*this.k,c[2]*this.k,u,v,l+(FINA?64:0),ex)}
  quad(p,c,l,us,o={}){c=hex(c);const[a,b,d,e]=p,ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=e[0]-a[0],vy=e[1]-a[1],vz=e[2]-a[2],nn=this.no;if(this.leve===2&&(ux*ux+uy*uy+uz*uz<.01||vx*vx+vy*vy+vz*vz<.01))this.no=1;
    let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,q=hyp(nx,ny,nz)||1;nx/=q;ny/=q;nz/=q;
    const s=o.us||TS[l],W=hyp(ux,uy,uz)*s,H=hyp(vx,vy,vz)*s,ou=us?0:this.rnd(),ov=us?0:this.rnd(),ex=o.ex??this.ex;
    const U=us||(o.rot?[[ou,ov],[ou,ov+W],[ou+H,ov+W],[ou+H,ov]]:[[ou,ov],[ou+W,ov],[ou+W,ov+H],[ou,ov+H]]);
    for(const i of[0,1,2,0,2,3])this.vt(p[i][0],p[i][1],p[i][2],nx,ny,nz,c,U[i][0],U[i][1],l,ex);
    this.no=nn;return this}
  tri(a,b,d,c,l,o={}){c=hex(c);const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=d[0]-a[0],vy=d[1]-a[1],vz=d[2]-a[2];
    let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx,q=hyp(nx,ny,nz)||1;const s=TS[l];
    for(const p of[a,b,d])this.vt(p[0],p[1],p[2],nx/q,ny/q,nz/q,c,(p[0]+p[2])*s,p[1]*s,l,o.ex??this.ex);return this}
  box(x,y,z,w,h,d,c,l=0,o={}){return this.tbox(x,y,z,w,h,d,w,d,c,l,o)}
  tbox(x,y,z,w,h,d,tw,td,c,l=0,o={}){ // caja con techo de otro tamaño; base en y. Cada caja sale unos milímetros distinta para que dos caras nunca queden en el mismo plano (parpadean)
    const e=(nCaja=(nCaja+1)%17)*(FINO>1?.00004:FINO?.0002:.0024);w+=e;d+=e;tw+=e;td+=e;y-=e/2;h+=e;    const ff=FINA,nn=this.no;if(this.leve===2&&(w<.11)+(h<.11)+(d<.11)>1)this.no=1;FINA=fina(w,h,d);c=hex(c);const j=1+(this.rnd()-.5)*(o.j??.12);c=[c[0]*j,c[1]*j,c[2]*j];
    this.push(x,y+h/2,z,o.ry||0,o.rx||0,o.rz||0);const a=w/2,b=d/2,p=tw/2,q=td/2,k=h/2,ox=o.ox||0,oz=o.oz||0;
    const A=[-a,-k,b],B=[a,-k,b],C=[a,-k,-b],D=[-a,-k,-b],E=[-p+ox,k,q+oz],F=[p+ox,k,q+oz],G=[p+ox,k,-q+oz],H=[-p+ox,k,-q+oz],u=null;
    this.quad([A,B,F,E],c,l,u,o).quad([C,D,H,G],c,l,u,o).quad([B,C,G,F],c,l,u,o).quad([D,A,E,H],c,l,u,o).quad([E,F,G,H],o.top||c,o.tl??l,u,o);
    if(o.bot)this.quad([D,C,B,A],c,l,u,o);FINA=ff;this.no=nn;return this.pop()}
  cyl(x,y,z,r,h,n,c,l=0,o={}){const ff=FINA,nn=this.no;if(this.leve===2){if(r<.055||h<.25&&r<.25)this.no=1;n=Math.min(n,6)}FINA=r<.043&&(o.rt??r)<.043?1:0;c=hex(c);const rt=o.rt??r,ex=o.ex??this.ex,s=TS[l],j=1+(this.rnd()-.5)*.1;c=[c[0]*j,c[1]*j,c[2]*j];
    if(o.ax==='x')this.push(x,y,z,0,0,PI/2).push(0,-h/2,0);else if(o.ax==='z')this.push(x,y,z,0,PI/2,0).push(0,-h/2,0);else this.push(x,y,z,o.ry||0,o.rx||0,o.rz||0).push(0,0,0);
    const sl=(r-rt)/h,P=2*PI*r*s;const nu=Math.max(1,Math.round(P));
    for(let i=0;i<n;i++){const a=i/n*TAU,b=(i+1)/n*TAU,ca=Math.cos(a),sa=Math.sin(a),cb=Math.cos(b),sb=Math.sin(b),ua=i/n*nu,ub=(i+1)/n*nu;
      const V=[[ca*r,0,sa*r,ca,sa,ua,0],[ca*rt,h,sa*rt,ca,sa,ua,h*s],[cb*rt,h,sb*rt,cb,sb,ub,h*s],[cb*r,0,sb*r,cb,sb,ub,0]];
      for(const k of[0,1,2,0,2,3]){const q=V[k];this.vt(q[0],q[1],q[2],q[3],sl,q[4],c,q[5],q[6],l,ex)}
      if(!o.open){const t=o.top?hex(o.top):c,m=o.tl??l;
        for(const q of[[0,0],[cb*rt,sb*rt],[ca*rt,sa*rt]])this.vt(q[0],h,q[1],0,1,0,t,q[0]*s,q[1]*s,m,ex);
        if(o.bot||o.ax)for(const q of[[0,0],[ca*r,sa*r],[cb*r,sb*r]])this.vt(q[0],0,q[1],0,-1,0,t,q[0]*s,q[1]*s,m,ex)}}
    FINA=ff;this.no=nn;return this.pop().pop()}
  sph(x,y,z,r,c,l=0,o={}){if(this.leve===2&&r<.4){this.rnd();return this}c=hex(c);const n=o.n||8,m=o.m||6,ex=o.ex??this.ex,s=TS[l],jt=o.jit||0,sd=this.rnd()*99,sy=o.sy||1,sz=o.sz||1,sx=o.sx||1;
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
const cv=$('gl'),gl=cv.getContext('webgl2',{antialias:bordeIni()===1,alpha:false,powerPreference:'high-performance'});
const GLSL='#version 300 es\nprecision highp float;precision highp int;precision highp sampler2DArray;precision highp sampler2DShadow;\n';
/* FLU = gráficos fluidos: menos texturas por punto, pocas luces y sombras livianas. Es lo normal en el teléfono */
let FLU=1;if(gl)escogeGraficos(gl);
/* ----- órdenes repetidas -----
   Cada orden al chip pasa por el navegador y en un teléfono cuesta. Si el dato es igual al que ya tenía, no se manda (video del dueño, 29 dic 2026: 41 cuadros en su A71). */
if(gl){const P=WebGL2RenderingContext.prototype,G1=(n,k)=>{const f=P[n].bind(gl);gl[n]=k===1?(l,a)=>{if(!l||l._v===a)return;l._v=a;f(l,a)}:k===2?(l,a,b)=>{if(!l||l._v===a&&l._w===b)return;l._v=a;l._w=b;f(l,a,b)}:(l,v)=>{if(!l)return;const c=l._c,n=v.length;if(c&&c.length===n){let i=0;while(i<n&&c[i]===v[i])i++;if(i===n)return;for(;i<n;i++)c[i]=v[i]}else l._c=Float64Array.from(v);f(l,v)}};
  G1('uniform1f',1);G1('uniform1i',1);G1('uniform2f',2);G1('uniform2fv',0);G1('uniform3fv',0);G1('uniform4fv',0);const v3=[0,0,0],v4=[0,0,0,0];gl.uniform3f=(l,a,b,c)=>{v3[0]=a;v3[1]=b;v3[2]=c;gl.uniform3fv(l,v3)};gl.uniform4f=(l,a,b,c,d)=>{v4[0]=a;v4[1]=b;v4[2]=c;v4[3]=d;gl.uniform4fv(l,v4)};
  {const f=P.uniformMatrix4fv.bind(gl);gl.uniformMatrix4fv=(l,t,v)=>{if(!l)return;if(v.length===16){const c=l._c;if(c){let i=0;while(i<16&&c[i]===v[i])i++;if(i===16)return;for(;i<16;i++)c[i]=v[i]}else l._c=Float32Array.from(v)}f(l,t,v)}}
  let pr=-1,va=-1,un=0,tx={};const limpia=()=>{pr=va=-1;tx={}};{const f=P.useProgram.bind(gl);gl.useProgram=p=>{if(p!==pr)f(pr=p)}}{const f=P.bindVertexArray.bind(gl);gl.bindVertexArray=v=>{if(v!==va)f(va=v)}}{const f=P.activeTexture.bind(gl);gl.activeTexture=u=>{if(u!==un)f(un=u)}}
  {const f=P.bindTexture.bind(gl);gl.bindTexture=(t,x)=>{const k=un*65536+t;if(tx[k]===x)return;tx[k]=x;f(t,x)}}for(const n of['deleteTexture','deleteVertexArray','deleteProgram']){const f=P[n].bind(gl);gl[n]=x=>{f(x);limpia()}}}
const MD=gl&&gl.getExtension('WEBGL_multi_draw');
function prog(vs,fs,def=''){const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const o=gl.createShader(t);gl.shaderSource(o,GLSL+(FLU?'#define FLU 1\n':'')+(SEG?'#define SEG 1\n':SOM?'':'#define NOSOM 1\n')+def+s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
  const u={};for(let i=0,n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i<n;i++){const k=gl.getActiveUniform(p,i).name.replace('[0]','');u[k]=gl.getUniformLocation(p,k)}return{p,u}}
const VS=`layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;layout(location=2)in vec3 aC;layout(location=3)in vec2 aU;layout(location=4)in vec2 aLr;
#define aL vec2(aLr.x,aLr.y*.05)
uniform mat4 uVP,uM,uSM;uniform mat4 uB[11];uniform int uSk;uniform float uT;
out vec3 vW,vN,vC;out vec2 vU;flat out float vL,vE;out vec4 vS;
void main(){vec4 p;vec3 n;vE=0.;
 if(uSk==1){mat4 b=uB[int(aLr.y*.05+.5)];p=b*vec4(aP,1.);n=mat3(b)*aN;}
 else{p=uM*vec4(aP,1.);n=mat3(uM)*aN;vE=aL.y;if(aL.y>2.5&&aL.y<3.5){float k=clamp(aP.y*.12,0.,.35);p.x+=sin(uT*1.6+p.x*.6+p.z*.4)*k*.35;p.z+=cos(uT*1.3+p.x*.4)*k*.25;}
  if(aL.y>3.5&&aL.y<4.5){float k=aU.x;p.xyz+=normalize(n)*sin(uT*5.+k*7.)*.14*k;}}
 vW=p.xyz;vN=normalize(n);vC=aC;vU=aU;vL=aL.x;vS=uSM*vec4(p.xyz+vN*.07,1.);gl_Position=uVP*p;}`;
const LIT=`uniform sampler2DArray uA,uN;uniform sampler2DShadow uS,uS2;uniform vec4 uD;uniform vec3 uSun,uSunC,uSky,uGnd,uFog,uEye,uFoc;uniform vec2 uFd;uniform vec4 uPL[8];uniform vec3 uPC[8];uniform float uNight;uniform vec4 uTint,uFi;uniform float uAl;uniform int uNL;
out vec4 O;
float shad(vec4 s){
#ifdef NOSOM
 return 1.;
#endif
 vec3 p=s.xyz/s.w*.5+.5;if(p.x<0.||p.y<0.||p.x>1.||p.y>1.||p.z>1.)return 1.;p.z-=.0006;float t=1./float(textureSize(uS,0).x),r;
#ifdef FLU
 r=mix((texture(uS,p+vec3(-.6,-.35,0)*t)+texture(uS,p+vec3(.6,.35,0)*t))*.5,1.,smoothstep(.40,.49,max(abs(p.x-.5),abs(p.y-.5))));
#else
 r=(texture(uS,p+vec3(-.7,-.4,0)*t)+texture(uS,p+vec3(.7,-.6,0)*t)+texture(uS,p+vec3(-.5,.8,0)*t)+texture(uS,p+vec3(.6,.6,0)*t))*.25;
#endif
 /* sombra de la gente, en su mapa chico */
 vec2 q=(p.xy-.5)*uD.x+uD.yz;if(uD.w>0.&&q.x>0.&&q.y>0.&&q.x<1.&&q.y<1.)r=min(r,mix(textureLod(uS2,vec3(q,p.z),0.),1.,smoothstep(.41,.49,max(abs(q.x-.5),abs(q.y-.5)))));return r;}
vec3 lit(vec3 a,vec3 n,vec3 w,vec4 sh,float gl,float ao){float d=max(dot(n,uSun),0.);float s=d>0.?shad(sh):0.;vec3 v=normalize(uEye-w);
 vec3 c=a*(uSunC*d*s+mix(uGnd,uSky,n.y*.5+.5)*ao);
#ifndef FLU
 vec3 h=normalize(uSun+v);c+=uSunC*s*gl*pow(max(dot(n,h),0.),42.)*1.4+uSky*gl*pow(1.-max(dot(n,v),0.),4.)*.5;
#endif
 for(int i=0;i<uNL;i++){vec3 q=uPL[i].xyz-w;float r=length(q),f=clamp(1.-r/uPL[i].w,0.,1.);c+=a*uPC[i]*f*f*(.35+.65*max(dot(n,q/r),0.));}
 return c;}
vec3 fin(vec3 c,vec3 w){float f=smoothstep(uFd.x,uFd.y,distance(w.xz,uFoc.xz));c=mix(c,uFog,f*.90);
 c*=.98;c=mix(vec3(dot(c,vec3(.3,.55,.15))),c,1.10);c=max(c,0.);c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));float g=dot(c,vec3(.3,.59,.11));c+=(c-g)*uFi.x+c*uFi.y+(c-.5)*uFi.z+vec3(uFi.w,0.,-uFi.w);return mix(clamp(c,0.,1.),uTint.rgb,uTint.a);}
vec3 bump(vec3 N,vec3 P,vec2 uv,vec3 t){vec3 a=dFdx(P),b=dFdy(P);vec2 c=dFdx(uv),d=dFdy(uv);vec3 p=cross(b,N),q=cross(N,a);vec3 T=p*c.x+q*d.x,B=p*c.y+q*d.y;float m=max(dot(T,T),dot(B,B));if(m<1e-12)return N;float i=inversesqrt(m);return normalize(T*i*t.x+B*i*t.y+N*t.z);}
`;
const RUIDO=`
float az2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float ru2(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(az2(i),az2(i+vec2(1,0)),f.x),mix(az2(i+vec2(0,1)),az2(i+vec2(1,1)),f.x),f.y);}
`;
const FS=`uniform vec4 uCer;in vec3 vW,vN,vC;in vec2 vU;flat in float vL,vE;in vec4 vS;uniform int uSk;uniform float uT;`+LIT+RUIDO+`
void main(){vec4 a=texture(uA,vec3(vU,vL));vec3 N=normalize(vN);
#ifdef ALFA
 float al=clamp((a.a-.38)/max(fwidth(a.a),.0001)+.5,0.,1.);if(al<.02)discard;
 if(uCer.w>0.){vec3 q=vW-uEye;float d=length(q);if(d<uCer.w){float l=length(q-uCer.xyz*dot(q,uCer.xyz)),k=max(min(smoothstep(.95,1.,d/uCer.w),1.),smoothstep(2.2,2.4,l)*smoothstep(1.4,1.6,d));if(k<.05+.9*fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584)))))discard;}}
#endif
#ifdef FLU
 vec4 t=vec4(0);vec3 n=N;
#else
 vec4 t=texture(uN,vec3(vU,vL));vec3 n=bump(N,vW,vU,t.xyz*2.-1.);
#endif

 vec3 c=a.rgb*vC;
#ifndef ALFA
 /* las paredes no son de un solo tono: el sol las gasta, el agua baja y el piso las salpica */
 if(uSk==0&&vE<.5&&abs(N.y)<.5&&(vL>6.5&&vL<7.5||vL>.5&&vL<1.5||vL>17.5&&vL<18.5)){float hu=abs(N.x)>.6?vW.z:vW.x;float m1=texture(uA,vec3(hu*.045,vW.y*.07,8.)).a,m2=texture(uA,vec3(hu*.31,vW.y*.085,9.)).a;if(vL>6.5&&vL<7.5)c=mix(vec3(dot(c,vec3(.3,.55,.15))),c,.84);
  c*=mix(.80,1.09,smoothstep(.28,.72,m1));c=mix(c,c*vec3(.66,.60,.50),smoothstep(.56,.80,m2)*.36);c=mix(c,c*vec3(.60,.52,.42),(1.-smoothstep(.15,1.5,vW.y+(m2-.5)*2.2))*.5);}
#endif
 bool la=vL>19.5&&vL<25.5||vL>28.5;if(la)c=a.rgb*mix(vec3(1),vC,a.a);
#ifdef ESP
 if(vL>16.5&&vL<17.5){vec4 g=texture(uA,vec3(vW.xz*.11,8.));c=mix(c,g.rgb*vec3(.60,.62,.50),smoothstep(.74,.90,N.y+(g.a-.5)*.4));}
#endif
 float ao=uSk==1?mix(.6,1.,smoothstep(0.,1.1,vW.y)):mix(.66,1.,smoothstep(-.1,1.4,vW.y+N.y*.6));
 if(uSk==0&&vE<.5){float g=1.-smoothstep(0.,.8,vW.y);c=mix(c,c*vec3(.72,.62,.50),g*.5*(1.-abs(N.y)));}
#ifdef ESP
 /* agua: hecha con ruido, sin textura, para que no se repita. vC.r = qué tan hondo, vC.g = 1 mar o 0 fuente, vC.b = 0 chorro */
 if(vE>4.5&&vE<5.5){vec2 q=vW.xz;float D=distance(vW,uEye),s=shad(vS);vec3 v=normalize(uEye-vW);
  if(vC.b<.5){float a=ru2(vec2(vU.x*5.,vU.y*3.2-uT*5.5)),b=ru2(vec2(vU.x*11.,vU.y*9.-uT*11.));if(a*.65+b*.35<.34+vU.y*.10)discard;O=vec4(fin(mix(vec3(.50,.68,.74),vec3(.95),b)*(uSunC*.42*mix(.6,1.,s)+uSky*.75),vW),1.);return;}
  float mar=step(.5,vC.g),h=vC.r;vec3 m,hon;float es=0.,le=smoothstep(260.,25.,D);
  if(mar>.5){float g=ru2(q*.018+vec2(uT*.010,-uT*.007)),t=uT*.55;vec2 w=q+vec2(ru2(q*.05+t*.1),ru2(q.yx*.05-t*.1))*7.;
   float a1=ru2(w*vec2(.16,.30)+vec2(t*.55,t*.25)),a2=ru2(w.yx*vec2(.42,.27)-vec2(t*.4,t*.65)),a3=ru2(w*1.35+vec2(-t*1.1,t*.8)),e=.012+D*.0012;
   float f=ru2(w*vec2(.16,.30)+vec2(t*.55+.25,t*.25)),k=ru2(w*vec2(.16,.30)+vec2(t*.55,t*.25+.25));
   m=normalize(vec3((a1-f)*1.5*le+(a3-.5)*.22*le,1.,(a1-k)*1.5*le+(a2-.5)*.24*le));
   vec3 ba=vec3(.105,.300,.275),me=vec3(.018,.150,.190),fo=vec3(.006,.052,.098);hon=mix(ba,me,smoothstep(.0,.30,h+(g-.5)*.12));hon=mix(hon,fo,smoothstep(.22,1.,h+(g-.5)*.30));hon*=mix(1.,.80+.42*(a1*.6+a2*.4),le*.8+.2);
   /* espuma: una franja en la orilla y dos olas que llegan y se deshacen */float o=h*42.+(a2-.5)*2.2+(g-.5)*3.,p1=fract(uT*.085),ro=ru2(q*.55+t)*.6+ru2(q*1.7-t)*.4;
   es=smoothstep(1.5,.2,o)*smoothstep(.22,.55,ro+.12);for(int i=0;i<2;i++){float p=fract(p1+float(i)*.5),c=(1.-p)*9.;es=max(es,smoothstep(.95,.1,abs(o-c))*smoothstep(.40,.66,ro)*sin(p*3.1416)*.85);}
   es=max(es,smoothstep(.70,.86,a2*.35+a3*.65)*smoothstep(.55,.8,a1)*.28*smoothstep(.2,.6,h)*le);
  }else{float t=uT*1.5;float a1=ru2(q*2.1+vec2(t*.5,-t*.4)),a2=ru2(q*4.6-vec2(t*.7,t*.5)),f=ru2(q*2.1+vec2(t*.5+.3,-t*.4)),k=ru2(q*2.1+vec2(t*.5,-t*.4+.3));m=normalize(vec3((a1-f)*.9+(a2-.5)*.25,1.,(a1-k)*.9+(a2-.5)*.2));
   hon=mix(vec3(.045,.200,.225),vec3(.100,.330,.345),a1*.6+a2*.4);float ca=1.-abs(a1+a2-1.)*3.2;hon+=vec3(.05,.10,.10)*pow(max(ca,0.),3.)*mix(.4,1.,s);es=vC.r*smoothstep(.42,.70,a2*.6+a1*.4);}
  float fr=pow(1.-max(dot(m,v),0.),5.);vec3 r=hon*(uSunC*max(uSun.y,0.)*mix(.55,1.,s)+uSky);
  r=mix(r,mix(uFog*1.05,uSky*1.15,.55),clamp(.03+fr*.62,0.,.50));r+=uSunC*pow(max(dot(m,normalize(uSun+v)),0.),mix(90.,320.,le))*mix(.05,.26,le)*mix(.45,1.,mar)*s;
  r=mix(r,vec3(.86,.90,.90)*(uSunC*.50*mix(.6,1.,s)+uSky*.8),es*.85);O=vec4(fin(r,vW),1.);return;}
#endif
 vec3 r=lit(c,n,vW,vS,t.w,ao);
#ifdef ALFA
 /* la luz pasa a través de las hojas cuando miras hacia el sol */r+=c*uSunC*.30*pow(max(dot(normalize(vW-uEye),uSun),0.),2.);
#endif
 /* lo de adentro de las casas: de noche tiene su luz puesta, no depende de qué tan cerca esté uno */if(vE>.2&&vE<.45)r+=c*vec3(1.25,.90,.52)*uNight*(vE>.35?1.25:1.);
 if(vE>.5&&vE<1.5)r=vC*1.7;else if(vE>1.5&&vE<2.5)r=la?r+c*vec3(2.6,1.7,.8)*uNight*(1.-a.a):mix(r*vec3(.5,.6,.68),vC*2.,uNight);
#ifdef ESP
 if(vE>5.5&&vE<8.5){vec3 v=normalize(uEye-vW),q=reflect(-v,N);float k=vE<6.95?clamp(1.-(vE-6.)*1.18,0.,1.):1.,fr=pow(1.-max(dot(N,v),0.),4.),so=smoothstep(.985,.999,dot(q,uSun))*max(0.,dot(N,uSun)+.2);vec3 e=mix(uGnd*.55,mix(uFog*1.05,uSky*1.25,smoothstep(.05,.7,q.y)),smoothstep(-.06,.10,q.y));
  if(vE<6.95){if(k<.12){vec4 o=texture(uA,vec3((vW.xz+vW.yy*.8)*.33,9.)),h=texture(uA,vec3((vW.zx-vW.yy*.6)*.11,8.));float ox=smoothstep(.50,.72,o.a*.6+h.a*.55);r=lit(mix(c,vec3(.17,.070,.030)*(.6+.8*o.a),ox*.85),n,vW,vS,0.,ao);}r+=e*(.045+.50*fr)*k+uSunC*so*k*k*1.6;}
  else if(vE<7.5)r=vC*.6*(uSky+uSunC*.12)+e*(.10+.72*fr)+uSunC*so*2.2;
  else r=vC*(e*1.25+uSunC*so*2.)*mix(.8,1.,ao);}
#endif
 O=vec4(fin(r,vW),uAl);
#ifdef ALFA
 O.a=al;
#endif
}`;
const GVS=`layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;uniform mat4 uVP,uSM;out vec3 vW,vN;out vec4 vS;void main(){vW=aP;vN=aN;vS=uSM*vec4(aP+vec3(0,.05,0),1.);gl_Position=uVP*vec4(aP,1.);}`;
const GFS=`in vec3 vW,vN;in vec4 vS;uniform sampler2D uMk,uDc;uniform float uWs,uAr;uniform vec2 uOf;`+LIT+`
void main(){vec2 p=vW.xz,q=(p-uOf)/uWs+.5;vec3 N=normalize(vN);float cu=(1.-N.y)*1.5;vec2 u=p*.21,v=mat2(.8,.6,-.6,.8)*p*.047;
 vec3 c;
#ifdef FLU
 vec2 ax=dFdx(p),ay=dFdy(p);float o1=texture(uA,vec3(u*.75,9.)).a,big=texture(uA,vec3(v,8.)).a,b2=big*.7+.15;vec4 m=texture(uMk,q+(vec2(o1,big)-.5)*1.5/uWs);
 float fd=smoothstep(.34,.66,m.g+cu+(o1-.5)*.8+(big-.5)*.7+.10),fk=smoothstep(.44,.56,m.r+(o1-.5)*.10),fh=smoothstep(.46,.54,m.b);
 c=vec3(0);if(fk<.995){if(fh<.995){if(fd<.995){vec4 g=textureGrad(uA,vec3(u,8.),ax*.21,ay*.21);vec3 cg=g.rgb*mix(vec3(1.06,.98,.78),vec3(.82,.93,.80),smoothstep(.3,.7,big))*(.62+.3*b2);c=mix(vec3(dot(cg,vec3(.35,.5,.15))),cg,.74)*vec3(1.05,.98,.96);}
   if(fd>.005){vec4 d=textureGrad(uA,vec3(u*.75,9.),ax*.1575,ay*.1575);c=mix(c,mix(vec3(dot(d.rgb,vec3(.4,.4,.2))),d.rgb,.82)*(.54+.26*b2),fd);}}
  if(fh>.005){vec4 h=textureGrad(uA,vec3(p*.27,19.),ax*.27,ay*.27);c=mix(c,h.rgb*vec3(.43,.41,.38),fh);}}
 if(fk>.005){vec4 k=textureGrad(uA,vec3(p*.12,10.),ax*.12,ay*.12);c=mix(c,k.rgb*(.80+.3*b2),fk);}
#else
 vec4 g=texture(uA,vec3(u,8.)),d=texture(uA,vec3(u*.75,9.)),k=texture(uA,vec3(p*.12,10.));vec4 m=texture(uMk,q+(vec2(d.a,texture(uA,vec3(u.yx*1.3,9.)).a)-.5)*1.5/uWs),h=texture(uA,vec3(p*.27,19.));float big=texture(uA,vec3(v,8.)).a,b2=texture(uA,vec3(v*.37,9.)).a;
 vec3 cg=g.rgb*mix(vec3(1.06,.98,.78),vec3(.82,.93,.80),smoothstep(.3,.7,big))*(.62+.3*b2);cg=mix(vec3(dot(cg,vec3(.35,.5,.15))),cg,.74)*vec3(1.05,.98,.96);
 float fd=smoothstep(.34,.66,m.g+cu+(d.a-.5)*.8+(big-.5)*.7+.10),fk=smoothstep(.44,.56,m.r+(k.a-.5)*.10),fh=smoothstep(.46,.54,m.b);
 c=mix(cg,mix(vec3(dot(d.rgb,vec3(.4,.4,.2))),d.rgb,.82)*(.54+.26*b2),fd);c=mix(c,h.rgb*vec3(.43,.41,.38),fh);c=mix(c,k.rgb*(.80+.3*b2),fk);
#endif
 /* playa: arena clara en lo bajo, mojada junto al agua */if(uAr>.5){float ar=smoothstep(.95,.30,vW.y)*smoothstep(.30,.62,m.g+(big-.5)*.5);vec3 sa=mix(vec3(.36,.285,.175),vec3(.43,.35,.225),big)*(.92+.16*texture(uA,vec3(u*1.7,9.)).a);sa=mix(sa,sa*vec3(.52,.50,.48),smoothstep(.34,.10,vW.y));c=mix(c,sa,ar);}
 vec4 dc=texture(uDc,q);c=mix(c,dc.rgb,dc.a*mix(1.,.9,step(.35,dc.r)));
#ifndef FLU
 vec3 n=mix(mix(texture(uN,vec3(u,8.)).xyz,texture(uN,vec3(u*.75,9.)).xyz,fd),texture(uN,vec3(p*.27,19.)).xyz,fh);n=mix(n,texture(uN,vec3(p*.12,10.)).xyz,fk)*2.-1.;N=normalize(N*n.z*1.3+vec3(n.x,0,n.y));
#endif
 O=vec4(fin(lit(c,N,vW,vS,0.,1.),vW),1.);}
`;
const PVS=`layout(location=0)in vec3 aP;layout(location=1)in vec2 aU;layout(location=2)in vec4 aC;uniform mat4 uVP;out vec2 vU;out vec4 vC;void main(){vU=aU;vC=aC;gl_Position=uVP*vec4(aP,1.);}`;
const PFS=`in vec2 vU;in vec4 vC;out vec4 O;void main(){float d=length(vU);float a=smoothstep(1.,.15,d);O=vC*a;}`;

const KVS=`out vec2 vP;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);vP=p;gl_Position=vec4(p,1.,1.);}`;
const KFS=`in vec2 vP;uniform vec3 uR,uU,uF;uniform vec2 uTa;uniform float uT;uniform sampler2D uCi;`+LIT+`
void main(){vec3 d=normalize(uF+uR*vP.x*uTa.x+uU*vP.y*uTa.y);float h=max(d.y,0.),day=1.-uNight,sd=max(dot(d,uSun),0.);
 vec3 ze=mix(vec3(.012,.02,.05),vec3(.10,.24,.56),day),ho=uFog*1.12+vec3(.05,.05,.04)*day;vec3 c=mix(ho,ze,1.-exp(-h*4.2));
 float ta=smoothstep(.0,.6,uSunC.r-uSunC.b-.7);c+=uSunC*(pow(sd,6.)*.10+pow(sd,60.)*.25)*mix(.5,1.,ta)*day;c+=vec3(1.,.9,.7)*smoothstep(.9988,.9994,sd)*3.*day+vec3(.8,.85,1.)*smoothstep(.9990,.9994,sd)*uNight;
 float el=asin(clamp(d.y,0.,1.))/1.2;vec4 nu=textureLod(uCi,vec2(atan(d.x,d.z)/6.2831853+uT*.0004,1.-el),0.);float k=nu.r*smoothstep(.0,.05,el)*step(el,.995);
 vec3 cl=mix(uSky*.80+ho*.25,uSunC*.52+uSky*.42,smoothstep(.55,1.,nu.g));cl=mix(ho*1.05,cl,smoothstep(0.,.35,el)*.75+.25);c=mix(c,cl,k*(.22+.75*day));
 if(d.y>.02){vec2 g=floor(d.xz/(d.y+.12)*90.);float s=fract(sin(dot(g,vec2(12.9898,78.233)))*43758.5453);c+=vec3(.8,.85,1.)*step(.9975,s)*uNight*(1.-k)*smoothstep(.22,.5,d.y)*.7;}
 O=vec4(fin(c,uFoc),1.);}`;
const G={vp:M4.id(),eye:[0,0,0],foc:[0,0,0],sh:null,draws:0,cal:[],esp:[]};
let P,PE1,PG,PP,PS,PK,PA,PSA;
function initGL(){
  const v=SEG?VSs:VS,f=SEG?FSs:FS;P=prog(v,f);PE1=prog(v,f,'#define ESP 1\n');PG=prog(SEG?GVSs:GVS,SEG?GFSs:GFS);PP=prog(PVS,PFS);PK=prog(KVS,SEG?KFSs:KFS);G.nva=gl.createVertexArray();PA=prog(v,f,'#define ALFA 1\n');if(!SOM)PS=PSA=null;else {PS=prog(VS,'in vec3 vW;void main(){}');PSA=prog(VS,'in vec2 vU;flat in float vL;uniform sampler2DArray uA;void main(){if(texture(uA,vec3(vU,vL)).a<.38)discard;}');}
  gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);
  G.pb=gl.createBuffer();G.pva=gl.createVertexArray();gl.bindVertexArray(G.pva);gl.bindBuffer(gl.ARRAY_BUFFER,G.pb);
  [[0,3,0],[1,2,12],[2,4,20]].forEach(([i,n,o])=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,36,o)});
}
function shadowMap(n){if(!SOM)n=SEG?4:16;for(const k of['','2'])if(G['sh'+k]){gl.deleteTexture(G['st'+k]);gl.deleteFramebuffer(G['sh'+k])}
  const haz=(k,n)=>{G['sn'+k]=n;const t=G['st'+k]=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,n,n);
    for(const[a,v]of[[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,v);
    G['sh'+k]=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,G['sh'+k]);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,t,0);gl.drawBuffers([gl.NONE]);gl.bindFramebuffer(gl.FRAMEBUFFER,null)};
  haz('',n);haz('2',!SOM?n:FLU?768:1024);G.clave=''}
/* Los puntos repetidos se guardan una sola vez y ocupan 32 bytes: el teléfono lee tres veces menos datos por cuadro.
   Orden de los índices: [normal][especial: agua, pintura, vidrio, cromo y roca][hojas]. hueso: el último número es un hueso, no un brillo */
const HF=new Float32Array(1),HI=new Int32Array(HF.buffer),mitad=v=>{HF[0]=v;const x=HI[0],s=x>>>16&0x8000,e=(x>>>23&255)-112;if(e<=0)return s;if(e>30)return s|0x7bff;return s|e<<10|x>>>13&1023};
/* ----- nada parpadea -----
   Dos caras casi en el mismo plano se pelean por salir delante y parpadean. Al armar un lugar se buscan todas, entre todas sus mallas, y la de encima se sube unos milímetros.
   L: mallas que se ven juntas; L[i].fijas=1 no se mueve. m: cuánto aire queda. Revisado con fuente/pruebas/encimadas.py */
function separa(L,m=.006,piso=0){let N=0;for(const B of L)N+=(B.v.length+B.al.length)/39;const X=new Float64Array(N),F=new Float64Array(N),A=new Int32Array(N),K=new Int32Array(N),BB=new Float32Array(N*4),V=[],VI=new Uint16Array(N),FX=new Uint8Array(N),NV=new Float32Array(N*3),G=new Map();let n=0;
  for(const B of L)for(const v of[B.v,B.al]){if(!v.length)continue;const vi=V.length;V.push(v);for(let i=0;i<v.length;i+=39){const ex=v[i+12];if(ex>2.5&&ex<4.6)continue;const ax=v[i],ay=v[i+1],az=v[i+2],ux=v[i+13]-ax,uy=v[i+14]-ay,uz=v[i+15]-az,wx=v[i+26]-ax,wy=v[i+27]-ay,wz=v[i+28]-az;let nx=uy*wz-uz*wy,ny=uz*wx-ux*wz,nz=ux*wy-uy*wx;const a=Math.sqrt(nx*nx+ny*ny+nz*nz);if(a<.008)continue;nx/=a;ny/=a;nz/=a;
      /* las dos mitades de un cuadro van juntas */let q=0;const j=i+39;if(j<v.length&&v[j]===ax&&v[j+1]===ay&&v[j+2]===az&&v[j+13]===v[i+26]&&v[j+14]===v[i+27]&&v[j+15]===v[i+28]){const px=v[j+26]-ax,py=v[j+27]-ay,pz=v[j+28]-az;if(Math.abs(px*nx+py*ny+pz*nz)<.0006)q=1}
      const d=nx*ax+ny*ay+nz*az,e=Math.abs(ny)>.6?0:Math.abs(nx)>.6?1:2;X[n]=d;F[n]=d;A[n]=i;K[n]=q;VI[n]=vi;FX[n]=B.fijas?1:0;NV[n*3]=nx;NV[n*3+1]=ny;NV[n*3+2]=nz;let u0=1e9,u1=-1e9,w0=1e9,w1=-1e9;for(const o of q?[i,i+13,i+26,j+26]:[i,i+13,i+26]){const u=e===1?v[o+2]:v[o],w=e===0?v[o+2]:v[o+1];if(u<u0)u0=u;if(u>u1)u1=u;if(w<w0)w0=w;if(w>w1)w1=w}BB[n*4]=u0;BB[n*4+1]=u1;BB[n*4+2]=w0;BB[n*4+3]=w1;
      if(piso&&ny>.995&&d>-.014&&d<.012&&!B.fijas)F[n]=X[n]=.014;/* a ras del suelo */
      const k=((nx*40+40.37|0)*6561+(ny*40+40.37|0)*81+(nz*40+40.37|0));let g=G.get(k);if(!g)G.set(k,g=[]);g.push(n);n++;if(q)i+=39}}
  const P=new Float64Array(8),Q=new Float64Array(8),pu=(f,o)=>{const v=V[VI[f]],i=A[f],ny=NV[f*3+1],nx=NV[f*3],e=Math.abs(ny)>.6?0:Math.abs(nx)>.6?1:2,c=K[f]?4:3;for(let k=0;k<c;k++){const p=k<3?i+k*13:i+65;o[k*2]=e===1?v[p+2]:v[p];o[k*2+1]=e===0?v[p+2]:v[p+1]}return c};
  const aparte=(P,a,Q,b)=>{for(let i=0,j=a-1;i<a;j=i++){const ex=P[i*2]-P[j*2],ey=P[i*2+1]-P[j*2+1],l=Math.sqrt(ex*ex+ey*ey);if(l<1e-5)continue;const nx=-ey/l,ny=ex/l;let p0=1e9,p1=-1e9,q0=1e9,q1=-1e9;for(let k=0;k<a;k++){const t=P[k*2]*nx+P[k*2+1]*ny;if(t<p0)p0=t;if(t>p1)p1=t}for(let k=0;k<b;k++){const t=Q[k*2]*nx+Q[k*2+1]*ny;if(t<q0)q0=t;if(t>q1)q1=t}if(p1-q0<.03||q1-p0<.03)return 1}return 0};
  let t=0;const C=16;for(const g of G.values()){if(g.length<2)continue;g.sort((a,b)=>X[a]-X[b]||a-b);const ve=m*5,T=new Map();/* vecinas por cuadros de 16 m, para no comparar todo con todo */
    for(const f of g){const b=f*4,u0=BB[b],u1=BB[b+1],w0=BB[b+2],w1=BB[b+3],d=X[f];let lo=d,np=0,ce=[];for(let i=Math.floor(u0/C);i<=Math.floor(u1/C);i++)for(let j=Math.floor(w0/C);j<=Math.floor(w1/C);j++)ce.push(i*4096+j);
      let va=F[f];for(const c of ce){const l=T.get(c);if(!l)continue;let s=0;while(s<l.length&&X[l[s]]<d-ve)s++;if(s)l.splice(0,s);for(let z=0;z<l.length;z++){const h=l[z],k=h*4;if(BB[k+1]-u0<.03||u1-BB[k]<.03||BB[k+3]-w0<.03||w1-BB[k+2]<.03)continue;if(va-F[h]>=m-1e-5)continue;if(!np)np=pu(f,P);const nq=pu(h,Q);if(aparte(P,np,Q,nq)||aparte(Q,nq,P,np))continue;if(FX[f]){if(!FX[h])F[h]=d-m}else va=F[h]+m}}
      F[f]=va;for(const c of ce){const l=T.get(c);l?l.push(f):T.set(c,[f])}}}
  for(let f=0;f<n;f++){const e=F[f]-X[f];if(!e&&!(piso&&X[f]===.014))continue;const v=V[VI[f]],i=A[f],c=K[f]?6:3,y=piso&&X[f]===.014?F[f]-(NV[f*3]*v[i]+NV[f*3+1]*v[i+1]+NV[f*3+2]*v[i+2]):e;for(let k=0;k<c;k++){const p=i+k*13;v[p]+=NV[f*3]*y;v[p+1]+=NV[f*3+1]*y;v[p+2]+=NV[f*3+2]*y}t++}return t}
let mesh=function(b,hueso){if(!hueso&&b.v&&!b.sep&&!b.fino&&b.v.length<1.2e6){b.sep=1;if(!b.al)b.al=[];separa([b],.010)}const V=[b.v,b.al||[]],N=(V[0].length+V[1].length)/13,A=new ArrayBuffer(N*32),F=new Float32Array(A),U=new Uint32Array(A),B8=new Int8Array(A),U8=new Uint8Array(A),U16=new Uint16Array(A);let tam=16;while(tam<N*2)tam*=2;const H=new Int32Array(tam).fill(-1),I=[[],[],[],[]];let nv=0,x0=1e9,x1=-1e9,y1=0,z0=1e9,z1=-1e9;
  for(let g=0;g<2;g++){const v=V[g];for(let i=0;i<v.length;i+=13){const f=nv*8,o=nv*32,x=v[i],y=v[i+1],z=v[i+2],fi=v[i+11]>63,l=v[i+11]&63,ex=v[i+12];F[f]=x;F[f+1]=y;F[f+2]=z;B8[o+12]=Math.round(v[i+3]*127);B8[o+13]=Math.round(v[i+4]*127);B8[o+14]=Math.round(v[i+5]*127);B8[o+15]=0;U16[o/2+8]=mitad(v[i+6]);U16[o/2+9]=mitad(v[i+7]);U16[o/2+10]=mitad(v[i+8]);U8[o+22]=l;U8[o+23]=Math.round(ex*20);F[f+6]=v[i+9];F[f+7]=v[i+10];
      if(x<x0)x0=x;if(x>x1)x1=x;if(y>y1)y1=y;if(z<z0)z0=z;if(z>z1)z1=z;
      let h=0;for(let k=0;k<8;k++){h=Math.imul(h^U[f+k],0x9E3779B1);h^=h>>>15}h&=tam-1;let q;while((q=H[h])>=0){const a=q*8;if(U[a]===U[f]&&U[a+1]===U[f+1]&&U[a+2]===U[f+2]&&U[a+3]===U[f+3]&&U[a+4]===U[f+4]&&U[a+5]===U[f+5]&&U[a+6]===U[f+6]&&U[a+7]===U[f+7])break;h=h+1&tam-1}if(q<0){q=nv;H[h]=nv++}I[g?2:!hueso&&(ex>=4.5||l===17)?1:fi?3:0].push(q)}}
  const nf=I[3].length,n=nf+I[0].length,ns=I[1].length,na=I[2].length,T=nv<65536?Uint16Array:Uint32Array,X=new T(n+ns+na);X.set(I[3]);X.set(I[0],nf);X.set(I[1],n);X.set(I[2],n+ns);
  const va=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,U8.subarray(0,nv*32),gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,X,gl.STATIC_DRAW);
  for(const[i,k,t,r,o]of[[0,3,gl.FLOAT,false,0],[1,3,gl.BYTE,true,12],[2,3,gl.HALF_FLOAT,false,16],[3,2,gl.FLOAT,false,24],[4,2,gl.UNSIGNED_BYTE,false,22]]){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,k,t,r,32,o)}gl.bindVertexArray(null);
  return{va,vb,ib,X,nv,o:0,n,nf,ns,na,it:T===Uint16Array?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT,ib2:T.BYTES_PER_ELEMENT,c:[(x0+x1)/2,y1/2,(z0+z1)/2],r:N?hyp(x1-x0,y1,z1-z0)/2:0,rh:N?Math.min(x1-x0,z1-z0)/2:0,h:y1}};
/* dibuja una parte de la malla: 0 normal, 1 especial, 2 hojas, 3 normal y especial juntas (sombras) */
const traza=(m,p=0)=>{const n=p===4?m.n-m.nf+m.ns:p===3?m.n+m.ns:p===2?m.na:p?m.ns:m.n;if(!n)return;gl.bindVertexArray(m.va);gl.drawElements(gl.TRIANGLES,n,m.it,(m.o+(p===2?m.n+m.ns:p===1?m.n:p===4?m.nf:0))*m.ib2)};
/* ----- lo fijo de un lugar, todo junto -----
   Las piezas que no se mueven se guardan en un solo sitio del chip: cientos de órdenes de dibujar pasan a ser tres o cuatro. atr: cómo está escrita cada punta; paso: cuántos bytes ocupa */
const ATR=[[0,3,'FLOAT',false,0],[1,3,'BYTE',true,12],[2,3,'HALF_FLOAT',false,16],[3,2,'FLOAT',false,24],[4,2,'UNSIGNED_BYTE',false,22]];
function almacen(L,paso=32,atr=ATR){L=[...new Set(L)].filter(m=>m&&m.X&&m.nv&&!m.alm);if(L.length<2)return null;let nv=0,ni=0;for(const m of L){nv+=m.nv;ni+=m.X.length}
  const A={va:gl.createVertexArray(),vb:gl.createBuffer(),ib:gl.createBuffer()},I=new Uint32Array(ni);gl.bindBuffer(gl.COPY_WRITE_BUFFER,A.vb);gl.bufferData(gl.COPY_WRITE_BUFFER,nv*paso,gl.STATIC_DRAW);let v=0,o=0;
  for(const m of L){gl.bindBuffer(gl.COPY_READ_BUFFER,m.vb);gl.copyBufferSubData(gl.COPY_READ_BUFFER,gl.COPY_WRITE_BUFFER,0,v*paso,m.nv*paso);const X=m.X;for(let i=0;i<X.length;i++)I[o+i]=X[i]+v;m.o=o;v+=m.nv;o+=X.length;m.X=null;gl.deleteVertexArray(m.va);gl.deleteBuffer(m.vb);gl.deleteBuffer(m.ib);m.alm=A;m.va=A.va;m.vb=m.ib=null;m.it=gl.UNSIGNED_INT;m.ib2=4}
  gl.bindBuffer(gl.COPY_READ_BUFFER,null);gl.bindBuffer(gl.COPY_WRITE_BUFFER,null);gl.bindVertexArray(A.va);gl.bindBuffer(gl.ARRAY_BUFFER,A.vb);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,A.ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,I,gl.STATIC_DRAW);for(const[i,k,t,r,q]of atr){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,k,gl[t],r,paso,q)}gl.bindVertexArray(null);return A}
const sueltaAlm=A=>{if(A){gl.deleteVertexArray(A.va);gl.deleteBuffer(A.vb);gl.deleteBuffer(A.ib)}};
/* junta las piezas fijas de un lugar y sus partes: E.alm */
function juntaFijo(E){E.alm=almacen(E.items.filter(quietoI).map(o=>o.m));for(const o of E.items)if(o.m&&o.m.X)o.m.X=null;return E}
const quietoI=o=>o.fijo&&!o.x&&!o.z&&!o.y&&!o.ry&&(o.sy==null||o.sy===1)&&!o.tint;
/* listas de pedazos por dibujar */
class Tanda{constructor(){this.c=new Int32Array(2048);this.d=new Int32Array(2048);this.n=0;this.va=null}
  pon(m,p){const n=p===4?m.n-m.nf+m.ns:p===2?m.na:p===1?m.ns:m.n;if(!n)return;if(this.n>=2048)this.sale();this.va=m.va;this.c[this.n]=n;this.d[this.n++]=(m.o+(p===2?m.n+m.ns:p===1?m.n:p===4?m.nf:0))*4}
  sale(){const n=this.n;if(!n)return;this.n=0;gl.bindVertexArray(this.va);if(MD)MD.multiDrawElementsWEBGL(gl.TRIANGLES,this.c,0,gl.UNSIGNED_INT,this.d,0,n);else for(let i=0;i<n;i++)gl.drawElements(gl.TRIANGLES,this.c[i],gl.UNSIGNED_INT,this.d[i])}}
const TNn=new Tanda(),TNe=new Tanda(),TNh=new Tanda(),TNs=new Tanda();
const freeMesh=m=>{if(m&&!m.alm){gl.deleteVertexArray(m.va);gl.deleteBuffer(m.vb);gl.deleteBuffer(m.ib)}};

/* ----- texturas procedurales ----- */
let TN=512;
const imagen=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(Error(u));i.src=u});
async function makeTextures(prog){ // láminas pintadas con fuente/arte/texturas.py: 5x5 cuadros de 512
  if(!GQ.tex)TN=256;const TF=512,pv='?v='+(window.VERSION_P||0),[ic,ia,ci]=await Promise.all(['tx_c','tx_a','cielo'].map(n=>imagen('p/'+n+'.webp'+pv)));await prog(.3);
  const A=gl.createTexture(),N=gl.createTexture(),NT2=31;
  for(const[t,f,q]of[[A,SEG?gl.RGBA8:gl.SRGB8_ALPHA8,TN],[N,gl.RGBA8,FLU?1:TN]]){gl.bindTexture(gl.TEXTURE_2D_ARRAY,t);gl.texStorage3D(gl.TEXTURE_2D_ARRAY,Math.log2(q)+1,f,q,q,NT2)}
  const cc=document.createElement('canvas');cc.width=cc.height=TN;const cx=cc.getContext('2d',{willReadFrequently:true}),lee=(im,l)=>{cx.drawImage(im,l%5*TF,(l/5|0)*TF,TF,TF,0,0,TN,TN);return cx.getImageData(0,0,TN,TN).data};
  const b=new Uint8Array(TN*TN*4),nor=(d,l)=>{if(FLU)return;const h=i=>(d[i*4]+d[i*4+1]*1.4+d[i*4+2]*.6)/765;for(let y=0,i=0;y<TN;y++)for(let x=0;x<TN;x++,i++){const dx=(h(y*TN+(x+511)%TN)-h(y*TN+(x+1)%TN))*2.6,dy=(h((y+511)%TN*TN+x)-h((y+1)%TN*TN+x))*2.6,q=1/Math.sqrt(dx*dx+dy*dy+1);b[i*4]=(dx*q*.5+.5)*255;b[i*4+1]=(dy*q*.5+.5)*255;b[i*4+2]=(q*.5+.5)*255;b[i*4+3]=l===13?200:l===11?70:12}gl.bindTexture(gl.TEXTURE_2D_ARRAY,N);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,l,TN,TN,1,gl.RGBA,gl.UNSIGNED_BYTE,b)};
  for(let l=0;l<NT2;l++){if(l===14)continue;const d=lee(ic,l),e=lee(ia,l);for(let i=3;i<d.length;i+=4)d[i]=e[i-3];gl.bindTexture(gl.TEXTURE_2D_ARRAY,A);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,l,TN,TN,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(d.buffer));nor(d,l);if(l%4===3)await prog(.3+.4*l/NT2)}
  G.tC=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,G.tC);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,ci);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  { // letreros de las calles
    const c=document.createElement('canvas');c.width=c.height=TN;const x=c.getContext('2d');x.scale(TN/TF,TN/TF);const T=[['COLMADO EL PRIMO','#e8b52c','#8c1f16'],['FARMACIA','#e9e6da','#23784a'],['HOSPITAL','#e9e6da','#1f4e86'],['BOMBA DE GAS','#c03423','#f4ead0'],['ALMACÉN 7','#4b5a63','#e6e0cc'],['BANCA LA SUERTE','#1f5b93','#f4d64a'],['SALÓN YUDELKA','#b9467c','#fbe9f0'],['NO HAY AGUA','#cfc7b2','#9b1d14']];
    T.forEach((t,i)=>{const y=i*64;x.fillStyle=t[1];x.fillRect(0,y,TF,64);x.fillStyle=t[2];x.fillRect(0,y,TF,4);x.fillRect(0,y+60,TF,4);x.font='900 44px Impact,"Arial Narrow",sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(t[0],TF/2,y+34,TF-36)});
    const d=x.getImageData(0,0,TN,TN).data;gl.bindTexture(gl.TEXTURE_2D_ARRAY,A);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,14,TN,TN,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(d.buffer));nor(d,14)}
  const an=gl.getExtension('EXT_texture_filter_anisotropic');
  for(const t of[A,N]){gl.bindTexture(gl.TEXTURE_2D_ARRAY,t);gl.generateMipmap(gl.TEXTURE_2D_ARRAY);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);if(an)gl.texParameterf(gl.TEXTURE_2D_ARRAY,an.TEXTURE_MAX_ANISOTROPY_EXT,FLU?2:4)}
  G.tA=A;G.tN=N}
function canvasTex(c,srgb){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,srgb&&!SEG?gl.SRGB8_ALPHA8:gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t}

/* ----- hora del día ----- */
const SKY=[ // t, sol, cielo, suelo, niebla, noche
  [0,[.14,.21,.36],[.062,.1,.165],[.03,.04,.052],[.018,.03,.05],1],[.2,[.16,.22,.42],[.085,.11,.2],[.04,.045,.06],[.03,.036,.06],1],
  [.28,[2.1,1.25,.75],[.44,.46,.58],[.26,.21,.17],[.44,.38,.38],.2],[.4,[2.12,1.86,1.46],[.47,.53,.63],[.31,.27,.21],[.40,.49,.57],0],
  [.62,[2.2,1.8,1.32],[.46,.50,.59],[.31,.26,.20],[.43,.48,.52],0],[.74,[2.4,1.15,.5],[.4,.36,.46],[.2,.15,.12],[.4,.27,.2],.3],
  [.82,[.3,.26,.42],[.11,.12,.22],[.05,.05,.07],[.05,.05,.085],1],[1,[.14,.21,.36],[.062,.1,.165],[.03,.04,.052],[.018,.03,.05],1]];
const SOLF=(c=>[Math.sin(-2.29)*c,Math.sin(.71),Math.cos(-2.29)*c])(Math.cos(.71));
const env={t:.42,sun:[0,1,0],sc:[1,1,1],sky:[1,1,1],gnd:[0,0,0],fog:[0,0,0],night:0};
function setSky(t){env.t=t;let i=0;while(i<SKY.length-2&&SKY[i+1][0]<=t)i++;const a=SKY[i],b=SKY[i+1],k=(t-a[0])/(b[0]-a[0]),m=j=>a[j].map((v,q)=>lerp(v,b[j][q],k));
  env.sc=m(1);env.sky=m(2);env.gnd=m(3);env.fog=m(4);env.night=lerp(a[5],b[5],k);
  /* el sol no se mueve: si gira, el borde de todas las sombras tiembla. Cambian la luz y el color */
  env.sun=SOLF}

/* ----- partículas y destellos ----- */
const PT=[];let sprN=0;const SPR=new Float32Array(2600*54),CR=[.7071,0,-.7071],CU=[0,1,0];
function spr(x,y,z,s,r,g,b,a,flat,add){if(sprN>=2600)return;let u,v;if(flat){u=[s,0,0];v=[0,0,-s*(flat>1?.7:1)]}else{u=[CR[0]*s,CR[1]*s,CR[2]*s];v=[CU[0]*s,CU[1]*s,CU[2]*s]}quadS(x,y,z,u,v,r,g,b,a,add)}
function quadS(x,y,z,u,v,r,g,b,a,add){if(sprN>=2600)return;let o=sprN++*54;const al=add?0:a;r*=a;g*=a;b*=a;for(const[i,j]of[[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]]){SPR[o]=x+u[0]*i+v[0]*j;SPR[o+1]=y+u[1]*i+v[1]*j;SPR[o+2]=z+u[2]*i+v[2]*j;SPR[o+3]=i;SPR[o+4]=j;SPR[o+5]=r;SPR[o+6]=g;SPR[o+7]=b;SPR[o+8]=al;o+=9}}
function part(o){if(PT.length<(GQ.efe?700:150))PT.push(Object.assign({vx:0,vy:0,vz:0,g:0,l:1,t:0,s:.2,s1:null,r:1,gr:1,b:1,a:1,add:0},o))}
const blood=[];
const altoEn=(x,z)=>E0&&E0.mundo?pisoMapa(E0,x,z,2):0;
function splat(x,z,s){blood.push({x,z,s,t:0,y:altoEn(x,z)});if(blood.length>70)blood.shift()}
function fxBlood(x,y,z,n,dx=0,dz=0){for(let i=0;i<n;i++)part({x,y,z,vx:dx*3+rr(-2,2),vy:rr(.5,3),vz:dz*3+rr(-2,2),g:9,l:rr(.3,.6),s:rr(.06,.16),r:.35,gr:.03,b:.02,a:.95})}
function fxDust(x,z,n=10,s=1){const y=altoEn(x,z);for(let i=0;i<n;i++)part({x:x+rr(-1,1)*s,y:y+.3,z:z+rr(-1,1)*s,vx:rr(-1,1),vy:rr(.4,1.4),vz:rr(-1,1),l:rr(.6,1.4),s:.35,s1:1.3,r:.55,gr:.48,b:.38,a:.4})}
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
  const v=M4.look(G.eye,foc,[0,1,0]);CR[0]=v[0];CR[1]=v[4];CR[2]=v[8];CU[0]=v[1];CU[1]=v[5];CU[2]=v[9];M4.mul(G.vp,M4.persp(fov,asp,G.cielo?(vuelo?.3:G.cerq?.13:.45):1,G.cielo?760:dist*3+90),v);G.fw=[-v[2],-v[6],-v[10]];G.ta=[Math.tan(fov/2)*asp,Math.tan(fov/2)];G.dist=dist}
function dibujaEsp(scn,time){const l=G.esp;if(!l.length&&!TNe.n)return;const u=PE1.u;gl.useProgram(PE1.p);commonU(u,scn);gl.uniform1f(u.uT,time);gl.uniform1i(u.uSk,0);if(TNe.n){gl.uniformMatrix4fv(u.uM,false,IDM);gl.uniform4fv(u.uTint,NT);TNe.sale()}for(const[m,M,t]of l){gl.uniformMatrix4fv(u.uM,false,M);gl.uniform4fv(u.uTint,t||NT);traza(m,1)}l.length=0}
function dibujaHojas(scn,sh,time){const l=G.cal;if(!l.length&&!TNh.n)return;const p=sh?PSA:PA,u=p.u;gl.useProgram(p.p);if(sh){gl.uniformMatrix4fv(u.uVP,false,G.sm);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,G.tA);gl.uniform1i(u.uA,0)}else commonU(u,scn);gl.uniform1f(u.uT,time);gl.uniform1i(u.uSk,0);gl.disable(gl.CULL_FACE);if(!sh)gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE);
  if(TNh.n){gl.uniformMatrix4fv(u.uM,false,IDM);if(!sh)gl.uniform4fv(u.uTint,NT);TNh.sale()}for(const[m,M,t]of l){gl.uniformMatrix4fv(u.uM,false,M);if(!sh)gl.uniform4fv(u.uTint,t||NT);traza(m,2)}gl.enable(gl.CULL_FACE);gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);l.length=0}
function drawItems(scn,u,sh,time){let n=0,dd=0;
  gl.uniform1i(u.uSk,0);
  /* el orden de cerca a lejos se rehace solo cuando uno se movió unos pasos */const I=scn.items,O=G.ord,viejo=sh||O&&O.n===I.length&&O.a===I[0]&&hyp(O.x-G.eye[0],O.z-G.eye[2])<4;const li=sh?I:viejo?O.l:I.map(o=>[o,o.lejos?1e6:hyp(o.x+(o.fijo?o.m.c[0]:0)-G.eye[0],o.z+(o.fijo?o.m.c[2]:0)-G.eye[2])]).sort((a,b)=>a[1]-b[1]).map(q=>q[0]);if(!viejo)G.ord={l:li,n:I.length,a:I[0],x:G.eye[0],z:G.eye[2]};
  const cal=G.cal;cal.length=0;for(const o of li){const m=o.m;if(!m||!m.n&&!m.na&&(!m.ns||sh)||o.hide||sh&&(o.lejos||o.lejos2)||sh&&FLU&&m.r<.8)continue;const s=Math.sin(o.ry||0),c=Math.cos(o.ry||0),cx=o.x+m.c[0]*c+m.c[2]*s,cz=o.z-m.c[0]*s+m.c[2]*c;
    if(!vis(cx,m.c[1]+(o.y||0),cz,m.r)||o.hierba&&(!GQ.hie||hyp(cx-G.eye[0],cz-G.eye[2])>(GQ.hie<2?42:78))||o.afu&&!sh&&hyp(cx-G.eye[0],cz-G.eye[2])>(vuelo?500:390*LEJOS())||!sh&&LEJOS()<1&&!vuelo&&!o.lejos&&hyp(cx-G.eye[0],cz-G.eye[2])-m.r>400*LEJOS()||o.d1&&(dd=Math.max(0,hyp(cx-G.eye[0],cz-G.eye[2])-(o.rh||0))*DET(),dd>o.d1||o.d0&&dd<=o.d0))continue;if(o.gh&&sh)continue;if(m.r<1.3&&!o.fijo&&!sh&&hyp(cx-G.eye[0],cz-G.eye[2])>80*LEJOS())continue;
    if(m.alm===scn.alm&&m.alm&&quietoI(o)){n++;if(sh)TNn.pon(m,4);else{TNn.pon(m,0);if(m.ns)TNe.pon(m,1)}if(m.na&&!(sh&&o.lejos))TNh.pon(m,2);continue}
    M4.trs(TM,o.x,o.y||0,o.z,o.ry||0);if(o.sy!=null&&o.sy!==1){TM[4]*=o.sy;TM[5]*=o.sy;TM[6]*=o.sy}
    gl.uniformMatrix4fv(u.uM,false,TM);if(!sh)gl.uniform4fv(u.uTint,o.tint||NT);if(sh)traza(m,4);else{traza(m);if(m.ns)G.esp.push([m,TM.slice(),o.tint])}if(m.na&&!(sh&&o.lejos))cal.push([m,TM.slice(),o.tint]);n++}
  if(TNn.n){gl.uniformMatrix4fv(u.uM,false,IDM);if(!sh)gl.uniform4fv(u.uTint,NT);TNn.sale()}return n}
function dibujaBichos(scn,u,sh){let n=0;
  gl.uniform1i(u.uSk,1);
  for(const c of scn.chars){if(c.per||!c.bones||c.pb||!vis(c.x,1+(c.base||0)+(c.y||0),c.z,2.4)||sh&&FLU&&hyp(c.x-G.foc[0],c.z-G.foc[2])>14)continue;gl.uniformMatrix4fv(u.uB,false,c.bones);
    if(!sh){if(c.sil&&!G.cielo){gl.uniform4f(u.uTint,.45,.95,1,1);gl.uniform1f(u.uAl,.38);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthFunc(gl.GREATER);gl.depthMask(false);traza(c.m);gl.depthFunc(gl.LESS);gl.depthMask(true);gl.disable(gl.BLEND);gl.uniform1f(u.uAl,1)}
      gl.uniform4fv(u.uTint,c.hit>0?[1,.85,.8,Math.min(.6,c.hit*5)]:NT)}
    if(c.tapa&&!sh){luego.push(c);continue}traza(c.m);n++}
  return n}
/* zombis que quedan entre la cámara y el personaje: se ven transparentes para que no lo tapen */
const luego=[];function dibujaTapan(u){if(!luego.length)return;gl.uniform1i(u.uSk,1);gl.uniform4fv(u.uTint,NT);gl.uniform1f(u.uAl,.26);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE);gl.depthMask(false);for(const c of luego){gl.uniformMatrix4fv(u.uB,false,c.bones);traza(c.m)}gl.depthMask(true);gl.disable(gl.BLEND);gl.uniform1f(u.uAl,1);luego.length=0}
function ponAcc(c,u,sh){for(const a of c.acc){gl.uniformMatrix4fv(u.uM,false,M4.mul(TM,c.kb.subarray(a.h*16,a.h*16+16),a.T));if(!sh)gl.uniform4fv(u.uTint,c.hit>0?[1,.85,.8,Math.min(.6,c.hit*5)]:NT);traza(a.m,3)}}
function armasDe(c,u,sin){if(c.hw&&(c._d||0)<45)for(const q of c.hw){gl.uniformMatrix4fv(u.uM,false,q[1]);traza(herDe(q[0]),3)}if(!(c.per&&(c.wm||c.mont)&&c.arma))return;const k=c.armaD||c.arma,pon=(k,parte,M)=>{if(!sin&&conFoto(k,parte,M,c===P1?0:c._d||0))return;const m=mallaArma(k,parte);gl.uniformMatrix4fv(u.uM,false,M);traza(m,3)};if(c.wm)pon(k,'s',c.wm);if(c.wc)pon(k,'c',c.wc);for(const e of c.wb||[])pon(e.k,'',e.M)}
function dibujaArmas(scn,u,sh){gl.uniform1i(u.uSk,0);if(!sh)gl.uniform4fv(u.uTint,NT);
  const pon=(k,parte,M)=>{if(conFoto(k,parte,M,0))return;const m=mallaArma(k,parte);gl.uniformMatrix4fv(u.uM,false,M);traza(m,3)};
  for(const c of scn.chars)if(sh||!c.tapa)armasDe(c,u);
  if(!sh||!FLU)for(const c of scn.chars)if(c.acc&&c.per&&c.kb&&!c.tapa&&(c._d||0)<(GQ.gen?75:34))ponAcc(c,u,sh);
  for(const q of scn.tirados||[])pon(q.k,'c',q.M)
  dibujaArf(scn,sh);gl.useProgram(sh?PS.p:PE1.p)
}
const NT=[0,0,0,0];
function commonU(u,scn){if(u.uCer)gl.uniform4f(u.uCer,G.fw?G.fw[0]:0,G.fw?G.fw[1]:0,G.fw?G.fw[2]:0,G.hojaC||0);gl.uniform4fv(u.uFi,FILTRO[GF.fil||0][1]);gl.uniformMatrix4fv(u.uVP,false,G.vp);gl.uniformMatrix4fv(u.uSM,false,G.sm);gl.uniform3fv(u.uSun,env.sun);gl.uniform3fv(u.uSunC,env.sc);gl.uniform3fv(u.uSky,env.sky);gl.uniform3fv(u.uGnd,env.gnd);gl.uniform3fv(u.uFog,env.fog);gl.uniform3fv(u.uEye,G.eye);gl.uniform3fv(u.uFoc,G.foc);
  G.cielo?gl.uniform2f(u.uFd,(vuelo?80:40)*LEJOS(),(vuelo?540:430)*(vuelo?1:LEJOS())):gl.uniform2f(u.uFd,G.dist*.75+12,G.dist*1.5+42);gl.uniform4fv(u.uPL,G.pl);gl.uniform1i(u.uNL,G.nl|0);gl.uniform3fv(u.uPC,G.pc);gl.uniform1f(u.uNight,env.night);gl.uniform4fv(u.uTint,NT);gl.uniform1f(u.uAl,1);
  gl.uniform1i(u.uA,0);gl.uniform1i(u.uN,1);gl.uniform1i(u.uS,2);gl.uniform1i(u.uS2,7);gl.uniform4fv(u.uD,G.uD)}
function render(scn,time){
  /* sombras: el mapa de lo quieto salta de 6 en 6 metros y solo se vuelve a pintar cuando salta o cambia algo */
  const fc=G.foc,ade=G.cielo?(FLU?6:11):0,f=[fc[0]+(ade?G.fw[0]*ade:0),0,fc[2]+(ade?G.fw[2]*ade:0)],ext=G.cielo?(FLU?25:30):clamp(G.dist*.62,G.dist<16?5:16,62)+(G.dist<16?0:3),e=env.sun,up=[0,1,0];
  const lv=M4.look([e[0]*80,e[1]*80,e[2]*80],[0,0,0],up),px=2*ext/G.sn,sal=G.dist<16&&!G.cielo?px:Math.max(px,Math.round((ade?6:3)/px)*px);const fy=scn.mundo?Math.round(scn.mundo.piso(f[0],f[2])/2)*2:0;let lx=lv[0]*f[0]+lv[8]*f[2]+lv[4]*fy,ly=lv[1]*f[0]+lv[9]*f[2]+lv[5]*fy,lz=lv[2]*f[0]+lv[10]*f[2]+lv[6]*fy;
  lx=Math.round(lx/sal)*sal;ly=Math.round(ly/sal)*sal;lz=Math.round(lz/6)*6;const lv2=lv.slice();lv[12]-=lx;lv[13]-=ly;lv[14]-=lz;G.sm=M4.mul(new Float32Array(16),M4.ortho(ext,ext,1,190),lv);
  const pj=P1&&G.cielo?[P1.x,P1.z]:[fc[0],fc[2]],ex2=G.cielo?(FLU?9:12):Math.min(ext,26),p2=2*ex2/G.sn2,l2x=Math.round((lv2[0]*pj[0]+lv2[8]*pj[1]+lv2[4]*(.9+(P1&&P1.base||0)))/p2)*p2,l2y=Math.round((lv2[1]*pj[0]+lv2[9]*pj[1]+lv2[5]*(.9+(P1&&P1.base||0)))/p2)*p2;lv2[12]-=l2x;lv2[13]-=l2y;lv2[14]-=lz;G.sm2=M4.mul(new Float32Array(16),M4.ortho(ex2,ex2,1,190),lv2);
  G.uD=[ext/ex2,(lx-l2x)/(2*ex2)+.5,(ly-l2y)/(2*ex2)+.5,1];
  // luces puntuales más cercanas
  const ls=[];for(const l of FL)ls.push([-1,l.x,l.y,l.z,l.r,l.c,1-l.t/l.l]);
  for(const l of scn.lights){const k=l.fire?(.8+.2*Math.sin(time*11+l.x)*Math.sin(time*7.3))*lerp(.45,1,env.night):env.night;if(k<.03)continue;ls.push([hyp(l.x-f[0],l.z-f[2]),l.x,l.y,l.z,l.r,l.c,k])}
  ls.sort((a,b)=>a[0]-b[0]);G.pl=new Float32Array(32);G.pc=new Float32Array(24);const nl=G.nl=Math.min(ls.length,GQ.luz);/* la última luz entra y sale poco a poco: si no, el sitio parpadea al caminar */const cor=ls.length>nl?ls[nl][0]:1e9;for(let i=0;i<nl;i++)if(ls[i][0]>=0)ls[i][6]*=clamp((cor-ls[i][0])/3,0,1);for(let i=0;i<nl;i++){const l=ls[i];G.pl.set([l[1],l[2],l[3],l[4]],i*4);G.pc.set(l[5].map(v=>v*l[6]),i*3)}
  let kl=scn.items.length*7.3,ki=1;for(const o of scn.items){ki=(ki+.618034)%7;if(!o.lejos)kl+=(o.hide?91:0)*ki+(o.sy||0)*ki+(o.x+o.z*1.7+(o.y||0)*3.1+(o.ry||0))*ki+(o.m?o.m.n:0)*.01*ki}const cl=[lx,ly,lz,ext,e[0],e[1],kl,scn.zi??-1].join();let n=0;
  if(SOM){gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.5,3);
  if(cl!==G.clave){G.clave=cl;gl.bindFramebuffer(gl.FRAMEBUFFER,G.sh);gl.viewport(0,0,G.sn,G.sn);gl.clear(gl.DEPTH_BUFFER_BIT);gl.useProgram(PS.p);gl.uniformMatrix4fv(PS.u.uVP,false,G.sm);gl.uniform1f(PS.u.uT,0);planes(G.sm);drawItems(scn,PS.u,1,0);dibujaHojas(scn,1,0);dibujaVehi(scn,PS.u,1,1)}
  {const g=G.sm;G.sm=G.sm2;gl.bindFramebuffer(gl.FRAMEBUFFER,G.sh2);gl.viewport(0,0,G.sn2,G.sn2);gl.clear(gl.DEPTH_BUFFER_BIT);gl.useProgram(PS.p);gl.uniformMatrix4fv(PS.u.uVP,false,G.sm);planes(G.sm);dibujaBichos(scn,PS.u,1);dibujaArmas(scn,PS.u,1);dibujaVehi(scn,PS.u,1);pePasa(scn,1);G.sm=g}gl.disable(gl.POLYGON_OFFSET_FILL)}
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,cv.width,cv.height);const fg=env.fog;gl.clearColor(fg[0],fg[1],fg[2],1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,G.tA);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D_ARRAY,G.tN);gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,G.st);gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,G.st2);
  gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,scn.mk);gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,scn.dc);gl.activeTexture(gl.TEXTURE5);
  planes(G.vp);gl.useProgram(P.p);commonU(P.u,scn);gl.uniform1f(P.u.uT,time);n+=drawItems(scn,P.u,0,time);dibujaBichos(scn,P.u,0);dibujaEsp(scn,time);dibujaHojas(scn,0,time);pePasa(scn,0);gl.useProgram(PE1.p);commonU(PE1.u,scn);dibujaArmas(scn,PE1.u,0);dibujaVehi(scn,PE1.u,0);
  gl.useProgram(PG.p);commonU(PG.u,scn);gl.uniform1i(PG.u.uMk,3);gl.uniform1i(PG.u.uDc,4);gl.uniform1f(PG.u.uWs,scn.ws);gl.uniform2f(PG.u.uOf,0,0);gl.uniform1f(PG.u.uAr,0);if(scn.mundo)trazaMundo(PG.u,scn);else traza(scn.ground);
  if(G.cielo){const u=PK.u;gl.useProgram(PK.p);commonU(u,scn);gl.uniform3fv(u.uR,CR);gl.uniform3fv(u.uU,CU);gl.uniform3fv(u.uF,G.fw);gl.uniform2fv(u.uTa,G.ta);gl.uniform1f(u.uT,time);gl.activeTexture(gl.TEXTURE6);gl.bindTexture(gl.TEXTURE_2D,G.tC);gl.uniform1i(u.uCi,6);gl.activeTexture(gl.TEXTURE5);gl.depthFunc(gl.LEQUAL);gl.depthMask(false);gl.bindVertexArray(G.nva);gl.drawArrays(gl.TRIANGLES,0,3);gl.depthMask(true);gl.depthFunc(gl.LESS)} // el cielo va al final: solo pinta donde no hay nada delante
  gl.useProgram(P.p);dibujaTapan(P.u);peTapan(scn);dibujaPerros(scn,0,1);dibujaAspas(scn);
  // partículas
  sprN=0;for(const b of blood){const k=clamp(b.t*4,0,1);spr(b.x,.04+(b.y||0),b.z,b.s*k,.13,.012,.008,.75*(1-sst(30,45,b.t)),2)}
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
