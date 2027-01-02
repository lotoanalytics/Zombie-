"""Mira y sonidos: toca el botón de la mira con el dedo y mide cuánto tarda el punto en llegar al enemigo, cuántos tiros pegan, que el dedo mande y que los sonidos carguen."""
import pathlib,http.server,threading,functools;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
F=0
def ok(c,t):
    global F
    if not c:F+=1
    print('bien ' if c else 'FALLA',t)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    g=b.new_page(viewport={'width':800,'height':360},has_touch=True);g.on('pageerror',lambda e:ok(0,'error '+str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort())
    g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start();g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200)
    E=lambda s:g.evaluate("async()=>{"+s+"}")
    E("window.pa=(n,dt=1/30)=>{for(let i=0;i<n;i++){actualizar(dt);camara(dt);if(P1.per)posePer(P1,tiempo);const l=zs.filter(z=>!z.animal);poseGente(l,tiempo)}};for(const k in W)S.w[k]=1;S.cam=1;P1.hp=9e9;for(const n of npc)n.x=55;window.ponZ=(d,a)=>{zs=[];P1.x=0;P1.z=22;P1.y=0;ter.a=0;ter.p=.1;ter.z=1;mando.apunta=mando.fuego=0;iman=null;botones();pa(12);const z=zombi(P1.x+Math.sin(PI+a)*d,P1.z+Math.cos(PI+a)*d,'cam');z.v=0;z.hp=z.max=1e6;z.d=0;z.ry=0;pa(6);window.obje=z};pa(30);dibujar();hud()")
    q=g.evaluate("()=>{const r=$('bApu').getBoundingClientRect(),f=$('bFue').getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2,f.x+f.width/2,f.y+f.height/2]}");c=g.context.new_cdp_session(g)
    T=lambda t,p:c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in p]})
    T('touchStart',[(0,q[0],q[1])]);T('touchEnd',[]);g.wait_for_function("SB&&sonM>0",timeout=20000,polling=200);r=E("return[SB.duration,sonM,Object.keys(SONES).filter(k=>SONES[k].some(q=>sonM+q[0]+q[1]>SB.duration+.05))]");ok(not r[2],f'sonidos cargados: {r[0]:.1f} s, marca en {r[1]:.3f} s')
    # cada sonido empieza donde debe: energía al principio y silencio justo antes
    r=E("const d=SB.getChannelData(0),R0=SB.sampleRate,m=(a,b)=>{let v=0;for(let i=a*R0|0;i<b*R0;i++)v=Math.max(v,Math.abs(d[i]||0));return v};const malos=[];for(const k in SONES)for(const[a,l]of SONES[k]){if(m(sonM+a-.03,sonM+a-.008)>.08||m(sonM+a,sonM+a+l)<.1)malos.push(k)}return malos");ok(not r,f'cada sonido en su sitio {r}')
    for k in['pistola','sub','escopeta','rifle','mira','fran']:
        d={'pistola':12,'sub':13,'escopeta':8,'rifle':20,'mira':26,'fran':30}[k];E(f"mando.apunta=0;equipa('{k}');pa(30)")
        for a in(.12,.28 if k=='fran' else -.28):
            E(f"ponZ({d},{a})");e0=E("return errMira(obje)[0]");T('touchStart',[(0,q[0],q[1])]);T('touchEnd',[])
            n=E("let n=0;while(n<30){pa(1);n++;const e=errMira(obje);if(Math.hypot(e[0],e[1])<.012)break}return n");o=E("pa(3);return[!!P1.obj&&P1.obj===obje,porLente()]")
            ok(n<=8 and o[0],f'{k} a {d} m, corrido {abs(a)*57:.0f} grados: llega en {n/30:.2f} s, punto rojo={o[0]}, lente={o[1]}')
            if abs(a)>.2:
                r=E("const h0=obje.hp,b0=P1.bal[S.eq];let g=0,u=obje.hp;mando.fuego=1;for(let i=0;i<60;i++){pa(1);if(obje.hp<u){g++;u=obje.hp}}mando.fuego=0;return[b0-P1.bal[S.eq],g]");ok(r[1]>=r[0]*.75 and r[0]>0,f'   {k}: {r[0]} tiros, pegaron {r[1]}')
    E("equipa('mira');pa(30);ponZ(18,.9);apuntar()");a0=E("return ter.a");E("pa(10)");ok(abs(E("return ter.a")-a0)<.01,'sin nadie delante la cámara no se mueve sola')
    E("ponZ(18,.1);apuntar();pa(12)");T('touchStart',[(1,600,120)]);[T('touchMove',[(1,600+i*14,120)]) for i in range(1,9)];E("pa(6)");e=abs(E("return errMira(obje)[0]"));T('touchEnd',[]);ok(e>.10,f'el dedo manda: se suelta del enemigo ({e*57:.0f} grados)')
    E("ponZ(18,.1);E0.col.length;const z=obje;z.x=P1.x-3;mando.apunta=0;apuntar();pa(12);for(let i=0;i<60;i++){z.x+=.055;pa(1)}");e=abs(E("return errMira(obje)[0]"));ok(e<.05,f'sigue al que camina de lado (error {e*57:.1f} grados)')
    r=E("equipa('fran');pa(25);const v=[G.fov];ponZ(25,.1);v[0]=G.fov;apuntar();for(let i=0;i<6;i++){pa(1);v.push(G.fov)}const l=!$('mir').hidden;apuntar();pa(1);return[v.map(x=>+x.toFixed(2)),l,$('mir').hidden,cama.d]");ok(r[1] and r[2] and r[3]>2,f'lente entra y sale {r}')
    r=E("const v=[];for(const k of['pistola','rifle','pistola']){equipa(k);let n=0;mando.fuego=1;const b0=P1.bal[k];while(P1.bal[k]===b0&&n<60){pa(1);n++}mando.fuego=0;v.push(+(n/30).toFixed(2));pa(10)}return[v,S.ran]");ok(max(r[0])<.8,f'de cambiar a poder disparar {r}')
    src=open(PUB+'/index.html').read();ok('createOscillator' not in src and 'ruido(' not in src and 'tono(' not in src,'no queda ningún pitido viejo')
    b.close()
print('FALLAS',F)
