/* ===== 4a. SONIDO: grabaciones reales de dominio público en un solo archivo (p/son.mp3); el índice SONES lo escribe fuente/sonidos ===== */
let AC,master,SB=null,sonM=0,vivas=0;const ultS={},ultI={};
/* se baja desde el principio; se abre con el primer toque, que es cuando el teléfono deja sonar */
const sonBaja=fetch('p/son.mp3'+(window.VERSION_P?'?v='+window.VERSION_P:'')).then(r=>r.ok?r.arrayBuffer():null).catch(()=>null);
function audio(){if(AC){if(AC.state==='suspended')AC.resume();return}if(!S.snd)return;try{AC=new(window.AudioContext||window.webkitAudioContext)();master=AC.createGain();master.gain.value=VOL;const c=AC.createDynamicsCompressor();c.threshold.value=-13;c.knee.value=8;c.ratio.value=6;c.attack.value=.002;c.release.value=.14;master.connect(c).connect(AC.destination);
  sonBaja.then(b=>b&&new Promise((si,no)=>{const p=AC.decodeAudioData(b.slice(0),si,no);p&&p.catch&&p.catch(no)})).then(a=>{if(!a)return;const d=a.getChannelData(0),n=Math.min(d.length,a.sampleRate*.5|0);for(let i=0;i<n;i++)if(d[i]>.3){sonM=i/a.sampleRate;break}SB=a}).catch(e=>console.warn('sonido',e))}catch(e){AC=null}}
const VOL=.95;
/* k: cuál; v: fuerza; t: tono; d: cuánto espera; x,z: de dónde viene (baja, se apaga y se va para su lado con la distancia); min: segundos sin repetirse */
function suena(k,o={}){if(!AC||!SB||!S.snd||vivas>(o.pri?34:20))return;const L=SONES[k];if(!L)return;const c=AC.currentTime,at=c+(o.d||0);if(o.min){if(at-(ultS[k]??-9)<o.min)return;ultS[k]=at}
  let v=(o.v??1)*rr(.88,1),pan=0,ap=0;if(o.x!=null&&P1){const dx=o.x-P1.x,dz=o.z-P1.z,l=hyp(dx,dz);v/=1+Math.pow(l/(o.al||9),1.5);if(v<.012)return;if(l>.5){const a=cama.a;pan=(dx*Math.cos(a)-dz*Math.sin(a))/l*.8*Math.min(1,l/4)}if(l>9)ap=Math.max(900,15000*Math.exp(-l/22))}
  let i=R()*L.length|0;if(L.length>1&&i===ultI[k])i=(i+1)%L.length;ultI[k]=i;const n=AC.createBufferSource(),g=AC.createGain(),t=(o.t||1)*rr(.965,1.035);n.buffer=SB;n.playbackRate.value=t;g.gain.value=v;let u=n.connect(g);if(ap||o.ap){const f=AC.createBiquadFilter();f.type='lowpass';f.frequency.value=o.ap?Math.min(o.ap,ap||2e4):ap;u=u.connect(f)}if(pan&&AC.createStereoPanner){const p=AC.createStereoPanner();p.pan.value=pan;u=u.connect(p)}u.connect(master);vivas++;n.onended=()=>vivas--;n.start(at,sonM+L[i][0],L[i][1]+.02)}
