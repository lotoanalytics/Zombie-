/* ===== 4d. EL JEEP SE MANEJA =====
   La palanca solo guía; a la derecha hay dos pedales: acelerar y freno/reversa (pedido del dueño, 29 dic 2026). Estudiado en el video 1001067840 del dueño (Free Fire), pero más lento: él lo pidió así.
   E.jeep es el jeep del lugar; `manejo` es ese mismo jeep cuando el jugador va dentro. */
let manejo=null;const JV={via:12.5,monte:7.6,atras:3.6,ejes:2.62};
let jeepM=null;function mallaJeep(){if(jeepM)return jeepM;const v0=VEJ;VEJ=0;const R0=VH.rueda,go=[];VH.rueda=(B,x,y,z,r,w,c,o)=>{if(o&&o.disco&&Math.abs(x)<.01)return R0(B,x,y,z,r,w,c,o);go.push([x,y,z,r,w,c,o])};const B=new MB();B.rnd=RNG(8);VH.jeep(B);VH.rueda=R0;
  const g=s=>{const q=go.find(q=>q[0]*s>0),B=new MB();B.rnd=RNG(9);const F=FINO;FINO=1;VH.rueda(B,s*1e-3,0,0,q[3],q[4],q[5],q[6]);FINO=F;return mesh(B)};jeepM={c:mesh(B),d:g(1),i:g(-1),go:go.map(q=>[q[0],q[1]+.06,q[2],q[3]])};VEJ=v0;return jeepM}
const JR=[1.35,0,-1.35];
function ponJeep(E,x,z,ry){const J=E.jeep={x,z,ry,v:0,st:0,gi:0,y:0,pi:0,ro:0,E,co:[]};for(const k of JR)J.co.push(redondo(E,x+Math.sin(ry)*k,z+Math.cos(ry)*k,1.05,{jeep:1}));J.luz={x,y:-50,z,r:17,c:[3.4,3.0,2.3],nh:1};E.lights.push(J.luz);return J}
const quitaJeep=E=>{E.jeep=null};
/* deja el choque del jeep donde quedó parado; mientras se maneja no choca consigo mismo */
function fijaJeep(J,on){J.co.forEach((c,i)=>{c.x=J.x+Math.sin(J.ry)*JR[i];c.z=J.z+Math.cos(J.ry)*JR[i];c.off=on?0:1});J.E._re=null;mapaChoque(J.E);if(sac)flujo(P1.x,P1.z)}
const cercaJeep=()=>{const J=E0.jeep;if(!J||hordaOn||poner||vista||P1.muerto!=null||!$('panel').hidden||modo==='campo'&&J.oculto)return false;const s=Math.sin(J.ry),c=Math.cos(J.ry),x=P1.x-J.x,z=P1.z-J.z,a=x*c-z*s,b=x*s+z*c;return hyp(Math.max(0,Math.abs(a)-.95),Math.max(0,Math.abs(b)-2.1))<1.5};
function subeJeep(){const J=E0.jeep;if(!J||manejo)return;if(!trans)sueltaPed();/* cruzando de un lugar a otro el pie sigue en el pedal */cerrarTodo();sueltaTodo();mando.ag=mando.ac=mando.auto=mando.apunta=mando.fuego=0;mando.pide=-9;botones();iman=null;manejo=J;J.v=0;fijaJeep(J,0);P1.rec=0;P1.rueda=0;P1.vy=0;P1.y=0;P1.obj=P1.pm=null;P1.vel=0;P1.dentro=false;ter.t=-9;ter.p=.22;if(!S.cam){S.cam=1;ter.a=J.ry+PI}document.body.classList.add('veh');suena('metal',{v:.5,t:.7});suena('ropa',{v:.6});motor(1);junT=0;$('volver').hidden=true}
function bajaJeep(){const J=manejo;if(!J)return;if(Math.abs(J.v)>3.5)return aviso('Frena antes de bajarte');J.v=0;J.luz.y=-50;manejo=null;document.body.classList.remove('veh');sueltaTodo();motor(0);const s=Math.sin(J.ry),c=Math.cos(J.ry);let me=null;fijaJeep(J,1);
  for(const[a,b]of[[1.95,.3],[-1.95,.3],[1.95,-1.4],[-1.95,-1.4],[0,-3.2],[0,3.3]]){const e={x:J.x+c*a+s*b,z:J.z-s*a+c*b,y:0,base:J.y},x=e.x,z=e.z;for(let i=0;i<3;i++)choca(J.E,e,.42);if(hyp(e.x-x,e.z-z)<.12){me=e;break}me=me||e}
  Object.assign(P1,{x:me.x,z:me.z,ry:J.ry,ux:0,uz:0,vel:0,y:0,vy:0});P1.base=P1.bv=pisoMapa(J.E,P1.x,P1.z,J.y+.3);ter.a=J.ry+PI;ter.p=.13;suena('metal',{v:.5,t:.8});suena('ropa',{v:.6});junT=0;if(E0.salida&&!sac?.ciu){E0.salida.x=J.x;E0.salida.z=J.z}}
