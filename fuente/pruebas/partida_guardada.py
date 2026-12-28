"""Una partida vieja (de antes de la historia) tiene que abrir igual, con sus edificios y recursos."""
import json,http.server,threading,functools,os
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
V={"v":1,"res":{"comida":333,"agua":222,"madera":111,"metal":99,"monedas":77},"b":[{"t":"comando","l":2,"x":-12,"z":-11.5,"r":0},{"t":"torre","l":1,"x":15,"z":15,"r":0}],"muro":2,"look":{"cuerpo":1,"piel":2,"pelo":0,"pcol":0,"ropa":0,"pant":0,"gorro":1,"gorC":"#a23a2c","chaleco":1,"mochila":1,"barba":0,"gafas":0,"masc":0,"traje":0},"w":{"pistola":1,"rifle":3,"mira":1},"eq":"rifle","up":{"vida":2,"mochila":1,"bota":1},"bot":2,"gr":2,"gente":3,"horda":4,"q":6,"t":.4,"st":{"z":50,"s":4,"lo":200,"d":0},"snd":1,"zoom":1,"cal":1,"cam":1,"ts":4102444800000}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':800,'height':360});g.on('console',lambda m:print('ERR',m.text[:500]) if m.type=='error' and 'ERR_' not in m.text else None);g.on('pageerror',lambda e:print('ERR',str(e)[:400]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1};localStorage.setItem('calle-zombi-rd-1',%s)"%json.dumps(json.dumps(V)))
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);r=g.evaluate("()=>[S.res.monedas,S.b.length,S.muro,S.horda,S.w.rifle,niv(),S.libre,S.m,document.getElementById('mision').textContent]");print(r,'FALLAS:',0 if r[:8]==[77,2,2,4,3,1,1,0] else 1);b.close()
