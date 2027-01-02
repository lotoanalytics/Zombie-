const PV=window.VERSION_P?'?v='+window.VERSION_P:'';
/* ===== 2b. LAS DOS PERSONAS DEL DOMINÓ: malla con huesos, piel, ropa y pelo =====
   Los datos están en la carpeta p/. Salen del repositorio Domino-del-barrio- (cuerpos de MakeHuman, dominio público CC0). */
const PELOS={h:[['','Rapado'],['short02','Corto'],['short04','De lado'],['culturalibre_hair_02','Rizado']],m:[['bob02','Melena'],['elvs_double_mh_braid','Trenza'],['culturalibre_hair_01','Largo'],['rehmanpolanski_hair_bun_brown','Moño']]};
const TONO=['#dba886','#bf8a68','#9f6a4a','#855338','#6b4029','#4a2a1c'],TINTE=['#17110f','#443731','#4a2a18','#8a3518','#b98a4a','#b9b5b0'];
const CAMISA=[['Camuflaje',null],['Oliva','#66713f'],['Caqui','#a98c60'],['Gris','#6b6f6a'],['Negra','#2b2927']],JEAN=[['Oliva','#66713f'],['Caqui','#b79a6c'],['Gris','#6f736d'],['Negro','#34343a']];
const PE={d:{},t:{},P:null,S:null};
const PVX=`layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;layout(location=2)in vec2 aU;layout(location=3)in uvec4 aI;layout(location=4)in vec4 aW;layout(location=5)in vec2 aV;layout(location=6)in float aM;
uniform mat4 uVP,uSM;uniform mat4 uH[49];out vec3 vW,vN,vR;out vec2 vU,vV;out float vM;out vec4 vS;
void main(){vR=aP/20000.;vV=aV/16384.;vM=aM;mat4 m=uH[aI.x]*aW.x+uH[aI.y]*aW.y+uH[aI.z]*aW.z+uH[aI.w]*aW.w;vec4 p=m*vec4(aP/20000.,1.);vW=p.xyz;vN=normalize(mat3(m)*aN);vU=aU/16384.;vS=uSM*vec4(p.xyz+vN*.05,1.);gl_Position=uVP*p;}`;
const PFX=`in vec3 vW,vN,vR;uniform vec4 uCa,uEs;uniform float uMu;in vec2 vU,vV;in float vM;in vec4 vS;uniform sampler2D uX;uniform vec3 uCol;uniform float uAt,uTi,uZo;`+LIT+`
/* raya de ancho a: de lejos se vuelve un solo tono en vez de parpadear */float raya(float x,float a){float w=fwidth(x),d=abs(fract(x)-.5);return mix(1.-smoothstep(a*.5-w*.6-.01,a*.5+w*.6+.01,d),a,smoothstep(.35,.8,w));}
void main(){vec4 a=mix(texture(uX,vU),texture(uX,vV),vM);if(uAt>0.&&a.a<uAt)discard;vec3 n=normalize(vN);bool f=gl_FrontFacing;if(!f)n=-n;vec3 c=a.rgb*uCol;float g=.03;
 if(uTi>1.5){float h=sqrt(a.r);c=uCol*mix(.35,1.9,smoothstep(.1,1.,h));g=.18*h;}else if(uTi>.5)g=.10;else if(!f)c*=.3;
#ifdef ADORNO
 if(uCa.a>.5){vec3 q=vR;q.y+=uMu*.127;q.x=abs(q.x);float nb=.004*sin(q.x*410.)*sin(q.y*370.+q.x*90.);
  if(uCa.a<1.5){float b=smoothstep(.832,.818,q.y+nb-max(0.,q.x-.050)*2.2-max(0.,.05-q.z)*.0)*smoothstep(.02,.05,q.z)*smoothstep(.742,.758,q.y);b=max(b,smoothstep(.836,.830,q.y)*smoothstep(.815,.821,q.y)*smoothstep(.036,.030,q.x)*step(.13,q.z));b*=1.-smoothstep(1.25,.85,length(vec2(q.x/.026,(q.y-.8035)/.0085)));c=mix(c,uCa.rgb*(.86+.28*fract(sin(dot(floor(vR.xy*900.),vec2(12.99,78.2)))*437.5)),b*.88);}
  else{float b=smoothstep(.846,.842,q.y-(q.z-.1)*.10);c=mix(c,uCa.rgb*(.8+.2*sin(q.y*330.+q.z*60.)),b);}}
 if(uEs.a>.5){vec3 q=vR;float k=uEs.a<1.5?raya(q.y*17.,.5):uEs.a<2.5?.5*raya(q.y*19.,.38)+.5*raya((q.x+q.z*.6)*19.,.38):uEs.a<3.5?raya(q.x*24.,.30):step(q.y+uMu*.127,.44);c=mix(c,uEs.rgb*(.35+dot(a.rgb,vec3(.6))),k);}
 if(uZo>1.5){float l=dot(a.rgb,vec3(.33));if(uTi>1.5)l=.4+l*.6;c=uCol.r>2.?vec3(.2):vec3(1.);c=mix(vec3(.105,.062,.028),vec3(.30,.19,.085),smoothstep(.05,.75,l)*(.55+.45*n.y));float pa=smoothstep(.1,.75,sin(vR.x*23.+vR.y*31.)*sin(vR.z*27.-vR.y*13.)*.5+.45-n.y*.35);c=mix(c,vec3(.10,.185,.145),pa*.55);vec3 v=normalize(uEye-vW),r=reflect(-v,n);c+=c*uSky*smoothstep(-.2,.9,r.y)*1.6+uSunC*c*pow(max(dot(r,uSun),0.),14.)*1.1;}
 else if(uZo>.5&&uTi<1.5){vec2 q=vU*23.;float b=sin(q.x*1.7+sin(q.y*2.3))*sin(q.y*1.9+sin(q.x*1.3)*2.)+.35*sin(q.x*7.1)*sin(q.y*6.3);c=mix(c,vec3(.10,.012,.008),smoothstep(.45,.75,b)*.85);c*=.80+.25*smoothstep(-.6,.5,sin(q.x*.9+q.y*1.3));}
#endif
 float ao=mix(.62,1.,smoothstep(0.,1.2,vW.y));vec3 r=lit(c,n,vW,vS,g,ao);
 if(uTi>.5&&uTi<1.5){float e=1.-max(dot(n,normalize(uEye-vW)),0.);r+=c*vec3(1.,.55,.38)*e*e*.25*(uSunC*.5+uSky);}
 O=vec4(fin(r,vW),uAt<0.?a.a*uAl:uAl);}`;
function peGL(){if(PE.P)return;const v=SEG?PVXs:PVX,f=SEG?PFXs:PFX;PE.P=prog(v,f);PE.A=prog(v,f,'#define ADORNO 1\n');if(SOM)PE.S=prog(PVX,'in vec2 vU;uniform sampler2D uX;uniform float uAt;void main(){if(uAt>0.&&texture(uX,vU).a<uAt)discard;}')}
/* versiones livianas del mismo cuerpo para verlo de lejos: junta los puntos que caen en el mismo cuadrito */
function peLeve(b,Z,nv,I,ini,n,g){const v=new DataView(b.buffer,b.byteOffset),P=i=>[v.getInt16(i*Z,true)/20000,v.getInt16(i*Z+2,true)/20000,v.getInt16(i*Z+4,true)/20000],C=new Map(),K=new Map(),W=new Map();
  for(let k=0;k<n;k++){const i=I[ini+k];if(K.has(i))continue;const p=P(i),c=Math.floor(p[0]/g)*4000003+Math.floor(p[1]/g)*2003+Math.floor(p[2]/g);K.set(i,[c,p]);const q=C.get(c)||[0,0,0,0];q[0]+=p[0];q[1]+=p[1];q[2]+=p[2];q[3]++;C.set(c,q)}
  const R=new Map();for(const[i,[c,p]]of K){const q=C.get(c),d=(p[0]-q[0]/q[3])**2+(p[1]-q[1]/q[3])**2+(p[2]-q[2]/q[3])**2,u=c+'_'+Math.floor(v.getInt16(i*Z+12,true)/2730)+'_'+Math.floor(v.getInt16(i*Z+14,true)/2730),w=W.get(u);if(!w||d<w[1]-1e-9)W.set(u,[i,d]);R.set(i,u)}
  const o=[];for(let k=0;k<n;k+=3){const a=W.get(R.get(I[ini+k]))[0],e=W.get(R.get(I[ini+k+1]))[0],f=W.get(R.get(I[ini+k+2]))[0];if(a!==e&&e!==f&&a!==f)o.push(a,e,f)}return o}
