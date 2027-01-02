/* ===== 3h. LAS AFUERAS: Santo Domingo entero alrededor de cada lugar =====
   Todo el mapa es UN solo terreno: lomas, costa, río, puentes, carreteras, ruinas y monte salen siempre iguales por su posición en el mapa (X este, Z sur, en metros).
   Cada lugar carga su pedazo; al pasar a la mitad del camino se carga el del lugar vecino y todo sigue en su sitio. Aquí x,z son del lugar y X,Z del mapa.
   E.mundo.piso(x,z) dice la altura. Dentro del cuadro del lugar (±pl) el piso es plano y manda lo de siempre. */
/* dónde queda cada lugar. Siempre múltiplos de 5: el terreno se arma en cuadros de 5 m */
const SITIO={barrio:[320,770],autopista:[760,800],hospital:[1180,790],puerto:[800,1305],bosque:[690,480],universidad:[1590,740],base:[1990,700],aeropuerto:[2010,1050],bunker:[2390,640],fortaleza:[1270,440],colonial:[1160,1105],puerto2:[2380,1355],faro:[1640,1080],ambar:[400,1130],chatarra:[330,190],cuervo:[960,165],trono:[1640,175],oxido:[2280,200]};
const SDW=2604,SDH=1674,M2=M,VIEJOS=['barrio','autopista','hospital','puerto'];
/* mitad del cuadro plano de cada lugar */
const plano=id=>VIEJOS.includes(id)?75:Math.ceil((ZONAS[iZ(id)].lim+6)/5)*5;
/* por qué lados le entra carretera a cada lugar, y hasta dónde se mete adentro cuando no hay calle que la reciba */
const ACCESO={};for(const[a,p,b,q]of SDR){(ACCESO[a]=ACCESO[a]||{})[p]=1;(ACCESO[b]=ACCESO[b]||{})[q]=1}ACCESO.barrio.O=1;
const ADENTRO={bosque:12,bunker:46,aeropuerto:70,base:68};
const LADO={N:[0,-1],S:[0,1],E:[1,0],O:[-1,0]};
/* ruido suave con semilla: siempre da el mismo terreno */
const RUG=(()=>{const n=128,q=RNG(913),T=Float32Array.from({length:n*n},()=>q());return(x,z)=>{const i=Math.floor(x),j=Math.floor(z),u=x-i,v=z-j,a=u*u*(3-2*u),b=v*v*(3-2*v),g=(p,q)=>T[((q%n+n)%n)*n+(p%n+n)%n];return lerp(lerp(g(i,j),g(i+1,j),a),lerp(g(i,j+1),g(i+1,j+1),a),b)}})();
/* curva suave por los puntos, muestreada cada 2.5 m */
const curvaVia=P=>{const o=[],Q=[P[0].map((v,i)=>2*v-P[1][i]),...P,P[P.length-1].map((v,i)=>2*v-P[P.length-2][i])];for(let k=1;k<Q.length-2;k++){const[a,b,d,e]=[Q[k-1],Q[k],Q[k+1],Q[k+2]],n=Math.ceil(hyp(d[0]-b[0],d[1]-b[1])/2.5);for(let i=0;i<n;i++){const t=i/n,f=j=>.5*(2*b[j]+(d[j]-a[j])*t+(2*a[j]-5*b[j]+4*d[j]-e[j])*t*t+(3*b[j]-a[j]-3*d[j]+e[j])*t*t*t);o.push([f(0),f(1)])}}o.push(P[P.length-1]);return o};
const AN=4;/* media calzada */
/* --- el mundo entero, una sola vez --- */
let SDm=null;function mundoSD(){if(SDm)return SDm;const W=SDm={};
  const ids=Object.keys(SITIO),PL=Object.fromEntries(ids.map(i=>[i,plano(i)]));W.PL=PL;
  W.cel=(X,Z)=>{let b='',m=1e9;for(const i of ids){const s=SITIO[i],d=hyp(X-s[0],Z-s[1]);if(d<m){m=d;b=i}}return[b,m]};
  W.fu=(X,Z)=>{let m=1e9;for(const i of ids){const s=SITIO[i],d=Math.max(Math.abs(X-s[0]),Math.abs(Z-s[1]))-PL[i];if(d<m)m=d}return m};
  const puerta=(i,l,d)=>{const s=SITIO[i],[a,b]=LADO[l],q=d??(VIEJOS.includes(i)?72:ADENTRO[i]||ZONAS[iZ(i)].lim-3);return[s[0]+a*q,s[1]+b*q]};
  /* carreteras: la primera es la que viene del campamento */
  const loc=(P,s=SITIO.barrio)=>P.map(p=>[p[0]+s[0],p[1]+s[1]]);const VI=W.vias=[curvaVia(loc([[-72,0],[-112,-3],[-150,-20],[-195,-24],[-238,-6],[-280,12],[-322,8],[-380,-2],[-440,6],[-505,4]]))];
  for(const[a,p,b,q,L]of SDR){const T=[];for(let i=0;i<L.length;i+=2)T.push([L[i],L[i+1]]);const s=SITIO[a],e=SITIO[b],ini=a==='barrio'?(p==='E'?loc([[72,0],[108,5]]):loc([[0,72],[5,112]])):[puerta(a,p),puerta(a,p,PL[a]+14)],fin=[puerta(b,q,PL[b]+14),puerta(b,q)];
    const le=(P,i,l)=>{const[u,v]=LADO[l],c=SITIO[i];return(P[0]-c[0])*u+(P[1]-c[1])*v>PL[i]+30||Math.max(Math.abs(P[0]-c[0]),Math.abs(P[1]-c[1]))>PL[i]+30};VI.push(curvaVia([...ini,...T.filter(P=>le(P,a,p)&&le(P,b,q)),...fin]))}
  /* buscador rápido: cerca con todos los tramos; lejos con uno de cada cuatro */
  const hace=(paso,al,c)=>{const g=new Map();VI.forEach((v,k)=>{for(let i=paso;i<v.length+paso-1;i+=paso){const a=v[i-paso],b=v[Math.min(i,v.length-1)],s=[a[0],a[1],b[0]-a[0],b[1]-a[1],k];if(!s[2]&&!s[3])continue;for(let p=Math.floor((Math.min(a[0],b[0])-al)/c);p<=Math.floor((Math.max(a[0],b[0])+al)/c);p++)for(let q=Math.floor((Math.min(a[1],b[1])-al)/c);q<=Math.floor((Math.max(a[1],b[1])+al)/c);q++){const k=p*1000+q;let L=g.get(k);if(!L)g.set(k,L=[]);L.push(s)}}});return(X,Z)=>{const L=g.get(Math.floor(X/c)*1000+Math.floor(Z/c));if(!L)return null;let m=1e9,px=0,pz=0,vk=-1;for(const s of L){const ax=X-s[0],az=Z-s[1],t=clamp((ax*s[2]+az*s[3])/(s[2]*s[2]+s[3]*s[3]),0,1),dx=ax-s[2]*t,dz=az-s[3]*t,d=dx*dx+dz*dz;if(d<m){m=d;px=s[0]+s[2]*t;pz=s[1]+s[3]*t;vk=s[4]}}return[Math.sqrt(m),px,pz,vk]}};
  const v1=hace(1,32,20),v2=hace(4,130,50);W.via=(X,Z)=>{const a=v1(X,Z);if(a&&a[0]<30)return a;const b=v2(X,Z);return b&&b[0]<130?b:[130,X,Z]};
  /* distancia a la orilla: positiva en tierra, negativa en el mar o el río */
  const C=(i,j)=>(SDC.charCodeAt(clamp(j,0,SDC.length/SDW1-1)*SDW1+clamp(i,0,SDW1-1))-60)*2;
  /* la costa de los datos va por cuadros de 20 m: aquí se le hacen entradas y puntas. ag0 es la original, para que las carreteras no cambien */
  W.ag=(X,Z)=>{const m=W.ag0(X,Z);if(m>52||m<-52)return m;const f=W.fu(X,Z);if(f<4)return m;const k=sst(52,24,Math.abs(m))*sst(4,38,f)*sst(12,34,W.via(X,Z)[0]);if(k<=0)return m;return m+k*((RUG(X/41+17,Z/41+5)-.5)*17+(RUG(X/15+3,Z/15+27)-.5)*8+(RUG(X/6.5+31,Z/6.5+2)-.5)*2.6)};
  W.ag0=(X,Z)=>{const a=clamp(X/20,0,SDW1-1),b=clamp(Z/20,0,SDC.length/SDW1-1),i=Math.floor(a),j=Math.floor(b),u=a-i,v=b-j;let m=lerp(lerp(C(i,j),C(i+1,j),u),lerp(C(i,j+1),C(i+1,j+1),u),v);if(X>1290&&X<1580&&Z<1320)for(let k=1;k<SDRIO.length;k++){const p=SDRIO[k-1],q=SDRIO[k],dx=q[0]-p[0],dz=q[1]-p[1],l=dx*dx+dz*dz;if(!l)continue;const t=clamp(((X-p[0])*dx+(Z-p[1])*dz)/l,0,1);m=Math.min(m,hyp(X-p[0]-dx*t,Z-p[1]-dz*t)-15)}return m};
  /* alturas: ondas largas que también siente la carretera + lomas que crecen al alejarse de ella + laderas en los bordes del mapa */
  const S0=SITIO.barrio,onda=W.onda=(X,Z,f=W.fu(X,Z),g=W.ag(X,Z))=>{const x=X-S0[0],z=Z-S0[1];return(RUG(x/74+9,z/74+3)*7.5+RUG(x/33,z/33+20)*1.5)*sst(0,60,f)*sst(4,60,g)+.4*sst(0,12,f)*sst(0,14,g)},
    loma=(X,Z,f)=>{const x=X-S0[0],z=Z-S0[1],a=RUG(x/88+40,z/88+11),b=RUG(x/37+5,z/37+60);return(sst(.30,.95,a)*30+b*5)*sst(6,75,f)},
    borde=(X,Z)=>{const o=Math.max(-25-X,X-SDW,-Z,Z-SDH);if(o<-28)return 0;return 34*sst(-28,85,o)+RUG(X/50,Z/50+7)*22*sst(0,90,o)};
  W.puente=(X,Z)=>1.25*sst(24,3,W.ag0(X,Z));/* la vía sube un poco para pasar sobre el agua */
  W.viaY=(X,Z)=>Math.max(0,onda(X,Z,W.fu(X,Z),W.ag0(X,Z)))+W.puente(X,Z)*sst(0,20,W.fu(X,Z))+.045;
  const crudo=(X,Z,v=W.via(X,Z))=>{const[d,a,b]=v,f=W.fu(X,Z),g=W.ag(X,Z);let h=onda(X,Z,f,g);if(d<30)h=lerp(W.viaY(a,b)-.045,h,sst(5,30,d));h+=(loma(X,Z,f)*sst(8,90,g)+borde(X,Z)*sst(0,60,g))*sst(9,85,d);return g<7?lerp(h,-2.6,sst(6,-12,g)):h};
  /* ruinas: las de El Barrio van a mano; las demás salen del mapa y se corren si les queda encima una carretera */
  W.ruinas=[[-124,27,17],[-176,-60,16],[-214,17,16],[-262,-32,16],[-300,48,14],[-108,-64,15],[-238,66,15],[112,-36,15],[120,52,14],[42,116,14],[-22,-112,15]].map(([x,z,q])=>[x+S0[0],z+S0[1],q]);
  for(const[a,b,t]of SDRU){let X=a,Z=b;const q=clamp(t*.28,14,17);for(let k=0;k<6;k++){const v=W.via(X,Z);if(v[0]>=q+9)break;const l=v[0]||1;X+=(X-v[1])/l*8;Z+=(Z-v[2])/l*8}if(W.via(X,Z)[0]<q+8||W.fu(X,Z)<q+4||W.ag(X,Z)<q+22||W.ruinas.some(r=>hyp(r[0]-X,r[1]-Z)<r[2]+q+12))continue;W.ruinas.push([X,Z,q])}
  for(const r of W.ruinas)r.push(Math.max(0,crudo(r[0],r[1])));
  W.alto=(X,Z,v,RU=W.ruinas)=>{let h=crudo(X,Z,v);for(const[a,b,q,y]of RU){const d=hyp(X-a,Z-b);if(d<q+16)h=lerp(y,h,sst(q-2,q+16,d))}return h};
  /* pedazo que le toca a cada lugar: donde es el más cercano, con 45 m de sobra */
  W.caja={};for(const i of ids)W.caja[i]=[1e9,-1e9,1e9,-1e9];for(let X=0;X<=SDW;X+=18)for(let Z=0;Z<=SDH;Z+=18){const b=W.caja[W.cel(X,Z)[0]];b[0]=Math.min(b[0],X);b[1]=Math.max(b[1],X);b[2]=Math.min(b[2],Z);b[3]=Math.max(b[3],Z)}
  for(const i of ids){const b=W.caja[i],r5=(v,f)=>Math[f](v/5)*5;b[0]=Math.max(-25,r5(b[0]-45,'floor'));b[1]=Math.min(SDW-4,r5(b[1]+45,'ceil'));b[2]=Math.max(5,r5(b[2]-45,'floor'));b[3]=Math.min(SDH-4,r5(b[3]+45,'ceil'))}
  return W}

