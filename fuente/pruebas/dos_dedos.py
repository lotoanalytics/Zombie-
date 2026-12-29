# un dedo en la palanca y otro tocando cada botón UNA vez
import http.server,threading,functools,sys,pathlib
from playwright.sync_api import sync_playwright
D=sys.argv[1] if len(sys.argv)>1 else str(pathlib.Path(__file__).resolve().parents[2]/'publico')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    cx=b.new_context(viewport={'width':800,'height':360},has_touch=True,is_mobile=True);g=cx.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:400]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1};Element.prototype.requestFullscreen=undefined")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200)
    E=lambda s:g.evaluate("async()=>{"+s+"}")
    E("window.pa=n=>{for(let i=0;i<n;i++){actualizar(1/48);camara(1/48);if(P1.per)posePer(P1,tiempo)}};S.hTut=1;pa(60);S.cam=1;document.body.classList.add('cer');P1.x=0;P1.z=46;ter.a=PI;camp.col.length=0;pa(30);hud()");g.wait_for_timeout(1000)
    c=cx.new_cdp_session(g)
    vivos={}
    def T(t,q):
        if t=='touchEnd':
            q=q or [(i,*xy) for i,xy in vivos.items()]
            for i,_,_ in q:vivos.pop(i,None)
        else:vivos.update({i:(x,y) for i,x,y in q})
        c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in q]})
    def R(s):
        r=g.locator(s).bounding_box();return r['x']+r['width']/2,r['y']+r['height']/2
    J=(0,138,230);mal=0
    def palanca():
        T('touchStart',[(0,138,270)]);T('touchMove',[(0,138,250)]);T('touchMove',[J]);E("pa(12)")
    def toca(s):
        q=R(s);T('touchStart',[J,(1,*q)]);g.wait_for_timeout(60);T('touchEnd',[(1,*q)]);g.wait_for_timeout(80)
    def ve(n,ok,x=''):
        global mal
        print(('BIEN ' if ok else 'FALLA'),n,x);mal+=not ok
    palanca()
    for n,s,k in(('Correr','#bCor','corre'),('Rodillas','#bAga','ag'),('Acostarse','#bAco','ac'),('Apuntar','#bApu','apunta')):
        a=E(f"mando.corre=mando.auto=mando.ag=mando.ac=mando.apunta=0;return mando.{k}");toca(s);ve(n+' con la palanca apretada',E(f"return mando.{k}")==1);
    E("mando.corre=mando.auto=mando.ag=mando.ac=mando.apunta=0;botones();pa(40)")
    toca('#bCor');E("pa(30)");v=E("return P1.vel");ve('Sigue corriendo',v>5.5,round(v,1))
    E("P1.z-=30;pa(12)");toca('#bSal');m=E("let m=0,q=99;for(let i=0;i<24;i++){pa(1);m=Math.max(m,P1.y);q=Math.min(q,P1.vel)}return [m,q]");ve('Salta corriendo sin frenarse',m[0]>.7 and m[1]>5,[round(x,2) for x in m]);E("pa(30)")
    a=E("return S.eq");toca('#bArm');ve('Cambiar de arma',E("return S.eq")!=a)
    E("pa(50);P1.bal[S.eq]=3");toca('#bRec');ve('Recargar',E("return P1.rec")>0);E("pa(200)")
    T('touchEnd',[]);E("mando.corre=mando.auto=0;botones();pa(40)")
    q=R('#bCor');T('touchStart',[(0,*q)]);T('touchEnd',[]);g.wait_for_timeout(60);z=E("P1.x=0;P1.z=46;const x=P1.x,z=P1.z;pa(48);return Math.hypot(P1.x-x,P1.z-z)");ve('Tocar correr sin palanca: arranca solo',z>4,round(z,1))
    T('touchStart',[(0,*R('#bSal'))]);T('touchEnd',[]);g.wait_for_timeout(60);m=E("let m=0;for(let i=0;i<24;i++){pa(1);m=Math.max(m,P1.y)}return m");ve('Y salta corriendo solo',m>.7,round(m,2));E("pa(30)")
    T('touchStart',[(0,*q)]);T('touchEnd',[]);g.wait_for_timeout(60);E("pa(40)");ve('Otro toque lo para',E("return P1.vel")<.5)
    # corriendo solo, el otro dedo mueve la cámara, da toquecitos y dispara: nunca se debe parar ni abrir un panel
    E("P1.x=0;P1.z=46;ter.a=PI;pa(5)");T('touchStart',[(0,*q)]);T('touchEnd',[]);g.wait_for_timeout(60);E("pa(24)");a0=E("return ter.a");mn=99
    for k in range(3):
        T('touchStart',[(0,520,150)]);mn=min(mn,E("pa(4);return P1.vel"))
        for x in range(0,90,15):T('touchMove',[(0,520+x,150)]);mn=min(mn,E("pa(2);return P1.vel"))
        T('touchEnd',[]);g.wait_for_timeout(30);mn=min(mn,E("pa(6);return P1.vel"))
        T('touchStart',[(0,560,140)]);g.wait_for_timeout(40);T('touchEnd',[]);g.wait_for_timeout(30);mn=min(mn,E("P1.x=0;P1.z=40;pa(6);return P1.vel"))
    ve('Mover y tocar la cámara corriendo: no se para',mn>5.5,round(mn,1));ve('La cámara sí giró',abs(E("return ter.a")-a0)>.5);ve('Va hacia donde mira la cámara',E("pa(30);return Math.abs(angD(P1.ry,ter.a+PI))")<.15);ve('No se abre ningún panel',E("return $('panel').hidden"))
    ve('El botón de correr sigue amarillo',E("return $('bCor').classList.contains('on')"))
    palanca();T('touchEnd',[]);E("pa(30)");ve('La palanca lo apaga y el botón queda blanco',E("return P1.vel<.5&&!$('bCor').classList.contains('on')"))
    T('touchStart',[(0,*q)]);T('touchEnd',[]);g.wait_for_timeout(60);ve('Y un solo toque vuelve a correr',E("pa(24);return P1.vel")>5.5);E("candado(0);pa(30)")
    E("P1.x=0;P1.z=46;ter.a=PI;pa(5)")
    palanca();T('touchMove',[(0,142,200)]);T('touchMove',[(0,142,184)]);T('touchEnd',[]);g.wait_for_timeout(50);z=E("P1.x=0;P1.z=46;const x=P1.x,z=P1.z;pa(48);return Math.hypot(P1.x-x,P1.z-z)");ve('Subir la palanca hasta correr y soltar: sigue solo',z>4,round(z,1))
    palanca();T('touchEnd',[]);E("pa(40)");ve('Tocar la palanca y soltar lo para',E("return P1.vel")<.5)
    # junto a un edificio sale el botón y abre su panel
    r=E("const b=S.b.find(b=>b.t!=='torre'&&!b.oculto),[w,d]=huella(b);P1.x=b.x+w/2+.9;P1.z=b.z;pa(20);dibujar();return [!$('bJun').hidden,$('bJun').textContent]");ve('Botón junto al edificio',r[0],r[1])
    if r[0]:T('touchStart',[(0,*R('#bJun'))]);T('touchEnd',[]);g.wait_for_timeout(500);ve('Abre el panel',not E("return $('panel').hidden"))
    print('FALLAS:',mal);b.close()
