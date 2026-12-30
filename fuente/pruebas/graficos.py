# El panel de gráficos: abre, guarda, aplica; los cinco niveles arrancan y dibujan sin errores; un chip que pinta mal se queda con el dibujo sencillo; el automático escoge según el chip, mide, baja y sube solo.
import pathlib,sys,json;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import http.server,threading,functools
fa=0
def ve(n,ok,x=''):
    global fa;fa+=not ok;print('BIEN ' if ok else 'FALLA',n,x,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start()
    def abre(gf,extra=''):
        g=b.new_context(viewport={'width':806,'height':360},has_touch=True,is_mobile=True).new_page();err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort())
        g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1};"+(f"if(!localStorage.getItem('calle-zombi-graficos'))localStorage.setItem('calle-zombi-graficos','{json.dumps(gf)}');" if gf else '')+extra);g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200);g.wait_for_timeout(500);return g,err
    CH="const gp=WebGL2RenderingContext.prototype.getParameter;WebGL2RenderingContext.prototype.getParameter=function(k){return k===37446?'PowerVR Rogue GE8300':gp.call(this,k)};"
    MAL="const cs=WebGL2RenderingContext.prototype.shaderSource;WebGL2RenderingContext.prototype.shaderSource=function(o,t){return cs.call(this,o,t.includes('vec3 fin(vec3 c,vec3 w){')?t.replace('vec3 fin(vec3 c,vec3 w){','vec3 fin(vec3 c,vec3 w){c=vec3(c.b,0.,c.r*3.);'):t)};"
    SW="const gp=WebGL2RenderingContext.prototype.getParameter;WebGL2RenderingContext.prototype.getParameter=function(k){return k===37446?'Adreno (TM) 618':gp.call(this,k)};"
    v=lambda n,**k:dict({'v':5,'nivel':n},**k)
    for n,gf,ex,es in(('mínimo',v(0),'',[0,True]),('bajo',v(1),'',[1,False]),('medio',v(2),'',[2,False]),('alto',v(3),'',[3,False]),('máximo',v(4),'',[4,False]),('automático',None,'',[2,False]),('chip del Infinix',None,CH,[0,True]),('Infinix puesto en máximo',v(4),CH,[4,True]),('chip que pinta mal',v(2),MAL,[2,True]),('A71 ocupado al abrir',None,SW,[2,False]),('ajustes viejos',{'v':2,'nivel':1},'',[2,False])):
        g,err=abre(gf,ex);r=g.evaluate("async()=>{$('vent').hidden=true;S.cam=1;let c=0;for(const z of[0,iZ('colonial'),iZ('puerto')]){if(z||z===0){salir(z);while(trans)await new Promise(r=>setTimeout(r,20));$('vent').hidden=true}for(const t of[.42,.93]){S.t=t;setSky(t);for(let i=0;i<12;i++){actualizar(1/30);camara(1/30);dibujar()}c+=gl.getError()}}const q=new Uint8Array(4*64);dibujar();gl.readPixels(cv.width>>1,cv.height>>2,8,8,gl.RGBA,gl.UNSIGNED_BYTE,q);let l=0;for(let i=0;i<256;i+=4)l+=q[i]+q[i+1]+q[i+2];return{n:[NIV,SEG],c,l:l/192|0,p:PRUEBA}}")
        ve('nivel '+n,r['n']==es and r['c']==0 and r['l']>4 and not err,json.dumps(r,ensure_ascii=False)+' '+str(err))
        if n=='medio':
            C=lambda k,x:(g.evaluate("([k,x])=>{const b=document.querySelector(`[data-ao=\"${k}\"][data-av=\"${x}\"]`);b.scrollIntoView({block:'center'})}",[k,x]),g.click(f'[data-ao="{k}"][data-av="{x}"]'))
            g.evaluate("()=>abrirAjustes('pan')");ve('se abre la pantalla de ajustes',g.evaluate("()=>$('vent').classList.contains('aj')&&document.querySelectorAll('.ajF').length>10"))
            C('hie',0);C('fil',2);C('map',1);C('ver',1);C('dis',1);C('som',0);ve('lo sencillo entra al tocarlo',g.evaluate("()=>GQ.hie===0&&GF.fil===2&&GF.map===1&&GQ.dis===1&&SOM===0&&!faltaCargar()&&!!document.getElementById('vel')"));C('som',1);ve('la sombra vuelve',g.evaluate("()=>SOM===1&&!GF.op.som"))
            C('niv',3);ve('avisa si es más que el ideal',g.evaluate("()=>!$('avG').hidden&&NIV===2"));g.click('[data-ag="0"]');ve('cancelar no cambia nada',g.evaluate("()=>NIV===2&&$('avG').hidden"));C('niv',3);g.click('[data-ag="1"]');ve('ponerlo lo pone sin reiniciar',g.evaluate("()=>NIV===3&&GF.nivel===3&&cv.height>300&&!faltaCargar()"))
            C('auto',1);ve('vuelve a automático',g.evaluate("()=>GF.nivel===-1&&NIV===2"))
            for t in('con','son','jue','tel'):g.click(f'[data-at="{t}"]')
            g.click('[data-at="con"]');C('sen',4);ve('sensibilidad',g.evaluate("()=>{const a=ter.a;mira1(100,0);const b=ter.a;S.sen=2;const c=ter.a;mira1(100,0);return S.sen===2&&Math.abs((b-a)/(ter.a-c)-1.9)<.01}"))
            ve('el chip dice el nivel',g.evaluate("""()=>JSON.stringify([['Adreno (TM) 618',4],['Adreno (TM) 610',4],['Adreno (TM) 506',3],['Adreno (TM) 740',8],['PowerVR Rogue GE8300',4],['Mali-G52 MC2',4],['Mali-G57 MC2',6],['Mali-G78',8],['Samsung Xclipse 940',8],['Apple GPU',8],['Rarísimo 9',8],['Adreno (TM) 618',2]].map(([a,m])=>nivelChip(a,true,m).r))""")=='[2,1,0,4,0,1,2,3,4,3,2,0]',g.evaluate("()=>nivelChip('Samsung Xclipse 940',true,8).r+' '+nivelChip('Mali-G78',true,8).r+' '+nivelChip('Mali-G57 MC2',true,6).r"))
            ve('la medida decide',g.evaluate("()=>JSON.stringify([decide(6,2,2,1),decide(11,2,2,1),decide(18,2,2,1),decide(60,2,2,1),decide(3,2,2,1),decide(3,2,2,2),decide(30,0,0,1),decide(5,0,0,1)])")=='[3,3,1,1,3,4,0,1]',g.evaluate("()=>JSON.stringify([decide(6,2,2,1),decide(11,2,2,1),decide(18,2,2,1),decide(60,2,2,1),decide(3,2,2,1),decide(3,2,2,2),decide(30,0,0,1),decide(5,0,0,1)])"))
            ve('los tironcitos sueltos no bajan nada',g.evaluate("()=>{espera=0;ven=[];calid=1;const a=NIV;for(let i=0;i<9000;i++)mideCuadro(i%60===0?.2:1/60);return NIV===a&&calid===1}"));ve('la nitidez vuelve',g.evaluate("()=>{ven=[];calid=.62;topeN=.62;otra=1;let i=0;while(calid<.99&&i<20000){mideCuadro(1/60);i++}const r=i;topeN=otra=1;return r<9000&&r>1500}"))
            ve('un nivel pesado se alivia rápido',(lambda r:(print(r),r[0]<9 and r[1]>=.38)[1])(g.evaluate("()=>{Object.defineProperty(window,'devicePixelRatio',{value:3,configurable:true});const n=NIV,q=GQ;GQ=opcDe({nivel:4,op:{}});ven=[];venT=0;malas=0;topeN=otra=1;calid=.9;let t=0;while(t<60&&calid>.41){const re=Math.max(1/60,.045*(calid/.9)**2);mideCuadro(re);t+=re;if(re<.0175)break}const r=[+t.toFixed(1),+calid.toFixed(2)];GQ=q;ven=[];venT=0;malas=0;topeN=1;return r}")))
            r=g.evaluate("()=>{const L=[NIV];espera=0;calid=1;for(let i=0;i<6000;i++)mideCuadro(1/60);subeNivel();L.push(NIV);for(let i=0;i<4000&&NIV===3;i++)mideCuadro(1/38);L.push(NIV,GF.med.tope);calid=1;for(let i=0;i<9000;i++)mideCuadro(1/60);calid=1;subeNivel();L.push(NIV);for(let i=0;i<20000&&NIV>0;i++)mideCuadro(1/22);dibujar();L.push(NIV,SOM,GF.med.n,gl.getError());return JSON.stringify(L)}");ve('si le sobra sube, si no aguanta baja y no insiste',r=='[2,3,2,2,2,0,0,0,0]',r)
            g.evaluate("()=>{GF.nivel=2;abrirAjustes('pan')}");C('niv',0);g.click('#vX');g.wait_for_timeout(600);ve('de viaje no reinicia, para no perder la mochila',g.evaluate("()=>!!sac&&$('vent').hidden&&!!window.__f"));g.evaluate("()=>{sac=null;abrirAjustes('pan');window.__f=null}");g.click('#vX');g.wait_for_timeout(1500);g.wait_for_function("!!window.__f",timeout=90000,polling=200);ve('pasar a mínimo vuelve a cargar y queda guardado',g.evaluate("()=>NIV===0&&SEG&&GF.nivel===0"))
        g.context.close()
    b.close();print('fallas:',fa);sys.exit(fa>0)
