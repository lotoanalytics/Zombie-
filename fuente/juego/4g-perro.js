
/* ===== 4g. PERRO INFECTADO =====
   Diseño del dueño (29 dic 2026). Malla con 22 huesos y pintura de cuatro vistas (fuente/animales/perro_malla.py). Aquí se carga, se mueve y se dibuja.
   Las patas pisan donde deben: el paso avanza según lo que de verdad caminó, y cada pata se dobla sola para llegar al piso. */
const PR={m:null,t:null,P:null,S:null,pide:0,J:[[0,.73,-.15],[0,.69,.02],[0,.76,.38],[0,.935,.575],[0,.868,.640],
  [.090,.66,.28],[.108,.462,.241],[.107,.155,.292],[.088,.67,-.36],[.104,.445,-.316],[.104,.213,-.476],[.107,.050,-.440],
  [-.090,.66,.28],[-.108,.462,.241],[-.107,.155,.292],[-.088,.67,-.36],[-.104,.445,-.316],[-.104,.213,-.476],[-.107,.050,-.440],[0,.765,-.47],[0,.695,-.63],[0,.605,-.77]]};
function pidePerro(){if(PR.pide)return;PR.pide=1;const mal=()=>setTimeout(()=>{PR.pide=0},6000),e=document.createElement('script');e.src='p/perro.js'+PV;e.onerror=()=>{e.remove();mal()};e.onload=()=>{const j=window.PERRO,b8=t=>Uint8Array.from(atob(t),c=>c.charCodeAt(0)),mk=o=>{const va=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,b8(o.v),gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,b8(o.i),gl.STATIC_DRAW);for(let i=0;i<7;i++)gl.enableVertexAttribArray(i);const L=32;gl.vertexAttribPointer(0,3,gl.SHORT,false,L,0);gl.vertexAttribIPointer(1,2,gl.UNSIGNED_BYTE,L,6);gl.vertexAttribPointer(2,3,gl.BYTE,true,L,8);gl.vertexAttribPointer(3,3,gl.SHORT,false,L,12);gl.vertexAttribPointer(4,4,gl.UNSIGNED_BYTE,true,L,20);gl.vertexAttribIPointer(5,4,gl.UNSIGNED_BYTE,L,24);gl.vertexAttribPointer(6,4,gl.UNSIGNED_BYTE,true,L,28);gl.bindVertexArray(null);return{va,n:o.n}};
    const i=new Image();i.onerror=mal;i.onload=async()=>{const t=canvasTex(await achica(i),1);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);const f=v=>`vec4(${v.map(q=>q.toFixed(6)).join(',')})`,V=j.vistas,VS=`layout(location=0)in vec3 aP;layout(location=1)in uvec2 aK;layout(location=2)in vec3 aN;layout(location=3)in vec3 aT;layout(location=4)in vec4 aU;layout(location=5)in uvec4 aH;layout(location=6)in vec4 aW;uniform mat4 uVP,uSM,uH[22];
#ifdef SEG
${LUZV}out vec4 vA,vB,vU,vD,vE;vec3 vW,vN,vR;vec4 vS;uint vK;float vO;
#else
out vec3 vW,vN,vR;out vec4 vA,vB,vU,vS;flat out uint vK;out float vO;
#endif

void main(){mat4 m=uH[aH.x]*aW.x+uH[aH.y]*aW.y+uH[aH.z]*aW.z+uH[aH.w]*aW.w;vec4 p=m*vec4(aP/${j.esc}.,1.);p/=p.w;vW=p.xyz;vN=normalize(mat3(m)*aN);vec3 t=aT/${j.esc}.;vR=aP/${j.esc}.;vK=aK.x;vO=float(aK.y)/255.;vU=aU;
 const vec4 L=${f(V.lado)},A=${f(V.arriba)},F=${f(V.frente)},T=${f(V.atras)};vA=vec4(L.x+L.y*t.z,L.z+L.w*t.y,A.x+A.y*t.z,A.z+A.w*-abs(t.x));vB=vec4(F.x+F.y*t.x,F.z+F.w*t.y,T.x+T.y*t.x,T.z+T.w*t.y);
#ifdef SEG
 ${ANIv}
#else
 vS=uSM*vec4(p.xyz+vN*.04,1.);
#endif
 gl_Position=uVP*p;}`;
      PR.P=prog(VS,SEG?PERs:`in vec3 vW,vN,vR;in vec4 vA,vB,vU;in vec4 vS;flat in uint vK;in float vO;uniform sampler2D uX;uniform vec3 uCol;uniform float uBr;`+LIT+`
void main(){vec3 n=normalize(vN);float g=.04;vec3 c;if(vK==4u){vec4 a=texture(uX,vA.xy);if(a.a<.42)discard;c=a.rgb*uCol;n=normalize(vec3(n.x*.3,1.,n.z*.3));}
 else if(vK==1u){c=vec3(.085,.016,.014)*(.55+.45*smoothstep(.66,.84,vR.z));g=.35;}else if(vK==2u){c=mix(vec3(.30,.19,.09),vec3(.50,.41,.25),smoothstep(.0,.024,abs(vR.y-(vR.y>.858?.886:.832))));g=.5;}else if(vK==3u){c=vec3(.075,.018,.020);g=.4;}else if(vK==5u){c=vec3(.028,.022,.02);g=.3;}
 else{vec4 w=vU/(vU.x+vU.y+vU.z+vU.w);c=texture(uX,vA.xy,-.6).rgb*w.x+texture(uX,vA.zw,-.6).rgb*w.y+texture(uX,vB.xy,-.6).rgb*w.z+texture(uX,vB.zw,-.6).rgb*w.w;c*=uCol;}
 float ao=vO*mix(.72,1.,n.y*.5+.5);c=mix(c,uTint.rgb,uTint.a);vec3 r=lit(c,n,vW,vS,g,ao);
 if(vK==0u){float o=1.-smoothstep(.0100,.0140,length((vec3(abs(vR.x),vR.yz)-vec3(.056,.950,.699))*vec3(.7,1.,1.)));r+=vec3(.50,.47,.40)*o*uBr;}
 O=vec4(fin(r,vW),uAl);}`);if(SOM)PR.S=prog(VS,'void main(){}');PR.m={a:mk(j.alta),b:mk(j.baja)};PR.t=t;window.PERRO=null;G.clave=''};i.src='p/perro.webp'+PV};document.head.append(e)}
