/* ===== 3a. CASAS CON INTERIOR: puerta abierta, ventanas de verdad, cuartos, muebles y escalera =====
   planoCasa() decide paredes, huecos y muebles; con eso mismo se dibuja (dibujaCasa) y se ponen los choques (ponCasa).
   Frente hacia +z. Alto de cada piso: HC. Una ventana se salta; una puerta se cruza. */
const HC=4.3,ALP=3.15,VB=1.05,VT=2.75;
const PAPEL=[['#b9a27c','#a38a63'],['#a8b39a','#93a085'],['#c2ab96','#ad937c'],['#9fb0b5','#89999f'],['#c4b487','#ad9c6e']];
function planoCasa(o){const{w,d,p=1}=o,r=RNG(o.sd),W=[],F=[],hx=w/2,hz=d/2,vent=(L,n,q=1.5)=>Array.from({length:n},(_,i)=>({a:(i+1)*L/(n+1)-q/2,w:q,k:'v'}));
  const chica=w<9,zp=p>1?-hz+3.7:chica?null:-hz+Math.max(3.5,d*.38),xd=(r()<.5?-1:1)*(chica?0:w*.12),pu={a:hx+xd-1.1,w:2.2,k:'p'};
  for(let k=0;k<p;k++){const y=k*HC,ab=(L)=>k?vent(L,L>10?3:2):[];
    // frente, fondo y lados
    W.push({x:-hx,z:hz,ry:0,L:w,y,ext:1,v:k?ab(w):[pu,...vent(w,w>10.5?3:2).filter(q=>q.a+q.w<pu.a-.4||q.a>pu.a+pu.w+.4)]});
    W.push({x:hx,z:-hz,ry:PI,L:w,y,ext:1,v:k||chica?vent(w,2):[{a:hx-2.75,w:2.1,k:'p'},...vent(w,3).filter(q=>q.a>hx-.2)]});
    W.push({x:hx,z:hz,ry:PI/2,L:d,y,ext:1,v:vent(d,2)});W.push({x:-hx,z:-hz,ry:-PI/2,L:d,y,ext:1,v:p>1?[{a:1.2,w:1.4,k:'v'}]:vent(d,2)});
    if(zp!=null){const u=k?{a:w-3.6,w:2.1,k:'p'}:{a:w*.52,w:2.2,k:'p'};W.push({x:-hx,z:zp,ry:0,L:w,y,v:k?[{a:.2,w:1.9,k:'p'},u]:[u]});if(!k||w>11.5)W.push({x:(k?-.6:-.4),z:zp,ry:PI/2,L:hz+zp,y,v:[{a:(hz+zp)/2-1,w:2,k:'p'}]})}}
  // muebles: [cual, x, z, giro, y]
  const m=(k,x,z,ry=0,y=0)=>F.push({k,x,z,ry,y});
  if(chica){m('cama',-hx+1.4,-hz+1.6,0);m('mesa',hx-1.3,-hz+1.2,0);m('silla',hx-1.4,-hz+2.3,PI)}
  else{const s=p>1?1:-1,x0=s*(hx-.85);m('sofa',x0,.6+(p>1?.6:0),-s*PI/2);m('mesaB',x0-s*1.75,.6+(p>1?.6:0),PI/2);m('alfombra',x0-s*1.6,.6+(p>1?.6:0),0);if(d>10||p>1)m('estante',s*(hx-2),zp+.42,0);m('planta',s*(hx-.7),hz-.8);if(p<2)m('sofa',-x0,.4,s*PI/2);
    m('cama',-hx+1.35,-hz+1.55,0);m('ropero',-hx+3.2,-hz+.55,0);m('cocina',hx-1.15,-hz+.55,0);m('nevera',hx-.6,zp-.8,-PI/2);
    if(p>1){m('cama',hx-1.4,hz-1.6,PI,HC);m('ropero',hx-.5,1,-PI/2,HC);m('mesa',hx-3.8,hz-.9,PI,HC);m('silla',hx-3.8,hz-1.9,0,HC);m('banera',hx-1.6,-hz+.9,PI/2,HC);m('estante',hx-4.4,-hz+.45,0,HC);m('sofa',-hx+3.6,-hz+.8,0,HC)}}
  const es=p>1?{x:-hx+1.15,w:1.8,z0:hz-1.9,z1:hz-7}:null; // sube de z0 (abajo) a z1 (arriba)
  const lo=chica?[[hx-1.3,.8,0]]:p>1?[[1,1.5,0],[hx-2.2,-hz+2.2,0],[hx-3,2.4,HC],[-hx+4.6,-hz+2.2,HC]]:[[.4,1.4,0],[-hx+2.6,-hz+2.6,0],[hx-2.2,-hz+2.3,0]];
  /* una ventana nunca da contra una pared de adentro, un mueble alto o la escalera: se corre hacia donde haya sitio y, si no cabe, ahí no va ventana */
  for(const m of W){if(!m.ext)continue;const c=Math.cos(m.ry),s=Math.sin(m.ry),T=[],al=(x,z)=>(x-m.x)*c-(z-m.z)*s,fu=(x,z)=>Math.abs((x-m.x)*s+(z-m.z)*c);
    for(const n of W){if(n.ext||n.y!==m.y)continue;const e=[[n.x,n.z],[n.x+n.L*Math.cos(n.ry),n.z-n.L*Math.sin(n.ry)]];for(const[x,z]of e)if(fu(x,z)<.5){const u=al(x,z);if(u>.3&&u<m.L-.3)T.push([u-.24,u+.24])}}
    for(const f of F){if(f.y!==m.y||!{ropero:1,estante:1,nevera:1,cocina:1}[f.k])continue;const t=TAM[f.k],g=Math.abs(Math.sin(f.ry))>.5,a=(g?t[1]:t[0])/2+.06,b=(g?t[0]:t[1])/2+.06,Q=[[f.x-a,f.z-b],[f.x+a,f.z-b],[f.x+a,f.z+b],[f.x-a,f.z+b]];if(Math.min(...Q.map(q=>fu(...q)))>.75)continue;const U=Q.map(q=>al(...q));T.push([Math.min(...U),Math.max(...U)])}
    const P=m.v.filter(v=>v.k!=='v').map(v=>[v.a-.35,v.a+v.w+.35]),ok=[];for(const v of m.v.filter(v=>v.k==='v').sort((a,b)=>a.a-b.a)){const li=a=>a>.45&&a+v.w<m.L-.45&&![...T,...P].some(q=>a<q[1]&&a+v.w>q[0])&&!ok.some(o=>a<o.a+o.w+.5&&a+v.w>o.a-.5);let b=null;for(let d=0;d<2.6&&b==null;d+=.1)for(const k of[1,-1])if(li(v.a+d*k)){b=v.a+d*k;break}if(b!=null){v.a=b;ok.push(v)}}
    m.v=[...m.v.filter(v=>v.k!=='v'),...ok]}
  return{W,F,es,lo}}
