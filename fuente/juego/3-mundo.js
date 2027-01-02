/* ===== 3. MUNDO: escenas, choques, campamento y zonas para saquear ===== */
/* dos versiones de lo mismo: completa de cerca y sencilla de lejos. Las dos se cambian a la misma distancia del mismo punto */
function parLejos(A,B,d,max){const a=A.fin(),b=B.fin();a.forEach((o,i)=>{o.d1=d;const q=b[i];o.rh=q.rh=o.m.rh||0;q.d0=d;q.d1=max;q.lejos2=1;if(q.m.c&&o.m.c){q.m.r+=hyp(q.m.c[0]-o.m.c[0],q.m.c[1]-o.m.c[1],q.m.c[2]-o.m.c[2]);q.m.c=o.m.c}});return[...a,...b]}
class Trozos{ // junta todo lo fijo en mallas por sector
  constructor(sz=44){this.sz=sz;this.m=new Map();this.rnd=RNG(5)}
  at(x,z,ry,fn,a,b){const k=this.uno?'u'+(this.nu=(this.nu||0)+1):Math.floor(x/this.sz)+','+Math.floor(z/this.sz);let B=this.m.get(k);if(!B){B=new MB();B.rnd=this.rnd;B.leve=this.leve;this.m.set(k,B)}B.push(x,this.piso?this.piso(x,z):0,z,ry||0);fn(B,a,b);B.pop();return this}
  /* lo de adentro de una casa va en su propia malla: solo se dibuja de cerca. fn2 son los vidrios oscuros que tapan los huecos de lejos */
  /* edificios: completos de cerca y sin piecitas de lejos */
  doble(x,z,ry,fn,a){if(!this.da){this.da=new Trozos(this.sz*1.5);this.db=new Trozos(this.sz*1.5);this.da.sub=this.db.sub=this.da.uno=this.db.uno=1;this.db.leve=2}const sd=1+(this.rnd()*99998|0);for(const t of[this.da,this.db]){const q=RNG(sd);t.rnd=q;t.at(x,z,ry,(B,a)=>{const w=B.rnd;B.rnd=q;B.hu=[];fn(B,a);B.rnd=w;if(!B.leve)for(const h of B.hu)if(h[7]&&h[1]-h[6]<1.4)(this.pu=this.pu||[]).push(h)},a)}return this}
  /* ¿queda despejado el paso delante de las puertas? l: cuántos metros hacia la calle se cuidan */
  paso(x,z,l=2.6,g=.35){return!(this.pu||[]).some(h=>{const q=hyp(h[3],h[4])||1,nx=h[3]/q,nz=h[4]/q,dx=x-h[0],dz=z-h[2],a=dx*nx+dz*nz;return a>-.4&&a<l&&Math.abs(dx*nz-dz*nx)<h[5]+g})}
  casa(x,z,ry,a){const I=new MB(),J=new MB();I.ex=.3;J.ex=.4;I.rnd=RNG(a.sd);J.rnd=RNG(3);const y=this.piso?this.piso(x,z):0;for(const M of[I,J])M.push(x,y,z,ry||0);const na=new MB();na.no=1;this.doble(x,z,ry,(B,a)=>B.leve?dibujaCasa(B,a,na,na):dibujaCasa(B,a,I,J),a);(this.int=this.int||[]).push([I,J]);return this}
  crudo(x,z,fn){const k=Math.floor(x/this.sz)+','+Math.floor(z/this.sz);let B=this.m.get(k);if(!B){B=new MB();B.rnd=this.rnd;this.m.set(k,B)}fn(B)}
  /* mapa de alturas cada 25 cm: A = lo que está bajo (escalones, aceras, muelles), C = lo más alto. Con esto nadie se hunde */
  altura(lim){const n=Math.ceil((lim+18)*8),o=-n/8,A=new Float32Array(n*n),C=new Float32Array(n*n),H={n,o,A,C,S:new Uint8Array(n*n),V:new Uint32Array(n*n)},FI=new Uint32Array(n*n);for(const B of[...this.m.values(),...(this.ca?this.ca.m.values():[]),...(this.da?this.da.m.values():[]),...(this.int||[]).map(q=>q[0])]){const v=B.v;for(let i=0;i<v.length;i+=39){if(v[i+12]===5)continue;const x0=v[i],y0=v[i+1],z0=v[i+2],x1=v[i+13],y1=v[i+14],z1=v[i+15],x2=v[i+26],y2=v[i+27],z2=v[i+28];franja(H,x0,y0,z0,x1,y1,z1,x2,y2,z2);cubos(H,FI,x0,y0,z0,x1,y1,z1,x2,y2,z2);if(Math.max(y0,y1,y2)<.03)continue;const ux=x1-x0,uz=z1-z0,vx=x2-x0,vz=z2-z0,D=ux*vz-uz*vx;if(Math.abs(D)<.003)continue;const uy=y1-y0,vy=y2-y0,ny=-D,nx=uy*vz-uz*vy,nz=ux*vy-uy*vx;if(ny<=0||ny/hyp(nx,ny,nz)<.62)continue;
      const a=Math.max(0,Math.floor((Math.min(x0,x1,x2)-o)*4-.3)),b=Math.min(n-1,Math.ceil((Math.max(x0,x1,x2)-o)*4+.3)),c=Math.max(0,Math.floor((Math.min(z0,z1,z2)-o)*4-.3)),d=Math.min(n-1,Math.ceil((Math.max(z0,z1,z2)-o)*4+.3)),e=.07*(Math.abs(ux)+Math.abs(uz)+Math.abs(vx)+Math.abs(vz))/Math.abs(D)*.5;
      for(let j=c;j<=d;j++)for(let k=a;k<=b;k++){const px=o+(k+.5)/4-x0,pz=o+(j+.5)/4-z0,s=(px*vz-pz*vx)/D,t=(ux*pz-uz*px)/D;if(s<-e||t<-e||s+t>1+e)continue;const h=y0+uy*clamp(s,0,1)+vy*clamp(t,0,1),q=j*n+k;if(h<=2.2){if(h>A[q])A[q]=h}else if(h>C[q])C[q]=h}}}cercas(H,FI);return H}
  /* ¿cabe algo de radio r sin meterse en un edificio, su alero o su galería? */
  libreDe(x,z,r){if(!this.da)return true;const O=this.oc||(this.oc={n:1200,o:-150,g:new Uint8Array(1440000),k:new Map()}),{n,o,g}=O;for(const B of this.da.m.values()){const v=B.v,i0=O.k.get(B)||0;if(i0===v.length)continue;O.k.set(B,v.length);for(let i=i0;i<v.length;i+=39){if(Math.max(v[i+1],v[i+14],v[i+27])<.4)continue;const x0=(v[i]-o)*4,z0=(v[i+2]-o)*4,x1=(v[i+13]-o)*4,z1=(v[i+15]-o)*4,x2=(v[i+26]-o)*4,z2=(v[i+28]-o)*4,N=Math.min(400,Math.ceil(Math.max(Math.abs(x1-x0),Math.abs(z1-z0),Math.abs(x2-x0),Math.abs(z2-z0),Math.abs(x2-x1),Math.abs(z2-z1))))||1,pl=Math.abs((x1-x0)*(z2-z0)-(z1-z0)*(x2-x0))>.5;for(let a=0;a<=N;a++)for(let b=0;b<=N-a;b+=pl||!a?1:Math.max(1,N-a)){const s=a/N,t=b/N,X=x0+(x1-x0)*s+(x2-x0)*t|0,Z=z0+(z1-z0)*s+(z2-z0)*t|0;if(X>=0&&Z>=0&&X<n&&Z<n)g[Z*n+X]=1}}}
    const c=Math.floor((x-o)*4),d=Math.floor((z-o)*4),q=Math.ceil(r*4);for(let j=-q;j<=q;j++)for(let i=-q;i<=q;i++)if(i*i+j*j<=r*r*16+1&&g[(d+j)*n+c+i])return false;return true}
  /* carros botados */carro(x,z,ry,fn,col){if(!this.ca){this.ca=new Trozos(this.sz*2);this.cl=new Trozos(this.sz*2);this.ca.sub=this.cl.sub=1;this.cl.leve=1}const sd=1+(this.rnd()*9998|0);for(const t of[this.ca,this.cl]){t.rnd=this.rnd;t.at(x,z,ry,B=>{const q=B.rnd;B.rnd=RNG(sd);fn(B,col,B.leve?{leve:1}:{});B.rnd=q})}return this}
  /* todo lo que se ve junto se revisa junto: primero lo de cerca y después lo de lejos */
  junta(T,w){const l=[...T.values()];for(const b of l){b.sep=1;if(!b.al)b.al=[]}return l}
  limpia(fa){const M=this.junta(this.m),I=(this.int||[]).map(q=>q[0]),J=(this.int||[]).map(q=>q[1]);for(const b of[...I,...J])b.sep=1;const h=k=>this[k]?this.junta(this[k].m):[];const g=this.lejano?.03:.014;separa(M,g,1);separa([...M,...h('ca'),...h('da'),...I],this.lejano?g:.007,1);for(const b of M)b.fijas=1;separa([...M,...h('cl'),...h('db'),...J],.03,1)}
  fin(){if(!this.sub)this.limpia();const l=[...this.m.values()].map(b=>({m:mesh(b),x:0,z:0,fijo:1}));for(const[I,J]of this.int||[]){const a=mesh(I),b=mesh(J);b.c=a.c;b.r=a.r;l.push({m:a,x:0,z:0,fijo:1,d1:34,lejos2:1,rh:a.rh},{m:b,x:0,z:0,fijo:1,d0:34,d1:900,lejos2:1,rh:a.rh})};if(this.ca)l.push(...parLejos(this.ca,this.cl,46,600));if(this.da)l.push(...parLejos(this.da,this.db,58,900));return l}
}
class Suelo{ // pinta la máscara del terreno y las marcas
  constructor(ws,me=1){this.ws=ws;this.a=document.createElement('canvas');this.a.width=this.a.height=1024;this.b=document.createElement('canvas');this.b.width=this.b.height=2048/me;this.m=this.a.getContext('2d');this.d=this.b.getContext('2d');
    this.m.fillStyle='#000';this.m.fillRect(0,0,1024,1024);for(const[c,n]of[[this.m,1024],[this.d,2048/me]]){c.setTransform(n/ws,0,0,n/ws,n/2,n/2)}this.m.globalCompositeOperation='lighter';this.roads=[];this.blq=[];this.cal=[]}
  via(x,z,w,d,lin=1){const an=Math.min(w,d);if(lin&&an<=17&&!this.sinAcera){const e=2.3,h=w>d;this.m.fillStyle='#00f';this.m.fillRect(x-w/2-(h?0:e),z-d/2-(h?e:0),w+(h?0:2*e),d+(h?2*e:0));this.cal.push([x,z,w,d])}this.m.fillStyle='#f00';this.m.fillRect(x-w/2,z-d/2,w,d);this.roads.push([x,z,w,d]);if(!lin)return;const c=this.d,h=w>d,l=h?w:d,a=h?d:w;c.save();c.translate(x,z);if(!h)c.rotate(PI/2);c.fillStyle='rgba(225,215,185,.75)';for(let i=-l/2+1;i<l/2-1;i+=3.4)c.fillRect(i,-.07,1.7,.14);c.fillStyle='rgba(215,212,200,.6)';c.fillRect(-l/2,-a/2+.35,l,.11);c.fillRect(-l/2,a/2-.46,l,.11);c.restore()}
  mancha(x,z,r,ch='g',a=1){const g=this.m.createRadialGradient(x,z,0,x,z,r),k={r:'255,0,0',g:'0,255,0',b:'0,0,255'}[ch];g.addColorStop(0,`rgba(${k},${a})`);g.addColorStop(.55,`rgba(${k},${a*.7})`);g.addColorStop(1,`rgba(${k},0)`);this.m.fillStyle=g;this.m.fillRect(x-r,z-r,2*r,2*r)}
  losa(x,z,w,d){this.m.fillStyle='#00f';this.m.fillRect(x-w/2,z-d/2,w,d)}
  sombra(x,z,w,d,a=.5){const c=this.d;c.save();c.filter='none';for(let i=0;i<5;i++){c.fillStyle=`rgba(18,14,9,${a*.24})`;const e=.9-i*.22;c.beginPath();c.roundRect?c.roundRect(x-w/2-e,z-d/2-e,w+2*e,d+2*e,e+.2):c.rect(x-w/2-e,z-d/2-e,w+2*e,d+2*e);c.fill()}c.restore();this.blq.push([x,z,w,d])}
  aceite(x,z,r,rn){const c=this.d,g=c.createRadialGradient(x,z,0,x,z,r);g.addColorStop(0,'rgba(15,13,11,.6)');g.addColorStop(.6,'rgba(18,15,12,.35)');g.addColorStop(1,'rgba(20,16,12,0)');c.fillStyle=g;c.fillRect(x-r,z-r,2*r,2*r)}
  llanta(x0,z0,x1,z1){const c=this.d;c.strokeStyle='rgba(40,28,18,.28)';c.lineWidth=.32;const nx=z1-z0,nz=x0-x1,l=hyp(nx,nz);for(const k of[-.8,.8]){c.beginPath();c.moveTo(x0+nx/l*k,z0+nz/l*k);c.quadraticCurveTo((x0+x1)/2+nx/l*(k+1),(z0+z1)/2+nz/l*(k+1),x1+nx/l*k,z1+nz/l*k);c.stroke()}}
  cruce(x,z,w,d){const c=this.d;c.fillStyle='rgba(225,220,205,.62)';const h=w>d;for(let i=0;i<7;i++)h?c.fillRect(x-w/2+w*(i+.2)/7,z-d/2,w/7*.55,d):c.fillRect(x-w/2,z-d/2+d*(i+.2)/7,w,d/7*.55)}
  fin(){return{mk:canvasTex(this.a),dc:canvasTex(this.b,1),ws:this.ws}}
}
let groundM;
function sueloMalla(){const B=new MB(),n=24,s=640/n;for(let i=0;i<n;i++)for(let j=0;j<n;j++){const x=-320+i*s,z=-320+j*s;B.quad([[x,0,z+s],[x+s,0,z+s],[x+s,0,z],[x,0,z]],'#ffffff',0,[[0,0],[0,0],[0,0],[0,0]])}return mesh(B)}

