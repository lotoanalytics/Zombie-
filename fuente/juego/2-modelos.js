/* ===== 2. MODELOS: edificios, objetos, vehículos, plantas y personajes ===== */
const C={hor:'#b9b5aa',horO:'#8f8b80',zinc:'#8e8e88',osc:'#3c3d3a',negro:'#1c1d1c',mad:'#a07a4e',madO:'#6e5135',saco:'#b3a07a',verde:'#5f6a43',verO:'#434c33',oxi:'#9a6a48',lad:'#a65f45',agua:'#7f97a5',azul:'#3f6787',rojo:'#a23a2c',blanco:'#d8d5cb',hueso:'#c9bfa6'};
/* --- piezas pequeñas --- */
const K={
  saco(B,x,z,w,n=3,ry=0){B.push(x,0,z,ry);for(let r=0;r<n;r++){const m=Math.floor(w/.75)-(r%2?1:0);for(let i=0;i<m;i++){const a=(i-(m-1)/2)*.75;B.sph(a,.17+r*.26,B.rnd.r(-.05,.05),.42,C.saco,L.tela,{sy:.42,sz:.62,n:7,m:5,ry:B.rnd.r(-.1,.1)})}}B.pop()},
  caja(B,x,y,z,s=.8,ry=0,c=C.mad){B.push(x,y,z,ry);B.box(0,0,0,s,s*.8,s,c,L.madera);for(const k of[-1,1]){B.box(k*s*.46,-.01,0,s*.1,s*.83,s*1.04,C.madO,L.madera);B.box(0,s*.32*(k+1)+.01,0,s*1.04,s*.12,s*1.04,C.madO,L.madera)}B.pop()},
  barril(B,x,z,c=C.azul,y=0){B.cyl(x,y,z,.33,.95,10,c,L.chapa,{top:'#777a76'});B.cyl(x,y+.3,z,.355,.05,10,c,L.chapa);B.cyl(x,y+.62,z,.355,.05,10,c,L.chapa)},
  tanque(B,x,z,r,h,c=C.agua,y=0){B.cyl(x,y,z,r,h,14,c,L.chapa);B.cyl(x,y+h,z,r,r*.35,14,c,L.chapa,{rt:r*.25});for(let i=1;i<4;i++)B.cyl(x,y+h*i/4,z,r+.03,.07,14,c,L.chapa)},
  solar(B,x,y,z,w,d,ry=0,t=.42){B.push(x,y,z,ry);B.push(0,.45,0,0,t,0);B.box(0,0,0,w,.07,d,'#c4c8cc',L.liso,{bot:1,top:'#ffffff',tl:L.solar,j:0});B.pop();for(const k of[-1,1])B.box(k*w*.38,0,-d*.2,.06,.55,.06,C.osc);B.pop()},
  ventana(B,x,y,z,w,h,ry=0,lit=1){B.push(x,y,z,ry);B.box(0,-.06,0,w+.2,h+.12,.1,C.horO,L.madera);B.box(0,0,.03,w,h,.06,lit?'#ffb765':'#5d7078',L.vidrio,{ex:lit?2:0});B.box(0,0,.05,.06,h,.06,C.osc);B.box(0,h/2-.03,.05,w,.06,.06,C.osc);B.pop()},
  puerta(B,x,z,ry=0,c='#5c4a3a',w=1.1){B.push(x,0,z,ry);B.box(0,0,0,w+.24,2.25,.12,C.horO,L.hormigon);B.box(0,0,.05,w,2.1,.1,c,L.madera);B.box(w*.35,1,.11,.08,.12,.06,'#caa');B.box(0,0,.5,w+.6,.14,.9,C.hor,L.hormigon);B.pop()},
  ac(B,x,y,z,ry=0){B.push(x,y,z,ry);B.box(0,0,0,.9,.65,.5,'#c9c9c2',L.chapa);B.cyl(.12,.32,.26,.23,.04,10,C.osc,0,{ax:'z'});B.pop()},
  antena(B,x,y,z,h){const s=.42;for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]])B.beam([x+a*s,y,z+b*s],[x+a*s*.35,y+h,z+b*s*.35],.07,'#8d8f8c',L.chapa);
    for(let i=0;i<h/.9;i++){const q=y+i*.9,k=s*lerp(1,.35,(i*.9)/h),k2=s*lerp(1,.35,Math.min(1,(i+1)*.9/h));for(const[a,b,c,d]of[[-1,1,1,1],[1,1,1,-1],[1,-1,-1,-1],[-1,-1,-1,1]])B.beam([x+a*k,q,z+b*k],[x+c*k2,Math.min(y+h,q+.9),z+d*k2],.04,'#9a9c98',L.chapa)}
    B.cyl(x,y+h,z,.03,1.6,5,C.osc);B.sph(x,y+h+1.6,z,.09,'#ff3a22',0,{ex:1})},
  plato(B,x,y,z,r,ry){B.push(x,y,z,ry);B.cyl(0,0,0,.12,.8,6,C.osc);B.push(0,1,0,0,-.75,0);B.sph(0,r*.62,0,r,'#d6d4cc',L.chapa,{half:0,sy:-.35,n:14,m:6});B.cyl(0,.15,0,r,.12,14,'#e2e0d8',L.chapa,{rt:r*1.02});B.beam([0,.2,0],[0,r*.95,0],.05,C.osc);B.sph(0,r*.95,0,.1,C.rojo);B.pop().pop()},
  erizo(B,x,z,ry=0,s=1){B.push(x,.55*s,z,ry);const a=.85*s;B.beam([-a,-.55*s,-.3],[a,.7*s,.3],.16,C.oxi,L.chapa);B.beam([a,-.55*s,-.3],[-a,.7*s,.3],.16,C.oxi,L.chapa);B.beam([0,-.5*s,a],[0,.7*s,-a],.16,C.oxi,L.chapa);B.pop()},
  alambre(B,a,b,y,r=.24){const n=Math.ceil(hyp(b[0]-a[0],b[1]-a[1])/.32);let p=null;for(let i=0;i<=n;i++){const t=i/n,x=lerp(a[0],b[0],t),z=lerp(a[1],b[1],t),an=i*1.9,nx=(b[1]-a[1]),nz=-(b[0]-a[0]),l=hyp(nx,nz),q=[x+nx/l*Math.cos(an)*r,y+Math.sin(an)*r,z+nz/l*Math.cos(an)*r];if(p)B.beam(p,q,.028,'#b9b7ae',L.chapa);p=q}},
  lampara(B,x,z,ry=0,h=4.6){B.cyl(x,0,z,.13,.5,8,C.horO,L.hormigon);B.cyl(x,0,z,.075,h,7,'#6b6e6a',L.chapa);B.push(x,h,z,ry);B.beam([0,0,0],[0,.25,1.2],.08,'#6b6e6a');B.box(0,.17,1.35,.32,.12,.6,'#4b4e4b');B.box(0,.13,1.35,.24,.05,.5,'#ffdca0',0,{ex:2,bot:1});B.pop()},
  tendedero(B,x,z,w,ry){B.push(x,0,z,ry);for(const k of[-1,1])B.cyl(k*w/2,0,0,.05,2,5,C.madO,L.madera);B.box(0,1.88,0,w,.025,.025,C.blanco);const cs=['#7c93a8','#c7bda4','#8c4a3e','#6a7a5c','#d5d0c2'];for(let i=0;i<w/.7-1;i++)B.box(-w/2+.6+i*.7,1.2,0,.5,.68,.03,cs[i%5],L.tela,{ex:0});B.pop()},
  fogata(B,x,z){for(let i=0;i<9;i++){const a=i/9*TAU;B.sph(x+Math.cos(a)*.75,.1,z+Math.sin(a)*.75,.24,C.horO,L.hormigon,{n:6,m:4,sy:.8})}for(let i=0;i<5;i++){const a=i/5*TAU;B.beam([x+Math.cos(a)*.5,.05,z+Math.sin(a)*.5],[x,.6,z],.13,'#3a2a1e',L.madera)}},
  tronco(B,x,z,ry,l=1.8){B.push(x,.22,z,ry);B.cyl(0,0,0,.22,l,8,C.madO,L.hoja,{ax:'x',top:'#b08a5a',tl:L.madera});B.pop()},
  llanta(B,x,y,z){B.cyl(x,y,z,.42,.24,12,C.negro,0,{top:'#111'});},
  parasol(B,x,z,w,d,h,ry=0,c=C.verO){B.push(x,0,z,ry);for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]])B.cyl(a*w/2,0,b*d/2,.05,h+(b<0?.4:0),5,C.madO,L.madera);
    const n=4;for(let i=0;i<n;i++)for(let j=0;j<n;j++){const f=(u,v)=>[(u-.5)*w,h+(1-v)*.4-.32*Math.sin(u*PI)*Math.sin(v*PI),(v-.5)*d];const u=i/n,v=j/n,k=1/n,p=[f(u,v+k),f(u+k,v+k),f(u+k,v),f(u,v)];const q=(i*7+j*5)%3;B.quad(p,q===0?c:q===1?'#5b6540':'#6d6748',L.tela);B.quad([p[3],p[2],p[1],p[0]],C.verO,L.tela)}B.pop()}
};
/* --- vegetación --- */
const V={
  seco(B,x,z,h){const r=B.rnd,c='#6b5d4d';const rec=(p,d,l,t,n)=>{const e=[p[0]+d[0]*l,p[1]+d[1]*l,p[2]+d[2]*l];B.beam(p,e,t,c,L.hoja,{t2:t*.62});if(n<=0)return;const k=n>2?3:2;for(let i=0;i<k;i++){const q=[d[0]+r.r(-.75,.75),d[1]*.8+r.r(0,.4),d[2]+r.r(-.75,.75)],m=hyp(...q);rec(e,q.map(v=>v/m),l*r.r(.6,.8),t*.6,n-1)}};rec([x,0,z],[r.r(-.1,.1),1,r.r(-.1,.1)],h*.34,h*.05,3)},
  frondoso(B,x,z,h){const r=B.rnd;B.cyl(x,0,z,h*.055,h*.55,7,'#6a5540',L.hoja,{rt:h*.035});const g=r.p(['#5c7a35','#6b7f3a','#4f6e34','#7d8440']);for(let i=0;i<6;i++){const a=i/6*TAU+r(),d=h*.17;B.sph(x+Math.cos(a)*d,h*r.r(.55,.72),z+Math.sin(a)*d,h*r.r(.15,.21),g,L.hoja,{jit:.18,sy:.8,n:9,m:6})}B.sph(x,h*.82,z,h*.21,g,L.hoja,{jit:.18,sy:.8,n:9,m:6})},
  palma(B,x,z,h){const r=B.rnd,lx=r.r(-.8,.8),lz=r.r(-.8,.8);let p=[x,0,z];for(let i=1;i<=6;i++){const t=i/6,q=[x+lx*t*t,h*t,z+lz*t*t];B.beam(p,q,.3-.1*(t-.16),'#8d7a62',L.hoja,{t2:.3-.1*t});p=q}
    for(let i=0;i<3;i++)B.sph(p[0]+Math.cos(i*2)*.2,p[1]-.15,p[2]+Math.sin(i*2)*.2,.16,'#7a6a35',0,{n:6,m:4});
    const n=11;for(let i=0;i<n;i++){const a=i/n*TAU+r()*.3,l=r.r(2.2,2.9),up=r.r(.25,.8),g=r.p(['#5f8038','#6d8a3c','#4d6d33']);let q=null;for(let k=0;k<=5;k++){const t=k/5,d=l*t,y=up*Math.sin(t*2.6)*1.3-t*t*1.5,w=.42*Math.sin(Math.min(1,t*1.15+.12)*PI)+.03,ca=Math.cos(a),sa=Math.sin(a),e=[[p[0]+ca*d-sa*w,p[1]+y-.13,p[2]+sa*d+ca*w],[p[0]+ca*d,p[1]+y,p[2]+sa*d],[p[0]+ca*d+sa*w,p[1]+y-.13,p[2]+sa*d-ca*w]];
      if(q){for(const[A,D]of[[0,1],[1,2]]){B.quad([q[A],e[A],e[D],q[D]],g,L.hoja,null,{ex:3});B.quad([q[D],e[D],e[A],q[A]],g,L.hoja,null,{ex:3})}}q=e}}},
  pino(B,x,z,h){B.cyl(x,0,z,.16,h*.4,6,'#5d4a38',L.hoja);for(let i=0;i<5;i++){const t=i/5;B.cyl(x,h*(.16+t*.66),z,h*.22*(1-t*.75),h*.3,9,i%2?'#3c5233':'#445b37',L.hoja,{rt:.04})}},
  mata(B,x,z,s,c){B.sph(x,s*.35,z,s*.6,c||B.rnd.p(['#6b7a3b','#7f7f45','#586b34']),L.hoja,{jit:.22,sy:.75,n:8,m:5})},
  hierba(B,x,z,s){const r=B.rnd,c=r.p(['#8c8a4a','#7b8541','#9a8d55','#66753a','#a3945c']),n=5;for(let i=0;i<n;i++){const a=r()*TAU,d=r()*.2*s,h=s*r.r(.35,.8),w=.05*s+.02,ca=Math.cos(a),sa=Math.sin(a),px=x+ca*d,pz=z+sa*d,lx=ca*h*.4,lz=sa*h*.4;const A=[px-sa*w,0,pz+ca*w],D=[px+sa*w,0,pz-ca*w],E=[px+lx,h,pz+lz],q=hex(c),q0=q.map(v=>v*.45);
    for(const[a1,a2]of[[A,D],[D,A]]){B.vt(a1[0],0,a1[2],0,1,0,q0,0,0,0,0);B.vt(a2[0],0,a2[2],0,1,0,q0,0,0,0,0);B.vt(E[0],E[1],E[2],0,1,0,q,0,0,0,0)}}},
  roca(B,x,z,s){B.sph(x,s*.2,z,s*.6,'#9b958a',L.hormigon,{jit:.25,sy:.6,n:7,m:5})}
};
/* --- vehículos (frente hacia +z) --- */
const VH={
  rueda(B,x,y,z,r,w=.24,c='#77776f'){B.cyl(x,y,z,r,w,12,'#262624',0,{ax:'x',top:'#262624'});B.cyl(x,y,z,r*.55,w+.02,8,c,L.chapa,{ax:'x'})},
  carro(B,c,o={}){const f=o.plano?-.12:0;B.push(0,f,0);B.tbox(0,.32,0,1.75,.5,4.1,1.7,4,c,L.chapa);B.tbox(0,.8,-.15,1.62,.62,2.4,1.3,1.45,'#2b3338',L.vidrio,{j:0});B.box(0,1.41,-.15,1.32,.06,1.5,c,L.chapa);
    for(const k of[-1,1]){B.beam([k*.78,.82,.98],[k*.62,1.42,.55],.08,c,L.chapa);B.beam([k*.78,.82,-1.3],[k*.62,1.42,-.85],.08,c,L.chapa);B.beam([k*.8,.82,-.15],[k*.64,1.42,-.15],.08,c,L.chapa);B.box(k*.6,.52,2.03,.32,.16,.05,'#d8d3c0');B.box(k*.62,.52,-2.03,.3,.14,.05,'#8d2a20')}
    B.box(0,.3,2.06,1.7,.16,.12,'#5b5b57',L.chapa);B.box(0,.3,-2.06,1.7,.16,.12,'#5b5b57',L.chapa);B.box(0,.45,2.05,.7,.18,.04,C.negro);
    if(o.abierto){B.push(0,.85,1.05,0,-.7,0);B.box(0,0,.5,1.5,.05,1.05,c,L.chapa,{bot:1});B.pop()}
    B.pop();for(const[a,b]of[[-1,1.25],[1,1.25],[-1,-1.25],[1,-1.25]])VH.rueda(B,a*.8,.33+f,b,.34);},
  jeep(B,c='#a08f68',arma=1){B.tbox(0,.55,0,2,.55,4.4,1.95,4.3,c,L.chapa);B.tbox(0,1.1,-.45,1.9,.72,2.7,1.6,2.2,c,L.chapa);B.box(0,1.1,1.45,1.7,.16,1.3,c,L.chapa);
    for(const k of[-1,1]){B.box(k*.9,1.25,.2,.06,.4,.7,'#2b3338',L.vidrio,{rz:k*.2});B.box(k*.9,1.25,-.75,.06,.4,.8,'#2b3338',L.vidrio,{rz:k*.2});B.box(k*.72,.78,2.2,.24,.2,.06,'#ffe9b8',0,{ex:2});B.box(k*1.02,.62,0,.12,.1,2,C.osc);B.box(k*.92,.86,1.5,.35,.14,1.2,c,L.chapa)}
    B.box(0,1.25,.86,1.55,.42,.06,'#2b3338',L.vidrio,{rx:-.28});B.box(0,.45,2.25,1.9,.3,.18,C.osc,L.chapa);for(let i=0;i<6;i++)B.box(-.5+i*.2,.76,2.19,.08,.28,.05,C.negro);
    if(arma){B.cyl(0,1.82,-.5,.5,.16,12,C.verO,L.chapa);B.box(0,1.98,-.3,.5,.36,.1,c,L.chapa);B.cyl(0,2.15,.35,.05,1.3,6,C.negro,0,{ax:'z'});B.box(0,2.04,-.35,.2,.22,.55,C.negro)}
    B.box(-.4,1.82,-1.35,.7,.3,.5,'#5d5340',L.tela);B.box(.45,1.82,-1.3,.5,.35,.6,C.verO,L.tela);B.cyl(0,1.1,-2.3,.42,.22,12,'#262624',0,{ax:'z'});
    for(const[a,b]of[[-1,1.45],[1,1.45],[-1,-1.4],[1,-1.4]])VH.rueda(B,a*.95,.5,b,.5,.34,'#8b7f61')},
  guagua(B,c='#c9a03a'){B.box(0,.45,0,2.4,1,8.2,c,L.chapa);B.tbox(0,1.45,0,2.4,1,8.1,2.25,7.9,'#2b3338',L.vidrio,{j:0});B.box(0,2.45,0,2.3,.2,7.95,'#d9d5c8',L.chapa);for(const k of[-1,1]){for(let i=0;i<8;i++)B.box(k*1.18,1.45,-3.6+i*1.03,.08,1,.12,'#d9d5c8',L.chapa);B.box(k*1.21,.95,0,.03,.22,8,'#d9d5c8',L.chapa);B.box(k*.85,.75,4.1,.35,.25,.06,'#e6dfc8')}B.box(0,.4,4.12,2.3,.25,.15,C.osc);
    for(let i=0;i<3;i++)B.box(rrB(B,-.5,.5),2.65,-2+i*1.8,1.2,.45,.9,['#7a5b3c','#4f5b46','#8d8168'][i],L.tela,{ry:.2});for(const[a,b]of[[-1,2.6],[1,2.6],[-1,-2.5],[1,-2.5]])VH.rueda(B,a*1.08,.48,b,.48,.3)},
  camion(B,c='#5c6b74'){B.box(0,.7,1.0,2.3,.25,7,C.osc,L.chapa);B.tbox(0,.6,3.4,2.3,1.9,2,2.15,1.6,c,L.chapa,{oz:-.15});B.box(0,1.6,4.32,1.9,.7,.05,'#2b3338',L.vidrio,{rx:-.15});B.box(0,.95,-.6,2.4,2.4,5.4,'#b7b1a2',L.zinc);for(const b of[3.3,-1,-2.2])for(const a of[-1,1])VH.rueda(B,a*1,.5,b,.5,.34)},
  moto(B,c=C.rojo){for(const k of[.68,-.68])VH.rueda(B,0,.33,k,.33,.1);B.beam([0,.35,-.6],[0,.78,.35],.13,c,L.chapa);B.box(0,.62,.12,.26,.26,.5,c,L.chapa);B.box(0,.76,-.35,.26,.1,.7,C.negro);B.beam([0,.33,.68],[0,1.05,.42],.06,'#999');B.box(0,1.03,.42,.7,.05,.05,C.negro);B.box(0,.4,0,.24,.3,.35,'#777',L.chapa)}
};
const rrB=(B,a,b)=>B.rnd.r(a,b);