/* saca del paso lo que estorba detrás de las entradas por donde llega una carretera. El sorteo sigue igual para que lo demás no cambie de sitio */
function despejaEntradas(U,id){const A=ACCESO[id];if(!A||VIEJOS.includes(id))return()=>{};const L=ZONAS[iZ(id)].lim,la=ADENTRO[id]?L-ADENTRO[id]+4:id==='ambar'?38:28,an=id==='bosque'?5.4:4.2,en=(x,z)=>{for(const l in A){const[a,b]=LADO[l],u=x*a+z*b,w=Math.abs(x*b+z*a);if(u>L-la&&u<L-1.2&&w<an)return true}return false};
  const at=U.T.at,nada=new MB(),mudo=(q,fn,a,b)=>{nada.rnd=q;nada.push(0,-500,0,0);fn(nada,a,b);nada.pop();if(nada.v.length>4e5)nada.v.length=0};
  /* casas de relleno que pisan la entrada: no se ponen, ni a la vista ni en el choque (antes quedaba la pared invisible) */
  const pisa=(x,z,W,D)=>{for(const l in A){const[a,b]=LADO[l],u=x*a+z*b,w=Math.abs(x*b+z*a),hu=a?W/2:D/2,hw=a?D/2:W/2;if(u+hu>L-la&&u-hu<L&&w-hw<an)return true}return false};
  const ed=U.ed;U.ed=(x,z,ry,w,d,fn,a,q={})=>{const g=Math.abs(Math.sin(ry))>.5,W=g?d:w,D=g?w:d;if(!q.si||!pisa(x,z,W,D))return ed(x,z,ry,w,d,fn,a,q);if(U.ocup(x,z,W,D,q.m))return false;U.res.push([x,z,W,D]);mudo(U.T.rnd,fn,a);return true};U.T.at=function(x,z,ry,fn,a,b){if(en(x,z)){mudo(this.rnd,fn,a,b);return this}return at.call(this,x,z,ry,fn,a,b)};
  return()=>{delete U.T.at;U.ed=ed;
    /* piso firme desde la puerta hasta la primera calle */if(ZONAS[iZ(id)].ciu&&!U.sucio)for(const l in A){const[a,b]=LADO[l];for(let u=L+3;u>L-la;u-=2){const x=a*u,z=b*u;if(U.S.roads.some(r=>Math.abs(x-r[0])<r[2]/2&&Math.abs(z-r[1])<r[3]/2))continue;U.S.losa(x,z,a?2.1:8.6,a?8.6:2.1)}}
    U.E.col=U.E.col.filter(c=>c.jeep||!en(c.x,c.z)||!c.r&&Math.max(c.hx,c.hz)>4.6)}}

