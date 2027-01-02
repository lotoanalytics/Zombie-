/* ===== 1b. DIBUJADORES SENCILLOS =====
   Para el nivel Mínimo y para los chips que pintan mal los colores (el Infinix Smart 7 los sacaba azules y rojos, 29 dic 2026).
   La luz se calcula en cada punta y no en cada punto de la pantalla; no hay sombras, ni pinturas sRGB, ni ciclos, ni datos «flat»: es lo que cualquier chip hace bien y rápido. */
const LUZV=`uniform vec3 uSun,uSunC,uSky,uGnd,uFoc;uniform vec2 uFd;uniform vec4 uPL[8];uniform vec3 uPC[8];
vec3 pun(vec4 L,vec3 C,vec3 w,vec3 n){vec3 q=L.xyz-w;float r=length(q)+.001,f=clamp(1.-r/max(L.w,.01),0.,1.);return C*(f*f*(.35+.65*max(dot(n,q)/r,0.)));}
vec3 luzV(vec3 w,vec3 n,float ao){return uSunC*max(dot(n,uSun),0.)*mix(.82,1.,ao)+mix(uGnd,uSky,n.y*.5+.5)*ao+pun(uPL[0],uPC[0],w,n)+pun(uPL[1],uPC[1],w,n)+pun(uPL[2],uPC[2],w,n);}
float nie(vec3 w){return smoothstep(uFd.x,uFd.y,distance(w.xz,uFoc.xz))*.92;}
`;
const LUZF=`uniform vec3 uFog;uniform vec4 uTint,uFi;uniform float uAl;uniform float uNight;uniform vec3 uSky,uSunC;out vec4 O;
vec3 finS(vec3 c,float f){c=mix(c,uFog,f)*.98;c=max(c+(c-dot(c,vec3(.3,.55,.15)))*.16,vec3(0.));vec3 a=c*(2.51*c+.03),b=c*(2.43*c+.59)+.14;c=sqrt(clamp(a/b,0.,1.));float g=dot(c,vec3(.3,.59,.11));c+=(c-g)*uFi.x+c*uFi.y+(c-.5)*uFi.z+vec3(uFi.w,0.,-uFi.w);return mix(clamp(c,0.,1.),uTint.rgb,uTint.a);}
`;
const VSs=`
#ifdef ALFA
uniform vec4 uCer;uniform vec3 uEye;out float vCe;
#endif
layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;layout(location=2)in vec3 aC;layout(location=3)in vec2 aU;layout(location=4)in vec2 aLr;
uniform mat4 uVP,uM;uniform mat4 uB[11];uniform int uSk;uniform float uT;`+LUZV+`out vec4 vA,vB,vD;
#ifdef ESP
out vec3 vW;
#endif
void main(){vec4 p;vec3 n;float e=aLr.y*.05,ao;
 if(uSk==1){mat4 b=uB[int(aLr.y*.05+.5)];p=b*vec4(aP,1.);n=mat3(b)*aN;e=0.;}
 else{p=uM*vec4(aP,1.);n=mat3(uM)*aN;if(e>2.5&&e<3.5){float k=clamp(aP.y*.12,0.,.35);p.x+=sin(uT*1.6+p.x*.6+p.z*.4)*k*.35;p.z+=cos(uT*1.3+p.x*.4)*k*.25;}if(e>3.5&&e<4.5)p.xyz+=normalize(n)*sin(uT*5.+aU.x*7.)*.14*aU.x;}
 n=normalize(n);ao=uSk==1?mix(.6,1.,smoothstep(0.,1.1,p.y)):mix(.66,1.,smoothstep(-.1,1.4,p.y+n.y*.6));
 vA=vec4(aU,aLr.x,e);vB=vec4(aC,nie(p.xyz));vD=vec4(luzV(p.xyz,n,ao),n.y);
#ifdef ALFA
 vCe=1.;if(uCer.w>0.){vec3 q=p.xyz-uEye;float d=length(q);if(d<uCer.w){float l=length(q-uCer.xyz*dot(q,uCer.xyz));vCe=max(smoothstep(.95,1.,d/uCer.w),smoothstep(2.2,2.4,l)*smoothstep(1.4,1.6,d));}}
#endif
#ifdef ESP
 vW=p.xyz;
#endif
 gl_Position=uVP*p;}`;