/* salir del jeep sin buscar sitio: al cambiar de lugar */
function dejaJeep(){if(manejo){manejo=null;document.body.classList.remove('veh');motor(0)}const g=camp&&camp.gates&&camp.gates[0];if(g){g.ab=0;g.it.x=g.x;g.it.z=g.z;g.col.off=0}}

function pasoJeep(dt){const J=manejo,E=J.E,p=P1;let x=joy.x,y=ped.r?1:ped.g?-1:0;if(tec.a||tec.arrowleft)x-=1;if(tec.d||tec.arrowright)x+=1;if(tec.w||tec.arrowup)y-=1;if(tec.s||tec.arrowdown)y+=1;y=clamp(y,-1,1);const lib=!$('vent').hidden||!$('panel').hidden;if(lib)x=y=0;
  let gas=-y,vi=clamp(Math.sign(x)*Math.pow(clamp((Math.abs(x)-.08)/.92,0,1),1.35),-1,1);
  const M=E.mundo,fu=M&&Math.max(Math.abs(J.x),Math.abs(J.z))>M.pl,via=fu?M.via(J.x,J.z)[0]<5:enVia(E.S,J.x,J.z,.6),mx=(via?JV.via:JV.monte)*(1-.12*Math.abs(vi)),v0=J.v;
  if(gas>0){if(J.v<0)J.v=Math.min(0,J.v+10*dt);else{const t=mx*lerp(.35,1,gas);J.v+=clamp((t-J.v)*.9,-4,4.6*gas)*dt}}else if(gas<0){if(J.v>.25)J.v=Math.max(0,J.v+gas*10.5*dt);else J.v+=clamp((-JV.atras*-gas-J.v)*1.6,-3.2,3.2)*dt}else J.v-=Math.sign(J.v)*Math.min(Math.abs(J.v),(1.6+Math.abs(J.v)*.13)*dt);
  if(J.v>mx)J.v-=Math.min(J.v-mx,(4+J.v*.2)*dt);if(Math.abs(J.v)>.4||gas)J.v-=Math.sin(J.pi)*5.2*dt;
  const av=Math.abs(J.v),dm=lerp(.60,.155,sst(0,JV.via,av));J.st=lerp(J.st,vi*dm,1-Math.exp(-dt*(Math.abs(vi)>.05?6.5:9)));const gi=J.v/JV.ejes*Math.tan(J.st);J.ry-=gi*dt;J.gi+=J.v/.44*dt;
  const x0=J.x,z0=J.z,s=Math.sin(J.ry),c=Math.cos(J.ry);J.x+=s*J.v*dt;J.z+=c*J.v*dt;
  /* choques: tres bolas a lo largo del jeep; lo que lo empuja también lo frena */
  let px=0,pz=0,pr=0;for(const k of JR){const e={x:J.x+s*k,z:J.z+c*k,y:.5,base:J.y},a=e.x,b=e.z;for(let i=0;i<2;i++)choca(E,e,1.0);const dx=e.x-a,dz=e.z-b;if(dx||dz){px+=dx;pz+=dz;pr+=k*(dx*c-dz*s)}}
  if(px||pz){J.x+=px*.62;J.z+=pz*.62;J.ry+=clamp(pr*.20,-.05,.05);const l=hyp(px,pz)||1,fr=-(px*s+pz*c)/l*Math.sign(J.v||1);if(fr>.25){const g=av*fr;if(g>2.5&&!(tiempo-(J.go||-9)<.35)){J.go=tiempo;suena('metal',{v:clamp(g/9,.3,1),t:.62});suena('caer',{v:clamp(g/10,.2,.9)});sacude=Math.min(.3,g*.03);fxDust(J.x+s*2.2,J.z+c*2.2,5,.5)}J.v*=1-Math.min(1,fr*(dt*14+.10*(g>2.5)))}}
  if(M){const f=M.piso(J.x+s*2.4*Math.sign(J.v||1),J.z+c*2.4*Math.sign(J.v||1))-J.y;if(f>2.1&&fu){J.x=x0;J.z=z0;J.v*=Math.exp(-dt*9)}}else if(estorba(E,J.x+s*2.2,J.z+c*2.2,.1)||estorba(E,J.x-s*2.2,J.z-c*2.2,.1))J.v*=Math.exp(-dt*5);
  {const[a,b,d,f]=E.ex||[-E.lim,E.lim,-E.lim,E.lim];J.x=clamp(J.x,a,b);J.z=clamp(J.z,d,f)}if(E.agua&&enAgua(E,J.x+s*2.3*Math.sign(J.v||1),J.z+c*2.3*Math.sign(J.v||1))){J.x=x0;J.z=z0;J.v=0}
  asienta(J,dt,(J.v-v0)/(dt||1),J.v*gi);
  /* atropellar: al zombi lo tumba y el jeep pierde un poco de fuerza */
  for(const z of zs){if(z.muerto!=null)continue;const dx=z.x-J.x,dz=z.z-J.z,b=dx*s+dz*c,a=dx*c-dz*s,k=b-clamp(b,-1.35,1.35),l=hyp(a,k),m=1.0+z.r;if(l<m){const ux=(a*c+k*s)/(l||1),uz=(-a*s+k*c)/(l||1);z.x+=ux*(m-l);z.z+=uz*(m-l);if(av>2.6&&!(tiempo-(z.atr||-9)<.5)){z.atr=tiempo;z.al=1;herir(z,av*(z.t==='bru'?13:11)*rr(.9,1.1),s*Math.sign(J.v),c*Math.sign(J.v),{emp:.5});suena('cuerpo',{v:1,t:.75});J.v*=z.t==='bru'?.35:z.t==='gor'?.62:.86;sacude=Math.min(.22,sacude+.10)}}}
  /* la gente se aparta; los que están fijos en su puesto frenan el jeep */
  for(const n of npc){if(n.muerto!=null)continue;const dx=n.x-J.x,dz=n.z-J.z;if(dx*dx+dz*dz>14)continue;const b=dx*s+dz*c,a=dx*c-dz*s,k=b-clamp(b,-1.35,1.35),l=hyp(a,k),m=1.45;if(l>=m)continue;const ux=(a*c+k*s)/(l||1),uz=(-a*s+k*c)/(l||1);if(n.tipo==='fijo'){J.x-=ux*(m-l);J.z-=uz*(m-l);J.v*=Math.exp(-dt*12)}else{n.x+=ux*(m-l);n.z+=uz*(m-l);J.v*=Math.exp(-dt*1.5)}}
  if(!via&&av>3&&R()<dt*av*1.5)fxDust(J.x-s*2+rr(-.7,.7),J.z-c*2+rr(-.7,.7),1,.35);
  p.x=J.x;p.z=J.z;p.ry=J.ry;p.base=p.bv=J.y;p.y=0;p.ux=s*J.v;p.uz=c*J.v;p.vel=0;p.nada=false;p.dentro=false;if(E.salida&&!(sac&&sac.ciu)){E.salida.x=J.x;E.salida.z=J.z}
  J.luz.x=J.x+s*7.5;J.luz.z=J.z+c*7.5;J.luz.y=J.y+1.7;motorPaso(dt,av,gas);{const k=Math.round(av*3.6);if(k!==J.km){J.km=k;$('kmh').textContent=k;$('aguja').setAttribute('stroke-dasharray',`${(k/50).toFixed(3)} 9`)}}
  /* salidas por carretera */if(!trans&&!lib){if(modo==='campo'){if(Math.max(Math.abs(J.x),Math.abs(J.z))>55.5){const h=S.res;if(hordaOn)return;salir(0,1);J.v*=.3}}else if(M&&M.id==='barrio'&&J.x<M.x0+9&&Math.abs(J.z)<40)finSalida(true)}}