/* --- edificios del campamento. Frente hacia +z. (B, nivel) --- */
function bloque(B,x,z,w,h,d,c,l,o={}){B.box(x,o.y||0,z,w,h,d,c,l,{top:'#a7a297',tl:L.hormigon});const y=(o.y||0)+h;if(o.par!==0){const t=.22,ph=o.par||.5;B.box(x,y,z+d/2-t/2,w+.1,ph,t+.1,o.pc||c,l);B.box(x,y,z-d/2+t/2,w+.1,ph,t+.1,o.pc||c,l);B.box(x+w/2-t/2,y,z,t+.1,ph,d,o.pc||c,l);B.box(x-w/2+t/2,y,z,t+.1,ph,d,o.pc||c,l)}
  for(const q of o.zoc===0?[]:[1])B.box(x,o.y||0,z,w+.14,.35,d+.14,C.horO,L.hormigon)}
function ventanas(B,x,z,w,d,ys,nf,ns,ww=.9,wh=.95){for(const y of ys){for(let i=0;i<nf;i++){const a=x-w/2+w*(i+.5)/nf;K.ventana(B,a,y,z+d/2+.03,ww,wh,0,(i+ys.indexOf(y))%2===0);K.ventana(B,a,y,z-d/2-.03,ww,wh,PI,0)}for(let i=0;i<ns;i++){const a=z-d/2+d*(i+.5)/ns;K.ventana(B,x+w/2+.03,y,a,ww,wh,PI/2,(i+1+ys.indexOf(y))%2===0);K.ventana(B,x-w/2-.03,y,a,ww,wh,-PI/2,0)}}}
const ED={
  comando(B,n){
    bloque(B,-1.7,-.7,5.4,6.2+(n>3?1.4:0),5.6,'#b7ab93',L.estuco);const H=6.2+(n>3?1.4:0);ventanas(B,-1.7,-.7,5.4,5.6,n>3?[1.2,3.9,5.9]:[1.2,4],3,3);
    B.box(-1.7,3.1,-.7,5.6,.22,5.8,C.horO,L.hormigon);K.puerta(B,-2.6,2.14,0,'#4b5648',1.3);B.box(-2.6,2.5,2.9,2.4,.1,1.4,C.zinc,L.zinc,{rx:.16,bot:1});
    bloque(B,3,.6,4,3.2,5,C.lad,L.ladrillo,{par:.25,pc:C.horO});ventanas(B,3,.6,4,5,[1.25],2,2,1,1.1);
    // helipuerto rodeado de sacos
    B.cyl(3,3.45,.6,1.75,.05,24,'#7c7b74',L.hormigon);for(const[a,w,d]of[[-.5,.18,1.5],[.5,.18,1.5],[0,1,.18]])B.box(3+a,3.5,.6,w,.02,d,'#e9e4d2',0,{j:0});for(let i=0;i<24;i+=2)B.box(3+Math.cos(i/24*TAU)*1.6,3.5,.6+Math.sin(i/24*TAU)*1.6,.3,.02,.1,'#e0b93e',0,{ry:-i/24*TAU+PI/2,j:0});
    B.push(3,3.4,.6);K.saco(B,0,2.2,3.8,n>1?3:2);K.saco(B,1.85,0,4.4,n>1?3:2,PI/2);B.pop();
    // techo
    K.antena(B,-3.6,H,-2.6,2.6+n*.5);K.plato(B,-.1,H+.05,-2.2,n>2?1.25:.95,.7);K.solar(B,-2.2,H+.05,.4,2.4,1.5,0);if(n>2)K.solar(B,.1,H+.05,.5,1.6,1.5,0);K.ac(B,-3.6,H,.9);
    if(n>1){B.push(-1.7,H-.05,-.7);K.saco(B,0,2.9,5,2);B.pop()}
    K.parasol(B,.6,4,3,2.2,2.1,0);K.caja(B,.2,0,3.7,.8,.3);K.caja(B,1.1,0,4.1,.7,-.2);K.caja(B,.5,.64,3.8,.6,.6);K.barril(B,4.6,3.6,C.verde);K.barril(B,3.9,3.75,C.verO);K.ac(B,1.1,1,3.2);
    B.push(-5.1,0,-.8);K.tanque(B,0,-1.4,.7,1.7,'#a5a79f');if(n>1)K.tanque(B,0,.5,.7,1.7,'#a5a79f');B.pop();if(n>2)K.saco(B,-3,3.9,3,3);
    // bandera dominicana
    B.cyl(.55,H,1.7,.045,3,6,'#c9c9c2',L.chapa);bandera(B,.6,H+1.9,1.7,1.6,1.05);
  },
  cuartel(B,n){const h=n>2?5.4:3.1;bloque(B,-.4,-.3,5.2,h,3.9,'#a9a294',L.hormigon,{par:.35});ventanas(B,-.4,-.3,5.2,3.9,n>2?[1.1,3.6]:[1.1],3,2);K.puerta(B,-.4,1.72,0,'#5d5648',1.1);
    if(n>2)B.box(-.4,2.75,-.3,5.35,.2,4.05,C.horO,L.hormigon);K.solar(B,-1.6,h+.05,-.2,2,1.5);if(n>1)K.solar(B,.9,h+.05,-.2,2,1.5);K.tanque(B,-2.4,-1.5,.35,.7,'#c6c3b6',h);
    B.box(2.75,0,-.3,.9,2.3,3,C.zinc,L.zinc);B.box(2.8,2.3,-.3,1.3,.09,3.4,C.zinc,L.zinc,{rz:-.15,bot:1});K.barril(B,1.7,2.1,C.azul);K.barril(B,2.4,2.2,C.oxi);K.tendedero(B,-2.4,2.6,2.6,.25);K.caja(B,-3.4,0,.8,.7,.4);if(n>3){B.push(-.4,h,-.3);K.saco(B,0,1.9,4.5,2);B.pop();K.antena(B,1.6,h,-1.4,2.2)}},
  agua(B,n){B.box(0,0,0,4.2,.35,3.4,C.horO,L.hormigon);const N=n>2?3:2;for(let i=0;i<N;i++)K.tanque(B,(i-(N-1)/2)*(N>2?1.35:1.8),-.5,N>2?.65:.8,1.9+n*.22,'#8c9fa6',.35);
    B.box(0,.35,.75,2.6,.12,.12,'#5e666a',L.chapa);B.cyl(1.4,.35,.75,.07,1.3,6,'#5e666a');K.barril(B,-1.6,1.2,'#2f68a0',.35);K.barril(B,1.7,1.3,'#2f68a0');K.caja(B,.3,.35,1.1,.5,.2);if(n>1)K.solar(B,.6,.35,1.1,1.5,.9);if(n>3){B.beam([-1.9,.35,-1.5],[-1.9,4,-1.5],.12,C.madO,L.madera);B.beam([1.9,.35,-1.5],[1.9,4,-1.5],.12,C.madO,L.madera);B.box(0,4,-.6,4.4,.09,2.4,C.zinc,L.zinc,{rx:.12,bot:1})}},
  huerto(B,n){B.box(0,0,0,7.4,.12,5.8,'#6b5138',L.tierra);for(const[x,z,w,r]of[[0,2.9,7.4,0],[0,-2.9,7.4,0],[3.7,0,5.8,1],[-3.7,0,5.8,1]]){B.push(x,0,z,r*PI/2);for(let i=0;i<=w/1.2;i++)B.box(-w/2+i*1.2,0,0,.12,.95,.12,C.madO,L.madera);B.box(0,.35,0,w,.13,.06,C.mad,L.madera);B.box(0,.7,0,w,.13,.06,C.mad,L.madera);B.pop()}
    const G2=Math.min(3,1+(n>>1));for(let g=0;g<G2;g++){B.push(2.4-g*1.75,.1,-1.3);inver(B,1.5,2.7);B.pop()}
    const r=B.rnd;for(let f=0;f<4;f++){const z=.75+f*.55;B.box(-.1,.08,z,6.4,.16,.34,'#5a412b',L.tierra);for(let i=0;i<11;i++){const x=-3.1+i*.6,g=r.p(['#5f8f3a','#78a044','#4f7d35']);for(let k=0;k<4;k++){const a=k*1.6+r();B.beam([x,.22,z],[x+Math.cos(a)*.2,.22+r.r(.18,.34),z+Math.sin(a)*.2],.12,g,L.hoja,{t2:.02})}if(f%2&&r()<.6)B.sph(x+.08,.34,z+.08,.08,f===1?'#d2402a':'#e08a2c',0,{n:6,m:4})}}
    if(G2<3){const x0=-1.2-(G2-1)*1.2;for(let i=0;i<4;i++)V.mata(B,x0-.2+((i%2)*.9),-.6-(i>>1)*1,.6,'#5f8439')}K.barril(B,-3.1,-2.3,'#2f68a0',.1);if(n>3)K.tanque(B,-2.3,-2.2,.45,1.6,'#8c9fa6',.1)},
  taller(B,n){for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]])B.box(a*2.7,0,b*2,.18,3+(b<0?.7:0),.18,C.madO,L.madera);B.box(0,3.25,0,6.2,.1,4.9,'#9fa6a4',L.zinc,{rx:.17,bot:1});B.box(0,0,-2.05,5.5,3.3,.1,'#7f8b8c',L.zinc);B.box(2.75,0,-.4,.1,3,3.3,'#6f8496',L.zinc);B.box(-2.75,0,-1.2,.1,3.1,1.7,'#8d8576',L.zinc);
    B.box(0,0,0,5.4,.06,4.2,C.horO,L.hormigon);K.solar(B,-1.3,3.45,.1,1.7,1.3,0,.3);if(n>2)K.solar(B,.7,3.45,.1,1.7,1.3,0,.3);
    B.box(1.4,0,-1.55,2.3,.95,.8,C.mad,L.madera);B.box(1.2,.95,-1.6,.3,.25,.3,C.rojo);B.box(1.9,.95,-1.5,.5,.12,.3,C.osc);for(let i=0;i<5;i++)B.box(.6+i*.4,1.7,-1.96,.08,.5+.1*(i%3),.05,'#8b8f8d');
    B.push(-1.2,0,.3,.25);VH.carro(B,'#8a7646',{abierto:1});B.pop();K.barril(B,3.2,1.4,C.azul);K.barril(B,3.2,.6,C.oxi);K.llanta(B,3.15,0,2.2);K.llanta(B,3.15,.25,2.2);if(n>1){K.caja(B,-3.3,0,1.2,.8,.2);K.caja(B,-3.3,0,.2,.7,-.2)}for(let i=0;i<3+n;i++)B.beam([3.1+i*.1,0,-1.2+i*.15],[2.85,2.4,-1+i*.12],.1,C.mad,L.madera);if(n>3)K.antena(B,2,3.6,-1.4,1.6);
    B.box(0,2.62,2.1,1.7,.55,.08,'#3a3d38',L.chapa);B.box(0,2.72,2.15,1.4,.08,.04,'#e0912f',0,{ex:2});B.box(0,2.92,2.15,1.1,.08,.04,'#e0912f',0,{ex:2})},
  enfermeria(B,n){B.box(0,0,0,5.2,2.9,4,'#cfcabb',L.estuco);B.gable(0,2.9,0,5.2,1.35,4,'#c3c7c4',L.zinc,'#cfcabb',L.estuco,.35);B.box(0,0,0,5.35,.35,4.15,C.horO,L.hormigon);ventanas(B,0,0,5.2,4,[1.15],3,2);B.box(0,0,2.02,1.5,2.4,.1,'#cfcabb',L.estuco);K.puerta(B,0,2.08,0,'#4f7b72',1.2);
    const cruz=(s)=>{B.box(0,0,0,s,s*.3,.07,'#2f9a5c',0,{j:0});B.box(0,-s*.35,.005,s*.3,s,.07,'#2f9a5c',0,{j:0})};B.push(-1.75,2.35,2.06);B.box(0,-.35,0,1,1,.06,'#eceadf');B.push(0,0,.02);cruz(.75);B.pop().pop();
    B.push(1.45,3.75,1.02,0,-(PI/2-.594),0);B.box(0,-.7,0,1.7,1.7,.05,'#eceadf');B.push(0,0,.03);cruz(1.3);B.pop().pop();B.push(-.9,3.32,1.1,0,-.0);K.solar(B,0,0,0,1.8,1.2,0,.59);B.pop();if(n>2){B.push(-.9,3.32,-1.2);K.solar(B,0,0,0,1.8,1.2,PI,.59);B.pop()}
    if(n>1){B.box(3.35,0,-.4,1.5,2.1,2.6,'#c4bfb0',L.estuco);B.box(3.4,2.1,-.4,1.9,.1,3,C.zinc,L.zinc,{rz:-.12,bot:1});K.ventana(B,4.13,.9,-.4,.8,.8,PI/2)}K.ac(B,2.8,0,1.6,PI/2);K.caja(B,-3,0,1.4,.7,.2,'#c9c2ae');K.caja(B,-3,.56,1.35,.55,.5,'#c9c2ae');if(n>3)K.parasol(B,0,3.4,3,2,2.2,0,'#cfcabb')},
  almacen(B,n){B.box(0,0,0,5.4,2.6+n*.15,4.2,'#8c9896',L.zinc);B.gable(0,2.6+n*.15,0,5.4,1.1,4.2,'#a39a88',L.zinc,'#8c9896',L.zinc,.3);B.box(0,0,2.1,2.5,2.3,.1,'#6d746f',L.zinc);B.box(0,2.3,2.12,2.8,.16,.14,C.osc);B.box(0,0,0,5.5,.3,4.3,C.horO,L.hormigon);
    for(let i=0;i<2+n;i++)K.caja(B,-2.4+(i%3)*.85,i>2?.66:0,2.75+(i%2)*.1,.8,.15*(i%3));K.barril(B,2.2,2.6,C.oxi);K.barril(B,2.8,2.4,C.verde);if(n>1)B.box(3.1,0,-.3,.6,1.2,2.6,C.mad,L.madera);if(n>2)K.solar(B,0,3.4,1.2,3,1.2,0,.5)},
  aserradero(B,n){for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]])B.cyl(a*2.2,0,b*1.5,.12,2.8+(b<0?.6:0),6,C.madO,L.hoja);B.box(0,3.05,0,5.1,.1,3.8,C.oxi,L.zinc,{rx:.18,bot:1});B.box(-.2,0,0,2.6,.85,1,C.mad,L.madera);B.cyl(-.2,.9,0,.5,.05,16,'#c5c8c6',L.chapa,{ax:'z'});K.tronco(B,-.9,.0,0,1);
    for(let i=0;i<3+n;i++){B.push(3.1,.25+(i>3?.45:0),-1.3+(i%4)*.5,PI/2);B.cyl(0,0,0,.24,2.4,8,C.madO,L.hoja,{ax:'x',top:'#c39c69',tl:L.madera});B.pop()}for(let i=0;i<3+n*2;i++)B.box(-2.9,.05+i*.12,.1,1,.1,2.8,i%2?C.mad:'#b58d5c',L.madera,{ry:(i%3-1)*.05});V.roca(B,1.6,1.7,.4)},
  torre(B,n){const h=3.2+n*.35;for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]])B.beam([a*1.2,0,b*1.2],[a*.95,h,b*.95],.2,n>2?'#777a76':C.madO,n>2?L.chapa:L.madera);
    for(const[a,b,c,d]of[[-1,1,1,1],[1,1,1,-1],[1,-1,-1,-1],[-1,-1,-1,1]]){B.beam([a*1.18,.1,b*1.18],[c*1,h-.3,d*1],.09,C.madO,L.madera);B.beam([c*1.18,.1,d*1.18],[a*1,h-.3,b*1],.09,C.madO,L.madera)}
    cabina(B,h,n)},
  // decoración
  fogata(B){K.fogata(B,0,0);K.tronco(B,0,1.7,0);K.tronco(B,-1.8,-.3,PI/2-.3);K.caja(B,1.7,0,-.4,.6,.4)},
  sacos(B){K.saco(B,0,.0,3.4,4)},
  erizo(B){K.erizo(B,-.9,0,.3);K.erizo(B,.9,.1,1.1)},
  palma(B){V.palma(B,0,0,5.2);V.mata(B,.5,.4,.5);V.roca(B,-.5,.4,.5)},
  arbol(B){V.frondoso(B,0,0,5)},
  jeep(B){VH.jeep(B)},
  farol(B){K.lampara(B,0,-.4,0)},
  bandera(B){B.cyl(0,0,0,.5,.4,8,C.horO,L.hormigon);B.cyl(0,.3,0,.07,5.6,7,'#d0d0c8',L.chapa);B.sph(0,5.95,0,.12,'#d9b64a');bandera(B,.06,4.3,0,2.3,1.5)},
  tienda(B){for(const k of[1,-1]){const p=[[-1.6,0,k*1.3],[1.6,0,k*1.3],[1.6,1.9,0],[-1.6,1.9,0]];B.quad(k>0?p:[p[1],p[0],p[3],p[2]],C.verde,L.tela);}B.tri([-1.6,0,-1.3],[-1.6,0,1.3],[-1.6,1.9,0],C.verO,L.tela);B.tri([1.6,0,1.3],[1.6,0,-1.3],[1.6,1.9,0],'#1b1d18',L.tela);B.box(0,0,0,3,.05,2.5,'#4a4636',L.tela);K.caja(B,1.9,0,1.3,.5,.3)}
};
function bandera(B,x,y,z,w,h){const n=8,F=(u,v)=>[x+u*w,y+v*h,z];const col=(u,v)=>{const cu=Math.abs(u-.5)<.08,cv=Math.abs(v-.5)<.12;return cu||cv?'#f2f0ea':(u<.5)===(v>.5)?'#1d3f86':'#c22531'};
  const U=[0,.14,.28,.42,.58,.72,.86,1],Vv=[0,.38,.62,1];for(let i=0;i<U.length-1;i++)for(let j=0;j<3;j++){const a=U[i],b=U[i+1],c=Vv[j],d=Vv[j+1],k=hex(col((a+b)/2,(c+d)/2));for(const s of[1,-1]){const q=[[a,c],[b,c],[b,d],[a,d]];const o=s>0?[0,1,2,0,2,3]:[0,2,1,0,3,2];for(const e of o){const p=F(...q[e]);B.vt(p[0],p[1],p[2],0,0,s,k,q[e][0],0,L.liso,4)}}}}