const planoC=o=>o._p||(Object.defineProperty(o,'_p',{value:planoCasa(o),enumerable:false}),o._p);
const TAM={sofa:[2.4,1.05,1],mesaB:[1.5,.8,1],mesa:[1.6,.9,1],silla:[.55,.55,1],cama:[1.9,2.5,1],ropero:[1.5,.7,0],estante:[1.9,.5,0],nevera:[.95,.8,0],cocina:[2,.75,1],banera:[1,2.1,1],planta:[.7,.7,0]};
const MUE={
  sofa(B){const c='#4b4744',a='#9a958a';B.box(0,.12,0,2.4,.34,1,c,L.tela);B.box(0,.4,-.42,2.4,.62,.22,c,L.tela);for(const k of[-1,1]){B.box(k*1.1,.12,0,.22,.6,1,c,L.tela);B.box(k*.5,.45,.06,.94,.16,.78,a,L.tela);B.box(k*.5,.6,-.24,.9,.46,.16,a,L.tela,{rx:-.15})}},
  mesaB(B){B.box(0,.42,0,1.5,.07,.8,'#4f3525',L.madera);B.box(0,.12,0,1.3,.05,.6,'#4f3525',L.madera);for(const a of[-1,1])for(const b of[-1,1])B.box(a*.68,0,b*.33,.07,.44,.07,'#3c281b',L.madera);B.box(.2,.49,.05,.35,.04,.26,'#8c3b2e');B.cyl(-.35,.49,0,.06,.12,8,'#d8d5cb')},
  mesa(B){B.box(0,.86,0,1.6,.07,.9,C.mad,L.madera);for(const a of[-1,1])for(const b of[-1,1])B.box(a*.7,0,b*.37,.08,.88,.08,C.madO,L.madera);B.cyl(.3,.93,0,.14,.04,10,C.blanco);B.box(-.35,.93,.1,.3,.2,.2,'#a5402f')},
  silla(B){B.box(0,.5,0,.52,.06,.52,C.mad,L.madera);B.box(0,.56,-.23,.52,.62,.05,C.mad,L.madera);for(const a of[-1,1])for(const b of[-1,1])B.box(a*.22,0,b*.22,.05,.5,.05,C.madO)},
  cama(B){B.box(0,.1,0,1.9,.3,2.5,C.madO,L.madera);B.box(0,.4,.05,1.8,.22,2.35,'#d6d0c0',L.tela);B.box(0,.6,.45,1.86,.07,1.6,'#6f3a34',L.tela);for(const k of[-1,1])B.box(k*.45,.62,-.88,.7,.15,.42,'#eae5d8',L.tela);B.box(0,.1,-1.24,1.95,1.15,.1,C.madO,L.madera)},
  ropero(B){B.box(0,0,0,1.5,2.5,.65,'#5a3f2b',L.madera);for(const k of[-1,1]){B.box(k*.37,.12,.34,.68,2.25,.04,'#6b4c34',L.madera);B.box(k*.09,1.2,.38,.03,.2,.03,'#c9a03a')}},
  estante(B){const r=B.rnd;B.box(0,0,-.2,1.9,2.6,.06,'#4a3323',L.madera);for(const k of[-1,1])B.box(k*.92,0,0,.07,2.6,.46,'#5a3f2b',L.madera);for(let i=0;i<5;i++){B.box(0,.1+i*.6,0,1.8,.05,.44,'#5a3f2b',L.madera);if(i<4)for(let j=0;j<5;j++)if(r()<.7)B.box(-.7+j*.34,.15+i*.6,.03,.24,.3+r()*.16,.26,r.p(['#8c3b2e','#33566b','#a8893f','#4f6a4a','#cfc7b2']))}},
  nevera(B){B.box(0,0,0,.95,2.2,.78,'#d3d0c6',L.chapa);B.box(0,1.42,.4,.9,.03,.02,'#777');B.box(.34,.9,.42,.05,.4,.04,'#777');B.box(.34,1.6,.42,.05,.3,.04,'#777')},
  cocina(B){B.box(0,0,0,2,.95,.72,'#8a6848',L.madera);B.box(0,.95,0,2.06,.07,.78,'#c4beb0',L.liso);for(const k of[-1,0,1]){B.box(k*.63,.12,.37,.58,.72,.03,'#9c7854',L.madera);B.box(k*.63+.2,.5,.4,.04,.14,.03,'#c9ccc8')}B.box(.5,1.02,0,.7,.03,.5,'#26292a',L.chapa);for(const a of[-1,1])for(const b of[-1,1])B.cyl(.5+a*.17,1.05,b*.12,.1,.015,10,'#4a4e50');B.cyl(.34,1.06,-.12,.13,.18,12,'#a9adaf',L.chapa);B.box(-.5,1.0,.02,.6,.03,.42,'#9aa0a2',L.chapa);B.beam([-.5,1.02,-.24],[-.5,1.3,-.2],.04,'#c9ccc8');B.box(0,2.05,-.18,1.96,.78,.36,'#8a6848',L.madera,{bot:1});for(const k of[-1,1])B.box(k*.49,2.1,.01,.9,.68,.03,'#9c7854',L.madera)},
  banera(B){B.box(0,.15,0,1,.55,2.1,'#d8d5cb',L.liso);B.box(0,.66,0,.78,.05,1.85,'#5b7f86',L.liso);B.box(0,.7,-.95,.1,.3,.1,'#999',L.chapa)},
  planta(B){B.cyl(0,0,0,.24,.5,10,'#8a4f35',L.hormigon,{rt:.32});V.mata(B,0,0,1.15,'#4f7a3a')},
  alfombra(B){B.box(0,.05,0,3.2,.03,2.4,'#7a3b34',L.tela);B.box(0,.08,0,2.8,.01,2,'#94614a',L.tela)}
};
function dibujaCasa(B,o,I=B,J){const q=planoC(o),{w,d,p=1,c,est}=o,hx=w/2,hz=d/2,zi=est==='zinc',pp=PAPEL[o.sd%PAPEL.length],zo='#7d5539',tb=p>1&&o.sd%2,c2=tb?['#e2d3b0','#c9d6cf','#d8b48a','#b9cbd8'][o.sd%4]:c,o2=tb?L.tablas:L.estuco,cp=PERS[o.sd%PERS.length],oc=zi?L.zinc:L.estuco,r=B.rnd;
  for(const m of q.W){B.push(m.x,m.y,m.z,m.ry);if(I!==B)I.push(m.x,m.y,m.z,m.ry);if(J)J.push(m.x,m.y,m.z,m.ry);
    const cara=(a,b,y0,y1)=>{const l=b-a,x=(a+b)/2,h=y1-y0;if(l<.03||h<.03)return;const int=(z,s)=>{const y2=Math.min(y1,1.25);if(y0<y2)I.box(x,y0,z,l,y2-y0,.08,zi?'#6d5138':zo,L.madera,{j:.02});if(y1>1.25){const e=Math.max(y0,1.25);I.box(x,e,z,l,y1-e,.07,zi?'#86684a':pp[0],zi?L.madera:L.estuco,{j:.02});if(!zi)for(let u=Math.ceil(a/.9)*.9+.2;u<b-.2;u+=.9)vq(I,u,e,z+s*.052,s>0?0:PI,.34,y1-e,pp[1],0,L.estuco)}};
      if(m.ext){B.box(x,y0,.03,l,h,.16,zi?r.p(['#a5835f','#8fa09a','#b56a48','#7488a0']):m.y?c2:c,zi?r()<.5?L.zinc:L.tablas:m.y?o2:oc,{j:zi?.06:.02});if(!y0&&!m.y&&!zi)B.box(x,0,.13,l,.55,.12,'#a89e8c',L.piedra,{j:.03});int(-.1,-1)}else{int(.05,1);int(-.05,-1)}};
    const V2=m.v.slice().sort((a,b)=>a.a-b.a);let u=0;for(const v of V2){if(m.ext)marcaH(B,v.w+(v.k==='v'&&!zi&&est!=='mod'?1.6:.3),v.k==='p'?ALP+.2:VT-VB+.3,v.k==='p'?1:0,v.a+v.w/2,v.k==='p'?0:VB-.15);cara(u,v.a,0,HC);const t=v.k==='p'?ALP:VT,mc=zi?C.madO:m.ext?'#e9e0cc':'#6a4832',ml=m.ext&&!zi?L.liso:L.madera,e=v.a+v.w/2;cara(v.a,v.a+v.w,t,HC);if(v.k==='v'){cara(v.a,v.a+v.w,0,VB);B.box(e,VB-.06,0,v.w+.16,.08,.46,mc,ml,{bot:1})}
        const Q=m.ext?B:I;for(const k of[-1,1])Q.box(e+k*(v.w/2-.02),v.k==='p'?0:VB,0,.12,t-(v.k==='p'?0:VB),.38,mc,ml);Q.box(e,t-.04,0,v.w+.16,.12,.4,mc,ml,{bot:1});if(v.k==='v'&&m.ext){if(r()<.5)B.box(e,VB,0,.06,VT-VB,.06,mc);if(!zi&&est!=='mod')for(const k of[-1,1]){const xx=e+k*(v.w/2+.44);if(xx>.75&&xx<m.L-.75&&!V2.some(q=>q!==v&&xx+.4>q.a&&xx-.4<q.a+q.w))persi(B,xx,VB-.04,.16,0,.74,VT-VB+.08,cp)}}
        if(J&&m.ext)J.quad([[v.a,v.k==='p'?.05:VB,.0],[v.a+v.w,v.k==='p'?.05:VB,.0],[v.a+v.w,t,.0],[v.a,t,.0]],'#4a3b2d',L.liso);if(v.k==='p'&&m.ext){B.push(v.a+.02,0,.2,-1.9);B.box(v.w*.46,.05,0,v.w*.92,ALP-.15,.08,zi?'#7a5238':cp,L.tablas);B.pop();B.box(e,0,.6,v.w+.5,.05,1,C.hor,L.hormigon)}u=v.a+v.w}cara(u,m.L,0,HC);B.pop();if(I!==B)I.pop();if(J)J.pop()}
  I.box(0,0,0,w,.05,d,zi?'#7a5f45':'#8a6242',L.madera);const te=(x0,x1,z0,z1,y)=>{if(x1-x0>.05&&z1-z0>.05)I.box((x0+x1)/2,y-.16,(z0+z1)/2,x1-x0,.18,z1-z0,'#6b5240',L.madera,{bot:1,top:'#8a6242',tl:L.madera})};
  if(q.es){const e=q.es,a=e.x-e.w/2,b=e.x+e.w/2;te(b,hx,-hz,hz,HC);te(-hx,b,-hz,e.z1,HC);te(-hx,b,e.z0,hz,HC);const n=16,l=e.z0-e.z1;for(let i=0;i<n;i++)I.box(e.x,(i+1)*HC/n-.16,e.z0-(i+.5)*l/n,e.w,.16,l/n+.03,'#6f4d33',L.madera,{bot:1});for(const s of[a+.05,b-.05])I.beam([s,.05,e.z0],[s,HC-.05,e.z1],.16,'#54392a',L.madera);I.beam([b,1.05,e.z0],[b,HC+1,e.z1],.09,'#54392a',L.madera);I.beam([b,HC+1,e.z0],[b,HC+1,e.z1],.09,'#54392a',L.madera);I.beam([a,HC+1,e.z0+.1],[b,HC+1,e.z0+.1],.09,'#54392a',L.madera);for(let i=0;i<=6;i++)I.box(b,HC,e.z0-i*l/6,.06,1,.06,'#54392a')}
  const T=p*HC;te(-hx,hx,-hz,hz,T+.16);B.box(0,T+.14,0,w+.3,.16,d+.3,zi?'#6d5a4c':'#e9e0cc',zi?L.zinc:L.estuco,{bot:1});
  if(!zi){const m='#ece4d3';for(const a of[-1,1])for(const b of[-1,1])B.box(a*(hx+.15),.55,b*(hz+.15),.46,T-.5,.46,m,L.liso,{j:.02});for(let k=1;k<=p;k++)for(const[x,z,a,b]of[[0,hz+.12,w+.5,.26],[0,-hz-.12,w+.5,.26],[hx+.12,0,.26,d+.5],[-hx-.12,0,.26,d+.5]])B.box(x,k*HC-.12,z,a,.24,b,m,L.liso,{bot:1,j:.02});const pu=q.W[0].v[0],px=-hx+pu.a+pu.w/2;if(est==='mod')B.box(px,ALP+.25,hz+.75,3.4,.16,1.6,m,L.hormigon,{bot:1});else toldo(B,px,ALP+.95,hz+.14,3.1,1.35,['#b8402e','#3f7f6a','#d09a35','#2f5f8a'][o.sd%4])}
  if(est==='col')techo(B,T+.3,w,1.8,d,'#b0674b',L.teja,p>1?c2:c,p>1?o2:L.estuco,.55);else if(est==='caribe'&&o.sd%3)techo(B,T+.3,w,1.5,d,['#b9695a','#8fa3a3','#7f9a86','#c08a4a'][o.sd%4],L.zinc,p>1?c2:c,p>1?o2:L.estuco,.55);else if(zi)B.box(0,T+.35,0,w+1,.1,d+1,'#847a6c',L.zinc,{rx:.06,bot:1});else{for(const[x,z,a,b]of[[0,hz,w,.2],[0,-hz,w,.2],[hx,0,.2,d],[-hx,0,.2,d]])B.box(x,T+.3,z,a,.6,b,c,L.estuco);K.tanque(B,-hx*.5,-hz*.4,.6,1.1,r.p(['#23282b','#3f6787','#cfcabb']),T+.3)}
  for(const f of q.F){I.push(f.x,f.y+(f.k==='alfombra'?0:.04),f.z,f.ry);MUE[f.k](I);I.pop()}
  ruina2(B,w+.3,p*HC,d+.3,{graf:1});
  for(let k=0;k<p;k++){I.cyl(.4,k*HC+HC-.85,1.2,.02,.7,5,'#222');I.sph(.4,k*HC+HC-.95,1.2,.14,'#ffe0a0',0,{ex:2,n:7,m:5})}}
