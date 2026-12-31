# El jeep: subir, portón, salida por carretera, llegada a El Barrio manejando, choques, atropello, lomas, bajarse y regreso.
import pathlib;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import http.server,threading,functools
fa=0
def ve(n,ok,x=''):
    global fa;fa+=not ok;print('BIEN ' if ok else 'FALLA',n,x)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_context(viewport={'width':800,'height':360},has_touch=True,is_mobile=True).new_page();err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start()
    g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200);g.wait_for_timeout(600)
    E=lambda s:g.evaluate("async()=>{"+s+"}")
    E("""window.jy=(x,y)=>{joy.x=x;joy.y=0;ped.g=y<0?-y:0;ped.r=y>0?y:0};window.esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,20))};window.pa=(n,f)=>{for(let i=0;i<n;i++){f&&f(i);actualizar(1/30);camara(1/30);if(trans)break}};
      window.haciaPt=(x,z,gas=1)=>{const J=manejo,e=angD(J.ry,Math.atan2(x-J.x,z-J.z));jy(clamp(-e*2.4,-1,1),-gas)};window.ruta1=(s)=>{const J=manejo,v=E0.mundo.vias.find(q=>q.k===0);let b=1e9,k=0;v.forEach((p,i)=>{const d=hyp(p[0]-J.x,p[1]-J.z);if(d<b){b=d;k=i}});const t=v[clamp(k+s*4,0,v.length-1)];haciaPt(t[0],t[1]);return b};S.cam=1;zs=[]""")
    r=E("const J=E0.jeep;P1.x=J.x+1.6;P1.z=J.z;cerquita(1);const t=junto&&junto.t;const x=P1.x;return[t,!!J,J.co.map(c=>c.off|0)]");ve('sale el botón Manejar',r[0]=='Manejar',r)
    g.evaluate("()=>{const b=document.getElementById('bJun');b.dispatchEvent(new MouseEvent('click',{bubbles:true}))}");ve('sube',E("return !!manejo&&document.body.classList.contains('veh')"))
    r=E("const J=manejo;zs=[];let gmin=9;J.x=0;J.z=12;J.ry=0;let t=0;while(!trans&&t<900){haciaPt(0,60);pa(1);t++}return[t/30,J.x,J.z,camp.gates[0].ab]");ve('sale por el portón y llega a la carretera',r[2]>50,[round(x,1) for x in r])
    r=E("const t=performance.now();await esp();return[(performance.now()-t)|0,!!E0.mundo,!!manejo,manejo&&manejo.x,manejo&&manejo.z]");ve('aparece en Santo Domingo dentro del jeep',r[1] and r[2] and r[3]<-300,r)
    r=E("const J=manejo;zs=[];let t=0,m=0,dm=0,par=0,y0=9,y1=0;while(J.x<-60&&t<2400){dm=Math.max(dm,ruta1(-1));pa(1);t++;m=Math.max(m,J.v);if(t>60&&J.v<1)par++;y0=Math.min(y0,J.y);y1=Math.max(y1,J.y)}return[t/30,m*3.6,dm,par/30,y0,y1,J.x]");ve('recorre la carretera sin trabarse',r[6]>=-60 and r[3]<1 and r[0]<60,f"{r[0]:.0f} s, máxima {r[1]:.0f} km/h, se apartó {r[2]:.1f} m, parado {r[3]:.1f} s, altura {r[4]:.1f} a {r[5]:.1f}")
    r=E("const J=manejo;let t=0;while(J.x<-8&&t<600){haciaPt(2,0);pa(1);t++}const a=[J.x,J.z,t/30];return a");ve('entra a El Barrio sin corte',r[0]>-9 and r[2]<15,[round(x,1) for x in r])
    r=E("const J=manejo;zs=[];jy(0,0);const c=E0.col.find(c=>!c.r&&c.alto&&c.hx>3&&c.hz>2.5&&Math.abs(c.x)<30);J.x=c.x;J.z=c.z+c.hz+9;J.ry=PI;J.v=10;let en=0;for(let i=0;i<90;i++){jy(0,-1);pa(1);for(const k of[1.35,-1.35]){const x=J.x+Math.sin(J.ry)*k,z=J.z+Math.cos(J.ry)*k;if(Math.abs(x-c.x)<c.hx+.55&&Math.abs(z-c.z)<c.hz+.55)en++}}return[en,J.v,J.z-c.z-c.hz]");ve('choca y no atraviesa la casa',r[0]==0 and abs(r[1])<4,r)
    r=E("const J=manejo;zs=[];J.x=0;J.z=20;J.ry=PI;J.v=9;const z=zombi(0,8,'cam');jy(0,-1);let n=0;while(z.muerto==null&&n++<60)pa(1);return[z.muerto!=null,J.v,n/30]");ve('atropella al zombi',r[0],r)
    r=E("const J=manejo;zs=[];let mal=0,ymx=0,t=0;const A=[[-150,60],[-260,70],[-200,-90],[-90,-110],[60,-110],[120,-90],[-60,120]];const o=[];for(const[x,z]of A){J.x=x;J.z=z;J.y=E0.mundo.piso(x,z);J.pi=J.ro=0;J.v=0;for(let i=0;i<150;i++){jy(Math.sin(i*.05+x),-1);pa(1);const h=E0.mundo.piso(J.x,J.z);if(Math.abs(J.y-h)>1.1||!isFinite(J.y))mal++;ymx=Math.max(ymx,J.y);const e=G.eye,q=pisoMapa(E0,e[0],e[2],e[1]);if(e[1]<q+.1)t++}o.push(+hyp(J.x-x,J.z-z).toFixed(0))}return[mal,ymx,t,o]");ve('monte y lomas: ni se hunde ni la cámara entra al suelo',r[0]==0 and r[2]<6,r)
    r=E("const J=manejo;jy(0,0);J.v=0;J.x=-150;J.z=-20;J.ry=1.4;J.y=E0.mundo.piso(J.x,J.z);pa(20);bajaJeep();const d=hyp(P1.x-J.x,P1.z-J.z),h=Math.abs(P1.base-E0.mundo.piso(P1.x,P1.z));joy.y=-1;ter.a=0;const x=P1.x,z=P1.z;let hu=0;pa(120,()=>{hu=Math.max(hu,Math.abs(P1.base+P1.y-E0.mundo.piso(P1.x,P1.z)))});jy(0,0);return[!manejo,d,h,hyp(P1.x-x,P1.z-z),hu,E0.salida.x]");ve('se baja y camina por la loma',r[0] and r[1]<4.5 and r[3]>8 and r[4]<.5,[round(x,2) if not isinstance(x,bool) else x for x in r])
    r=E("P1.x=E0.jeep.x+1.5;P1.z=E0.jeep.z+1;subeJeep();const J=manejo;zs=[];J.ry=-PI/2;let t=0;while(!trans&&t<1500){ruta1(1);pa(1);t++}await esp();const v=!$('vent').hidden;$('vent').hidden=true;return[t/30,modo,!!manejo,manejo&&manejo.z,v]");ve('regresa manejando al campamento',r[1]=='campo' and r[2],r)
    r=E("const J=manejo;zs=[];let t=0;while(J.z>14&&t<700){haciaPt(0,8,.7);pa(1);t++}jy(0,1);pa(40);jy(0,0);pa(20);bajaJeep();return[t/30,J.x,J.z,!manejo]");ve('entra por el portón',r[2]<=14.5 and r[3],r)
    r=E("salir(1);await esp();await new Promise(r=>setTimeout(r,50));const J=ponJeep(E0,1.8,52,PI);P1.x=J.x+1.6;P1.z=J.z;subeJeep();pa(60,()=>jy(0,-1));const a=[!!J,J.v,J.y];jy(0,0);dejaJeep();finSalida(true);await esp();$('vent').hidden=true;return a");ve('también se maneja en La Autopista',r[0] and r[1]>2,r)
    b.close()
print('FALLAS:',fa+len(err),'errores',err)
