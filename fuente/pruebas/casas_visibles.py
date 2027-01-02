"""Entra a TODAS las casas de todos los lugares y mira la pantalla de verdad: la casa tiene que estar dibujada y el personaje verse.
Compara el cuadro del juego contra el mismo cuadro con todas las casas puestas a la fuerza."""
import http.server,threading,functools,os,sys
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.environ.get('SITIO') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
JS="""async(z)=>{const esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,10))};await esp();if(sac){finSalida(true);await esp()}S.cam=1;S.m=0;salir(z);await esp();$('vent').hidden=true;S.t=.42;setSky(.42);zs=[];npc=[];if(sac)sac.cd=1e9;
 const W=cv.width,Hh=cv.height,lee=()=>{G.clave='';G.cielo=1;dibujar();const b=new Uint8Array(W*Hh*4);gl.readPixels(0,0,W,Hh,gl.RGBA,gl.UNSIGNED_BYTE,b);return b},dif=(a,b)=>{let n=0;for(let i=0;i<a.length;i+=16)if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>36)n++;return n/(a.length/16)};
 const r=RNG(5+z),falta=[],solo=[],I=E0.items;let n=0;const par=I.filter(o=>o.d1&&!o.afu);
 for(const H of E0.casas||[])for(let k=0;k<3;k++){let a,b;if(k===2){a=(r()<.5?-1:1)*(H.w/2+1.2);b=r.r(-.3,.3)*H.d}else{a=r.r(-H.w/2+.7,H.w/2-.7);b=r.r(-H.d/2+.7,H.d/2-.7)}
  P1.x=H.x+a*H.cs+b*H.sn;P1.z=H.z-a*H.sn+b*H.cs;P1.y=0;P1.base=0;for(let q=0;q<9;q++)choca(E0,P1,P1.r);P1.base=P1.bv=pisoDe(E0,P1);if(tapado(E0,P1.x,P1.z,P1.base))continue;P1.dentro=!!casaDe(E0,P1);ter.bs=P1.base;ter.a=r()*TAU;ter.p=.13;ter.t=tiempo;P1.ry=P1.r0=ter.a+PI;P1.vel=0;for(let q=0;q<45;q++)camara(1/30);P1._d=G.dist;posePer(P1,tiempo);n++;
  const A=lee(),g=par.map(o=>[o,o.d0,o.d1,o.hide]);for(const o of par){const c=o.m.c,d=hyp(c[0]-G.eye[0],c[2]-G.eye[2]);if(d>30)continue;if(o.d0)o.hide=true;else o.d1=undefined}const B=lee();for(const[o,x,y,h]of g){o.d0=x;o.d1=y;o.hide=h}
  const f=dif(A,B);if(f>.02)falta.push([+P1.x.toFixed(1),+P1.z.toFixed(1),+(f*100).toFixed(0)+'%']);
  const T=P1.esc,k0=P1.kb,ch=P1.per;P1.per=null;const C=lee();P1.per=ch;const v=dif(A,C);if(v<.004)solo.push([+P1.x.toFixed(1),+P1.z.toFixed(1),+ter.a.toFixed(2),+G.dist.toFixed(2)])}
 return[ZONAS[z].n,n,falta.length,solo.length,falta.slice(0,4),solo.slice(0,6)]}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':400,'height':180});g.on('pageerror',lambda e:print('ERR',str(e)[:500],flush=True));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1};const gc=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,o){return gc.call(this,t,Object.assign({},o,{preserveDrawingBuffer:true}))}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);T=[0,0,0]
    for i in ([int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(18)):
        r=g.evaluate("(z)=>("+JS+")(z)",i);print(r,flush=True)
        for k in range(3):T[k]+=r[1+k]
    print('PARADAS:',T[0],' CASAS QUE DESAPARECEN:',T[1],' SIN VER AL PERSONAJE:',T[2]);b.close()