function peMalla(m){let b=Uint8Array.from(atob(m.d),c=>c.charCodeAt(0));m.d=null;{const Z=m.paso||24,I=new Uint16Array(b.buffer.slice(m.nv*Z)),ex=[];let n0=I.length;for(const q of m.p)for(const g of[.021,.05]){const o=peLeve(b,Z,m.nv,I,m.ini+q[3],q[4],g);q.push(n0,o.length);n0+=o.length;ex.push(o)}const N=new Uint8Array(m.nv*Z+n0*2);N.set(b);const J=new Uint16Array(n0);J.set(I);let k=I.length;for(const o of ex){J.set(o,k);k+=o.length}N.set(new Uint8Array(J.buffer),m.nv*Z);b=N}
  const Z=m.paso||24,va=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,b.subarray(0,m.nv*Z),gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,b.subarray(m.nv*Z),gl.STATIC_DRAW);
  for(let i=0;i<5;i++)gl.enableVertexAttribArray(i);gl.vertexAttribPointer(0,3,gl.SHORT,false,Z,0);gl.vertexAttribPointer(1,3,gl.BYTE,true,Z,8);gl.vertexAttribPointer(2,2,gl.SHORT,false,Z,12);gl.vertexAttribIPointer(3,4,gl.UNSIGNED_BYTE,Z,16);gl.vertexAttribPointer(4,4,gl.UNSIGNED_BYTE,true,Z,20);if(Z>24){gl.enableVertexAttribArray(5);gl.enableVertexAttribArray(6);gl.vertexAttribPointer(5,2,gl.SHORT,false,Z,24);gl.vertexAttribPointer(6,1,gl.UNSIGNED_BYTE,true,Z,28)}gl.bindVertexArray(null);return{va,ini:m.ini,p:m.p}}
const peDatos=s=>PE.d[s]||(PE.d[s]=new Promise((ok,no)=>{const e=document.createElement('script');e.src=`p/${s}.js${PV}`;e.onload=()=>{const j=window.PERS[s];peGL();j.cuerpo=peMalla(j.cuerpo);for(const k in j.pelos)j.pelos[k]=peMalla(j.pelos[k]);ok(j)};e.onerror=()=>{PE.d[s]=null;e.remove();no(Error('p/'+s))};document.head.append(e)}));
/* trajes completos: tapan todo menos la cara, el cuello y las manos. Se hacen con herramientas/traje.py (ver la guía) */
const TRAJES={h:[null,{n:'Militar completo',f:'h_comando',t:{traje:['h_comando',[.66,.655,.66]],botas:['h_comando_botas',[.74,.78,.90]]},ancho:.075,lejos:.075},{n:'Guerrero de las sombras',f:'h_300',t:{traje:['h_300',[1.95,1.93,1.89]]},capucha:1,ancho:.05,lejos:.035}],m:[null,{n:'Guerrera de las sombras',f:'m_300',t:{traje:['h_300',[1.95,1.93,1.89]]},capucha:1,ancho:.05,lejos:.035}]};
/* ropa propia de cada personaje, hecha con las plantillas del dueño (fuente/ropa-y-armas/ropa.py). El número es el de la lista de personajes */
const VESTUARIO={h_81:{n:'Don Chelo Marte',f:'h_81',t:{traje:['h_81',[.84,.83,.82]]},ancho:.02,lejos:.02},
  /* de la 200 en adelante: gente común. La misma ropa va en los dos cuerpos */h_201:{n:'Saqueador',f:'h_201',t:{traje:['h_201',[.95,.94,.93]]},ancho:.045,lejos:.03},m_201:{n:'Saqueadora',f:'m_201',t:{traje:['h_201',[.95,.94,.93]]},ancho:.045,lejos:.03},
  h_202:{n:'Guardia de la ciudad',f:'h_202',t:{traje:['h_202',[1.45,1.43,1.40]]},casco:1,ancho:.045,lejos:.03},m_202:{n:'Guardia de la ciudad',f:'m_202',t:{traje:['h_202',[1.45,1.43,1.40]]},casco:1,ancho:.045,lejos:.03}};
const peTraje=f=>PE.d[f]||(PE.d[f]=new Promise((ok,no)=>{const e=document.createElement('script');e.src=`p/${f}.js${PV}`;e.onload=()=>{const j=window.PERS[f],q=peMalla(j);q.suelo=j.suelo;ok(q)};e.onerror=()=>{PE.d[f]=null;e.remove();no(Error(f))};document.head.append(e)}));
const peTex=n=>PE.t[n]||(PE.t[n]=new Promise((ok,no)=>{const i=new Image();i.onload=async()=>{const t=canvasTex(await achica(i),1);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);ok(t)};i.onerror=()=>{PE.t[n]=null;no(Error(n))};i.src=`p/${n}.webp${PV}`}));
const linC=(h,k=1)=>hex(h).map(v=>v*k);
/* viste a la persona según lo escogido; devuelve todo listo para dibujar */
async function peViste(k){const s=k.cuerpo===1?'m':'h',to=5-clamp(k.piel|0,0,5),pe=(PELOS[s][k['pelo_'+s]??(s==='h'?1:0)]||PELOS[s][0])[0],ca=(CAMISA[k.camisa|0]||CAMISA[0])[1],n=[`${s}_cara${to}`,`${s}_piel${to}`,`${s}_eyes`,ca?`${s}_lisa`:`${s}_camu`,`${s}_pants`,`${s}_zapatos`,`${s}_lash`];if(s==='h')n.push('h_brow');if(pe)n.push(`${s}_pelo_${pe}`);
  const[d,...t]=await Promise.all([peDatos(s),...n.map(peTex)]),ti=TINTE[k.tinte|0]||TINTE[0],B=[1,1,1],ht=linC(ti,k.tinte?1.25:1.9);
  const M={head:[t[0],B,0,1],cuerpo:[t[1],B,0,1],eyes:[t[2],B,0,1],camisa:[t[3],ca?linC(ca,.85):[.62,.60,.58],.5,0],pants:[t[4],linC((JEAN[k.pant2|0]||JEAN[0])[1],.68),.5,0],zapatos:[t[5],[.55,.5,.46],.5,0],lash:[t[6],B,-1,0]};if(s==='h')M.brow=[t[7],linC(ti,1),-1,0];
  const tj=VESTUARIO[k.traje]||TRAJES[s][k.traje|0];if(tj){const[m,...q]=await Promise.all([peTraje(tj.f),...Object.values(tj.t).map(v=>peTex(v[0]))]),X={manos:M.cuerpo};Object.keys(tj.t).forEach((n,i)=>X[n]=[q[i],tj.t[n][1],0,0]);for(const n of['cuerpo','camisa','pants','zapatos'])delete M[n];if(tj.capucha){/* solo se le ven los ojos */X.cara=M.head;delete M.head}if(tj.casco){/* cabeza tapada: lo que se asome es pasamontañas, no piel */M.head=[t[0],[.035,.036,.04],0,0];for(const n of['eyes','lash','brow'])delete M[n]}return{s,d,M,tj,extra:{m,M:X},pelo:pe&&!tj.casco&&!tj.capucha?{m:d.pelos[pe],t:[t[t.length-1],ht,.38,2]}:null}}
  return{s,d,M,pelo:pe?{m:d.pelos[pe],t:[t[t.length-1],ht,.38,2]}:null}}
/* hd: 0 normal, 1 el jugador de cerca, 2 de lejos, 3 de muy lejos */
function peDibuja(c,sh,hd,p){const e=c.per,u=p.u;gl.uniformMatrix4fv(u.uH,false,c.kb);gl.disable(gl.CULL_FACE);gl.uniform1i(u.uX,5);gl.activeTexture(gl.TEXTURE5);
  const una=(m,q,mt)=>{gl.bindTexture(gl.TEXTURE_2D,mt[0]);gl.uniform1f(u.uAt,mt[2]);if(!sh){gl.uniform3fv(u.uCol,mt[1]);gl.uniform1f(u.uTi,mt[3]);const ca=m===e.d.cuerpo&&q[0]==='head'&&e.cara;gl.uniform4fv(u.uCa,ca||NT);gl.uniform4fv(u.uEs,q[0]==='camisa'&&e.est||NT);if(mt[2]<0){gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE);gl.depthMask(false)}}
    /* el calzado de cerca va siempre con todo su detalle: el simplificado sale cuadrado */if(!hd&&!sh&&(q[0]==='zapatos'||q[0]==='botas')&&(c===P1||c._d<9))gl.drawElements(gl.TRIANGLES,q[2],gl.UNSIGNED_SHORT,q[1]*2);else hd>1?gl.drawElements(gl.TRIANGLES,q[2*hd+2],gl.UNSIGNED_SHORT,q[2*hd+1]*2):hd?gl.drawElements(gl.TRIANGLES,q[2],gl.UNSIGNED_SHORT,q[1]*2):gl.drawElements(gl.TRIANGLES,q[4],gl.UNSIGNED_SHORT,(m.ini+q[3])*2);if(!sh&&mt[2]<0){gl.disable(gl.BLEND);gl.depthMask(true)}};
  gl.bindVertexArray(e.d.cuerpo.va);for(const q of e.d.cuerpo.p)if(e.M[q[0]]&&!(hd>1&&q[0]==='eyes')&&!(e.M[q[0]][2]<0&&(sh||hd!==1&&!(hd===0&&c._d<4))))una(e.d.cuerpo,q,e.M[q[0]]);if(e.extra){gl.bindVertexArray(e.extra.m.va);for(const q of e.extra.m.p)una(e.extra.m,q,e.extra.M[q[0]])}if(e.pelo){gl.bindVertexArray(e.pelo.m.va);if(FLU&&hd===0&&c!==P1&&c._d>5.5)hd=2;una(e.pelo.m,e.pelo.m.p[0],e.pelo.t)}
  gl.enable(gl.CULL_FACE)}
