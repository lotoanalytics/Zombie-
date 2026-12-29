/* ===== 3g. CÓMO ANDA LA GENTE POR LA CIUDAD =====
   Nadie camina al azar: la ciudad tiene una red de calles (esquinas unidas por tramos) y cada quien va de esquina a esquina por su lado de la calle.
   Guardias: 'puesto' cuida una entrada, 'esquina' vigila un cruce, 'ronda' patrulla y 'pareja' va con el de la ronda.
   Los demás caminan, se paran un rato y siguen. holgura() dice a cuántos metros queda la pared más cercana. */
function mapaHolgura(E){if(E._hol&&E._hol.n===E.col.length)return E._hol;const m=Math.ceil(E.lim)+2,N=2*m,d=new Float32Array(N*N).fill(30),L=E.lim-.5;
  for(let j=0;j<N;j++)for(let i=0;i<N;i++)if(Math.abs(i+.5-m)>L||Math.abs(j+.5-m)>L)d[j*N+i]=0;
  for(const c of E.col){if(c.off||c.gate||c.y0>1)continue;const hx=c.r||c.hx,hz=c.r||c.hz;for(let i=Math.max(0,Math.floor(c.x-hx+m));i<=Math.min(N-1,Math.floor(c.x+hx+m));i++)for(let j=Math.max(0,Math.floor(c.z-hz+m));j<=Math.min(N-1,Math.floor(c.z+hz+m));j++)d[j*N+i]=0}
  const q=Math.SQRT2,p=(a,b,k)=>{if(d[b]+k<d[a])d[a]=d[b]+k};
  for(let j=1;j<N-1;j++)for(let i=1;i<N-1;i++){const a=j*N+i;p(a,a-1,1);p(a,a-N,1);p(a,a-N-1,q);p(a,a-N+1,q)}
  for(let j=N-2;j>0;j--)for(let i=N-2;i>0;i--){const a=j*N+i;p(a,a+1,1);p(a,a+N,1);p(a,a+N+1,q);p(a,a+N-1,q)}
  return E._hol={n:E.col.length,m,N,d}}
const holgura=(E,x,z)=>{const h=mapaHolgura(E),i=Math.floor(x+h.m),j=Math.floor(z+h.m);return i<0||j<0||i>=h.N||j>=h.N?0:h.d[j*h.N+i]};
const lineaLibre=(E,x0,z0,x1,z1,g=1.4)=>{const n=Math.ceil(hyp(x1-x0,z1-z0)/.8)||1;for(let i=1;i<=n;i++)if(holgura(E,lerp(x0,x1,i/n),lerp(z0,z1,i/n))<g)return false;return true};
/* el sitio despejado más cercano al que se quiere */
function despejado(E,x,z,g=1.5,R=9){if(holgura(E,x,z)>=g)return{x,z};for(let r=.7;r<R;r+=.7)for(let a=0;a<12;a++){const q=x+Math.sin(a/12*TAU)*r,w=z+Math.cos(a/12*TAU)*r;if(holgura(E,q,w)>=g)return{x:q,z:w}}return null}

