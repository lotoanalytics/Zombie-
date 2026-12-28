# Busca lo que parpadea: mira cada lugar desde muchos puntos, mueve la cámara apenas un pelo y marca lo que cambia de golpe ida y vuelta.
# uso: parpadeo_vista.py [ids separados por coma, -1 es el campamento] [carpeta para guardar las fotos]
import pathlib,sys,http.server,threading,functools,base64;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
ids=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(-1,18);sal=sys.argv[2] if len(sys.argv)>2 else None
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':800,'height':360},has_touch=True,is_mobile=True);g=c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200)
    E=lambda s:g.evaluate("async()=>{"+s+"}")
    E("""window.esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,20))};S.cam=1;S.t=.45;P1.per=null;
    const W=960,H=432,px=new Uint8Array(W*H*4),nx=W/4,ny=H/4;const foto=()=>{const o=new Float32Array(nx*ny);dibujaMundo();gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,px);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4;o[(y>>2)*nx+(x>>2)]+=(px[i]*.3+px[i+1]*.59+px[i+2]*.11)/16}return o};
    window.dibujaMundo=()=>{const E=E0;setSky(.45);E.chars.length=0;G.cielo=true;const ex=E.extra;E.extra=null;render(E,1);E.extra=ex};
    window.busca=(n,sem)=>{const R0=RNG(sem),L=E0.lim-6,o=[];for(let v=0;v<n;v++){let x,z,k=0;do{x=R0.r(-L,L);z=R0.r(-L,L)}while(k++<200&&(!libreTiro(E0,x,z,x+.01,z,1.5,1.5)||E0.col.some(c=>c.r?hyp(c.x-x,c.z-z)<c.r+.6:Math.abs(c.x-x)<c.hx+.6&&Math.abs(c.z-z)<c.hz+.6)));const a=R0.r(0,TAU),p=R0.r(.03,.35);cv.width=W;cv.height=H;P1.x=x;P1.z=z;const F=[];for(let i=0;i<5;i++){cam([x,1.7,z],.01,p+i*.00031,a+i*.0007,.94,W/H);F.push(foto())}
      let m=0,q=[];for(let i=0;i<nx*ny;i++){let s=0;for(let t=0;t<3;t++){const d=F[t+1][i]-F[t][i],e=F[t+2][i]-F[t+1][i];if(d*e<0)s=Math.max(s,Math.min(Math.abs(d),Math.abs(e)))}if(s>9){m++;if(q.length<400)q.push([i%nx,i/nx|0])}}
      if(m>6){q.sort((a,b)=>a[0]-b[0]);const c=q[q.length>>1];o.push([m,+x.toFixed(1),+z.toFixed(1),+a.toFixed(3),+p.toFixed(3),c[0]*4,H-c[1]*4])}}return o.sort((a,b)=>b[0]-a[0])};""")
    tot=0
    for i in ids:
        if i<0:E("for(const[t,x,z]of[['helipuerto',19,-8],['radio',19,-19],['generador',9,-18],['cocina',9,17],['armeria',18,17],['enfermeria',-18,-2],['taller',-19,-18]])if(!S.b.some(b=>b.t===t)&&BD[t])S.b.push({t,l:5,x,z,r:0});rehacerCampo()")
        else:E(f"if(sac){{finSalida(true);await esp();$('vent').hidden=true}}salir({i});await esp();npc.length=0;zs.length=0")
        n=E("return sac?sac.z.n:'Campamento'");r=E(f"return busca(60,{i+5})");tot+=sum(q[0] for q in r);print(n,'vistas con parpadeo:',len(r),r[:6],flush=True)
        if sal:
            for k,q in enumerate(r[:3]):
                d=E(f"cv.width=960;cv.height=432;P1.x={q[1]};P1.z={q[2]};cam([{q[1]},1.7,{q[2]}],.01,{q[4]},{q[3]},.94,960/432);dibujaMundo();return cv.toDataURL('image/jpeg',.8)");open(f'{sal}/v{i}_{k}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
    print('TOTAL',tot);b.close()