/* escena vacía */
const esc=()=>({casas:[],items:[],chars:[],lights:[],col:[],loot:[],lim:60});
const caja=(E,x,z,w,d,o={})=>{const c=Object.assign({x,z,hx:w/2,hz:d/2,alto:1},o);E.col.push(c);return c};
const redondo=(E,x,z,r,o={})=>{const c=Object.assign({x,z,r},o);E.col.push(c);return c};
/* hasta dónde llega la cámara de A a B sin tocar una pared (0 a 1). m: aire que deja. Las ventanas también cuentan como pared */
function rayoCam(E,A,B,m){let T=1;const dx=B[0]-A[0],dy=B[1]-A[1],dz=B[2]-A[2];for(const c of rejilla(E).camo){if(c.off)continue;let a=0,b=T;if(c.r){const q=c.r+m,x=A[0]-c.x,z=A[2]-c.z,k=dx*dx+dz*dz,h=x*dx+z*dz,r=Math.max(0,x*x+z*z-q*q);if(k<1e-9||h>=0)continue;const D=h*h-k*r;if(D<0)continue;a=(-h-Math.sqrt(D))/k;if(a<T)T=a;continue}
    const x=A[0]-c.x,z=A[2]-c.z,X=c.hx+m,Z=c.hz+m;if(Math.abs(x)>X&&Math.abs(x+dx)>X&&x*(x+dx)>0||Math.abs(z)>Z&&Math.abs(z+dz)>Z&&z*(z+dz)>0)continue;const fy=c.y1!=null;
    /* si sale de más cerca que el margen, usa el aire que haya: nunca se salta una pared */const ga=Math.max(Math.abs(x)-c.hx,Math.abs(z)-c.hz,fy?Math.max(c.y0-A[1],A[1]-c.y1):-9);if(ga<=0)continue;const e=Math.min(m,ga-.004);
    let ok=1;for(const[o,d,l,h]of[[x,dx,-c.hx-e,c.hx+e],[z,dz,-c.hz-e,c.hz+e],[A[1],dy,fy?c.y0-e:-1e3,fy?c.y1+e:1e3]]){if(Math.abs(d)<1e-7){if(o<=l||o>=h){ok=0;break}continue}let t0=(l-o)/d,t1=(h-o)/d;if(t0>t1)[t0,t1]=[t1,t0];if(t0>a)a=t0;if(t1<b)b=t1;if(a>=b){ok=0;break}}if(ok&&a<T)T=a}return T}
/* dentro de una casa la cámara tampoco sale por las puertas ni cruza el piso o el techo */
function rayoCasa(E,A,B,m){const q=casaDe(E,{x:A[0],z:A[2]});if(!q)return 1;const H=q[0],[a1,b1]=enCasa(H,B[0],B[2]),a0=q[1],b0=q[2];let T=1;/* parado en el hueco de la puerta ese lado no cuenta: ahí mandan las paredes dibujadas */const co=(o,d,l)=>{if(d>1e-6&&o<l)T=Math.min(T,(l-o)/d);else if(d<-1e-6&&o>-l)T=Math.min(T,(-l-o)/d)};co(a0,a1-a0,H.w/2-.16-m);co(b0,b1-b0,H.d/2-.16-m);const dy=B[1]-A[1];
  for(let k=0;k<=H.p;k++){const y=k*HC+(dy>0?-.12-m:.12+m*.6),t=(y-A[1])/(dy||1e-9);if(t<=0||t>=T||Math.abs(dy)<1e-6)continue;if(H.es&&k&&k<H.p){const a=a0+(a1-a0)*t,b=b0+(b1-b0)*t;if(Math.abs(a-H.es.x)<H.es.w/2-m&&b<H.es.z0-m&&b>H.es.z1+m)continue}T=t}return T}
/* reparte los choques en cuadros de 6 m: cada quien revisa solo lo que tiene al lado y no todo el lugar */
const rejilla=E=>{const R=E._re;if(R&&R.col===E.col&&R.n===E.col.length)return R;const N=E.ex?204:60,g=Array.from({length:N*N},()=>null),V=[],q=E._re={col:E.col,n:E.col.length,N,g,muros:E.col.filter(c=>c.alto&&!c.r),camo:E.col.filter(c=>c.r?c.torre:c.alto||c.cam),nada:V},k=v=>clamp(Math.floor(v/6)+N/2,0,N-1);for(const c of E.col){const hx=(c.r||c.hx)+1.5,hz=(c.r||c.hz)+1.5;for(let j=k(c.z-hz);j<=k(c.z+hz);j++)for(let i=k(c.x-hx);i<=k(c.x+hx);i++)(g[j*N+i]||(g[j*N+i]=[])).push(c)}return q};
const cercanos=(E,x,z)=>{const R=rejilla(E),N=R.N;return R.g[clamp(Math.floor(z/6)+N/2,0,N-1)*N+clamp(Math.floor(x/6)+N/2,0,N-1)]||R.nada};
function choca(E,e,r){ // empuja al personaje fuera de las cosas sólidas
  let gate=null;for(const c of cercanos(E,e.x,e.z)){if(c.off||c.bajo&&(e.y>.45||(e.y||0)+(e.base||0)-(c.y0||0)>.56)||c.si&&!c.si(e))continue;if(c.y1!=null){const y=(e.base||0)+(e.y||0);if(y>=c.y1-.25||y<c.y0-.9)continue}const dx=e.x-c.x,dz=e.z-c.z;if(c.r){const q=c.r+r;if(Math.abs(dx)<q&&Math.abs(dz)<q){const l=hyp(dx,dz);if(l<q&&l>1e-4){e.x=c.x+dx/l*q;e.z=c.z+dz/l*q}}}
    else{const ax=Math.abs(dx),az=Math.abs(dz);if(ax<c.hx+r&&az<c.hz+r){const px=c.hx+r-ax,pz=c.hz+r-az;if(ax>c.hx&&az>c.hz){const qx=ax-c.hx,qz=az-c.hz,l=hyp(qx,qz);if(l<r&&l>1e-4){e.x+=Math.sign(dx)*qx/l*(r-l);e.z+=Math.sign(dz)*qz/l*(r-l)}}else if(px<pz)e.x+=Math.sign(dx||1)*px;else e.z+=Math.sign(dz||1)*pz;if(c.gate)gate=c}}}
  return gate}