/* sienta el jeep en el piso con sus cuatro gomas y lo inclina con la loma, el freno y la curva */
function asienta(J,dt,ac=0,la=0){const E=J.E,s=Math.sin(J.ry),c=Math.cos(J.ry),f=(a,b)=>pisoMapa(E,J.x+c*a+s*b,J.z-s*a+c*b,J.y,.5),q=[f(.8,1.32),f(-.8,1.32),f(.8,-1.3),f(-.8,-1.3)],y=(q[0]+q[1]+q[2]+q[3])/4,pi=Math.atan2((q[0]+q[1]-q[2]-q[3])/2,2.62),ro=Math.atan2((q[0]+q[2]-q[1]-q[3])/2,1.6),k=dt?1-Math.exp(-dt*13):1;
  J.y=lerp(J.y,y,dt?1-Math.exp(-dt*18):1);J.pi=lerp(J.pi,pi,k);J.ro=lerp(J.ro,ro,k);const k2=dt?1-Math.exp(-dt*7):1;J.ba=lerp(J.ba||0,clamp(ac*.0085,-.07,.05),k2);J.la=lerp(J.la||0,clamp(la*.0075,-.06,.06),k2)}
/* la cámara va detrás y se endereza sola; si el dedo mira a otro lado, espera un momento */
function giraCam(dt){const J=manejo;if(tiempo-(ter.t??-9)>1.0&&Math.abs(J.v)>.6){ter.a+=angD(ter.a,J.ry+PI)*(1-Math.exp(-dt*2.4));ter.p=lerp(ter.p,.20,1-Math.exp(-dt*1.6))}}
/* el portón del campamento se corre solo cuando el jeep se acerca */
function pasoPorton(dt){if(modo!=='campo'||hordaOn||!camp.gates.length)return;const g=camp.gates[0],e=manejo||(P1.z>MUR-.2?P1:null),J=camp.jeep,tr=J&&Math.abs(J.x)<3.6&&Math.abs(J.z-g.z)<4.2,on=e&&Math.abs(e.x-g.x)<9&&Math.abs(e.z-g.z)<(manejo?13:6)||tr;const a0=g.ab||0;g.ab=clamp(a0+(on?dt/1.1:-dt/1.4),0,1);if(g.ab===a0)return;const k=sst(0,1,g.ab);g.it.x=g.x+k*5.0;g.it.z=g.z-Math.min(1,g.ab*5)*.55;g.col.off=g.ab>.62?1:0;if(!a0||a0===1)suena('metal',{x:g.x,z:g.z,v:.9,t:.6,al:18});if(R()<dt*9)suena('segur',{x:g.x,z:g.z,v:.35,t:.6,al:14})}
/* llegar a Santo Domingo por la carretera, y volver al campamento manejando */
function llegaRuta(){const M=E0.mundo,J=E0.jeep;if(!M||!J)return;const v=M.vias.find(q=>q.k===0);let i=v.findIndex(p=>p[0]<M.x0+27);const a=v[i],b=v[i-3];J.x=a[0];J.z=a[1];J.ry=Math.atan2(b[0]-a[0],b[1]-a[1]);montaEn(J,6);setTimeout(()=>aviso('Santo Domingo. Sigue la carretera: El Barrio está adelante'),900)}
function vuelveRuta(){const J=E0.jeep;if(!J)return;J.x=0;J.z=48;J.ry=PI;montaEn(J,0)}
function montaEn(J,v){J.y=pisoMapa(J.E,J.x,J.z,40);J.pi=J.ro=0;asienta(J,0);subeJeep();J.v=v;P1.x=J.x;P1.z=J.z;P1.base=P1.bv=J.y;P1.ry=J.ry;ter.a=J.ry+PI;ter.p=.2;ter.bs=J.y;cama.a=ter.a;cama.x=J.x;cama.z=J.z;cama.y=J.y+1.75;cama.d=7;ter.rig=0}

