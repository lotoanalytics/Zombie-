import pathlib;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import json,time
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':800,'height':360},has_touch=True)
    g.on('pageerror',lambda e:print('ERR',str(e)[:600]));g.route('**/*googleapis*',lambda r:r.abort())
    g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    import http.server,threading,functools;sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start();g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200)
    g.evaluate("window.pasos=(n,dt=.033)=>{for(let i=0;i<n;i++){if(!trans)actualizar(dt);camara(dt)}};window.pinta=()=>{camara(.01);dibujar();hud();mini()};pasos(100);mando.fuego=1;pinta()")
    E=lambda s:g.evaluate("async()=>{"+s+"}")
    # joystick
    a=E("return [P1.x,P1.z]");g.mouse.move(120,600);g.mouse.down();g.mouse.move(120,540,steps=4);E("pasos(30);pinta()");g.screenshot(path='/tmp/j0.png');g.mouse.up();print('joystick',a,E("return [P1.x,P1.z,joy.on]"))
    # tocar edificio
    E("P1.x=-8;P1.z=-2;P1.vel=0;pasos(90);pinta()")
    q=E("return proj(-12,2,-7.5)");g.mouse.click(q[0],q[1]);print('toca',E("return [$('panel').hidden,$('pT').textContent]"))
    g.click('#pX')
    # construir torre
    g.click('[data-n=obra]');g.click('[data-c=torre]');E("pasos(60);pinta()");x0=E("return [poner.x,poner.z,poner.ok]");g.mouse.move(200,400);g.mouse.down();g.mouse.move(260,440,steps=5);g.mouse.up();print('poner',x0,E("return [poner.x,poner.z,poner.ok]"))
    E("poner.x=9;poner.z=20;revisa()");g.click('#pOk');print('torres',E("return [nivel('torre'),S.res.madera,S.b.length]"))
    # personaje
    g.click('[data-n=persona]');g.click('[data-l=cuerpo][data-v="1"]');time.sleep(1);print(E('return [P1.per.s,S.look.cuerpo]'));g.click('[data-l=camisa][data-v="1"]');g.click('#pX');print('look',E("return S.look.gorro"))
    # salida por el mapa
    g.click('[data-n=mapa]');g.click('[data-z="0"]');E("await new Promise(r=>setTimeout(r,2500))");print('zona',E("return [modo,zs.length,E0.loot.length,zona.col.length]"))
    # bot que recoge
    print('bot',E("""let t=0;while(sac&&!sac.fin&&t<9000&&sac.n<carga()){t++;const l=E0.loot.filter(l=>!l.ok&&l.k!=='x').sort((a,b)=>hyp(a.x-P1.x,a.z-P1.z)-hyp(b.x-P1.x,b.z-P1.z))[0];if(!l)break;const d=hyp(l.x-P1.x,l.z-P1.z);if(t%10===0)flujo(l.x,l.z);flT=.35;const m=d<1.5?[0,0]:d<4?[(l.x-P1.x)/d,(l.z-P1.z)/d]:dirFlujo(P1.x,P1.z);joy.x=(m[0]-m[1])*.707;joy.y=(m[0]+m[1])*.707;pasos(1);if(t%400===0&&P1.hp<60)curar()}joy.x=joy.y=0;return [t*.033,P1.hp,sac.n,JSON.stringify(sac.bot),sac.k,S.bot]"""))
    E("P1.x=-1.6;P1.z=50;pasos(3);pinta()");g.screenshot(path='/tmp/j1.png')
    if E("return !!sac&&!sac.fin"): g.click('#volver')
    E("await new Promise(r=>setTimeout(r,2500))");E("pinta()");g.screenshot(path='/tmp/j2.png');print('vuelta',E("return [modo,JSON.stringify(S.res)]"));g.click('#vX')
    print(E("""const o=[];for(let n=0;n<12;n++){P1.x=-1.6;P1.z=50;const e=hacerZona(n%4);let c=0;for(let i=0;i<e.col.length;i++)c++;o.push([n%4,e.loot.length,e.loot.filter(l=>l.k==='botiquin').length]);borrarZona()}return JSON.stringify(o)"""))