/* coyuntura intermedia para que la pata llegue: devuelve [ángulo de arriba, ángulo de abajo, y, z de la punta] en el plano de lado */
function doblaPata(sy,sz,py,pz,a,b,s){let dy=py-sy,dz=pz-sz,d=hyp(dy,dz),m=a+b-.003;if(d>m){dy*=m/d;dz*=m/d;d=m}d=Math.max(d,Math.abs(a-b)+.02);const t=Math.atan2(dy,dz),q=Math.acos(clamp((a*a+d*d-b*b)/(2*a*d),-1,1)),u=t+s*q,ey=sy+Math.sin(u)*a,ez=sz+Math.cos(u)*a;return[u,Math.atan2(sy+dy-ey,sz+dz-ez),sy+dy,sz+dz,ey,ez]}
const PRa=new Float32Array(16),PRb=new Float32Array(16),PRr=new Float32Array(16),PRp=new Float32Array(16),PRc=new Float32Array(16);
const PAsos=[[[.25,.75,0,.5],.62,.62,.045],[[.5,1,0,.5],.86,.47,.075],[[.5,.62,0,.12],1.55,.30,.13]];   // caminar, trotar, correr: [turno de cada pata: del. izq, del. der, tras. izq, tras. der], largo del paso, parte en el piso, cuánto la levanta
function posePerro(c,t){if(!PR.m){pidePerro();return false}const J=PR.J,b=c.pb||(c.pb=new Float32Array(352)),e=c.esc||1,mu=c.muerto,dt=clamp(t-(c._pt??t),0,.1);if(!c.bones)c.bones=b;
  if(c._px!=null&&dt>0){const v=hyp(c.x-c._px,c.z-c._pz)/dt/e;c._sp=lerp(c._sp||0,Math.min(v,7),1-Math.exp(-dt*9))}c._pt=t;c._px=c.x;c._pz=c.z;let v=mu!=null?0:c._sp||0;const q=sst(1.5,2.4,v)+sst(3,4.4,v),i0=Math.min(1,q|0),qf=q-i0,A=PAsos[i0],B=PAsos[i0+1],mz=(i)=>lerp(A[i],B[i],qf),L=mz(1),du=mz(2),al=mz(3),mo=sst(.08,.5,v),co=sst(3,4.4,v);c._gp=((c._gp??c.off??0)+dt*v/L)%1;const f=c._gp,TP=TAU,run=co;
  let cae=0,hu=0;if(mu!=null){cae=1-Math.pow(1-clamp(mu/.42,0,1),2);hu=sst(4.2,6,mu)*.45}
  const g=c.golpe>0&&mu==null?1-c.golpe/.4:0,sal=g?Math.sin(Math.min(1,g*1.25)*PI):0,re=t*2.1+(c.off||0)*7,bo=(1-run)*Math.cos(f*TP*2)*.010*mo+run*Math.sin(f*TP+.6)*.040,pit=run*Math.sin(f*TP+2.3)*.10+sal*.20,fl=run*Math.sin(f*TP-.4)*.20,baja=.018+.022*mo+.030*run+sal*.02;
  M4.trs(PRr,c.x,(c.base||0)-hu+Math.sin(cae*PI/2)*.135*e,c.z,c.ry,0,cae*1.5*(c.cae||1),e);
  /* cuerpo: el pecho y la cadera giran al revés para que el lomo se doble */
  const YO=.70-baja*(1-cae)+bo,pon=(k,x,y,z,ry,rx,rz)=>{M4.trs(PRa,x,y,z,ry,rx,rz);M4.trs(PRb,-J[k][0],-J[k][1],-J[k][2]);M4.mul(PRb,PRa,PRb);M4.mul(PRb,PRr,PRb);b.set(PRb,k*16)};
  const ondula=Math.sin(f*TP)*.05*mo*(1-run),aP=pit+fl+Math.sin(re)*.006,aC=pit-fl,gir=(a,y,z)=>[Math.cos(a)*y+Math.sin(a)*z,Math.cos(a)*z-Math.sin(a)*y];   // a>0 levanta la trompa
  const tras=sal*.16,CZ=-.06,sitio=(k,a,ry)=>{const[y,z]=gir(a,J[k][1]-.70,J[k][2]-CZ);return[J[k][0]+Math.sin(ry)*z,YO+y,CZ+z+tras]};
  {const p=sitio(1,aP,ondula);pon(1,p[0],p[1],p[2],ondula,-aP,Math.sin(f*TP)*.03*mo);const h=sitio(0,aC,-ondula);pon(0,h[0],h[1],h[2],-ondula,-aC,-Math.sin(f*TP)*.035*mo)}
  /* cuello y cabeza: olfatea si no te ha visto, la clava en ti cuando te persigue */
  const al1=c._al=lerp(c._al||0,c.al===1||c.amb?1:0,1-Math.exp(-dt*3)),ol=(1-al1)*(.55+.18*Math.sin(re*.35)),mi=(1-al1)*Math.sin(re*.27)*.35+Math.sin(re*3.1)*.02,gol=(c.hit>0?Math.min(1,c.hit*6):0),aN=aP*.4-ol*.75-run*.30+sal*.10+gol*.25+cae*.35+Math.sin(f*TP*2+1)*.035*mo,nk=sitio(2,aP,ondula);pon(2,nk[0],nk[1],nk[2],ondula+mi*.5,-aN,0);
  const[hy,hz]=gir(aN,J[3][1]-J[2][1],J[3][2]-J[2][2]),yN=ondula+mi*.5,yH=yN+mi*.7+gol*.3,aH=aN*.35-ol*.30+run*.06+sal*.32+cae*.2,hx=nk[0]+Math.sin(yN)*hz,HY=nk[1]+hy,HZ=nk[2]+Math.cos(yN)*hz;pon(3,hx,HY,HZ,yH,-aH,Math.sin(re*1.7)*.02+sal*.12*(c.cae||1));
  {const ab=g?(g<.45?.55*g/.45:g<.62?.55-1.0*(g-.45)/.17*.8:-.24):-.10+.07*Math.sin(re*1.9)+.10*run*Math.sin(f*TP*2)+al1*.10+cae*.12;const[jy,jz]=gir(aH,J[4][1]-J[3][1],J[4][2]-J[3][2]);pon(4,hx+Math.sin(yH)*jz,HY+jy,HZ+Math.cos(yH)*jz,yH,-(aH-ab),0)}
  /* patas */
  for(let l=0;l<4;l++){const de=l<2,k=(de?5:8)+(l%2)*7,s=l%2?-1:1,ph=lerp(A[0][l],B[0][l],qf),u=(f+ph)%1,ap=L*du*.5;let fz,fy=0,ta;
    if(u<du){const w=u/du;fz=ap*(1-2*w);ta=sst(.55,1,w)*(de?.55:.50)}else{const w=(u-du)/(1-du);fz=-ap+2*ap*sst(0,1,w);fy=Math.sin(w*PI)*al*(de?1:.85);ta=lerp(de?.55:.50,0,sst(.3,.95,w))+Math.sin(w*PI)*(de?1.0:.35)*(.5+.5*run)}
    fz*=mo;fy*=mo;ta*=mo;if(sal&&de){fz+=sal*.20;fy+=sal*(l%2?.10:.16);ta*=1-sal}
    const S=sitio(k,de?aP:aC,de?ondula:-ondula),pz=(de?.325:-.425)+fz+(de&&run?tras:tras*.5);
    let ty=.022+fy,tz=pz;if(cae){const m=[.16,-.10,.10,-.14][l];tz=lerp(tz,(de?.42:-.52)+m*.6,cae);ty=lerp(ty,.10+m*.35+Math.sin(t*23)*.012*(mu<1.1?1:0),cae);ta=lerp(ta,.5,cae)}
    if(de){/* muñeca según la mano */const wy=J[7][1]-.022,wz=J[7][2]-.325,[ay,az]=gir(-ta,wy,wz),r=doblaPata(S[1],S[2]+fz*.16,ty+ay,tz+az,.2058,.3112,-1),a0=Math.atan2(J[6][1]-J[5][1],J[6][2]-J[5][2]),a1=Math.atan2(J[7][1]-J[6][1],J[7][2]-J[6][2]);const X=S[0],D=s*(J[6][0]*0+.018);pon(k,X,S[1],S[2]+fz*.16,0,-(r[0]-a0),0);pon(k+1,X+D,r[4],r[5],0,-(r[1]-a1),0);pon(k+2,X+s*.017,r[2],r[3],0,ta,0)}
    else{/* tobillo y caña */const cy=J[10][1]-J[11][1],cz=J[10][2]-J[11][2],[ay,az]=gir(-ta*1.05-.10*mo,cy,cz),r=doblaPata(S[1],S[2],ty+.028+ay,tz-.015+az,.2293,.2818,1),a0=Math.atan2(J[9][1]-J[8][1],J[9][2]-J[8][2]),a1=Math.atan2(J[10][1]-J[9][1],J[10][2]-J[9][2]),X=S[0],an=ta*1.05+.10*mo;pon(k,X,S[1],S[2],0,-(r[0]-a0),0);pon(k+1,X+s*.016,r[4],r[5],0,-(r[1]-a1),0);pon(k+2,X+s*.016,r[2],r[3],0,an,0);const[qy,qz]=gir(-an,J[11][1]-J[10][1],J[11][2]-J[10][2]);pon(k+3,X+s*.019,r[2]+qy,r[3]+qz,0,ta*.6,0)}}
  /* cola */
  let T0=sitio(19,aC,-ondula),ct=aC*.8-.10*(1-al1)+.32*run+.10*al1+Math.sin(f*TP*2)*.06*mo-cae*.3,yt=Math.sin(re*1.3)*.16+Math.sin(f*TP)*.12*mo;for(let k=19;k<22;k++){const a=-ct;pon(k,T0[0],T0[1],T0[2],yt,-a,0);if(k<21){const[y,z]=gir(a,J[k+1][1]-J[k][1],J[k+1][2]-J[k][2]);T0=[T0[0]+Math.sin(yt)*z,T0[1]+y,T0[2]+Math.cos(yt)*z];yt+=Math.sin(re*1.3-(k-18)*.8)*.18;ct+=.10*run-.03+Math.sin(f*TP*2-(k-18))*.07*mo}}
  c.listo=1;return true}