function afueras(E,id){const W=mundoSD(),[sx,sz]=SITIO[id],pl=W.PL[id],cj=W.caja[id],[X0,X1,Z0,Z1]=[cj[0]-sx,cj[1]-sx,cj[2]-sz,cj[3]-sz],c=5,T10=20,L0=T10*c;
  /* ventana de terreno fino: la caja y un poco más, en cuadros de 100 m */
  const gx=-Math.ceil((-X0+55-pl)/L0)*L0-pl,gz=-Math.ceil((-Z0+55-pl)/L0)*L0-pl,gx1=gx+Math.ceil((X1+55-gx)/L0)*L0,gz1=gz+Math.ceil((Z1+55-gz)/L0)*L0,nx=(gx1-gx)/c+1,nz=(gz1-gz)/c+1;
  const fu=(x,z)=>Math.max(Math.abs(x),Math.abs(z))-pl,via=(x,z)=>{const v=W.via(x+sx,z+sz);v[1]-=sx;v[2]-=sz;return v},viaY=(x,z)=>W.viaY(x+sx,z+sz),ag=(x,z)=>W.ag(x+sx,z+sz);
  const RV=W.ruinas.filter(r=>r[0]>gx+sx-40&&r[0]<gx1+sx+40&&r[1]>gz+sz-40&&r[1]<gz1+sz+40),dentro=(x,z,m=0)=>x>gx-m&&x<gx1+m&&z>gz-m&&z<gz1+m;
  const H=new Float32Array(nx*nz);for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const x=gx+i*c,z=gz+j*c;if(fu(x,z)<=0)continue;const v=W.via(x+sx,z+sz),h=W.alto(x+sx,z+sz,v,RV);H[j*nx+i]=(h<0&&ag(x,z)>7?0:h)-(v[0]<7&&fu(x,z)>1?.34:0)}
  const mallaH2=(x,z)=>{const a=clamp((x-gx)/c,0,nx-1.001),b=clamp((z-gz)/c,0,nz-1.001),i=a|0,j=b|0,u=a-i,v=b-j,q=j*nx+i,h0=H[q],h1=H[q+1],h2=H[q+nx],h3=H[q+nx+1];return u+v<=1?h0+(h1-h0)*u+(h2-h0)*v:h3+(h2-h3)*(1-u)+(h1-h3)*(1-v)};
  const piso=(x,z)=>{const m=mallaH2(x,z),v=via(x,z);if(v[0]>AN+2.2)return m;const y=viaY(v[1],v[2])+.05*Math.max(0,1-v[0]/AN);/* la calle es más alta en el medio */return v[0]<AN+.3?y:Math.max(m,lerp(y,y-.36,(v[0]-AN-.3)/1.9))};
  /* cuadros del terreno: finos de 5 m donde se anda, gruesos de 20 m hasta el horizonte */
  const SU=[],subeM=(P,I,cx,cy,cz,r)=>{const va=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,P,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);const X=new Uint16Array(I);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,X,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,16,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.BYTE,true,16,12);gl.bindVertexArray(null);SU.push({va,vb,ib,X,nv:P.byteLength/16,o:0,n:I.length,nf:0,ns:0,na:0,it:gl.UNSIGNED_SHORT,ib2:2,c:[cx,cy,cz],r})};
  const cuadro1=(HH,NX,NZ,ox,oz,s,i0,j0,n,salta)=>{const P=new ArrayBuffer((n+1)*(n+1)*16),F=new Float32Array(P),B=new Int8Array(P),I=[];let y1=0,k=0;for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const a=i0+i,b=j0+j,y=HH[b*NX+a],g=(o,p)=>HH[clamp(b+p,0,NZ-1)*NX+clamp(a+o,0,NX-1)];F[k*4]=ox+a*s;F[k*4+1]=y;F[k*4+2]=oz+b*s;const q=[g(-1,0)-g(1,0),2*s,g(0,-1)-g(0,1)],l=hyp(...q);for(let e=0;e<3;e++)B[k*16+12+e]=Math.round(q[e]/l*127);y1=Math.max(y1,y);k++}
      const w=n+1;for(let j=0;j<n;j++)for(let i=0;i<n;i++){if(salta(ox+(i0+i)*s,oz+(j0+j)*s))continue;const q=j*w+i;I.push(q,q+w,q+1,q+1,q+w,q+w+1)}if(I.length){const L=n*s;subeM(P,I,ox+i0*s+L/2,y1/2,oz+j0*s+L/2,hyp(L,y1,L)/2)}};
  for(let j=0;j+T10<nz;j+=T10)for(let i=0;i+T10<nx;i+=T10)cuadro1(H,nx,nz,gx,gz,c,i,j,T10,(x,z)=>x>=-pl&&x+c<=pl&&z>=-pl&&z+c<=pl);
  {const s=20,m=240,ox=gx-m,oz=gz-m,NX=(gx1-gx+2*m)/s+1,NZ=(gz1-gz+2*m)/s+1,HH=new Float32Array(NX*NZ);for(let j=0;j<NZ;j++)for(let i=0;i<NX;i++){const x=ox+i*s,z=oz+j*s;HH[j*NX+i]=x>gx+s&&x<gx1-s&&z>gz+s&&z<gz1-s?-6:W.alto(x+sx,z+sz,undefined,[])-1.1}const n=12;for(let j=0;j<NZ-1;j+=n)for(let i=0;i<NX-1;i+=n){const i0=Math.min(i,NX-1-n),j0=Math.min(j,NZ-1-n);cuadro1(HH,NX,NZ,ox,oz,s,i0,j0,n,(x,z)=>x<ox+i*s||z<oz+j*s||x>=gx+s&&x+s<=gx1-s&&z>=gz+s&&z+s<=gz1-s)}}
  const IN=new MB(),nI=Math.round(pl/12.5),q5=2*pl/nI;for(let i=0;i<nI;i++)for(let j=0;j<nI;j++){const x=-pl+i*q5,z=-pl+j*q5;IN.quad([[x,0,z+q5],[x+q5,0,z+q5],[x+q5,0,z],[x,0,z]],'#ffffff',0,[[0,0],[0,0],[0,0],[0,0]])}
  const S2=new Suelo(Math.max(gx1-gx,gz1-gz),2),VI=[];
  /* tramos de carretera que caen en esta ventana, en medidas del lugar */
  W.vias.forEach((v,k)=>{let t=null;v.forEach((p,i)=>{const x=p[0]-sx,z=p[1]-sz;if(dentro(x,z,20)){if(!t){t=[];t.k=k;t.i0=i;VI.push(t)}t.push([x,z])}else t=null})});
  const mio=(x,z)=>W.cel(x+sx,z+sz)[0]===id;
  const mo=(x,z)=>ag(x,z)<1.5&&via(x,z)[0]>AN+2;
  /* la carretera que entra al lugar también se pisa a su altura */if(E.alt){const H=E.alt;for(let j=0;j<H.n;j++)for(let i=0;i<H.n;i++){const x=H.o+(i+.5)/4,z=H.o+(j+.5)/4;if(Math.abs(x)>pl||Math.abs(z)>pl)continue;const v=via(x,z);if(v[0]>AN+.1)continue;const y=viaY(v[1],v[2])+.05*Math.max(0,1-v[0]/AN),q=j*H.n+i;if(y>H.A[q]&&y<.4)H.A[q]=y}}
  const MU=E.mundo={id,x0:X0,x1:X1,z0:Z0,z1:Z1,sx,sz,pl,piso,via,viaY,AN,vias:VI,mojado:mo,letreros:[],su:SU,inter:mesh(IN),ox:(gx+gx1)/2,oz:(gz+gz1)/2,nada:0};E.ex=[X0,X1,Z0,Z1];
  for(const i in SITIO){const[a,b]=SITIO[i];if(hyp(a-sx,b-sz)<760)MU.letreros.push([ZONAS[iZ(i)].n,a-sx,b-sz,W.PL[i]-5])}if(id==='barrio')MU.letreros.push(['Al campamento',-342,6,14]);
  const ox=MU.ox,oz=MU.oz,man=(x,z,q,ch,a)=>S2.mancha(x-ox,z-oz,q,ch,a);
  const TR=new Trozos(80),HI=new Trozos(40),CA=new Trozos(80),CL=new Trozos(80),AR=new Trozos(90),AL=new Trozos(90);CL.leve=AL.leve=1;for(const t of[TR,CA,CL,AR,AL])t.lejano=1;AR.piso=AL.piso=piso;CA.piso=CL.piso=piso;TR.piso=HI.piso=piso;
  /* agua: mar y río, un poco más abajo que la tierra */
  {const B=new MB(),v0=VEJ;VEJ=0;const ho=(x,z)=>clamp((5.5-ag(x,z))/42,0,1),ola=(x,z,s)=>{const p=[[x,z+s],[x+s,z+s],[x+s,z],[x,z]],h=p.map(q=>ho(q[0],q[1]));for(const i of[0,1,2,0,2,3])B.vt(p[i][0],.05,p[i][1],0,1,0,[h[i],1,1],0,0,L.liso,5)};let n=0;const a0=gx-560,b0=gz-560;for(let x=a0;x<gx1+560;x+=40)for(let z=b0;z<gz1+560;z+=40){if(x>=-pl&&x+40<=pl&&z>=-pl&&z+40<=pl)continue;const g=[ag(x,z),ag(x+40,z),ag(x,z+40),ag(x+40,z+40),ag(x+20,z+20)],a=Math.min(...g),b=Math.max(...g);if(a>18)continue;const pu=fu(x+20,z+20)<20&&id==='puerto2'&&z>38,ce=dentro(x+20,z+20,60);
      if(pu||ce&&b>-50){const s=pu?10:8,N=40/s;for(let u=0;u<N;u++)for(let w=0;w<N;w++){const p=x+u*s,q=z+w*s;if(pu&&Math.abs(p+5)<pl-5&&q+5<100)continue;if(!pu&&Math.min(ag(p,q),ag(p+s,q),ag(p,q+s),ag(p+s,q+s))>9.5)continue;ola(p,q,s);n++}continue}ola(x,z,40);n++}if(n){E.items.push({m:mesh(B),x:0,z:0,fijo:1,afu:1});MU.mar=1}VEJ=v0}
  /* arena a lo largo de la orilla */
  for(let x=gx-20;x<gx1+20;x+=4.5)for(let z=gz-20;z<gz1+20;z+=4.5){if(fu(x,z)<5)continue;const g=ag(x,z);if(g>-6&&g<15&&via(x,z)[0]>8)man(x,z,5.2,'g',g<9?.62:.30)}
  /* los lugares vecinos se ven de lejos: sus edificios en sencillo. Aparecen de verdad al cargar */
  {const B=new MB();B.rnd=RNG(5);let n=0;for(const i in SITIO){if(i===id)continue;const a=SITIO[i][0]-sx,b=SITIO[i][1]-sz,q=SDCIU[i]||[];if(a<gx-330||a>gx1+330||b<gz-330||b>gz1+330)continue;const r=RNG(i.length*77+a|0);for(let k=0;k<q.length;k+=6){const c=q[k+5],t='#'+[c>>8,c>>4&15,c&15].map(v=>(v*17).toString(16).padStart(2,'0')).join(''),mu=Math.max(q[k+2],q[k+3])>60;B.box(a+q[k],-.4,b+q[k+1],q[k+2],q[k+4]/2+.4,q[k+3],mu?t:mezC(r.p(['#d8cbb0','#c9a88f','#a9b8a8','#b9b2a4','#c7bfae']),.62),0,{top:mezC(t,.8),tl:0});n++}}if(n){B.sep=1;separa([B],.12);E.items.push({m:mesh(B),x:0,z:0,fijo:1,lejos2:1})}}
  /* manchas de tierra, yerba y monte: por cuadros del mapa de 50 m, con su propio sorteo */
  const cel50=f=>{for(let a=Math.floor((gx+sx)/50);a<(gx1+sx)/50;a++)for(let b=Math.floor((gz+sz)/50);b<(gz1+sz)/50;b++)f(RNG(((a+40)*977+(b+40)*7919)|0),a*50-sx,b*50-sz)};
  const libre=(x,z,g)=>W.fu(x+sx,z+sz)>3&&!RV.some(p=>hyp(x+sx-p[0],z+sz-p[1])<p[2]+g);
  cel50((r,a,b)=>{for(let i=0;i<2;i++)if(r()<.62)man(a+r()*50,b+r()*50,r.r(6,20),'g',r.r(.3,.85));
    TR.rnd=HI.rnd=r;for(let i=0;i<14;i++){const x=a+r()*50,z=b+r()*50,g=r(),q=r(),t=r(),s1=r.i(1,1e6);if(!dentro(x,z,-6))continue;const o=Math.max(-25-x-sx,x+sx-SDW,-z-sz,z+sz-SDH);if(o>70||g>sst(.34,.62,RUG((x+sx-320)/42+3,(z+sz-770)/42+31))+.10)continue;const d=via(x,z)[0],w=ag(x,z);if(d<8.5||w<9||!libre(x,z,1))continue;TR.rnd=RNG(s1);const y=piso(x,z),ar=fn=>{for(const T of[AR,AL]){const q=RNG(s1);T.at(x,z,0,B=>{const w=B.rnd;B.rnd=q;fn(B);B.rnd=w})}};let ra=.4;const h=(u,v)=>u+t*(v-u);
      if(y>11&&q<.72)ar(B=>V.pino(B,0,0,h(8,13)));else if(q<(w<45?.10:.46))ar(B=>V.frondoso(B,0,0,h(5.5,9)));else if(q<(w<45?.70:.62)&&y<9)ar(B=>V.palma(B,0,0,h(6,9)));else if(q<.70)TR.at(x,z,0,B=>V.seco(B,0,0,h(5,8)));else if(q<.92){TR.at(x,z,0,B=>V.mata(B,0,0,h(.9,2)));ra=0}else{const s=h(.8,2.2);TR.at(x,z,0,B=>V.roca(B,0,0,s));ra=s*.6}if(ra&&o<4)redondo(E,x,z,ra)}
    const yer=(x,z,s1)=>{if(x<X0-20||x>X1+20||z<Z0-20||z>Z1+20||W.fu(x+sx,z+sz)<1||ag(x,z)<8||via(x,z)[0]<5.6)return;const q=HI.rnd=RNG(s1);HI.at(x,z,0,B=>{V.hierba(B,0,0,q.r(.7,1.4));if(q()<.6)V.hierba(B,q.r(-.7,.7),q.r(-.7,.7),q.r(.5,1.1))})};for(let i=0;i<14;i++)yer(a+r()*50,b+r()*50,r.i(1,1e6))});
  const carroV=(x,z,ry,t,r)=>{const fn=t||VH.carro,sd=r.i(1,9999),col=r.p(COCHES);for(const[T,o]of[[CA,{}],[CL,{leve:1}]])T.at(x,z,ry,B=>{const q=B.rnd;B.rnd=RNG(sd);fn(B,col,o);B.rnd=q});const l=t?8:4.1,w=t?2.5:1.9,n=t?4:3;for(let i=0;i<n;i++){const k=(i/(n-1)-.5)*(l-w);redondo(E,x+Math.sin(ry)*k,z+Math.cos(ry)*k,w/2+.05)}};
  /* carreteras: asfalto, berma, rayas, postes, yerba a los lados, puentes y algún carro botado */
  VI.forEach(v=>{const k=v.k,i0=v.i0,todo=W.vias[k],L2=todo.length,rk=i=>RNG(k*7001+i*13+5);
    const N=i=>{const a=todo[Math.max(0,i-1)],b=todo[Math.min(L2-1,i+1)],l=hyp(b[0]-a[0],b[1]-a[1])||1;return[(b[1]-a[1])/l,-(b[0]-a[0])/l]},pt=(i,o,dy=0)=>{const n=N(i),p=todo[i];return[p[0]-sx+n[0]*o,W.viaY(p[0],p[1])+dy,p[1]-sz+n[1]*o]},asf=hex('#ffffff').map(q=>q*.93),rom=k*7;
    for(let e=0;e<v.length;e++){const i=i0+e,m=v[e],r=rk(i),w=W.ag(todo[i][0],todo[i][1]),sob=w<4&&fu(m[0],m[1])>2;TR.rnd=r;
      if(!sob&&r()<.5)man(m[0]+r.r(-6,6),m[1]+r.r(-6,6),r.r(4,8),'g',r.r(.5,.9));
      if(!sob)for(let q=0;q<2;q++){const a=r()*TAU,l=r.r(5,28),x=m[0]+Math.sin(a)*l,z=m[1]+Math.cos(a)*l,s1=r.i(1,1e6);if(x<X0-20||x>X1+20||z<Z0-20||z>Z1+20||W.fu(x+sx,z+sz)<1||ag(x,z)<8||via(x,z)[0]<5.6)continue;const g=HI.rnd=RNG(s1);HI.at(x,z,0,B=>{V.hierba(B,0,0,g.r(.7,1.4));if(g()<.6)V.hierba(B,g.r(-.7,.7),g.r(-.7,.7),g.r(.5,1.1))})}
      if(e)TR.crudo(m[0],m[1],B=>{const cinta=(o0,o1,d0,d1,col,l,uv,ex=0)=>{const A=pt(i-1,o0,d0),C=pt(i,o0,d0),D2=pt(i,o1,d1),E2=pt(i-1,o1,d1);const u=[D2[0]-A[0],D2[1]-A[1],D2[2]-A[2]],w=[C[0]-E2[0],C[1]-E2[1],C[2]-E2[2]];let n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],q=hyp(...n);const s=n[1]<0?-1:1;n=n.map(e=>e*s/q);const O=s>0?[A,E2,D2,A,D2,C]:[A,D2,E2,A,C,D2];const area=(O[1][2]-O[0][2])*(O[2][0]-O[0][0])-(O[1][0]-O[0][0])*(O[2][2]-O[0][2]);if(area<0){const t=O.slice();O[1]=t[2];O[2]=t[1];O[4]=t[5];O[5]=t[4]}for(const p of O)B.vt(p[0],p[1],p[2],n[0],n[1],n[2],col,p[0]*uv,p[2]*uv,l,ex)};
        cinta(-AN,0,0,.05,asf,10,.12);cinta(0,AN,.05,0,asf,10,.12);if(!sob){cinta(-AN-2.1,-AN,-.40,0,[.46,.33,.22],0,.16);cinta(AN,AN+2.1,0,-.40,[.46,.33,.22],0,.16)}
        const bl=[.80,.76,.64];for(const s of[-1,1])if((i*7+rom)%23)cinta(s*(AN-.42)-.065,s*(AN-.42)+.065,.030,.030,bl,0,.2);if((i+rom)%4<2)cinta(-.07,.07,.072,.072,bl,0,.2)});
      const ry=Math.atan2(N(i)[1],-N(i)[0])+PI/2;const dir=(()=>{const a=todo[Math.max(0,i-1)],b=todo[Math.min(L2-1,i+1)];return Math.atan2(b[0]-a[0],b[1]-a[1])})();
      if(w<13&&fu(m[0],m[1])>2&&W.puente(todo[i][0],todo[i][1])>.45){/* puente: losa, baranda y pilotes */const y=W.viaY(todo[i][0],todo[i][1]);TR.crudo(m[0],m[1],B=>{B.push(m[0],y,m[1],dir);B.box(0,-1.0,0,2*AN+1.5,.93,2.75,'#a9a294',L.hormigon,{bot:1});for(const s of[-1,1]){B.box(s*(AN+.45),-.05,0,.34,.95,.34,'#c2bbab',L.hormigon);B.box(s*(AN+.45),.88,0,.40,.14,2.75,'#cfc8b8',L.hormigon,{bot:1});B.box(s*(AN+.45),.42,0,.16,.12,2.75,'#8f8a7e',L.hormigon,{bot:1})}if(i%5===0)for(const s of[-2.8,2.8])B.cyl(s,-5,0,.55,4.2,10,'#97907f',L.hormigon);B.pop()});const n=N(i);for(const s of[-1,1])redondo(E,m[0]+n[0]*s*(AN+.6),m[1]+n[1]*s*(AN+.6),1.3*.5+.0),redondo(E,m[0]+n[0]*s*(AN+.6)+Math.sin(dir)*1.25,m[1]+n[1]*s*(AN+.6)+Math.cos(dir)*1.25,.65);continue}
      if(i%11===6){const s=(i/11|0)%2?1:-1,n=N(i),x=m[0]+n[0]*s*6.6,z=m[1]+n[1]*s*6.6;if(W.fu(x+sx,z+sz)>=3&&r()>.2&&ag(x,z)>10){const cae=r()<.22;TR.at(x,z,Math.atan2(n[0],n[1])+PI/2,B=>{if(cae)B.push(0,0,0,0,r.r(.12,.35),r.r(-.2,.2));Z.poste(B);if(cae)B.pop()});redondo(E,x,z,.22)}}
      if(i%5===2)TR.at(m[0]+r.r(-4.4,4.4),m[1]+r.r(-4.4,4.4),0,B=>basura(B,0,0,r.r(1.2,2.6)));
      if(i%26===18&&r()<.8&&W.fu(todo[i][0],todo[i][1])>14&&i>12&&i<L2-12){const s=r()<.5?-1:1,n=N(i);carroV(m[0]+n[0]*s*4.1,m[1]+n[1]*s*4.1,dir+r.r(-.45,.45),r()<.14?VH.guagua:0,r)}}});
  /* ruinas: dos o tres construcciones, un carro muerto y algo que recoger */
  MU.nidos=[];for(const[rx,rz,q]of RV){const x=rx-sx,z=rz-sz,r=RNG((rx*31+rz*17)|0);if(!dentro(x,z,-26))continue;TR.rnd=RNG((rx*7+rz)|0);const tuyo=mio(x,z);for(let i=0;i<4;i++)man(x+r.r(-8,8),z+r.r(-8,8),r.r(7,12),'g',.9);
    const bot=(x,z)=>{const k=r.p(['madera','metal','comida','agua','metal','madera']),l=LO[k],y=piso(x,z),n=Math.round(r.r(l[2][0],l[2][1])*1.2),ry=r()*6;if(!tuyo)return;const it={m:mallaLo(k),x,y,z,ry};E.items.push(it);redondo(E,x,z,.5,{bajo:1});E.loot.push({k,x,z,y,n,t:l[1],p:0,it})};
    const v=via(x,z),dx=v[1]-x,dz=v[2]-z,ry=Math.abs(dx)>Math.abs(dz)?(dx>0?PI/2:-PI/2):dz>0?0:PI,s=Math.sin(ry),k=Math.cos(ry),pon=(a,b)=>[x+k*a+s*b,z-s*a+k*b],g=Math.abs(s)>.5;
    [[-5.8,-3],[5.6,-4],[-5,8.5]].slice(0,q>15?3:2).forEach(([a,b])=>{const[X,Y]=pon(a,b),w=r.i(7,9),d=r.i(6,7),t=r();S2.sombra(X-ox,Y-oz,g?d:w,g?w:d,.7);
      if(t<.42){TR.at(X,Y,ry,Z.ruina,w,d);const m=(a2,b2,w2,d2)=>{const[p,o]=[X+k*a2+s*b2,Y-s*a2+k*b2];caja(E,p,o,g?d2:w2,g?w2:d2)};m(0,-d/2,w,.5);m(-w/2,0,.5,d);m(w/2,0,.5,d);m(-w/4-.6,d/2,w/2-1.2,.5);m(w/4+.6,d/2,w/2-1.2,.5)}
      else{TR.at(X,Y,ry,t<.72?alza(Z.casa,1.25):alza(M2.choza,1.35),t<.72?{c:r.p(CASA),w,d,p:r()<.25?2:1,zinc:r()<.6,let:r()<.25?r.p([0,5,7]):null}:{w,d});caja(E,X,Y,(g?d:w)+.2,(g?w:d)+.2)}});
    const[cx,cz]=pon(3,6.5);carroV(cx,cz,r()*TAU,0,r);const[bx,bz]=pon(-.6,3.4);bot(bx,bz);if(r()<.7){const[a,b]=pon(8.5,3);bot(a,b)}if(tuyo)MU.nidos.push(pon(0,6));
    for(let j=0;j<5;j++){const a=r()*TAU,X=x+Math.sin(a)*q*.9,Y=z+Math.cos(a)*q*.9,f=r.p([B=>K.barril(B,0,0,C.oxi),B=>K.llanta(B,0,0,0),B=>K.caja(B,0,0,0,.9),B=>V.mata(B,0,0,1.3)]),o=r()*3;if(via(X,Y)[0]>8)TR.at(X,Y,o,f)}}
  /* las calles sueltas de los lugares viejos terminan en el monte: tierra encima y algo atravesado */
  if(VIEJOS.includes(id)){const r=RNG(5150);TR.rnd=RNG(77);for(const a of[-40,0,40])for(const[x,z]of[[a,-pl-1],[a,pl+1],[-pl-1,a],[pl+1,a]]){if(via(x,z)[0]<9)continue;for(let i=0;i<5;i++){man(x+r.r(-5,5)+Math.sign(Math.abs(x)>pl?x:0)*r.r(0,8),z+r.r(-5,5)+Math.sign(Math.abs(z)>pl?z:0)*r.r(0,8),r.r(5,8),'g',1)}
    const q=r(),ry=Math.abs(x)>pl?PI/2:0;if(q<.45){TR.at(x,z,ry,B=>{for(const k of[-2.6,0,2.6])K.erizo(B,k,0)});for(const k of[-2.6,0,2.6])redondo(E,x+(ry?0:k),z+(ry?k:0),.9)}else carroV(x,z,ry+r.r(-.4,.4)+PI/2,0,r)}}
  const a=TR.fin(),b=HI.fin();for(const o of b){o.hierba=1;o.lejos2=1}for(const o of a)o.afu=1;const ab=parLejos(AR,AL,78,500);for(const o of ab)o.afu=1;E.items.push(...a,...b,...parLejos(CA,CL,56,330),...ab);MU.alm=almacen(SU,16,[[0,3,'FLOAT',false,0],[1,3,'BYTE',true,12]]);const f=S2.fin();MU.mk=f.mk;MU.dc=f.dc;MU.ws=f.ws;E._re=null;E.loot.forEach((l,k)=>l.ix=k);return E}
