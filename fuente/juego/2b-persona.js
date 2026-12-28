const PV=window.VERSION_P?'?v='+window.VERSION_P:'';
/* ===== 2b. LAS DOS PERSONAS DEL DOMINÓ: malla con huesos, piel, ropa y pelo =====
   Los datos están en la carpeta p/. Salen del repositorio Domino-del-barrio- (cuerpos de MakeHuman, dominio público CC0). */
const PELOS={h:[['','Rapado'],['short02','Corto'],['short04','De lado'],['culturalibre_hair_02','Rizado']],m:[['bob02','Melena'],['elvs_double_mh_braid','Trenza'],['culturalibre_hair_01','Largo'],['rehmanpolanski_hair_bun_brown','Moño']]};
const TONO=['#dba886','#bf8a68','#9f6a4a','#855338','#6b4029','#4a2a1c'],TINTE=['#17110f','#443731','#4a2a18','#8a3518','#b98a4a','#b9b5b0'];
const CAMISA=[['Camuflaje',null],['Oliva','#66713f'],['Caqui','#a98c60'],['Gris','#6b6f6a'],['Negra','#2b2927']],JEAN=[['Oliva','#66713f'],['Caqui','#b79a6c'],['Gris','#6f736d'],['Negro','#34343a']];
const PE={d:{},t:{},P:null,S:null};
const PVX=`layout(location=0)in vec3 aP;layout(location=1)in vec3 aN;layout(location=2)in vec2 aU;layout(location=3)in uvec4 aI;layout(location=4)in vec4 aW;layout(location=5)in vec2 aV;layout(location=6)in float aM;
uniform mat4 uVP,uSM;uniform mat4 uH[19];out vec3 vW,vN;out vec2 vU,vV;out float vM;out vec4 vS;
void main(){vV=aV/16384.;vM=aM;mat4 m=uH[aI.x]*aW.x+uH[aI.y]*aW.y+uH[aI.z]*aW.z+uH[aI.w]*aW.w;vec4 p=m*vec4(aP/20000.,1.);vW=p.xyz;vN=normalize(mat3(m)*aN);vU=aU/16384.;vS=uSM*vec4(p.xyz+vN*.05,1.);gl_Position=uVP*p;}`;
const PFX=`in vec3 vW,vN;in vec2 vU,vV;in float vM;in vec4 vS;uniform sampler2D uX;uniform vec3 uCol;uniform float uAt,uTi;`+LIT+`
void main(){vec4 a=mix(texture(uX,vU),texture(uX,vV),vM);if(uAt>0.&&a.a<uAt)discard;vec3 n=normalize(vN);bool f=gl_FrontFacing;if(!f)n=-n;vec3 c=a.rgb*uCol;float g=.03;
 if(uTi>1.5){float h=sqrt(a.r);c=uCol*mix(.35,1.9,smoothstep(.1,1.,h));g=.18*h;}else if(uTi>.5)g=.10;else if(!f)c*=.3;
 float ao=mix(.62,1.,smoothstep(0.,1.2,vW.y));vec3 r=lit(c,n,vW,vS,g,ao);
 if(uTi>.5&&uTi<1.5){float e=1.-max(dot(n,normalize(uEye-vW)),0.);r+=c*vec3(1.,.55,.38)*e*e*.25*(uSunC*.5+uSky);}
 O=vec4(fin(r,vW),uAt<0.?a.a*uAl:uAl);}`;
function peGL(){if(PE.P)return;PE.P=prog(PVX,PFX);PE.S=prog(PVX,'in vec2 vU;uniform sampler2D uX;uniform float uAt;void main(){if(uAt>0.&&texture(uX,vU).a<uAt)discard;}')}
function peMalla(m){const b=Uint8Array.from(atob(m.d),c=>c.charCodeAt(0));m.d=null;const Z=m.paso||24,va=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,b.subarray(0,m.nv*Z),gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,b.subarray(m.nv*Z),gl.STATIC_DRAW);
  for(let i=0;i<5;i++)gl.enableVertexAttribArray(i);gl.vertexAttribPointer(0,3,gl.SHORT,false,Z,0);gl.vertexAttribPointer(1,3,gl.BYTE,true,Z,8);gl.vertexAttribPointer(2,2,gl.SHORT,false,Z,12);gl.vertexAttribIPointer(3,4,gl.UNSIGNED_BYTE,Z,16);gl.vertexAttribPointer(4,4,gl.UNSIGNED_BYTE,true,Z,20);if(Z>24){gl.enableVertexAttribArray(5);gl.enableVertexAttribArray(6);gl.vertexAttribPointer(5,2,gl.SHORT,false,Z,24);gl.vertexAttribPointer(6,1,gl.UNSIGNED_BYTE,true,Z,28)}gl.bindVertexArray(null);return{va,ini:m.ini,p:m.p}}
