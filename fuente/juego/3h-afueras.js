/* ===== 3h. LAS AFUERAS: el terreno de Santo Domingo alrededor de un lugar =====
   Lomas, carretera de verdad (malla propia que sigue el terreno), ruinas y monte. Hoy lo tiene El Barrio; la llegada del campamento es por el oeste.
   Todo se arma una sola vez, partido en cuadros de 100 m: solo se dibujan los que la cámara ve. Coordenadas del lugar: x este, z sur.
   E.mundo.piso(x,z) dice la altura. Dentro del cuadro del lugar (±75) el piso es plano y manda lo de siempre. */
const AFU={barrio:{caja:[-345,150,-150,150],malla:[-500,300,-300,300],
  vias:[[[-72,0],[-112,-3],[-150,-20],[-195,-24],[-238,-6],[-280,12],[-322,8],[-380,-2],[-440,6],[-505,4]],[[72,0],[108,5],[150,13],[205,4],[262,14],[305,10]],[[0,72],[5,112],[17,150],[8,205],[16,260],[12,305]]],
  ruinas:[[-124,27,17],[-176,-60,16],[-214,17,16],[-262,-32,16],[-300,48,14],[-108,-64,15],[-238,66,15],[112,-36,15],[120,52,14],[42,116,14],[-22,-112,15]],
  letreros:[['El Barrio',0,0,70],['Al campamento',-342,6,14],['La Autopista',152,13,14],['Villa Ámbar',17,152,14]]}};
