"""Saca el plano de cada lugar visto desde arriba con la misma cuadrícula (A-J, 1-10) que sale en el mapita del juego."""
import sys,base64,http.server,threading,functools,os,io
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
sal=sys.argv[1];os.makedirs(sal,exist_ok=True);import subprocess
fn=[f for f in subprocess.run(['fc-list',':bold','file'],capture_output=True,text=True).stdout.split('\n') if 'DejaVuSans-Bold.' in f or 'LiberationSans-Bold.' in f][0].split(':')[0];F=lambda s:ImageFont.truetype(fn,s)
G=[('Ciudades del sur',[10,11,12,13]),('Ciudades del norte',[14,15,16,17]),('Zonas de peligro',[4,5,6,7,8,9])]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':1000,'height':1000});g.on('pageerror',lambda e:print('ERR',str(e)[:400]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);E=lambda s:g.evaluate("async()=>{"+s+"}")
    for t,ids in G:
        W=980;c=Image.new('RGB',(W*2,(W+20)*-(-len(ids)//2)),(24,25,21))
        for n,i in enumerate(ids):
            r=E(f"borrarZona();E0=hacerZona({i});cv.width=cv.height=1000;setSky(.5);G.cielo=false;env.fog=[.3,.3,.25];const L=E0.lim;cam([0,0,0],L*7.4,1.5700,0,.30,1);env.fogd=0;render(E0,1);const q=(x,z)=>projR(x,0,z).slice(0,2);return [ZONAS[{i}].n,$('gl').toDataURL('image/jpeg',.93),q(-L,-L),q(L,L),(E0.puntos||[]).filter(k=>k.n).map(k=>[k.n,...q(k.x,k.z)])]")
            m=Image.open(io.BytesIO(base64.b64decode(r[1].split(',')[1]))).convert('RGB').resize((1000,1000));d=ImageDraw.Draw(m,'RGBA');(x0,y0),(x1,y1)=r[2],r[3];s=(x1-x0)/10
            for k in range(11):d.line([x0+k*s,y0,x0+k*s,y1],fill=(255,255,255,120),width=1);d.line([x0,y0+k*s,x1,y0+k*s],fill=(255,255,255,120),width=1)
            for a,x,y in r[4]:
                w=d.textlength(a,font=F(14));x=min(max(x,x0+w/2),x1-w/2);d.rectangle([x-w/2-4,y-10,x+w/2+4,y+10],fill=(18,19,16,215));d.text((x,y),a,font=F(14),fill=(255,225,160),anchor='mm')
            m2=Image.new('RGB',(W,W+20),(24,25,21));k=(W-60)/(x1-x0);m=m.crop((int(x0),int(y0),int(x1),int(y1))).resize((W-60,W-60));m2.paste(m,(44,66));d=ImageDraw.Draw(m2);d.text((44,8),r[0],font=F(28),fill=(255,211,77));q=(W-60)/10
            for j in range(10):d.text((44+(j+.5)*q,54),'ABCDEFGHIJ'[j],font=F(20),fill='white',anchor='mm');d.text((22,66+(j+.5)*q),str(j+1),font=F(20),fill='white',anchor='mm')
            c.paste(m2,(n%2*W,n//2*(W+20)))
        c.save(f'{sal}/{t}.jpg',quality=88)
    b.close()
