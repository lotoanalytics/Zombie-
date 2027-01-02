'use strict';
/* ===== 1a. GRÁFICOS: qué se dibuja y con cuánto detalle =====
   Pedido del dueño (29 dic 2026): un panel donde se ve todo y un mínimo hecho para teléfonos sencillos (Infinix Smart 7, PowerVR GE8300).
   Se guarda aparte de la partida, porque es de cada teléfono: calle-zombi-graficos. nivel -1 = automático.
   El automático es de tres pasos (pedido del dueño, 29 dic 2026): 1) por el nombre del chip supone un nivel; 2) la primera vez lo mide dibujando el campamento; 3) jugando lo sigue vigilando: baja si se queda corto y, al cambiar de lugar, prueba subir si le sobra. */
const NIVEL=[
  {n:'Mínimo',t:'Para teléfonos sencillos: luz simple, sin sombras y menos cosas a lo lejos.',tope:500,som:0,dis:0,gen:0,hie:0,bor:0,tex:0,efe:0,luz:3,cua:60},
  {n:'Bajo',t:'Con sombras y algo más de detalle.',tope:580,som:1,dis:1,gen:1,hie:1,bor:1,tex:1,efe:1,luz:4,cua:60},
  {n:'Medio',t:'Se ve todo a lo lejos y la gente con detalle.',tope:700,som:1,dis:2,gen:2,hie:2,bor:1,tex:1,efe:1,luz:4,cua:60},
  {n:'Alto',t:'Más nítido, más luces de noche y sombras más finas.',tope:900,som:1,dis:2,gen:3,hie:2,bor:1,tex:1,efe:1,luz:6,cua:60},
  {n:'Máximo',t:'Relieve en paredes y suelo, y brillos. Pide un chip muy fuerte.',tope:1440,som:1,dis:2,gen:3,hie:2,bor:1,tex:1,efe:1,luz:8,cua:60}];
const MAXN=NIVEL.length-1,mano=()=>matchMedia('(pointer:coarse)').matches;
const CLG='calle-zombi-graficos';let GF={v:5,nivel:-1,op:{},ver:0,fil:0,map:0,med:null,nit:.8};
try{const g=JSON.parse(localStorage.getItem(CLG)||'null');if(g){if(g.v===4){/* la medida de entrada salía distinta cada vez: se repite */g.v=5;g.med=null}if(g.v!==5){/* el motor cambió: todos vuelven a automático y se miden otra vez */g.v=5;g.nivel=-1;g.op={};g.med=null}GF=Object.assign(GF,g)}}catch(e){}
const guardaGra=()=>{try{localStorage.setItem(CLG,JSON.stringify(GF));return localStorage.getItem(CLG)!=null}catch(e){return false}};
/* GPU: nombre del chip que dibuja. RARA: los que pintaron mal los colores con los dibujadores completos */
let GPU='',RARA=false,GQ=null,NIV=2,SEG=false,SOM=1,COMP=null;
/* 1) lo que se supone por el chip. seguro: qué tanto se le cree (cuántos niveles puede corregir la medida) */
function nivelChip(g,m,mem){let r=2,seguro=1,a;const n=x=>+x[1];
  if(/SwiftShader|llvmpipe/i.test(g)){r=m?2:4;seguro=0}
  else if(/PowerVR/i.test(g))r=0;
  else if(a=g.match(/Adreno[^\d]*(\d{3})/)){const k=n(a);r=k<510||k===702?0:k<530?1:k<600?2:k<613?1:k<630?2:k<700?3:k<730?3:4}
  else if(a=g.match(/Mali-G(\d+)/)){const k=n(a);r=k===31||k===51?0:k===52?(/MC1\b/.test(g)?0:1):k===57||k===68||k===71||k===72?2:k<700?3:4}
  else if(/Mali-(T|\d)/.test(g)||/VideoCore|Vivante/i.test(g))r=0;
  else if(a=g.match(/Xclipse (\d+)/))r=n(a)<600?2:4;
  else if(/Immortalis/.test(g))r=4;
  else if(/Apple/.test(g))r=m?3:4;
  else if(!m){r=/Intel.*(HD|UHD) Graphics/i.test(g)?3:4}
  else seguro=2;
  if(m&&mem<=2)r=0;else if(m&&mem<=3)r=Math.min(r,1);return{r,seguro}}
