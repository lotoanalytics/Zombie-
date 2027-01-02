/* ===== 4j. FAENAS: en el campamento nadie anda regado. Cada persona tiene su puesto al lado de lo suyo, su herramienta y su trabajo =====
   puesto: [x,z,giro] medido desde la construcción (frente hacia +z, en la medida del plano). fa: lo que hace. kit: lo que tiene delante (en metros, delante = +z).
   Si ese sitio está ocupado por otra cosa, ponPuestos() busca otro alrededor de la misma construcción. */
const KIT={ // f: dónde estorba el kit [z, radio]
  siembra:{f:[1,.1],m(B){B.box(0,0,1.05,1.5,.14,1,'#5a412b',L.tierra,{j:.03});for(let i=0;i<4;i++)for(const z of[.85,1.3]){const x=-.55+i*.36;for(let k=0;k<3;k++){const a=k*2.1+i;B.beam([x,.13,z],[x+Math.cos(a)*.13,.33,z+Math.sin(a)*.13],.07,i%2?'#5f8f3a':'#78a044',L.hoja,{t2:.02})}}B.sph(1.05,.2,.5,.26,C.saco,L.tela,{sy:.9,n:8,m:6});B.cyl(1.05,.36,.5,.11,.12,8,C.saco,L.tela)}},
  muro:{f:[.95,.55],m(B){for(let f=0;f<4;f++)for(let i=0;i<4;i++){if(f===3&&i>1)continue;B.box(-.72+i*.44+(f%2?.2:0),f*.24,.98,.42,.22,.26,'#b3aea2',L.hormigon,{j:.04})}B.cyl(.85,0,.35,.19,.3,10,'#3f4a4d',L.chapa,{rt:.23});B.cyl(.85,.26,.35,.20,.03,10,'#9d988c',L.hormigon);for(let i=0;i<3;i++)B.box(-1,i*.23,.3,.42,.22,.26,'#b3aea2',L.hormigon,{ry:i*.2})}},
  burro:{f:[.85,.5],m(B){for(const k of[-1,1])for(const s of[-1,1])B.beam([k*.55,0,.85+s*.3],[k*.45,.86,.85+s*.05],.08,C.madO,L.madera);B.box(0,.84,.85,1.5,.09,.14,C.mad,L.madera);B.box(.1,.93,.85,1.9,.06,.34,'#c49a63',L.madera);for(let i=0;i<4;i++)B.box(1.25,.02+i*.07,.4,.3,.06,1.5,i%2?C.mad:'#b58d5c',L.madera,{ry:.05*i})}},
  curas:{f:[.9,.55],m(B){B.box(0,.92,.9,1.6,.06,.7,'#e3e0d6',L.tela);for(const a of[-.7,.7])for(const b of[.62,1.18])B.box(a,0,b,.06,.92,.06,'#8d9294',L.chapa);B.box(-.45,.98,1,.46,.28,.3,'#eceadf');B.box(-.45,1.08,.84,.18,.06,.01,'#c0392b');B.box(-.45,1.02,.84,.06,.18,.012,'#c0392b');for(let i=0;i<4;i++)B.cyl(.1+i*.15,.98,1.08,.045,.17,8,['#d6d0c0','#7fb0c0','#c9a03a','#8c3b2e'][i],L.vidrio);B.box(.4,.98,.76,.34,.05,.2,'#cfd6d6',L.tela)}},
  llaves:{f:null,m(B){B.box(.75,0,.1,.56,.26,.3,C.rojo,L.chapa);B.box(.75,.26,.1,.5,.03,.05,C.osc);B.cyl(-.8,0,.2,.2,.05,10,C.osc,L.chapa)}},
  motor:{f:[.95,.5],m(B){for(const k of[-1,1])B.box(k*.45,0,.95,.08,.72,.7,'#6b6e6a',L.chapa);B.box(0,.72,.95,1.1,.06,.75,C.osc,L.chapa);B.box(0,.78,.95,.66,.34,.46,'#7d837f',L.chapa);for(let i=0;i<4;i++)B.cyl(-.24+i*.16,1.12,.95,.05,.1,8,'#c9ccc8',L.chapa);B.cyl(.36,.94,.95,.13,.07,12,C.negro,0,{ax:'x'});B.box(.75,0,.1,.56,.26,.3,C.rojo,L.chapa)}},
  olla:{f:[.95,.5],m(B){for(let i=0;i<7;i++){const a=i/7*TAU;B.sph(Math.cos(a)*.42,.1,.95+Math.sin(a)*.42,.17,C.horO,L.hormigon,{n:6,m:4,sy:.9})}for(let i=0;i<4;i++){const a=i/4*TAU+.4;B.beam([Math.cos(a)*.34,.05,.95+Math.sin(a)*.34],[0,.3,.95],.1,'#3a2a1e',L.hoja)}B.sph(0,.22,.95,.2,'#ff8a2a',0,{ex:1,n:7,m:5,sy:.9});B.cyl(0,.42,.95,.34,.44,14,'#3b3e40',L.chapa,{rt:.38});B.cyl(0,.80,.95,.35,.03,14,'#b06a32');for(const k of[-1,1])B.box(k*.42,.72,.95,.1,.05,.14,C.osc);B.box(1,0,.7,.7,.75,.6,C.mad,L.madera);B.cyl(.9,.75,.6,.13,.06,9,C.blanco);B.sph(1.15,.82,.75,.08,'#d2402a');B.sph(1.05,.82,.85,.07,'#e0b24a')}},
  yunque:{f:[.85,.45],m(B){B.cyl(0,0,.85,.27,.62,10,C.madO,L.hoja,{top:'#b08a5a',tl:L.madera});B.box(0,.62,.85,.34,.1,.24,'#4a4d4e',L.chapa);B.box(0,.72,.85,.2,.1,.16,'#4a4d4e',L.chapa);B.box(0,.82,.85,.62,.13,.24,'#5b5f60',L.chapa);B.box(.38,.86,.85,.2,.07,.13,'#5b5f60',L.chapa);B.box(.02,.95,.85,.5,.035,.07,'#ff7a2a',0,{ex:1});B.cyl(-.85,0,.5,.24,.46,10,'#3f4a4d',L.chapa);B.cyl(-.85,.44,.5,.21,.02,10,'#54727c')}},
  radio:{f:[.9,.55],m(B){B.box(0,.92,.9,1.5,.06,.7,C.mad,L.madera);for(const a of[-.65,.65])for(const b of[.62,1.18])B.box(a,0,b,.07,.92,.07,C.madO,L.madera);B.box(-.1,.98,1,.7,.4,.34,'#4d5a4a',L.chapa);B.box(-.25,1.16,.825,.26,.14,.01,'#ffd27a',0,{ex:2});for(let i=0;i<3;i++)B.cyl(.02+i*.1,1.06,.82,.035,.03,8,C.negro,0,{ax:'z'});B.cyl(.2,1.38,1.05,.012,.7,5,'#c9c9c2',L.chapa);B.box(.5,.98,.85,.26,.03,.34,'#e7e2d2');B.cyl(-.6,.98,.85,.05,.1,8,'#a23a2c')}},
  tablero:{f:[.85,.35],m(B){B.box(0,0,.95,.14,.7,.1,'#6b6e6a',L.chapa);B.box(0,.66,.95,.72,.9,.22,'#8d9294',L.chapa);B.box(0,.72,.835,.6,.78,.01,C.osc);for(let i=0;i<4;i++)for(const k of[-.13,.13])B.box(k,.8+i*.15,.825,.16,.07,.03,i%2?'#1c1d1c':'#3b4a52');B.box(0,1.42,.825,.06,.06,.02,'#6dff7a',0,{ex:2});B.push(.37,.66,.84,-1.9);B.box(.34,0,0,.68,.9,.03,'#9aa0a1',L.chapa);B.pop();B.beam([-.2,.7,.84],[-.55,.03,.5],.03,C.rojo);B.beam([-.12,.7,.84],[-.3,.03,.35],.03,C.negro)}},
  mapa:{f:[.95,.6],m(B){B.box(0,.90,.95,1.7,.06,.85,C.mad,L.madera);for(const a of[-.75,.75])for(const b of[.6,1.3])B.box(a,0,b,.08,.9,.08,C.madO,L.madera);B.box(0,.96,.95,1.3,.012,.66,'#d9cfa8');for(let i=0;i<5;i++)B.box(-.45+i*.22,.973,.8+(i%3)*.14,.14,.004,.1,i%2?'#8a9a62':'#b58d5c');B.cyl(.45,.97,1.1,.03,.09,6,C.rojo);B.cyl(-.2,.97,1.05,.03,.09,6,C.rojo)}},
  cubos:{f:[.9,.4],m(B){K.barril(B,0,.95,'#2f68a0');B.cyl(0,.93,.95,.3,.02,12,'#6fa3b8',L.vidrio);for(const k of[-1,1]){B.cyl(k*.7,0,.5,.15,.32,10,'#8d9294',L.chapa,{rt:.19});B.cyl(k*.7,.28,.5,.17,.015,10,'#6fa3b8',L.vidrio)}}},
  lena:{f:[.9,.4],m(B){B.cyl(0,0,.9,.3,.5,10,C.madO,L.hoja,{top:'#b08a5a',tl:L.madera});B.cyl(0,.5,.9,.1,.34,8,C.mad,L.hoja,{top:'#c39c69',tl:L.madera});for(let i=0;i<7;i++)B.beam([-1+(i%4)*.18,.08+(i>3?.16:0),.2],[-1+(i%4)*.18,.08+(i>3?.16:0),.9],.15,i%2?C.mad:C.madO,L.hoja);for(let i=0;i<3;i++)B.beam([.5+i*.16,.05,.5+i*.2],[.9+i*.1,.05,.75+i*.2],.11,C.mad,L.madera)}},
  cajas:{f:[1.05,.55],m(B){K.caja(B,-.35,0,1.1,.75,.1);K.caja(B,.45,0,1.05,.7,-.15);K.caja(B,-.05,.6,1.1,.6,.3)}},
  matas:{f:[1,.35],m(B){for(let i=0;i<4;i++){const x=-.6+i*.4;B.cyl(x,0,1,.15,.26,9,'#a8623f',L.hormigon,{rt:.19});V.mata(B,x,1,.5,i%2?'#5f8439':'#78a044')}}},
  viveres:{f:[.9,.55],m(B){B.box(0,.92,.9,1.5,.06,.65,C.mad,L.madera);for(const a of[-.65,.65])for(const b of[.66,1.14])B.box(a,0,b,.07,.92,.07,C.madO,L.madera);for(let i=0;i<4;i++)B.sph(-.5+i*.12,1.04,1.02,.08,i%2?'#8f6a3c':'#a57a48',0,{sy:.8,n:7,m:5});B.cyl(.45,.98,.95,.2,.14,11,'#8d9294',L.chapa,{rt:.25});for(let i=0;i<3;i++)B.sph(.38+i*.08,1.13,.95,.06,'#e7d9a8');B.box(0,.98,.72,.4,.02,.22,'#c49a63',L.madera)}}
};
const kitM={},kitDe=k=>{if(!kitM[k]){const B=new MB();B.rnd=RNG(k.length*17+3);const f=FINO;FINO=1;KIT[k].m(B);FINO=f;kitM[k]=mesh(B)}return kitM[k]};
/* herramientas: la mano agarra en el origen y la pieza sigue hacia +z */
const HER={
  azada(B){B.beam([0,0,-.35],[0,0,.78],.035,C.mad,L.madera);B.box(0,-.2,.76,.17,.22,.025,'#7d837f',L.chapa)},
  hacha(B){B.beam([0,0,-.25],[0,0,.5],.035,C.mad,L.madera);B.box(0,-.13,.46,.035,.2,.11,'#8b9092',L.chapa)},
  martillo(B){B.beam([0,0,-.08],[0,0,.27],.03,C.mad,L.madera);B.box(0,-.09,.28,.07,.17,.07,'#55595a',L.chapa)},
  tenaza(B){for(const k of[-1,1])B.beam([k*.03,0,-.1],[-k*.02,0,.34],.02,C.osc,L.chapa)},
  serrucho(B){B.box(0,-.05,0,.03,.11,.11,C.madO,L.madera);B.box(0,-.05,.3,.008,.10,.5,'#c5c8c6',L.chapa)},
  llave(B){B.box(0,-.015,.06,.03,.03,.26,'#b5babb',L.chapa);B.box(0,-.04,.20,.03,.08,.05,'#b5babb',L.chapa)},
  cucharon(B){B.beam([0,0,-.1],[0,0,.46],.022,C.mad,L.madera);B.sph(0,0,.48,.05,C.madO,L.madera,{n:7,m:5})},
  paleta(B){B.beam([0,0,-.05],[0,0,.08],.03,C.mad,L.madera);B.box(0,-.01,.19,.1,.012,.18,'#b5babb',L.chapa)},
  tabla(B){B.box(0,-.01,.10,.25,.014,.34,'#8f6a3c',L.madera);B.box(0,.006,.10,.21,.006,.28,'#f0ece0');B.box(0,.01,.25,.08,.02,.03,'#8d9294',L.chapa)},
  lapiz(B){B.beam([0,0,-.05],[0,0,.08],.007,'#c9a03a')},
  largavista(B){for(const k of[-1,1]){B.cyl(k*.045,0,-.02,.034,.13,9,C.negro,0,{ax:'z'});B.cyl(k*.045,0,.10,.042,.05,9,C.osc,0,{ax:'z'})}B.box(0,-.01,.02,.05,.025,.05,C.osc)},
  regadera(B){B.cyl(0,-.30,.06,.11,.22,10,'#4f7f8c',L.chapa);B.beam([0,-.24,.16],[0,-.06,.42],.035,'#4f7f8c',L.chapa);B.beam([0,0,-.05],[0,0,.16],.022,'#4f7f8c',L.chapa);B.beam([0,0,.13],[0,-.1,.14],.022,'#4f7f8c',L.chapa)},
  cuchillo(B){B.beam([0,0,-.05],[0,0,.05],.025,C.madO,L.madera);B.box(0,-.012,.13,.006,.03,.16,'#c5c8c6',L.chapa)}
};
const herM={},herDe=k=>{if(!herM[k]){const B=new MB(),f=FINO;FINO=2;HER[k](B);FINO=f;herM[k]=mesh(B)}return herM[k]};
/* quién trabaja dónde */
const FAENA={
  chelo:{b:'huerto',p:[-1.2,3.75,PI/2],fa:'cava',kit:'siembra',her:['azada']},
  mona:{b:'almacen',p:[3.75,1.2,PI/2],fa:'pega',kit:'muro',her:['paleta']},
  yunior:{b:'aserradero',p:[.2,2.75,PI/2],fa:'sierra',kit:'burro',her:['serrucho']},
  nairobi:{b:'torre',p:[-.4,2.7,0],fa:'vigila',her:['largavista']},
  dra:{b:'enfermeria',p:[-.1,2.85,0],fa:'apunta',kit:'curas',her:['lapiz','tabla']},
  tuerca:{b:'taller',p:[-.62,3.12,PI+.25],fa:'motor',kit:'llaves',her:['llave'],otro:'motor'},
  fella:{b:'cocina',p:[-.9,2.75,0],fa:'mueve',kit:'olla',her:['cucharon']},
  braulio:{b:'armeria',p:[.2,3.1,PI/2],fa:'forja',kit:'yunque',her:['martillo','tenaza']},
  kiara:{b:'radio',p:[0,2.45,0],fa:'oye',kit:'radio',her:[]},
  polanco:{b:'generador',p:[-.6,2.7,PI/2],fa:'motor',kit:'tablero',her:['llave'],alta:1},
  omar:{b:'helipuerto',p:[1.2,4.1,PI-.3],fa:'apunta',her:['lapiz','tabla']},
  lucia:{b:'comando',p:[-2.6,4.2,0],fa:'mapa',kit:'mapa',her:[]}
};
/* los demás vecinos: también con nombre, oficio y puesto. w = si manda el cuerpo de mujer */
const VECINOS=[
  {n:'Ñoño Reyes',o:'Portero',porton:0,ar:1,d:'Por aquí no pasa nadie sin que yo lo vea. Ni tú, así que saluda.'},
  {n:'Yudelka Mota',w:1,o:'Aguatera',b:'agua',p:[.4,2.6,PI/2],fa:'moja',kit:'cubos',her:[],d:'Cada cubo cuenta. El agua se cuida más que las balas.'},
  {n:'Papo Ventura',o:'Leñador',b:'fogata',p:[2.6,1.2,0],fa:'hacha',kit:'lena',her:['hacha'],d:'Mientras haya leña, hay café. Y mientras haya café, hay campamento.'},
  {n:'Carmen Pichardo',w:1,o:'Encargada del inventario',b:'almacen',p:[-3.75,1,-PI/2],alt:'cuartel',fa:'apunta',kit:'cajas',her:['lapiz','tabla'],d:'Si no está apuntado, no existe. ¿Qué te llevaste?'},
  {n:'Moreno Cruz',o:'Portero',porton:1,ar:1,d:'De noche los oigo arañar la chapa. Uno se acostumbra, pero no mucho.'},
  {n:'Milagros Peña',w:1,o:'Jardinera',b:'huerto',p:[2.4,3.7,0],fa:'riega',kit:'matas',her:['regadera'],d:'Don Chelo siembra y yo riego. Así comemos todos.'},
  {n:'Sargento Lora',o:'Guardia del cuartel',b:'cuartel',p:[1.2,3.2,0],ar:1,d:'Las camas están contadas y las balas también. Todo en orden.'},
  {n:'Altagracia Mejía',w:1,o:'Ayudante de cocina',b:'cocina',p:[2.75,1,PI/2],alt:'comando',fa:'pela',kit:'viveres',her:['cuchillo'],d:'Doña Fella no suelta la receta, pero yo ya la tengo casi completa.'},
  {n:'Frank Duarte',o:'Portero',porton:2,ar:1,d:'Hoy está tranquilo. No me gusta cuando está tranquilo.'}
];
/* pone a cada quien en su sitio y su kit delante. Se repite cuando se mueve, se construye o se mejora algo */
function ponPuestos(){const E=camp,L=npc.filter(n=>n.pu);if(!L.length)return;E.items=E.items.filter(i=>!i.kit);E.col=E.col.filter(c=>!c.kit);const H=E.caballo,ya=[];
  const libre=(x,z,r,b)=>Math.max(Math.abs(x),Math.abs(z))<23.1&&Math.abs(x)>2.9+r*.5&&Math.abs(z)>2.9+r*.5&&!E.col.some(c=>c.ed&&c.ed===b?0:c.r?hyp(x-c.x,z-c.z)<c.r+r:Math.abs(x-c.x)<c.hx+r+.2&&Math.abs(z-c.z)<c.hz+r+.2)&&!S.b.some(q=>{if(q===b||q.t==='jeep')return 0;const[w,d]=huella(q);return Math.abs(x-q.x)<w/2+r-.1&&Math.abs(z-q.z)<d/2+r-.1})&&!(H&&hyp(x-H.x,z-H.z)<2.2+r)&&!(E.jeep&&hyp(x-E.jeep.x,z-E.jeep.z)<3+r)&&!ya.some(q=>hyp(x-q[0],z-q[1])<q[2]+r);
  mapaChoque(E);flujo(0,20);/* solo sirve el sitio al que se llega caminando desde el portón */const llega=(x,z)=>alcanza(x,z)&&!tapado(E,x,z,0);
  for(const n of L){const f=n.pu;let b=f.b&&S.b.find(q=>q.t===f.b),P=null,kit=f.kit;
    if(f.porton!=null){const k=f.porton,a=[[0,1],[0,-1],[1,0]][k],ry=Math.atan2(a[0],a[1]),op=[];for(const m of[2.4,3.4,4.6])for(const l of[3.4,-3.4,4.4,-4.4,2.2,-2.2])op.push([a[0]*(MUR-m)+(a[1]?l:0),a[1]*(MUR-m)+(a[0]?l:0),ry]);P=op.find(p=>!E.col.some(c=>!c.gate&&(c.r?hyp(p[0]-c.x,p[1]-c.z)<c.r+.5:Math.abs(p[0]-c.x)<c.hx+.5&&Math.abs(p[1]-c.z)<c.hz+.5))&&llega(p[0]-a[0],p[1]-a[1]))||op[4]}
    else{if(!b)b=f.alt&&S.b.find(q=>q.t===f.alt)||S.b.find(q=>q.t==='comando')||{x:-8,z:-8,r:0,t:'comando'};const suyo=b.t===f.b,q=b.r*PI/2,s=Math.sin(q),c=Math.cos(q),K0=kit&&KIT[kit].f,W=(x,z,g)=>[b.x+x*c+z*s,b.z-x*s+z*c,g+q];
      const va=(p,kf)=>{const sn=Math.sin(p[2]),cs=Math.cos(p[2]);if(!libre(p[0],p[1],.35,b))return 0;if(kf&&!libre(p[0]+sn*kf[0],p[1]+cs*kf[0],kf[1],b))return 0;/* y que quede por dónde llegar a hablarle */return[[-1.1,0],[0,1.1],[0,-1.1],[1.5,0]].some(([d,l])=>{const x=p[0]+sn*d+cs*l,z=p[1]+cs*d-sn*l;return libre(x,z,.42,null)&&llega(x,z)})};
      if(suyo&&f.p){const esc=BD[b.t].deco?1:EB,p=W(f.p[0]*esc,f.p[1]*esc,f.p[2]);if(va(p,K0))P=p}
      if(!P){if(f.otro)kit=f.otro;const kf=kit&&KIT[kit].f,w=BD[b.t].w/2,d=BD[b.t].d/2;
        bus:for(const m of[.75,1.3,2,2.9,4,5.5,7.5])for(const g of[0,PI/2,-PI/2,PI])for(const u of[0,-.5,.5,-.9,.9])for(const v of[PI/2,0,-PI/2]){const h=Math.abs(Math.cos(g))>.5?d:w,l=Math.abs(Math.cos(g))>.5?w:d,sg=Math.sin(g),cg=Math.cos(g),p=W(sg*(h+m)+cg*u*l,cg*(h+m)-sg*u*l,g+v);if(va(p,kf)){P=p;break bus}}}
      /* base muy llena: el hueco libre más cercano, con su kit si cabe */if(!P)otra:for(const k0 of[kit&&KIT[kit].f,null])for(let m=3;m<30;m+=.8)for(let a=0;a<TAU;a+=Math.min(.6,.9/m)){const p=[b.x+Math.sin(a)*m,b.z+Math.cos(a)*m,a];if(va(p,k0)){P=p;if(!k0)kit=null;break otra}}
      if(!P){P=[0,20,0];kit=null}}
    n.x=P[0];n.z=P[1];n.ry=n.ry0=P[2];n.vel=0;n.pry=null;n.ed=f.b&&b&&b.t===f.b?b:null;ya.push([P[0],P[1],1.05]);
    if(kit&&KIT[kit]){const k=KIT[kit].f,sn=Math.sin(P[2]),cs=Math.cos(P[2]);E.items.push({m:kitDe(kit),x:P[0],z:P[1],ry:P[2],kit:1});if(k){ya.push([P[0]+sn*k[0],P[1]+cs*k[0],k[1]+.2]);if(k[1]>.2)redondo(E,P[0]+sn*k[0],P[1]+cs*k[0],k[1],{kit:1})}}}
  /* si entre tantos kits alguien quedó encerrado, los kits de ese lado dejan de estorbar; y si aun así no se llega, se pasa al hueco más cercano que sí tenga paso */
  const pasa=n=>{for(let a=0;a<TAU;a+=.4)for(const d of[1.2,1.8])if(llega(n.x+Math.sin(a)*d,n.z+Math.cos(a)*d))return 1;return 0},rehace=()=>{mapaChoque(E);flujo(0,20)};rehace();
  for(const n of L)if(!pasa(n)){E.col=E.col.filter(c=>!c.kit||hyp(c.x-n.x,c.z-n.z)>7);rehace();if(pasa(n))continue;
    busca:for(let m=1;m<30;m+=.6)for(let a=0;a<TAU;a+=Math.min(.6,.8/m)){const x=n.x+Math.sin(a)*m,z=n.z+Math.cos(a)*m;if(llega(x,z)&&libre(x,z,.35,null)&&!L.some(q=>q!==n&&hyp(q.x-x,q.z-z)<1.6)){const k=E.items.find(i=>i.kit&&i.x===n.x&&i.z===n.z);if(k){k.x=x;k.z=z}n.x=x;n.z=z;break busca}}}
  mapaChoque(E);G.ord=null;G.clave=''}