/* --- de un lugar a otro sin salir de la carretera ---
   Al pasar a la mitad del camino se carga el pedazo del vecino y uno sigue en el mismo punto del mapa, a la misma velocidad, a pie o en el jeep. */
function pasoCelda(){if(!sac||sac.fin||trans||P1.muerto!=null||!E0.mundo)return;const M=E0.mundo;if(Math.max(Math.abs(P1.x),Math.abs(P1.z))<M.pl)return;const X=P1.x+M.sx,Z=P1.z+M.sz,W=mundoSD();let[id,d]=W.cel(X,Z);if(!id||id===M.id)return;
  /* por una carretera solo se cambia entre los dos lugares que une, aunque pase cerca de un tercero */const v=W.via(X,Z);if(v[0]<14&&v[3]>0){const q=SDR[v[3]-1],o=q[0]===M.id?q[2]:q[2]===M.id?q[0]:'';if(o){id=o;d=hyp(X-SITIO[o][0],Z-SITIO[o][1])}}if(hyp(P1.x,P1.z)-d<14)return;salir(iZ(id),{X,Z})}
/* justo antes de cambiar: apunta cómo va todo */
function tomaRuta(r){const M=E0.mundo,J=manejo;r.X=P1.x+M.sx;r.Z=P1.z+M.sz;r.ry=P1.ry;r.a=ter.a;r.p=ter.p;r.enJ=!!J;r.v=J?J.v:0;r.st=J?J.st:0;const o=E0.jeep;sac.jeeps=sac.jeeps||{};sac.cog=sac.cog||{};if(J)delete sac.jeeps[sac.i];else if(o)sac.jeeps[sac.i]=[o.x,o.z,o.ry];const c=sac.cog[sac.i]=sac.cog[sac.i]||new Set();for(const l of E0.loot)if(l.ok&&l.ix!=null)c.add(l.ix)}
function sigueCelda(r,vie,hp){const M=E0.mundo,x=r.X-M.sx,z=r.Z-M.sz;P1.hp=hp;let J=E0.jeep;const g=sac.jeeps[sac.i];if(r.enJ){J=J||ponJeep(E0,x,z,r.ry);J.x=x;J.z=z;J.ry=r.ry;montaEn(J,r.v);J.st=r.st;delete sac.jeeps[sac.i]}else{if(g&&J){J.x=g[0];J.z=g[1];J.ry=g[2];fijaJeep(J,1)}Object.assign(P1,{x,z,ry:r.ry});P1.base=P1.bv=pisoMapa(E0,x,z,40);cama.x=x;cama.z=z;ter.bs=P1.base}
  if(J)asienta(J,0);ter.a=r.a;ter.p=r.p;cama.a=r.a;for(const n of npc)if(n.tipo==='escolta'){n.x=x+rr(-3,3);n.z=z+rr(-3,3)}if(vie&&vie.res&&vie.res.tipo==='sigue'){const v=vie.res;v.x=x+1.5;v.z=z+1.5;v.base=pisoMapa(E0,v.x,v.z,40);npc.push(v);sac.res=v}flujo(P1.x,P1.z)}