const FSs=`in vec4 vA,vB,vD;uniform sampler2DArray uA;uniform float uT;`+LUZF+`
#ifdef ALFA
in float vCe;
#endif
#ifdef ESP
in vec3 vW;
#endif
void main(){float L=floor(vA.z+.5),e=vA.w;vec4 a=texture(uA,vec3(vA.xy,L));
#ifdef ALFA
 if(a.a<.36||vCe<.05+.9*fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584)))))discard;
#endif
 vec3 t=a.rgb*a.rgb;float la=L>28.5||(L>19.5&&L<25.5)?1.:0.;vec3 c=t*mix(vB.rgb,mix(vec3(1.),vB.rgb,a.a),la),r=c*vD.rgb;
#ifdef ALFA
 r*=1.12;
#endif
 if(e>.2&&e<.45)r+=c*vec3(1.25,.90,.52)*uNight*(e>.35?1.25:1.); if(e>.5&&e<1.5)r=vB.rgb*1.7;
 else if(e>1.5&&e<2.5)r=la>.5?r+c*vec3(2.6,1.7,.8)*uNight*(1.-a.a):mix(r*vec3(.5,.6,.68),vB.rgb*2.,uNight);
#ifdef ESP
 else if(e>4.5&&e<5.5){vec3 l=uSunC*.55+uSky;
  if(vB.b<.5)r=mix(vec3(.45,.62,.68),vec3(.9),.5+.5*sin(vA.x*34.+sin(vA.y*9.-uT*9.)*2.))*l*.6;
  else{vec2 q=vW.xz;float o=sin(q.x*.52+uT*.9)+sin(q.y*.43-uT*.7)+sin((q.x+q.y)*.91+uT*1.3)+sin((q.x-q.y)*1.7-uT*1.6)*.6,h=vB.r;
   if(vB.g>.5)r=mix(mix(vec3(.090,.270,.250),vec3(.018,.150,.190),smoothstep(0.,.30,h)),vec3(.008,.062,.110),smoothstep(.22,1.,h))*l*(.95+.06*o)+uSky*(.17+.025*o)+l*.45*smoothstep(.030,.004,h+o*.0035);
   else r=mix(vec3(.045,.200,.225),vec3(.100,.330,.345),.5+.16*o)*l+uSky*.12;}}
 else if(e>5.5&&e<6.95)r+=uSky*.05;else if(e>6.94&&e<7.5)r=vB.rgb*.6*uSky+uSky*(.10+.10*vD.a);else if(e>7.49&&e<8.5)r=vB.rgb*(uSky*(.8+.5*vD.a)+uSunC*.22);
#endif
 O=vec4(finS(r,vB.a),uAl);}`;
