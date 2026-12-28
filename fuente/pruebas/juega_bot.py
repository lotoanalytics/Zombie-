import pathlib;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import http.server,threading,functools,sys
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for nom,w,h in[('hor',800,360),('gra',915,412),('chi',667,375)]:
        cx=b.new_context(viewport={'width':w,'height':h},has_touch=True);g=cx.new_page()
        g.on('pageerror',lambda e:print('ERR',str(e)[:600]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
        g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200)
        g.evaluate("window.pasos=(n,dt=.033)=>{for(let i=0;i<n;i++){if(!trans)actualizar(dt);camara(dt);if(P1.per)posePer(P1,tiempo)}};window.pinta=()=>{camara(.01);dibujar();hud();mini()};pasos(100);S.look.traje=1;S.look.cuerpo=0;visteP1();S.hTut=1;pinta()")
        E=lambda s:g.evaluate("async()=>{"+s+"}")
        print('==',nom,E("return [S.eq,Object.keys(W)]"))
        g.click('#bCam');E("pasos(80);pinta()");g.wait_for_timeout(900);E("pinta()");g.screenshot(path=f'/tmp/{nom}1.png')
        E("S.horda=2;empezarHorda();P1.x=0;P1.z=18;ter.a=PI;P1.hp=9999;const c=[...zs];0");E("pasos(6)")
        print('solo dispara?',E("const b=P1.bal[S.eq];const z=zs[0];z.x=P1.x;z.z=P1.z+7;pasos(25);return [b,P1.bal[S.eq]]"))
        E("P1.hp=120;pinta()");g.screenshot(path=f'/tmp/{nom}2.png')
        print('encima',E("""const V=[...document.querySelectorAll('button,#mision,#mapa,#vid,#arriba>*')].filter(e=>e.offsetParent!==null||getComputedStyle(e).position==='fixed').map(e=>[e.id||e.textContent.trim().slice(0,12),e.getBoundingClientRect(),e]).filter(a=>a[1].width>3&&getComputedStyle(a[2]).display!=='none');const o=[];for(let i=0;i<V.length;i++)for(let j=i+1;j<V.length;j++){const[a,A,x]=V[i],[c,B,y]=V[j];if(x.contains(y)||y.contains(x))continue;const u=Math.min(A.right,B.right)-Math.max(A.left,B.left),v=Math.min(A.bottom,B.bottom)-Math.max(A.top,B.top);if(u>4&&v>4)o.push(a+'/'+c+' '+(u|0)+'x'+(v|0))}for(const[a,A]of V)if(A.left<-1||A.top<-1||A.right>innerWidth+1||A.bottom>innerHeight+1)o.push('FUERA '+a);return o"""))
        c=cx.new_cdp_session(g)
        def T(t,q):c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in q]})
        R=lambda s:(lambda r:(r['x']+r['width']/2,r['y']+r['height']/2))(g.locator(s).bounding_box())
        f=R('#bFue');E("P1.hp=9999");T('touchStart',[(0,*f)]);E("pasos(30)");print('dispara',E("return [mando.fuego,P1.bal[S.eq],P1.apunta]"))
        T('touchMove',[(0,f[0]-40,f[1])]);print('gira al disparar',E("return ter.a-PI"));
        E("const z=zs.find(z=>z.muerto==null);z.x=P1.x-Math.sin(ter.a)*6;z.z=P1.z-Math.cos(ter.a)*6;pasos(3);P1.hp=9999;pinta()");g.screenshot(path=f'/tmp/{nom}3.png');T('touchEnd',[]);print('suelta',E("const b=P1.bal[S.eq];pasos(20);return [mando.fuego,b,P1.bal[S.eq]]"))
        for s in['#bCor','#bApu','#bAga','#bAco','#bSal']:
            g.tap(s);print(s,E("pasos(12);return [mando,+P1.y.toFixed(2),+P1.ag.toFixed(2),+P1.ac.toFixed(2)]"))
            if s in('#bApu','#bAga','#bAco'):E("pinta()");g.screenshot(path=f'/tmp/{nom}{s[1:]}.png')
        g.tap('#bSal');print('salta',E("let m=0;for(let i=0;i<30;i++){pasos(1);m=Math.max(m,P1.y)}return [m,P1.y]"))
        for i in range(3):g.tap('#bArm');print('arma',E("pasos(3);return S.eq"))
        T('touchStart',[(0,90,h-90)]);T('touchMove',[(0,90,h-120)]);T('touchMove',[(0,90,h-150)]);print('camina',E("const x=P1.x,z=P1.z;pasos(30);return [hyp(P1.x-x,P1.z-z)/.99,getComputedStyle($('joy')).backgroundColor]"));g.tap('#bCor') if 0 else E("correr();const x=P1.x,z=P1.z;pasos(30);window.q=hyp(P1.x-x,P1.z-z)/.99;pinta()");print('corre',E("return q"));g.screenshot(path=f'/tmp/{nom}4.png');T('touchEnd',[])
        print('punteria',E("mando.corre=mando.auto=mando.apunta=mando.ag=mando.ac=0;equipa('rifle');P1.bal.rifle=30;P1.y=0;P1.x=0;P1.z=10;P1.vel=0;ter.a=PI;ter.p=.05;pasos(30);const z=zs.find(z=>z.muerto==null);z.hp=z.max=80;const t=[];for(let i=0;i<60&&z.muerto==null;i++){const e=G.eye,f=G.fw,k=(16-e[2])/f[2];z.x=e[0]+f[0]*k;z.z=16;P1.hp=9999;mando.fuego=1;pasos(1)}mando.fuego=0;return [z.muerto!=null,30-P1.bal.rifle,z.hp|0]"))
        g.click('#bCam');E("P1.hp=100;pasos(60);equipa('mira');pasos(10);pinta()");print('arriba',E("const b=P1.bal.mira;const z=zs.find(z=>z.muerto==null);z.x=P1.x+4;z.z=P1.z;pasos(20);const c=P1.bal.mira;mando.fuego=1;z.x=P1.x+4;z.z=P1.z;pasos(20);mando.fuego=0;return [b,c,P1.bal.mira]"));E("pinta()");g.screenshot(path=f'/tmp/{nom}5.png')
        E("hordaOn=null;zs.length=0;pasos(3);abrirEquipo()");g.wait_for_timeout(300);g.screenshot(path=f'/tmp/{nom}6.png')
        cx.close()