const supone=()=>nivelChip(GPU,mano(),navigator.deviceMemory||8);
/* el nivel ideal de este teléfono: el medido o, si no se ha medido, el supuesto */
const ideal=()=>GF.med&&GF.med.g===GPU&&GF.med.n!=null?GF.med.n:supone().r,nivelDe=n=>n>=0?Math.min(n,MAXN):ideal(),opcDe=g=>{const q=Object.assign({},NIVEL[nivelDe(g.nivel)],g.op);if(q.ren){q.dis=Math.max(0,q.dis-1);q.gen=Math.max(0,q.gen-1);q.hie=Math.min(q.hie,1);q.efe=0;q.luz=Math.min(q.luz,3);q.tope*=.8}if(q.alta)q.tope=Math.min(1440,q.tope*1.3);return q};
/* clase de dibujadores: cambiar de clase pide volver a cargar */
const clase=n=>n===0||RARA||GF.mal===1?'s':n===MAXN?'f':'m';
function escogeGraficos(gl){try{const x=gl.getExtension('WEBGL_debug_renderer_info');GPU=String(gl.getParameter(x?x.UNMASKED_RENDERER_WEBGL:gl.RENDERER)||'').replace(/^ANGLE \(|, OpenGL.*$|\)$/g,'')}catch(e){}
  RARA=/PowerVR/i.test(GPU);NIV=nivelDe(GF.nivel);SEG=clase(NIV)==='s';aplicaGraficos();COMP={c:clase(NIV),bor:GQ.bor,tex:GQ.tex,som:SOM}}
function aplicaGraficos(){GQ=opcDe(GF);if(SEG)GQ.som=0;const a=SOM;SOM=GQ.som&&(!COMP||COMP.som)?1:0;if(COMP&&a&&!SOM)limpiaSombra()}
function limpiaSombra(){for(const k of['','2'])if(G['sh'+k]){gl.bindFramebuffer(gl.FRAMEBUFFER,G['sh'+k]);gl.clear(gl.DEPTH_BUFFER_BIT)}gl.bindFramebuffer(gl.FRAMEBUFFER,null);G.clave=''}
const bordeIni=()=>GF.op.bor??NIVEL[GF.nivel>=0?GF.nivel:GF.med&&GF.med.n!=null?GF.med.n:2].bor;
/* ¿hay algo guardado que solo entra al volver a cargar? */
const faltaCargar=()=>{const q=opcDe(GF);return clase(nivelDe(GF.nivel))!==COMP.c||q.bor!==COMP.bor||q.tex!==COMP.tex||!!(q.som&&!COMP.som&&COMP.c!=='s')};
/* pone lo guardado sin volver a cargar; lo que no se puede, queda para la próxima carga */
function poneGraficos(){const n=nivelDe(GF.nivel);if(clase(n)===COMP.c)NIV=n;aplicaGraficos();gk=GKN();if(typeof medida==='function')medida();G.clave=''}
/* cuánto se ve a lo lejos */
const LEJOS=()=>[.50,.74,1][GQ.dis],DET=()=>[1.45,1.15,1][GQ.dis];
/* sin textura HD las pinturas grandes entran a la mitad: gastan cuatro veces menos memoria */
const achica=async i=>{if(GQ.tex||i.width<900||!self.createImageBitmap)return i;try{return await createImageBitmap(i,{resizeWidth:i.width>>1,resizeHeight:i.height>>1,resizeQuality:'medium',premultiplyAlpha:'none',colorSpaceConversion:'none'})}catch(e){return i}};
/* filtros de color: [viveza, claridad, contraste, calor] */
const FILTRO=[['Clásico',[0,0,0,0]],['Brillante',[.10,.13,0,.01]],['Vivo',[.38,.02,.12,0]],['Fresco',[.06,.05,.02,-.06]]];