/* choques de cada pared y mueble, y el piso de arriba */
function ponCasa(E,x,z,ry,o){const q=planoC(o),{w,d,p=1}=o,cs=Math.cos(ry),sn=Math.sin(ry),at=(a,b)=>[x+a*cs+b*sn,z-a*sn+b*cs],caj=(lx,lz,lw,ld,ex)=>{const[a,b]=at(lx,lz),g=Math.abs(sn)>.5;return caja(E,a,b,g?ld:lw,g?lw:ld,ex)};
  for(const m of q.W){const c=Math.cos(m.ry),s=Math.sin(m.ry),pz=(a,b,ex)=>{if(b-a<.05)return;const u=(a+b)/2,X=m.x+u*c,Z=m.z-u*s,h=Math.abs(c)>.5;caj(X,Z,h?b-a:.3,h?.3:b-a,Object.assign({y0:m.y,y1:m.y+HC,casa:1},ex))};let u=0;for(const v of m.v.slice().sort((a,b)=>a.a-b.a)){pz(u,v.a);if(v.k==='v')pz(v.a,v.a+v.w,{bajo:1,alto:0,cam:1});u=v.a+v.w}pz(u,m.L)}
  for(const f of q.F){const t=TAM[f.k];if(!t)continue;const g=Math.abs(Math.sin(f.ry))>.5;caj(f.x,f.z,g?t[1]:t[0],g?t[0]:t[1],{y0:f.y,y1:f.y+(t[2]||f.k==='planta'?HC:2.6),bajo:t[2],alto:t[2]||f.k==='planta'?0:1,casa:1})}
  const H={x,z,ry,w,d,p,cs,sn,es:q.es};if(q.es){const e=q.es,b=e.x+e.w/2,l=e.z0-e.z1,ram=q=>{const[,lz]=enCasa(H,q.x,q.z);return HC*clamp((e.z0-lz)/l,0,1)};caj(e.x,(e.z0+e.z1)/2-.6,e.w,l-1.2,{alto:0,casa:1,si:q=>ram(q)-((q.base||0)+(q.y||0))>.95});caj(b+.02,(e.z0+e.z1)/2,.1,l,{alto:0,casa:1,si:q=>(q.base||0)>.9});caj(e.x,e.z0+.12,e.w,.1,{alto:0,casa:1,si:q=>(q.base||0)>HC-.6})}
  E.casas.push(H);const[lx,lz]=at(.4,1.2);E.lights.push({x:lx,y:HC-1,z:lz,r:9,c:[.62,.46,.28],nh:1});return q.lo.map(([a,b,y])=>[...at(a,b),y])}
