/* ===== 4h. EL CABALLO =====
   Pedido y diseño del dueño (29 dic 2026). Está parado en el campamento, cerca del jeep; se monta y se guía igual que el jeep, pero con pezuñas en vez de pedales.
   Malla con 33 huesos y pintura de las cuatro vistas: fuente/animales/caballo_malla.py. Se dibuja en metros de verdad y se agranda CAB veces.
   E.caballo es el caballo del lugar; mientras se monta, `manejo` es ese mismo caballo. */
const CAB=1.22,CB={m:null,t:null,P:null,S:null,pide:0,NH:33,J:[[0,1.20,-.45],[0,1.20,.30],[0,1.20,0],[0,1.42,.50],[0,1.65,.80],[0,1.885,1.02],[.060,1.985,1.05],[-.060,1.985,1.05],
  [.165,1.36,.40],[.160,.90,.455],[.150,.555,.474],[.150,.200,.470],[.150,1.22,-.50],[.157,.93,-.46],[.150,.555,-.730],[.150,.200,-.702],
  [-.165,1.36,.40],[-.160,.90,.455],[-.150,.555,.474],[-.150,.200,.470],[-.150,1.22,-.50],[-.157,.93,-.46],[-.150,.555,-.730],[-.150,.200,-.702],[0,1.425,-0.735],[0,1.414,-0.814],[0,1.318,-0.893],[0,1.144,-0.946],[0,0.925,-0.969],[0,0.700,-0.970],[0,0.493,-0.958],[.306,1.03,.045],[-.306,1.03,.045]],FIN:[0,0.300,-0.945]};
let rutaCab=0;
function pideCaballo(){if(CB.pide)return;CB.pide=1;const mal=()=>setTimeout(()=>{CB.pide=0},6000),e=document.createElement('script');e.src='p/caballo.js'+PV;e.onerror=()=>{e.remove();mal()};e.onload=()=>{const j=window.CABALLO,b8=t=>Uint8Array.from(atob(t),c=>c.charCodeAt(0)),mk=o=>{const va=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,b8(o.v),gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,b8(o.i),gl.STATIC_DRAW);for(let i=0;i<7;i++)gl.enableVertexAttribArray(i);const L=32;gl.vertexAttribPointer(0,3,gl.SHORT,false,L,0);gl.vertexAttribIPointer(1,2,gl.UNSIGNED_BYTE,L,6);gl.vertexAttribPointer(2,3,gl.BYTE,true,L,8);gl.vertexAttribPointer(3,3,gl.SHORT,false,L,12);gl.vertexAttribPointer(4,4,gl.UNSIGNED_BYTE,true,L,20);gl.vertexAttribIPointer(5,4,gl.UNSIGNED_BYTE,L,24);gl.vertexAttribPointer(6,4,gl.UNSIGNED_BYTE,true,L,28);gl.bindVertexArray(null);return{va,n:o.n}};
    const i=new Image();i.onerror=mal;i.onload=async()=>{const t=canvasTex(await achica(i),1);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);const f=v=>`vec4(${v.map(q=>q.toFixed(6)).join(',')})`,V=j.vistas,VS=so=>`layout(location=0)in vec3 aP;layout(location=1)in uvec2 aK;layout(location=2)in vec3 aN;layout(location=3)in vec3 aT;layout(location=4)in vec4 aU;layout(location=5)in uvec4 aH;layout(location=6)in vec4 aW;uniform mat4 uVP,uSM,uH[${CB.NH}];uniform vec3 uR[6];uniform vec4 uVi;
#ifdef SEG
${LUZV}out vec4 vA,vB,vU,vD,vE;vec3 vW,vN,vR;vec4 vS;uint vK;float vO;
#else
out vec3 vW,vN,vR;out vec4 vA,vB,vU,vS;flat out uint vK;out float vO;
#endif

void main(){vec4 p;vR=aP/${j.esc}.;vK=aK.x;vO=float(aK.y)/255.;vU=aU;
 if(aK.x==5u){/* riendas: tubo fino que sigue una curva del freno a la mano */int s=vR.z>0.?0:3;vec3 a=uR[s],b=uR[s+1],c=uR[s+2];float t=vR.x,g=vR.y*6.28318;vec3 q=mix(mix(a,b,t),mix(b,c,t),t),d=normalize(mix(b-a,c-b,t)+1e-5),l=normalize(cross(d,vec3(0.,1.,.02))),u=cross(l,d);vN=l*cos(g)+u*sin(g);p=vec4(q+(l*cos(g)*.55+u*sin(g))*.0165,1.);}
 else{mat4 m=uH[aH.x]*aW.x+uH[aH.y]*aW.y+uH[aH.z]*aW.z+uH[aH.w]*aW.w;p=m*vec4(vR,1.);p/=p.w;vN=normalize(mat3(m)*aN);if(aK.x==2u)vR=mat3(m)*aT;
  if(aK.x==6u){float v=vU.y;p.xyz+=uVi.xyz*v*v*(.80+.35*sin(uVi.w*11.+vR.z*17.))+vN*v*(.010+.10*length(uVi.xyz))*(.5+.5*sin(uVi.w*8.3-vR.z*23.+vR.y*9.));}}
 vW=p.xyz;vec3 t=aT/${j.esc}.;const vec4 L=${f(V.lado)},A=${f(V.arriba)},F=${f(V.frente)},T=${f(V.atras)};vA=vec4(L.x+L.y*t.z,L.z+L.w*t.y,A.x+A.y*t.z,A.z+A.w*-abs(t.x));vB=vec4(F.x+F.y*t.x,F.z+F.w*t.y,T.x+T.y*t.x,T.z+T.w*t.y);
#ifdef SEG
 ${ANIv}
#else
 vS=uSM*vec4(p.xyz+vN*.05,1.);
#endif
 gl_Position=${so?'aK.x==6u?vec4(2.,2.,2.,1.):':''}uVP*p;}`;
      CB.P=prog(VS(0),SEG?CABs:`in vec3 vW,vN,vR;in vec4 vA,vB,vU;in vec4 vS;flat in uint vK;in float vO;uniform sampler2D uX;`+LIT+`
void main(){vec3 n=normalize(vN),v=normalize(uEye-vW);if(!gl_FrontFacing&&vK!=0u)n=-n;float g=.05,al=1.,bri=1.;vec3 c,pelo=vec3(0.);vec4 w=vU/(vU.x+vU.y+vU.z+vU.w);
 if(vK==2u){/* cola: mechones de verdad; aquí van los pelos y el brillo a lo largo */float q=vU.x*6.+vU.z*61.,k=floor(q),h=mix(fract(sin(k*12.9898)*43758.5),fract(sin((k+1.)*12.9898)*43758.5),smoothstep(.15,.85,fract(q)));h=mix(h,.5,smoothstep(.45,1.4,fwidth(q)));c=mix(vec3(.0035,.0030,.0030),vec3(.022,.0182,.0162),h*.55+vU.z*vU.z*.45)*mix(.80,1.25,vU.y);n=normalize(n+vec3(0.,.25,0.)+(h-.5)*.5*vec3(n.z,0.,-n.x));bri=.4;/* el pelo brilla a lo largo: una franja de luz que corre por cada mechón */vec3 T=normalize(vR);float a1=dot(T,normalize(uSun+v)),a2=dot(T,normalize(vec3(0.,1.,0.)+v));pelo=(uSunC*.050*pow(max(1.-a1*a1,0.),14.)+uSky*.085*pow(max(1.-a2*a2,0.),5.))*(.10+1.7*h*h)*(.30+1.2*vU.z);}
 else if(vK==6u){float q=vR.z*150.+vU.y*3.,k=floor(q),h=mix(fract(sin(k*12.9898)*43758.5),fract(sin((k+1.)*12.9898)*43758.5),smoothstep(.2,.8,fract(q)));al=clamp((.52+.50*h-vU.y)/max(fwidth(vU.y-.50*h),.0001)+.5,0.,1.);if(al<.02)discard;c=texture(uX,vA.xy,-.5).rgb*(.72+.45*h);n=normalize(n+vec3(0.,.3,0.));}
 else if(vK==1u){c=vec3(.030,.020,.016);g=.6;}else if(vK==3u||vK==5u){c=vec3(.066,.036,.023);g=.12;}else if(vK==4u){c=vec3(.150,.135,.110);g=.4;}
 else{c=texture(uX,vA.xy,-.7).rgb*w.x+texture(uX,vA.zw,-.7).rgb*w.y+texture(uX,vB.xy,-.7).rgb*w.z+texture(uX,vB.zw,-.7).rgb*w.w;}
 float ao=vO*mix(.72,1.,n.y*.5+.5);vec3 r=lit(c*(vK==0u?1.02:vK==2u?.95:vK==6u?1.15:1.),n,vW,vS,g,ao);
 r+=pelo*vO;/* brillo del pelo negro, del cuero y del ojo */float so=max(dot(n,normalize(uSun+v)),0.),fr=pow(1.-max(dot(n,v),0.),4.);float pe=vK==0u||vK==2u||vK==6u?1.:0.;r+=(uSky*.055*fr*(vK==0u?1.:0.)+uSunC*(pow(so,18.)*.018*pe*bri+(vK==1u?pow(so,160.)*1.3:0.)))*ao;if(vK==1u)r+=uSky*.10*smoothstep(.2,.9,reflect(-v,n).y);
 O=vec4(fin(r,vW),uAl*al);}`);if(SOM)CB.S=prog(VS(1),'void main(){}');CB.m={a:mk(j.alta),b:mk(j.baja)};CB.t=t;window.CABALLO=null;G.clave=''};i.src='p/caballo.webp'+PV};document.head.append(e)}

