# Los guardias cuidan entradas y esquinas, las rondas recorren las calles y nadie se pega de las paredes. Dibuja el recorrido si se le da un png.
import pathlib,sys;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import http.server,threading,functools
SEG=180;R=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':640,'height':300});err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort())
    g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start()
    g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200);fallas=0
    for zi in range(10,18):# en el campamento ya nadie camina: eso lo mira puestos.py
        r=g.evaluate("""async([zi,SEG])=>{const esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,20))};if(zi!=null){salir(zi);await esp()}const E=E0,l=npc.filter(n=>n.tipo==='civil'),d=l.map(n=>({g:n.g||'campo',a:!!n.arma,tr:[],cerca:0,trab:0,and:0,giro:0,n:0,max:0,q:0}));let red=null;if(zi!=null)red=redCalles(E);
          const t0=performance.now();let ms=0;for(let i=0;i<SEG*30;i++){const an=l.map(n=>[n.x,n.z,n.ry]);const q=performance.now();for(const n of l){n.g?andaCiudad(n,1/30):andaCampo(n,1/30)}ms+=performance.now()-q;
            l.forEach((n,k)=>{const o=d[k],v=hyp(n.x-an[k][0],n.z-an[k][1])*30;o.n++;o.giro=Math.max(o.giro,Math.abs(angD(an[k][2],n.ry))*30);if(v>.25)o.and++;const h=holgura(E,n.x,n.z);if(h<.9)o.cerca++;if((n.vr||0)>.8&&v<.3){o.q++;o.trab=Math.max(o.trab,o.q/30)}else o.q=0;if(i%20===0)o.tr.push([+n.x.toFixed(1),+n.z.toFixed(1)])})}
          const S=E.S?E.S.roads:[];const o={n:zi!=null?ZONAS[zi].n:'Campamento',ms:ms/(SEG*30),roads:S,lim:E.lim,cc:E.col.filter(c=>!c.off).map(c=>[c.x,c.z,c.r||c.hx,c.r||c.hz]),nod:red?red.nodos.map(n=>[n.x,n.z]):[],tra:red?red.tramos.map(t=>[t.a.x,t.a.z,t.b.x,t.b.z]):[],d};if(zi!=null){finSalida(true);await esp();$('vent').hidden=true}return o}""",[zi,SEG])
        R.append(r);T={}
        for d in r['d']:
            t=T.setdefault(d['g'],[0,0,0,0,0]);t[0]+=1;t[1]+=d['cerca']/d['n'];t[2]=max(t[2],d['trab']);t[3]+=d['and']/d['n'];t[4]=max(t[4],d['giro'])
        print(f"{r['n']}: {len(r['tra'])} tramos, {r['ms']:.2f} ms por cuadro")
        for k,t in T.items():
            mal=(t[1]/t[0]>.04 and k!='puesto') or t[2]>2.5;fallas+=mal;print(f"   {k:8s} {t[0]:2d}  pegado {100*t[1]/t[0]:4.1f}%  trabado {t[2]:.1f}s  andando {100*t[3]/t[0]:3.0f}%  giro {t[4]:.1f}{'  FALLA' if mal else ''}")
        if r['nod'] and not all(k in T for k in('puesto','esquina','ronda','pareja')):fallas+=1;print('   FALLA faltan guardias')
    b.close()
print('errores',err,'FALLAS',fallas+len(err))
if len(sys.argv)>1:
    from PIL import Image,ImageDraw
    L=R[1:];W=Image.new('RGB',(4*480,2*480));C={'puesto':(255,60,60),'esquina':(255,220,0),'ronda':(0,230,255),'pareja':(0,140,255),'calle':(215,215,215)}
    for k,c in enumerate(L):
        m=Image.new('RGB',(480,480),(45,62,38));d=ImageDraw.Draw(m);s=235/c['lim'];f=lambda x:240+x*s
        for x,z,w,h in c['roads']:d.rectangle([f(x-w/2),f(z-h/2),f(x+w/2),f(z+h/2)],fill=(90,90,88))
        for x,z,w,h in c['cc']:d.rectangle([f(x-w),f(z-h),f(x+w),f(z+h)],fill=(170,150,110))
        for o in sorted(c['d'],key=lambda o:o['a']):
            q=C[o['g']];d.line([(f(a),f(b)) for a,b in o['tr']],fill=q,width=1+(o['a']))
            if o['a']:x,z=o['tr'][-1];d.ellipse([f(x)-3,f(z)-3,f(x)+3,f(z)+3],fill=q)
        W.paste(m,(k%4*480,k//4*480))
    W.save(sys.argv[1])