function inver(B,w,d){const c='#c9d6cf',H=1.35;for(const x of[-w/2,w/2])for(let i=0;i<=3;i++)B.box(x,0,-d/2+i*d/3,.06,H,.06,c);for(let i=0;i<=3;i++){const z=-d/2+i*d/3;B.beam([-w/2,H,z],[0,H+.55,z],.06,c);B.beam([w/2,H,z],[0,H+.55,z],.06,c)}for(const x of[-w/2,w/2]){B.box(x,H,0,.06,.06,d,c);B.box(x,.7,0,.04,.04,d,c)}B.box(0,H+.53,0,.07,.07,d,c);
  const g='#8fb8ac';for(const k of[-1,1]){B.push(k*w/2*.97,.05,0,k*PI/2);B.box(0,0,0,d-.08,H-.05,.02,g,L.vidrio);B.pop();B.push(k*w/4,H+.26,0,k*PI/2,0.633,0);B.box(0,-.01,0,d-.08,.02,hyp(w/2,.55),g,L.vidrio);B.pop()}B.box(0,.05,d/2-.02,w-.08,H,.02,g,L.vidrio);B.box(0,.05,-d/2+.02,w-.08,H,.02,g,L.vidrio);
  for(let i=0;i<5;i++)B.box(0,.1,-d/2+.3+i*(d-.6)/4,w+.02,.22,.16,'#5f8f3a',L.hoja)}