/* 2) la medida: dibuja el campamento como se ve jugando y espera a que el chip termine cada cuadro.
   REL: cuánto pesa cada nivel comparado con Medio. LUGAR: los sitios más cargados pesan más que el campamento */
const REL=[.42,.72,1,1.30,2.7],LUGAR=1.15;
function decide(ms,act,sup,seguro){const base=Math.max(.5,ms-1.5)*LUGAR/REL[act];let n=0;for(let i=0;i<=MAXN;i++)if(base*REL[i]<=(i===MAXN?11:14.5))n=i;return Math.max(0,Math.min(MAXN,Math.max(sup-seguro,Math.min(sup+seguro,n))))}
function cronometra(){const px=new Uint8Array(4),T=[],as=cv.width/cv.height;G.cielo=true;G.fov=.94;setSky(.42);for(let i=0;i<90;i++){const a=(i%4)*PI/2+.6,t=performance.now();cam([0,1.7,0],4.2,.16,a,.94,as);render(camp,i*.1);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);if(i>3)T.push(performance.now()-t);if(i>9&&performance.now()-cronometra.t0>1100)break}T.sort((a,b)=>a-b);/* al abrir, el teléfono está ocupado y con el chip dormido: valen los cuadros buenos, no el promedio */return T[T.length*.2|0]||16}
/* devuelve true si hay que volver a cargar con otros dibujadores */
function mideTelefono(){const{r,seguro}=supone();if(GF.med&&GF.med.g===GPU&&GF.med.n!=null||!seguro)return false;cronometra.t0=performance.now();let ms;try{ms=cronometra()}catch(e){return false}
  GF.med={g:GPU,ms:+ms.toFixed(1),n:0};/* si el chip se conoce, esta medida solo sirve para subir; para bajar manda lo que pase jugando (en su A71 dio 9.4 una vez y 26.9 otra) */{const n=decide(ms,NIV,r,seguro);GF.med.n=seguro===1?Math.max(r,n):n}GF.nit=.85;if(!guardaGra())return false;if(GF.nivel>=0)return false;
  let ya=0;try{ya=+sessionStorage.getItem('cz-med')||0;sessionStorage.setItem('cz-med','1')}catch(e){ya=1}
  if(!ya&&clase(GF.med.n)!==COMP.c)return true;poneGraficos();return false}

/* 3) jugando: primero cede la nitidez y, si no alcanza, baja un nivel. Si le sobra por un buen rato, sube uno al entrar a otro lugar; si no lo aguanta, no lo vuelve a intentar */
let calid=.85,topeN=1,msc=16,fps=0,sobra=0,HZ=60,hzL=[];
let ven=[],venT=0,malas=0,bien=0,otra=1,espera=5;
/* Se decide con 150 cuadros juntos y sin contar los peores: un tironcito suelto (llega gente, carga una pintura) no es un teléfono lento. En su A71 eso le bajaba los gráficos sin razón (29 dic 2026) */
function mideCuadro(re){msc=lerp(msc,re*1000,.04);fps=1000/msc;if(GQ.cua===30)return;if(espera>0){espera-=re;ven.length=venT=0;return}ven.push(re*1000);venT+=re;if(ven.length<150&&!(venT>2.4&&ven.length>=36))return;const nv=ven.length,du=venT;venT=0;ven.sort((a,b)=>a-b);let m=0;const nb=Math.floor(nv*.947);for(let i=0;i<nb;i++)m+=ven[i]/nb;ven=[];
  const pi=nitMin(),chip=!(MIDE.gpu>0&&MIDE.gpu<9);/* si al chip le sobra tiempo, bajar la nitidez no ayuda: lo que pesa es el cálculo */
  if(m>20.2){bien=sobra=0;if(++malas<2&&m<26)return;if(calid>pi+.01&&chip){topeN=calid-.05;/* cede de una vez lo que hace falta, en vez de poquito a poco */calid=Math.max(pi,Math.min(calid-.08,calid*Math.sqrt(17/m)));GF.nit=calid;medida()}else if(gk>GKN()*.6)gk-=.2;else if(m>21)bajaNivel()}
  else{malas=0;if(m>=18)return;const t=du;bien+=t;sobra+=t;if(gk<GKN()&&bien>15){bien=0;gk=Math.min(GKN(),gk+.2)}
    else if(calid<.995&&(calid<topeN-.01?bien>10:bien>30*otra)){/* la nitidez vuelve sola; si ya se probó y no aguantó, espera cada vez más */if(calid>=topeN-.01){topeN=1;otra*=2}bien=0;calid=Math.min(topeN,calid+.12);GF.nit=calid;medida()}}}