/* --- dónde está --- */
const CJ=[.95,0,-.95];
function ponCaballo(E,x,z,ry){const H=E.caballo={caballo:1,x,z,ry,v:0,st:0,gi:0,y:0,pi:0,ro:0,la:0,E,co:[],jr:CJ,luz:{y:-50},f:0,sp:0,pb:new Float32Array(16*CB.NH),rie:new Float32Array(18),u:[1,1,1,1],ac:0,can:0,mi:[0,0,0],al:0,pas:0,lado:0,cr:[0,0,0],crv:[0,0,0],ev:null,evN:0,tp:null};for(const k of CJ)H.co.push(redondo(E,x+Math.sin(ry)*k,z+Math.cos(ry)*k,.62,{jeep:1}));return H}
/* en el campamento espera al lado del jeep, en el primer sitio libre */
function caballoCampo(E){if(manejo&&manejo===E.caballo){for(const c of manejo.co)E.col.push(c);return}const J=E.jeep;if(!J)return;const s=Math.sin(J.ry),c=Math.cos(J.ry);let me=null;
  for(const[a,b,g]of[[3.3,.2,0],[-3.3,.2,0],[3.6,-1.6,.3],[-3.6,-1.6,-.3],[3.3,2.4,0],[-3.3,2.4,0],[0,-5.2,0],[4.6,0,.2],[-4.6,0,-.2],[0,5.2,0],[6,-2,0],[-6,-2,0]]){const x=J.x+c*a+s*b,z=J.z-s*a+c*b,ry=J.ry+g;if(Math.max(Math.abs(x),Math.abs(z))>MUR-2.4||Math.abs(x)<1.9&&Math.abs(z)>12)continue;if([1.5,.75,0,-.75,-1.5].some(k=>{const e={x:x+Math.sin(ry)*k,z:z+Math.cos(ry)*k,y:0,base:0},u=e.x,v=e.z;choca(E,e,.85);return hyp(e.x-u,e.z-v)>.02}))continue;me=[x,z,ry];break}
  if(!me)me=[J.x+c*3.3,J.z-s*3.3,J.ry];ponCaballo(E,...me);E._re=null;mapaChoque(E)}