function cabina(B,h,n){const c=n>2?'#8b8f8a':'#9a917f',l=n>2?L.chapa:L.zinc;B.box(0,h,0,2.9,.16,2.9,C.madO,L.madera,{bot:1});for(const[x,z,r]of[[0,1.38,0],[0,-1.38,PI],[1.38,0,PI/2],[-1.38,0,-PI/2]]){B.push(x,h+.16,z,r);B.box(0,0,0,2.8,.75,.09,c,l);B.box(0,.75,0,2.8,.09,.14,C.osc);B.box(0,1.3,0,2.8,.1,.09,c,l);B.box(-1.36,0,0,.1,1.75,.1,C.osc);B.box(0,.84,-.02,.07,.5,.07,C.osc);B.pop()}
  B.box(0,h+.95,0,2.45,.5,2.45,'#28333a',L.vidrio);B.tbox(0,h+1.72,0,3.3,.32,3.3,2.2,2.2,n>2?'#6e736d':C.zinc,L.zinc,{bot:1});B.cyl(.7,h+2,-.6,.03,1.5,5,C.osc);B.box(0,h+1.45,1.5,.4,.28,.22,C.osc);B.box(0,h+1.48,1.62,.32,.22,.03,'#fff0c0',0,{ex:2});B.push(0,h+.9,1.4);K.saco(B,0,.05,2.2,1);B.pop();
  B.beam([1.35,0,1.75],[1.35,h,1.42],.07,'#777');B.beam([.95,0,1.75],[.95,h,1.42],.07,'#777');for(let i=1;i<h/.42;i++){const t=i*.42/h;B.box(1.15,i*.42,lerp(1.75,1.42,t),.4,.05,.05,'#777')}}