function redCalles(E){if(E._red)return E._red;const S=[],T=E.lim-7,seg=(ax,c,a,b,w,pz)=>{a=Math.max(a,-T);b=Math.min(b,T);if(b-a<6)return;const s=S.find(s=>s.ax===ax&&Math.abs(s.c-c)<2.5&&s.a<=b&&s.b>=a);if(s){s.a=Math.min(s.a,a);s.b=Math.max(s.b,b);s.w=Math.max(s.w,w)}else S.push({ax,c,a,b,w,pz})};
  for(const[x,z,w,d]of E.S.roads){if(Math.min(w,d)>18)for(const q of Math.min(w,d)>40?[3.5,Math.min(w,d)/2-12]:[3.5])for(const s of[-1,1]){/* plaza: una vuelta por la orilla y otra alrededor del centro */seg(0,z+s*(d/2-q),x-w/2+q,x+w/2-q,6,1);seg(1,x+s*(w/2-q),z-d/2+q,z+d/2-q,6,1)}else if(w>d)seg(0,z,x-w/2,x+w/2,d);else seg(1,x,z-d/2,z+d/2,w)}
  const nodos=[],tramos=[],nodo=(x,z,w,d)=>{let n=nodos.find(n=>hyp(n.x-x,n.z-z)<3);if(!n)nodos.push(n={x,z,w:0,d:0,t:[]});n.w=Math.max(n.w,w);n.d=Math.max(n.d,d);return n};
  for(const s of S)s.k=[];
  for(const h of S)if(!h.ax)for(const v of S)if(v.ax){const q=v.pz||h.pz?16:9;if(v.c>h.a-q&&v.c<h.b+q&&h.c>v.a-q&&h.c<v.b+q){const n=nodo(v.c,h.c,v.w,h.w);h.k.push([v.c,n]);v.k.push([h.c,n])}}
  for(const s of S){for(const e of[s.a,s.b])if(!s.k.some(k=>Math.abs(k[0]-e)<10))s.k.push([e,s.ax?nodo(s.c,e,s.w,0):nodo(e,s.c,0,s.w)]);s.k.sort((a,b)=>a[0]-b[0]);
    for(let i=1;i<s.k.length;i++){const a=s.k[i-1][1],b=s.k[i][1],L=hyp(b.x-a.x,b.z-a.z);if(a===b||L<3)continue;const ux=(b.x-a.x)/L,uz=(b.z-a.z)/L,m=Math.min(4.5,L*.4),n=Math.max(1,Math.round((L-2*m)/3)),t={a,b,L,pz:s.pz,w:s.w,ux,uz,p:[]};let ok=1;
      for(let k=0;k<=n;k++){const l=m+(L-2*m)*k/n;t.p.push([a.x+ux*l,a.z+uz*l])}for(let k=0;k<=n&&ok;k++)if(!porLado(E,t,k,0))ok=0;if(ok){tramos.push(t);a.t.push(t);b.t.push(t)}}}
  /* solo la parte más grande que queda unida */
  let me=[],ml=0;const ya=new Set;for(const n of nodos){if(ya.has(n))continue;const g=[n];ya.add(n);for(const q of g)for(const t of q.t)for(const o of[t.a,t.b])if(!ya.has(o)){ya.add(o);g.push(o)}const l=g.reduce((a,q)=>a+q.t.reduce((b,t)=>b+t.L,0),0);if(l>ml){ml=l;me=g}}
  return E._red={nodos:me,tramos:tramos.filter(t=>me.includes(t.a))}}
/* punto k del tramo, corrido `o` metros a la derecha de quien va de a hacia b; si ahí hay algo, lo más cerca que quepa */
function porLado(E,t,k,o){const p=t.p[k],lm=t.w/2-.6;for(let r=0;r<=t.w;r+=.5)for(const s of r?[1,-1]:[1]){const q=o+s*r;if(Math.abs(q)>lm&&r)continue;const x=p[0]-t.uz*q,z=p[1]+t.ux*q;if(holgura(E,x,z)>=1.4)return[x,z]}return null}

/* --- andar --- */
function entra(n,t,desde){n.tr=t;n.ida=desde===t.a?1:-1;n.k=n.ida>0?0:t.p.length-1;n.ulT=n.ulT||[];n.ulT.push(t);if(n.ulT.length>5)n.ulT.shift();n.meta=porLado(E0,t,n.k,n.lado*n.ida*t.w*.5)}
function sigueRuta(n){const t=n.tr;n.k+=n.ida;if(n.k>=0&&n.k<t.p.length){n.meta=porLado(E0,t,n.k,n.lado*n.ida*t.w*.5)||t.p[n.k];return 0}
  const q=n.ida>0?t.b:t.a,ops=q.t.filter(o=>o!==t),l=ops.length?ops:[t],pe=o=>n.ulT.lastIndexOf(o)+R()*1.5+(o.pz?1.2:0);/* primero lo que hace rato no pisa, y las calles antes que la plaza */l.sort((a,b)=>pe(a)-pe(b));n.nd=q;entra(n,l[0],q);return 1}