const cercaCaballo=()=>{const H=E0.caballo;if(!H||!CB.m||hordaOn||poner||vista||P1.muerto!=null||!$('panel').hidden||H.oculto)return false;const s=Math.sin(H.ry),c=Math.cos(H.ry),x=P1.x-H.x,z=P1.z-H.z,a=x*c-z*s,b=x*s+z*c;return hyp(Math.max(0,Math.abs(a)-.4),Math.max(0,Math.abs(b)-1.2))<1.45};
function asientaCab(H,dt,la=0){const E=H.E,s=Math.sin(H.ry),c=Math.cos(H.ry),f=b=>pisoMapa(E,H.x+s*b,H.z+c*b,H.y,.5),a=f(.62),b=f(-.78),pi=clamp(Math.atan2(a-b,1.4),-.5,.5);H.y=lerp(H.y,(a+b)/2,dt?1-Math.exp(-dt*16):1);H.pi=lerp(H.pi,pi,dt?1-Math.exp(-dt*9):1);H.ro=0;H.la=lerp(H.la||0,clamp(la*.016,-.13,.13),dt?1-Math.exp(-dt*6):1)}

/* --- montado: la palanca lo lleva caminando hacia donde uno la empuja (pedido del dueño, 29 dic 2026); la pezuña lo pone a galopar y la herradura lo frena --- */
const CV={via:12.5,monte:9.8,paso:2.35,atras:1.3};
function pasoCaballo(dt){const H=manejo,E=H.E,p=P1,lib=!$('vent').hidden||!$('panel').hidden,d=lib?null:dirMov(),cor=!lib&&(ped.g||tec.shift),fre=!lib&&ped.r;
  const M=E.mundo,fu=M&&Math.max(Math.abs(H.x),Math.abs(H.z))>M.pl,via=fu?M.via(H.x,H.z)[0]<5:enVia(E.S,H.x,H.z,.6),e=d?angD(H.ry,Math.atan2(d[0],d[1])):0,ae=Math.abs(e),v0=H.v;
  /* a qué velocidad quiere ir: quieto, al paso o al galope. Si hay que dar la vuelta, primero gira */
  let mx=0;if(cor)mx=(via?CV.via:CV.monte)*(1-.62*sst(.7,2.2,ae));else if(d)mx=CV.paso*(d[2]<.6?.62:1)*(1-.60*sst(.9,2.4,ae));
  let q=0;if(fre){if(H.v>.15)q=-9.5;else{mx=-CV.atras;q=clamp((mx-H.v)*2,-2,2)}}else if(H.v<mx)q=clamp((mx-H.v)*(cor?1.1:2.4),0,cor?lerp(3.0,4.6,sst(.5,4,H.v)):2.4);else q=-Math.min((H.v-mx)*2.2+.5,mx>0?3.6:3.2);
  H.qa=lerp(H.qa||0,q,1-Math.exp(-dt*(fre?16:9)));H.v+=H.qa*dt;if(!fre&&H.qa<0&&H.v<mx)H.v=mx;if(fre&&v0>.15&&H.v<0)H.v=0;if(!cor&&!d&&!fre&&Math.abs(H.v)<.12)H.v=0;if(H.v>.4||cor)H.v-=Math.sin(H.pi)*2.6*dt;
  const av=Math.abs(H.v),wm=lerp(2.1,1.05,sst(1.5,CV.via,av)),w=d&&!(fre&&av<.3)?clamp(-e*3.2,-wm,wm):0;H.st=lerp(H.st,w,1-Math.exp(-dt*7));if(!d&&Math.abs(H.st)<.004)H.st=0;H.ry-=H.st*dt;H.gi=Math.abs(H.st)*(1-sst(.3,1,av));
  const x0=H.x,z0=H.z,s=Math.sin(H.ry),c=Math.cos(H.ry);H.x+=s*H.v*dt;H.z+=c*H.v*dt;
  let px=0,pz=0,pr=0;for(const k of[.95,0,-.85]){const e={x:H.x+s*k,z:H.z+c*k,y:.5,base:H.y},a=e.x,b=e.z;for(let i=0;i<2;i++)choca(E,e,.62);const dx=e.x-a,dz=e.z-b;if(dx||dz){px+=dx;pz+=dz;pr+=k*(dx*c-dz*s)}}
  if(px||pz){H.x+=px*.62;H.z+=pz*.62;H.ry+=clamp(pr*.55,-.09,.09);const l=hyp(px,pz)||1,fr=-(px*s+pz*c)/l*Math.sign(H.v||1);if(fr>.25){if(av*fr>5&&!(tiempo-(H.go||-9)<.6)){H.go=tiempo;suena('cuerpo',{v:.7,t:.7});sacude=.10;resopla(H,.8)}H.v*=1-Math.min(1,fr*(dt*12+.08*(av*fr>2.5)))}}
  if(M){const f=M.piso(H.x+s*1.9*Math.sign(H.v||1),H.z+c*1.9*Math.sign(H.v||1))-H.y;if(f>1.9&&fu){H.x=x0;H.z=z0;H.v*=Math.exp(-dt*9)}}else if(estorba(E,H.x+s*1.5,H.z+c*1.5,.1)||estorba(E,H.x-s*1.4,H.z-c*1.4,.1))H.v*=Math.exp(-dt*5);
  {const[a,b,d,f]=E.ex||[-E.lim,E.lim,-E.lim,E.lim];H.x=clamp(H.x,a,b);H.z=clamp(H.z,d,f)}if(E.agua&&enAgua(E,H.x+s*1.8*Math.sign(H.v||1),H.z+c*1.8*Math.sign(H.v||1))){H.x=x0;H.z=z0;H.v=0}
  asientaCab(H,dt,H.v*H.st);
  for(const z of zs){if(z.muerto!=null)continue;const dx=z.x-H.x,dz=z.z-H.z,b=dx*s+dz*c,a=dx*c-dz*s,k=b-clamp(b,-1,1.1),l=hyp(a,k),m=.62+z.r;if(l<m){const ux=(a*c+k*s)/(l||1),uz=(-a*s+k*c)/(l||1);z.x+=ux*(m-l);z.z+=uz*(m-l);if(av>4&&!(tiempo-(z.atr||-9)<.5)){z.atr=tiempo;z.al=1;herir(z,av*(z.t==='bru'?6:9)*rr(.9,1.1),s,c,{emp:.4});suena('cuerpo',{v:.9,t:.85});H.v*=z.t==='bru'?.3:z.t==='gor'?.5:.8;sacude=Math.min(.18,sacude+.07)}}}
  for(const n of npc){if(n.muerto!=null)continue;const dx=n.x-H.x,dz=n.z-H.z;if(dx*dx+dz*dz>9)continue;const b=dx*s+dz*c,a=dx*c-dz*s,k=b-clamp(b,-1,1.1),l=hyp(a,k),m=1.05;if(l>=m)continue;const ux=(a*c+k*s)/(l||1),uz=(-a*s+k*c)/(l||1);if(n.tipo==='fijo'){H.x-=ux*(m-l);H.z-=uz*(m-l);H.v*=Math.exp(-dt*12)}else{n.x+=ux*(m-l);n.z+=uz*(m-l);H.v*=Math.exp(-dt*1.5)}}
  p.x=H.x;p.z=H.z;p.ry=H.ry;p.base=p.bv=H.y;p.y=0;p.ux=s*H.v;p.uz=c*H.v;p.vel=0;p.nada=false;p.dentro=false;p.cab=lerp(p.cab||0,-H.st*.32,1-Math.exp(-dt*6));if(E.salida&&!(sac&&sac.ciu)){E.salida.x=H.x;E.salida.z=H.z}
  {const k=Math.round(av*3.6);if(k!==H.km){H.km=k;$('kmh').textContent=k;$('aguja').setAttribute('stroke-dasharray',`${(k/50).toFixed(3)} 9`)}}
  if(!trans&&!lib){if(modo==='campo'){if(Math.max(Math.abs(H.x),Math.abs(H.z))>55.5){if(hordaOn)return;rutaCab=1;salir(0,1);H.v*=.3}}else if(M&&M.id==='barrio'&&H.x<M.x0+9&&Math.abs(H.z)<40)finSalida(true)}}