/* muralla */
const MUR=26;
function muralla(B,n){const h=2.7+(n>4?.6:0);const seg=(x,z,ry,w)=>{B.push(x,0,z,ry);B.box(0,0,0,w,h,.36,n>3?'#a8aaa6':C.hor,L.hormigon,{j:.16});B.box(0,0,0,w,.45,.62,C.horO,L.hormigon);B.box(0,h,0,w,.14,.5,C.horO,L.hormigon);B.box(-w/2,0,0,.46,h+.35,.52,C.hor,L.hormigon);if(n>2)for(let i=0;i<2;i++)B.box(-w/4+i*w/2,.5,.22,1.3,h-.9,.08,'#7d837f',L.chapa);B.pop()};
  const W=MUR*2,g=2.9;for(const[ax,s]of[[0,1],[0,-1],[1,1],[1,-1]]){for(const k of[-1,1])for(let i=0;i<6;i++){const w=(MUR-g)/6,a=k*(g+w*(i+.5)),out=s>0?0:PI;ax?seg(s*MUR,a,PI/2*s,w):seg(a,s*MUR,out,w);
      const p1=k*(g+w*i),p2=k*(g+w*(i+1));K.alambre(B,ax?[s*MUR,p1]:[p1,s*MUR],ax?[s*MUR,p2]:[p2,s*MUR],h+.42,n>1?.27:.17);
      if((i===1||i===3)&&(k*s>0||n>1)){B.push(ax?s*(MUR+.75):a,0,ax?a:s*(MUR+.75),ax?PI/2:0);K.saco(B,0,0,3.2,n>1?4:3);B.pop()}
      if(n>2&&i%2===0){B.push(ax?s*(MUR+3.4):a,0,ax?a:s*(MUR+3.4));K.erizo(B,0,0,i,1);B.pop()}}
    // postes de los portones
    for(const k of[-1,1]){const x=ax?s*MUR:k*g,z=ax?k*g:s*MUR;B.box(x,0,z,.85,h+.9,.85,C.hor,L.hormigon);B.box(x,h+.9,z,1,.16,1,C.horO,L.hormigon);B.box(x,h+1.06,z,.3,.3,.3,'#ffdca0',0,{ex:2})}}
  for(const[a,b]of[[1,1],[1,-1],[-1,1],[-1,-1]]){B.box(a*MUR,0,b*MUR,1,h+.8,1,C.hor,L.hormigon);B.box(a*MUR,h+.8,b*MUR,1.15,.15,1.15,C.horO,L.hormigon);B.cyl(a*MUR,h+.9,b*MUR,.05,.8,5,C.osc);B.box(a*MUR,h+1.6,b*MUR,.5,.32,.3,C.osc);B.box(a*MUR,h+1.63,b*MUR+.17,.4,.24,.03,'#fff0c0',0,{ex:2})}
  // torres gemelas de la puerta principal
  for(const k of[-1,1]){B.push(k*4.9,0,MUR+.2);B.box(0,0,0,2.7,4,2.7,C.hor,L.hormigon);B.box(0,0,0,2.9,.5,2.9,C.horO,L.hormigon);cabina(B,4,Math.max(3,n));B.pop();K.saco(B,k*7.8,MUR+1.7,2.6,3)}
  B.box(0,4.0,MUR,7.4,.14,.9,'#6c706b',L.chapa,{bot:1});for(const q of[-.42,.42]){B.box(0,4.75,MUR+q,7.4,.06,.06,'#6c706b');for(let i=0;i<8;i++)B.box(-3.4+i*.97,4.1,MUR+q,.05,.7,.05,'#6c706b')}}