/* un paso hacia (x,z): primero se voltea y luego camina hacia donde mira; le cede el paso a quien tenga delante */
function pasoA(n,x,z,v,dt){let dx=x-n.x,dz=z-n.z;const l=hyp(dx,dz)||1;dx/=l;dz/=l;let fr=1;
  for(const o of n.cer||[]){const ax=o.x-n.x,az=o.z-n.z,d=hyp(ax,az);if(d>2.1||d<.01)continue;const f=(ax*dx+az*dz)/d;if(f>.35){const s=(ax*dz-az*dx)>.02*d?1:-1,k=(2.1-d)*.75*f;const px=-dz*s,pz=dx*s;if(holgura(E0,n.x+px,n.z+pz)>=1){dx+=px*k;dz+=pz*k}if(d<1.0)fr=.35}else if(d<.8){dx-=ax/d*.5;dz-=az/d*.5}}
  const e=angD(n.ry,Math.atan2(dx,dz));n.ry+=clamp(e*(1-Math.exp(-dt*6)),-3.4*dt,3.4*dt);const u=v*fr*clamp(1.25-Math.abs(e)*.95,0,1);n.vr=lerp(n.vr||0,u,1-Math.exp(-dt*6));const x0=n.x,z0=n.z;mover(n,Math.sin(n.ry)*n.vr,Math.cos(n.ry)*n.vr,dt);
  n.tra=hyp(n.x-x0,n.z-z0)<.35*v*dt&&Math.abs(e)<.9?(n.tra||0)+dt:Math.max(0,(n.tra||0)-dt*2);return l}
const voltea=(n,a,dt,r=3.2)=>{const e=angD(n.ry,a);n.ry+=clamp(e*(1-Math.exp(-dt*5)),-r*dt,r*dt)};
/* la cabeza: va a donde le dicen sin brincar */
const cabeza=(n,a,dt)=>{n.cab=lerp(n.cab||0,clamp(a,-1.15,1.15),1-Math.exp(-dt*4.5))};
/* mirar con cuidado: un lado, el frente, el otro lado; se queda un rato en cada uno */
function vigila(n,dt,am=.85){n.vt=(n.vt||0)-dt;if(n.vt<=0){n.vi=((n.vi||0)+1)%4;n.vt=[rr(1.4,2.6),rr(.9,1.6),rr(1.4,2.6),rr(2,4)][n.vi];n.vo=[-am,0,am,0][n.vi]*rr(.75,1.1)}cabeza(n,n.vo||0,dt)}

function andaCiudad(n,dt){const p=P1;n._cl=(n._cl||0)-dt;if(n._cl<=0){n._cl=.2+R()*.1;n.cer=npc.filter(o=>o!==n&&Math.abs(o.x-n.x)<3&&Math.abs(o.z-n.z)<3&&hyp(o.x-n.x,o.z-n.z)<3);if(hyp(p.x-n.x,p.z-n.z)<3.2)n.cer.push(p)}
  const dj=hyp(p.x-n.x,p.z-n.z),aj=Math.atan2(p.x-n.x,p.z-n.z),ojo=()=>{const e=angD(n.ry,aj);if(dj<6.5&&Math.abs(e)<1.7){cabeza(n,e,dt);return 1}return 0};
  if(n.g==='puesto'){ // cuida la entrada: plantado, mirando la calle
    const l=hyp(n.px-n.x,n.pz-n.z);if(l>(n.vuelve?.15:.9)){n.vuelve=1;pasoA(n,n.px,n.pz,Math.min(1.3,.4+l),dt);cabeza(n,0,dt);return}n.vuelve=0;n.vr=0;
    n.gt=(n.gt||0)-dt;if(n.gt<=0){n.gt=rr(9,17);n.gd=rr(-.28,.28)}voltea(n,n.pry0+(n.gd||0),dt,1.4);if(!ojo())vigila(n,dt);return}
  if(n.g==='pareja'&&n.jefe){const j=n.jefe,s=Math.sin(j.ry),c=Math.cos(j.ry);let x=j.x-c*1.5*n.ld-s*.9,z=j.z+s*1.5*n.ld-c*.9;if(holgura(E0,x,z)<1){x=j.x-s*1.9;z=j.z-c*1.9}const l=hyp(x-n.x,z-n.z);
    if(l>(n.quie?1.1:.35)||j.vr>.5&&l>.3){n.quie=0;pasoA(n,x,z,clamp((j.vr||0)+(l-.5)*.9,.5,2.6),dt);if(!ojo())vigila(n,dt,.6);if(n.tra>1.5){n.tra=0;const q=despejado(E0,j.x-s*2,j.z-c*2,1);if(q&&dj>18){n.x=q.x;n.z=q.z}}}else{n.quie=1;n.vr=0;voltea(n,j.ry+(j.para>0?n.ld*-1.5:0),dt,2);if(!ojo())vigila(n,dt)}return}
  if(n.para>0){n.para-=dt;n.vr=lerp(n.vr||0,0,1-Math.exp(-dt*9));if(n.vr>.05)mover(n,Math.sin(n.ry)*n.vr,Math.cos(n.ry)*n.vr,dt);
    if(n.g==='esquina'){ // de espaldas a la esquina: vigila una calle y después la otra
      n.gt=(n.gt||0)-dt;if(n.gt<=0){n.gt=rr(5,9);n.gi=((n.gi||0)+1)%n.dirs.length}voltea(n,n.dirs[n.gi||0],dt,1.8);if(!ojo())vigila(n,dt,.6)}
    else if(n.g==='ronda'){n.gt=(n.gt||0)-dt;if(n.gt<=0){n.gt=1.7;n.gi=(n.gi||0)+1}voltea(n,n.rp+[0,-.75,.75,0][Math.min(3,n.gi)],dt,2.2);cabeza(n,[0,-.6,.6,0][Math.min(3,n.gi)],dt)}
    else{voltea(n,n.rp,dt,2.4);if(!ojo())vigila(n,dt,.5)}return}
  if(n.g==='esquina'&&n.pos){const l=pasoA(n,n.pos.x,n.pos.z,1.45,dt);cabeza(n,0,dt);if(l<.5||n.tra>1.2){n.tra=0;n.pos=null;n.para=rr(32,60);n.gt=0}return}
  if(!n.tr)return;const m=n.meta||n.tr.p[n.k],l=pasoA(n,m[0],m[1],n.vp,dt);if(!ojo())n.arma?vigila(n,dt,.7):cabeza(n,0,dt);
  if(n.tra>1){/* algo le cierra el paso: se cambia de lado, y si sigue igual da la vuelta */n.tra=0;n.tz=(n.tz||0)+1;n.lado=-n.lado;if(n.tz%2===0)n.ida=-n.ida;n.k=clamp(n.k+(n.tz%2?0:n.ida),0,n.tr.p.length-1);n.meta=porLado(E0,n.tr,n.k,n.lado*n.ida*n.tr.w*.5)||n.tr.p[n.k];return}
  if(l<1.1){const cruce=sigueRuta(n);if(cruce)n.tz=0;
    if(n.g==='ronda'){if(cruce&&(n.nd.t.length<2||R()<.5)){n.para=6;n.rp=n.ry;n.gi=0;n.gt=.6}}
    else if(n.g==='esquina'){if(cruce&&n.nd.t.length>1)ponEsquina(n,n.nd)}
    else if(R()<.055){n.para=rr(4,11);const t=n.tr,s=(n.x-t.p[0][0])*-t.uz+(n.z-t.p[0][1])*t.ux;n.rp=Math.atan2(t.uz*s,-t.ux*s)/* de frente a la calle */}}}