/* en las ciudades espera un jeep en la calle más cercana a donde uno llega */
function jeepCiudad(E){const I=E.ini||{x:0,z:0};let me=null,m=1e9;for(const[x,z,w,d]of E.S.roads){const h=w>d,l=(h?w:d)/2-7,an=(h?d:w);if(an<8)continue;for(let a=-l;a<=l;a+=2)for(const s of[-1,1]){const X=h?x+a:x+s*(an/2-1.7),Z=h?z+s*(an/2-1.7):z+a,q=hyp(X-I.x,Z-I.z);if(q>=m||q<4)continue;const ry=h?PI/2:0;if([-2,-1,0,1,2].some(k=>{const e={x:X+Math.sin(ry)*k,z:Z+Math.cos(ry)*k,y:0,base:0},u=e.x,v=e.z;choca(E,e,1.25);return hyp(e.x-u,e.z-v)>.02}))continue;m=q;me=[X,Z,ry]}}if(me)ponJeep(E,...me)}

/* --- los dos pedales: se puede pasar el dedo de uno al otro sin levantarlo --- */
const ped={g:0,r:0,id:new Map()};
function pintaPed(){const v=[...ped.id.values()];ped.g=v.includes('g')?1:0;ped.r=v.includes('r')?1:0;$('bGas').classList.toggle('pisa',!!ped.g);$('bRev').classList.toggle('pisa',!!ped.r)}
function sueltaPed(){ped.id.clear();pintaPed()}
{const cual=e=>{let b=null,m=1e9;for(const[k,i]of[['g','bGas'],['r','bRev']]){const r=$(i).getBoundingClientRect(),d=hyp(e.clientX-(r.left+r.right)/2,e.clientY-(r.top+r.bottom)/2);if(d<m){m=d;b=k}}return b};
  for(const i of['bGas','bRev']){const b=$(i);b.addEventListener('pointerdown',e=>{e.preventDefault();audio();try{b.setPointerCapture(e.pointerId)}catch(_){}ped.id.set(e.pointerId,cual(e));pintaPed()});b.addEventListener('pointermove',e=>{if(!ped.id.has(e.pointerId))return;const k=cual(e);if(k!==ped.id.get(e.pointerId)){ped.id.set(e.pointerId,k);pintaPed()}});for(const t of['pointerup','pointercancel','lostpointercapture'])b.addEventListener(t,e=>{if(ped.id.delete(e.pointerId))pintaPed()});b.addEventListener('contextmenu',e=>e.preventDefault())}}