/* la nitidez más baja permitida: unas 430 líneas, sea cual sea el nivel */
const nitMin=()=>clamp((GQ.alta?560:430)/Math.min(GQ.tope,innerHeight*Math.min(devicePixelRatio||1,3)),.38,.9);
/* al escoger un nivel más pesado que el ideal, empieza con la nitidez que ese teléfono puede mover */
const nitIni=()=>clamp(.9*Math.sqrt(Math.min(1,REL[ideal()]/REL[NIV])),nitMin(),.9);
function bajaNivel(){if(GF.nivel>=0||NIV<=0)return;const n=NIV-1;GF.med=Object.assign({ms:0},GF.med,{g:GPU,n,tope:n,tt:Date.now()});calid=GF.nit=.85;topeN=1;guardaGra();
  if(clase(n)===COMP.c)poneGraficos();else{/* con estos dibujadores no se puede del todo: se aligera ya, y al abrir otra vez entra completo */NIV=n;const q=opcDe(GF);aplicaGraficos();q.som||(SOM=0,limpiaSombra());GQ.bor=COMP.bor;gk=GKN();medida()}
  aviso('Bajé los gráficos a '+NIVEL[n].n+' para que corra bien')}
function subeNivel(){if(GF.nivel>=0||sobra<75||calid<.97||NIV<1||NIV>=MAXN-1||NIV>=(GF.med&&GF.med.tope!=null&&Date.now()-(GF.med.tt||0)<72e6?GF.med.tope:MAXN-1)||SEG)return;sobra=0;const n=NIV+1;GF.med=Object.assign({ms:0},GF.med,{g:GPU,n});calid=GF.nit=.8;topeN=1;guardaGra();poneGraficos()}
/* cuánto tarda cada parte de un cuadro, en milésimas: cálculo del teléfono, chip de gráficos y piezas mandadas */
const MIDE={cpu:0,gpu:0,ext:null,q:null,n:0,
  ini(){if(MIDE.ext===null)MIDE.ext=gl.getExtension('EXT_disjoint_timer_query_webgl2')||false;if(!MIDE.ext||MIDE.q||++MIDE.n%12)return;MIDE.q=gl.createQuery();MIDE.ab=1;gl.beginQuery(MIDE.ext.TIME_ELAPSED_EXT,MIDE.q)},
  fin(){if(MIDE.ab){gl.endQuery(MIDE.ext.TIME_ELAPSED_EXT);MIDE.ab=0;return}if(MIDE.q&&gl.getQueryParameter(MIDE.q,gl.QUERY_RESULT_AVAILABLE)){if(!gl.getParameter(MIDE.ext.GPU_DISJOINT_EXT)){const v=gl.getQueryParameter(MIDE.q,gl.QUERY_RESULT)/1e6;if(v>0&&v<200)MIDE.gpu=MIDE.gpu?lerp(MIDE.gpu,v,.2):v}gl.deleteQuery(MIDE.q);MIDE.q=null}}};
