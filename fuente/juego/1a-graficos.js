'use strict';
/* ===== 1a. GRÁFICOS: qué se dibuja y con cuánto detalle =====
   Pedido del dueño (29 dic 2026): un panel donde se ve todo y un mínimo hecho para teléfonos sencillos (Infinix Smart 7, PowerVR GE8300).
   Se guarda aparte de la partida, porque es de cada teléfono: calle-zombi-graficos. nivel -1 = automático. */
const NIVEL=[
  {n:'Mínimo',t:'Para teléfonos sencillos: sin sombras, menos cosas y luz simple. Lo primero es que corra bien.',som:0,res:70,dis:0,gen:0,hie:0,bor:0,luz:3,cua:60},
  {n:'Bajo',t:'Con sombras y algo más de detalle.',som:1,res:85,dis:1,gen:1,hie:1,bor:1,luz:4,cua:60},
  {n:'Medio',t:'El balance para un teléfono como el Galaxy A71.',som:1,res:100,dis:2,gen:2,hie:2,bor:1,luz:4,cua:60},
  {n:'Alto',t:'Todo al máximo. Solo para teléfonos potentes y computadoras.',som:2,res:100,dis:2,gen:3,hie:2,bor:1,luz:8,cua:60}];
const CLG='calle-zombi-graficos';let GF={nivel:-1,op:{},ver:0};
try{const g=JSON.parse(localStorage.getItem(CLG)||'null');if(g)GF=Object.assign(GF,g);else{const s=JSON.parse(localStorage.getItem('calle-zombi-rd-1')||'null');if(s&&s.gra===1)GF.nivel=3}}catch(e){}
const guardaGra=()=>{try{localStorage.setItem(CLG,JSON.stringify(GF))}catch(e){}};
/* GPU: nombre del chip que dibuja. FLOJA: chips que no pueden con las sombras; RARA: los que pintaron mal los colores con los dibujadores completos */
let GPU='',FLOJA=false,RARA=false,GQ=null,NIV=2,SEG=false,SOM=1;
function escogeGraficos(gl){try{const x=gl.getExtension('WEBGL_debug_renderer_info');GPU=String(gl.getParameter(x?x.UNMASKED_RENDERER_WEBGL:gl.RENDERER)||'').replace(/^ANGLE \(|, OpenGL.*$|\)$/g,'')}catch(e){}
  const mano=matchMedia('(pointer:coarse)').matches,mem=navigator.deviceMemory||8;
  RARA=/PowerVR/i.test(GPU);GF.flo=FLOJA=RARA||/Mali-(4\d\d|T\d|G31|G51|G52 MC1)|Adreno \(TM\) ([34]\d\d|50\d)|VideoCore|Vivante/i.test(GPU)||mano&&mem<=2;
  NIV=GF.nivel>=0?GF.nivel:FLOJA?0:mano?2:3;aplicaGraficos();SEG=NIV===0||RARA||GF.mal===1;if(SEG)GQ.som=0;SOM=GQ.som}
