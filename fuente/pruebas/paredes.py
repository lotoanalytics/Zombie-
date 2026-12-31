"""Empuja al jugador en diagonal contra las paredes de todos los edificios: debe resbalar, no quedarse corriendo en el sitio."""
import http.server,threading,functools,os,sys
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
JS="""async(i)=>{const esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,10))};await esp();if(sac){finSalida(true);await esp();$('vent').hidden=true}S.cam=1;S.m=0;if(i>=0){salir(i);await esp()}zs.length=0;npc.length=0;$('vent').hidden=true;
 const r=RNG(5+i),mal=[];let n=0;const mu=E0.col.filter(c=>c.alto&&!c.r&&!c.casa&&Math.max(c.hx,c.hz)>2.5&&Math.max(Math.abs(c.x),Math.abs(c.z))<E0.lim-6);
 for(let k=0;k<160&&mu.length;k++){const c=mu[Math.floor(r()*mu.length)],q=r()<.5,s=r()<.5?-1:1,L=q?c.hz:c.hx;if(L<2.5)continue;const t=r.r(-.4,.4)*L,nx=q?s:0,nz=q?0:s,X=c.x+(q?s*(c.hx+1.6):t),Z=c.z+(q?t:s*(c.hz+1.6));const pon=()=>{P1.x=X;P1.z=Z;P1.y=0;P1.base=P1.bv=pisoDe(E0,P1)};pon();if(P1.base>.6||tapado(E0,X,Z,P1.base)||estorba(E0,X,Z,P1.base))continue;const e={x:X,z:Z,y:0,base:P1.base};choca(E0,e,P1.r);if(hyp(e.x-X,e.z-Z)>.01)continue;
  const paso=(a,b,m)=>{for(let j=0;j<m;j++){mover(P1,a*4.6,b*4.6,1/60);P1.base=pisoDe(E0,P1)}};paso(-nx,-nz,45);const x0=P1.x,z0=P1.z;let me=0;for(const lado of[1,-1]){P1.x=x0;P1.z=z0;const g=.70;paso(-nx*Math.sin(g)+(q?0:lado)*Math.cos(g),-nz*Math.sin(g)+(q?lado:0)*Math.cos(g),40);me=Math.max(me,hyp(P1.x-x0,P1.z-z0))}n++;if(me<1)mal.push([+x0.toFixed(1),+z0.toFixed(1),+me.toFixed(2)])}
 return[i<0?'Campamento':ZONAS[i].n,n,mal]}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':800,'height':360});g.on('pageerror',lambda e:print('ERR',str(e)[:500],flush=True));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);n=m=0
    for i in ([int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(-1,18)):
        r=g.evaluate("(i)=>("+JS+")(i)",i);print(r,flush=True);n+=r[1];m+=len(r[2])
    print('PAREDES:',n,' FALLAS:',m);b.close()