/* escoge la punta de la esquina con más espacio y mirando a las calles que salen de ahí */
function ponEsquina(n,q){let me=null,mv=-1;for(const a of[-1,1])for(const b of[-1,1]){const w=despejado(E0,q.x+a*Math.max(1.5,q.w/2-1),q.z+b*Math.max(1.5,q.d/2-1),1.5,3);if(!w)continue;const v=Math.min(3,holgura(E0,w.x,w.z))-hyp(w.x-n.x,w.z-n.z)*.05+R()*.8-(npc.some(o=>o!==n&&hyp(o.x-w.x,o.z-w.z)<4)?5:0);if(v>mv){mv=v;me=w}}
  if(!me)return false;n.pos=me;n.dirs=q.t.map(t=>{const o=t.a===q?t.b:t.a;return Math.atan2(o.x-me.x,o.z-me.z)});n.gi=0;return true}

/* dónde se para cada guardia de una puerta: pegado al pilar, por fuera, mirando la carretera (marcado por el dueño el 29 dic 2026) */
function puestosDe(E,p){const ry=Math.atan2(p.s,p.c),o=[];for(const k of[-1,1])for(const[f,l]of[[3.1,p.g+.9],[4,p.g+1.4],[3.1,p.g-.4],[-4.6,p.g+1.6]]){const x=p.x+p.s*f+p.c*l*k,z=p.z+p.c*f-p.s*l*k;if(enAgua(E,x,z)||E.col.some(c=>!c.off&&(c.r?hyp(c.x-x,c.z-z)<c.r+.38:Math.abs(c.x-x)<c.hx+.38&&Math.abs(c.z-z)<c.hz+.38)))continue;o.push([x,z,ry+k*-.10]);break}return o}
/* pocos zombis llegan siempre a las puertas de las ciudades y los guardias les tiran */
function pasoPuertas(dt){if(!sac||!sac.z.ciu||!E0.puertas)return;for(const[i,g]of E0.puertas.entries()){if(!g.ab)continue;const l=hyp(P1.x-g.x,P1.z-g.z),mios=zs.filter(z=>z.pu===i);
    if(l>105){if(mios.length)zs=zs.filter(z=>z.pu!==i||z.al===1&&hyp(z.x-P1.x,z.z-P1.z)<40);g.t=null;continue}if(l>82)continue;
    const ini=g.t==null;if(ini){g.t=rr(6,14);g.q=2+(R()<.5?1:0)}g.t-=dt;if(!ini&&g.t>0||zs.filter(z=>z.pu!=null&&z.muerto==null).length>=7)continue;if(!ini){g.t=rr(9,19);if(mios.filter(z=>z.muerto==null).length>=3)continue}
    for(let n=ini?g.q:R()<.35?2:1,k=0;n>0&&k<24;k++){const f=ini?rr(17,34):rr(28,40),d=rr(-11,11),x=g.x+g.s*f+g.c*d,z=g.z+g.c*f-g.s*d;if(enAgua(E0,x,z)||hyp(x-P1.x,z-P1.z)<(ini?9:16)||E0.col.some(c=>c.r?hyp(c.x-x,c.z-z)<c.r+.7:Math.abs(c.x-x)<c.hx+.7&&Math.abs(c.z-z)<c.hz+.7))continue;const q=zombi(x,z,R()<.12?'cor':'cam',1);q.pu=i;q.afu=1;q.base=pisoMapa(E0,x,z,20);q.ry=Math.atan2(-g.s,-g.c);n--}}}
