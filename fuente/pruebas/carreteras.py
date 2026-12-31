# Recorre manejando las 26 carreteras del mapa, de un lugar al otro: cruza sin trabarse, entra por la puerta y sigue en el mismo punto. Además pedales, a pie, mochila y límites.
import pathlib,sys;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import http.server,threading,functools
SOLO=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(1,26)
fa=0
def ve(n,ok,x=''):
    global fa;fa+=not ok;print('BIEN ' if ok else 'FALLA',n,x,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_context(viewport={'width':800,'height':360},has_touch=True,is_mobile=True).new_page();err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start()
    g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200);g.wait_for_timeout(600)
    E=lambda s:g.evaluate("async()=>{"+s+"}")
    E("""window.jy=(x,y)=>{joy.x=x;joy.y=0;ped.g=y<0?-y:0;ped.r=y>0?y:0};window.esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,20))};
      window.sigue=async(k,al)=>{const W=mundoSD(),V=W.vias[k],A=SDR[k-1],v=al?V.slice().reverse():V,de=al?A[2]:A[0],a=al?A[0]:A[2];if(!sac||sac.z.id!==de){salir(iZ(de));await esp();$('vent').hidden=true}S.cam=1;const M=E0.mundo;let J=E0.jeep||ponJeep(E0,0,0,0);if(manejo)dejaJeep();
        const p=v[14],q=v[17];J.x=p[0]-M.sx;J.z=p[1]-M.sz;J.ry=Math.atan2(q[0]-p[0],q[1]-p[1]);sac.n=7;montaEn(J,5);let t=0,par=0,may=0,cr=[],salto=0,ap=0,lx=v[14][0],lz=v[14][1],tr=0,hh=0,entro=0;const fin=v[v.length-1];
        while(t<4500){if(trans){tr++;const X=manejo.x+E0.mundo.sx,Z=manejo.z+E0.mundo.sz,id=E0.mundo.id;await esp();if(E0.mundo.id===a)entro=0;if(!manejo)return{mal:'se bajó',t};const d=hyp(manejo.x+E0.mundo.sx-X,manejo.z+E0.mundo.sz-Z);salto=Math.max(salto,d);cr.push(id+'>'+E0.mundo.id)}
          J=manejo;const M=E0.mundo;zs=[];const X=J.x+M.sx,Z=J.z+M.sz;let b=1e9,i0=0;v.forEach((p,i)=>{const d=hyp(p[0]-X,p[1]-Z);if(d<b){b=d;i0=i}});ap=Math.max(ap,b);const o=v[Math.min(v.length-1,i0+4)],e=angD(J.ry,Math.atan2(o[0]-X,o[1]-Z));jy(clamp(-e*2.4,-1,1),-1);actualizar(1/30);camara(1/30);t++;if(Math.abs(J.v)<.8)par++;else par=Math.max(0,par-.2);may=Math.max(may,par);hh=Math.max(hh,Math.abs(J.y-pisoMapa(E0,J.x,J.z,J.y)));if(hyp(fin[0]-X,fin[1]-Z)<6)return{ok:E0.mundo.id===a,de,a,s:t/30|0,cr:cr.join(),salto:+salto.toFixed(2),ap:+ap.toFixed(1),par:+(may/30).toFixed(1),n:sac.n,hh:+hh.toFixed(2)};if(par>90)return{mal:'trabado',de,a,x:J.x|0,z:J.z|0,en:M.id,b:b|0}}return{mal:'tiempo',de,a,x:J.x|0,z:J.z|0,en:E0.mundo.id}}""")
    for k in SOLO[:1] if len(sys.argv)<2 and __import__("os").environ.get("CORTA") else SOLO:
        for al in(0,1):
            r=E(f"return sigue({k},{al})");ve(f"{r.get('de')} → {r.get('a')}",r.get('ok') and r['par']<1.5 and r['ap']<6 and r['n']==7 and r['salto']<1,r if not r.get('ok') else f"{r['s']} s, cruce {r['cr']} salto {r['salto']} m, se apartó {r['ap']}, parado {r['par']} s, hundido {r['hh']}")
    if len(sys.argv)<2:
        # entrar por cada puerta en cinco líneas distintas: en las ciudades y zonas con muro tienen que pasar por lo menos cuatro
        r=E("""const out=[];for(const id in ACCESO){salir(iZ(id));await esp();$('vent').hidden=true;const M=E0.mundo;const guard=npc.length;for(const l in ACCESO[id]){const[a,b]=LADO[l];const res=[];for(const o of[-2.4,-1.2,0,1.2,2.4]){const J=E0.jeep||ponJeep(E0,0,0,0);if(manejo)dejaJeep();const d0=M.pl+8;J.x=a*d0+Math.abs(b)*o;J.z=b*d0+Math.abs(a)*o;J.ry=Math.atan2(-a,-b);montaEn(J,5);let t=0,q=[],fr=0;while(t<330){zs=[];jy(0,-1);const x=J.x,z=J.z;actualizar(1/30);t++;if(trans){await esp();break}const pr=J.x*a+J.z*b;if(Math.abs(J.v)<.6&&t>20){fr++;if(fr>12){const col=E0.col.filter(c=>!c.jeep&&!c.off&&(c.r?hyp(c.x-J.x,c.z-J.z)<c.r+3.4:Math.abs(c.x-J.x)<c.hx+3.4&&Math.abs(c.z-J.z)<c.hz+3.4)).map(c=>[+c.x.toFixed(1),+c.z.toFixed(1),+(c.r||0).toFixed(2),c.hx||0,c.hz||0,c.alto||0]);q=col;break}}if(pr<M.pl-34)break}const pr=J.x*a+J.z*b;res.push(pr<M.pl-34?'ok':[o,+J.x.toFixed(1),+J.z.toFixed(1),JSON.stringify(q.slice(0,5))])}out.push(id+' '+l+' '+JSON.stringify(res))}}return out""")
        import json
        for t in r:
            i,l,j=t.split(' ',2);n=json.loads(j).count('ok')
            if i not in('barrio','autopista','hospital','puerto'):ve(f'puerta {i} {l}: pasan {n} de 5',n>=4 or i+l=='fortalezaN','' if n==5 else j)
        # pedales de verdad, con dos dedos
        E("salir(0);await esp();$('vent').hidden=true;zs=[];const J=E0.jeep||ponJeep(E0,1.8,52,PI);P1.x=J.x+1.6;P1.z=J.z;subeJeep();zs=[]")
        r=E("""const J=manejo,ev=(id,t,p,x,y)=>{const e=$(id);e.dispatchEvent(new PointerEvent(t,{pointerId:p,pointerType:'touch',clientX:x,clientY:y,bubbles:true,cancelable:true}))},ce=id=>{const q=$(id).getBoundingClientRect();return[q.left+q.width/2,q.top+q.height/2]},pa=n=>{for(let i=0;i<n;i++){zs=[];actualizar(1/30)}};J.x=-150;J.z=-20;J.ry=1.45;J.y=E0.mundo.piso(J.x,J.z);const g=ce('bGas'),r=ce('bRev');joy.y=-1;pa(30);const v0=J.v;joy.y=0;ev('bGas','pointerdown',5,...g);pa(40);const v1=J.v;ev('bGas','pointermove',5,...r);const on=[ped.g,ped.r];pa(80);const v2=J.v;ev('bGas','pointerup',5,...r);const off=[ped.g,ped.r];return[v0,v1,on,v2,off,innerWidth-g[0],innerWidth-r[0]]""")
        ve('la palanca sola no acelera; pedal acelera; pasar el dedo da reversa; al soltar se apaga',abs(r[0])<.05 and r[1]>3 and r[2]==[0,1] and r[3]<-1 and r[4]==[0,0],r)
        r=E("""zs=[];jy(0,0);manejo.v=0;bajaJeep();const M=E0.mundo;P1.x=M.x1-60;P1.z=6;P1.base=P1.bv=pisoMapa(E0,P1.x,P1.z,40);ter.a=-PI/2;const id=M.id;sac.n=5;let t=0;while(!trans&&t<900){zs=[];joy.y=-1;joy.x=0;actualizar(1/30);camara(1/30);t++}const X=P1.x+M.sx,Z=P1.z+M.sz;await esp();joy.y=0;return[id,E0.mundo.id,hyp(P1.x+E0.mundo.sx-X,P1.z+E0.mundo.sz-Z),sac.n,!!manejo,t/30]""")
        ve('a pie también se pasa al lugar vecino, con la mochila igual',r[0]!=r[1] and r[2]<1 and r[3]==5 and not r[4],r)
        r=E("""const o=[];for(const z of ZONAS){salir(iZ(z.id));await esp();$('vent').hidden=true;o.push([z.id,!!E0.jeep,E0.jeep&&Math.round(hyp(E0.jeep.x-P1.x,E0.jeep.z-P1.z))])}return o""");ve('el jeep es solo del campamento: ningún lugar trae uno',not any(x[1] for x in r),r)
        r=E("""salir(iZ('puerto2'));await esp();$('vent').hidden=true;const M=E0.mundo;let mal=0,n=0,ag=0;for(let i=0;i<4000;i++){const x=rr(M.x0,M.x1),z=rr(M.z0,M.z1),h=pisoMapa(E0,x,z,40);if(!isFinite(h)||h<-1.33)mal++;if(M.mojado(x,z)){ag++;if(h>-.05)n++}}return[mal,n,ag]""");ve('el mar no tiene huecos',r[0]==0 and r[1]<r[2]*.1,r)
    b.close()
print('FALLAS:',fa+len(err),'errores',err)