/* disparo de otro: cerca suena su arma; lejos llega el trueno apagado */
function tiroAj(z,k='rifle',v=.6){const l=hyp(z.x-P1.x,z.z-P1.z);if(l<22)suena(k,{x:z.x,z:z.z,v,al:13,min:.03});if(l>13)suena('lejos',{x:z.x,z:z.z,v:v*sst(13,26,l),al:34,min:.05})}
const SN={
  tiro(k){suena(k,{v:k==='escopeta'||k==='fran'?1:.86,pri:1});/* nada de casquillos: en ráfaga sonaban a cascabel (se quejó el dueño, 28 dic) */if(k==='fran')suena('cerrojo',{v:.5,d:.34,pri:1})},
  machete(){suena('machete',{v:.7})},golpe(){suena('cuerpo',{v:.9,pri:1});suena('queja',{v:P1&&P1.per&&P1.per.s==='m'?.35:.5,t:P1&&P1.per&&P1.per.s==='m'?1.75:1,min:.7})},
  gemido(z,v=.5){suena('gemido',{x:z.x,z:z.z,v,t:z.t==='bru'?.7:z.t==='gor'?.82:z.t==='cor'?1.18:1,min:.5})},ataca(z){suena('ataca',{x:z.x,z:z.z,v:.8,t:z.t==='bru'?.72:z.t==='gor'?.85:z.cuerpo||z.m&&z.m.o&&z.m.o.cuerpo?1.3:1,min:.22})},
  muere(z){if(z.saq)suena('queja',{x:z.x,z:z.z,v:.9,t:.8});else suena('muere',{x:z.x,z:z.z,v:z.animal?.5:.8,t:z.animal?1.7:z.t==='bru'?.7:1});suena('caer',{x:z.x,z:z.z,v:.6,d:.42,t:.9})},da(z){suena('cuerpo',{x:z.x,z:z.z,v:.8,al:16,min:.03})},pega(x,z){suena('polvo',{x,z,v:.55,al:12,min:.05})},
  toma(){suena('toma',{v:.7});suena('ropa',{v:.5,d:.05})},obra(){for(let i=0;i<3;i++)suena('madera',{v:.8,d:i*.17})},boom(x,z){suena('boom',{x,z,v:1,al:30,pri:1})},no(){suena('no',{v:.8})},alarma(){suena('alarma',{v:.9})},gana(){suena('campana',{v:.7});suena('campana',{v:.45,d:.22,t:1.5})},
  /* recargar: sale el cargador, entra el otro, se monta */
  quita(k){suena(k==='pistola'?'quitap':'quita',{v:.8});suena('ropa',{v:.35})},mete(k){suena(k==='pistola'?'metep':'mete',{v:1})},monta(k){suena(k==='pistola'?'montap':k==='fran'?'cerrojo':k==='escopeta'?'bomba':'monta',{v:.95})},cae(){suena('paso',{v:.35,t:.8,ap:1400})},vacio(){suena('vacio',{v:.9})},
  /* cambiar: roce de la correa al soltar y golpecito metálico al agarrar */
  cambia(k){suena('ropa',{v:.8});if(k==='pistola')suena('montap',{v:.5,d:.24});else{suena('segur',{v:.45,d:.30,ap:5000})}},mira(){suena('ropa',{v:.45,t:1.4})},
  paso(e,v,k){suena(k,e===P1?{v,t:rr(.94,1.06)}:{x:e.x,z:e.z,v,al:6})}};
const suelo=e=>{if(e.dentro)return'tabla';if(E0.mundo&&Math.max(Math.abs(e.x),Math.abs(e.z))>75)return E0.mundo.via(e.x,e.z)[0]<4.3?'paso':'hierba';if((e.base||0)>.12)return'paso';for(const[x,z,w,d]of E0.S.roads)if(Math.abs(e.x-x)<w/2&&Math.abs(e.z-z)<d/2)return'paso';return'hierba'};
/* un paso por cada pie que pisa, siguiendo la carrera de verdad */
function pisadas(e,vel,v){const f=e._f??e.fase??0,b=Math.floor((f%TAU)/PI);if(e.pisa===b)return;e.pisa=b;if(vel<.6||e.y>.05)return;if(e.nada)return suena('polvo',{v:.2,ap:900});if(e.ac>.5)return suena('ropa',{v:.28,t:.8,min:.3});SN.paso(e,v*clamp(vel/6,.25,1)*(e.ag>.5?.5:1),suelo(e))}