function libreTiro(E,x0,z0,x1,z1,ya=1.3,yb=ya){const dx=x1-x0,dz=z1-z0;for(const c of rejilla(E).muros){if(c.off)continue;let a=0,b=1;const f=(o,d,m,h)=>{if(Math.abs(d)<1e-6)return Math.abs(o-m)<h;let t0=(m-h-o)/d,t1=(m+h-o)/d;if(t0>t1)[t0,t1]=[t1,t0];a=Math.max(a,t0);b=Math.min(b,t1);return a<b};if(f(x0,dx,c.x,c.hx)&&f(z0,dz,c.z,c.hz)){if(c.y1!=null){const y=ya+(yb-ya)*a;if(y<c.y0||y>=c.y1)continue}return false}}return true}

/* lo que hay a la altura del cuerpo (62 cm a 1.72 m): postes, alas, mesas, cajas... S guarda hasta dónde sube, en pasos de 2 cm.
   Sale de la misma malla que se dibuja, así que el jugador no atraviesa nada aunque a esa cosa no se le haya puesto choque a mano */
/* mapa de cubos de 25 cm con todo lo que se ve, hasta 8 m de alto: por ahí no pasa la cámara. Lo delgado (postes, cables, barandas sueltas) no cuenta, pero una fila de barrotes sí */
function cubos(H,FI,x0,y0,z0,x1,y1,z1,x2,y2,z2){const ma=Math.max(y0,y1,y2),mi=Math.min(y0,y1,y2);if(ma<.35||mi>8)return;const a=Math.hypot(x1-x0,y1-y0,z1-z0),b=Math.hypot(x2-x1,y2-y1,z2-z1),c=Math.hypot(x0-x2,y0-y2,z0-z2),l=Math.max(a,b,c),ux=x1-x0,uy=y1-y0,uz=z1-z0,vx=x2-x0,vy=y2-y0,vz=z2-z0,ar=Math.hypot(uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx);if(l<.3||ar<1e-4)return;const alt=ar/l,M=alt<.24?FI:H.V,n=H.n,o=H.o,na=Math.ceil(Math.max(a,c)*5.5),nb=Math.ceil(b*5.5);if(na>600)return;
  for(let i=0;i<=na;i++){const s=i/na,k=Math.max(1,Math.ceil(nb*s));for(let j=0;j<=k;j++){const t=s*j/k,r=s-t,y=y0+uy*r+vy*t;if(y<.3||y>=8)continue;const p=Math.floor((x0+ux*r+vx*t-o)*4),q=Math.floor((z0+uz*r+vz*t-o)*4);if(p>=0&&q>=0&&p<n&&q<n)M[q*n+p]|=1<<(y*4|0)}}}
function cercas(H,F){const{n,V}=H,f=(i,d)=>F[i+d]|F[i+2*d];for(let j=2;j<n-2;j++)for(let i=2;i<n-2;i++){const k=j*n+i,a=F[k];if(!a)continue;let m=0;for(const d of[1,n,n+1,n-1])m|=f(k,d)&f(k,-d);V[k]|=a&m}}
/* de A hacia B, en metros: dónde topa. Si A ya está pegado a algo, espera a salir de ahí */
function rayoCubo(E,A,B){const H=E.alt,L=hyp(B[0]-A[0],B[1]-A[1],B[2]-A[2]);if(!H||!H.V||L<1e-4)return 1e9;const{n,o,V}=H,dx=(B[0]-A[0])/L,dy=(B[1]-A[1])/L,dz=(B[2]-A[2])/L,l=hyp(dx,dz)||1,px=-dz/l*.13,pz=dx/l*.13,en=(x,y,z)=>{if(y<.3||y>=8)return 0;const i=Math.floor((x-o)*4),j=Math.floor((z-o)*4);return i>=0&&j>=0&&i<n&&j<n?V[j*n+i]>>>(y*4|0)&1:0};
  for(const s of[0,1,-1]){let libre=0;for(let t=.05;t<L;t+=.07){const x=A[0]+dx*t+px*s,y=A[1]+dy*t,z=A[2]+dz*t+pz*s;if(en(x,y,z)){if(libre||t>(s?.48:.30))return t}else libre=1}}return 1e9}
/* las construcciones del campamento se mueven: sus cubos se suman a los fijos cada vez que cambian */
function cubosEd(E){const H=E.alt;if(!H)return;H.V0=H.V0||H.V;H.V=H.V0.slice();const F=new Uint32Array(H.n*H.n);for(const b of S.b){if(b.oculto||b.t==='jeep')continue;const t=mallaEd(b.t,b.l).tr,s=Math.sin(b.r*PI/2),c=Math.cos(b.r*PI/2);for(let i=0;i<t.length;i+=9){const q=[];for(let k=0;k<9;k+=3)q.push(t[i+k]*c+t[i+k+2]*s+b.x,t[i+k+1],-t[i+k]*s+t[i+k+2]*c+b.z);cubos(H,F,...q)}}cercas(H,F)}
const BY0=.66,BY1=1.72;function franja(H,x0,y0,z0,x1,y1,z1,x2,y2,z2,BY0=.66,mt=0){const mi=Math.min(y0,y1,y2),ma=Math.max(y0,y1,y2);if(mi>BY1||ma<BY0)return;const P=[x0,y0,z0,x1,y1,z1,x2,y2,z2],Q=[];
  /* recorta el triángulo a la franja y marca su orilla */for(let i=0;i<3;i++){const a=i*3,b=(i+1)%3*3,ya=P[a+1],yb=P[b+1],d=yb-ya,t=[];if(ya>=BY0&&ya<=BY1)Q.push(P[a],P[a+2]);if(d){for(const y of[BY0,BY1]){const k=(y-ya)/d;if(k>0&&k<1)t.push(k)}t.sort();for(const k of t)Q.push(P[a]+(P[b]-P[a])*k,P[a+2]+(P[b+2]-P[a+2])*k)}}
  const n=H.n,o=H.o,s=Math.min(250,Math.round(Math.max(ma,mt)*50)),m=Q.length/2;for(let i=0;i<m;i++){const a=i*2,b=(i+1)%m*2,dx=Q[b]-Q[a],dz=Q[b+1]-Q[a+1],N=Math.max(1,Math.ceil(Math.max(Math.abs(dx),Math.abs(dz))*6));for(let k=0;k<=N;k++){const u=Math.floor((Q[a]+dx*k/N-o)*4),w=Math.floor((Q[a+1]+dz*k/N-o)*4);if(u>=0&&w>=0&&u<n&&w<n){const q=w*n+u;if(s>H.S[q])H.S[q]=s}}}}
/* ¿el cuerpo de quien pisa a la altura y toparía ahí? */
const tapado=(E,x,z,y)=>{const H=E.alt;if(!H||!H.S)return false;const i=Math.floor((x-H.o)*4),j=Math.floor((z-H.o)*4);return i>=0&&j>=0&&i<H.n&&j<H.n&&H.S[j*H.n+i]*.02>y+.64};
/* separa al jugador de esas cosas y lo deja resbalar por el lado, igual que con una pared */
function sueltaS(E,e,y,r){const H=E.alt;if(!H||!H.S)return;for(let v=0;v<3;v++){const i0=Math.floor((e.x-r-H.o)*4),i1=Math.floor((e.x+r-H.o)*4),j0=Math.floor((e.z-r-H.o)*4),j1=Math.floor((e.z+r-H.o)*4);let m=r-1e-4,bx=0,bz=0;for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){if(i<0||j<0||i>=H.n||j>=H.n||!(H.S[j*H.n+i]*.02>y+.64))continue;const x=H.o+i/4,z=H.o+j/4,dx=e.x-clamp(e.x,x,x+.25),dz=e.z-clamp(e.z,z,z+.25),l=hyp(dx,dz);if(l>1e-5&&l<m){m=l;bx=dx/l;bz=dz/l}}if(!bx&&!bz)return;e.x+=bx*(r-m);e.z+=bz*(r-m)}}
/* el choque de cada edificio se encoge hasta donde de verdad se ve: ni paredes invisibles ni galerías cerradas */
function ajustaEd(E){const H=E.alt;if(!H)return;const u=v=>Math.floor((v-H.o)*4);for(const c of E.col){if(!c.ed||c.r||!c.alto)continue;let a=9e9,b=-9e9,d=9e9,e=-9e9;const X0=c.x-c.hx,X1=c.x+c.hx,Z0=c.z-c.hz,Z1=c.z+c.hz;
    /* una hilera cuenta como pared si tiene bastante, no por un poste suelto */const n=(i0,i1,j0,j1)=>{let k=0;for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++)if(i>=0&&j>=0&&i<H.n&&j<H.n&&H.S[j*H.n+i])k++;return k};const I0=u(X0),I1=u(X1),J0=u(Z0),J1=u(Z1),mx=(J1-J0)*.45,mz=(I1-I0)*.45;let i0=I0,i1=I1,j0=J0,j1=J1;const T=9;while(i0<I0+T&&n(i0,i0+1,J0,J1)<mx)i0++;while(i1>I1-T&&n(i1-1,i1,J0,J1)<mx)i1--;while(j0<J0+T&&n(I0,I1,j0,j0+1)<mz)j0++;while(j1>J1-T&&n(I0,I1,j1-1,j1)<mz)j1--;
    if(i0>=I0+T)i0=I0;if(i1<=I1-T)i1=I1;if(j0>=J0+T)j0=J0;if(j1<=J1-T)j1=J1;a=i0>I0?H.o+i0/4:X0;b=i1<I1?H.o+(i1+1)/4:X1;d=j0>J0?H.o+j0/4:Z0;e=j1<J1?H.o+(j1+1)/4:Z1;if(b-a<2||e-d<2)continue;c.x=(a+b)/2;c.z=(d+e)/2;c.hx=(b-a)/2;c.hz=(e-d)/2}E._re=null}