/* --- sonido: cada casco suena cuando toca el piso, distinto en calle y en tierra --- */
function casco(H,l,v){const d=hyp(H.x-P1.x,H.z-P1.z);if(d>30)return;const s=suelo({x:H.x,z:H.z,base:H.y,y:0}),k=clamp(.30+v*.055,.3,.85)*(l<2?1:.86),o={x:H.x,z:H.z,al:34};if(s==='paso'){suena('madera',{...o,v:k*.62,t:1.42+R()*.16+(l%2)*.06});suena('paso',{...o,v:k*.75,t:.70+R()*.06})}else{suena('cuerpo',{...o,v:k*.42,t:.62+R()*.08});suena(s==='tabla'?'tabla':'hierba',{...o,v:k*.8,t:.66+R()*.08})}if(v>4.5&&s!=='paso'&&R()<.5){const a=Math.sin(H.ry),c=Math.cos(H.ry);fxDust(H.x+a*(l<2?.7:-.9)+rr(-.2,.2),H.z+c*(l<2?.7:-.9)+rr(-.2,.2),1,.3)}}
let resB=null;function resopla(H,v=.5){if(!AC||!S.snd||tiempo-(H.res??-9)<2.5||hyp(H.x-P1.x,H.z-P1.z)>16)return;H.res=tiempo;H.resT=tiempo;try{if(!resB){const r=AC.sampleRate,n=r*.95|0,b=resB=AC.createBuffer(1,n,r),d=b.getChannelData(0);let a=0,q=0;for(let i=0;i<n;i++){const t=i/r,e=Math.min(1,t/.05)*Math.pow(1-t/.95,1.7),lab=.5+.5*Math.sin(TAU*(27-9*t)*t);a+=.22*((Math.random()*2-1)-a);q+=.035*(a-q);d[i]=(a-q)*e*(.25+.75*lab*lab)*1.7}}const n=AC.createBufferSource(),f=AC.createBiquadFilter(),g=AC.createGain();n.buffer=resB;n.playbackRate.value=.92+R()*.14;f.type='bandpass';f.frequency.value=950;f.Q.value=.45;g.gain.value=v*.55;n.connect(f).connect(g).connect(master);n.start()}catch(e){}}