/* montañas del fondo: abiertas hacia el sur donde hay mar */
const montes=new Map(),montesM=M=>{const w=hyp(M.x1-M.x0,M.z1-M.z0)/2,k=Math.ceil((w+330)/60)*60,m=M.mar?1:0,q=k+'_'+m;let e=montes.get(q);if(!e)montes.set(q,e=mallaLejos(k-250,m,1));return e};
const borraMundo=M=>{for(const m of M.su)freeMesh(m);sueltaAlm(M.alm);freeMesh(M.inter);gl.deleteTexture(M.mk);gl.deleteTexture(M.dc)};
/* dibuja el terreno de afuera con el mismo pincel del piso */
function trazaMundo(u,scn){const M=scn.mundo;traza(M.inter);gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,M.mk);gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,M.dc);gl.uniform1f(u.uWs,M.ws);gl.uniform2f(u.uOf,M.ox,M.oz);gl.uniform1f(u.uAr,1);const e=G.eye;for(const m of M.su)if(hyp(m.c[0]-e[0],m.c[2]-e[2])<520+m.r*.3&&vis(m.c[0],m.c[1],m.c[2],m.r))m.alm?TNs.pon(m,0):traza(m);TNs.sale();gl.uniform2f(u.uOf,0,0);gl.activeTexture(gl.TEXTURE5)}
