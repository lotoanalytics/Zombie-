import pathlib;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
import sys,time
from playwright.sync_api import sync_playwright
# uso: prueba.py ancho alto  js|nombre ...
w,h=int(sys.argv[1]),int(sys.argv[2])
import http.server,threading,functools
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{sv.server_port}/index.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
    g.on('console',lambda m:print('C',m.text[:400])if m.type in('error','warning') else None);g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    g.route('**/*googleapis*',lambda r:r.abort())
    g.add_init_script("window.__raf=window.requestAnimationFrame;window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(U);t=time.time()
    try:g.wait_for_function("!!window.__f||document.getElementById('cargaT').textContent.startsWith('No')",timeout=90000,polling=200)
    except Exception as e:print(e)
    print('carga',round(time.time()-t,1))
    g.evaluate("""window.pasos=(n,dt=.033)=>{for(let i=0;i<n;i++){if(!trans)actualizar(dt);camara(dt)}};window.pinta=()=>{camara(.01);dibujar();hud();mini()};0""")
    for a in sys.argv[3:]:
        js,n=a.rsplit('|',1)
        try:
            r=g.evaluate("async()=>{"+js+";await new Promise(r=>setTimeout(r,900));pinta();return [G.draws,E0.items.reduce((a,i)=>a+(i.m?i.m.n:0),0)]}")
            g.screenshot(path=f'/tmp/{n}.png');print(n,r)
        except Exception as e:print('FALLO',n,str(e)[:500])