const enCasa=(H,x,z)=>{const a=x-H.x,b=z-H.z;return[a*H.cs-b*H.sn,a*H.sn+b*H.cs]};
/* en qué casa está y a qué altura pisa */
function casaDe(E,e){for(const H of E.casas||[]){if(Math.abs(e.x-H.x)>8.5||Math.abs(e.z-H.z)>8.5)continue;const[a,b]=enCasa(H,e.x,e.z);if(Math.abs(a)<H.w/2&&Math.abs(b)<H.d/2)return[H,a,b]}return null}
function pisoDe(E,e){const q=casaDe(E,e),y=(e.base||0)+(e.y||0),m=pisoMapa(E,e.x,e.z,y);e.dentro=!!q;if(!q||!q[0].es)return m;const[H,a,b]=q,s=H.es;if(Math.abs(a-s.x)<s.w/2&&b<s.z0&&b>s.z1){const h=HC*(s.z0-b)/(s.z0-s.z1);return y>h-.95?h:0}return y>HC-.95?HC:Math.min(m,2.2)}
/* hace más altas las casas cerradas, para que la puerta quede del tamaño de una persona */
const alza=(f,k)=>(B,a,b)=>{B.push(0,0,0);B.T[4]*=k;B.T[5]*=k;B.T[6]*=k;f(B,a,b);B.pop()};