/* trabaja; si uno se le acerca, para, se voltea y lo atiende */
function enPuesto(n,dt){const p=P1,l=hyp(p.x-n.x,p.z-n.z),ve=l<(n.ve?3.3:2.7)&&p.muerto==null&&!hordaOn;n.ve=ve;n.vel=0;n.vr=0;n.tk=lerp(n.tk??1,ve?0:1,1-Math.exp(-dt*6));const a=ve?Math.atan2(p.x-n.x,p.z-n.z):n.ry0;n.ry+=angD(n.ry,a)*(1-Math.exp(-dt*(ve?5:3.2)));
  const q=tiempo*.35+n.off;n.cab=lerp(n.cab||0,n.pu.fa?0:ve?0:Math.sin(q)*.8,1-Math.exp(-dt*3))}
/* manos, espalda y herramienta de cada faena. Devuelve {lean, R, L, h:[[cuál, mano o sitio, dirección, arriba]]} en la medida del pecho */
function faena(c,t,hl,hr){const f=c.pu.fa,T=t+(c.off||0)*3,H=c.pu.her||[],o={lean:0,h:[]},on=u=>u*u*(3-2*u),P=(p,d,n,e)=>({p,d:v3.n(d),n:v3.n(n),e}),der=(p,d=[.1,-.2,1],n=[1,-.1,0])=>P(p,d,n,[-.7,-.6,-.4]),izq=(p,d=[-.1,-.2,1],n=[-1,-.1,0])=>P(p,d,n,[.7,-.6,-.4]),cad=izq([hl[0]*.92+.04,.20,.10],[-.75,-.25,.45],[-.5,-.2,-.8]);
  if(f==='cava'||f==='hacha'){const z=(T*(f==='hacha'?.55:.62))%1,u=z<.45?on(z/.45):z<.58?1-Math.pow((z-.45)/.13,2):0,a=lerp(-.72,f==='hacha'?1.0:.55,u),D=[.04,Math.sin(a),Math.cos(a)],G=[-.06,lerp(.04,f==='hacha'?.52:.38,u),lerp(.34,.30,u)];o.lean=lerp(.46,.06,u);o.R=der(G,[.5,D[1]*.5,.6],[.4,-.8,.2]);o.L=izq([G[0]+.03+D[0]*.26,G[1]+D[1]*.26,G[2]+D[2]*.20],[-.5,D[1]*.5,.6],[-.4,-.8,.2]);o.h=[[H[0],[G[0]+.02,G[1]-.02,G[2]+.05],D,[0,1,0]]]}
  else if(f==='forja'){const z=(T*1.15)%1,pa=(T*1.15/9)%1>.7,u=pa?.55:z<.55?on(z/.55):z<.72?1-Math.pow((z-.55)/.17,2):0,a=lerp(-.25,1.15,u);o.lean=.30;o.R=der([-.10,lerp(.13,.50,u),lerp(.38,.28,u)],[.1,Math.sin(a)*.6,1]);o.L=izq([.17,.10,.34]);o.h=[[H[0],[-.09,lerp(.13,.50,u),lerp(.45,.33,u)],[.14,Math.sin(a),Math.cos(a)],[0,Math.cos(a),-Math.sin(a)]],[H[1],[.16,.09,.40],[-.35,-.05,.9],[0,1,0]]]}
  else if(f==='sierra'){const u=Math.sin(T*4.4),z=.34+.11*u;o.lean=.38+.03*u;o.R=der([-.08,.26-.03*u,z],[0,-.3,1]);o.L=izq([.17,.06,.40],[-.2,-.6,.8],[0,-1,-.1]);o.h=[[H[0],[-.07,.25-.03*u,z+.06],[0,-.30,.95],[0,1,0]]]}
  else if(f==='motor'){const u=Math.sin(T*3.1),w=Math.sin(T*1.3),al=c.pu.alta?.20:0;o.lean=c.pu.alta?.10:.50;o.R=der([-.10+.03*u,.06+al+.03*w,.42],[.25,-.25,1]);o.L=izq([.13,.05+al+.02*Math.sin(T*1.7),.40+.02*w],[-.35,-.25,1]);o.h=[[H[0],[-.09+.03*u,.06+al+.03*w,.49],[.35+.45*u,-.1,.9],[0,1,0]]]}
  else if(f==='moja'){const u=on(.5+.5*Math.sin(T*1.3));o.lean=.46-.2*u;for(const g of[1,-1]){const m=[g*.13,lerp(.0,.22,u),.40];o[g>0?'L':'R']=(g>0?izq:der)(m,[-g*.3,-.4,1],[-g*.6,g?-.2:0,.5])}}
  else if(f==='mueve'){const a=T*2.1,x=-.05+.07*Math.cos(a),z=.44+.06*Math.sin(a);o.lean=.16;o.R=der([x,.20,z-.06],[.2,-.5,.8]);o.L=cad;o.h=[[H[0],[x+.01,.19,z],[.1,-.96,.28],[0,.28,.96]]]}
  else if(f==='apunta'){const u=Math.sin(T*9)*.012*(Math.sin(T*.7)>-.3?1:0),w=.03*Math.sin(T*.9);o.lean=.10;o.mira=.28;o.L=izq([.14,.20,.28],[-.75,.25,.6],[0,1,-.3]);o.R=der([-.03+u+w,.30,.32+u],[.5,-.35,.7],[.3,-.9,.1]);o.h=[[H[1],[.05,.25,.30],[-.1,.45,.88],[0,.88,-.45]],[H[0],[.02+u+w,.30,.37+u],[.25,-.75,.5],[0,.5,.75]]]}
  else if(f==='oye'){const u=Math.sin(T*.8);o.lean=.18;o.R=der([-.10+.03*u,.13,.44],[.2,-.3,1]);o.L=P([hl[0]*.86,.70,.03],[-.25,.95,.05],[-1,0,0],[1,-.2,.1])}
  else if(f==='vigila'){const u=sst(-.25,.1,Math.sin(T*.5));o.lean=0;o.giro=.5*Math.sin(T*.37);o.R=mezP(der([hr[0]*.92-.04,.20,.10],[.75,-.25,.45],[.5,-.2,-.8]),P([-.075,.70,.17],[.25,.75,.5],[.9,0,.3],[-1,-.5,0]),u);o.L=mezP(cad,P([.075,.70,.17],[-.25,.75,.5],[-.9,0,.3],[1,-.5,0]),u);o.h=u>.5?[[H[0],[0,.755,.22],[0,.02,1],[0,1,0]]]:[[H[0],[-.02,.36,.15],[0,-.6,.8],[0,.8,.6]]]}
  else if(f==='pega'){const u=Math.sin(T*2.3);o.lean=.34;o.R=der([-.08+.09*u,.05,.43],[.2,-.3,1],[.2,-1,0]);o.L=izq([.20,.05,.40],[-.4,-.3,1],[-.3,-1,0]);o.h=[[H[0],[-.07+.09*u,.03,.49],[.25*u,-.1,1],[0,1,0]]]}
  else if(f==='riega'){const u=Math.sin(T*.8);o.lean=.14;o.giro=.35*u;o.R=der([-.08,.20,.40],[.2,-.1,1]);o.L=cad;o.h=[[H[0],[-.07,.17,.46],[0,-.42,.9],[0,.9,.42]]]}
  else if(f==='pela'){const u=Math.sin(T*3.6);o.lean=.20;o.L=izq([.09,.12,.36],[-.7,-.1,.7],[-.4,-.3,-.6]);o.R=der([-.07,.14+.02*u,.36+.03*u],[.6,-.1,.7],[.4,-.5,-.4]);o.h=[[H[0],[-.03,.14+.02*u,.41+.03*u],[.7,-.1,.5],[0,1,0]]]}
  else if(f==='mapa'){const u=Math.sin(T*.6);o.lean=.42;o.L=izq([.24,.0,.36],[-.1,-.5,1],[0,-1,-.2]);o.R=der([-.10+.10*u,.04,.42+.04*Math.sin(T*.9)],[.1,-.5,1],[0,-1,-.1])}
  o.gL=/cava|hacha|forja|apunta|pela/.test(f)||f==='vigila'&&o.h[0][1][1]>.5?'puno':'suelta';o.gR=/moja|mapa|oye/.test(f)?'suelta':'puno';return o}
const mezP=(a,b,o)=>({p:mezV(a.p,b.p,o),d:v3.n(mezV(a.d,b.d,o)),n:v3.n(mezV(a.n,b.n,o)),e:mezV(a.e,b.e,o)});
