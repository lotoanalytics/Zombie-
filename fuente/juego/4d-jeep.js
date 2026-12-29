/* ===== 4d. EL JEEP SE MANEJA =====
   Palanca arriba acelera, abajo frena y da reversa, a los lados dobla. Estudiado en el video 1001067840 del dueño (Free Fire), pero más lento: él lo pidió así.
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
function subeJeep(){const J=E0.jeep;if(!J||manejo)return;cerrarTodo();sueltaTodo();mando.ag=mando.ac=mando.auto=mando.apunta=mando.fuego=0;mando.pide=-9;botones();iman=null;manejo=J;J.v=0;fijaJeep(J,0);P1.rec=0;P1.rueda=0;P1.vy=0;P1.y=0;P1.obj=P1.pm=null;P1.vel=0;P1.dentro=false;ter.t=-9;ter.p=.22;if(!S.cam){S.cam=1;ter.a=J.ry+PI}document.body.classList.add('veh');suena('metal',{v:.5,t:.7});suena('ropa',{v:.6});motor(1);junT=0;$('volver').hidden=true}
function bajaJeep(){const J=manejo;if(!J)return;if(Math.abs(J.v)>3.5)return aviso('Frena antes de bajarte');J.v=0;J.luz.y=-50;manejo=null;document.body.classList.remove('veh');sueltaTodo();motor(0);const s=Math.sin(J.ry),c=Math.cos(J.ry);let me=null;fijaJeep(J,1);
  for(const[a,b]of[[1.95,.3],[-1.95,.3],[1.95,-1.4],[-1.95,-1.4],[0,-3.2],[0,3.3]]){const e={x:J.x+c*a+s*b,z:J.z-s*a+c*b,y:0,base:J.y},x=e.x,z=e.z;for(let i=0;i<3;i++)choca(J.E,e,.42);if(hyp(e.x-x,e.z-z)<.12){me=e;break}me=me||e}
  Object.assign(P1,{x:me.x,z:me.z,ry:J.ry,ux:0,uz:0,vel:0,y:0,vy:0});P1.base=P1.bv=pisoMapa(J.E,P1.x,P1.z,J.y+.3);ter.a=J.ry+PI;ter.p=.13;suena('metal',{v:.5,t:.8});suena('ropa',{v:.6});junT=0;if(E0.salida&&!sac?.ciu){E0.salida.x=J.x;E0.salida.z=J.z}}
/* salir del jeep sin buscar sitio: al cambiar de lugar */
function dejaJeep(){if(manejo){manejo=null;document.body.classList.remove('veh');motor(0)}const g=camp&&camp.gates&&camp.gates[0];if(g){g.ab=0;g.it.x=g.x;g.it.z=g.z;g.col.off=0}}

function pasoJeep(dt){const J=manejo,E=J.E,p=P1;let x=joy.x,y=joy.y;if(tec.a||tec.arrowleft)x-=1;if(tec.d||tec.arrowright)x+=1;if(tec.w||tec.arrowup)y-=1;if(tec.s||tec.arrowdown)y+=1;const lib=!$('vent').hidden||!$('panel').hidden;if(lib)x=y=0;
  const zm=v=>Math.sign(v)*sst(.10,.92,Math.abs(v));let gas=-zm(y),vi=clamp(Math.sign(x)*Math.pow(clamp((Math.abs(x)-.08)/.92,0,1),1.35),-1,1);if(!gas&&Math.abs(vi)>.55&&J.v>=-.3)gas=.45;/* solo a un lado: dobla andando despacio */
  const M=E.mundo,fu=M&&Math.max(Math.abs(J.x),Math.abs(J.z))>75,via=fu?M.via(J.x,J.z)[0]<5:enVia(E.S,J.x,J.z,.6),mx=(via?JV.via:JV.monte)*(1-.12*Math.abs(vi)),v0=J.v;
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
  if(!via&&av>3&&R()<dt*av*1.5)fxDust(J.x-s*2+rr(-.7,.7),J.z-c*2+rr(-.7,.7),1,.35);
  p.x=J.x;p.z=J.z;p.ry=J.ry;p.base=p.bv=J.y;p.y=0;p.ux=s*J.v;p.uz=c*J.v;p.vel=0;p.nada=false;p.dentro=false;if(E.salida&&!(sac&&sac.ciu)){E.salida.x=J.x;E.salida.z=J.z}
  J.luz.x=J.x+s*7.5;J.luz.z=J.z+c*7.5;J.luz.y=J.y+1.7;motorPaso(dt,av,gas);{const k=Math.round(av*3.6);if(k!==J.km){J.km=k;$('kmh').textContent=k;$('aguja').setAttribute('stroke-dasharray',`${(k/50).toFixed(3)} 9`)}}
  /* salidas por carretera */if(!trans&&!lib){if(modo==='campo'){if(Math.max(Math.abs(J.x),Math.abs(J.z))>55.5){const h=S.res;if(hordaOn)return;salir(0,1);J.v*=.3}}else if(M){if(J.x<M.x0+9){finSalida(true);return}const l=J.x>M.x1-17?'La carretera a La Autopista':J.z>M.z1-17?'La carretera a Villa Ámbar':0;if(l&&!(tiempo-(J.av||-99)<9)){J.av=tiempo;aviso(l+' todavía no está abierta')}}}}