/* marcos de ventana, zócalos y molduras pegados a una pared no cuentan aparte: la pared ya frena. Si contaran, uno se quedaría enganchado en cada ventana */
function limpiaS(E){const H=E.alt;if(!H||!H.S)return;for(const c of E.col){if(c.r||!c.alto||c.y0>1)continue;const m=c.casa?.36:.52,i0=Math.max(0,Math.floor((c.x-c.hx-m-H.o)*4)),i1=Math.min(H.n-1,Math.floor((c.x+c.hx+m-H.o)*4)),j0=Math.max(0,Math.floor((c.z-c.hz-m-H.o)*4)),j1=Math.min(H.n-1,Math.floor((c.z+c.hz+m-H.o)*4));for(let j=j0;j<=j1;j++)H.S.fill(0,j*H.n+i0,j*H.n+i1+1)}
  /* las escaleras de las casas tienen su propio choque y su propio piso */for(const h of E.casas||[])if(h.es){const e=h.es;for(let a=e.x-e.w/2-.35;a<=e.x+e.w/2+.35;a+=.12)for(let b=e.z1-.2;b<=e.z0+.6;b+=.12){const i=Math.floor((h.x+a*h.cs+b*h.sn-H.o)*4),j=Math.floor((h.z-a*h.sn+b*h.cs-H.o)*4);if(i>=0&&j>=0&&i<H.n&&j<H.n)H.S[j*H.n+i]=0}}}
/* altura del piso en un punto. y = a qué altura está quien pregunta: solo sube escalones, no techos */
const enAgua=(E,x,z)=>E.mundo&&(Math.abs(x)>E.mundo.pl||Math.abs(z)>E.mundo.pl)?E.mundo.mojado(x,z):(E.agua||[]).some(q=>q.r?hyp(x-q.x,z-q.z)<q.r:Math.abs(x-q.x)<q.hx&&Math.abs(z-q.z)<q.hz);
function pisoMapa(E,x,z,y,al=.62){if(E.mundo&&(Math.abs(x)>E.mundo.pl||Math.abs(z)>E.mundo.pl)){const h=E.mundo.piso(x,z);return h<-1.32?-1.32:h}const H=E.alt;let a=0,c=0;if(H){const i=Math.floor((x-H.o)*4),j=Math.floor((z-H.o)*4);if(i>=0&&j>=0&&i<H.n&&j<H.n){const q=j*H.n+i;a=H.A[q];c=H.C[q]}}if(c>0&&c<=y+al)return c;const w=E.agua&&enAgua(E,x,z);if(a>(w?.2:.02)&&a<=y+(y<-.5?1.95:al))return a;return w?-1.32:0}
/* campo de flujo para que los zombis rodeen las paredes */
const FX=210;let FN=130,F0=-65;const flow={d:new Uint16Array(FX*FX),b:new Uint8Array(FX*FX),q:new Int32Array(FX*FX)};
function mapaChoque(E){F0=E.lim>66?-Math.ceil(E.lim+7):-65;FN=-2*F0;flow.b.fill(0);for(const c of E.col){if(c.gate||c.off||c.y0>1)continue;const hx=(c.r||c.hx)+.42,hz=(c.r||c.hz)+.42;for(let i=Math.max(0,Math.ceil(c.x-hx-F0-.5));i<=Math.min(FN-1,Math.floor(c.x+hx-F0-.5));i++)for(let j=Math.max(0,Math.ceil(c.z-hz-F0-.5));j<=Math.min(FN-1,Math.floor(c.z+hz-F0-.5));j++)flow.b[j*FN+i]=1}}
function flujo(x,z){const{d,b,q}=flow;d.fill(65535,0,FN*FN);const s=clamp(Math.floor(z-F0),1,FN-2)*FN+clamp(Math.floor(x-F0),1,FN-2);let h=0,t=0;d[s]=0;q[t++]=s;while(h<t){const c=q[h++],n=d[c]+1,x=c%FN;for(const k of[1,-1,FN,-FN]){const e=c+k;if(e<0||e>=FN*FN||(k===1&&x===FN-1)||(k===-1&&x===0))continue;if(d[e]>n&&!b[e]){d[e]=n;q[t++]=e}}}}
function dirFlujo(x,z){if(E0&&E0.mundo&&(Math.max(Math.abs(x),Math.abs(z))>E0.mundo.pl-12||Math.max(Math.abs(P1.x),Math.abs(P1.z))>E0.mundo.pl-12)){const a=P1.x-x,b=P1.z-z,l=hyp(a,b)||1;return[a/l,b/l]}const{d,b}=flow,i=Math.floor(x-F0),j=Math.floor(z-F0);if(i<1||j<1||i>=FN-1||j>=FN-1)return[-Math.sign(x)*(Math.abs(x)>Math.abs(z)?1:0),-Math.sign(z)*(Math.abs(z)>=Math.abs(x)?1:0)];let m=d[j*FN+i],bx=0,bz=0;if(m===65535)m=65534;
  for(let a=-1;a<=1;a++)for(let c=-1;c<=1;c++){if(!a&&!c)continue;const e=(j+c)*FN+i+a;if(a&&c&&(b[j*FN+i+a]||b[(j+c)*FN+i]))continue;const v=d[e]+(a&&c?.1:0);if(v<m){m=v;bx=i+a+.5+F0-x;bz=j+c+.5+F0-z}}
  const l=hyp(bx,bz)||1;return[bx/l,bz/l]}

function hierbas(T,S,n,lim,ok,r){for(let i=0;i<n;i++){const x=r.r(-lim,lim),z=r.r(-lim,lim);if(!ok(x,z)||!T.paso(x,z,1.9,.7))continue;T.at(x,z,0,B=>{V.hierba(B,0,0,r.r(.6,1.25));if(r()<.5)V.hierba(B,r.r(-.6,.6),r.r(-.6,.6),r.r(.5,1))})}}
/* grietas, parches y manchas en la calle, y basura regada: solo en los lugares abandonados */
function calleVieja(T,S,r,lim){if(!VEJ)return;const c=S.d;for(const[x,z,w,d]of S.cal.length?S.cal:S.roads){const h=w>d,l=Math.min(h?w:d,lim*2),a=h?d:w,P=(u,v)=>h?[x+u,z+v]:[x+v,z+u];
  for(let i=0;i<l/9;i++){let u=r.r(-l/2,l/2),v=r.r(-a/2,a/2),an=r()*TAU;c.strokeStyle='rgba(24,22,20,.62)';c.lineJoin='round';const br=(u,v,an,n,g)=>{c.lineWidth=g;c.beginPath();c.moveTo(...P(u,v));for(let k=0;k<n;k++){an+=r.r(-.7,.7);u+=Math.cos(an)*r.r(.3,.8);v+=Math.sin(an)*r.r(.3,.8);if(Math.abs(v)>a/2)break;c.lineTo(...P(u,v));if(n>4&&r()<.25){c.stroke();br(u,v,an+r.r(.6,1.2),n>>1,g*.7);c.lineWidth=g;c.beginPath();c.moveTo(...P(u,v))}}c.stroke()};br(u,v,an,r.i(5,12),r.r(.05,.11));
    if(r()<.35){const[p,q]=P(r.r(-l/2,l/2),r.r(-a/2+1,a/2-1));c.fillStyle='rgba(38,36,34,.42)';c.save();c.translate(p,q);c.rotate(r.r(-.15,.15));c.fillRect(-r.r(.6,1.6),-r.r(.5,1.2),r.r(1.4,3.2),r.r(1,2.4));c.restore()}
    if(r()<.4){const[p,q]=P(r.r(-l/2,l/2),(r()<.5?-1:1)*(a/2-r.r(0,1)));S.m.globalCompositeOperation='source-over';S.mancha(p,q,r.r(1.2,2.8),'g',.95);S.m.globalCompositeOperation='lighter'}}
  for(let i=0;i<l/11;i++){const[p,q]=P(r.r(-l/2,l/2),r.r(-a/2-2,a/2+2));if(Math.abs(p)<lim&&Math.abs(q)<lim)T.at(p,q,0,B=>basura(B,0,0,r.r(1.4,3)))}}}