const peDatos=s=>PE.d[s]||(PE.d[s]=new Promise((ok,no)=>{const e=document.createElement('script');e.src=`p/${s}.js${PV}`;e.onload=()=>{const j=window.PERS[s];peGL();j.cuerpo=peMalla(j.cuerpo);for(const k in j.pelos)j.pelos[k]=peMalla(j.pelos[k]);ok(j)};e.onerror=()=>{PE.d[s]=null;e.remove();no(Error('p/'+s))};document.head.append(e)}));
/* trajes completos: tapan todo menos la cara, el cuello y las manos. Se hacen con herramientas/traje.py (ver la guía) */
const TRAJES={h:[null,{n:'Militar completo',f:'h_comando',t:{traje:['h_comando',[.66,.655,.66]],botas:['h_comando_botas',[.66,.64,.62]]},ancho:.075,lejos:.075}],m:[null]};
const peTraje=f=>PE.d[f]||(PE.d[f]=new Promise((ok,no)=>{const e=document.createElement('script');e.src=`p/${f}.js${PV}`;e.onload=()=>{const j=window.PERS[f],q=peMalla(j);q.suelo=j.suelo;ok(q)};e.onerror=()=>{PE.d[f]=null;e.remove();no(Error(f))};document.head.append(e)}));
const peTex=n=>PE.t[n]||(PE.t[n]=new Promise((ok,no)=>{const i=new Image();i.onload=()=>{const t=canvasTex(i,1);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);ok(t)};i.onerror=()=>{PE.t[n]=null;no(Error(n))};i.src=`p/${n}.webp${PV}`}));
const linC=(h,k=1)=>hex(h).map(v=>v*k);
/* viste a la persona según lo escogido; devuelve todo listo para dibujar */
async function peViste(k){const s=k.cuerpo===1?'m':'h',to=5-clamp(k.piel|0,0,5),pe=(PELOS[s][k['pelo_'+s]??(s==='h'?1:0)]||PELOS[s][0])[0],ca=(CAMISA[k.camisa|0]||CAMISA[0])[1],n=[`${s}_cara${to}`,`${s}_piel${to}`,`${s}_eyes`,ca?`${s}_lisa`:`${s}_camu`,`${s}_pants`,`${s}_zapatos`,`${s}_lash`];if(s==='h')n.push('h_brow');if(pe)n.push(`${s}_pelo_${pe}`);
  const[d,...t]=await Promise.all([peDatos(s),...n.map(peTex)]),ti=TINTE[k.tinte|0]||TINTE[0],B=[1,1,1],ht=linC(ti,k.tinte?1.25:1.9);
  const M={head:[t[0],B,0,1],cuerpo:[t[1],B,0,1],eyes:[t[2],B,0,1],camisa:[t[3],ca?linC(ca,.85):[.62,.60,.58],.5,0],pants:[t[4],linC((JEAN[k.pant2|0]||JEAN[0])[1],.68),.5,0],zapatos:[t[5],[.55,.5,.46],.5,0],lash:[t[6],B,-1,0]};if(s==='h')M.brow=[t[7],linC(ti,1),-1,0];
  const tj=TRAJES[s][k.traje|0];if(tj){const[m,...q]=await Promise.all([peTraje(tj.f),...Object.values(tj.t).map(v=>peTex(v[0]))]),X={manos:M.cuerpo};Object.keys(tj.t).forEach((n,i)=>X[n]=[q[i],tj.t[n][1],0,0]);for(const n of['cuerpo','camisa','pants','zapatos'])delete M[n];return{s,d,M,tj,extra:{m,M:X},pelo:pe?{m:d.pelos[pe],t:[t[t.length-1],ht,.38,2]}:null}}
  return{s,d,M,pelo:pe?{m:d.pelos[pe],t:[t[t.length-1],ht,.38,2]}:null}}