function pePasa(scn,sh){const l=scn.chars.filter(c=>c.per&&c.kb&&vis(c.x,1+(c.base||0)+(c.y||0),c.z,2.4)&&!(sh&&FLU&&c!==P1&&c._d>15)&&!(!GQ.gen&&c._d>80));for(const c of scn.estat||[])if(c.kb&&vis(c.x,c.base+2,c.z,4)&&!(sh&&FLU&&c._d>24))l.push(c);if(!l.length)return;const hdG=G.dist<16&&(!FLU||!!vista),pr=c=>c.per.zo||c.per.cara||c.per.est?PE.A:PE.P;let p=null,u;const usa=q=>{if(q===p)return;p=q;u=p.u;gl.useProgram(p.p);sh?gl.uniformMatrix4fv(u.uVP,false,G.sm):commonU(u,scn)};if(!sh)l.sort((a,b)=>(pr(a)===PE.A)-(pr(b)===PE.A));
  const nv=c=>c===P1?(hdG&&!sh?1:sh&&FLU?2:0):(c._n||0)>1?c._n:sh?(FLU||c._d>6?2:0):c._n||0,tr=[];
  for(const c of l){usa(sh?PE.S:pr(c));if(!sh&&c.sil&&!G.cielo){gl.uniform4f(u.uTint,.45,.95,1,1);gl.uniform1f(u.uAl,.38);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthFunc(gl.GREATER);gl.depthMask(false);peDibuja(c,0,nv(c),p);gl.depthFunc(gl.LESS);gl.depthMask(true);gl.disable(gl.BLEND);gl.uniform1f(u.uAl,1)}
    if(!sh){if(c.tapa){tr.push(c);continue}gl.uniform4fv(u.uTint,c.hit>0?[1,.85,.8,Math.min(.6,c.hit*5)]:NT);gl.uniform1f(u.uZo,c.per.zo||0);gl.uniform1f(u.uMu,c.per.s==='m'?1:0)}peDibuja(c,sh,nv(c),p)}
  /* quien queda entre la cámara y el personaje se ve transparente, con su mismo cuerpo */
  if(tr.length)G.tapan=tr}
function peTapan(scn){const l=G.tapan;if(!l)return;G.tapan=null;const u=PE.A.u;gl.useProgram(PE.A.p);commonU(u,scn);for(const c of l){gl.uniform1f(u.uZo,c.per.zo||0);gl.uniform1f(u.uMu,c.per.s==='m'?1:0);const n=c._n||0;gl.colorMask(false,false,false,false);peDibuja(c,1.5,n,PE.A);gl.colorMask(true,true,true,true);gl.uniform1f(u.uAl,1-.66*(c._ta??1));gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE);gl.depthFunc(gl.LEQUAL);gl.depthMask(false);peDibuja(c,0,n>1?n:0,PE.A);gl.depthMask(true);gl.depthFunc(gl.LESS);gl.disable(gl.BLEND);gl.uniform1f(u.uAl,1)}
  const w=PE1.u;let ya=0;for(const c of l)if((c._d||0)<20){if(!ya){ya=1;gl.useProgram(PE1.p);commonU(w,scn);gl.uniform1i(w.uSk,0);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE);gl.depthFunc(gl.LEQUAL)}gl.uniform1f(w.uAl,1-.66*(c._ta??1));gl.uniform4fv(w.uTint,NT);armasDe(c,w,1);if(c.acc)ponAcc(c,w,0)}if(ya){gl.disable(gl.BLEND);gl.depthFunc(gl.LESS);gl.uniform1f(w.uAl,1)}}

/* --- postura --- */
const v3={s:(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],a:(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],m:(a,k)=>[a[0]*k,a[1]*k,a[2]*k],d:(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],x:(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],n:a=>{const l=hyp(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l]}};
const mP=(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]],mD=(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2],m[1]*p[0]+m[5]*p[1]+m[9]*p[2],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]];
const F16=()=>new Float32Array(16),mm4=(a,b)=>M4.mul(F16(),a,b),giraEn=(h,ry,rx,rz)=>mm4(M4.trs(F16(),h[0],h[1],h[2],ry,rx,rz),M4.trs(F16(),-h[0],-h[1],-h[2]));
const base3=(d,n)=>{const x=v3.n(d),z=v3.n(v3.a(n,x,-v3.d(n,x))),y=v3.x(z,x);return new Float32Array([x[0],x[1],x[2],0,y[0],y[1],y[2],0,z[0],z[1],z[2],0,0,0,0,1])};
const tras=m=>new Float32Array([m[0],m[4],m[8],0,m[1],m[5],m[9],0,m[2],m[6],m[10],0,0,0,0,1]),giro3=(d,n,d0,n0)=>mm4(base3(d,n),tras(base3(d0,n0)));
const pone=(R,a,h)=>{const q=mD(R,h),m=new Float32Array(R);m[12]=a[0]-q[0];m[13]=a[1]-q[1];m[14]=a[2]-q[2];return m}; // gira h y lo lleva al punto a
const ejeG=(f,a)=>{const[x,y,z]=f,c=Math.cos(a),s=Math.sin(a),t=1-c;return new Float32Array([t*x*x+c,t*x*y+s*z,t*x*z-s*y,0,t*x*y-s*z,t*y*y+c,t*y*z+s*x,0,t*x*z+s*y,t*y*z-s*x,t*z*z+c,0,0,0,0,1])};
/* --- dedos ---
   Un gesto son 17 números: pulgar [abre, gira, dobla1, dobla2, dobla3] y de cada otro dedo [abre, dobla1, dobla2, dobla3] (en radianes). Sirve igual para las dos manos. */
const GESTO={suelta:[.10,.15,.22,.30,.25, .03,.30,.42,.28, 0,.38,.50,.32, -.03,.44,.55,.35, -.06,.48,.58,.36],puno:[0,.35,.27,.55,.55, .1,1.0,1.25,.8, 0,1.05,1.3,.85, -.1,1.1,1.3,.9, -.14,1.15,1.3,.9],abierta:[.15,0,.05,.10,.10, .10,.08,.12,.08, 0,.10,.14,.08, -.08,.12,.16,.10, -.16,.16,.18,.12],cargador:[.1,.55,.10,.30,.25, .03,.55,.75,.35, 0,.60,.80,.35, -.03,.65,.85,.35, -.06,.70,.85,.35],garra:[.25,.1,.15,.35,.5, .14,.05,.75,.6, 0,.10,.85,.6, -.1,.12,.9,.6, -.2,.15,.9,.6]};
/* dobla los 15 huesos de una mano; L o R. Devuelve 15 matrices seguidas, medidas desde la muñeca */
function doblaDedos(J,L,a,o=new Float32Array(240)){const q=J.dedos[L],g=L==='L'?1:-1,med=v3.n(J.br[L].med);let k=0,m=null;
  for(let i=0;i<5;i++){const ab=a[k++]*g,gi=i?0:a[k++]*g;for(let j=0;j<3;j++){const[h,e]=q.d[i*3+j];let R=ejeG(e,a[k++]);if(!j){if(ab)R=mm4(ejeG(q.palma,ab),R);if(gi)R=mm4(ejeG(med,gi),R)}const M=pone(R,h,h);m=j?mm4(m,M):M;o.set(m,(i*3+j)*16)}}return o}