/* bordillo de las aceras a los dos lados de cada calle, cortado en los cruces */
function bordillos(T,S,lim=74){for(const[x,z,w,d]of S.cal){const h=w>d,l=h?w:d,an=(h?d:w)/2+.14;for(const s of[-1,1])for(let a=-l/2+2;a<l/2;a+=4){const X=h?x+a:x+s*an,Z=h?z+s*an:z+a;if(Math.abs(X)>lim||Math.abs(Z)>lim||S.roads.some(q=>(q[0]!==x||q[1]!==z||q[2]!==w)&&Math.abs(X-q[0])<q[2]/2+(h?2.1:.1)&&Math.abs(Z-q[1])<q[3]/2+(h?.1:2.1)))continue;T.at(X,Z,h?0:PI/2,B=>B.box(0,0,0,4,.15,.28,'#c4bcab',L.liso,{j:.06}))}}}
const enVia=(S,x,z,m=0)=>S.roads.some(q=>Math.abs(x-q[0])<q[2]/2+m&&Math.abs(z-q[1])<q[3]/2+m);
const enBlq=(S,x,z,m=0)=>S.blq.some(q=>Math.abs(x-q[0])<q[2]/2+m&&Math.abs(z-q[1])<q[3]/2+m);
function chatarra(E,T,S,x,z,ry,fn,l=4.1,w=1.9,arg){T.carro(x,z,ry,fn,arg);const n=l>6?4:3;for(let i=0;i<n;i++){const t=(i/(n-1)-.5)*(l-w);redondo(E,x+Math.sin(ry)*t,z+Math.cos(ry)*t,w/2+.05)}S.aceite(x,z,l*.62)}
const COCHES=['#a8452f','#8fa3aa','#c2a04e','#6f8a5c','#d6d2c6','#4a6f94','#b5683f'];

/* ----- datos de construcciones ----- */
const BD={
  comando:{n:'Comando',w:9.4,d:8,max:1,c:{madera:120,metal:120,monedas:40},t:'El corazón de la base. Su nivel deja subir los demás edificios.'},
  cuartel:{n:'Cuartel',w:7,d:5.8,max:2,c:{madera:90,metal:50},t:'Camas para sobrevivientes. Desde el nivel 2 un compañero armado sale contigo.'},
  agua:{n:'Tanques de agua',w:4.6,d:4,max:3,c:{metal:60,madera:20},p:'agua',v:14,t:'Recoge agua por minuto.'},
  huerto:{n:'Huerto',w:7.8,d:6.2,max:3,c:{madera:70,agua:30},p:'comida',v:14,t:'Produce comida por minuto. Los sobrevivientes ayudan a sembrar.'},
  aserradero:{n:'Aserradero',w:6.8,d:4.4,max:2,c:{metal:70,comida:30},p:'madera',v:11,t:'Corta madera por minuto.'},
  taller:{n:'Taller',w:7,d:5.4,max:1,c:{madera:110,metal:80},p:'metal',v:8,t:'Saca metal por minuto. Tuerca sube de nivel el jeep y lo modifica.'},
  enfermeria:{n:'Enfermería',w:7.8,d:5,max:1,c:{madera:90,metal:60,agua:40},t:'+20 de vida por nivel y te cura dentro de la base.'},
  almacen:{n:'Almacén',w:6.4,d:6,max:3,c:{madera:100,metal:40},t:'Guarda más recursos: +400 de espacio por nivel.'},
  cocina:{n:'Cocina',w:5.4,d:4.4,max:1,c:{madera:90,metal:40,agua:40},p:'comida',v:10,t:'Saca comida por minuto. Doña Fella te da de comer y te sube la salud.'},
  armeria:{n:'Armería',w:5.6,d:4.6,max:1,c:{metal:140,madera:60},t:'Aquí se fabrican y se mejoran las armas. Cada nivel sube en dos el máximo.'},
  generador:{n:'Generador',w:4.4,d:3.8,max:1,c:{metal:120,monedas:20},t:'Electricidad: todo lo que produce la base rinde más.'},
  radio:{n:'Torre de radio',w:3.6,d:3.6,max:1,c:{metal:110,monedas:20},t:'La antena de Kiara. Conecta la base con las ciudades.'},
  helipuerto:{n:'Helipuerto',w:7,d:7,max:1,c:{metal:90,madera:60},t:'De aquí se vuela a las ciudades. Cada nivel abarata los pasajes.'},
  torre:{n:'Torre de vigilancia',w:3.6,d:3.8,max:6,c:{madera:70,metal:70},t:'Un vigía dispara a todo zombi que se acerque.'}
};
const DD={fogata:['Fogata',3.6,3.6,{madera:15}],sacos:['Sacos de arena',3.6,1,{madera:12}],erizo:['Barricada',3.6,2,{metal:18}],tienda:['Tienda de campaña',4.6,2.8,{madera:25}],farol:['Farol',1,1.6,{metal:22}],bandera:['Bandera',1.2,1.2,{madera:20,monedas:10}],palma:['Palma',1.4,1.4,{agua:15}],arbol:['Árbol',1.6,1.6,{agua:15}],jeep:['Jeep blindado',2.6,5,{metal:120,monedas:60}]};
const EB=1.22;for(const k in BD){BD[k].w*=EB;BD[k].d*=EB}
for(const k in DD){const d=DD[k];BD[k]={n:d[0],w:d[1],d:d[2],c:d[3],max:20,deco:1,t:'Decoración para tu base.'}}
const costo=(t,l)=>{const o={};for(const k in BD[t].c)o[k]=Math.round(BD[t].c[k]*Math.pow(1.75,l-1)*(l>1?1.15:1)/5)*5;return o};
const costoMur=l=>({madera:Math.round(80*Math.pow(1.7,l-1)),metal:Math.round(110*Math.pow(1.7,l-1))});
const mCache={};const mallaEd=(t,l)=>{const k=t+l;if(!mCache[k]){const B=new MB();B.rnd=RNG(t.length*31+l);if(!BD[t].deco)B.push(0,0,0,0,0,0,EB);ED[t](B,l);const v=B.v,tr=[];for(let i=0;i<v.length;i+=13)if(v[i-i%39+12]!==5)tr.push(v[i],v[i+1],v[i+2]);mCache[k]=mesh(B);mCache[k].tr=tr}return mCache[k]};
const huella=(b)=>{const d=BD[b.t];return b.r%2?[d.d,d.w]:[d.w,d.d]};

/* ----- CAMPAMENTO ----- */
let camp;
function lucesDe(b,E){const q=BD[b.t].deco?1:EB,c=Math.cos(b.r*PI/2)*q,s=Math.sin(b.r*PI/2)*q,P=(x,z)=>[b.x+x*c+z*s,b.z-x*s+z*c];const add=(x,y,z,r,col,o={})=>{const[p,w]=P(x,z);E.lights.push(Object.assign({x:p,y:y*(BD[b.t].deco?1:EB),z:w,r,c:col,ed:1},o))};
  if(b.t==='fogata')add(0,.9,0,10,[3,1.35,.4],{fire:1});if(b.t==='farol')add(0,4.4,1.1,12,[2.2,1.6,.9]);if(b.t==='torre')add(0,3.2+b.l*.35+1.2,1.8,9,[1.6,1.4,1]);if(b.t==='comando')add(-1.7,3,4.2,11,[2,1.4,.75],{hs:.7});if(b.t==='cuartel')add(-.4,2.4,2.8,8,[1.8,1.2,.6],{hs:.6});if(b.t==='taller')add(0,2.6,2.6,8,[1.9,1.3,.6],{hs:.6});if(b.t==='enfermeria')add(0,2.5,3,8,[1.4,1.6,1.4],{hs:.6})}
