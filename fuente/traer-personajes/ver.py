import http.server,threading,functools,sys,time,json
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def abre(fn,w=700,h=1100):
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/domino-del-barrio-/publico'));threading.Thread(target=sv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=b.new_page(viewport={'width':w,'height':h});g.on('pageerror',lambda e:print('ERR',str(e)[:300]))
        g.add_init_script("window.__prueba=1");g.goto(f'http://localhost:{sv.server_port}/')
        g.wait_for_function('()=>!!window.__listo',timeout=120000);time.sleep(1);fn(g);b.close()
