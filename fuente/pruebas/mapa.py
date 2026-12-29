# El mapa del mundo: abrir, arrastrar, acercar con dos dedos, tocar un lugar, alejar hasta el país, abrirlo en la calle y viajar.
import pathlib,sys;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import http.server,threading,functools
fa=0
def ve(n,ok,x=''):
    global fa;fa+=not ok;print('BIEN ' if ok else 'FALLA',n,x)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_context(viewport={'width':914,'height':411},has_touch=True,is_mobile=True,device_scale_factor=1.6).new_page();err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort())
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start()
    g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!document.getElementById('cargando')",timeout=120000,polling=500);g.evaluate("()=>{S.cam=1;S.m=0}");g.wait_for_timeout(500)
    c=g.context.new_cdp_session(g);T=lambda t,ps:c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in ps]});n=[0]
    def foto():
        n[0]+=1
        if len(sys.argv)>1:g.screenshot(path=f'{sys.argv[1]}{n[0]}.png')
    def toca(x,y):T('touchStart',[(1,x,y)]);T('touchEnd',[]);g.wait_for_timeout(700)
    def bot(s):q=g.locator(s).bounding_box();toca(q['x']+q['width']/2,q['y']+q['height']/2)
    M=lambda:g.evaluate("[mapa.on,mapa.solo?1:0,mapa.x,mapa.z,mapa.k,mapa.sel,mapa.w]")
    bot('[data-n=mapa]');g.wait_for_timeout(900);m=M();foto();ve('se abre al lado de la lista',m[0]==1 and m[1]==0 and m[6]>400,m)
    T('touchStart',[(1,200,200),(2,260,200)]);[T('touchMove',[(1,200-i*8,200),(2,260+i*8,200)]) or g.wait_for_timeout(40) for i in range(1,11)];T('touchEnd',[]);g.wait_for_timeout(600);k=M();foto();ve('dos dedos acercan',k[4]>m[4]*2.2,k)
    T('touchStart',[(1,200,200)]);[T('touchMove',[(1,200+i*12,200+i*4)]) or g.wait_for_timeout(30) for i in range(1,9)];T('touchEnd',[]);g.wait_for_timeout(500);r=M();ve('un dedo lo arrastra',r[2]<k[2]-60,r)
    g.evaluate("()=>{mapa.tk=.35;mapa.tx=760;mapa.tz=800;acota()}");g.wait_for_timeout(900);q=g.evaluate("(()=>{const t=mapa.toca.find(t=>ZONAS[t[2]].id==='hospital');return[t[0],t[1]]})()");toca(*q);foto();ve('tocar un lugar lo señala en la lista',g.evaluate("ZONAS[mapa.sel]?.id==='hospital'&&!!document.querySelector('.zonas .mira')"))
    for _ in range(7):bot('#mMen')
    g.wait_for_timeout(700);r=M();foto();ve('alejado se ve el país',r[4]<.06,r)
    bot('#mYo');g.wait_for_timeout(500);ve('el botón de ubicación regresa',M()[4]>.1);bot('#pX');ve('se cierra con la lista',M()[0]==0)
    g.evaluate("()=>{salir(0,1)}");g.wait_for_function("!trans&&!!E0.mundo",timeout=60000,polling=200);g.wait_for_timeout(1500);g.evaluate("()=>{zs=[];sac.cd=1e9}");foto();ve('botón de mapa al lado de la cámara',g.evaluate("(()=>{const a=bMap.getBoundingClientRect(),b=bCam.getBoundingClientRect();return a.width>30&&a.right<=b.left+1&&b.left-a.right<12})()"))
    bot('#bMap');g.wait_for_timeout(700);r=M();foto();ve('abre en grande y el jugador se ve completo',r[1]==1 and r[6]>900 and g.evaluate("(()=>{const y=yoMapa(),[u,v]=pM(y.x,y.z);return Math.min(u,v,mapa.w-u,mapa.h-v)})()")>40,r)
    q=g.evaluate("(()=>{mapa.tk=.3;mapa.tx=700;mapa.tz=800;acota();return 1})()");g.wait_for_timeout(900);q=g.evaluate("(()=>{const t=mapa.toca.find(t=>ZONAS[t[2]].id==='autopista');return[t[0],t[1]]})()");toca(*q);foto();ve('ficha con distancia',g.evaluate("mFicha.textContent"),g.evaluate("mFicha.textContent"));bot('#mX');ve('se cierra con la equis',M()[0]==0)
    g.evaluate("()=>{dejaJeep();finSalida(true)}");g.wait_for_function("!trans&&modo==='campo'",timeout=60000,polling=200);g.evaluate("()=>{$('vent').hidden=true}");bot('[data-n=mapa]');g.locator('.zonas button').first.scroll_into_view_if_needed();bot('.zonas button >> nth=0');g.wait_for_timeout(1500);ve('viajar desde la lista sigue igual',g.evaluate("!!sac&&sac.i===0&&!mapa.on"))
    b.close()
print('FALLAS:',fa+len(err),'errores',err)