function hacerCampo(){
  const E=camp=esc();E.campo=1;E.lim=58;const S=E.S=new Suelo(150),T=new Trozos(),r=RNG(21);S.sinAcera=1;
  // caminos
  S.via(0,0,150,5.4);S.via(0,0,5.4,150);S.via(0,43,150,8);S.via(0,-43,150,8);S.via(44,0,7,150,0);
  for(let i=0;i<76;i++){const x=r.r(-24,24),z=r.r(-24,24);if(Math.abs(x)>4&&Math.abs(z)>4)S.mancha(x,z,r.r(3.5,7),'g',.66)}
  for(const[x,z]of[[0,0],[6,5],[-6,5],[6,-5],[-6,-5]])S.mancha(x,z,7,'g',.5);
  for(let i=0;i<40;i++)S.mancha(r.r(-70,70),r.r(-70,70),r.r(3,8),'g',r.r(.4,.9));for(let i=0;i<24;i++){const a=i/24*4|0,q=r.r(-26,26);S.mancha(a===0?q:a===1?q:a===2?29:-29,a===0?29:a===1?-29:q,r.r(3,5),'g',.7)}
  S.mancha(0,30,8,'g',.7);S.mancha(-8,33,8,'g',.7);for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]])S.sombra(a*MUR,b*MUR,a?1:MUR*2,a?MUR*2:1,.7);S.llanta(-4,60,0,27);S.llanta(9,40,1,26);S.llanta(1,20,-9,8);S.llanta(-1,-8,12,-14);
  for(let i=0;i<14;i++)S.aceite(r.r(-3,3)*(i%2?1:8),r.r(-3,3)*(i%2?8:1),r.r(.6,1.6));S.cruce(0,4.4,5,1.2);
  // alrededores
  for(const[x,z,ry,c]of[[-17,41,1.2,0],[-34,45,1.7,1],[16,46,-1.3,2],[-40,-41,1.4,3],[12,-45,1.75,4],[33,-42,-1.5,5],[43,14,.2,6],[45,-20,3,0],[-50,10,.4,1],[-20,-34,.7,2]])chatarra(E,T,S,x,z,ry,VH.carro,4.1,1.9,COCHES[c]);
  chatarra(E,T,S,30,42,1.4,VH.guagua,8.2,2.5,'#c08f35');
  for(const[x,z]of[[6,32],[-10,37],[-6,33],[9,36],[33,5],[34,-6],[-33,6],[-32,-6],[5,-33],[-7,-32],[-14,34]]){T.at(x,z,r()*3,K.erizo&&(B=>K.erizo(B,0,0)));redondo(E,x,z,1)}
  for(let i=0;i<70;i++){const x=r.r(-68,68),z=r.r(-68,68);if(Math.abs(x)<30&&Math.abs(z)<30||enVia(S,x,z,1.2))continue;const q=r();if(q<.3){T.at(x,z,0,B=>V.seco(B,0,0,r.r(5,8)));redondo(E,x,z,.35)}else if(q<.5){T.at(x,z,0,B=>V.palma(B,0,0,r.r(5,7.5)));redondo(E,x,z,.3)}else if(q<.68){T.at(x,z,0,B=>V.frondoso(B,0,0,r.r(4.5,7)));redondo(E,x,z,.4)}else if(q<.8)T.at(x,z,0,B=>V.roca(B,0,0,r.r(.7,1.6)));else T.at(x,z,0,B=>V.mata(B,0,0,r.r(.7,1.3)))}
  for(let i=0;i<90;i++){const x=r.r(-66,66),z=r.r(-66,66);if(Math.abs(x)<28&&Math.abs(z)<28||enVia(S,x,z,.4))continue;T.at(x,z,0,B=>V.mata(B,0,0,r.r(.35,.8)))}
  for(let i=0;i<4;i++){const x=-48+i*30;T.at(x,37.6,0,B=>K.lampara(B,0,0,0,6));T.at(x+8,-37.6,PI,B=>K.lampara(B,0,0,0,6))}
  hierbas(T,S,2600,66,(x,z)=>!enVia(S,x,z,-.3)&&!(Math.abs(x)<27.5&&Math.abs(z)<27.5&&r()<.72)&&!(Math.abs(Math.abs(x)-MUR)<.8&&Math.abs(z)<27),r);
  for(let i=0;i<30;i++){const x=r.r(-24,24),z=r.r(-24,24);if(Math.abs(x)>4&&Math.abs(z)>4)T.at(x,z,0,B=>V.roca(B,0,0,r.r(.12,.3)))}
  for(const ax of[0,1])for(const s of[1,-1])for(let a=-23;a<=23;a+=r.r(2.6,4.4)){if(Math.abs(a)<8)continue;const p=s*r.r(23.9,24.6),x=ax?p:a,z=ax?a:p,q=r(),ry=ax?PI/2:0;if(Math.abs(x)>23&&Math.abs(z)>23)continue;
    T.at(x,z,ry,B=>{if(q<.22){K.caja(B,0,0,0,.9,.2);K.caja(B,1,0,.1,.75,-.3);if(r()<.6)K.caja(B,.3,.72,0,.65,.5)}else if(q<.42){K.barril(B,0,0,r.p([C.azul,C.oxi,C.verde]));K.barril(B,.8,.1,r.p([C.azul,C.oxi,C.verde]))}else if(q<.58){for(let i=0;i<5;i++)B.beam([i*.3-.6,0,s*-.5*(ax?1:1)],[i*.3-.7,2.3,s*.35],.13,i%2?C.mad:C.madO,L.madera)}else if(q<.72){K.llanta(B,0,0,0);K.llanta(B,.05,.25,0);K.llanta(B,.9,0,.1)}else if(q<.86){V.mata(B,0,0,1);V.mata(B,.8,.1,.7)}else K.saco(B,0,0,2.4,2)})}
  E.alt=T.altura(E.lim);E.items=T.fin();juntaFijo(E);Object.assign(E,S.fin());E.ground=groundM;
  E.colFijo=E.col;E.gates=[];
  for(const[ax,s]of[[0,1],[0,-1],[1,1],[1,-1]]){const g={x:ax?s*MUR:0,z:ax?0:s*MUR,ry:ax?PI/2:0,hp:1,max:1};g.it={m:null,x:g.x,z:g.z,ry:g.ry};g.col={x:g.x,z:g.z,hx:ax?.4:2.6,hz:ax?2.6:.4,gate:g};E.gates.push(g)}
  E.muro={m:null,x:0,z:0};E.lucesMur=[];for(const g of E.gates)E.lucesMur.push({x:g.x*.985,y:4,z:g.z*.985,r:10,c:[1.8,1.3,.75],hs:.8});for(const[a,b]of[[1,1],[1,-1],[-1,1],[-1,-1]])E.lucesMur.push({x:a*25.3,y:4.4,z:b*25.3,r:11,c:[1.6,1.5,1.2],hs:.9});
  rehacerMuro();rehacerCampo()}
function rehacerMuro(){const E=camp,n=S.muro;freeMesh(E.muro.m);let B=new MB();muralla(B,n);E.muro.m=mesh(B);freeMesh(E.gm);B=new MB();porton(B,n);E.gm=mesh(B);for(const g of E.gates){g.it.m=E.gm;g.max=g.hp=260+n*170}}
function rehacerCampo(){ // edificios -> dibujos, choques, luces
  const E=camp;E.items=E.items.filter(i=>i.fijo);E.items.push(E.muro);for(const g of E.gates)E.items.push(g.it);
  E.col=E.colFijo.slice();const w=(MUR-2.5)/1,h=w/2;for(const s of[1,-1])for(const k of[1,-1]){E.col.push({x:k*(2.5+h),z:s*MUR,hx:h,hz:.35},{x:s*MUR,z:k*(2.5+h),hx:.35,hz:h})}for(const k of[-1,1])E.col.push({x:k*4.9,z:MUR+.2,hx:1.45,hz:1.45});for(const g of E.gates)E.col.push(g.col);
  E.lights=E.lucesMur.slice();quitaJeep(E);for(const b of S.b){if(b.oculto)continue;if(b.t==='jeep'&&!E.jeep){ponJeep(E,b.x,b.z,b.r*PI/2);continue}const it=b._it||(Object.defineProperty(b,'_it',{value:{},writable:true,enumerable:false}),b._it);Object.assign(it,{m:mallaEd(b.t,b.l),x:b.x,z:b.z,ry:b.r*PI/2,b});E.items.push(it);const[a,c]=huella(b);if(b.t==='fogata')redondo(E,b.x,b.z,.95,{ed:b});else E.col.push({x:b.x,z:b.z,hx:a/2-.35,hz:c/2-.35,alto:!BD[b.t].deco,ed:b});lucesDe(b,E)}if(!E.jeep)ponJeep(E,3.4,21,0);heliCampo();cubosEd(E);
  mapaChoque(E);caballoCampo(E);G.ord=null;if(E0===E)ponPuestos()}

