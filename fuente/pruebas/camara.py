"""Da vueltas a la cámara en todos los lugares, dentro y fuera de las casas, y busca si el lente queda metido en una pared o se sale de la casa."""
import http.server,threading,functools,os,sys
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
JS="""async(i)=>{const esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,10))};await esp();if(sac){finSalida(true);await esp();$('vent').hidden=true}S.cam=1;S.m=0;if(i>=0){salir(i);await esp()}zs.length=0;npc.length=0;if(sac)sac.cd=1e9;$('vent').hidden=true;
 const r=RNG(31+i),mal=[];let n=0,pared=0,fuera=0,cerca_=0;const pts=[];
 for(const H of E0.casas||[])for(let k=0;k<4;k++)for(let p=0;p<H.p;p++){const a=r.r(-H.w/2+.7,H.w/2-.7),b=r.r(-H.d/2+.7,H.d/2-.7);pts.push([H.x+a*H.cs+b*H.sn,H.z-a*H.sn+b*H.cs,p*HC,H])}
 const mu=E0.col.filter(c=>c.alto&&!c.r);for(let k=0;k<120&&mu.length;k++){const c=mu[Math.floor(r()*mu.length)],s=r()<.5?-1:1,q=r()<.5;pts.push([q?c.x+s*(c.hx+.45):c.x+r.r(-c.hx,c.hx),q?c.z+r.r(-c.hz,c.hz):c.z+s*(c.hz+.45),0,null])}
 for(const[x,z,y,H]of pts){const e={x,z,y:0,base:y};for(let k=0;k<4;k++)choca(E0,e,P1.r);if(Math.max(Math.abs(e.x),Math.abs(e.z))>E0.lim)continue;const t={x:e.x,z:e.z};choca(E0,Object.assign(t,{y:0,base:y}),P1.r);if(hyp(t.x-e.x,t.z-e.z)>.01)continue;P1.x=e.x;P1.z=e.z;P1.y=0;P1.base=y;P1.base=P1.bv=pisoDe(E0,P1);const q=casaDe(E0,P1);if(H&&(!q||q[0]!==H))continue;if(rejilla(E0).camo.some(c=>!c.off&&(c.r?hyp(P1.x-c.x,P1.z-c.z)<c.r:Math.abs(P1.x-c.x)<c.hx+.2&&Math.abs(P1.z-c.z)<c.hz+.2&&(c.y1==null||P1.base+1.5>c.y0&&P1.base+1.5<c.y1))))continue;ter.bs=P1.base;
  let a=r()*TAU;for(let k=0;k<26;k++){a+=.26;ter.a=a;ter.p=[.13,.5,-.25,.9][k>>3];ter.t=tiempo;camara(1/30);if(k<8)continue;n++;const g=G.eye;if(G.dist<.5)cerca_++;let m='';
   for(const c of rejilla(E0).camo){if(c.off)continue;if(c.r?hyp(g[0]-c.x,g[2]-c.z)<c.r:Math.abs(g[0]-c.x)<c.hx+.02&&Math.abs(g[2]-c.z)<c.hz+.02&&(c.y1==null||g[1]>c.y0&&g[1]<c.y1)){m='pared';pared++;break}}
   /* parado en el hueco de la puerta el lente sí puede quedar del otro lado */if(!m&&q&&Math.abs(q[1])<q[0].w/2-.45&&Math.abs(q[2])<q[0].d/2-.45){const[u,v]=enCasa(q[0],g[0],g[2]);if(Math.abs(u)>q[0].w/2-.1||Math.abs(v)>q[0].d/2-.1||g[1]>q[0].p*HC-.05||g[1]<.05){m='fuera';fuera++}}
   if(m&&mal.length<6)mal.push([m,+P1.x.toFixed(1),+P1.z.toFixed(1),+P1.base.toFixed(1),+a.toFixed(2),k,+G.dist.toFixed(2)])}}
 return[i<0?'Campamento':ZONAS[i].n,n,pared,fuera,Math.round(cerca_/n*100)+'% pegada',mal]}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':800,'height':360});g.on('pageerror',lambda e:print('ERR',str(e)[:500],flush=True));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);n=m=0
    for i in ([int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(-1,18)):
        r=g.evaluate("(i)=>("+JS+")(i)",i);print(r,flush=True);n+=r[1];m+=r[2]+r[3]
    print('MIRADAS:',n,' FALLOS:',m);b.close()