/* el suelo: cinco lecturas de pintura en vez de once */
const GVSs=`layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;uniform mat4 uVP;uniform vec3 uSun,uSunC,uSky,uGnd,uFoc;uniform vec2 uFd;out vec4 vA,vD;void main(){vec3 n=normalize(aN);vA=vec4(aP,(1.-n.y)*1.5);vD=vec4(uSunC*max(dot(n,uSun),0.)+mix(uGnd,uSky,n.y*.5+.5),0.);gl_Position=uVP*vec4(aP,1.);}`;
const GFSs=`in vec4 vA,vD;uniform sampler2DArray uA;uniform sampler2D uMk,uDc;uniform float uWs,uAr;uniform vec2 uOf,uFd;uniform vec3 uFoc;uniform vec4 uPL[8];uniform vec3 uPC[8];`+LUZF+`
vec3 pun(vec4 L,vec3 C){vec3 q=L.xyz-vA.xyz;float r=length(q)+.001,f=clamp(1.-r/max(L.w,.01),0.,1.);return C*(f*f*(.35+.65*max(q.y/r,0.)));}
void main(){vec2 p=vA.xz,q=(p-uOf)/uWs+.5,u=p*.21,ax=dFdx(p),ay=dFdy(p);vec4 d=texture(uA,vec3(u*.75,9.));float big=texture(uA,vec3(mat2(.8,.6,-.6,.8)*p*.047,8.)).a,b2=big*.7+.15;
 vec4 m=texture(uMk,q+(vec2(d.a,big)-.5)*1.5/uWs);float fd=smoothstep(.34,.66,m.g+vA.w+(d.a-.5)*.8+(big-.5)*.7+.10),fk=smoothstep(.40,.60,m.r+(d.a-.5)*.10),fh=smoothstep(.46,.54,m.b);
 float ca=fk>.5?10.:fh>.5?19.:8.,es=fk>.5?.12:fh>.5?.27:.21;vec4 x=textureGrad(uA,vec3(p*es,ca),ax*es,ay*es);vec3 c=x.rgb*x.rgb,dd=d.rgb*d.rgb;
 if(ca>18.)c*=vec3(.43,.41,.38);else if(ca>9.)c*=.80+.3*b2;
 else{c*=mix(vec3(1.06,.98,.78),vec3(.82,.93,.80),smoothstep(.3,.7,big))*(.62+.3*b2);c=mix(vec3(dot(c,vec3(.35,.5,.15))),c,.74)*vec3(1.05,.98,.96);c=mix(c,mix(vec3(dot(dd,vec3(.4,.4,.2))),dd,.82)*(.54+.26*b2),fd);}
 if(uAr>.5){float ar=smoothstep(.95,.30,vA.y)*smoothstep(.30,.62,m.g+(big-.5)*.5);vec3 sa=mix(vec3(.36,.285,.175),vec3(.43,.35,.225),big)*(.92+.16*d.a);sa=mix(sa,sa*vec3(.52,.50,.48),smoothstep(.34,.10,vA.y));c=mix(c,sa,ar);}
 vec4 dc=texture(uDc,q);c=mix(c,dc.rgb*dc.rgb,dc.a*mix(1.,.9,step(.35,dc.r)));
 c*=vD.rgb+pun(uPL[0],uPC[0])+pun(uPL[1],uPC[1])+pun(uPL[2],uPC[2]);O=vec4(finS(c,smoothstep(uFd.x,uFd.y,distance(p,uFoc.xz))*.92),1.);}`;
/* la gente */
const PVXs=`layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;layout(location=2)in vec2 aU;layout(location=3)in uvec4 aI;layout(location=4)in vec4 aW;layout(location=5)in vec2 aV;layout(location=6)in float aM;
uniform mat4 uVP;uniform mat4 uH[19];`+LUZV+`out vec4 vA,vD,vE;
void main(){mat4 m=uH[aI.x]*aW.x+uH[aI.y]*aW.y+uH[aI.z]*aW.z+uH[aI.w]*aW.w;vec4 p=m*vec4(aP/20000.,1.);vec3 n=normalize(mat3(m)*aN);vA=vec4(aU,aV)/16384.;vD=vec4(luzV(p.xyz,n,mix(.62,1.,smoothstep(0.,1.2,p.y))),nie(p.xyz));vE=vec4(aP/20000.,aM);gl_Position=uVP*p;}`;
const PFXs=`in vec4 vA,vD,vE;uniform vec4 uCa,uEs;uniform float uMu;uniform sampler2D uX;uniform vec3 uCol;uniform float uAt,uTi,uZo;`+LUZF+`
void main(){vec4 a=mix(texture(uX,vA.xy),texture(uX,vA.zw),vE.w);if(uAt>0.&&a.a<uAt)discard;vec3 t=a.rgb*a.rgb,c=t*uCol;if(uTi>1.5)c=uCol*mix(.35,1.9,smoothstep(.1,1.,a.r));
#ifdef ADORNO
 vec3 q=vE.xyz;q.y+=uMu*.127;
 if(uCa.a>.5){q.x=abs(q.x);if(uCa.a<1.5)c=mix(c,uCa.rgb,.80*smoothstep(.832,.812,q.y-max(0.,q.x-.05)*2.2)*smoothstep(.02,.05,q.z)*smoothstep(.742,.758,q.y));else c=mix(c,uCa.rgb*.9,smoothstep(.846,.840,q.y-(q.z-.1)*.10));q.x=vE.x;}
 if(uEs.a>.5){float k=uEs.a<1.5?abs(fract(vE.y*17.)-.5)*2.:uEs.a<2.5?abs(fract(vE.y*19.)-.5)+abs(fract((vE.x+vE.z*.6)*19.)-.5):uEs.a<3.5?abs(fract(vE.x*24.)-.5)*2.-.2:(q.y<.44?1.:0.);c=mix(c,uEs.rgb*(.35+dot(t,vec3(.6))),smoothstep(.40,.60,k));}
 if(uZo>1.5)c=mix(vec3(.105,.062,.028),vec3(.30,.19,.085),smoothstep(.05,.75,dot(t,vec3(.33))+(uTi>1.5?.3:0.)))*1.25;
 else if(uZo>.5&&uTi<1.5){vec2 z=vA.xy*23.;float b=sin(z.x*1.7+sin(z.y*2.3))*sin(z.y*1.9+sin(z.x*1.3)*2.);c=mix(c,vec3(.10,.012,.008),smoothstep(.40,.70,b)*.85)*.92;}
#endif
 vec3 r=c*vD.rgb;O=vec4(finS(r,vD.a),uAt<0.?a.a*uAl:uAl);}`;