/* ----- edificios de la ciudad ----- */
const CASA=['#5fa8a0','#d98a7a','#d9b75a','#86a86a','#8aa3c4','#c9826a','#d6cdb8','#b98fae'];
const Z={
  letrero(B,x,y,z,w,h,f,ry=0){B.push(x,y,z,ry);B.box(0,0,-.04,w+.12,h+.12,.08,C.osc,L.chapa);const v=f/8;B.quad([[-w/2,.06,.05],[w/2,.06,.05],[w/2,h+.06,.05],[-w/2,h+.06,.05]],'#ffffff',L.letra,[[.01,v+.123],[.99,v+.123],[.99,v+.002],[.01,v+.002]]);B.pop()},
  ruina(B,w,d){const r=B.rnd,c='#a89d8c';for(const[x,z,a,l]of[[0,-d/2,0,w],[-w/2,0,PI/2,d],[w/2,0,PI/2,d],[0,d/2,0,w]]){B.push(x,0,z,a);const n=l/1.1|0;for(let i=0;i<n;i++){const h=r.r(.5,3.2);if(z>0&&(i===(n>>1)||i===(n>>1)-1))continue;B.box(-l/2+(i+.5)*l/n,0,0,l/n+.02,h,.3,c,i%3?L.ladrillo:L.estuco)}B.pop()}for(let i=0;i<14;i++)B.box(r.r(-w/2,w/2)*.8,0,r.r(-d/2,d/2)*.8,r.r(.3,.9),r.r(.15,.5),r.r(.3,.8),c,L.hormigon,{ry:r()*3});for(let i=0;i<4;i++)B.beam([r.r(-2,2),0,r.r(-2,2)],[r.r(-2,2),1.4,r.r(-2,2)],.12,C.madO,L.madera)},
  bomba(B){B.box(0,4.4,1,11,.5,7,'#e6e0d0',L.chapa,{bot:1});B.box(0,4.45,1,11.1,.2,7.1,'#c03423',L.liso);for(const a of[-3.6,3.6])for(const b of[-1,3])B.box(a,0,b,.4,4.4,.4,'#dcd6c6',L.estuco);for(const a of[-3.6,3.6]){B.box(a,0,1,1.3,.2,4.6,C.hor,L.hormigon);for(const b of[.2,1.8]){B.box(a,.2,b,.7,1.5,.5,'#c03423',L.chapa);B.box(a,1.2,b,.74,.35,.42,'#22282b',L.vidrio)}}Z.letrero(B,0,4.38,4.56,6,.55,3);bloque(B,0,-5.4,9,3,3.6,'#d9d1bd',L.estuco);ventanas(B,0,-5.4,9,3.6,[1],4,1,1.3,1.3);Z.letrero(B,0,2.5,-3.5,5,.7,3)},
  hospital(B){bloque(B,0,0,24,7,10,'#d3cdbd',L.estuco);B.box(0,3.3,0,24.2,.25,10.2,'#3f7d8c',L.estuco);ventanas(B,0,0,24,10,[1.2,4.6],9,4,1.4,1.3);bloque(B,-6,2,9,10,8,'#c8c2b2',L.estuco);ventanas(B,-6,2,9,8,[1.2,4.4,7.6],4,3,1.3,1.3);B.box(-6,3,7.6,7,.3,3.6,'#3f7d8c',L.estuco,{bot:1});for(const k of[-1,1])B.cyl(-6+k*3,0,9,.18,3,8,'#d8d4c8',L.estuco);Z.letrero(B,-6,3.35,9.42,6,.9,2);Z.letrero(B,5,5.8,5.1,7,1.1,2);
    for(let i=0;i<3;i++)K.ac(B,2+i*3,7,-1);K.solar(B,4,7,2,4,2);K.antena(B,-8,10,0,3);K.tanque(B,-4,.5,.9,1.6,'#dcd8cc',10);B.cyl(8,7.02,-1,2.4,.05,20,'#8a8880',L.hormigon)},
  conten(B,c,n=1){for(let k=0;k<n;k++){const y=k*2.5,q=k?B.rnd.r(-.2,.2):0;B.push(q,y,q*.6,q*.2);B.box(0,.1,0,2.4,2.35,6.1,k?B.rnd.p(CONT):c,L.zinc,{bot:1});for(const a of[-1,1])for(const b of[-1,1])B.box(a*1.15,0,b*3,.16,2.5,.16,C.osc);for(const b of[-1,1])B.box(0,2.42,b*3,2.4,.1,.16,C.osc);B.box(0,.2,3.07,.06,2.1,.04,C.osc);for(const a of[-.35,.35])B.box(a,.2,3.1,.05,2.1,.05,'#aaa');B.pop()}},
  puesto(B){K.parasol(B,0,0,3.4,2.4,2.2,0,'#c9c2ae');B.box(0,0,.3,2.4,.8,.8,C.mad,L.madera);K.caja(B,-1.2,0,-.6,.6);K.caja(B,1,0,-.7,.7,.4)},
  poste(B){B.cyl(0,0,0,.14,7.5,7,C.madO,L.hoja,{rt:.1});B.box(0,6.7,0,2.2,.12,.12,C.madO,L.madera);for(const k of[-.9,0,.9])B.cyl(k,6.8,0,.06,.2,6,'#5d7a80');B.cyl(.3,5.4,.15,.28,.8,10,'#7d8280',L.chapa)}
};
const CONT=['#a4452f','#2f6b8a','#c19a37','#5d7a4a','#7e7f7c','#8a5a34'];
/* botín en el suelo */
const LO={ // [malla, segundos, cantidad]
  comida:[B=>{K.caja(B,-.25,0,0,.8,.2,'#b58a4e');K.caja(B,.55,0,.2,.6,-.3,'#8fa05a');for(let i=0;i<4;i++)B.cyl(-.4+i*.17,.66,0,.08,.2,8,['#b8392b','#d2a23a','#4f7d4a','#c9c9c0'][i],L.chapa)},1.6,[14,24]],
  agua:[B=>{for(let i=0;i<4;i++){const x=(i%2)*.55-.3,z=(i>>1)*.55-.3;B.cyl(x,0,z,.23,.55,10,'#4f9cc4',L.liso);B.cyl(x,.55,z,.23,.14,10,'#4f9cc4',L.liso,{rt:.07});B.cyl(x,.69,z,.07,.08,8,'#e8e8e0')}},1.6,[14,24]],
  madera:[B=>{for(let i=0;i<6;i++)B.box(0,i*.13,(i%3-1)*.24,2,.12,.28,i%2?C.mad:'#b58d5c',L.madera,{ry:(i%3-1)*.08});B.push(.2,.95,0,.4);B.cyl(0,0,0,.16,1.6,8,C.madO,L.hoja,{ax:'x',top:'#c39c69'});B.pop()},1.8,[14,24]],
  metal:[B=>{const r=B.rnd;for(let i=0;i<8;i++)B.box(r.r(-.6,.6),r.r(0,.25),r.r(-.5,.5),r.r(.3,.9),.08+r()*.2,r.r(.2,.6),r.p(['#8d9294','#9a6a48','#6f7a80']),L.chapa,{ry:r()*3,rz:r.r(-.3,.3)});K.llanta(B,.5,0,.5);B.cyl(-.4,.2,.1,.08,1.3,7,'#8d9294',L.chapa,{ax:'x'})},2,[14,24]],
  monedas:[B=>{B.box(0,0,0,.8,.8,.7,'#4d565a',L.chapa);B.box(0,.05,.36,.68,.7,.05,'#5d686c',L.chapa);B.cyl(0,.42,.42,.12,.05,12,'#d8b44a',0,{ax:'z'})},2.6,[10,22]],
  pieza:[B=>{B.box(0,0,0,.9,.5,.6,'#c9a03a',L.chapa);B.box(0,.5,0,.94,.06,.64,'#3c3d3a',L.chapa);for(const k of[-1,1])B.box(k*.3,.02,.31,.1,.5,.03,'#3c3d3a',L.chapa);B.box(0,.58,0,.3,.07,.06,'#3c3d3a');B.sph(0,.8,0,.09,'#ffd34d',0,{ex:1,n:6,m:4})},1.4,[1,1]],
  botiquin:[B=>{B.box(0,0,0,.9,.5,.6,'#e7e4d8',L.liso);B.box(0,.5,0,.4,.02,.13,'#2f9a5c',0,{j:0});B.box(0,.5,0,.13,.021,.4,'#2f9a5c',0,{j:0});B.box(0,.5,0,.3,.1,.05,C.osc,0,{ry:0})},1.4,[1,1]]
};
const lCache={};const mallaLo=k=>lCache[k]||(lCache[k]=(()=>{const B=new MB();LO[k][0](B);return mesh(B)})());
const ZONAS=[
  {id:'barrio',n:'El Barrio',dif:1,req:1,t:'Casas de colores, colmados y patios. Buen lugar para empezar.',da:['comida','agua','madera'],col:'#5fa8a0'},
  {id:'autopista',n:'La Autopista',dif:2,req:1,t:'Una bomba de gas y decenas de carros abandonados llenos de piezas.',da:['metal','monedas','comida'],col:'#c08f35'},
  {id:'hospital',n:'Zona del Hospital',dif:3,req:2,t:'Botiquines y gente atrapada. Los corredores abundan.',da:['botiquin','agua','monedas'],col:'#3f7d8c'},
  {id:'puerto',n:'El Puerto',dif:4,req:3,t:'Contenedores repletos de material, vigilados por un Bruto.',da:['metal','madera','monedas'],col:'#a4452f'}
];
let zona;
function hacerZona(zi,int){const v=zi>3?0:1;VEJ=v;try{const E=v?hacerZona1(zi,int):hacerLugar(zi);VEJ=1;return juntaFijo(afueras(E,ZONAS[zi].id))}finally{VEJ=0}}
function hacerZona1(zi,int){
  const Zo=ZONAS[zi],E=zona=esc(),r=RNG(4100+zi*977+(int||0)*13);E.zi=zi;E.lim=60;const S=E.S=new Suelo(150),T=new Trozos();T.rnd=RNG(r.i(1,9e6));
  for(const a of[-40,0,40]){S.via(a,0,8,150);S.via(0,a,150,8)}for(const a of[-40,0,40])for(const b of[-40,0,40]){S.d.clearRect(a-4,b-4,8,8);for(const[x,z,w,d]of[[0,5,7,1.4],[0,-5,7,1.4],[5,0,1.4,7],[-5,0,1.4,7]])S.cruce(a+x,b+z,w,d)}
  for(let i=0;i<60;i++)S.mancha(r.r(-62,62),r.r(-62,62),r.r(3,8),'g',r.r(.5,1));
  if(zi===3)for(const a of[-20,20])for(const b of[-20,20]){S.losa(a,b,31,31)}
  const casa=(x,z,ry,o={})=>{const w=o.w||r.i(7,9),d=o.d||r.i(6,8),p=o.p||(r()<.35?2:1),c=r.p(CASA);const k=Math.abs(Math.sin(ry))>.5,W=k?d:w,D=k?w:d;S.losa(x,z,W+2.4,D+2.4);if(o.ab){const a={w,d,p,c,est:'caribe',sd:r.i(1,9999)};S.sombra(x,z,W,D,.8);T.casa(x,z,ry,a);for(const[X,Z,y]of ponCasa(E,x,z,ry,a))if(r()<.8)bot(da(),X,Z,1.2,y);return}
    S.sombra(x,z,W,D,.8);T.doble(x,z,ry,alza(Z.casa,1.25),{c,w,d,p,zinc:p===1&&r()<.55,let:o.let});caja(E,x,z,W+.2,D+.2)};
  const bot=(k,x,z,m=1,y=0)=>{const l=LO[k],n=k==='botiquin'?1:Math.round(r.r(l[2][0],l[2][1])*m*(1+Zo.dif*.14));const it={m:mallaLo(k),x,y,z,ry:r()*6};E.items.push(it);redondo(E,x,z,.5,y?{bajo:1,y0:y,y1:y+HC}:{bajo:1});E.loot.push({k,x,z,y,n,t:l[1],p:0,it})};
  const da=()=>r()<.72?r.p(Zo.da):r.p(['comida','agua','madera','metal']);
  const patio=(x,z)=>{const q=r();if(!T.libreDe(x,z,q<.4?1.7:q<.75?2:1.2))return;if(q<.4){const h=r.r(5,7);T.at(x,z,0,B=>B.rnd()<.45?V.platano(B,0,0,h*.72):V.palma(B,0,0,h));redondo(E,x,z,.3)}else if(q<.75){T.at(x,z,0,B=>V.frondoso(B,0,0,r.r(4,6.5)));redondo(E,x,z,.4)}else{T.at(x,z,0,B=>V.seco(B,0,0,r.r(5,7)));redondo(E,x,z,.3)}};
  let nc=0;let lets=zi===0?[0,5,6,7,0]:zi===2?[1,1,0]:[0,7],bloqH=zi===2?r.i(0,3):-1,bg=zi===1?r.i(0,3):-1,q=0;
  for(const a of[-20,20])for(const b of[-20,20]){const id=q++;
    if(id===bloqH){S.losa(a,b,30,26);S.sombra(a,b-3,24,10,.8);S.sombra(a-6,b-1,9,8,.8);T.at(a,b-3,0,Z.hospital);caja(E,a,b-3,24.2,10.2);caja(E,a-6,b-1,9.2,8.2);T.at(a+8,b+8,0,Z.puesto);redondo(E,a+8,b+8,1.4);T.at(a+2,b+9,0,Z.puesto);redondo(E,a+2,b+9,1.4);for(let i=0;i<5;i++)bot(i<3?'botiquin':da(),a+r.r(-12,13),b+r.r(5.5,12.5));chatarra(E,T,S,a+12,b+11,.4,VH.camion,8,2.5,'#d8d5cb');continue}
    if(id===bg){S.losa(a,b,26,24);S.sombra(a,b-5.4,9,3.6,.8);T.at(a,b,0,Z.bomba);caja(E,a,b-5.4,9.2,3.8);for(const x of[-3.6,3.6])for(const z of[-1,3])caja(E,a+x,b+z,.6,.6);for(const x of[-3.6,3.6])caja(E,a+x,b+1,.9,2.4,{alto:0});chatarra(E,T,S,a,b+1,.1,VH.carro,4.1,1.9,r.p(COCHES));for(let i=0;i<4;i++)bot(da(),a+r.r(-11,11),b+r.r(6,11));continue}
    for(const u of[-8,8])for(const v of[-8,8]){const x=a+u,z=b+v,sx=Math.sign(a)*u<0?-Math.sign(a):Math.sign(a),ry=sx>0?PI/2:-PI/2;
      if(zi===3){const k=r();if(k<.35){S.sombra(x,z,9,11,.8);T.at(x,z,ry,Z.nave,11,9);const o=T;caja(E,x,z,9.2,11.2)}else{for(let i=-1;i<=1;i++){if(r()<.25)continue;const n=r()<.5?2:1,X=x+i*3.6+r.r(-.2,.2);S.sombra(X,z,2.4,6.1,.8);T.at(X,z,0,Z.conten,r.p(CONT),n);caja(E,X,z,2.5,6.2)}}bot(da(),x+sx*7*(r()<.5?.9:0),z+r.r(-1,1)*7);bot(da(),x+r.r(-3,3),z+Math.sign(r()-.5)*7);continue}
      const k=r();if(k<.68||lets.length&&u<0){if(++nc%3===1)casa(x-sx*1.2,z,ry,nc%2?{ab:1,w:11,d:10.5,p:1}:{ab:1,w:12,d:12,p:2});else casa(x-sx*1,z,ry,{let:lets.length&&r()<.65?lets.shift():null})}else if(k<.82){S.losa(x,z,9,8);T.at(x,z,ry,Z.ruina,8,7);caja(E,x,z-3.9,8,.6);caja(E,x,z+3.9,8,.6);caja(E,x-sx*3.5,z,.6,8);bot(da(),x,z)}else{for(let i=0;i<4;i++)patio(x+r.r(-6,6),z+r.r(-6,6));bot('madera',x,z)}
      bot(da(),x+r.r(-2,2),z+Math.sign(v)*r.r(5.7,6.6));if(r()<.45)bot(da(),x-sx*6.6,z+r.r(-3,3));if(r()<.5)patio(x-sx*6.4,z-Math.sign(v)*5.8)}}
  // bordes
  for(let i=-1;i<=1;i++)for(const s of[1,-1])for(const ax of[0,1]){const a=i*20+(i?i*0:0),p=s*51;if(i===0)continue;const x=ax?p:a,z=ax?a:p,ry=ax?(s>0?-PI/2:PI/2):(s>0?PI:0);if(zi===3){S.sombra(x,z,9,9);T.at(x,z,ry,Z.nave,10,9,'');caja(E,x,z,ax?9.2:10.2,ax?10.2:9.2)}else casa(x,z,ry,{w:9,d:7})}
  // calles: carros, postes, escombros
  const cal=[-40,0,40];for(let i=0;i<(zi===1?30:15);i++){const c=r.p(cal)+r.r(-2.4,2.4),l=r.r(-56,56),h=r()<.5,x=h?l:c,z=h?c:l;if(hyp(x-0,z-50)<11||E.col.some(k=>hyp(k.x-x,k.z-z)<4.5))continue;const ry=(h?PI/2:0)+r.r(-.4,.4)+(r()<.5?PI:0),t=r();
    if(t<.12)chatarra(E,T,S,x,z,ry,VH.guagua,8.2,2.5,r.p(['#c9a03a','#4f86a0','#b5563c']));else if(t<.2)chatarra(E,T,S,x,z,ry,VH.camion,8,2.5,r.p(COCHES));else if(t<.34){T.at(x,z,ry,VH.moto,r.p([C.rojo,'#2f5579','#3a3a3a']));redondo(E,x,z,.5)}else chatarra(E,T,S,x,z,ry,VH.carro,4.1,1.9,r.p(COCHES));if(t>.34&&r()<(zi===1?.6:.35))bot(zi===1||r()<.6?'metal':'comida',x+Math.cos(ry)*2,z-Math.sin(ry)*2)}
  for(const c of cal)for(let l0=-50;l0<=50;l0+=20){let l=l0;if(cal.some(k=>Math.abs(k-l)<6))continue;const DE=[0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6],pl=DE.find(k=>T.paso(c+4.8,l0+k,6,.5)&&T.libreDe(c+4.8,l0+k,1.15)&&!cal.some(q=>Math.abs(q-l0-k)<5.4));if(pl!=null){T.at(c+4.8,l0+pl,0,Z.poste);redondo(E,c+4.8,l0+pl,.2)}l=DE.find(k=>T.paso(l0+k,c-4.8,6,.5)&&T.libreDe(l0+k,c-4.8,.45)&&!cal.some(q=>Math.abs(q-l0-k)<5.4));if(r()<.5&&l!=null){l+=l0;T.at(l,c-4.8,0,B=>K.lampara(B,0,0,0,5));E.lights.push({x:l,y:4.9,z:c-3.5,r:11,c:[1.5,1.1,.6],nh:r()<.4})}}
  for(let i=0;i<14;i++){const x=r.p(cal)+r.r(-3,3),z=r.r(-55,55);if(hyp(x,z-50)>9&&!E.col.some(k=>hyp(k.x-x,k.z-z)<(k.r||.3)+1.9))T.at(x,z,r()*3,r()<.4?(B=>K.erizo(B,0,0)):r()<.6?(B=>K.saco(B,0,0,2.6,3)):(B=>{for(let j=0;j<6;j++)B.box(B.rnd.r(-.8,.8),0,B.rnd.r(-.8,.8),B.rnd.r(.2,.6),.2,B.rnd.r(.2,.5),C.hor,L.hormigon,{ry:j})})),redondo(E,x,z,.8)}
  for(let i=0;i<150;i++){const x=r.r(-72,72),z=r.r(-72,72);if(enVia(S,x,z,.3)||enBlq(S,x,z,.7)||!T.paso(x,z,2.6,.9))continue;if(Math.max(Math.abs(x),Math.abs(z))>58&&r()<.5){const h=r.r(5,8);if(T.libreDe(x,z,h*.40))T.at(x,z,0,B=>V.frondoso(B,0,0,h));continue}if(T.libreDe(x,z,.8))T.at(x,z,0,B=>V.mata(B,0,0,r.r(.4,1)))}
  hierbas(T,S,zi===3?500:1900,64,(x,z)=>!enVia(S,x,z,-.25)&&!enBlq(S,x,z,.1),r);
  bordillos(T,S);calleVieja(T,S,r,60);
  // vehículo de salida
  E.salida={x:1.8,z:52};E.lights.push({x:1.8,y:1.3,z:48,r:12,c:[2.2,1.8,1.2],nh:1});
  E.loot=E.loot.filter(l=>{const mal=Math.abs(l.x)>58||Math.abs(l.z)>58||E.col.some(c=>!(Math.abs(c.x-l.x)<.01&&Math.abs(c.z-l.z)<.01)&&!c.casa&&(c.r?hyp(c.x-l.x,c.z-l.z)<c.r+.7:Math.abs(c.x-l.x)<c.hx+.5&&Math.abs(c.z-l.z)<c.hz+.5));if(mal){l.it.hide=1;E.col=E.col.filter(c=>!(c.x===l.x&&c.z===l.z&&c.r===.5))}return!mal});
  E.alt=T.altura(E.lim);limpiaS(E);E.items=E.items.concat(T.fin());Object.assign(E,S.fin());E.ground=groundM;mapaChoque(E);flujo(-1.6,50);
  // quita el botín al que no se puede llegar; si quedó muy poco, arma otra zona
  E.loot=E.loot.filter(l=>{let ok=false;for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)if(alcanza(l.x+a,l.z+b))ok=true;if(!ok){l.it.hide=1;E.col=E.col.filter(c=>!(c.x===l.x&&c.z===l.z&&c.r===.5))}return ok});
  if(E.loot.length<12&&(int||0)<5){borrarZona();return hacerZona1(zi,(int||0)+1)}return E}
const alcanza=(x,z)=>{const i=Math.floor(x-F0),j=Math.floor(z-F0);return i>=0&&j>=0&&i<FN&&j<FN&&flow.d[j*FN+i]<65535};
function borrarZona(){if(!zona)return;for(const i of zona.items)if(i.fijo)freeMesh(i.m);sueltaAlm(zona.alm);gl.deleteTexture(zona.mk);gl.deleteTexture(zona.dc);if(zona.mundo)borraMundo(zona.mundo);zona=null}
