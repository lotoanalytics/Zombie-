"""Saca del juego la postura exacta de cada personaje con cada arma (matrices de los huesos y del arma)."""
import http.server,threading,functools,json
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/juego/pub'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':300,'height':300});g.route('**/*googleapis*',lambda r:r.abort());g.on('pageerror',lambda e:print('ERR',e))
    g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}");g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function('!!window.__f',timeout=90000,polling=200)
    r=g.evaluate("""async()=>{const o={};for(const s of[0,1])for(const a of['pistola','rifle']){S.look.cuerpo=s;S.look.traje=0;await visteP1();const c={per:P1.per,x:0,y:0,z:0,ry:0,vel:0,fase:0,apunta:1,ap:1,arma:a,esc:1/1.2};posePer(c,0);const B=new MB();arma(B,a);const v=[];for(let i=0;i<B.v.length;i+=13)v.push(B.v[i],B.v[i+1],B.v[i+2]);o[(s?'m':'h')+'_'+a]={kb:[...c.kb],wm:[...c.wm],arma:v}}return o}""")
    json.dump(r,open('posturas.json','w'));print({k:len(v['arma'])//9 for k,v in r.items()});b.close()