function peDibuja(c,sh,hd){const e=c.per,p=sh?PE.S:PE.P,u=p.u;gl.uniformMatrix4fv(u.uH,false,c.kb);gl.disable(gl.CULL_FACE);gl.uniform1i(u.uX,5);gl.activeTexture(gl.TEXTURE5);
  const una=(m,q,mt)=>{gl.bindTexture(gl.TEXTURE_2D,mt[0]);gl.uniform1f(u.uAt,mt[2]);if(!sh){gl.uniform3fv(u.uCol,mt[1]);gl.uniform1f(u.uTi,mt[3]);if(mt[2]<0){gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE);gl.depthMask(false)}}
    hd?gl.drawElements(gl.TRIANGLES,q[2],gl.UNSIGNED_SHORT,q[1]*2):gl.drawElements(gl.TRIANGLES,q[4],gl.UNSIGNED_SHORT,(m.ini+q[3])*2);if(!sh&&mt[2]<0){gl.disable(gl.BLEND);gl.depthMask(true)}};
  gl.bindVertexArray(e.d.cuerpo.va);for(const q of e.d.cuerpo.p)if(e.M[q[0]]&&!(e.M[q[0]][2]<0&&(sh||!hd)))una(e.d.cuerpo,q,e.M[q[0]]);if(e.extra){gl.bindVertexArray(e.extra.m.va);for(const q of e.extra.m.p)una(e.extra.m,q,e.extra.M[q[0]])}if(e.pelo){gl.bindVertexArray(e.pelo.m.va);una(e.pelo.m,e.pelo.m.p[0],e.pelo.t)}
  gl.enable(gl.CULL_FACE)}
function pePasa(scn,sh){const l=scn.chars.filter(c=>c.per&&c.kb&&vis(c.x,1,c.z,2.4));if(!l.length)return;const p=sh?PE.S:PE.P;gl.useProgram(p.p);const hd=G.dist<16;if(sh)gl.uniformMatrix4fv(p.u.uVP,false,G.sm);else commonU(p.u,scn);
  for(const c of l){if(!sh&&c.sil&&!G.cielo){gl.uniform4f(p.u.uTint,.45,.95,1,1);gl.uniform1f(p.u.uAl,.38);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthFunc(gl.GREATER);gl.depthMask(false);peDibuja(c,0,0);gl.depthFunc(gl.LESS);gl.depthMask(true);gl.disable(gl.BLEND);gl.uniform1f(p.u.uAl,1)}
    if(!sh)gl.uniform4fv(p.u.uTint,c.hit>0?[1,.85,.8,Math.min(.6,c.hit*5)]:NT);peDibuja(c,sh,hd)}}