/* --- dibujo --- */
const JM=new Float32Array(16),GM=new Float32Array(16);
/* el jeep del dueño: malla y pintura salen de su diseño (fuente/vehiculos/jeep.py). Mientras baja se ve el viejo */
const VE={P:null,S:null,m:null,t:null,pide:0};
const VVX=`layout(location=0)in vec3 aP;layout(location=1)in uvec2 aK;layout(location=2)in vec3 aN;layout(location=3)in vec2 aU;uniform mat4 uVP,uSM,uM;uniform float uEs;out vec3 vW,vN;out vec2 vU;flat out uint vK;out float vO;out vec4 vS;
void main(){vec4 p=uM*vec4(aP/uEs,1.);vW=p.xyz;vN=normalize(mat3(uM)*aN);vU=aU;vK=aK.x;vO=float(aK.y)/255.;vS=uSM*vec4(p.xyz+vN*.06,1.);gl_Position=uVP*p;}`;
const VFX=`in vec3 vW,vN;in vec2 vU;flat in uint vK;in float vO;in vec4 vS;uniform sampler2D uX;uniform vec3 uCol;uniform float uLuz,uFre;`+LIT+`
void main(){vec4 a=texture(uX,vU,-.7);vec3 n=normalize(vN),v=normalize(uEye-vW);float vid=smoothstep(.62,.42,a.a),me=smoothstep(.95,.82,a.a)*(1.-vid);
 vec3 tan1=mix(uCol,vec3(1.),max(vid,me));vec3 c=a.rgb*tan1;float ao=vO*mix(.80,1.,n.y*.5+.5);vec3 r=lit(c,n,vW,vS,.05,ao);
 vec3 q=reflect(-v,n),e=mix(uGnd*.55,mix(uFog*1.05,uSky*1.25,smoothstep(.05,.7,q.y)),smoothstep(-.06,.10,q.y));float fr=pow(1.-max(dot(n,v),0.),4.),so=smoothstep(.985,.999,dot(q,uSun))*max(0.,dot(n,uSun)+.2);
 r+=e*mix(mix(.012+.10*fr,.010+.07*fr,me),.055+.50*fr,vid)*ao+uSunC*so*vid*1.6;
 if(vK==1u)r+=a.rgb*vec3(3.4,3.0,2.2)*uLuz;if(vK==2u)r+=a.rgb*vec3(2.6,.5,.4)*max(uLuz*.35,uFre);
 O=vec4(fin(r,vW),uAl);}`;
/* baja malla (p/n.js) y pintura (p/n.webp) de un vehículo y los deja listos */
function cargaVehi(nom,ok,no){const mal=()=>setTimeout(no,6000),e=document.createElement('script');e.src='p/'+nom+'.js'+PV;e.onerror=()=>{e.remove();mal()};e.onload=()=>{const j=window.VEHI[nom],b8=t=>Uint8Array.from(atob(t),c=>c.charCodeAt(0)),mk=o=>{const va=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,b8(o.v),gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,b8(o.i),gl.STATIC_DRAW);for(let i=0;i<4;i++)gl.enableVertexAttribArray(i);gl.vertexAttribPointer(0,3,gl.SHORT,false,16,0);gl.vertexAttribIPointer(1,2,gl.UNSIGNED_BYTE,16,6);gl.vertexAttribPointer(2,3,gl.BYTE,true,16,8);gl.vertexAttribPointer(3,2,gl.UNSIGNED_SHORT,true,16,12);gl.bindVertexArray(null);return{va,n:o.n}};
    const m={},i=new Image();for(const k in j)if(j[k].v)m[k]=mk(j[k]);i.onerror=mal;i.onload=()=>{const t=canvasTex(i,1);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);if(!VE.P){VE.P=prog(VVX,VFX);VE.S=prog(VVX,'void main(){}')}ok(m,t)};i.src='p/'+nom+'.webp'+PV};document.head.append(e)}