/* vehículos */
const VVXs=`layout(location=0)in vec3 aP;layout(location=1)in uvec2 aK;layout(location=2)in vec3 aN;layout(location=3)in vec2 aU;uniform mat4 uVP,uM;uniform float uEs;uniform vec3 uEye,uFog;`+LUZV+`out vec4 vA,vD,vE;
void main(){vec4 p=uM*vec4(aP/uEs,1.);vec3 n=normalize(mat3(uM)*aN),v=normalize(uEye-p.xyz),q=reflect(-v,n);float ao=float(aK.y)/255.*mix(.80,1.,n.y*.5+.5),fr=pow(1.-max(dot(n,v),0.),4.);
 vA=vec4(aU,float(aK.x),ao);vD=vec4(luzV(p.xyz,n,ao),nie(p.xyz));vE=vec4(mix(uGnd*.55,mix(uFog*1.05,uSky*1.25,smoothstep(.05,.7,q.y)),smoothstep(-.06,.10,q.y))*ao,fr);gl_Position=uVP*p;}`;
const VFXs=`in vec4 vA,vD,vE;uniform sampler2D uX;uniform vec3 uCol;uniform float uLuz,uFre;`+LUZF+`
void main(){vec4 a=texture(uX,vA.xy);float vid=smoothstep(.62,.42,a.a),me=smoothstep(.95,.82,a.a)*(1.-vid);vec3 t=a.rgb*a.rgb,r=t*mix(uCol,vec3(1.),max(vid,me))*vD.rgb+vE.rgb*mix(.012+.09*vE.a,.055+.50*vE.a,vid);
 if(vA.z>.5&&vA.z<1.5)r+=t*vec3(3.4,3.0,2.2)*uLuz;if(vA.z>1.5&&vA.z<2.5)r+=t*vec3(2.6,.5,.4)*max(uLuz*.35,uFre);O=vec4(finS(r,vD.a),uAl);}`;
/* cielo */
const KFSs=`in vec2 vP;uniform vec3 uR,uU,uF,uSun;uniform vec2 uTa;uniform float uT;uniform sampler2D uCi;`+LUZF+`
void main(){vec3 d=normalize(uF+uR*vP.x*uTa.x+uU*vP.y*uTa.y);float h=max(d.y,0.),day=1.-uNight,sd=max(dot(d,uSun),0.);vec3 ze=mix(vec3(.012,.02,.05),vec3(.10,.24,.56),day),ho=uFog*1.12+vec3(.05,.05,.04)*day,c=mix(ho,ze,1.-exp(-h*4.2));
 c+=uSunC*pow(sd,8.)*.09*day+vec3(1.,.9,.7)*smoothstep(.9985,.9993,sd)*3.*day+vec3(.8,.85,1.)*smoothstep(.9990,.9994,sd)*uNight;
 float el=asin(clamp(d.y,0.,1.))/1.2;vec4 nu=textureLod(uCi,vec2(atan(d.x,d.z)/6.2831853+uT*.0004,1.-el),0.);float k=nu.r*smoothstep(.0,.05,el)*step(el,.995);c=mix(c,mix(uSky*.80+ho*.25,uSunC*.52+uSky*.42,smoothstep(.55,1.,nu.g)),k*(.22+.75*day));O=vec4(finS(c,0.),1.);}`;
