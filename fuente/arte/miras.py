"""Pinta las dos miras del juego (publico/p/mira_1.webp y mira_2.webp): piezas de metal modeladas con fórmulas y alumbradas con luz de estudio. Diseño propio.
uso: python3 miras.py <carpeta de salida> [alto]"""
import sys,base64,io
from PIL import Image
from playwright.sync_api import sync_playwright
SAL=sys.argv[1];H=int(sys.argv[2]) if len(sys.argv)>2 else 1080
FS='''#version 300 es
precision highp float;out vec4 o;uniform vec2 uR,uOff;uniform float uT,uS;
const float PI=3.14159265;
float h1(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float no(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float bx2(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
float bx(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float an(vec3 p,float r0,float r1,float z0,float z1,float r){return bx2(vec2(length(p.xy)-(r0+r1)*.5,p.z-(z0+z1)*.5),vec2(r1-r0,z1-z0)*.5,r);} // anillo torneado
float ci(vec3 p,int e,float R,float h,float r){vec2 q=e==0?vec2(length(p.yz),p.x):e==1?vec2(length(p.xz),p.y):vec2(length(p.xy),p.z);return bx2(q,vec2(R,h),r)-0.;}
float mol(float a,float n){return abs(fract(a*n/(2.*PI))-.5)*2.;} // moleteado
vec2 U(vec2 a,float d,float m){return d<a.x?vec2(d,m):a;}
// materiales: 1 anodizado negro, 2 goma, 3 acero pulido, 4 interior mate, 5 letras claras
float perilla(vec3 p,int e,float R,float h,float n){float a=e==0?atan(p.y,p.z):e==1?atan(p.x,p.z):atan(p.x,p.y),l=e==0?p.x:e==1?p.y:p.z;float d=ci(p,e,R,h,.035);float k=smoothstep(h*.80,h*.70,abs(l+h*.08));d+=k*.030*smoothstep(.25,.75,mol(a,n));return d*.8;}
float tornillo(vec3 p,float R){float d=ci(p,2,R,.05,.015);float hx=max(abs(p.x)*.866+abs(p.y)*.5,abs(p.y))-R*.52;return max(d,-max(hx,abs(p.z+.05)-.035));}
vec2 mapa(vec3 p){vec2 r=vec2(1e3,0);float a=atan(p.x,p.y),l=length(p.xy);
 if(uT<1.5){
  // ocular con goma acanalada
  float g=an(p,1.0,1.165,-.02,.28,.062);g+=.010*smoothstep(.3,.7,mol(a,96.))*smoothstep(.10,.14,p.z)*smoothstep(.28,.24,p.z)*smoothstep(1.11,1.14,l);r=U(r,g,2.);
  r=U(r,an(p,1.0,1.13,.26,.36,.015),3.);r=U(r,an(p,.995,1.19,.35,.74,.03),1.);
  r=U(r,an(p,.988,1.05,.22,.34,.010),4.);r=U(r,an(p,.978,1.05,.46,.56,.010),4.);r=U(r,an(p,.966,1.05,.68,.80,.008),3.);
  // cuerpo prismático
  vec3 q=p-vec3(0,-.05,1.45);float c=bx(q,vec3(1.13,1.20,.72),.22);c=max(c,-(length(p.xy)-1.185));c=min(c,1e3);r=U(r,c,1.);
  for(int i=0;i<2;i++){float s=i==0?-1.:1.;r=U(r,bx(p-vec3(s*1.13,-.40,1.30),vec3(.035,.24,.40),.02),1.);}
  // perilla de arriba con tapa, y la de la derecha
  r=U(r,ci(p-vec3(0,1.24,1.30),1,.50,.10,.03),1.);r=U(r,perilla(p-vec3(0,1.44,1.30),1,.46,.17,44.),1.);r=U(r,ci(p-vec3(0,1.62,1.30),1,.40,.02,.01),3.);
  r=U(r,ci(p-vec3(1.20,.12,1.30),0,.47,.10,.03),1.);r=U(r,perilla(p-vec3(1.40,.12,1.30),0,.43,.16,44.),1.);r=U(r,ci(p-vec3(1.575,.12,1.30),0,.36,.015,.008),3.);
  // base, riel y palanca de cierre
  r=U(r,bx(p-vec3(0,-1.42,1.25),vec3(.62,.32,.78),.05),1.);{vec3 b=p-vec3(0,-1.92,1.10);float d=bx(b,vec3(.86,.24,.92),.05);d=max(d,-bx(b-vec3(0,.05,-.95),vec3(.30,.10,.10),.02));r=U(r,d,1.);}
  for(int i=0;i<2;i++){float s=i==0?-1.:1.;r=U(r,tornillo(p-vec3(s*.60,-1.92,.17),.115),3.);r=U(r,bx(p-vec3(s*.52,-1.42,.50),vec3(.05,.20,.05),.02),1.);}
  r=U(r,perilla(p-vec3(1.02,-1.92,1.0),0,.27,.17,26.),1.);r=U(r,ci(p-vec3(1.21,-1.92,1.0),0,.12,.03,.01),3.);
  {vec3 b=p-vec3(0,-2.42,1.1);float d=bx(b,vec3(.70,.30,3.),.04);d=max(d,-bx(vec3(b.x,b.y-.12,mod(b.z,.36)-.18),vec3(.8,.20,.085),.01));r=U(r,d,1.);}
 }else{
  // ocular grande de precisión: goma, aro rápido y escalones interiores que cogen la luz
  float g=an(p,1.0,1.195,-.04,.32,.07);g+=.011*smoothstep(.3,.7,mol(a,120.))*smoothstep(.12,.17,p.z)*smoothstep(.32,.28,p.z)*smoothstep(1.13,1.17,l);r=U(r,g,2.);
  r=U(r,an(p,1.0,1.17,.30,.39,.015),3.);{float d=an(p,1.0,1.255,.39,.86,.04);d+=.030*smoothstep(.35,.65,mol(a,60.))*smoothstep(.47,.52,p.z)*smoothstep(.80,.75,p.z)*smoothstep(1.17,1.22,l);r=U(r,d*.85,1.);}
  r=U(r,an(p,.992,1.05,.14,.24,.012),4.);r=U(r,an(p,.982,1.05,.32,.42,.012),4.);r=U(r,an(p,.972,1.05,.52,.62,.012),4.);r=U(r,an(p,.960,1.05,.74,.90,.008),3.);
  r=U(r,an(p,1.23,1.30,.84,2.7,.03),1.);
  // torreta de arriba y las dos de los lados, con escala grabada
  float zt=1.75;r=U(r,ci(p-vec3(0,1.24,zt),1,.44,.16,.04),1.);r=U(r,perilla(p-vec3(0,1.52,zt),1,.40,.20,40.),1.);r=U(r,ci(p-vec3(0,1.35,zt),1,.415,.022,.008),3.);
  r=U(r,ci(p-vec3(-1.26,.0,zt),0,.46,.16,.04),1.);r=U(r,perilla(p-vec3(-1.60,.0,zt),0,.44,.24,44.),1.);r=U(r,ci(p-vec3(-1.375,.0,zt),0,.455,.022,.008),3.);r=U(r,ci(p-vec3(-1.845,0,zt),0,.34,.012,.006),3.);
  r=U(r,ci(p-vec3(1.26,.0,zt),0,.40,.16,.04),1.);r=U(r,perilla(p-vec3(1.52,.0,zt),0,.36,.18,36.),1.);r=U(r,ci(p-vec3(1.375,.0,zt),0,.375,.022,.008),3.);
  // anillas de montura
  for(int i=0;i<2;i++){float s=i==0?-1.:1.;r=U(r,bx(p-vec3(s*1.18,-.38,1.10),vec3(.17,.15,.16),.04),1.);r=U(r,tornillo(p-vec3(s*1.24,-.38,.93),.075),3.);}
  {float d=an(p,1.23,1.34,.96,1.24,.03);r=U(r,d,1.);}r=U(r,bx(p-vec3(0,-1.45,1.35),vec3(.52,.36,.40),.05),1.);r=U(r,bx(p-vec3(0,-1.95,1.35),vec3(.78,.18,.55),.05),1.);for(int i=0;i<2;i++){float s=i==0?-1.:1.;r=U(r,tornillo(p-vec3(s*.52,-1.95,.79),.10),3.);}
 }return r;}
vec3 nor(vec3 p){vec2 e=vec2(.0012,0);return normalize(vec3(mapa(p+e.xyy).x-mapa(p-e.xyy).x,mapa(p+e.yxy).x-mapa(p-e.yxy).x,mapa(p+e.yyx).x-mapa(p-e.yyx).x));}
// estudio: caja de luz arriba a la izquierda, tira a la derecha, cielo tenue y suelo cálido
float caja(vec3 d,vec3 c,vec3 u,vec2 s,float b){vec3 w=cross(c,u);float z=dot(d,c);if(z<=0.)return 0.;vec2 q=abs(vec2(dot(d,w),dot(d,u))/z)-s;float k=length(max(q,0.))+min(max(q.x,q.y),0.);return smoothstep(b,-b,k);}
vec3 amb(vec3 d,float r){float b=.05+r*1.1;vec3 c=mix(vec3(.07,.06,.05),vec3(.16,.19,.23),smoothstep(-.6-r,.6+r,d.y));
 c+=vec3(6.4,6.2,5.8)*caja(d,normalize(vec3(-.62,.62,-.62)),normalize(vec3(.4,.75,.4)),vec2(.42,.24),b)/(1.+r*2.2);c+=vec3(1.7,2.2,2.9)*caja(d,normalize(vec3(.92,.10,-.42)),vec3(0,1,0),vec2(.09,.85),b)/(1.+r*2.);c+=vec3(.9,.72,.5)*caja(d,normalize(vec3(-.35,-.85,-.5)),normalize(vec3(.8,-.3,0.)),vec2(.20,.5),b)/(1.+r*2.)*.5;return c;}
float osc(vec3 p,vec3 n){float s=0.,w=1.;for(int i=1;i<6;i++){float h=.05*float(i)*float(i)*.5+.02;s+=(h-mapa(p+n*h).x)*w;w*=.62;}return clamp(1.-1.5*s,0.,1.);}
float som(vec3 p,vec3 l){float t=.03,r=1.;for(int i=0;i<26;i++){float d=mapa(p+l*t).x;r=min(r,9.*d/t);t+=clamp(d,.03,.3);if(r<.01||t>5.)break;}return clamp(r,0.,1.);}
vec4 rayo(vec2 u){vec3 ro=vec3(0,0,-6.2),rd=normalize(vec3(u,6.2));float t=5.;vec2 m;bool g=false;for(int i=0;i<190;i++){m=mapa(ro+rd*t);if(m.x<.0007*t*.4){g=true;break;}t+=m.x*.82;if(t>13.)break;}
 if(!g)return vec4(0);vec3 p=ro+rd*t,n=nor(p);float l=length(p.xy);vec3 al,f0;float ru;
 if(m.y<1.5){al=vec3(.013,.0135,.0145);f0=vec3(.050);ru=.36;}else if(m.y<2.5){al=vec3(.010);f0=vec3(.036);ru=.60;}else if(m.y<3.5){al=vec3(.05);f0=vec3(.42,.42,.43);ru=.24;}else{al=vec3(.006);f0=vec3(.07);ru=.30;}
 // grano del metal y filos gastados donde el borde sale
 float gr=no(p*150.)-.5,ma=no(p*5.)*.6+no(p*17.)*.4;n=normalize(n+gr*(m.y<1.5?.075:m.y<2.5?.13:.02)*vec3(1,.7,.4));ru=clamp(ru+(ma-.5)*.20,.12,.95);
 if(m.y<1.5){float c=clamp((mapa(p+n*.022).x-.022)*-60.,-1.,1.),e=1.-smoothstep(.0,.022,abs(mapa(p-n*.030).x+.030)<.0?0.:0.022);float cur=clamp((.030+mapa(p-n*.030).x)*42.,0.,1.);float w=smoothstep(.20,.75,cur)*smoothstep(.42,.72,ma);al=mix(al,vec3(.16,.155,.15),w*.7);f0=mix(f0,vec3(.40),w*.7);ru=mix(ru,.30,w);}
 // rayitas y números de las torretas
 vec3 v=-rd,r=reflect(rd,n);float nv=max(dot(n,v),0.),ao=osc(p,n);vec3 L=normalize(vec3(-.62,.62,-.62));float sh=mix(.25,1.,som(p+n*.004,L));
 vec3 F=f0+(max(vec3(1.-ru),f0)-f0)*pow(1.-nv,5.);vec3 di=amb(n,.95)*al*1.5+al*2.2*max(dot(n,L),0.)*sh;vec3 sp=amb(r,ru*ru*.9+.03)*F*mix(1.,sh,.55);vec3 c=(di*ao+sp*mix(ao*ao,ao,.4))*1.35;
 if(m.y>3.5)c*=mix(1.,.55,smoothstep(.4,2.2,p.z));
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);return vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1);}
void main(){vec4 s=vec4(0);for(int j=0;j<3;j++)for(int i=0;i<3;i++){vec2 q=(gl_FragCoord.xy+uOff+(vec2(i,j)+.5)/3.-.5-uR*.5)/uR.y*uS;vec4 c=rayo(q);s+=vec4(c.rgb*c.a,c.a);}s/=9.;o=vec4(s.a>0.?s.rgb/s.a:vec3(0),s.a);}'''
# alto visible en radios del ocular (uS): sale de radioLente del juego
PIEZA={1:(1.30,3.25,.859),2:(1.70,2.615,.838)}
def cristal(im,R):  # orilla oscura del lente y reflejo del tratamiento del cristal, por debajo del metal
    import numpy as np
    a=np.asarray(im).astype(float)/255;h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];x=(x+.5-w/2)/R;y=(y+.5-h/2)/R;l=np.hypot(x,y);st=lambda e0,e1,v:(lambda t:t*t*(3-2*t))(np.clip((v-e0)/(e1-e0),0,1))
    v=.90*st(.70,1.03,l)**1.7*(l<1.12);an=np.arctan2(y,x);f=lambda c,b:np.exp(-(np.angle(np.exp(1j*(an-c)))/b)**2)
    k1=.17*np.exp(-((l-.90)/.045)**2)*f(-2.30,.55);k2=.12*np.exp(-((l-.86)/.06)**2)*f(.80,.50);k3=.05*np.exp(-((np.hypot(x+.34,y+.40)-.62)/.20)**2)*(l<.97)*f(-2.3,.8)
    c=np.zeros((h,w,3));t=v.copy()
    for k,col in((k1,(.62,.86,.96)),(k2,(.72,.56,.95)),(k3,(.80,.95,.92))):
        n=k+t*(1-k);c=(np.array(col)*k[...,None]+c*(t*(1-k))[...,None])/np.maximum(n,1e-6)[...,None];t=n
    A=a[...,3];T=A+t*(1-A);C=(a[...,:3]*A[...,None]+c*(t*(1-A))[...,None])/np.maximum(T,1e-6)[...,None];return Image.fromarray((np.clip(np.dstack([C,T]),0,1)*255+.5).astype(np.uint8),'RGBA')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for t,(asp,esc,len0) in PIEZA.items():
        W=int(H*asp)//2*2;g=b.new_page();g.set_default_timeout(560000);g.on('console',lambda m:print(m.text[:900]))
        u=g.evaluate('''async([fs,W,H,t,s])=>{const K=120,c=document.createElement('canvas');c.width=K;c.height=K;const gl=c.getContext('webgl2',{preserveDrawingBuffer:true,premultipliedAlpha:false,antialias:false}),pr=gl.createProgram();for(const[k,q]of[[gl.VERTEX_SHADER,`#version 300 es
void main(){gl_Position=vec4(vec2(gl_VertexID%2*4-1,gl_VertexID/2*4-1),0,1);}`],[gl.FRAGMENT_SHADER,fs]]){const h=gl.createShader(k);gl.shaderSource(h,q);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))console.log(gl.getShaderInfoLog(h));gl.attachShader(pr,h)}gl.linkProgram(pr);gl.useProgram(pr);const L=n=>gl.getUniformLocation(pr,n);gl.uniform2f(L('uR'),W,H);gl.uniform1f(L('uT'),t);gl.uniform1f(L('uS'),s);
          const o=document.createElement('canvas');o.width=W;o.height=H;const x=o.getContext('2d'),im=x.createImageData(W,H),px=new Uint8Array(K*K*4);for(let Y=0;Y<H;Y+=K)for(let X=0;X<W;X+=K){gl.uniform2f(L('uOff'),X,Y);gl.drawArrays(gl.TRIANGLES,0,3);gl.readPixels(0,0,K,K,gl.RGBA,gl.UNSIGNED_BYTE,px);for(let j=0;j<K&&Y+j<H;j++)for(let i=0;i<K&&X+i<W;i++){const a=(j*K+i)*4,d=((H-1-Y-j)*W+X+i)*4;for(let k=0;k<4;k++)im.data[d+k]=px[a+k]}await new Promise(r=>setTimeout(r,0))}x.putImageData(im,0,0);return o.toDataURL('image/png')}''',[FS,W,H,t,esc])
        im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1])));im=cristal(im,len0/esc*H);im.save(f'{SAL}/mira_{t}.png');im.save(f'{SAL}/mira_{t}.webp',quality=90,method=6);print(t,im.size)
    b.close()