/* sienta el jeep en el piso con sus cuatro gomas y lo inclina con la loma, el freno y la curva */
function asienta(J,dt,ac=0,la=0){const E=J.E,s=Math.sin(J.ry),c=Math.cos(J.ry),f=(a,b)=>pisoMapa(E,J.x+c*a+s*b,J.z-s*a+c*b,J.y,.5),q=[f(.8,1.32),f(-.8,1.32),f(.8,-1.3),f(-.8,-1.3)],y=(q[0]+q[1]+q[2]+q[3])/4,pi=Math.atan2((q[0]+q[1]-q[2]-q[3])/2,2.62),ro=Math.atan2((q[0]+q[2]-q[1]-q[3])/2,1.6),k=dt?1-Math.exp(-dt*13):1;
  J.y=lerp(J.y,y,dt?1-Math.exp(-dt*18):1);J.pi=lerp(J.pi,pi,k);J.ro=lerp(J.ro,ro,k);const k2=dt?1-Math.exp(-dt*7):1;J.ba=lerp(J.ba||0,clamp(ac*.0085,-.07,.05),k2);J.la=lerp(J.la||0,clamp(la*.0075,-.06,.06),k2)}
/* la cámara va detrás y se endereza sola; si el dedo mira a otro lado, espera un momento */
function giraCam(dt){const J=manejo;if(tiempo-(ter.t??-9)>1.0&&Math.abs(J.v)>.6){ter.a+=angD(ter.a,J.ry+PI)*(1-Math.exp(-dt*2.4));ter.p=lerp(ter.p,.20,1-Math.exp(-dt*1.6))}}
/* el portón del campamento se corre solo cuando el jeep se acerca */
function pasoPorton(dt){if(modo!=='campo'||hordaOn||!camp.gates.length)return;const g=camp.gates[0],e=manejo||(P1.z>MUR-.2?P1:null),J=camp.jeep,tr=J&&Math.abs(J.x)<3.6&&Math.abs(J.z-g.z)<4.2,on=e&&Math.abs(e.x-g.x)<9&&Math.abs(e.z-g.z)<(manejo?13:6)||tr;const a0=g.ab||0;g.ab=clamp(a0+(on?dt/1.1:-dt/1.4),0,1);if(g.ab===a0)return;const k=sst(0,1,g.ab);g.it.x=g.x+k*5.0;g.it.z=g.z-Math.min(1,g.ab*5)*.55;g.col.off=g.ab>.62?1:0;if(!a0||a0===1)suena('metal',{x:g.x,z:g.z,v:.9,t:.6,al:18});if(R()<dt*9)suena('segur',{x:g.x,z:g.z,v:.35,t:.6,al:14})}
/* llegar a Santo Domingo por la carretera, y volver al campamento manejando */
function llegaRuta(){const M=E0.mundo,J=E0.jeep;if(!M||!J)return;const v=M.vias[0];let i=v.findIndex(p=>p[0]<M.x0+27);const a=v[i],b=v[i-3];J.x=a[0];J.z=a[1];J.ry=Math.atan2(b[0]-a[0],b[1]-a[1]);montaEn(J,6);setTimeout(()=>aviso('Santo Domingo. Sigue la carretera: El Barrio está adelante'),900)}
function vuelveRuta(){const J=E0.jeep;if(!J)return;J.x=0;J.z=48;J.ry=PI;montaEn(J,0)}
function montaEn(J,v){J.y=pisoMapa(J.E,J.x,J.z,40);J.pi=J.ro=0;asienta(J,0);subeJeep();J.v=v;P1.x=J.x;P1.z=J.z;P1.base=P1.bv=J.y;P1.ry=J.ry;ter.a=J.ry+PI;ter.p=.2;ter.bs=J.y;cama.a=ter.a;cama.x=J.x;cama.z=J.z;cama.y=J.y+1.75;cama.d=7;ter.rig=0}

/* --- dibujo --- */
const JM=new Float32Array(16),GM=new Float32Array(16);
function dibujaJeep(scn,u,sh){const J=scn.jeep;if(!J||J.oculto)return;if(!vis(J.x,J.y+1.2,J.z,4)||sh&&hyp(J.x-G.foc[0],J.z-G.foc[2])>20)return;const m=mallaJeep();gl.uniform1i(u.uSk,0);if(!sh)gl.uniform4fv(u.uTint,NT);M4.trs(JM,J.x,J.y,J.z,J.ry,-J.pi,J.ro);
  const g=(o)=>{const[x,y,z,r]=o,d=z>0;M4.mul(GM,JM,M4.trs(TM,x,y,z,d?-J.st*1.15:0,J.gi,0));gl.uniformMatrix4fv(u.uM,false,GM);traza(x>0?m.d:m.i,3)};for(const o of m.go)g(o);
  const B=M4.mul(GM,JM,M4.trs(TM,0,0,0,0,-(J.ba||0),J.la||0));gl.uniformMatrix4fv(u.uM,false,B);traza(m.c,3)}