function aplicaGraficos(){GQ=Object.assign({},NIVEL[NIV],GF.op);if(SEG)GQ.som=0}
/* cuánto se ve a lo lejos */
const LEJOS=()=>[.50,.74,1][GQ.dis],DET=()=>[1.9,1.3,1][GQ.dis];
/* en los teléfonos sencillos las pinturas grandes entran a la mitad: gastan cuatro veces menos memoria */
const achica=async i=>{if(!SEG||i.width<900||!self.createImageBitmap)return i;try{return await createImageBitmap(i,{resizeWidth:i.width>>1,resizeHeight:i.height>>1,resizeQuality:'medium',premultiplyAlpha:'none',colorSpaceConversion:'none'})}catch(e){return i}};
/* ----- el panel -----  Cada opción: [clave, nombre, explicación, [[valor, texto]...]] */
const OPG=[['som','Sombras','Es lo que más pesa',[[0,'No'],[1,'Sí']]],['res','Nitidez','Menos nitidez, más rápido',[[55,'Baja'],[70,'Media'],[85,'Buena'],[100,'Auto']]],['dis','Hasta dónde se ve','',[[0,'Cerca'],[1,'Media'],[2,'Lejos']]],['gen','Detalle de la gente','',[[0,'Sencillo'],[1,'Medio'],[2,'Alto']]],['hie','Hierba','',[[0,'No'],[1,'Poca'],[2,'Toda']]],['bor','Bordes suaves','Quita los escaloncitos',[[0,'No'],[1,'Sí']]],['cua','Cuadros por segundo','30 gasta menos batería',[[30,'30'],[60,'60']]]];
let bG=null;
const nivelDe=n=>n>=0?n:FLOJA?0:matchMedia('(pointer:coarse)').matches?2:3,opcDe=g=>Object.assign({},NIVEL[nivelDe(g.nivel)],g.op);
function abrirGraficos(nuevo=1){if(nuevo)bG={nivel:GF.nivel,op:Object.assign({},GF.op),ver:GF.ver};const q=opcDe(bG),n=nivelDe(bG.nivel),seg=n===0||RARA||GF.mal===1,sube=$('vent').hidden?0:$('vC').parentElement.scrollTop;
  const bt=(at,on,t)=>`<button ${at} class="${on?'on':''}">${t}</button>`;
  ventana('Gráficos',`<div class="graf"><div class="gniv">${bt('data-gn="-1"',bG.nivel<0,'Automático')}${NIVEL.map((v,i)=>bt(`data-gn="${i}"`,bG.nivel===i,v.n)).join('')}</div><p class="nota">${bG.nivel<0?`El juego escogió <b>${NIVEL[n].n}</b> para este teléfono. `:''}${NIVEL[n].t}</p>
${OPG.map(([k,t,x,o])=>{const no=k==='som'&&seg,v=no?0:k==='gen'?Math.min(2,q[k]):k==='som'?Math.min(1,q[k]):q[k];return`<div class="gop"><div><b>${t}</b>${no?'<small>En este nivel van apagadas</small>':x?`<small>${x}</small>`:''}</div><div class="gbt">${no?'<button disabled>No</button>':o.map(([a,b])=>bt(`data-gk="${k}" data-gv="${a}"`,v===a,b)).join('')}</div></div>`}).join('')}
<div class="gop"><div><b>Mostrar la velocidad</b><small>Ahora: ${Math.round(fps)} cuadros por segundo</small></div><div class="gbt">${bt('data-gk="ver" data-gv="0"',!bG.ver,'No')}${bt('data-gk="ver" data-gv="1"',!!bG.ver,'Sí')}</div></div>
<button data-ga="1" class="gran gya">Guardar cambios</button><p class="nota gtel">Este teléfono: ${GPU||'chip desconocido'}, ${cv.width}×${cv.height}.${SEG?' Dibujo sencillo.':''} Prueba de color: ${PRUEBA||'no se hizo'}.</p></div>`);$('vX').textContent='Volver sin guardar';$('vX').style.background='var(--p2)';$('vC').parentElement.scrollTop=sube}
function botonGraficos(d){if(d.gn!=null){bG.nivel=+d.gn;bG.op={};abrirGraficos(0);return true}
  if(d.gk){if(d.gk==='ver')bG.ver=+d.gv;else{const b=NIVEL[nivelDe(bG.nivel)][d.gk],v=+d.gv;if(b===v||d.gk==='som'&&v&&b)delete bG.op[d.gk];else bG.op[d.gk]=v}abrirGraficos(0);return true}
  if(d.ga){const a=opcDe(GF),n0=nivelDe(GF.nivel);GF.nivel=bG.nivel;GF.op=bG.op;GF.ver=bG.ver;guardaGra();const b=opcDe(GF),n1=nivelDe(GF.nivel),otra=n0!==n1&&(n0===0||n1===0||n0===3||n1===3)||!a.som!==!b.som&&!SEG||a.bor!==b.bor;
    if(otra){guardar(1);$('vT').textContent='Aplicando…';setTimeout(()=>location.reload(),300);return true}
    NIV=n1;aplicaGraficos();gk=GKN();calid=GQ.res===100?clamp(+(S.nit||.79),.53,1):calid;medida();G.clave='';marcaVel();$('vent').hidden=true;aviso('Gráficos guardados');return true}
  return false}
/* contador de cuadros en una esquina */
let elVel=null;function marcaVel(){if(!GF.ver){if(elVel){elVel.remove();elVel=null}return}if(!elVel){elVel=document.createElement('div');elVel.id='vel';document.body.append(elVel)}elVel.textContent=Math.round(fps)+' cps'}