/* animales: lo que cambia en sus dibujadores. K: qué es cada punta (piel, ojo, riendas...) */
const ANIv=`vD=vec4(luzV(p.xyz,vN,vO*mix(.72,1.,vN.y*.5+.5)),nie(p.xyz));vE=vec4(float(aK.x),vR);`;
const cuatro=`vec4 w=vU/(vU.x+vU.y+vU.z+vU.w);vec4 a0=texture(uX,vA.xy),a1=texture(uX,vA.zw),a2=texture(uX,vB.xy),a3=texture(uX,vB.zw);vec3 c=a0.rgb*w.x+a1.rgb*w.y+a2.rgb*w.z+a3.rgb*w.w;c*=c;float K=floor(vE.x+.5);`;

const CABs=`in vec4 vA,vB,vU,vD,vE;uniform sampler2D uX;`+LUZF+`
void main(){${cuatro}
 if(K>1.5&&K<2.5){float h=.5+.18*sin(vU.x*12.+vU.z*61.);c=mix(vec3(.0035,.0030,.0030),vec3(.022,.0182,.0162),h*.55+vU.z*vU.z*.45)*mix(.80,1.25,vU.y);}
 else if(K>5.5){float h=.5+.5*sin(vE.w*420.+vU.y*3.);if(vU.y>.62+.38*h)discard;c=a0.rgb*a0.rgb*(.72+.45*h);}
 else if(K>4.5||(K>2.5&&K<3.5))c=vec3(.066,.036,.023);else if(K>3.5)c=vec3(.150,.135,.110);else if(K>.5)c=vec3(.030,.020,.016);
 O=vec4(finS(c*vD.rgb,vD.a),uAl);}`;
const PERs=`in vec4 vA,vB,vU,vD,vE;uniform sampler2D uX;uniform vec3 uCol;uniform float uBr;`+LUZF+`
void main(){${cuatro}c*=uCol;
 if(K>4.5)c=vec3(.028,.022,.020);else if(K>3.5){if(a0.a<.42)discard;c=a0.rgb*a0.rgb*uCol;}else if(K>2.5)c=vec3(.075,.018,.020);else if(K>1.5)c=vec3(.42,.32,.18);else if(K>.5)c=vec3(.060,.012,.010);
 else c+=vec3(.50,.47,.40)*(1.-smoothstep(.0100,.0150,length((vec3(abs(vE.y),vE.zw)-vec3(.056,.950,.699))*vec3(.7,1.,1.))))*uBr;
 O=vec4(finS(c*vD.rgb,vD.a),uAl);}`;

/* ----- prueba de colores -----
   Dibuja un cuadrito con cada dibujador completo y mira si el color sale como tiene que salir. Si sale mal (y el sencillo sale bien), este teléfono se queda con los sencillos. */