function porton(B,n){for(const k of[-1,1]){B.push(k*1.25,0,0);B.box(0,.1,0,2.4,2.5,.14,n>2?'#6f7774':'#8b7a66',L.chapa);for(const y of[.15,1.25,2.45])B.box(0,y,.09,2.4,.14,.1,C.osc,L.chapa);B.beam([-1.1,.3,.1],[1.1,2.4,.1],.1,C.osc,L.chapa);B.box(0,.15,-.09,2.4,.14,.1,C.osc);B.box(0,2.45,-.09,2.4,.14,.1,C.osc);B.pop()}}

/* --- personajes: 11 huesos ---
 0 torso 1 cabeza 2/3 brazo izq 4/5 brazo der 6/7 pierna izq 8/9 pierna der 10 arma */
const PIEL=['#f0c8a4','#dba67c','#bf8557','#96613c','#6e4529','#4c2f1e'],PELO=['#17130f','#3b2616','#6d4522','#b98a45','#8d8a84','#9c3b22'],ROPA=['#4d5a3c','#a23a2c','#2f5579','#c08a35','#34363a','#c9c3b3','#6a4a7c','#2f7d78'],PANT=['#4a4b45','#2f3d52','#6f5f43','#23252a','#3f4a33','#7a6a5c'];
function humano(o){const B=new MB();B.rnd=RNG(o.sd||3);const p=PIEL[o.piel]||o.pielC,z=o.zombi,ro=o.ropaC||ROPA[o.ropa],pa=o.pantC||PANT[o.pant],bo=o.bota||'#2c241d',g=o.gordo||1,fem=o.cuerpo===1,w=fem?.88:1;const J={j:.03};
  // torso
  B.ex=0;B.cyl(0,0,0,.2*g,.22,10,pa,L.tela,{rt:.2*g});B.push(0,0,0);B.T[10]=.72;B.cyl(0,.16,0,.215*g*w,.3,12,ro,L.tela,{rt:.26*g*w});B.cyl(0,.46,0,.26*g*w,.14,12,ro,L.tela,{rt:.13});if(g>1.2)B.sph(0,.26,.12,.3,ro,L.tela);if(fem)B.sph(0,.42,.13,.17,ro,L.tela,{sx:1.15,sy:.75,n:10});B.pop();
  B.box(0,.13,0,.44*g*w,.07,.32*g,'#2a211a',0,J);B.box(0,.13,.155*g,.09,.08,.03,'#b9a467',0,J);B.cyl(0,.56,0,.075,.13,8,p);
  if(o.chaleco){const c=o.chalC||'#5e5238';B.tbox(0,.2,0,.5*w,.36,.36,.46*w,.32,c,L.tela,J);for(let i=0;i<3;i++)B.box(-.14+i*.14,.23,.19,.11,.14,.06,'#463c28',L.tela,J);B.box(.13,.44,.17,.1,.07,.03,'#2a2c24',0,J)}
  if(o.mochila){B.tbox(0,.14,-.26,.36,.42,.2,.3,.16,o.mochC||'#6d5b3b',L.tela,J);B.box(0,.2,-.38,.26,.18,.07,'#54462e',L.tela,J);B.cyl(0,.6,-.26,.08,.4,8,'#7c8064',L.tela,{ax:'x'})}
  // cabeza
  B.ex=1;B.sph(0,.15,0,.158,p,0,{sy:1.14,sz:1.04,n:12,m:9});B.box(0,.11,.16,.035,.05,.03,p,0,J);if(z){for(const k of[-1,1])B.sph(k*.06,.17,.142,.026,'#ffd45a',0,{ex:1,n:6,m:4});B.box(0,.045,.145,.1,.05,.03,'#3a0d0a',0,J);B.box(.07,.1,.13,.05,.09,.04,'#5a1511',0,J)}
  else{for(const k of[-1,1]){B.sph(k*.058,.17,.143,.024,'#f4f1ea',0,{n:6,m:4});B.sph(k*.058,.17,.16,.014,'#1a1512',0,{n:6,m:4});B.box(k*.058,.21,.148,.06,.013,.02,PELO[o.pcol||0],0,J)}B.box(0,.06,.148,.07,.014,.015,'#8a4a3c',0,J)}
  const h=PELO[o.pcol||0],e=o.pelo|0,gor=o.gorro|0; // pelo: 0 corto 1 rapado 2 largo 3 afro 4 cresta 5 moño
  if(gor!==1&&gor!==2){if(e===0)B.sph(0,.185,-.018,.168,h,L.hoja,{sy:1.02,n:10,m:6,half:1});if(e===0||e===2||e===5)B.sph(0,.17,-.04,.165,h,L.hoja,{n:10,m:7,sy:1.05,sz:.92});if(e===3)B.sph(0,.235,-.06,.205,h,L.hoja,{n:12,m:8,jit:.05});if(e===4)for(let i=0;i<6;i++)B.box(0,.27+Math.sin(i/5*PI)*.05,.1-i*.05,.05,.13,.05,h,L.hoja,J);if(e===5)B.sph(0,.33,-.1,.085,h,L.hoja,{n:8})}
  if(e===2)B.tbox(0,-.1,-.13,.24,.3,.08,.28,.12,h,L.hoja,J);if(e===1&&!gor)B.sph(0,.165,-.012,.163,h,L.liso,{half:1,sy:1.12,n:10,m:6});
  if(gor===1){const c=o.gorC||'#a23a2c';B.sph(0,.19,-.005,.176,c,L.tela,{half:1,n:12,m:6});B.tbox(0,.19,.2,.22,.025,.2,.2,.18,c,L.tela,J)}
  if(gor===2){const c=o.gorC||'#4c553b';B.sph(0,.165,-.01,.2,c,0,{half:1,n:12,m:6,sy:1});B.cyl(0,.15,-.01,.205,.035,12,'#33392a');for(const k of[-1,1])B.box(k*.165,.02,.01,.02,.16,.05,'#33392a',0,J)}
  if(gor===3){const c=o.gorC||'#a23a2c';B.cyl(0,.19,-.01,.172,.055,12,c,L.tela);B.box(0,.15,-.19,.09,.12,.03,c,L.tela,J)}
  if(o.barba)B.sph(0,.055,.052,.115,h,L.hoja,{n:8,m:5,sy:.85,sz:.95});if(o.masc){B.sph(0,.07,.075,.11,'#3b3f40',L.tela,{n:8,m:5});}if(o.gafas){for(const k of[-1,1])B.box(k*.06,.145,.155,.09,.055,.03,'#15171a',L.vidrio,J)}
  // extremidades (hueso con origen en la articulación, cuelga hacia -y)
  const lim=(b,r1,r2,l,c,ly)=>{B.ex=b;B.cyl(0,-l,0,r2,l,8,c,ly,{rt:r1});B.sph(0,0,0,r1*1.03,c,ly,{n:8,m:5});B.sph(0,-l,0,r2*1.02,c,ly,{n:7,m:4})};
  for(const[a,f]of[[2,3],[4,5]]){lim(a,.078*g*w,.066*g*w,.25,ro,L.tela);const man=o.manga||z&&a===2;lim(f,.06*g*w,.046*g,.21,man?p:o.manga===0?ro:p,man?0:L.liso);B.sph(0,-.26,0,.056,o.guante?'#2a2622':p,0,{n:7,m:5,sy:1.2});if(z&&a===2)B.cyl(0,-.17,0,.062,.07,7,'#6a1612')}
  for(const[a,f]of[[6,7],[8,9]]){lim(a,.106*g*w,.084*g,.36,pa,L.tela);lim(f,.08*g,.062*g,.36,z&&f===9?p:pa,L.tela);B.cyl(0,-.4,0,.075,.18,8,bo);B.tbox(0,-.42,.045,.13,.1,.27,.11,.2,bo,0,J)}
  if(z){B.ex=0;B.push(.08,.33,.16);B.sph(0,0,0,.09,'#5a1410',0,{sz:.4,n:7,m:5,jit:.2});B.pop();if(o.sd%2)B.box(-.1,.2,.17,.12,.16,.02,'#4a1210',0,J)}
  // arma
  B.ex=10;arma(B,o.arma);return mesh(B)}