function pideJeep(){if(VE.pide)return;VE.pide=1;cargaVehi('jeep',(m,t)=>{VE.m={c:m.cuerpo,g:m.goma};VE.t=t;G.clave=''},()=>{VE.pide=0})}
/* todos los vehículos con pintura propia */
function dibujaVehi(scn,u,sh,quieto){dibujaJeep(scn,u,sh,quieto);dibujaHeli(scn,sh,quieto);dibujaAvion(scn,sh,quieto);if(!quieto)dibujaPerros(scn,sh);if(quieto)gl.useProgram(PS.p)}
const RUJ=[[.90,.437,1.319],[-.90,.437,1.319],[.90,.437,-1.30],[-.90,.437,-1.30]];
/* st: gomas dobladas, gi: vuelta que llevan, ba y la: lo que se mece la carrocería */
function unJeep(J,u,sh){const v=M4.trs(JM,J.x,J.y||0,J.z,J.ry,-(J.pi||0),J.ro||0);const dr=(m,M)=>{gl.uniformMatrix4fv(u.uM,false,M);gl.bindVertexArray(m.va);gl.drawElements(gl.TRIANGLES,m.n,gl.UNSIGNED_SHORT,0)};
  for(const[x,y,z]of RUJ){const g=x>0?(J.gi||0):-(J.gi||0);M4.mul(GM,JM,M4.trs(TM,x,y,z,(z>0?-(J.st||0)*1.15:0)+(x>0?0:PI),g,0));dr(VE.m.g,GM)}
  M4.mul(GM,JM,M4.trs(TM,0,0,0,0,-(J.ba||0),J.la||0));dr(VE.m.c,GM)}
const JTAN=[.74,.735,.79];
function dibujaJeep(scn,u,sh,quieto){const J=scn.jeep,L=scn.jdec||[];if(!J&&!L.length)return;
  if(!VE.m){pideJeep();if(quieto)return;gl.uniform1i(u.uSk,0);if(!sh)gl.uniform4fv(u.uTint,NT);const m=mallaJeep();for(const q of J&&!J.oculto?[J,...L]:L){if(!vis(q.x,(q.y||0)+1.2,q.z,4))continue;M4.trs(JM,q.x,q.y||0,q.z,q.ry,-(q.pi||0),q.ro||0);for(const o of m.go){const[x,y,z]=o;M4.mul(GM,JM,M4.trs(TM,x,y,z,z>0?-(q.st||0)*1.15:0,q.gi||0,0));gl.uniformMatrix4fv(u.uM,false,GM);traza(x>0?m.d:m.i,3)}M4.mul(GM,JM,M4.trs(TM,0,0,0,0,-(q.ba||0),q.la||0));gl.uniformMatrix4fv(u.uM,false,GM);traza(m.c,3)}return}
  const l=quieto?L:J&&!J.oculto&&!(sh&&hyp(J.x-G.foc[0],J.z-G.foc[2])>20)?(sh?[J]:[J,...L]):sh?[]:L;if(!l.length)return;const p=sh?VE.S:VE.P,w=p.u;gl.useProgram(p.p);if(sh)gl.uniformMatrix4fv(w.uVP,false,G.sm);else{commonU(w,scn);gl.uniform1i(w.uX,5);gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,VE.t)}gl.uniform1f(w.uEs,8000);
  gl.disable(gl.CULL_FACE);for(const q of l){if(!vis(q.x,(q.y||0)+1,q.z,3.2)||!sh&&hyp(q.x-G.eye[0],q.z-G.eye[2])>260)continue;if(!sh){const yo=q===manejo;gl.uniform3fv(w.uCol,q.c||JTAN);gl.uniform1f(w.uLuz,yo?.25+.75*env.night:0);gl.uniform1f(w.uFre,yo&&(ped.r&&q.v>.2)?1:0)}unJeep(q,w,sh)}gl.enable(gl.CULL_FACE);gl.bindVertexArray(null)}
