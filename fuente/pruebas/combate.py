"""Combate: corre, dispara con un toque corto y sigue corriendo. Mide cuánto tarda cada cosa contra Free Fire (video 302: 0,25 s en disparar, 0,15 s en soltar)."""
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
    # combate: corre, un toque corto de disparo, y sigue corriendo
    for k in['pistola','sub','rifle','mira','fran','escopeta']:
        for gi,nom in((0,'de frente'),(1.5,'de lado'),(3.1,'de espaldas')):
            E(f"equipa('{k}');zs=[];P1.x=0;P1.z=20;ter.a={gi};ter.p=.1;mando.auto=0;pa(25);tec.w=0;tec.a=0;tec.s=0;tec.d=0;tec['{'w' if gi==0 else 'a' if gi==1.5 else 's'}']=1;P1.x=P1.z=0;pa(20,1/60)")
            g.touchscreen.tap(q[2],q[3])
            r=E("const b0=P1.bal[S.eq],v0=P1.vel,L=[];let n=0,t=-1,s=-1,c=-1,vm=9;while(n<150){pa(1,1/60);n++;vm=Math.min(vm,P1.vel);if(t<0&&P1.bal[S.eq]<b0)t=n;if(t>0&&s<0&&P1.ap<.25)s=n;if(t>0&&c<0&&P1.vel>v0*.93)c=n;if(s>0&&c>0)break}for(const k in tec)tec[k]=0;return[v0,t/60,(s-t)/60,(c-t)/60,vm,b0-P1.bal[S.eq]].map(v=>+v.toFixed(2))")
            ok(0<r[1]<=.30 and 0<=r[2]<=.25 and r[3]<=.30 and r[5]==1,f'{k} corriendo {nom}: toque a tiro {r[1]} s, baja el arma en {r[2]} s, vuelve a correr en {r[3]} s, tiros {r[5]}')
    b.close()
print('FALLAS',F)