/* letreros de los lugares, para saber hacia dónde vas */
function letreros(F){const M=E0.mundo;if(!M||!cerca()||vista)return;for(const[n,x,z,q]of M.letreros){const l=hyp(x-P1.x,z-P1.z);if(l<q+22||l>(q>50?420:150))continue;const[a,b,w]=projR(x,M.piso(x,z)*.6+(q>50?17:8),z);if(w<1)continue;const k=1-(q>50?sst(330,420,l):sst(115,150,l)),t=n+'  '+Math.round((l-(q>50?q:0))/10)*10+' m';ox.globalAlpha=k*.95;ox.font=`700 14px ${F}`;const L=ox.measureText(t).width/2+9;ox.fillStyle='rgba(18,19,16,.72)';ox.fillRect(a-L,b-11,L*2,22);ox.fillStyle='#ffc53d';ox.fillRect(a-L,b+9,L*2,2);ox.fillStyle='#fff';ox.fillText(t,a,b);ox.globalAlpha=1}}
/* mapita de afuera */
let mmM=null;function miniMundo(k){const M=E0.mundo;if(!mmM||mmM.M!==M){const c=document.createElement('canvas');c.width=c.height=640;const g=c.getContext('2d');g.setTransform(.8,0,0,.8,320-M.ox*.8,320-M.oz*.8);const R0=RNG(4);for(let i=0;i<900;i++){const x=M.ox-400+R0()*800,z=M.oz-300+R0()*600,h=M.piso(x,z);g.fillStyle=h>16?'#3b4128':h>7?'#474a2e':'#53523a';g.beginPath();g.arc(x,z,R0.r(9,20),0,TAU);g.fill()}g.lineJoin='round';for(const[w,q]of[[12,'#3a382b'],[8.5,'#8a877c']]){g.strokeStyle=q;g.lineWidth=w;for(const v of M.vias){g.beginPath();v.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.stroke()}}g.fillStyle='#c5b99a';for(const o of E0.col)if(!o.r&&o.alto&&Math.max(Math.abs(o.x),Math.abs(o.z))>75)g.fillRect(o.x-o.hx,o.z-o.hz,o.hx*2,o.hz*2);c.M=M;mmM=c}
  mx.drawImage(mmM,(M.ox-400)*k,(M.oz-400)*k,800*k,800*k)}

/* --- sonido del motor: la misma vuelta de explosiones, más rápida o más lenta según la marcha --- */
let MO=null;function motor(on){if(!on){if(MO){const m=MO;MO=null;try{const t=AC.currentTime;m.g.gain.cancelScheduledValues(t);m.g.gain.setTargetAtTime(0,t,.12);m.n.stop(t+.8)}catch(e){}}return}if(!AC||!SB||!S.snd||MO)return;const q=SONES.motor[0],n=AC.createBufferSource(),f=AC.createBiquadFilter(),g=AC.createGain();n.buffer=SB;n.loop=true;n.loopStart=sonM+q[0]+.12;n.loopEnd=sonM+q[0]+q[1]-.12;n.playbackRate.value=.42;f.type='lowpass';f.frequency.value=900;g.gain.value=0;n.connect(f).connect(g).connect(master);n.start(0,n.loopStart);MO={n,f,g,r:.42,c:0};suena('monta',{v:.4,t:.6})}
const MARCHA=[0,3.4,7.2,13.5];function motorPaso(dt,v,gas){if(!MO){motor(1);if(!MO)return}let i=MO.m||0;if(v>MARCHA[i+1]&&i<2)i++;else if(i&&v<MARCHA[i]-.8)i--;if(i!==MO.m){MO.m=i;MO.c=.16}MO.c=Math.max(0,MO.c-dt);const u=clamp((v-MARCHA[i]*.55)/(MARCHA[i+1]-MARCHA[i]*.55),0,1),r=lerp(.64,1.52,u)+Math.max(0,gas)*.10,ga=Math.max(0,gas)*(MO.c>0?.2:1);MO.r=lerp(MO.r,r,1-Math.exp(-dt*(MO.c>0?14:6)));MO.k=lerp(MO.k||0,ga,1-Math.exp(-dt*8));const t=AC.currentTime,q=trans?.0:1;MO.n.playbackRate.setTargetAtTime(MO.r,t,.03);MO.g.gain.setTargetAtTime((.24+.26*MO.k+.10*u)*q,t,.05);MO.f.frequency.setTargetAtTime(850+2600*MO.k+1100*u,t,.05)}
function bocina(){if(!manejo||tiempo-(bocina.t??-9)<.5)return;bocina.t=tiempo;suena('bocina',{v:.8,pri:1});for(const z of zs)if(z.muerto==null&&hyp(z.x-P1.x,z.z-P1.z)<30)z.al=1}