/* camina hacia la puerta; si llega donde un guardia, le tira manotazos */
function zombiPuerta(z,dt){const g=E0.puertas[z.pu],x=g.x+g.s*3.4+g.c*(z.lat??(z.lat=rr(-g.g,g.g))),y=g.z+g.c*3.4-g.s*z.lat,l=hyp(x-z.x,y-z.z)||1;if(l<1.4){if(z.gt<=0){z.gt=1.3;z.golpe=.4;SN.ataca(z)}return[0,0,0]}return[(x-z.x)/l,(y-z.z)/l,z.v*.95]}
/* el guardia escoge al más cercano y le dispara. No cuenta como tuyo ni da monedas */
function tiraPuerta(n,dt){let m=null,ml=19;n.cd=(n.cd||0)-dt;for(const z of zs){if(z.pu==null||z.muerto!=null)continue;const l=hyp(z.x-n.x,z.z-n.z);if(l<ml&&libreTiro(E0,n.x,n.z,z.x,z.z)){ml=l;m=z}}n.apunta=m?1:0;if(!m){n.raf=0;return false}const a=Math.atan2(m.x-n.x,m.z-n.z),e=angD(n.ry,a);n.ry+=e*(1-Math.exp(-dt*7));cabeza(n,0,dt);if(n.cd<=0&&Math.abs(e)<.16){n.raf=n.raf>0?n.raf-1:2+(R()*2|0);n.cd=n.raf>0?rr(.13,.18):rr(1.1,2.1);n.retro=1;const s=Math.sin(n.ry),c=Math.cos(n.ry),bx=n.x+s-c*.12,bz=n.z+c+s*.12,b0=n.base||0,da=R()<.62;balas.push({x:bx,z:bz,y:1.45+b0,y1:1.2+(m.base||0),dx:(m.x-bx)/ml,dz:(m.z-bz)/ml,l:da?Math.max(1,ml-1):ml+5,t:0});flash(bx,1.6+b0,bz,6,[2.8,1.8,.8],.06);part({x:bx+s*.3,y:1.47+b0,z:bz+c*.3,l:.05,s:.17,r:2,gr:1.4,b:.6,add:1});tiroAj(n,'rifle',.34);if(da)herir(m,rr(11,17),s,c,{emp:.10,gu:1})}return true}
/* reparte a los guardias; hace(i) devuelve el muñeco vestido */
function ponGuardias(E,hace){const G0=[],red=redCalles(E),W=E.lim+1,pon1=(x,z,ry,g,o)=>{const n=Object.assign(hace(G0.length),{x,z,ry,g,tipo:'civil',vp:1.5,lado:.45,vt:R()*2,vi:R()*4|0},o);G0.push(n);npc.push(n);return n};
  const par=(x,z,ry)=>{for(const s of[-1,1]){const q=despejado(E,x+Math.cos(ry)*s*3.4,z-Math.sin(ry)*s*3.4,1.2,5);if(q&&!G0.some(g=>hyp(g.x-q.x,g.z-q.z)<1.8))pon1(q.x,q.z,ry,'puesto',{px:q.x,pz:q.z,pry0:ry+s*.12})}};
  for(const p of E.puertas||[])for(const[x,z,ry]of puestosDe(E,p))pon1(x,z,ry,'puesto',{px:x,pz:z,pry0:ry}); // dos en cada puerta, por fuera, uno a cada lado de la calle
  {const s=E.salida,i=E.ini;if(s&&i){const a=Math.atan2(i.x-s.x,i.z-s.z),d=(s.r||5)+3.5;par(s.x+Math.sin(a)*d,s.z+Math.cos(a)*d,a)}} // y donde aterriza el helicóptero
  const cru=red.nodos.filter(n=>n.t.length>2).map(n=>[R()+(n.t.some(t=>!t.pz)?0:2),n]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]),esc=[];for(const q of cru)if(esc.length<4&&esc.every(o=>hyp(o.x-q.x,o.z-q.z)>24))esc.push(q);
  for(const q of esc){const n=pon1(q.x,q.z,0,'esquina',{});if(ponEsquina(n,q)){n.x=n.pos.x;n.z=n.pos.z;n.pos=null;n.para=rr(15,50);n.ry=n.dirs[0]}const o=q.t[R()*q.t.length|0];n.tr=o;entra(n,o,q)}
  const ts=red.tramos.slice().sort((a,b)=>b.L-a.L),l=[];for(const t of ts){if(l.length>1)break;const c=[(t.a.x+t.b.x)/2,(t.a.z+t.b.z)/2];if(l.every(o=>hyp(o[0]-c[0],o[1]-c[1])>60)){l.push(c);const j=pon1(0,0,0,'ronda',{});entra(j,t,t.a);j.k=t.p.length>>1;j.meta=porLado(E,t,j.k,j.lado*t.w*.5)||t.p[j.k];j.x=j.meta[0];j.z=j.meta[1];j.ry=Math.atan2(t.ux,t.uz);const q=despejado(E,j.x-t.ux*1.8,j.z-t.uz*1.8,1,4)||j;pon1(q.x,q.z,j.ry,'pareja',{jefe:j,ld:1})}}
  return G0.length}