function arma(B,t,parte){if(t==='pistola'||t==='rifle'||t==='mira'){const e=B.ex;armaFoto(B,t,parte);B.ex=e;return}const n='#26282a',J={j:.03};if(t==='pistola'){B.box(0,-.005,.10,.044,.062,.27,n,L.chapa,{j:.03,bot:1});B.box(0,-.032,.09,.038,.03,.22,'#34373a',0,{j:.03,bot:1});B.box(0,-.165,.0,.04,.15,.075,'#2c2a27',L.tela,{rx:.22,j:0,bot:1});B.box(0,-.085,.075,.012,.012,.08,n,0,J);B.box(0,-.08,.115,.012,.05,.012,n,0,J);B.box(0,.056,.21,.012,.016,.014,n,0,J);B.box(0,.056,-.02,.03,.016,.014,n,0,J)}
  else if(t==='rifle'){const g='#4d5340';B.cyl(0,.012,.64,.014,.32,8,n,L.chapa,{ax:'z'});B.cyl(0,.012,.79,.022,.08,8,n,L.chapa,{ax:'z'});B.box(0,-.032,.37,.062,.078,.32,g,0,{j:.03,bot:1});for(let k=0;k<5;k++)B.box(0,-.02,.25+k*.06,.066,.03,.03,n,0,J);B.box(0,-.05,.09,.052,.1,.26,n,L.chapa,{j:.03,bot:1});B.box(0,.042,.17,.026,.022,.46,n,0,J);
    B.box(0,-.19,-.045,.038,.15,.06,g,0,{rx:.28,j:0,bot:1});B.box(0,-.105,.035,.012,.012,.085,n,0,J);B.box(0,-.17,.13,.034,.13,.075,'#33362e',L.chapa,{rx:-.1,j:0,bot:1});B.box(0,-.25,.146,.034,.1,.075,'#33362e',L.chapa,{rx:-.24,j:0,bot:1});
    B.cyl(0,-.005,-.12,.022,.2,8,n,L.chapa,{ax:'z'});B.tbox(0,-.1,-.27,.044,.13,.16,.044,.2,g,0,{j:.03,bot:1});B.box(0,-.105,-.36,.046,.145,.018,'#1c1d1c',0,{j:.03,bot:1});B.box(0,.062,.1,.05,.058,.1,n,0,{j:.03,bot:1});B.box(0,.012,.5,.012,.10,.016,n,0,{j:.03,bot:1})}
  else if(t==='escopeta'){B.cyl(0,.03,.38,.028,.85,7,n,L.chapa,{ax:'z'});B.box(0,-.03,.42,.06,.06,.26,'#6b4a2c',L.madera,J);B.box(0,-.02,.03,.06,.1,.24,n,0,J);B.box(0,-.07,-.22,.05,.12,.3,'#6b4a2c',L.madera,{rx:.18,j:0})}
  else if(t==='machete'){B.box(0,-.03,.02,.04,.06,.16,'#4a3323',L.madera,J);B.tbox(0,-.04,.36,.018,.09,.56,.014,.5,'#c4c8c8',L.chapa,J)}
  else if(t==='metra'){B.cyl(0,.03,.6,.035,.75,8,n,L.chapa,{ax:'z'});B.box(0,-.05,.14,.1,.16,.5,'#3b3f38',0,J);B.box(.1,-.14,.14,.14,.16,.18,'#5d6340',0,J);B.box(0,-.05,-.26,.05,.13,.28,n,0,J)}}