const mezG=(a,b,k)=>k<=0?a:k>=1?b:a.map((v,i)=>v+(b[i]-v)*k);
/* los gestos fijos se calculan una vez por cuerpo */
function dedosFijos(J,L,n){const M=J.gestos||(J.gestos={});return M[L+n]||(M[L+n]=doblaDedos(J,L,GESTO[n]))}
/* zancada: cuánto avanza un ciclo completo (dos pasos) según la velocidad, y qué tanto es carrera */
const VSAL=5.6,GSAL=14.4;const ESC=1.25;const paso=v=>{const r=sst(2.3,3.7,v);return{r,L:Math.max(.55,lerp(.60+.44*v,.86+.30*v,r)),d:lerp(.62,.39,r)}};
/* recorrido del pie en el aire al correr, copiado cuadro por cuadro del video: talón arriba atrás, rodilla al frente, cae debajo del cuerpo */
const VUELO={z:[[0,-1],[.20,-1.22],[.44,-.55],[.70,.72],[.88,1.08],[1,1]],y:[[0,0],[.20,.17],[.42,.33],[.66,.24],[.88,.07],[1,0]],p:[[0,.85],[.20,1.42],[.44,1.36],[.70,.42],[1,-.08]]};
/* salto copiado del video con arma: despega estirado, recoge las dos piernas, sube la rodilla derecha con la izquierda colgando y cae con el pie derecho delante. u va de 0 (despega) a 1 (cae) */
const SALTO={1:{y:[[0,.06],[.22,.29],[.40,.12],[.55,-.01],[1,-.02]],z:[[0,-.16],[.22,-.30],[.40,-.16],[.55,-.05],[1,-.12]],p:[[0,.9],[.22,1.25],[.40,1.0],[.55,.85],[1,.5]]},'-1':{y:[[0,.02],[.22,.22],[.40,.26],[.58,.37],[.82,.36],[1,.07]],z:[[0,-.12],[.22,-.14],[.40,.02],[.58,.15],[.82,.20],[1,.30]],p:[[0,.7],[.22,.95],[.40,.70],[.58,.50],[.82,.30],[1,-.05]]}};
const curva=(K,u)=>{let i=0;while(i<K.length-2&&u>K[i+1][0])i++;const a=K[Math.max(0,i-1)],b=K[i],c=K[i+1],d=K[Math.min(K.length-1,i+2)],h=c[0]-b[0],t=clamp((u-b[0])/h,0,1),m0=(c[1]-a[1])/((c[0]-a[0])||1)*h,m1=(d[1]-b[1])/((d[0]-b[0])||1)*h,t2=t*t,t3=t2*t;return(2*t3-3*t2+1)*b[1]+(t3-2*t2+t)*m0+(3*t2-2*t3)*c[1]+(t3-t2)*m1};
const rigInv=m=>{const o=new Float32Array(16);for(let i=0;i<3;i++)for(let j=0;j<3;j++)o[i*4+j]=m[j*4+i];o[15]=1;for(let i=0;i<3;i++)o[12+i]=-(o[i]*m[12]+o[4+i]*m[13]+o[8+i]*m[14]);return o};
const mezV=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
const enLoma=(x,z)=>{const M=E0.mundo;return!!M&&(Math.abs(x)>M.pl||Math.abs(z)>M.pl)&&M.piso(x,z)>-1.2};
function posePer(c,t){const J=c.per.d,h=J.h,K=[],S=1.2*(c.esc||1),mu=c.per.s==='m',tj=c.per.tj,anc=tj?tj.ancho:0,lej=tj?tj.lejos:0,suelo=tj?c.per.extra.m.suelo:J.suelo,alto=-suelo,H=(x,y,z)=>[x,y,z];
  const vh=(c.vel||0)/S,G1=paso(vh),rb=G1.r,mv=sst(.05,.5,vh)*(1-.85*(c.aire||0)),w=(c.fase||0)%TAU,co=Math.cos(w),s=Math.sin(w),idle=Math.sin(t*1.7);
  const ag=c.ag||0,ac=c.ac||0,aire=c.aire||0; // agachado, acostado, en el aire (de 0 a 1)
  let fall=0,sink=0;if(c.muerto!=null){fall=sst(0,.5,c.muerto);sink=sst(4,6,c.muerto)*.7}let rue=0,enc=0;if(c.rueda>0){const q=1-c.rueda/.42;rue=q*TAU;enc=Math.sin(q*PI)}
  let dt=t-(c.tp??t);c.tp=t;dt=dt>0?Math.min(dt,.05):1/60;const kt=r=>1-Math.exp(-dt*r);
  const cam=c.camb>0?1-c.camb/c.cambT:1,sube=cam<1?cam<.24?sst(0,.24,cam)*.75:1-sst(.34,1,cam):0,aD=c.sent||c.mont?null:cam<.24&&c.armaV?c.armaV:c.arma,ur=c.rec>0?1-c.rec/c.recT:-1,kr=ur>=0?sst(0,.10,ur)*sst(1,.90,ur):0,toma=c.toma>0?Math.sin(PI*c.toma/.55):0;
  const ar=aD&&AGARRE[aD]?aD:null,largo=!!ar&&!!AGARRE[ar].cul,ap=c.apunta||c.alza||ac>.5&&ar&&ar!=='machete'?1:aire>.25&&ar&&ar!=='machete'?.88:0;c.armaD=ar;c.ap=lerp(c.ap??ap,ap,kt(ap?22:c.vel>.6?17:9));const q=c.ap,firme=Math.max(q,kr,sube*.6),quieto=1-mv,pit=clamp(c.pit||0,-.6,.6);
  const rep=ac*mv,hinca=ag*(1-q)*quieto; // arrastrándose; agachado en descanso
  const mt=c.mont,A=mt?mt.A:M4.trs(F16(),c.x,(c.y||0)+(c.bv??c.base??0)-sink,c.z,c.ry,0,0,S);
  // --- pies: en el piso van con el piso, en el aire pasan hacia delante ---
  /* caderas hacia donde corre; si va para atrás, el paso se invierte */
  let dm=c.apunta||c.ap>.5&&!c.alza?Math.atan2(c.mx||0,c.mz??1):0,sg0=1;if(Math.abs(dm)>(c.sg0<0?1.75:2.05)){dm-=Math.sign(dm)*PI;sg0=-1}c.sg0=sg0;c.sg=lerp(c.sg??1,sg0,kt(14));c.lg=lerp(c.lg||0,clamp(dm,-1.35,1.35),kt(11));
  /* parado: los pies se quedan plantados mientras el cuerpo gira, y si gira mucho da un pasito */
  if(c.pry==null||mv>.3||aire>.05||ac>.3||rue||c.muerto!=null){c.pry=c.ry;c.pg=0}let df=angD(c.ry,c.pry);if(!c.pg&&Math.abs(df)>.62){c.pg=1e-3;c.pg0=c.pry}if(c.pg){c.pg+=dt/.34;const u=Math.min(1,c.pg);c.pry=c.pg0+angD(c.pg0,c.ry)*(u*u*(3-2*u));if(u>=1)c.pg=0;df=angD(c.ry,c.pry)}df=clamp(df,-1.5,1.5)*quieto*(1-ac);const pgs=c.pg?Math.sin(PI*Math.min(1,c.pg)):0,cd=Math.cos(df),sd=Math.sin(df);
  const lg=c.lg*mv*(1-ac),cl=Math.cos(lg),sl=Math.sin(lg),sg=c.sg,cad=lg*.62+df*.55,tor=lg*.30*(1-firme),esp=sst(3.9,5.2,vh)*mv,incl=(c.incl||0)*(1-ac),empu=(c.empu||0)*(1-ac),med=G1.d*G1.L/2*(1-.20*rb)*(1+ag*.10)*(1-ac),pies=[];
  for(const[g,f0]of[[1,0],[-1,.5]]){const p=((c.fase||0)/TAU+f0)%1,d=G1.d;let z,y=0,pi=0;if(p<d){const u=p/d;z=lerp(1,-1,u);pi=u<.16?-lerp(.32,.08,rb)*(1-u/.16):sst(.55,1,u)*lerp(.55,.8,rb)}else{const u=(p-d)/(1-d),e=u*u*(3-2*u);z=lerp(-1,1,e);y=Math.sin(PI*Math.pow(u,.8))*lerp(.07,.17,rb)+rb*.16*Math.sin(PI*Math.min(1,u*1.5));pi=lerp(lerp(.55,.8,rb),-lerp(.32,.08,rb),sst(0,.8,u));z=lerp(z,curva(VUELO.z,u),rb);y=lerp(y,curva(VUELO.y,u)*(1+.12*esp),rb);pi=lerp(pi,curva(VUELO.p,u),rb)}
    const pasoL=z*med-.15*rb*mv,an=lerp(.095,.022,rb*(1-q*.6))+ag*.04;let X=g*an*cl+sl*sg*pasoL,Zz=-g*an*sl+cl*sg*pasoL,ya=g*.10*(1-mv*.7)+lg*.92;
    // parado: suelto, apuntando (pie izquierdo delante) o con una rodilla en tierra
    let P0=[g*.175,0,g>0?.03:-.02],y0=g*.22,p0=0;const Pa=g>0?[.15,0,.19]:[-.20,0,-.25];P0=mezV(P0,Pa,firme*(ar?1:0));y0=lerp(y0,g>0?.02:-.66,firme);
    if(ag){P0=mezV(P0,g>0?[.15,0,.25]:[-.14,0,-.24-.10*q],ag);y0=lerp(y0,g>0?.18:-.16,ag);p0=lerp(p0,g>0?0:1.05,ag)}
    P0=[P0[0]*cd+P0[2]*sd,pgs*.07*((g>0)===(df>0)?1:.35),P0[2]*cd-P0[0]*sd];y0+=df;let T=mezV([X,y,Zz],P0,quieto),pf=lerp(pi*(sg<0?-.5:1)*mv,p0,quieto),yf=lerp(ya,y0,quieto);
    if(aire){const us=clamp((VSAL-(c.vy||0))/(2*VSAL),0,1),Q=SALTO[g];T=mezV(T,[g*.105,curva(Q.y,us),curva(Q.z,us)],aire);pf=lerp(pf,curva(Q.p,us),aire);yf=lerp(yf,g*.12,aire)}if(enc){T=mezV(T,[g*.12,.34,.10],enc);pf*=1-enc}
    pies.push({g,T,pf,yf})}
  /* sentado en el filo: rodillas dobladas y los pies colgando */if(c.sent)for(const p of pies){p.T=[p.g*.13,-.31+.018*Math.sin(t*1.5+p.g),.47+.02*Math.sin(t*1.1+p.g*2)];p.pf=.30+.08*Math.sin(t*1.5+p.g);p.yf=p.g*.10}
  /* a caballo: las botas en los estribos, con el talón un poco abajo */if(mt)for(const p of pies){p.T=[p.g*.318,-.585,.085];p.pf=-.10;p.yf=p.g*.26}
  /* en la playa y en las lomas cada pie busca su altura de piso y se inclina con él */let hun=0;if(!c.sent&&!mt&&c.muerto==null&&aire<.5&&ac<.5&&(c===P1||(c._d||0)<22)&&enLoma(c.x,c.z)){const W=E0.mundo,b=W.piso(c.x,c.z);if(Math.abs(b-(c.base||0))<.4){const cr=Math.cos(c.ry),sr=Math.sin(c.ry),k1=1-aire*2;for(const p of pies){const wx=c.x+(p.T[0]*cr+p.T[2]*sr)*S,wz=c.z+(p.T[2]*cr-p.T[0]*sr)*S,y=clamp((W.piso(wx,wz)-b)/S,-.20,.20)*k1,a=c.ry+p.yf,e=.16,sl=(W.piso(wx+Math.sin(a)*e,wz+Math.cos(a)*e)-W.piso(wx-Math.sin(a)*e,wz-Math.cos(a)*e))/(2*e);p.T=[p.T[0],p.T[1]+y,p.T[2]];p.pf-=clamp(Math.atan(sl),-.5,.5)*k1*(p.T[1]-y>.06?.3:1);hun=Math.min(hun,y)}}}
  // --- cadera ---
  const bob=lerp(-.018-.016*Math.cos(2*w),-.066-.030*Math.cos(2*w-G1.d*TAU),rb)*mv,baja=lerp(bob-.012*mv,-.006+idle*.003-.085*firme*(1-ag)*(1-aire),quieto)-toma*.30-ag*lerp(.285,lerp(.50,.43,q),quieto)-Math.sin(PI*clamp(ac,0,1))*.26-enc*.34-aire*.02-(c.amort||0)*.22;
  const acR=ac*(PI/2-.06);let RT;
  if(rue)RT=mm4(M4.trs(F16(),0,alto*lerp(1,.5,enc),0,0,rue),M4.trs(F16(),0,0,0));
  else RT=mm4(M4.trs(F16(),Math.sin(w+.3)*.018*mv*(1-rb),lerp(alto+baja+hun,.17,ac),-.25*ac+(.03*rb+.02*esp)*mv*cl*sg+empu*.16,0,acR+empu*.16,0),M4.trs(F16(),0,-.10*ac,0));
  if(c.sent)RT=mm4(M4.trs(F16(),0,.115,-.02,0,-.07+.012*idle,0),M4.trs(F16(),0,0,0));
  if(mt)RT=mm4(M4.trs(F16(),0,.050+mt.sube,-.135,0,mt.cad,0),M4.trs(F16(),0,0,0));
  if(!rue&&incl)RT=mm4(M4.trs(F16(),0,0,0,0,0,incl),RT);
  if(fall)RT=mm4(M4.trs(F16(),0,.14*fall,0,0,-fall*1.5*(c.cae||1),0),mm4(M4.trs(F16(),0,alto,0),M4.trs(F16(),0,0,0)));
  const vivo=1-ac,lean=(lerp(-.015+.05*mv+.66*rb*mv+.10*esp,.15+ag*.04+.05*rb*mv,firme)*(sg<0?.35:1)+empu*.20+ag*lerp(lerp(.52,.30,mv),.13,q)+enc*.9+aire*.10+(c.golpe>0?.18:0)+toma*.62)*vivo-ac*.34+(mt?mt.incl:0);
  /* lo que hace en su puesto del campamento */const tf=!c.arma&&!c.sent&&c.pu&&c.pu.fa&&(c.tk??1)>.01?(c.tk??1)*quieto*vivo:0,fa=tf?faena(c,t,h[6],h[13]):null,leF=fa?fa.lean*tf:0;
  const zl=c.zombi&&!c.saq&&c.muerto==null;const giroC=(-.15*co*lerp(.7,1.25,rb)*mv*(1-q*.6)-firme*(largo?.20:.0)*vivo)*vivo,giroP=(lerp(.17,.27,rb)*co*mv*(1-q*.7)-Math.max(q,kr*.7)*(largo?.30:.05))*vivo+tor;
  K[0]=giraEn(h[0],giroC*.8+cad+.15*s*rep,lean*.22+leF*.5,Math.sin(w)*.045*mv*(1-rb*.4)*vivo+.15*s*rep);K[0][12]+=quieto*(.004*Math.sin(t*.6));
  const y1=-giroC*.8+giroP-cad;const cb=(c.cab||0)*vivo*(1-q);K[1]=mm4(K[0],giraEn(h[1],y1*.45+cb*.10-.12*s*rep+(fa&&fa.giro||0)*tf*.5,lean*.42+leF*.3+(zl?.16:0),-Math.sin(w)*.03*mv*vivo-.13*s*rep+(zl?.07*Math.sin(t*1.3+(c.off||0)):0)));K[2]=mm4(K[1],giraEn(h[2],y1*.55+cb*.14-.10*s*rep,lean*.36+leF*.2+idle*.006*quieto,-Math.sin(w)*.02*mv*vivo-.10*s*rep));
  const ladeo=q*(largo?.16:.03)*vivo+(zl?.28*Math.sin((c.off||0)*7):0);K[3]=mm4(K[2],giraEn(h[3],-giroP*.45+cb*.34,-lean*.40-pit*.3+q*.06*vivo+kr*.16-ac*.42,ladeo*.4));K[4]=mm4(K[3],giraEn(h[4],-giroP*.55+cb*.42+idle*.015*quieto,-lean*.5-pit*.4+(fa?(fa.mira||0)*tf-leF*.25:0)+q*(largo?.10:.02)*vivo+kr*.20-ac*.42,ladeo*.6));
  const eg=q*(largo?.10:.07)+kr*.05;for(const[i,g]of[[5,1],[12,-1]])K[i]=mm4(K[2],giraEn(h[i],g*-eg,0,g*(idle*.008*quieto+.04*q+ac*.16)));
  // --- arma y manos ---
  const T2=K[2],AT=mm4(RT,T2),iAT=rigInv(AT),mano={},hr=h[13],hl=h[6],E=ar?AGARRE[ar].E:1;let AW=null;
  const AR0=mm4(A,RT);
  const suelta=g=>{const u=g>0?hl:hr,f=g>0?-co:co,am=g<0&&largo?.72:1,a=f*lerp(.42,.88,rb)*am*mv-.30*rb*mv,b=a+lerp(.16+.18*mv+.10*Math.max(0,f)*mv,1.42+.22*f,rb*mv),l1=.268,l2=.243,x=u[0]+g*((.05+.05*rb*mv)*(mu?.8:1)+anc)-g*.07*rb*mv*Math.max(0,f);const R={p:H(x,u[1]-l1*Math.cos(a)-l2*Math.cos(b),u[2]+.01+l1*Math.sin(a)+l2*Math.sin(b)),d:v3.n(H(-g*.05-g*.2*rb*mv,-Math.cos(b+.08),Math.sin(b+.08))),n:v3.n(H(-g,-.1*rb,-.3*(1-rb))),e:H(g*(.35+anc*2),0,-1)};const k=aire*(1-firme);if(k>.01){R.p=mezV(R.p,H(u[0]+g*(.42+anc*.4),u[1]-.02+(c.vy<0?.08:0),.02),k);R.d=v3.n(mezV(R.d,H(g*.8,-.15,.5),k));R.n=v3.n(mezV(R.n,H(0,-1,-.1),k))}return R};
  if(ar==='machete'){mano.L=suelta(1);const z=c.golpe>0?1-c.golpe/.4:-1;let P,D,N;if(z>=0){const o=sst(.12,.62,z);P=H(lerp(-.30,.14,o),lerp(.92,.34,o),lerp(.12,.44,Math.sin(o*PI*.6)));D=v3.n(H(lerp(-.1,.5,o),lerp(.75,-.55,o),lerp(.5,.75,o)));N=v3.n(H(lerp(1,.3,o),lerp(0,-.9,o),.2))}else{const m=suelta(-1);P=v3.a(m.p,H(-.02,.12,.16));D=v3.n(H(0,-.35,1));N=H(1,0,-.1)}
    mano.R={g:'puno',p:P,d:D,n:N,e:H(-.6,-.5,-.6)};const th=v3.n(v3.x(D,N)),c2=v3.a(v3.a(P,D,.085),N,.03);AW=mm4(T2,arma3(c2,v3.n(v3.a(th,D,.75)),v3.m(D,-1),E))}
  else if(ar){const g=AGARRE[ar],der=g.der,re=c.retro||0;let W;
    // apuntando: el arma va derecha hacia donde mira el cuerpo, apoyada en el hombro que ya se movió
    const lz=(lej-.075)*.8,brs=Math.sin(t*1.7)*.004*quieto,ty=-alto; // ty: el piso, para poner las manos a la altura de la foto
    const enG=(G,f,u)=>{f=v3.n(f);const iz=v3.n(v3.x(u,f)),up=v3.x(f,iz);return arma3(v3.a(v3.a(G,up,-der[1]*E),f,-der[2]*E),f,up,E)},esc=alto/.965;
    // descanso (figura del centro de la foto): culata arriba en el hombro derecho, boca abajo a la izquierda, atravesado delante del pecho
    const bal=s*mv*(1-ag*.5),gol=Math.cos(2*w)*mv;
    if(largo){const Pk=mP(AT,H(hr[0]+.055,hr[1]+(mu?.03:.055),hr[2]+(mu?.066:.088)+lej*.4)),fa=[0,Math.sin(pit),Math.cos(pit)],O=v3.a(Pk,fa,g.cul*E-re*.022),a=mm4(iAT,marco(O,-pit-re*.012,0,E));
      const G0=H((-.062+.030*bal-.050*rb*mv)*(mu?.85:1),(.395-.055*hinca+brs+.014*gol*rb+.045*rb*mv)*esc,.235+.075*hinca+lz-(mu?.02:0)+.035*rb*mv),fr=v3.n(mezV(mezV([.69,-.61,.39],[.52,-.66,.62],hinca),[.56+.10*co,-.16+.05*gol,.80-.08*co],rb*mv)),b=enG(G0,fr,[.05,1,.05]);c.uno=0;/* con arma siempre va en las dos manos, también corriendo y saltando */const m=suelta(-1),gd=v3.n(H(-.06,-.52+.16*co*mv,1)),u2=H(0,1,0),o0=v3.a(v3.a(m.p,gd,.075),m.n,.03),b1=enG(o0,gd,u2);W=mezcla(mezcla(b,b1,c.uno*(1-firme)),a,q)}
    else{const pecho=mP(AT,H(-.02,mu?.665:.70,.02)),fa=[0,Math.sin(pit),Math.cos(pit)],O=v3.a([pecho[0],pecho[1]-.05*ac,pecho[2]],fa,lerp(.50,.30,ac)-re*.03),a=mm4(iAT,marco(O,-pit-re*.10,0,E));
      /* descanso copiado del video: arriba, cerca de la barbilla, con las dos manos y la boca al cielo; corriendo la baja un poco */const co2=rb*mv*(1-ag*.5),b0=enG(H(-.035+.022*bal*co2,(lerp(.640,.500,co2)-.05*hinca+brs+.012*gol*rb)*esc,.330+lz-.02*co2),v3.n(mezV([.04,.88,.47],[.22,.42,.88],co2)),v3.n(mezV([0,.45,-.88],[0,.9,-.4],co2))),m=suelta(-1),gd=v3.n(v3.a(m.d,H(0,0,1),.15)),b1=(()=>{const y=v3.n(v3.a(v3.x(m.n,gd),gd,0)),up=y[1]<0&&Math.abs(gd[1])<.7?v3.m(y,-1):y;const o=v3.a(v3.a(m.p,gd,.075),m.n,.03);return arma3(v3.a(v3.a(o,up,-der[1]*E),gd,-der[2]*E),gd,up,E)})();
      c.uno=0;W=mezcla(mezcla(b0,b1,c.uno),a,q)}
    if(rep>.02&&largo){const kr2=rep*(c.apunta?0:1);W=mm4(W,M4.trs(F16(),.03*s*kr2,.02*kr2,(-.06-.10*co)*kr2,(.42+.34*s)*kr2,-(.24+.12*co)*kr2,.35*kr2))}
    // recargando: el arma sube cerca del hombro, con la boca hacia arriba y el cargador hacia la mano izquierda
    if(kr>0){const tp=(x,n)=>Math.exp(-((ur-x)*(ur-x))/n),go=tp(.635,.0005)*.030,mo=tp(.80,.0006),Wr=largo?enG(H(-.205,(.525+go)*esc,.250+lz-mo*.02),[.02,.86+mo*.12,.62],[-.45,.45,-.75]):enG(H(-.13,(.56+go)*esc,.32+lz),[.06,.62+mo*.2,.78],[-.45,.85,-.3]);W=mezcla(W,Wr,kr)}
    // cambiando de arma, como en el video: la larga sale por encima del hombro derecho; la pistola, de la funda del muslo
    if(sube>0){const Wh=largo?enG(H(hr[0]-.02,hr[1]+.17,-.02),[-.25,.55,-.80],[.1,.75,.6]):enG(H(hr[0]-.075,.010,.045),[-.03,-.99,.12],[0,.12,1]);W=mezcla(W,Wh,sst(0,1,sube))}
    /* si el brazo no alcanza, la izquierda se corre hacia atrás por el guardamano (hasta 5 cm) y, si falta, el arma se acerca al cuerpo */
    const AG=AGM[mu?'m':'h'][ar];let corre=0;if(sube<=0){const iT=rigInv(T2),hom={L:mP(iT,mP(K[5],hl)),R:mP(iT,mP(K[12],hr))},lar=L=>(hyp(...J.br[L].u0)+hyp(...J.br[L].f0))*.985,ej=[W[8]/E,W[9]/E,W[10]/E],lL=lar('L'),lR=lar('R'),pone_=(L,q)=>v3.a(mP(W,AG[L].p),ej,L==='L'?-q:0);
      if(largo){const v=v3.s(pone_('L',0),hom.L),b=v3.d(v,ej),c2=v3.d(v,v)-lL*lL;if(c2>0){const dd=b*b-c2;corre=Math.min(.05,dd>0?b-Math.sqrt(dd):b);if(corre<0)corre=0}}
      W=new Float32Array(W);for(let n=0;n<10;n++){let ok=1;for(const[L,l]of[['L',lL],['R',lR]]){const v=v3.s(pone_(L,corre),hom[L]),d=hyp(...v);if(d>l+.0005){ok=0;for(let i=0;i<3;i++)W[12+i]-=v[i]/d*(d-l)}}if(ok)break}}
    const aL=aire*(1-firme);
    const f=[W[8]/E,W[9]/E,W[10]/E],up=[W[4]/E,W[5]/E,W[6]/E],iz=[W[0]/E,W[1]/E,W[2]/E],abajo=mD(iAT,[0,-1,0]),eW=v=>{const r=mD(W,v);return[r[0]/E,r[1]/E,r[2]/E]};
    /* las dos manos van donde las calculó agarres.py; sin apuntar, el índice descansa fuera del gatillo */mano.R={p:mP(W,AG.R.p),d:eW(AG.R.d),n:eW(AG.R.n),g:mezG(AG.R.s,AG.R.g,sst(.3,.9,q)),e:ac>.3?v3.a(abajo,H(-.9,0,0)):v3.a(H(-.5-ag*.1,-1,-.25),H(-.35*q,0,0),largo?1:.4)};{const er=(1-q)*(1-(c.uno||0))*(1-sube)*(ac>.3?0:1);mano.R.e=mezV(mano.R.e,largo?H(-1,-.30-.4*kr,-.50):H(-.9,-.7,-.3),er*.9)}
    // cerrojo del francotirador: suelta el mango, levanta, tira, empuja y vuelve
    if(ar==='fran'&&c.cerr>0&&c.cerr<.86&&ur<0){const u=1-c.cerr/.86,b=mP(W,[-.057,-.017,.041]),z=u<.22?0:u<.45?sst(.22,.45,u):1-sst(.50,.74,u),k=sst(0,.20,u)*(1-sst(.78,1,u)),pb2=v3.a(v3.a(v3.a(b,f,-.075*z-.03),iz,-.035),up,-.035+.02*z);mano.R.p=mezV(mano.R.p,pb2,k);mano.R.d=v3.n(mezV(mano.R.d,v3.n(v3.a(v3.a(f,up,.55),iz,.25)),k));mano.R.n=v3.n(mezV(mano.R.n,v3.n(v3.a(iz,f,-.2)),k));mano.R.g=mezG(mano.R.g,GESTO.puno,k)}
    const m0={p:v3.a(mP(W,AG.L.p),f,-corre),d:eW(AG.L.d),n:eW(AG.L.n),g:AG.L.g,e:ac>.3?v3.a(abajo,H(largo?.55:.8,0,0)):largo?H(.30,-1,-.05):H(.55,-1,-.2)};let m=m0;
    if(ac<.3)m.e=mezV(largo?H(1,-.62,-.25):H(.9,-.8,-.2),m.e,q);
    let Mc=W;
    if(ur>=0){const C=CARGA[ar],bj=v3.n(v3.a(v3.a(v3.m(up,C.baja[1]),f,C.baja[2]),iz,.10)),q0=mP(W,C.ag),dm1=v3.n(v3.a(v3.a(v3.m(up,.9),f,.45),iz,-.25)),nm=v3.n(v3.a(v3.m(iz,-1),f,-.15)),pm=v3.a(v3.a(q0,dm1,-.065),nm,-.034),pb=H(.12,.30*esc,.20+lej*1.1+lz*.2),db=v3.n(H(-.55,-.55,-.55)),nb=v3.n(H(-.2,.45,-.9)),t0=mP(W,C.tira),dt1=v3.n(v3.a(v3.a(v3.m(iz,-1),f,.10),up,.10)),nt=v3.n(v3.a(v3.m(up,-1),f,-.1)),pt=v3.a(v3.a(t0,dt1,-.075),nt,-.022);
      const KF=[[.06,m.p,m.d,m.n],[.15,pm,dm1,nm],[.19,pm,dm1,nm],[.26,v3.a(pm,bj,.17),dm1,nm],[.39,pb,db,nb],[.45,pb,db,nb],[.56,v3.a(pm,bj,.16),dm1,nm],[.63,v3.a(pm,bj,-.004),dm1,nm],[.66,pm,dm1,nm],[.75,pt,dt1,nt],[.81,v3.a(pt,f,-.055),dt1,nt],[.84,v3.a(pt,f,-.055),dt1,nt],[.93,m.p,m.d,m.n]];
      let a=KF[0],b=KF[0];for(let i=0;i<KF.length;i++)if(ur>=KF[i][0]){a=KF[i];b=KF[i+1]||KF[i]}const k=b[0]>a[0]?sst(a[0],b[0],ur):0,P=mezV(a[1],b[1],k);m={p:P,d:v3.n(mezV(a[2],b[2],k)),n:v3.n(mezV(a[3],b[3],k)),g:mezG(mezG(AG.L.g,GESTO.abierta,sst(.05,.10,ur)),GESTO.cargador,sst(.11,.15,ur)*(1-sst(.67,.70,ur))+sst(.72,.76,ur)*(1-sst(.84,.88,ur))),e:H(1,-.38,-.22)};if(ur>.88)m.g=mezG(m.g,AG.L.g,sst(.88,.95,ur));
      const mueve=()=>{const M=new Float32Array(W);for(let i=0;i<3;i++)M[12+i]+=P[i]-pm[i];return M};if(ur>.17&&ur<.27||ur>.45&&ur<.65)Mc=mueve();else if(ur>=.27&&ur<=.45)Mc=null;
      if(ur>=.26&&!c.tiro){c.tiro=1;c.magCae=mm4(AR0,mm4(T2,mueve()))}}else c.tiro=0;
    if(sube>0){const l={p:H(.15,.32*esc,.24+lz),d:v3.n(H(-.6,-.1,.75)),n:v3.n(H(-.75,-.1,-.6)),e:H(1,-.7,-.3)},o=sst(0,.5,sube);m={g:mezG(m.g,GESTO.suelta,o),p:mezV(m.p,l.p,o),d:v3.n(mezV(m.d,l.d,o)),n:v3.n(mezV(m.n,l.n,o)),e:mezV(m.e,l.e,o)}}
    {const o=1-(c.uno||0)*(1-(largo?firme:q)),l=suelta(1);mano.L=o>.99?m:{g:m.g,p:mezV(l.p,m.p,o),d:v3.n(mezV(l.d,m.d,o)),n:v3.n(mezV(l.n,m.n,o)),e:mezV(l.e,m.e,o)}}c.mc=Mc?mm4(T2,Mc):null;
    AW=mm4(T2,W)}
  else{mano.L=suelta(1);mano.R=suelta(-1);if(fa){mano.L=mezP(mano.L,fa.L,tf);mano.R=mezP(mano.R,fa.R,tf);if(tf>.5){mano.L.g=fa.gL||'suelta';mano.R.g=fa.gR||'puno'}}
    if(c.zombi&&!c.saq&&c.muerto==null){const gz=c.golpe>0?Math.sin((1-c.golpe/.4)*PI):0,o=c.off||0;for(const g of[1,-1]){const u=g>0?hl:hr,b=Math.sin(t*1.9+o+g)*.05;mano[g>0?'L':'R']={p:H(u[0]*.72+Math.sin(t*1.1+o*2)*.03,u[1]-(g>0?.02:.13)+b+gz*.10,u[2]+.40+gz*.10),d:v3.n(H(-g*.12,-.18+b*2+gz*.5,1)),n:v3.n(H(-g*.25,-1,-.1)),e:H(g*.9,-.7,-.3)}}}
    else if(mt){for(const g of[1,-1])mano[g>0?'L':'R']={g:'puno',p:mP(iAT,H(g*.075,.255+mt.man,.335+mt.ade)),d:v3.n(mD(iAT,v3.n(H(-g*.42,-.10,1)))),n:v3.n(mD(iAT,v3.n(H(-g*.75,-.65,-.05)))),e:H(g*.75,-1,-.55)}}
    else if(c.sent){for(const g of[1,-1])mano[g>0?'L':'R']={g:c===P1?'puno':'suelta',p:H(g*.155,.075+(g>0?0:.01),.285),d:v3.n(H(-g*.18,-.12,1)),n:v3.n(H(-g*.1,-1,-.1)),e:H(g*.8,.1,-1)}}
    else if(c.pose==='alto'){mano.R={g:'abierta',p:H(hr[0]-.05,hr[1]+.47,hr[2]+.09),d:v3.n(H(.05,1,.12)),n:H(0,0,1),e:H(-1,-.2,0)}}
    else if(c.pose==='jarra'){for(const g of[1,-1]){const u=g>0?hl:hr;mano[g>0?'L':'R']={p:H(u[0]*.92+g*.04,.20,.10),d:v3.n(H(-g*.75,-.25,.45)),n:v3.n(H(-g*.5,-.2,-.8)),e:H(g,.05,-.35)}}}
    else if(c.saluda&&c.muerto==null)mano.R={g:'abierta',p:H(hr[0]-.12+Math.sin(t*8)*.07,hr[1]+.46,hr[2]+.10),d:v3.n(H(Math.sin(t*8)*.25,1,.1)),n:H(0,0,1),e:H(-1,-.3,0)}}
  for(const[L,i]of[['L',6],['R',13]]){const B=J.br[L],m=mano[L],Sh=mP(K[i-1],h[i]),P=mP(T2,m.p),D0=v3.s(P,Sh),l1=hyp(...B.u0),l2=hyp(...B.f0),dl=hyp(...D0),d=clamp(dl,Math.abs(l1-l2)+.02,(l1+l2)*.995),D=v3.n(D0),e=mD(T2,m.e||[0,0,-1]),pr=v3.n(v3.a(e,D,-v3.d(e,D))),a=(l1*l1-l2*l2+d*d)/(2*d),hh=Math.sqrt(Math.max(0,l1*l1-a*a)),uT=v3.a(v3.m(D,a),pr,hh),fT=v3.s(v3.m(D,d),uT),nT=v3.x(uT,fT);
    const R1=giro3(uT,nT,B.u0,B.n0),R2=giro3(fT,nT,B.f0,B.n0),RH=giro3(mD(T2,m.d),mD(T2,m.n),B.med,B.palma),El=v3.a(Sh,uT),Wr=v3.a(El,fT);
    const rel=mm4(tras(R2),RH),fx=v3.n(B.f0),p0=v3.n(B.n0),p1=mD(rel,p0),tw=Math.atan2(v3.d(v3.x(p0,p1),fx),v3.d(p0,p1));K[i]=pone(R1,Sh,h[i]);K[i+1]=pone(mm4(R2,ejeG(fx,clamp(tw,-1.6,1.6)*.5)),El,h[i+1]);K[i+2]=pone(RH,Wr,h[i+2])}
  // --- piernas: la rodilla se dobla sola para que el pie llegue a su sitio ---
  const iRT=rigInv(RT),tob=h[11][1]-suelo;
  for(const p of pies){const i=p.g>0?9:16,g=p.g;
    const kA=fall>.02?1:sst(.25,.85,ac),tum=kA>0&&!(fall>.02);let F=null;
    if(kA>0&&!tum){const caido=fall>.02&&ac<.5,r=caido?0:mv*sst(-.35,.95,g*s),x1=giraEn(h[i],0,caido?-.10*(g+1):lerp(.03,.0,r),g*(caido?.10:lerp(.22,1.32,r))),kn=mm4(M4.trs(F16(),h[i+1][0],h[i+1][1],h[i+1][2],g*(caido?0:lerp(.75,1.54,Math.min(1,r*2))),0,0),mm4(M4.trs(F16(),0,0,0,0,caido?.06:lerp(.05,1.62,r),0),M4.trs(F16(),-h[i+1][0],-h[i+1][1],-h[i+1][2])));
      F=[mm4(K[0],x1)];F[1]=mm4(F[0],kn);F[2]=mm4(F[1],giraEn(h[i+2],g*(caido?.35:.25),caido?.25:lerp(1.0,.55,r),0));if(kA>=1){for(let n=0;n<3;n++)K[i+n]=F[n];continue}}
    const Hp=mP(K[0],h[i]),su=Math.sin(Math.max(0,p.pf))*.125,ad=(1-Math.cos(p.pf))*.10,Tm=mP(iRT,[p.T[0]+Math.sin(p.yf)*ad,tob+p.T[1]+su,p.T[2]-.01+ad*.6]);
    /* acostado, copiado del video: una pierna estirada y la otra sube la rodilla hacia afuera, pegada al piso; el pie arrastra con la punta abajo */
    let rA=0,hpA=null;if(tum){rA=mv*sst(-.45,.95,g*s);hpA=mP(RT,Hp);const L=hyp(...v3.s(h[i+1],h[i]))+hyp(...v3.s(h[i+2],h[i+1])),af=mP(iRT,[hpA[0]+g*lerp(.17,.27,rA),lerp(.125,.115,rA),hpA[2]-L*lerp(.99,.66,rA)]);for(let n=0;n<3;n++)Tm[n]=lerp(Tm[n],af[n],kA)}
    const u0=v3.s(h[i+1],h[i]),f0=v3.s(h[i+2],h[i+1]),l1=hyp(...u0),l2=hyp(...f0),D0=v3.s(Tm,Hp),d=clamp(hyp(...D0),.12,(l1+l2)*.9985),D=v3.n(D0),kd=mD(iRT,mt?v3.n([g*.62,.30,1]):c.sent?v3.n([g*.12,1,.45]):v3.n([g*.10+Math.sin(p.yf)*.6,ag*quieto*(g<0?-.55:.2),1])),a=(l1*l1-l2*l2+d*d)/(2*d),hh=Math.sqrt(Math.max(0,l1*l1-a*a));if(tum){const yc=hpA[1]+mD(RT,D)[1]*a,py=clamp((yc-.085)/Math.max(hh,.01),.12,.97),kp=mD(iRT,[g*Math.sqrt(1-py*py),-py,0]);for(let n=0;n<3;n++)kd[n]=lerp(kd[n],kp[n],kA)}
    const pr=v3.n(v3.a(kd,D,-v3.d(kd,D))),uT=v3.a(v3.m(D,a),pr,hh),fT=v3.s(v3.m(D,d),uT),ej=v3.n(v3.x(pr,D));
    const Kn=v3.a(Hp,uT),An=v3.a(Kn,fT);K[i]=pone(giro3(uT,ej,u0,[1,0,0]),Hp,h[i]);K[i+1]=pone(giro3(fT,ej,f0,[1,0,0]),Kn,h[i+1]);const RF=mm4(iRT,M4.trs(F16(),0,0,0,p.yf-g*.10,p.pf,0));RF[12]=RF[13]=RF[14]=0;let R2=RF;if(tum){const z=v3.n([g*lerp(.45,.62,rA),-.75,-.42]),x=v3.n(v3.x([0,.42,.9],z)),y=v3.x(z,x),m=mm4(iRT,new Float32Array([x[0],x[1],x[2],0,y[0],y[1],y[2],0,z[0],z[1],z[2],0,0,0,0,1]));m[12]=m[13]=m[14]=0;R2=mezcla(RF,m,kA);R2[12]=R2[13]=R2[14]=0}K[i+2]=pone(R2,An,h[i+2])}
  const o=c.kb||(c.kb=new Float32Array(49*16)),AR=mm4(A,RT);for(let i=0;i<19;i++)M4.mul(TK,AR,K[i]),o.set(TK,i*16);
  for(const[L,i,n]of[['L',8,19],['R',15,34]]){const g=mano[L].g||(c.zombi&&!c.saq?'garra':'suelta'),F=typeof g==='string'?dedosFijos(J,L,g):doblaDedos(J,L,g),B=o.subarray(i*16,i*16+16);for(let k=0;k<15;k++)M4.mul(TK,B,F.subarray(k*16,k*16+16)),o.set(TK,(n+k)*16)}c.wm=AW?mm4(AR,AW):null;c.hw=fa&&tf>.35?fa.h.filter(q=>q[0]).map(q=>[q[0],mm4(AR,mm4(T2,arma3(mezV(q[1],[q[1][0],q[1][1]-.12,q[1][2]-.08],1-tf),q[2],q[3],1)))]):null;c.wc=AW&&c.mc?mm4(AR,c.mc):null;
  // las armas largas que no tiene en las manos van cruzadas en la espalda
  c.wb=[];if(c.lleva&&!fall){if(ar!=='pistola'&&c.lleva.includes('pistola')){const m=h[16];c.wb.push({k:'pistola',M:mm4(AR,mm4(K[16],arma3([m[0]-(mu?.088:.098)-(tj?.02:0),m[1]-.095,m[2]+.030],[.03,-1,.03],[0,.03,1],.60)))})}let n=0;for(const k of c.lleva){if(k===ar||!AGARRE[k].cul)continue;const x=n++?-1:1,z=-(mu?.085:.125+(tj?.055:0))-n*.035,fb=v3.n([-.40*x,-.915,-.04]),B=arma3([.045*x,.40+n*.01,z],fb,v3.n([.915*x,-.40,.0]),.74);c.wb.push({k,M:mm4(AR,mm4(K[2],B))})}}}
const TK=F16();
const marco=(p,rx,ry,e)=>M4.trs(F16(),p[0],p[1],p[2],ry,rx,0,e);
const arma3=(p,z,y,e)=>{z=v3.n(z);const x=v3.n(v3.x(y,z));y=v3.x(z,x);return new Float32Array([x[0]*e,x[1]*e,x[2]*e,0,y[0]*e,y[1]*e,y[2]*e,0,z[0]*e,z[1]*e,z[2]*e,0,p[0],p[1],p[2],1])};
const mezcla=(a,b,k)=>{const e=hyp(a[0],a[1],a[2]),L=i=>[lerp(a[i],b[i],k),lerp(a[i+1],b[i+1],k),lerp(a[i+2],b[i+2],k)];return arma3(L(12),L(8),L(4),e)};
const armaM={};function mallaArma(k,p=''){const n=k+p;if(!armaM[n]){const B=new MB();arma(B,k,p);armaM[n]=mesh(B)}return armaM[n]}