/* gente sin arma: aparece en la calle, ya caminando por su lado */
function ponCaminante(E,n){const red=redCalles(E),T=red.tramos;for(let i=0;i<40;i++){const pl=t=>t.L*(t.pz?.35:1);let s=T.reduce((a,t)=>a+pl(t),0)*R(),t=T[0];for(t of T)if((s-=pl(t))<0)break;n.lado=(R()<.8?1:-1)*rr(.35,.82);n.vp=rr(1.25,1.75);n.g='calle';entra(n,t,R()<.5?t.a:t.b);n.k=R()*t.p.length|0;const q=porLado(E,t,n.k,n.lado*n.ida*t.w*.5);if(!q||npc.some(o=>hyp(o.x-q[0],o.z-q[1])<3.5))continue;n.x=q[0];n.z=q[1];n.ry=Math.atan2(t.ux*n.ida,t.uz*n.ida);sigueRuta(n);if(R()<.25){n.para=rr(2,9);n.rp=n.ry+rr(-1,1)}return true}return false}
/* en el campamento no hay calles: escogen un sitio despejado al que se llega derecho y van hasta allá */
function andaCampo(n,dt){n.wt-=dt;if(n.dst){const l=pasoA(n,n.dst.x,n.dst.z,1.5,dt);if(l<.6||n.tra>.7){n.dst=null;n.tra=0;n.wt=rr(3,9)}return}n.vr=0;if(n.wt<=0){n.wt=1;for(let i=0;i<8;i++){const a=R()*TAU,d=rr(4,13),x=n.x+Math.sin(a)*d,z=n.z+Math.cos(a)*d;if(Math.abs(x)<26&&Math.abs(z)<26&&lineaLibre(E0,n.x,n.z,x,z,i>5?.9:1.4)){n.dst={x,z};break}}if(!n.dst){const q=despejado(E0,n.x,n.z,1.6,6);if(q&&hyp(q.x-n.x,q.z-n.z)>.7)n.dst=q}}}