/* --- postura --- */
const v3={s:(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],a:(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],m:(a,k)=>[a[0]*k,a[1]*k,a[2]*k],d:(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],x:(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],n:a=>{const l=hyp(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l]}};
const mP=(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]],mD=(m,p)=>[m[0]*p[0]+m[4]*p[1]+m[8]*p[2],m[1]*p[0]+m[5]*p[1]+m[9]*p[2],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]];
const F16=()=>new Float32Array(16),mm4=(a,b)=>M4.mul(F16(),a,b),giraEn=(h,ry,rx,rz)=>mm4(M4.trs(F16(),h[0],h[1],h[2],ry,rx,rz),M4.trs(F16(),-h[0],-h[1],-h[2]));
const base3=(d,n)=>{const x=v3.n(d),z=v3.n(v3.a(n,x,-v3.d(n,x))),y=v3.x(z,x);return new Float32Array([x[0],x[1],x[2],0,y[0],y[1],y[2],0,z[0],z[1],z[2],0,0,0,0,1])};
const tras=m=>new Float32Array([m[0],m[4],m[8],0,m[1],m[5],m[9],0,m[2],m[6],m[10],0,0,0,0,1]),giro3=(d,n,d0,n0)=>mm4(base3(d,n),tras(base3(d0,n0)));
const pone=(R,a,h)=>{const q=mD(R,h),m=new Float32Array(R);m[12]=a[0]-q[0];m[13]=a[1]-q[1];m[14]=a[2]-q[2];return m}; // gira h y lo lleva al punto a
const ejeG=(f,a)=>{const[x,y,z]=f,c=Math.cos(a),s=Math.sin(a),t=1-c;return new Float32Array([t*x*x+c,t*x*y+s*z,t*x*z-s*y,0,t*x*y-s*z,t*y*y+c,t*y*z+s*x,0,t*x*z+s*y,t*y*z-s*x,t*z*z+c,0,0,0,0,1])};
/* zancada: cuánto avanza un ciclo completo (dos pasos) según la velocidad, y qué tanto es carrera */
const ESC=1.25;const paso=v=>{const r=sst(2.3,3.7,v);return{r,L:Math.max(.55,lerp(.60+.44*v,.95+.42*v,r)),d:lerp(.62,.37,r)}};
const rigInv=m=>{const o=new Float32Array(16);for(let i=0;i<3;i++)for(let j=0;j<3;j++)o[i*4+j]=m[j*4+i];o[15]=1;for(let i=0;i<3;i++)o[12+i]=-(o[i]*m[12]+o[4+i]*m[13]+o[8+i]*m[14]);return o};
const mezV=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
function posePer(c,t){const J=c.per.d,h=J.h,K=[],S=1.2*(c.esc||1),mu=c.per.s==='m',tj=c.per.tj,anc=tj?tj.ancho:0,lej=tj?tj.lejos:0,suelo=tj?c.per.extra.m.suelo:J.suelo,alto=-suelo,H=(x,y,z)=>[x,y,z];
  const vh=(c.vel||0)/S,G1=paso(vh),rb=G1.r,mv=sst(.05,.5,vh),w=(c.fase||0)%TAU,co=Math.cos(w),s=Math.sin(w),idle=Math.sin(t*1.7);
  const ag=c.ag||0,ac=c.ac||0,aire=c.aire||0; // agachado, acostado, en el aire (de 0 a 1)
  let fall=0,sink=0;if(c.muerto!=null){fall=sst(0,.5,c.muerto);sink=sst(4,6,c.muerto)*.7}let rue=0,enc=0;if(c.rueda>0){const q=1-c.rueda/.42;rue=q*TAU;enc=Math.sin(q*PI)}
  const ar=c.arma&&AGARRE[c.arma]?c.arma:null,largo=ar==='rifle'||ar==='mira',ap=c.apunta||ac>.5&&ar&&ar!=='machete'?1:0;c.ap=lerp(c.ap??ap,ap,.26);const q=c.ap,quieto=1-mv,pit=clamp(c.pit||0,-.6,.6);
  const A=M4.trs(F16(),c.x,(c.y||0)-sink,c.z,c.ry,0,0,S);
  // --- pies: en el piso van con el piso, en el aire pasan hacia delante ---
  /* caderas hacia donde corre; si va para atrás, el paso se invierte */
  let dm=Math.atan2(c.mx||0,c.mz??1),sg0=1;if(Math.abs(dm)>(c.sg0<0?1.75:2.05)){dm-=Math.sign(dm)*PI;sg0=-1}c.sg0=sg0;c.sg=lerp(c.sg??1,sg0,.22);c.lg=lerp(c.lg||0,clamp(dm,-1.35,1.35),.2);const lg=c.lg*mv*(1-ac),cl=Math.cos(lg),sl=Math.sin(lg),sg=c.sg,cad=lg*.62,esp=sst(3.9,5.2,vh)*mv,incl=(c.incl||0)*(1-ac),empu=(c.empu||0)*(1-ac),med=G1.d*G1.L/2*(1-ag*.25)*(1-ac),pies=[];
  for(const[g,f0]of[[1,0],[-1,.5]]){const p=((c.fase||0)/TAU+f0)%1,d=G1.d;let z,y=0,pi=0;if(p<d){const u=p/d;z=lerp(1,-1,u);pi=u<.16?-lerp(.32,.08,rb)*(1-u/.16):sst(.55,1,u)*lerp(.55,.8,rb)}else{const u=(p-d)/(1-d),e=u*u*(3-2*u);z=lerp(-1,1,e);y=Math.sin(PI*Math.pow(u,.8))*lerp(.07,.17,rb)+rb*.16*Math.sin(PI*Math.min(1,u*1.5));pi=lerp(lerp(.55,.8,rb),-lerp(.32,.08,rb),sst(0,.8,u))}
    const pasoL=z*med,an=lerp(.095,.055,rb)+ag*.04;let X=g*an*cl+sl*sg*pasoL,Zz=-g*an*sl+cl*sg*pasoL,ya=g*.10*(1-mv*.7)+lg*.92;
    // parado: suelto, apuntando (pie izquierdo delante) o con una rodilla en tierra
    let P0=[g*.115,0,g>0?.02:-.02],y0=g*.16,p0=0;const Pa=g>0?[.15,0,.20]:[-.17,0,-.21];P0=mezV(P0,Pa,q*(largo||ar?1:0));y0=lerp(y0,g>0?-.05:-.62,q);if(g<0)p0=0;
    if(ag){P0=mezV(P0,g>0?[.13,0,.30]:[-.11,.0,-.36],ag);y0=lerp(y0,g>0?.05:-.08,ag);p0=lerp(p0,g>0?0:1.25,ag)}
    let T=mezV([X,y,Zz],P0,quieto),pf=lerp(pi*(sg<0?-.5:1)*mv,p0,quieto),yf=lerp(ya,y0,quieto);
    if(aire){T=mezV(T,g>0?[.10,.30,.20]:[-.10,.16,-.26],aire);pf=lerp(pf,g>0?.25:.75,aire)}if(enc){T=mezV(T,[g*.12,.34,.10],enc);pf*=1-enc}
    pies.push({g,T,pf,yf})}
  // --- cadera ---
  const bob=lerp(-.018-.016*Math.cos(2*w),-.062-.040*Math.cos(2*w-G1.d*TAU),rb)*mv-Math.abs(incl)*.10-Math.abs(empu)*.05,baja=lerp(bob-.012*mv,-.004+idle*.002-.045*q,quieto)-ag*lerp(.27,.445,quieto)-enc*.34-aire*.02-(c.amort||0)*.22;
  const acR=ac*(PI/2-.06);let RT;
  if(rue)RT=mm4(M4.trs(F16(),0,alto*lerp(1,.5,enc),0,0,rue),M4.trs(F16(),0,0,0));
  else RT=mm4(M4.trs(F16(),Math.sin(w+.3)*.018*mv*(1-rb),lerp(alto+baja,.17,ac),-.25*ac+(.085*rb+.05*esp)*mv*cl*sg+empu*.16,0,acR+empu*.16,0),M4.trs(F16(),0,-.10*ac,0));
  if(!rue&&incl)RT=mm4(M4.trs(F16(),0,0,0,0,0,incl),RT);
  if(fall)RT=mm4(M4.trs(F16(),0,.14*fall,0,0,-fall*1.5*(c.cae||1),0),mm4(M4.trs(F16(),0,alto,0),M4.trs(F16(),0,0,0)));
  const vivo=1-ac,lean=(lerp(.02+.05*mv+.27*rb*mv+.10*esp,.10+ag*.06+.06*rb*mv,q)*(sg<0?.35:1)+empu*.20+ag*lerp(.24,.05,q*quieto)+enc*.9+aire*.10+(c.golpe>0?.18:0))*vivo-ac*.34;
  const giroC=(-.13*co*lerp(.7,1,rb)*mv*(1-q*.6)-q*(largo?.20:.0)*vivo)*vivo,giroP=giroC*-.0+ (.16*co*mv*(1-q*.7)-q*(largo?.30:.05))*vivo;
  K[0]=giraEn(h[0],giroC*.8+cad,lean*.22,Math.sin(w)*.045*mv*(1-rb*.4)*vivo);K[0][12]+=quieto*(.004*Math.sin(t*.6));
  const y1=-giroC*.8+giroP-cad;K[1]=mm4(K[0],giraEn(h[1],y1*.45,lean*.42,-Math.sin(w)*.03*mv*vivo));K[2]=mm4(K[1],giraEn(h[2],y1*.55,lean*.36+idle*.006*quieto,-Math.sin(w)*.02*mv*vivo));
  const ladeo=q*(largo?.16:.03)*vivo;K[3]=mm4(K[2],giraEn(h[3],-giroP*.45,-lean*.40-pit*.3+q*.06*vivo-ac*.42,ladeo*.4));K[4]=mm4(K[3],giraEn(h[4],-giroP*.55+idle*.015*quieto,-lean*.5-pit*.4+q*(largo?.10:.02)*vivo-ac*.42,ladeo*.6));
  const eg=q*(largo?.10:.07);for(const[i,g]of[[5,1],[12,-1]])K[i]=mm4(K[2],giraEn(h[i],g*-eg,0,g*(idle*.008*quieto+.04*q+ac*.16)));
  // --- arma y manos ---
  const T2=K[2],AT=mm4(RT,T2),iAT=rigInv(AT),mano={},hr=h[13],hl=h[6],E=ar?AGARRE[ar].E:1;let AW=null;
  const suelta=g=>{const u=g>0?hl:hr,f=g>0?-co:co,a=f*lerp(.42,.86,rb)*mv-.24*rb*mv,b=a+lerp(.16+.18*mv+.10*Math.max(0,f)*mv,1.55,rb*mv)+aire*.6,l1=.268,l2=.243,x=u[0]+g*((.05-.015*rb)*(mu?.8:1)+anc)-g*.07*rb*mv*Math.max(0,f);return{p:H(x,u[1]-l1*Math.cos(a)-l2*Math.cos(b),u[2]+.01+l1*Math.sin(a)+l2*Math.sin(b)),d:v3.n(H(-g*.05-g*.2*rb*mv,-Math.cos(b+.08),Math.sin(b+.08))),n:v3.n(H(-g,-.1*rb,-.3*(1-rb))),e:H(g*(.35+anc*2),0,-1)}};
  if(ar==='machete'){mano.L=suelta(1);const z=c.golpe>0?1-c.golpe/.4:-1;let P,D,N;if(z>=0){const o=sst(.12,.62,z);P=H(lerp(-.30,.14,o),lerp(.92,.34,o),lerp(.12,.44,Math.sin(o*PI*.6)));D=v3.n(H(lerp(-.1,.5,o),lerp(.75,-.55,o),lerp(.5,.75,o)));N=v3.n(H(lerp(1,.3,o),lerp(0,-.9,o),.2))}else{const m=suelta(-1);P=v3.a(m.p,H(-.02,.12,.16));D=v3.n(H(0,-.35,1));N=H(1,0,-.1)}
    mano.R={p:P,d:D,n:N,e:H(-.6,-.5,-.6)};const th=v3.n(v3.x(D,N)),c2=v3.a(v3.a(P,D,.085),N,.03);AW=mm4(T2,arma3(c2,v3.n(v3.a(th,D,.75)),v3.m(D,-1),E))}
  else if(ar){const g=AGARRE[ar],der=g.der,izq=mu&&largo?[g.izq[0],g.izq[1],g.izq[2]-.09]:g.izq,re=c.retro||0;let W;
    // apuntando: el arma va derecha hacia donde mira el cuerpo, apoyada en el hombro que ya se movió
    if(largo){const Pk=mP(AT,H(hr[0]+.055,hr[1]+(mu?.03:.055),hr[2]+(mu?.066:.088)+lej*.4)),f=[0,Math.sin(pit),Math.cos(pit)],O=v3.a(Pk,f,g.cul*E-re*.022);const a=mm4(iAT,marco(O,-pit-re*.012,0,E)),sw=s*.02*mv,b=marco(H(-.105+sw,.33+lej*.3+Math.abs(co)*.012*mv,.215+lej*1.45),.52-.18*rb*mv,.95+.12*rb*mv,E);c.uno=lerp(c.uno||0,rb*mv*(1-ag)*(1-ac)*(c.rec>0?0:1)*(aire>.4?0:1),.14);const m=suelta(-1),gd=v3.n(H(-.10-.10*co,-.62+.10*co,1)),nl0=v3.n(H(1,.05,.1)),u2=H(0,1,0),o0=v3.a(v3.a(m.p,gd,.075),m.n,.03),b1=arma3(v3.a(v3.a(o0,u2,-der[1]*E),gd,-der[2]*E),gd,u2,E);W=mezcla(mezcla(b,b1,c.uno),a,q)}
    else{const pecho=mP(AT,H(-.02,mu?.665:.70,.02)),f=[0,Math.sin(pit),Math.cos(pit)],O=v3.a(pecho,f,.50-re*.03);const a=mm4(iAT,marco(O,-pit-re*.10,0,E));const m=suelta(-1),gd=v3.n(v3.a(m.d,H(0,0,1),.15)),b=(()=>{const y=v3.n(v3.a(v3.x(m.n,gd),gd,0)),up=y[1]<0&&Math.abs(gd[1])<.7?v3.m(y,-1):y;const o=v3.a(v3.a(m.p,gd,.075),m.n,.03);return arma3(v3.a(v3.a(o,up,-der[1]*E),gd,-der[2]*E),gd,up,E)})();W=mezcla(b,a,q)}
    if(c.rec>0){const k=sst(0,.25,c.recT-c.rec)*sst(0,.25,c.rec);W=mm4(W,M4.trs(F16(),0,0,0,0,-.35*k,.45*k))}
    const f=[W[8]/E,W[9]/E,W[10]/E],up=[W[4]/E,W[5]/E,W[6]/E],iz=[W[0]/E,W[1]/E,W[2]/E],gr=mP(W,der),dr=v3.n(v3.a(v3.a(f,up,-.25),iz,.25)),nr=v3.n(v3.a(iz,f,-.2)),abajo=mD(iAT,[0,-1,0]);mano.R={p:v3.a(v3.a(gr,dr,-.075),nr,-.03),d:dr,n:nr,e:ac>.3?v3.a(abajo,H(-.9,0,0)):v3.a(H(-.5-ag*.1,-1,-.25),H(-.35*q,0,0),largo?1:.4)};
    const fl=mP(W,izq);let dl,nl,m;if(largo){dl=v3.n(v3.a(v3.a(f,iz,-.5),up,.25));nl=v3.n(v3.a(up,iz,-.45));m={p:v3.a(v3.a(fl,dl,-.078),nl,-.030),d:dl,n:nl,e:ac>.3?v3.a(abajo,H(.55,0,0)):H(.30,-1,-.05)}}else{dl=v3.n(v3.a(f,iz,-.6));nl=v3.n(v3.a(v3.m(iz,-1),f,-.5));m={p:v3.a(v3.a(fl,dl,-.075),nl,-.045),d:dl,n:nl,e:ac>.3?v3.a(abajo,H(.8,0,0)):H(.55,-1,-.2)}}
    if(c.rec>0){const u=1-c.rec/c.recT,k=sst(.08,.3,u)*sst(.98,.78,u),bo=H(.10,.22,.26+lej),b2=mP(W,[0,-.24,.13]),pr=mezV(bo,b2,.5+.5*Math.cos(u*PI*4));m=Object.assign({},m,{p:mezV(m.p,pr,k)})}
    if(largo){const o=(c.uno||0)*(1-q);if(o<.02)mano.L=m;else{const l=suelta(1);mano.L={p:mezV(m.p,l.p,o),d:v3.n(mezV(m.d,l.d,o)),n:v3.n(mezV(m.n,l.n,o)),e:mezV(m.e,l.e,o)}}}else{const o=sst(.15,.85,q),l=suelta(1);mano.L=o<.01?l:{p:mezV(l.p,m.p,o),d:v3.n(mezV(l.d,m.d,o)),n:v3.n(mezV(l.n,m.n,o)),e:mezV(l.e,m.e,o)}}
    AW=mm4(T2,W)}
  else{mano.L=suelta(1);mano.R=suelta(-1)}
  for(const[L,i]of[['L',6],['R',13]]){const B=J.br[L],m=mano[L],Sh=mP(K[i-1],h[i]),P=mP(T2,m.p),D0=v3.s(P,Sh),l1=hyp(...B.u0),l2=hyp(...B.f0),dl=hyp(...D0),d=clamp(dl,Math.abs(l1-l2)+.02,(l1+l2)*.995),D=v3.n(D0),e=mD(T2,m.e||[0,0,-1]),pr=v3.n(v3.a(e,D,-v3.d(e,D))),a=(l1*l1-l2*l2+d*d)/(2*d),hh=Math.sqrt(Math.max(0,l1*l1-a*a)),uT=v3.a(v3.m(D,a),pr,hh),fT=v3.s(v3.m(D,d),uT),nT=v3.x(uT,fT);
    const R1=giro3(uT,nT,B.u0,B.n0),R2=giro3(fT,nT,B.f0,B.n0),RH=giro3(mD(T2,m.d),mD(T2,m.n),B.med,B.palma),El=v3.a(Sh,uT),Wr=v3.a(El,fT);
    const rel=mm4(tras(R2),RH),fx=v3.n(B.f0),p0=v3.n(B.n0),p1=mD(rel,p0),tw=Math.atan2(v3.d(v3.x(p0,p1),fx),v3.d(p0,p1));K[i]=pone(R1,Sh,h[i]);K[i+1]=pone(mm4(R2,ejeG(fx,clamp(tw,-1.6,1.6)*.5)),El,h[i+1]);K[i+2]=pone(RH,Wr,h[i+2])}
  // --- piernas: la rodilla se dobla sola para que el pie llegue a su sitio ---
  const iRT=rigInv(RT),tob=h[11][1]-suelo;
  for(const p of pies){const i=p.g>0?9:16,g=p.g;
    if(ac>.5||fall>.02){const e=ac>.5?mv:0,r=e*Math.max(0,g*co)*.9,k2=fall>.02&&ac<.5;K[i]=mm4(K[0],giraEn(h[i],0,k2?-.10*(g+1):-e*.12-.05,g*(.10+r*.55)));K[i+1]=mm4(K[i],giraEn(h[i+1],0,.06+r*1.2,0));K[i+2]=mm4(K[i+1],giraEn(h[i+2],g*.35,k2?.25:.95,0));continue}
    const Hp=mP(K[0],h[i]),su=Math.sin(Math.max(0,p.pf))*.125,ad=(1-Math.cos(p.pf))*.10,Tm=mP(iRT,[p.T[0]+Math.sin(p.yf)*ad,tob+p.T[1]+su,p.T[2]-.01+ad*.6]);
    const u0=v3.s(h[i+1],h[i]),f0=v3.s(h[i+2],h[i+1]),l1=hyp(...u0),l2=hyp(...f0),D0=v3.s(Tm,Hp),d=clamp(hyp(...D0),.12,(l1+l2)*.9985),D=v3.n(D0),kd=mD(iRT,v3.n([g*.10+Math.sin(p.yf)*.6,ag*quieto*(g<0?-.9:.2),1])),pr=v3.n(v3.a(kd,D,-v3.d(kd,D))),a=(l1*l1-l2*l2+d*d)/(2*d),hh=Math.sqrt(Math.max(0,l1*l1-a*a)),uT=v3.a(v3.m(D,a),pr,hh),fT=v3.s(v3.m(D,d),uT),ej=v3.n(v3.x(pr,D));
    const Kn=v3.a(Hp,uT),An=v3.a(Kn,fT);K[i]=pone(giro3(uT,ej,u0,[1,0,0]),Hp,h[i]);K[i+1]=pone(giro3(fT,ej,f0,[1,0,0]),Kn,h[i+1]);const RF=mm4(iRT,M4.trs(F16(),0,0,0,p.yf-g*.10,p.pf,0));RF[12]=RF[13]=RF[14]=0;K[i+2]=pone(RF,An,h[i+2])}
  const o=c.kb||(c.kb=new Float32Array(19*16)),AR=mm4(A,RT);for(let i=0;i<19;i++)M4.mul(TK,AR,K[i]),o.set(TK,i*16);c.wm=AW?mm4(AR,AW):null}
const TK=F16();
const marco=(p,rx,ry,e)=>M4.trs(F16(),p[0],p[1],p[2],ry,rx,0,e);
const arma3=(p,z,y,e)=>{z=v3.n(z);const x=v3.n(v3.x(y,z));y=v3.x(z,x);return new Float32Array([x[0]*e,x[1]*e,x[2]*e,0,y[0]*e,y[1]*e,y[2]*e,0,z[0]*e,z[1]*e,z[2]*e,0,p[0],p[1],p[2],1])};
const mezcla=(a,b,k)=>{const e=hyp(a[0],a[1],a[2]),L=i=>[lerp(a[i],b[i],k),lerp(a[i+1],b[i+1],k),lerp(a[i+2],b[i+2],k)];return arma3(L(12),L(8),L(4),e)};
const armaM={};function mallaArma(k){if(!armaM[k]){const B=new MB();arma(B,k);armaM[k]=mesh(B)}return armaM[k]}