/* --- huesos --- [turno de cada pata: del. izq, del. der, tras. izq, tras. der], largo del paso, parte en el piso, cuánto la levanta */
const CPASO=[[[.75,1.25,0,.5],1.72,.60,.075],[[.5,1,0,.5],2.35,.40,.15],[[.5,.66,0,.12],4.3,.21,.27]];
const CRr=new Float32Array(16),CRa=new Float32Array(16),CRb=new Float32Array(16);
/* lo que hace por su cuenta cuando está quieto */
const CEV={cabeceo:1.3,sacude:1.1,pata:2.1,cola:1.8,mira:3.4,paso:1.5,pasto:7.5};
function eventoCab(H,t,mon,quieto){if(H.ev&&t>H.ev.t+CEV[H.ev.k]){H.ev=null;H.evN=t+rr(.5,2.4)}if(!quieto){if(H.ev&&!'cola'.includes(H.ev.k))H.ev=null;return}if(!H.ev&&t>H.evN){const l=mon?['cabeceo','sacude','pata','cola','cola','mira','paso']:['cabeceo','sacude','pata','cola','cola','mira','paso','paso','pasto'];poneEv(H,l[R()*l.length|0],t)}}
function poneEv(H,k,t){H.ev={k,t,s:R()<.5?-1:1,g:0};if((k==='sacude'||k==='cabeceo')&&R()<.45)resopla(H,.45)}
/* cola: siete tramos que cuelgan de la cadera, con peso, aire y rabo que la carga arriba */
const CSU=[.42,.20,.085,.032,.012,.006,.004];
function colaFis(H,dt,rest,sw,t){const n=8,Lg=CB.LG||(CB.LG=[...Array(7)].map((_,j)=>{const a=CB.J[24+j],b=j<6?CB.J[25+j]:CB.FIN;return hyp(b[1]-a[1],b[2]-a[2])*CAB}));let q=H.tp;if(!q||hyp(q.p[0]-rest[0],q.p[2]-rest[2])>1.6||dt<=0&&!q){q=H.tp={p:Float64Array.from(rest),a:Float64Array.from(rest),r:Float64Array.from(rest)}}
  const m=Math.min(10,Math.ceil(dt*110)),h=m?dt/m:0,X=CRr[0]/CAB,Xy=CRr[1]/CAB,Xz=CRr[2]/CAB,s=Math.sin(H.ry),c=Math.cos(H.ry),p=q.p,a=q.a,r=q.r;for(let i=1;i<=m;i++){const k=i/m,o=[];for(let j=0;j<n*3;j++)o[j]=r[j]+(rest[j]-r[j])*k;for(let j=0;j<3;j++){p[j]=o[j];a[j]=o[j]}
    for(let j=1;j<n;j++){const b=j*3,f=sw*Math.sin(t*5.6-j*.42)*(j<3?1.1:.7);for(let e=0;e<3;e++){let v=(p[b+e]-a[b+e])/h;v-=v*Math.min(.9,h*(2.0+.13*Math.abs(v)));a[b+e]=p[b+e];p[b+e]+=v*h+((e===1?-9.8*1.9:0)+f*(e===0?X:e===2?Xz:Xy))*h*h}
      for(let e=0;e<3;e++)p[b+e]+=(p[b-3+e]+o[b+e]-o[b-3+e]-p[b+e])*CSU[j-1];
      /* el pelo no se dobla en seco: cada tramo sigue un poco al de antes */if(j>1){const ux=p[b-3]-p[b-6],uy=p[b-2]-p[b-5],uz=p[b-1]-p[b-4],ul=Lg[j-1]/(Math.hypot(ux,uy,uz)||1),ur=Lg[j-1]/Lg[j-2],k2=j<4?.26:.15,qx=o[b]-o[b-3]-(o[b-3]-o[b-6])*ur,qy=o[b+1]-o[b-2]-(o[b-2]-o[b-5])*ur,qz=o[b+2]-o[b-1]-(o[b-1]-o[b-4])*ur;p[b]+=(p[b-3]+ux*ul+qx-p[b])*k2;p[b+1]+=(p[b-2]+uy*ul+qy-p[b+1])*k2;p[b+2]+=(p[b-1]+uz*ul+qz-p[b+2])*k2}
      /* que no atraviese el anca ni las patas */const dx=p[b]-H.x,dz=p[b+2]-H.z,lo=dx*s+dz*c,to=(j<2?-.80:-.90)*CAB;if(lo>to){p[b]-=s*(lo-to);p[b+2]-=c*(lo-to)}if(p[b+1]<(H.y||0)+.05)p[b+1]=(H.y||0)+.05;
      const ex=p[b]-p[b-3],ey=p[b+1]-p[b-2],ez=p[b+2]-p[b-1],l=Lg[j-1]/(Math.hypot(ex,ey,ez)||1);p[b]=p[b-3]+ex*l;p[b+1]=p[b-2]+ey*l;p[b+2]=p[b-1]+ez*l}}
  r.set(rest);for(let j=0;j<3;j++)p[j]=rest[j];
  for(let j=0;j<7;j++){const J0=CB.J[24+j],J1=j<6?CB.J[25+j]:CB.FIN,l0=hyp(J1[1]-J0[1],J1[2]-J0[2]),dy=(J1[1]-J0[1])/l0,dz=(J1[2]-J0[2])/l0,b=j*3;let D=[p[b+3]-p[b],p[b+4]-p[b+1],p[b+5]-p[b+2]];D=v3.n(D);let x=[X,Xy,Xz];x=v3.n(v3.a(x,D,-v3.d(x,D)));const N=v3.x(x,D),K=24+j,o=H.pb;for(let e=0;e<3;e++){const c0=x[e]*CAB,c1=(D[e]*dy-N[e]*dz)*CAB,c2=(D[e]*dz+N[e]*dy)*CAB;o[K*16+e]=c0;o[K*16+4+e]=c1;o[K*16+8+e]=c2;o[K*16+12+e]=p[b+e]-c1*J0[1]-c2*J0[2]}o[K*16+3]=o[K*16+7]=o[K*16+11]=0;o[K*16+15]=1}}