const PELAJE=[[1.30,1.28,1.24],[1.12,1.02,.92],[1.02,1.03,1.08],[1.42,1.30,1.12]];
function dibujaPerros(scn,sh,tapa){if(!PR.m)return;const l=scn.chars.filter(c=>c.pb&&c.listo&&c.animal&&(tapa?c.tapa:sh||!c.tapa)&&vis(c.x,.6+(c.base||0),c.z,1.8)&&!(sh&&FLU&&hyp(c.x-G.foc[0],c.z-G.foc[2])>14));if(!l.length)return;const p=sh?PR.S:PR.P,w=p.u;gl.useProgram(p.p);if(sh)gl.uniformMatrix4fv(w.uVP,false,G.sm);else{commonU(w,scn);gl.uniform1i(w.uX,5);gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,PR.t);gl.uniform1f(w.uBr,.24+.45*env.night)}
  gl.disable(gl.CULL_FACE);if(tapa){gl.uniform1f(w.uAl,.34);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE)}
  for(const c of l){const d=hyp(c.x-G.eye[0],c.z-G.eye[2]),m=d>(FLU?11:17)||sh?PR.m.b:PR.m.a;gl.uniformMatrix4fv(w.uH,false,c.pb);if(tapa)gl.uniform1f(w.uAl,1-.66*(c._ta??1));if(!sh){gl.uniform3fv(w.uCol,PELAJE[((c.off||0)*97|0)&3]);gl.uniform4fv(w.uTint,c.hit>0?[.75,.62,.56,Math.min(.45,c.hit*4)]:NT)}gl.bindVertexArray(m.va);gl.drawElements(gl.TRIANGLES,m.n,gl.UNSIGNED_SHORT,0)}
  if(tapa){gl.disable(gl.BLEND);gl.uniform1f(w.uAl,1)}gl.enable(gl.CULL_FACE);gl.bindVertexArray(null)}