let PRUEBA='';
function pruebaColor(){const N=8,q=new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),va=gl.createVertexArray(),vb=gl.createBuffer(),tx=gl.createTexture(),ft=gl.createTexture(),fb=gl.createFramebuffer(),t2=gl.createTexture(),px=new Uint8Array(N*N*4),I=M4.id();
  const mide=(P,gente)=>{const u=P.u;gl.useProgram(P.p);gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);const f=gente?20000:1;gl.bufferData(gl.ARRAY_BUFFER,q.map(v=>v*f),gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);gl.vertexAttrib3f(1,0,1,0);
    if(gente){gl.vertexAttrib2f(2,8192,8192);gl.vertexAttribI4ui(3,0,0,0,0);gl.vertexAttrib4f(4,1,0,0,0);gl.vertexAttrib2f(5,8192,8192);gl.vertexAttrib1f(6,0);const h=new Float32Array(19*16);for(let i=0;i<19;i++)h.set(I,i*16);gl.uniformMatrix4fv(u.uH,false,h);gl.uniform3f(u.uCol,.62,.36,.16);gl.uniform1f(u.uAt,0);gl.uniform1f(u.uTi,0);gl.uniform1f(u.uZo,0)}
    else{gl.vertexAttrib3f(2,.62,.36,.16);gl.vertexAttrib2f(3,.5,.5);gl.vertexAttrib2f(4,0,0);gl.uniformMatrix4fv(u.uM,false,I);gl.uniform1i(u.uSk,0);gl.uniform1f(u.uT,0)}
    gl.uniformMatrix4fv(u.uVP,false,I);gl.uniformMatrix4fv(u.uSM,false,I);for(const[k,v]of[['uSun',[0,1,0]],['uSunC',[1.2,1.2,1.2]],['uSky',[.5,.5,.5]],['uGnd',[.5,.5,.5]],['uFog',[.4,.4,.4]],['uEye',[0,3,3]],['uFoc',[0,0,0]]])gl.uniform3fv(u[k],v);gl.uniform2f(u.uFd,900,1000);gl.uniform1i(u.uNL,0);gl.uniform1f(u.uNight,0);gl.uniform4f(u.uTint,0,0,0,0);gl.uniform1f(u.uAl,1);gl.uniform4f(u.uD,1,0,0,0);
    gl.uniform1i(u.uA,0);gl.uniform1i(u.uN,1);gl.uniform1i(u.uS,2);gl.uniform1i(u.uS2,7);gl.uniform1i(u.uX,5);gl.drawArrays(gl.TRIANGLE_FAN,0,4);gl.readPixels(0,0,N,N,gl.RGBA,gl.UNSIGNED_BYTE,px);let r=0,g=0,b=0,mx=0;for(let i=0;i<N*N*4;i+=4){r+=px[i];g+=px[i+1];b+=px[i+2]}const n=N*N;r/=n;g/=n;b/=n;for(let i=0;i<n*4;i+=4)mx=Math.max(mx,Math.abs(px[i]-r),Math.abs(px[i+1]-g),Math.abs(px[i+2]-b));
    /* un marrón: rojo > verde > azul, con separaciones claras y parejo */return{bien:r>g+14&&g>b+14&&r>90&&b>20&&mx<14,c:[r,g,b].map(Math.round)}};
  let mal='';try{const s=SEG;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,tx);const gris=new Uint8Array(8*8*4).fill(188);for(let i=3;i<gris.length;i+=4)gris[i]=255;gl.texImage3D(gl.TEXTURE_2D_ARRAY,0,s?gl.RGBA8:gl.SRGB8_ALPHA8,8,8,1,0,gl.RGBA,gl.UNSIGNED_BYTE,gris);gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
    gl.activeTexture(gl.TEXTURE1);const t1=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D_ARRAY,t1);gl.texImage3D(gl.TEXTURE_2D_ARRAY,0,gl.RGBA8,1,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([128,128,255,12]));gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,t2);gl.texImage2D(gl.TEXTURE_2D,0,s?gl.RGBA8:gl.SRGB8_ALPHA8,8,8,0,gl.RGBA,gl.UNSIGNED_BYTE,gris);gl.generateMipmap(gl.TEXTURE_2D);
    if(G.st){gl.bindFramebuffer(gl.FRAMEBUFFER,G.sh);gl.clear(gl.DEPTH_BUFFER_BIT);gl.bindFramebuffer(gl.FRAMEBUFFER,G.sh2);gl.clear(gl.DEPTH_BUFFER_BIT);gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,G.st);gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,G.st2);gl.activeTexture(gl.TEXTURE5)}
    gl.bindTexture(gl.TEXTURE_2D,ft);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,N,N);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,ft,0);gl.bindTexture(gl.TEXTURE_2D,t2);gl.viewport(0,0,N,N);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);
    const R=[mide(P,0),mide(PE.P,1)];mal=R.map(o=>o.bien?0:1).join('');PRUEBA=R.map(o=>(o.bien?'bien ':'mal ')+o.c.join('-')).join(' / ')+(gl.getError()?' e':'');gl.deleteTexture(t1)}catch(e){PRUEBA='no se pudo';mal=''}
  gl.bindVertexArray(null);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);for(const t of[tx,ft,t2])gl.deleteTexture(t);gl.deleteFramebuffer(fb);gl.deleteBuffer(vb);gl.deleteVertexArray(va);return!mal.includes('1')}
