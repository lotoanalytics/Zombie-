# graba el juego a 24 cuadros por segundo; cada parte: nombre, preparación, cuadros, joystick
import http.server,threading,functools,sys,os
from playwright.sync_api import sync_playwright
from PIL import Image
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(__import__('pathlib').Path(__file__).resolve().parents[2]/'publico')));threading.Thread(target=sv.serve_forever,daemon=True).start()
def corre(partes,out='/tmp/s',w=800,h=360,ini=''):
    os.makedirs(out,exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=b.new_page(viewport={'width':w,'height':h});g.on('pageerror',lambda e:print('ERR',str(e)[:400]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
        g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200)
        E=lambda s:g.evaluate("async()=>{"+s+"}")
        E("window.paso1=()=>{for(let i=0;i<2;i++){actualizar(1/48);camara(1/48)}};window.fotoya=()=>{camara(.0001);dibujar();return $('gl').toDataURL('image/jpeg',.9)};for(let i=0;i<60;i++)paso1();S.look.traje=1;S.look.cuerpo=0;S.hTut=1;await visteP1();S.cam=1;equipa('rifle');P1.x=0;P1.z=46;ter.a=PI;ter.p=.17;S.t=.45;camp.col.length=0;for(let i=0;i<40;i++){paso1();posePer(P1,tiempo)}"+ini)
        import base64
        for n,pre,k,j in partes:
            E(pre+f";joy.on=1;joy.x={j[0]};joy.y={j[1]}")
            for i in range(k):
                d=E("paso1();posePer(P1,tiempo);return fotoya()");open(f'{out}/{n}{i:03d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        b.close()
def tira(n,ix,box,cols,sz,out='/tmp/s'):
    o=[Image.open(f'{out}/{n}{i:03d}.jpg').convert('RGB') for i in ix];o=[a.resize((800,360)).crop(box).resize(sz) for a in o];r=-(-len(o)//cols);c=Image.new('RGB',(cols*sz[0],r*sz[1]))
    for i,a in enumerate(o):c.paste(a,(i%cols*sz[0],i//cols*sz[1]))
    return c