function poseCaballo(H,t){if(!CB.m){pideCaballo();return false}const J=CB.J,b=H.pb,dt=clamp(t-(H._t??t),0,.1);H._t=t;const mon=manejo===H,kt=r=>1-Math.exp(-dt*r);
  /* si el jugador le pasa cerca, lo sigue con la cabeza y se acomoda */
  const dx=P1.x-H.x,dz=P1.z-H.z,dj=hyp(dx,dz),cj=!mon&&dj<9&&P1.muerto==null,rel=cj?angD(H.ry,Math.atan2(dx,dz)):0;
  if(!mon&&dt>0){const roza=dj<2.1&&(P1.vel||0)>.8;if(roza&&!(t-(H.roz??-9)<2.2)){H.roz=t;H.lado=Math.sin(rel)>0?1:-1;poneEv(H,'paso',t);if(R()<.5)resopla(H,.4)}}
  const quie=Math.abs(H.v)<.05&&!(H.gi>.15);eventoCab(H,t,mon,quie);const ev=H.ev,ek=ev?ev.k:'',eu=ev?clamp((t-ev.t)/CEV[ek],0,1):0,en=ev?sst(0,.14,eu)*(1-sst(.80,1,eu)):0,E1=k=>ek===k?en:0;
  const pas=E1('paso');H.gs=Math.max(H.gi>.15?H.gi:0,pas*1.05);const q0=H.gs*.62;H.sp=lerp(H.sp,Math.max(Math.abs(H.v)/CAB,q0),kt(10));const v=H.sp<.03?0:H.sp,sn=H.v<-.05?-1:1;
  if(dt>0){H.ac=lerp(H.ac,clamp((H.v-(H.vA??H.v))/dt,-12,8),kt(9))}H.vA=H.v;const emp=clamp(H.ac/4.2,0,1)*sst(.2,2,Math.abs(H.v))*(1-sst(6,10,Math.abs(H.v))),fre=clamp(-H.ac/8.5,0,1)*sst(.6,4,Math.abs(H.v));H.fr=lerp(H.fr||0,fre,kt(fre>(H.fr||0)?14:5));H.em=lerp(H.em||0,emp,kt(6));const br=H.fr,ar=H.em;
  const q=sst(2.0,2.7,v)+sst(3.9,5.2,v),i0=Math.min(1,q|0),qf=q-i0,A=CPASO[i0],B=CPASO[i0+1],mz=i=>lerp(A[i],B[i],qf);let L=mz(1);if(q>1.5)L*=lerp(.78,1.20,sst(4,10,v));else if(q<.5)L*=lerp(.62,1,sst(.2,1.7,v));const du=mz(2),al=mz(3),mo=sst(.04,.40,v),tr=1-Math.abs(clamp(q,0,2)-1),ga=sst(1,2,q),ca=mo*(1-sst(0,1,q));
  H.f=((H.f+dt*v/L*sn)%1+1)%1;const f=H.f,W=k=>Math.sin(TAU*(f+k)),Wc=k=>Math.cos(TAU*(f+k)),rt=t-(H.resT??-9),res=rt>0?clamp(1-rt/.9,0,1):0;
  /* respiración: más fuerte después de correr */H.can=clamp(H.can+dt*(ga>.5?.09:-.045),0,1);H.rp=(H.rp||0)+dt*(1.7+3.6*H.can);const rs=Math.sin(H.rp),ra=(.005+.012*H.can)*(1-.6*mo);
  const qu=1-mo,cic=(t*.06+.2)%1,des=qu*(1-pas)*(sst(0,.06,cic)-sst(.40,.46,cic)),des2=qu*(1-pas)*(sst(.52,.58,cic)-sst(.92,.98,cic)),dl=[0,0,des,des2];
  const bo=tr*mo*Math.cos(TAU*2*(f+.06))*-.044+ga*W(-.55)*.066+ca*Math.cos(TAU*2*f)*.014+rs*ra,baja=.030*mo+.030*tr*mo+.022*ga+.012*(des+des2)+.070*br+.02*ar,pit=ga*(Wc(-.02)*.078-.012)+br*.115+ar*.055+ca*Math.cos(TAU*2*(f+.12))*.012,fl=ga*(Wc(.08)*.078-.055)+br*.10,la=-(H.la||0),YO=1.20-baja+bo;
  const sx=(ca*W(.05)*.020+(des-des2)*.022)*1-pas*H.lado*.055,sz=ga*W(-.30)*.055,s0=Math.sin(H.ry),c0=Math.cos(H.ry);
  M4.trs(CRr,H.x+(c0*sx+s0*sz)*CAB,H.y||0,H.z+(c0*sz-s0*sx)*CAB,H.ry+ga*W(.02)*.020,-(H.pi||0),la+ga*W(.18)*.026+tr*mo*W(.1)*.016,CAB);
  const pon=(k,x,y,z,ry,rx,rz)=>{M4.trs(CRa,x,y,z,ry,rx,rz);M4.trs(CRb,-J[k][0],-J[k][1],-J[k][2]);M4.mul(CRb,CRa,CRb);M4.mul(CRb,CRr,CRb);b.set(CRb,k*16)},gir=(a,y,z)=>[Math.cos(a)*y+Math.sin(a)*z,Math.cos(a)*z-Math.sin(a)*y];
  /* lomo: el pecho entra primero a la curva y la cadera lo sigue */
  H.sl=lerp(H.sl||0,H.st||0,kt(4));const S1=clamp(H.st||0,-2,2)*(sn>0?1:.4),S2=clamp(H.sl,-2,2)*(sn>0?1:.4),tor=-S1*.085+ca*W(-.10)*.030,aP=pit,aC=pit+fl,aS=pit+fl*.45,sitioP=(P,a,ry,rz=0)=>{const[y,z]=gir(a,P[1]-1.20,P[2]);const x=P[0]*Math.cos(rz)-y*Math.sin(rz),y2=y*Math.cos(rz)+P[0]*Math.sin(rz);return[x*Math.cos(ry)+Math.sin(ry)*z,YO+y2,z*Math.cos(ry)-Math.sin(ry)*x]},sitio=(k,a,ry,rz)=>sitioP(J[k],a,ry,rz);
  const rzC=ca*W(.05)*.055+(des-des2)*-.045,rzP=-ca*W(.05)*.026+(ek==='pata'?en*ev.s*-.03:0),ryC=S2*.075+ca*W(.2)*.036;
  {let p=sitio(1,aP,tor,rzP);pon(1,p[0],p[1],p[2],tor,-aP,rzP);p=sitio(0,aC,ryC,rzC);pon(0,p[0],p[1],p[2],ryC,-aC,rzC);p=sitio(2,aS,(tor+ryC)*.4,(rzC+rzP)*.4);pon(2,p[0],p[1],p[2],(tor+ryC)*.4,-aS,(rzC+rzP)*.4)}
  /* cuello: sigue al cuerpo con un poco de atraso, estira al galopar, asiente al caminar y voltea a mirar */
  const re=t*1.6,sac=E1('sacude')*Math.sin((t-(ev?.t||0))*19)*.30,cab=E1('cabeceo')*Math.sin((t-(ev?.t||0))*9.5),pas2=E1('pasto'),vol=E1('mira')*(ev?.s||1);
  const tm=qu*(cj&&!pas2?clamp(rel,-1.35,1.35)*(Math.abs(rel)>2.5?.35:1):vol*.75+Math.sin(re*.21)*.14);H.mi[0]=lerp(H.mi[0],tm,kt(3.2));H.mi[1]=lerp(H.mi[1],H.mi[0],kt(6));H.mi[2]=lerp(H.mi[2],H.mi[1],kt(7));H.al=lerp(H.al,cj?1:0,kt(3));const M1=H.mi;
  const n1=aP*.5-ga*(.20+.17*Wc(-.12))-tr*mo*(.04+.03*Math.cos(TAU*2*(f+.2)))+ca*(Math.cos(TAU*2*(f+.1))*.072-.05)-pas2*1.34+rs*ra*3+qu*Math.sin(t*.9)*.022+br*.22+ar*-.10+cab*.10+qu*H.al*.05,n2=n1-ga*(.08+.05*Wc(-.18))+ca*Math.cos(TAU*2*(f+.04))*.040-pas2*.40+cab*.10,n3=n2*.45+ga*(.10+.07*Wc(-.30))+ca*Math.cos(TAU*2*(f-.03))*.055-pas2*(.32-.05*Math.sin(t*7))+res*Math.sin(t*34)*.022+qu*Math.sin(t*1.37+1)*.020-(mon?.03:0)+cab*.20-br*.10-qu*H.al*.05,
    y1=tor-S1*.12+M1[0]*.30+ca*W(.3)*.020,y2=y1-S1*.10+M1[1]*.32+sac*.5,y3=y2-S1*.07+M1[2]*.34+sac,rz3=la*-.5+sac*1.1+M1[2]*.08;
  let N=sitio(3,aP,tor,rzP);pon(3,N[0],N[1],N[2],y1,-n1,la*-.3);const sig=(P,k,a,ry)=>{const[y,z]=gir(a,J[k+1][1]-J[k][1],J[k+1][2]-J[k][2]);return[P[0]+Math.sin(ry)*z,P[1]+y,P[2]+Math.cos(ry)*z]};N=sig(N,3,n1,y1);pon(4,N[0],N[1],N[2],y2,-n2,la*-.4+sac*.35);const N4=N;N=sig(N,4,n2,y2);const K=N;pon(5,K[0],K[1],K[2],y3,-n3,rz3);
  for(const s of[1,-1]){const k=s>0?6:7,mv=Math.pow(Math.max(0,Math.sin(t*1.3+s*1.7+Math.sin(t*.47)*3)),10)*.6,ec=ga*.75+mv+E1('sacude')*.4-H.al*qu*.12+res*.4,[y,z]=gir(n3,J[k][1]-J[5][1],J[k][2]-J[5][2]),x=J[k][0]*Math.cos(rz3)-y*Math.sin(rz3),yy=y*Math.cos(rz3)+J[k][0]*Math.sin(rz3);pon(k,K[0]+Math.cos(y3)*x+Math.sin(y3)*z,K[1]+yy,K[2]+Math.cos(y3)*z-Math.sin(y3)*x,y3+s*mv*.9-s*H.al*qu*.15,-n3-ec,rz3)}
  /* patas */
  const ptU=ek==='pata'?(eu*3.2)%1:0,ptL=ek==='pata'?(ev.s>0?0:1):-1;
  for(let l=0;l<4;l++){const de=l<2,k=(de?8:12)+(l%2)*8,s=l%2?-1:1,ph=lerp(A[0][l],B[0][l],qf),u=(f+ph)%1,ap=Math.min(L*du*.5,.56);let fz,fy=0,ta;
    if(u<du){const w=u/du;fz=ap*(1-2*w);ta=sst(.60,1,w)*(de?.60:.55)-(1-sst(0,.18,w))*.12}else{const w=(u-du)/(1-du),e=w*w*(3-2*w);fz=-ap+2*ap*(ga>0?lerp(e,Math.min(1.10,e*1.16)-.10*sst(.9,1,w),ga):e);fy=Math.sin(Math.pow(w,.85)*PI)*al*(de?1:.80);ta=lerp(de?.60:.55,-.12,sst(.35,.95,w))+Math.sin(w*PI)*(de?1.15:.80)*lerp(.60,1,Math.min(1,q))}
    if(H.u[l]>=du&&u<du&&v>.25&&dt>0)casco(H,l,v);H.u[l]=u;
    const gi=(H.gs>.15&&Math.abs(H.v)<.6)?.30:1;fz=fz*mo*gi+(de?.03:.08)*ga;fy*=mo;ta*=mo;const dd=dl[l];if(dd){ta+=dd*.42;fz+=dd*.08;fy+=dd*.004}
    /* frenando mete las de atrás debajo y planta las de alante */fz+=br*(de?.13:.27);if(!de)ta-=br*.05;
    /* escarba con una mano */if(l===ptL&&en>0){const w=ptU,g=en;fz+=g*(.24*Math.sin(w*TAU)+.10);fy+=g*Math.max(0,Math.sin(w*TAU+.9))*.17;ta+=g*(.35+.45*Math.max(0,Math.sin(w*TAU+1.4)));if(w<.1&&ev.g!==(eu*3.2|0)+1&&dt>0){ev.g=(eu*3.2|0)+1;if(eu>.1&&eu<.8)casco(H,l,2)}}
    const Q=sitio(k,de?aP:aC,de?tor:ryC,de?rzP:rzC),lev=u>=du?Math.sin((u-du)/(1-du)*PI)*mo:0,a0=clamp(fz*(de?.72:.76)-(de?0:ga*.05)+(de?lev*lerp(.08,.26,Math.min(1,q/2)):lev*.10*ga),-.62,.66),e1=gir(a0,J[k+1][1]-J[k][1],J[k+1][2]-J[k][2]),ez=Q[2]+e1[1],ey=Q[1]+e1[0];
    /* el casco gira sobre la punta: de ahí sale dónde queda el tobillo */
    const pz0=de?.615:-.555,oy=J[k+3][1],oz=J[k+3][2]-pz0,[ay,az]=gir(-ta,oy,oz),ty=Math.max(0,fy)+ay,tz=pz0+fz+az,l1=de?.3455:.4622,l2=de?.3550:.3561,r=doblaPata(ey,ez,ty,tz,l1,l2,de?1:-1),b1=Math.atan2(J[k+2][1]-J[k+1][1],J[k+2][2]-J[k+1][2]),b2=Math.atan2(J[k+3][1]-J[k+2][1],J[k+3][2]-J[k+2][2]),X=Q[0],cx=lerp(X,J[k][0]*(1-ga*.40)-sx*.9-S1*(de?-.05:.03)*(u>=du?1:.3)*mo,.85);
    pon(k,X,Q[1],Q[2],0,-a0,0);pon(k+1,lerp(X,cx,.35)-s*.005,ey,ez,0,-(r[0]-b1),0);pon(k+2,lerp(X,cx,.7)-s*.012,r[4],r[5],0,-(r[1]-b2),0);pon(k+3,cx-s*.012,r[2],r[3],0,ta,0)}
  /* a coordenadas del mundo */const mun=P=>[CRr[0]*P[0]+CRr[4]*P[1]+CRr[8]*P[2]+CRr[12],CRr[1]*P[0]+CRr[5]*P[1]+CRr[9]*P[2]+CRr[13],CRr[2]*P[0]+CRr[6]*P[1]+CRr[10]*P[2]+CRr[14]];
  {const al2=ga*.60+tr*mo*.22+ca*.06+br*.15+E1('cola')*.18+ar*.15,R0=J[24],rest=[],yl=E1('cola')*Math.sin((t-(ev?.t||0))*5.6)*.55+qu*Math.sin(t*1.1)*.14;for(let j=0;j<8;j++){const P=j<7?J[24+j]:CB.FIN,[y,z]=gir(-al2*Math.min(1,.5+j*.2),P[1]-R0[1],P[2]-R0[2]),Q=sitioP([Math.sin(yl)*Math.min(.3,j*.05),R0[1]+y,R0[2]+z],aC,ryC,rzC);rest.push(...mun(Q))}colaFis(H,dt,rest,E1('cola')*22+qu*(4+3*Math.sin(t*.7))+ca*2.2+ga*8+tr*mo*5,t)}
  /* crin: el aire la echa atrás y cada bote la levanta */
  {const n=mun(N4),o=H.nk;if(o&&dt>0){for(let e=0;e<3;e++){const vv=clamp((n[e]-o[e])/dt,-16,16),ob=e===1?clamp(-vv*.050,-.03,.10)+Math.min(.05,v*.0045):clamp(-vv*.0115,-.13,.13);H.crv[e]+=((ob-H.cr[e])*150-H.crv[e]*13)*dt;H.cr[e]=clamp(H.cr[e]+H.crv[e]*dt,-.16,.16)}}H.nk=n}
  /* estribos: montado suben con las botas; sueltos, se mecen */for(const s of[1,-1]){const k=s>0?31:32,p=sitio(k,aS,(tor+ryC)*.4,(rzC+rzP)*.4);pon(k,p[0]+(mon?s*.012:0),p[1]+(mon?.128:0),p[2]+(mon?.062:0),0,-aS-(mon?.10:ga*W(.1)*.35+ca*W(.2)*.10),mon?s*.10:s*tr*mo*.10)}
  if(qu>.9&&dt>0&&R()<dt*.05)resopla(H,.42);
  /* jinete: el cuerpo absorbe el golpe, se despega de la silla en el aire y se echa atrás al frenar */
  const mu=(k,p)=>{const m=b.subarray(k*16,k*16+16);return[m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]]},r3=(i,p)=>H.rie.set(p,i*3);
  if(mon){const e=1.2*(P1.esc||1),A=mm4(b.slice(32,48),M4.trs(F16(),0,1.525,-.035,0,aS*.55+(H.pi||0)*.45,-la*.35-(rzC+rzP)*.3,e/CAB)),po=tr*mo*Math.max(0,W(.07))*.070;P1.mont={A,sube:po+ga*(.034+.036*W(-.68)),cad:.05+ga*(.20+.10*Wc(.30))+tr*mo*.06-br*.16+ca*Math.cos(TAU*2*(f+.1))*.035,incl:.03+ga*(.28+.10*Wc(.12))+tr*mo*(.12+.07*W(.07))-br*.26+ar*.10+ca*Math.cos(TAU*2*(f+.2))*.030,man:ga*(-.02+.040*Wc(-.10))+ca*Math.cos(TAU*2*f)*.018+br*.05,ade:ga*(.05+.05*Wc(-.62))+ca*Math.cos(TAU*2*(f+.6))*.020-br*.07};
    for(const s of[1,-1]){const o=s>0?0:3,m=mP(A,[s*.060,.235+P1.mont.man,.415+P1.mont.ade]);r3(o,mu(5,[s*.057,1.622,1.283]));r3(o+1,mu(3,[s*.33,1.50-.05*W(0)*ga,.62]));r3(o+2,m)}}
  else{if(P1.mont)P1.mont=null;const sw=Math.sin(t*2.1)*.02*qu+ga*W(0)*.05;for(const s of[1,-1]){const o=s>0?0:3;r3(o,mu(5,[s*.057,1.622,1.283]));r3(o+1,mu(3,[s*.385+sw,1.41,.61]));r3(o+2,mu(2,[s*.014,1.636,.268]))}}
  H.listo=1;return true}
function dibujaCaballo(scn,sh){const H=scn.caballo;if(!H||H.oculto||!CB.m||!H.listo||!vis(H.x,(H.y||0)+1.2,H.z,2.6))return;const d=hyp(H.x-G.eye[0],H.z-G.eye[2]);if(d>170||sh&&hyp(H.x-G.foc[0],H.z-G.foc[2])>(FLU?16:22))return;const p=sh?CB.S:CB.P,w=p.u;gl.useProgram(p.p);if(sh)gl.uniformMatrix4fv(w.uVP,false,G.sm);else{commonU(w,scn);gl.uniform1i(w.uX,5);gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,CB.t)}
  gl.uniformMatrix4fv(w.uH,false,H.pb);gl.uniform3fv(w.uR,H.rie);gl.uniform4f(w.uVi,H.cr[0],H.cr[1],H.cr[2],tiempo%600);const m=sh||d>(FLU?18:30)?CB.m.b:CB.m.a;gl.disable(gl.CULL_FACE);if(!sh&&!SEG)gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE);gl.bindVertexArray(m.va);gl.drawElements(gl.TRIANGLES,m.n,gl.UNSIGNED_SHORT,0);gl.enable(gl.CULL_FACE);gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);gl.bindVertexArray(null)}
