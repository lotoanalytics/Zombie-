/* ===== 2e. GENTE, ZOMBIS Y SAQUEADORES con el mismo cuerpo del jugador (versión liviana). Los más cercanos se ven así; los lejanos usan el muñeco sencillo ===== */
let maxGente=0;const VESTIDOS=new Map();
function vesteLook(o,zo,saqu){const k=JSON.stringify([o.cuerpo,o.piel,o.pelo,o.pcol,o.ropa,o.ropaC,o.pant,o.pantC,o.gordo,o.traje,zo,saqu,o.sd]);let q=VESTIDOS.get(k);if(q)return q;q={per:null};VESTIDOS.set(k,q);
  const m=o.cuerpo===1||zo&&(o.sd||0)%3===0,r=RNG((o.sd||1)*7+(o.piel||0)*13+(o.ropa||0)*5+3),pe=m?r.p([0,1,3,0]):r.p([1,1,2,1]),b={cuerpo:m?1:0,piel:zo?r.i(0,2):clamp(o.piel??r.i(0,5),0,5),pelo_h:zo&&r()<.35?0:pe,pelo_m:pe,tinte:Math.min(5,o.pcol??r.i(0,2)),camisa:1,pant2:r.i(0,3),traje:(saqu||o.traje)&&!m?1:0};
  peViste(b).then(p=>{const c=hex(o.ropaC||ROPA[o.ropa]||'#6f6a5c'),j=hex(o.pantC||PANT[o.pant]||'#4a4b45'),M=Object.assign({},p.M),S=(n,v)=>{if(M[n])M[n]=[M[n][0],v,M[n][2],M[n][3]]};
    if(M.camisa)S('camisa',c.map(v=>v*1.5+.02));if(M.pants)S('pants',j.map(v=>v*1.7+.02));
    let ex=p.extra;if(ex){const X=Object.assign({},ex.M),t=r.p([[.50,.36,.31],[.36,.36,.40],[.52,.44,.33]]);if(saqu)X.traje=[X.traje[0],t,X.traje[2],X.traje[3]];ex={m:ex.m,M:X}}
    if(zo){const v=r.p([[.50,.64,.42],[.60,.66,.50],[.44,.56,.47]]);S('head',v);S('cuerpo',v);S('eyes',[2.2,1.7,.9]);S('camisa',c.map(q=>q*.85+.015));S('pants',j.map(q=>q+.012));S('zapatos',[.30,.26,.22])}
    q.per=Object.assign({},p,{M,extra:ex,ancho:o.gordo||1,zo:zo?1:0})}).catch(()=>{setTimeout(()=>VESTIDOS.delete(k),9000)});return q}
/* escoge quién se dibuja con cuerpo completo y calcula su postura */
function poseGente(l,t){const N=maxGente||(FLU?7:14),lim=FLU?26:36;for(const c of l)c._d=hyp(c.x-G.eye[0],c.z-G.eye[2]);const o=l.filter(c=>!c.animal&&c.m.o&&c._d<lim&&vis(c.x,1+(c.base||0),c.z,2.6)).sort((a,b)=>a._d-b._d).slice(0,N),S=new Set(o);
  for(const c of l){c.per=null;if(!S.has(c))continue;const q=vesteLook(c.m.o,!!c.zombi&&!c.saq,!!c.saq||!!c.m.o.chaleco&&c.arma==='rifle');if(!q.per)continue;c.per=q.per;if(c.tapa){c.tapa=0;c.per=null;continue}
    const dt=clamp(t-(c._t??t),0,.1);c._t=t;const vx=c.x-(c._x??c.x),vz=c.z-(c._z??c.z);c._x=c.x;c._z=c.z;const re=dt>0?hyp(vx,vz)/dt:0,v0=c.vel,f0=c.fase;c._v=lerp(c._v||0,Math.min(re,6.5),1-Math.exp(-dt*8));const vh=c._v/(1.2*(c.esc||1));if(vh>.05)c._f=((c._f??c.fase)+dt*TAU*vh/paso(vh).L)%TAU;
    if(re>.2){const ca=Math.cos(c.ry),sa=Math.sin(c.ry),L=hyp(vx,vz)||1,k=1-Math.exp(-dt*9);c.mx=lerp(c.mx||0,(vx*ca-vz*sa)/L,k);c.mz=lerp(c.mz??1,(vx*sa+vz*ca)/L,k)}c.vel=c._v;c.fase=c._f??c.fase;posePer(c,t);c.vel=v0;c.fase=f0;
    const g=c.per.ancho*(c.t==='bru'?1.18:1);if(g!==1)for(let i=0;i<19;i++){const b=c.kb,k=i*16;/* más ancho, sin estirar a lo alto */const cx=c.x,cz=c.z;for(let j=0;j<4;j++){b[k+j*4]=(b[k+j*4]-(j===3?cx:0))*g+(j===3?cx:0);b[k+j*4+2]=(b[k+j*4+2]-(j===3?cz:0))*g+(j===3?cz:0)}}}}