const PLANO=75,M2=M;
/* ruido suave con semilla: siempre da el mismo terreno */
const RUG=(()=>{const n=128,q=RNG(913),T=Float32Array.from({length:n*n},()=>q());return(x,z)=>{const i=Math.floor(x),j=Math.floor(z),u=x-i,v=z-j,a=u*u*(3-2*u),b=v*v*(3-2*v),g=(p,q)=>T[((q%n+n)%n)*n+(p%n+n)%n];return lerp(lerp(g(i,j),g(i+1,j),a),lerp(g(i,j+1),g(i+1,j+1),a),b)}})();
function afueras(E,id){const D=AFU[id],[X0,X1,Z0,Z1]=D.caja,[gx,gx1,gz,gz1]=D.malla,c=5,nx=(gx1-gx)/c+1,nz=(gz1-gz)/c+1,r=RNG(5150);
  /* carretera: curva suave por los puntos, muestreada cada 2.5 m */
  const VI=D.vias.map(P=>{const o=[],Q=[P[0].map((v,i)=>2*v-P[1][i]),...P,P[P.length-1].map((v,i)=>2*v-P[P.length-2][i])];for(let k=1;k<Q.length-2;k++){const[a,b,d,e]=[Q[k-1],Q[k],Q[k+1],Q[k+2]],n=Math.ceil(hyp(d[0]-b[0],d[1]-b[1])/2.5);for(let i=0;i<n;i++){const t=i/n,f=j=>.5*(2*b[j]+(d[j]-a[j])*t+(2*a[j]-5*b[j]+4*d[j]-e[j])*t*t+(3*b[j]-a[j]-3*d[j]+e[j])*t*t*t);o.push([f(0),f(1)])}}o.push(P[P.length-1]);return o});
  const SG=[];VI.forEach((v,k)=>{for(let i=1;i<v.length;i++)SG.push([v[i-1][0],v[i-1][1],v[i][0]-v[i-1][0],v[i][1]-v[i-1][1]])});
  const via=(x,z)=>{let m=1e9,px=0,pz=0;for(const s of SG){const ax=x-s[0],az=z-s[1];if(Math.abs(ax)>130||Math.abs(az)>130)continue;const l=s[2]*s[2]+s[3]*s[3],t=clamp((ax*s[2]+az*s[3])/l,0,1),dx=ax-s[2]*t,dz=az-s[3]*t,d=dx*dx+dz*dz;if(d<m){m=d;px=s[0]+s[2]*t;pz=s[1]+s[3]*t}}return m>1e8?[130,x,z]:[Math.sqrt(m),px,pz]};
  /* alturas: ondas largas que también siente la carretera + lomas que crecen al alejarse de ella + laderas en los bordes */
  const fu=(x,z)=>Math.max(Math.abs(x),Math.abs(z))-PLANO,llano=(x,z)=>sst(0,60,fu(x,z)),onda=(x,z)=>(RUG(x/74+9,z/74+3)*7.5+RUG(x/33,z/33+20)*1.5)*llano(x,z),
    loma=(x,z)=>{const a=RUG(x/88+40,z/88+11),b=RUG(x/37+5,z/37+60);return(sst(.30,.95,a)*30+b*5)*sst(6,75,fu(x,z))},
    borde=(x,z)=>{const o=Math.max(X0-x,x-X1,Z0-z,z-Z1);return 34*sst(-28,85,o)+RUG(x/50,z/50+7)*22*sst(0,90,o)};
  const crudo=(x,z,v=via(x,z))=>{const[d,a,b]=v;return lerp(onda(a,b),onda(x,z),sst(5,30,d))+(loma(x,z)+borde(x,z))*sst(9,85,d)};
  const PA=D.ruinas.map(([x,z,q])=>[x,z,q,crudo(x,z)]);
  const alto=(x,z,v)=>{let h=crudo(x,z,v);for(const[a,b,q,y]of PA){const d=hyp(x-a,z-b);if(d<q+16)h=lerp(y,h,sst(q-2,q+16,d))}return h};
  const H=new Float32Array(nx*nz),DV=new Float32Array(nx*nz);for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const x=gx+i*c,z=gz+j*c,v=via(x,z);DV[j*nx+i]=v[0];H[j*nx+i]=Math.max(Math.abs(x),Math.abs(z))<=PLANO?0:Math.max(0,alto(x,z,v))-(v[0]<7&&fu(x,z)>1?.34:0)}
  const mallaH2=(x,z)=>{const a=clamp((x-gx)/c,0,nx-1.001),b=clamp((z-gz)/c,0,nz-1.001),i=a|0,j=b|0,u=a-i,v=b-j,q=j*nx+i,h0=H[q],h1=H[q+1],h2=H[q+nx],h3=H[q+nx+1];return u+v<=1?h0+(h1-h0)*u+(h2-h0)*v:h3+(h2-h3)*(1-u)+(h1-h3)*(1-v)};
  const viaY=(x,z)=>Math.max(0,onda(x,z))+.045,AN=4;
  const piso=(x,z)=>{const m=mallaH2(x,z),v=via(x,z);if(v[0]>AN+2.2)return m;const y=viaY(v[1],v[2]);return v[0]<AN+.3?y:Math.max(m,lerp(y,y-.36,(v[0]-AN-.3)/1.9))};
  /* cuadros del terreno */
  const SU=[],T10=20,cua=(i0,j0)=>{const P=new ArrayBuffer((T10+1)*(T10+1)*16),F=new Float32Array(P),B=new Int8Array(P),I=[];let y1=0,k=0;for(let j=0;j<=T10;j++)for(let i=0;i<=T10;i++){const a=i0+i,b=j0+j,q=b*nx+a,y=H[q],x=gx+a*c,z=gz+b*c,g=(o,p)=>H[clamp(b+p,0,nz-1)*nx+clamp(a+o,0,nx-1)];F[k*4]=x;F[k*4+1]=y;F[k*4+2]=z;const n=[g(-1,0)-g(1,0),2*c,g(0,-1)-g(0,1)],l=hyp(...n);for(let e=0;e<3;e++)B[k*16+12+e]=Math.round(n[e]/l*127);y1=Math.max(y1,y);k++}
      const w=T10+1;for(let j=0;j<T10;j++)for(let i=0;i<T10;i++){const x=gx+(i0+i)*c,z=gz+(j0+j)*c;if(x>=-PLANO&&x+c<=PLANO&&z>=-PLANO&&z+c<=PLANO)continue;const q=j*w+i;I.push(q,q+w,q+1,q+1,q+w,q+w+1)}if(!I.length)return;
      const va=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,P,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(I),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,16,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.BYTE,true,16,12);gl.bindVertexArray(null);
      const L=T10*c;SU.push({va,vb,ib,n:I.length,nf:0,ns:0,na:0,it:gl.UNSIGNED_SHORT,ib2:2,c:[gx+i0*c+L/2,y1/2,gz+j0*c+L/2],r:hyp(L,y1,L)/2})};
  for(let j=0;j+T10<nz;j+=T10)for(let i=0;i+T10<nx;i+=T10)cua(i,j);
  const IN=new MB();for(let i=0;i<6;i++)for(let j=0;j<6;j++){const x=-75+i*25,z=-75+j*25;IN.quad([[x,0,z+25],[x+25,0,z+25],[x+25,0,z],[x,0,z]],'#ffffff',0,[[0,0],[0,0],[0,0],[0,0]])}
  const S2=new Suelo(800,2),M=E.mundo={x0:X0,x1:X1,z0:Z0,z1:Z1,piso,via,viaY,AN,vias:VI,letreros:D.letreros,su:SU,inter:mesh(IN),ox:(gx+gx1)/2,oz:(gz+gz1)/2,nada:0};E.ex=[X0,X1,Z0,Z1];
  const ox=M.ox,oz=M.oz,man=(x,z,q,ch,a)=>S2.mancha(x-ox,z-oz,q,ch,a);
  /* piezas fijas repartidas en sectores de 50 m; las hierbas van aparte porque solo se ven de cerca */
  const TR=new Trozos(80),HI=new Trozos(40),CA=new Trozos(40),CL=new Trozos(40);CA.piso=CL.piso=piso;TR.rnd=HI.rnd=RNG(77);TR.piso=HI.piso=piso;
  VI.forEach((v,k)=>{for(const p of v)if(r()<.5)man(p[0]+r.r(-6,6),p[1]+r.r(-6,6),r.r(4,8),'g',r.r(.5,.9))});
  for(let i=0;i<230;i++)man(r.r(gx,gx1),r.r(gz,gz1),r.r(6,20),'g',r.r(.3,.85));for(const[x,z,q]of PA)for(let i=0;i<4;i++)man(x+r.r(-8,8),z+r.r(-8,8),r.r(7,12),'g',.9);
  /* carretera: asfalto, berma y rayas */
  VI.forEach((v,k)=>{const L=v.length,N=i=>{const a=v[Math.max(0,i-1)],b=v[Math.min(L-1,i+1)],l=hyp(b[0]-a[0],b[1]-a[1])||1;return[(b[1]-a[1])/l,-(b[0]-a[0])/l]},Y=v.map(p=>viaY(p[0],p[1])),pt=(i,o,dy=0)=>{const n=N(i);return[v[i][0]+n[0]*o,Y[i]+dy,v[i][1]+n[1]*o]},asf=hex('#ffffff').map(q=>q*.93),rom=k*7;
    for(let i=1;i<L;i++){const m=v[i];TR.crudo(m[0],m[1],B=>{const cinta=(o0,o1,d0,d1,col,l,uv,ex=0)=>{const A=pt(i-1,o0,d0),C=pt(i,o0,d0),D2=pt(i,o1,d1),E2=pt(i-1,o1,d1);const u=[D2[0]-A[0],D2[1]-A[1],D2[2]-A[2]],w=[C[0]-E2[0],C[1]-E2[1],C[2]-E2[2]];let n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],q=hyp(...n);const s=n[1]<0?-1:1;n=n.map(e=>e*s/q);const O=s>0?[A,E2,D2,A,D2,C]:[A,D2,E2,A,C,D2];const area=(O[1][2]-O[0][2])*(O[2][0]-O[0][0])-(O[1][0]-O[0][0])*(O[2][2]-O[0][2]);if(area<0){const t=O.slice();O[1]=t[2];O[2]=t[1];O[4]=t[5];O[5]=t[4]}for(const p of O)B.vt(p[0],p[1],p[2],n[0],n[1],n[2],col,p[0]*uv,p[2]*uv,l,ex)};
        cinta(-AN,0,0,.05,asf,10,.12);cinta(0,AN,.05,0,asf,10,.12);cinta(-AN-2.1,-AN,-.40,0,[.46,.33,.22],L.tierra,.16);cinta(AN,AN+2.1,0,-.40,[.46,.33,.22],L.tierra,.16);
        const bl=[.80,.76,.64];for(const s of[-1,1])if((i*7+rom)%23)cinta(s*(AN-.42)-.065,s*(AN-.42)+.065,.030,.030,bl,L.liso,.2);if((i+rom)%4<2)cinta(-.07,.07,.072,.072,bl,L.liso,.2)})}
    for(let i=6;i<L-2;i+=r.i(9,12)){const s=(i/10|0)%2?1:-1,n=N(i),x=v[i][0]+n[0]*s*6.6,z=v[i][1]+n[1]*s*6.6;if(fu(x,z)<3||r()<.2)continue;const ca=r()<.22;TR.at(x,z,Math.atan2(n[0],n[1])+PI/2,B=>{if(ca)B.push(0,0,0,0,r.r(.12,.35),r.r(-.2,.2));Z.poste(B);if(ca)B.pop()});redondo(E,x,z,.22)}
    for(let i=4;i<L;i+=r.i(3,6))TR.at(v[i][0]+r.r(-4.4,4.4),v[i][1]+r.r(-4.4,4.4),0,B=>basura(B,0,0,r.r(1.2,2.6)))});
  /* las otras calles de El Barrio terminan en el monte: tierra encima y algo atravesado */
  for(const a of[-40,0,40])for(const[x,z]of[[a,-76],[a,76],[-76,a],[76,a]]){if(via(x,z)[0]<9)continue;for(let i=0;i<5;i++){man(x+r.r(-5,5)+Math.sign(Math.abs(x)>75?x:0)*r.r(0,8),z+r.r(-5,5)+Math.sign(Math.abs(z)>75?z:0)*r.r(0,8),r.r(5,8),'g',1)}
    const q=r(),ry=Math.abs(x)>75?PI/2:0;if(q<.45){TR.at(x,z,ry,B=>{for(const k of[-2.6,0,2.6])K.erizo(B,k,0)});for(const k of[-2.6,0,2.6])redondo(E,x+(ry?0:k),z+(ry?k:0),.9)}else carroV(x,z,ry+r.r(-.4,.4)+PI/2)}
  function carroV(x,z,ry,t){const fn=t||VH.carro,sd=r.i(1,9999),col=r.p(COCHES);for(const[T,o]of[[CA,{}],[CL,{leve:1}]])T.at(x,z,ry,B=>{const q=B.rnd;B.rnd=RNG(sd);fn(B,col,o);B.rnd=q});const l=t?8:4.1,w=t?2.5:1.9,n=t?4:3;for(let i=0;i<n;i++){const k=(i/(n-1)-.5)*(l-w);redondo(E,x+Math.sin(ry)*k,z+Math.cos(ry)*k,w/2+.05)}}
  /* ruinas: dos o tres construcciones, un carro muerto y algo que recoger */
  const bot=(x,z)=>{const k=r.p(['madera','metal','comida','agua','metal','madera']),l=LO[k],y=piso(x,z),it={m:mallaLo(k),x,y,z,ry:r()*6};E.items.push(it);redondo(E,x,z,.5,{bajo:1});E.loot.push({k,x,z,y,n:Math.round(r.r(l[2][0],l[2][1])*1.2),t:l[1],p:0,it})};
  M.nidos=[];PA.forEach(([x,z,q],i)=>{const v=via(x,z),dx=v[1]-x,dz=v[2]-z,ry=Math.abs(dx)>Math.abs(dz)?(dx>0?PI/2:-PI/2):dz>0?0:PI,s=Math.sin(ry),k=Math.cos(ry),pon=(a,b)=>[x+k*a+s*b,z-s*a+k*b],g=Math.abs(s)>.5;const pie=[];
    [[-5.8,-3],[5.6,-4],[-5,8.5]].slice(0,q>15?3:2).forEach(([a,b],j)=>{const[X,Y]=pon(a,b),w=r.i(7,9),d=r.i(6,7),t=r();S2.sombra(X-ox,Y-oz,g?d:w,g?w:d,.7);pie.push([X,Y,6.4]);
      if(t<.42){TR.at(X,Y,ry,Z.ruina,w,d);const m=(a2,b2,w2,d2)=>{const[p,o]=[X+k*a2+s*b2,Y-s*a2+k*b2];caja(E,p,o,g?d2:w2,g?w2:d2)};m(0,-d/2,w,.5);m(-w/2,0,.5,d);m(w/2,0,.5,d);m(-w/4-.6,d/2,w/2-1.2,.5);m(w/4+.6,d/2,w/2-1.2,.5)}
      else{TR.at(X,Y,ry,t<.72?alza(Z.casa,1.25):alza(M2.choza,1.35),t<.72?{c:r.p(CASA),w,d,p:r()<.25?2:1,zinc:r()<.6,let:r()<.25?r.p([0,5,7]):null}:{w,d});caja(E,X,Y,(g?d:w)+.2,(g?w:d)+.2)}});
    const[cx,cz]=pon(3,6.5);carroV(cx,cz,r()*TAU);const[bx,bz]=pon(-.6,3.4);bot(bx,bz);if(r()<.7){const[a,b]=pon(8.5,3);bot(a,b)}M.nidos.push(pon(0,6));
    for(let j=0;j<5;j++){const a=r()*TAU,X=x+Math.sin(a)*q*.9,Y=z+Math.cos(a)*q*.9;if(via(X,Y)[0]>8)TR.at(X,Y,r()*3,r.p([B=>K.barril(B,0,0,C.oxi),B=>K.llanta(B,0,0,0),B=>K.caja(B,0,0,0,.9),B=>V.mata(B,0,0,1.3)]))}});
  /* carros botados en la carretera, pegados a un lado para que el jeep pase */
  for(const[k,t]of[[0,.24],[0,.40],[0,.52],[0,.635],[1,.22],[2,.2]]){const v=VI[k],i=v.length*t|0,a=v[i-1],b=v[i+1],l=hyp(b[0]-a[0],b[1]-a[1]),s=r()<.5?-1:1,ry=Math.atan2(b[0]-a[0],b[1]-a[1]);carroV(v[i][0]+(b[1]-a[1])/l*s*3.9,v[i][1]-(b[0]-a[0])/l*s*3.9,ry+r.r(-.5,.5),k===0&&t===.40?VH.guagua:0)}
  /* cierre de las dos carreteras que todavía no se usan */
  for(const k of[1,2]){const v=VI[k];let i=v.findIndex(p=>p[0]>X1-9||p[1]>Z1-9);const a=v[i-1],b=v[i+1],l=hyp(b[0]-a[0],b[1]-a[1]),nx2=(b[1]-a[1])/l,nz2=-(b[0]-a[0])/l,ry=Math.atan2(b[0]-a[0],b[1]-a[1]);for(const o of[-7.5,-2.6,2.6,7.5]){const x=v[i][0]+nx2*o,z=v[i][1]+nz2*o;TR.at(x,z,ry,B=>{B.tbox(0,0,0,4.4,1.05,.9,4.4,.35,'#b9b2a2',L.hormigon);B.box(0,.55,.36,4,.18,.04,'#b5402c',0,{rx:.2})});redondo(E,x-nx2*1.4,z-nz2*1.4,.9);redondo(E,x,z,.9);redondo(E,x+nx2*1.4,z+nz2*1.4,.9)}}
  /* monte: pinos arriba, palmas y matas abajo; más tupido por manchones */
  const libre=(x,z,g)=>fu(x,z)>3&&!PA.some(p=>hyp(x-p[0],z-p[1])<p[2]+g);let n=0;for(let i=0;i<5200&&n<760;i++){const x=r.r(gx+25,gx1-25),z=r.r(gz+25,gz1-25),o=Math.max(X0-x,x-X1,Z0-z,z-Z1);if(o>70||r()>sst(.34,.62,RUG(x/42+3,z/42+31))+.10)continue;const d=via(x,z)[0];if(d<8.5||!libre(x,z,1))continue;n++;const y=piso(x,z),q=r();let ra=.4;
    if(y>11&&q<.72)TR.at(x,z,0,B=>V.pino(B,0,0,r.r(8,13)));else if(q<.46)TR.at(x,z,0,B=>V.frondoso(B,0,0,r.r(5.5,9)));else if(q<.62&&y<9)TR.at(x,z,0,B=>V.palma(B,0,0,r.r(6,9)));else if(q<.70)TR.at(x,z,0,B=>V.seco(B,0,0,r.r(5,8)));else if(q<.92){TR.at(x,z,0,B=>V.mata(B,0,0,r.r(.9,2)));ra=0}else{const s=r.r(.8,2.2);TR.at(x,z,0,B=>V.roca(B,0,0,s));ra=s*.6}if(ra&&o<4)redondo(E,x,z,ra)}
  for(let i=0;i<4200;i++){let x,z;if(r()<.62){const v=r.p(VI),p=v[r.i(0,v.length-1)],a=r()*TAU,l=r.r(5,30);x=p[0]+Math.sin(a)*l;z=p[1]+Math.cos(a)*l}else{x=r.r(X0,X1);z=r.r(Z0,Z1)}if(x<X0-20||x>X1+20||z<Z0-20||z>Z1+20||fu(x,z)<1||via(x,z)[0]<5.6)continue;HI.at(x,z,0,B=>{V.hierba(B,0,0,r.r(.7,1.4));if(r()<.6)V.hierba(B,r.r(-.7,.7),r.r(-.7,.7),r.r(.5,1.1))})}
  const a=TR.fin(),b=HI.fin();for(const o of b){o.hierba=1;o.lejos2=1}for(const o of a)o.afu=1;const ca=CA.fin(),cl=CL.fin();for(const o of ca)o.d1=95;for(const o of cl){o.d0=95;o.d1=330;o.lejos2=1}E.items.push(...a,...b,...ca,...cl);const f=S2.fin();M.mk=f.mk;M.dc=f.dc;M.ws=f.ws;E._re=null;return E}
/* montañas del fondo para los sitios abiertos */
let montes=null;const montesM=()=>montes||(montes=mallaLejos(215,0,1));
const borraMundo=M=>{for(const m of M.su)freeMesh(m);freeMesh(M.inter);gl.deleteTexture(M.mk);gl.deleteTexture(M.dc)};
/* dibuja el terreno de afuera con el mismo pincel del piso */
function trazaMundo(u,scn){const M=scn.mundo;traza(M.inter);gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,M.mk);gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,M.dc);gl.uniform1f(u.uWs,M.ws);gl.uniform2f(u.uOf,M.ox,M.oz);const e=G.eye;for(const m of M.su)if(hyp(m.c[0]-e[0],m.c[2]-e[2])<470&&vis(m.c[0],m.c[1],m.c[2],m.r))traza(m);gl.uniform2f(u.uOf,0,0);gl.activeTexture(gl.TEXTURE5)}
