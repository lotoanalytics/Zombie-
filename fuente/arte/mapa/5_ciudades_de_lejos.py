# Saca de cada lugar sus edificios (sitio, tamaño, alto y color del techo) para verlo de lejos desde la carretera y el helicóptero. Usa las fotos de arriba de 0_fotos_de_arriba.py (/tmp/aire).
import http.server,threading,functools,json,pathlib
from PIL import Image
from playwright.sync_api import sync_playwright
RA=pathlib.Path(__file__).resolve().parents[3]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(RA/'publico')));threading.Thread(target=sv.serve_forever,daemon=True).start()
JS="""async(i)=>{const esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,20))};salir(i);await esp();$('vent').hidden=true;const H=E0.alt,M=E0.mundo,o=[];for(const c of E0.col){if(c.r||!c.alto||c.jeep||c.y0!=null&&c.y0>1||Math.max(Math.abs(c.x),Math.abs(c.z))>M.pl+1)continue;if(Math.min(c.hx,c.hz)<.8&&Math.max(c.hx,c.hz)<20)continue;const h=[];for(let x=c.x-c.hx;x<=c.x+c.hx;x+=.5)for(let z=c.z-c.hz;z<=c.z+c.hz;z+=.5){const a=Math.floor((x-H.o)*4),b=Math.floor((z-H.o)*4);if(a>=0&&b>=0&&a<H.n&&b<H.n&&H.C[b*H.n+a]>0)h.push(H.C[b*H.n+a])}h.sort((a,b)=>a-b);o.push([c.x,c.z,c.hx*2,c.hz*2,h.length?h[h.length*.6|0]:Math.max(c.hx,c.hz)>20?4:0])}for(const c of E0.casas||[]){const g=Math.abs(c.sn)>.5;o.push([c.x,c.z,g?c.d:c.w,g?c.w:c.d,3.4*(c.p||1)])}return{id:ZONAS[i].id,lim:E0.lim,o}}"""
out={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':640,'height':360});g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);g.wait_for_timeout(500)
    for i in range(18):
        r=g.evaluate(JS,i);im=Image.open(f"/tmp/aire/{r['id']}.png").convert('RGB');L=r['lim']+8;PX=im.width/(2*L);q=[]
        for x,z,w,d,h in r['o']:
            if h<2.2:continue
            s=im.crop((int((x-w*.3+L)*PX),int((z-d*.3+L)*PX),int((x+w*.3+L)*PX)+1,int((z+d*.3+L)*PX)+1)).resize((1,1),4).getpixel((0,0)) if max(w,d)<60 else (150,140,120)
            q+=[round(x),round(z),round(w),round(d),round(h*2),(s[0]>>4)*256+(s[1]>>4)*16+(s[2]>>4)]
        out[r['id']]=q;print(r['id'],len(q)//6)
    b.close()
(RA/'fuente/juego/3h-ciudades.js').write_text('/* edificios de cada lugar vistos de lejos: x, z, ancho, fondo, alto x2, color. Lo escribe fuente/arte/mapa/5_ciudades_de_lejos.py */\nconst SDCIU='+json.dumps(out,separators=(',',':'))+';\n')