/* letreros de los lugares, para saber hacia dónde vas */
function letreros(F){const M=E0.mundo;if(!M||!cerca()||vista)return;for(const[n,x,z,q]of M.letreros){const l=hyp(x-P1.x,z-P1.z);if(l<q+22||l>(q>50?620:150))continue;const[a,b,w]=projR(x,(Math.abs(x)<M.x1+50&&Math.abs(z)<M.z1+50?M.piso(x,z):0)*.6+(q>50?17:8),z);if(w<1)continue;const k=1-(q>50?sst(470,620,l):sst(115,150,l)),t=n+'  '+Math.round((l-(q>50?q:0))/10)*10+' m';ox.globalAlpha=k*.95;ox.font=`700 14px ${F}`;const L=ox.measureText(t).width/2+9;ox.fillStyle='rgba(18,19,16,.72)';ox.fillRect(a-L,b-11,L*2,22);ox.fillStyle='#ffc53d';ox.fillRect(a-L,b+9,L*2,2);ox.fillStyle='#fff';ox.fillText(t,a,b);ox.globalAlpha=1}}
/* mapita de afuera */
let mmM=null;function miniMundo(k){const M=E0.mundo;if(!mmM||mmM.M!==M){const c=document.createElement('canvas');c.width=c.height=640;const g=c.getContext('2d');const Q=c.Q=Math.max(M.x1-M.x0,M.z1-M.z0)/2+80,e=320/Q,ga=(x,z)=>M.mojado(x,z);g.setTransform(e,0,0,e,320-M.ox*e,320-M.oz*e);const R0=RNG(4);for(let i=0;i<1300;i++){const x=M.ox-Q+R0()*2*Q,z=M.oz-Q+R0()*2*Q,h=M.piso(x,z);if(ga(x,z))continue;g.fillStyle=h>16?'#3b4128':h>7?'#474a2e':'#53523a';g.beginPath();g.arc(x,z,R0.r(9,20),0,TAU);g.fill()}g.fillStyle='#2a6f86';for(let x=M.ox-Q;x<M.ox+Q;x+=6)for(let z=M.oz-Q;z<M.oz+Q;z+=6)if(ga(x+3,z+3))g.fillRect(x,z,6.4,6.4);g.lineJoin='round';for(const[w,q]of[[12,'#3a382b'],[8.5,'#8a877c']]){g.strokeStyle=q;g.lineWidth=w;for(const v of M.vias){g.beginPath();v.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.stroke()}}g.fillStyle='#c5b99a';for(const o of E0.col)if(!o.r&&o.alto&&Math.max(Math.abs(o.x),Math.abs(o.z))>M.pl)g.fillRect(o.x-o.hx,o.z-o.hz,o.hx*2,o.hz*2);c.M=M;mmM=c}
  const Q=mmM.Q;mx.drawImage(mmM,(M.ox-Q)*k,(M.oz-Q)*k,2*Q*k,2*Q*k)}

/* --- sonido del motor: la misma vuelta de explosiones, más rápida o más lenta según la marcha --- */
let MO=null;function motor(on){if(!on){if(MO){const m=MO;MO=null;try{const t=AC.currentTime;m.g.gain.cancelScheduledValues(t);m.g.gain.setTargetAtTime(0,t,.12);m.n.stop(t+.8)}catch(e){}}return}if(!AC||!SB||!S.snd||MO)return;const q=SONES.motor[0],n=AC.createBufferSource(),f=AC.createBiquadFilter(),g=AC.createGain();n.buffer=SB;n.loop=true;n.loopStart=sonM+q[0]+.12;n.loopEnd=sonM+q[0]+q[1]-.12;n.playbackRate.value=.42;f.type='lowpass';f.frequency.value=900;g.gain.value=0;n.connect(f).connect(g).connect(master);n.start(0,n.loopStart);MO={n,f,g,r:.42,c:0};suena('monta',{v:.4,t:.6})}
const MARCHA=[0,3.4,7.2,13.5];function motorPaso(dt,v,gas){if(!MO){motor(1);if(!MO)return}let i=MO.m||0;if(v>MARCHA[i+1]&&i<2)i++;else if(i&&v<MARCHA[i]-.8)i--;if(i!==MO.m){MO.m=i;MO.c=.16}MO.c=Math.max(0,MO.c-dt);const u=clamp((v-MARCHA[i]*.55)/(MARCHA[i+1]-MARCHA[i]*.55),0,1),r=lerp(.64,1.52,u)+Math.max(0,gas)*.10,ga=Math.max(0,gas)*(MO.c>0?.2:1);MO.r=lerp(MO.r,r,1-Math.exp(-dt*(MO.c>0?14:6)));MO.k=lerp(MO.k||0,ga,1-Math.exp(-dt*8));const t=AC.currentTime,q=trans?.0:1;MO.n.playbackRate.setTargetAtTime(MO.r,t,.03);MO.g.gain.setTargetAtTime((.24+.26*MO.k+.10*u)*q,t,.05);MO.f.frequency.setTargetAtTime(850+2600*MO.k+1100*u,t,.05)}
function bocina(){if(!manejo||tiempo-(bocina.t??-9)<.5)return;bocina.t=tiempo;suena('bocina',{v:.8,pri:1});for(const z of zs)if(z.muerto==null&&hyp(z.x-P1.x,z.z-P1.z)<30)z.al=1}
