# Viaje en helicóptero entre ciudades: pagar, verlo o llegar de una vez, saltarlo a medio camino, no atravesar edificios ni lomas.
import pathlib,sys;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import http.server,threading,functools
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
    E("""window.esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,20))};S.cam=1;pideHeli();for(let i=0;i<200&&!HE.m;i++)await new Promise(r=>setTimeout(r,50));
      window.vuela=async(hasta,cada)=>{let n=0,mal=0,roce=0,y1=0,fs=[],sal=0,px=null;while(vuelo&&n<9000){if(vuelo.cam){await new Promise(r=>setTimeout(r,15));if(trans||!vuelo)continue}actualizar(1/30);camara(1/30);n++;if(!vuelo)break;const h=vuelo.h,H=E0.alt;if(![h.x,h.y,h.z,h.ry,P1.x,P1.base,cama.a,G.eye[1]].every(Number.isFinite))mal++;if(fs[fs.length-1]!==vuelo.f)fs.push(vuelo.f);y1=Math.max(y1,h.y);const i=Math.floor((h.x-H.o)*4),j=Math.floor((h.z-H.o)*4);const t=Math.max(pisoMapa(E0,h.x,h.z,40),i>=0&&j>=0&&i<H.n&&j<H.n?H.C[j*H.n+i]:0);if(h.y<t-.2)roce++;if(hasta&&vuelo.f===hasta&&vuelo.t>1.5)return[fs,mal,roce]}return{s:n/30|0,fs:fs.join(),mal,roce,y1:y1|0}}""")
    r=E("salir(iZ('colonial'));await esp();$('vent').hidden=true;S.res.monedas=3;viajar(iZ('faro'));const t=$('vC').textContent;const b=!!$('vC').querySelector('[data-vu]');$('vent').hidden=true;pagaVuelo(iZ('faro'),true);return[t.includes('No te alcanza'),b,!!vuelo,S.res.monedas]");ve('sin monedas no se viaja',r==[True,False,False,3],r)
    r=E("S.res.monedas=100;viajar(iZ('faro'));const c=costoVuelo(iZ('faro'));$('vC').querySelector('[data-vu=ya]').click();await new Promise(r=>setTimeout(r,60));await esp();$('vent').hidden=true;return[E0.mundo.id,S.res.monedas===100-c,!!vuelo,hyp(P1.x-E0.ini.x,P1.z-E0.ini.z)]");ve('llegar de una vez',r[0]=='faro' and r[1] and not r[2] and r[3]<1,r)
    r=E("salir(iZ('barrio'));await esp();$('vent').hidden=true;const m=S.res.monedas;viajar(iZ('faro'));await new Promise(r=>setTimeout(r,60));await esp();return[E0.mundo.id,S.res.monedas===m]");ve('desde una zona de peligro no hay helicóptero ni cobro',r[0]=='faro' and r[1],r)
    PA=[('faro','colonial'),('colonial','trono'),('trono','chatarra'),('chatarra','puerto2'),('puerto2','ambar'),('ambar','oxido'),('oxido','cuervo'),('cuervo','faro')]
    for a,b2 in PA:
        r=E(f"if(sac.z.id!=='{a}'){{salir(iZ('{a}'));await esp()}}S.res.monedas=200;S.cam=0;pagaVuelo(iZ('{b2}'),true);await new Promise(r=>setTimeout(r,900));await esp();const q=await vuela();return[q,E0.mundo.id,hyp(P1.x-E0.ini.x,P1.z-E0.ini.z),P1.sent,S.cam,document.body.classList.contains('vue'),sac.z.id,npc.length,S.res.monedas]")
        q=r[0];ve(f'{a} → {b2}',r[1]==b2 and r[2]<1 and r[3]==0 and r[4]==0 and not r[5] and r[6]==b2 and r[7]>5 and q['mal']==0 and q['roce']==0 and r[8]<200,f"{q['s']} s, {q['fs']}, subió a {q['y1']} m, roces {q['roce']}, pagó {200-r[8]}")
    for f,a,b2 in(('sube','faro','trono'),('medio','trono','ambar'),('llega','ambar','colonial'),('baja','colonial','faro')):
        r=E(f"if(sac.z.id!=='{a}'){{salir(iZ('{a}'));await esp()}}S.cam=1;S.res.monedas=200;pagaVuelo(iZ('{b2}'),true);await new Promise(r=>setTimeout(r,900));await esp();const q=await vuela('{f}');await saltaVuelo();await esp();const x=P1.x,z=P1.z;joy.y=-1;for(let i=0;i<30;i++){{actualizar(1/30);camara(1/30)}}joy.y=0;return[E0.mundo.id,!!vuelo,P1.sent,hyp(P1.x-x,P1.z-z),E0.hdec[0].y]");ve(f'llegar ya cuando va en «{f}», y se puede caminar',r[0]==b2 and not r[1] and r[2]==0 and r[3]>.8 and abs(r[4]-.155)<.01,r)
    r=E("finSalida(true);await esp();$('vent').hidden=true;S.b.push({t:'helipuerto',x:12,z:12,r:1,l:3,n:1});rehacerCampo();const a=camp.hdec.length;dibujar();S.b.pop();rehacerCampo();return[a,camp.hdec.length,gl.getError()]");ve('el del campamento sale desde la segunda etapa',r[0]==1 and r[1]==0 and r[2]==0,r)
    b.close()
print('FALLAS:',fa+len(err),'errores',err)