const HB=[];for(let i=0;i<4;i++)HB.push(new Float32Array(16));
function pose(c,t){ // calcula los huesos
  const b=c.bones||(c.bones=new Float32Array(176)),S=(c.esc||1)*1.24,w=c.fase||0,v=clamp((c.vel||0)/4,0,1.15),z=c.zombi;const set=(i,m)=>b.set(m,i*16),A=HB[0],Q=HB[1],T=HB[2],U=HB[3];
  const s=Math.sin(w),k=Math.cos(w),idle=Math.sin(t*1.8+(c.off||0));let fall=0,sink=0;if(c.muerto!=null){fall=sst(0,.45,c.muerto)*1.5;sink=sst(4,6,c.muerto)*.7}
  let ry=c.ry,rx=0,y=0;if(c.rueda>0){const q=1-c.rueda/.42;rx=q*TAU;y=.5*Math.sin(q*PI)}
  M4.trs(A,c.x,y-sink+(fall?.1*fall:0),c.z,ry,rx-fall*(c.cae||1),0,S);
  const bob=Math.abs(k)*.05*v,sit=c.sentado?.42:0,lean=z?.22+v*.12:c.apunta?.06:v*.16,hip=.8-sit;
  M4.trs(T,0,hip+bob+idle*.004,0,s*.12*v+(c.apunta&&!z?-.25:0),lean+(c.golpe>0?-.25*Math.sin(c.golpe*8):0),z?Math.sin(t*1.7+c.off)*.08:0);M4.mul(T,A,T);set(0,T);
  M4.trs(Q,0,.62,0,-(s*.1*v)+(c.apunta&&!z?.25:0)+(z?Math.sin(t*.9+c.off)*.25:idle*.05),z?-.05:-lean*.7,z?.25*Math.sin(c.off*7):0);M4.mul(Q,T,Q);set(1,Q);
  const arm=(i,x,a,bz,f,twist)=>{M4.trs(Q,x,.5,0,0,a,bz);if(twist){M4.trs(U,0,0,0,twist);M4.mul(Q,M4.mul(new Float32Array(16),M4.trs(U,x,.5,0,twist),M4.trs(new Float32Array(16),0,0,0,0,a,bz)),IDM)}M4.mul(Q,T,Q);set(i,Q);M4.trs(U,0,-.25,0,0,f,0);M4.mul(U,Q,U);set(i+1,U);return U};
  const gz=c.golpe>0?Math.sin((1-c.golpe/.4)*PI):0;
  if(z){arm(2,.29,-1.35+Math.sin(t*2+c.off)*.12-gz*.7,.1,-.25-gz*.3);arm(4,-.29,-1.05+Math.sin(t*2.3+c.off)*.15-gz*.9,-.1,-.45)}
  else if(c.arma==='machete'){arm(2,.29,s*.6*v,.12,-.35-v*.5);const h=c.golpe>0;const m=arm(4,-.29,h?-2.5+gz*2.3:-s*.5*v-.3,h?.3:-.12,h?-.4:-.9);M4.trs(U,0,-.26,.0,0,h?.6:.5,0);M4.mul(U,m,U);set(10,U)}
  else if(c.arma&&(c.apunta||c.arma!=='pistola')){const up=c.apunta?0:1,rc=(c.retro||0)*.06;if(c.arma==='pistola'){arm(2,.29,-1.5,0,-.1,-.5);arm(4,-.29,-1.5,0,-.08,.42);M4.trs(U,.0,.52,.5-rc,.25,-lean-rc*2,0)}else{arm(2,.29,-1.2+up*.35,0,-.42,-.62);arm(4,-.29,-.62+up*.1,-.1,-1.25,.35);M4.trs(U,-.1+up*.02,.42-up*.1,.27-rc,up?.7:.25,up?.35:-lean-rc,0)}M4.mul(U,T,U);set(10,U)}
  else{const work=c.trab?Math.sin(t*6+c.off)*.5:0;arm(2,.29,s*.85*v+idle*.03-(c.trab?.9+work*.4:0),.1,-.2-v*.7);const m=arm(4,-.29,-s*.85*v-idle*.03-(c.trab?1.2+work:0)-(c.saluda?2.6+Math.sin(t*8)*.2:0),-.1,-.2-v*.7);M4.trs(U,0,-.26,0,0,1.4,0);M4.mul(U,m,U);set(10,U)}
  const leg=(i,x,a,f)=>{M4.trs(Q,x,.04,0,0,a-lean*.8,0);M4.mul(Q,T,Q);set(i,Q);M4.trs(U,0,-.36,0,0,f,0);M4.mul(U,Q,U);set(i+1,U)};
  const amp=z?.65:.95;if(c.sentado){leg(6,.12,-1.45,1.5);leg(8,-.12,-1.4,1.4)}else{leg(6,.12,-s*amp*v,Math.max(0,k)*1.25*v+.05);leg(8,-.12,s*amp*v*(z?.6:1),Math.max(0,-k)*1.25*v*(z?.4:1)+.05)}
}
