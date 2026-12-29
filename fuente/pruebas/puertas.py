# Toda puerta de ciudad y de la fortaleza tiene sus dos guardias por fuera; llegan pocos zombis, los guardias los tumban y no cuentan para el jugador. Y contra la fuente se resbala, no se corre en el sitio.
import pathlib,sys;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import http.server,threading,functools
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':640,'height':300});err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort())
    g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start()
    g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200);fallas=0
    def va(id,extra=''):g.evaluate("async([id,x])=>{while(trans)await new Promise(r=>setTimeout(r,20));if(sac){finSalida(true);while(trans)await new Promise(r=>setTimeout(r,20));}eval(x);salir(iZ(id));while(trans)await new Promise(r=>setTimeout(r,20));$('vent').hidden=true}",[id,extra])
    def ok(c,t):
        global fallas
        print('BIEN ' if c else 'FALLA',t);fallas+=not c
    for id in (['faro','colonial','puerto2','ambar','chatarra','cuervo','oxido','trono','fortaleza'] if len(sys.argv)<2 else []):
        va(id)
        r=g.evaluate("""()=>{const G=()=>[...npc.filter(n=>n.g==='puesto'),...zs.filter(z=>z.pue)],n=E0.puertas.map(q=>G().filter(n=>hyp(n.x-q.x,n.z-q.z)<q.g+7&&(n.x-q.x)*q.s+(n.z-q.z)*q.c>1.5).length),q=E0.puertas.find(q=>q.ab),m=S.res.monedas,k=S.st.z;let mx=0,v=new Set(),tot=0;
          if(sac.ciu){P1.x=q.x-q.s*9+q.c;P1.z=q.z-q.c*9-q.s;P1.base=pisoMapa(E0,P1.x,P1.z,20);for(let i=0;i<1350;i++){P1.muerto=null;P1.hp=100;actualizar(1/30);const l=zs.filter(z=>z.pu!=null);mx=Math.max(mx,l.filter(z=>z.muerto==null).length);l.forEach(z=>{if(z.muerto!=null)v.add(z)})}}
          return{n,mx,mu:v.size,mon:S.res.monedas-m,k:S.st.z-k,ciu:sac.ciu}}""")
        ok(all(x==2 for x in r['n']),f"{id}: dos guardias por fuera en cada puerta {r['n']}")
        if r['ciu']:ok(1<=r['mx']<=7 and r['mu']>=2 and not r['mon'] and not r['k'],f"{id}: hasta {r['mx']} zombis a la vez, {r['mu']} tumbados en 45 s, sin monedas ni cuenta")
    va('colonial');r=g.evaluate("""()=>{P1.x=.3;P1.z=18;P1.base=pisoMapa(E0,P1.x,P1.z,20);P1.ux=P1.uz=0;cama.y=0;mando.corre=1;let t=0,s=[];const y=cama.yaw??0;const z0=P1.z;for(let i=0;i<300;i++){const a=dirCorre?1:1;}return 1}""") if 0 else None
    r=g.evaluate("""()=>{P1.x=.2;P1.z=15;P1.base=pisoMapa(E0,P1.x,P1.z,20);let q=0,m=1e9;for(let i=0;i<240&&P1.z>0;i++){const x=P1.x,z=P1.z;mover(P1,0,-6,1/30);if(hyp(P1.x-x,P1.z-z)<.03)q++;m=Math.min(m,hyp(P1.x,P1.z-8))}return{q,m,z:P1.z,x:P1.x}}""")
    ok(r['q']<20 and r['z']<4 and r['m']>4.8,f"fuente: rodea el borde sin trabarse {r}")
    b.close()
print('errores',err,'FALLAS',fallas+len(err))
