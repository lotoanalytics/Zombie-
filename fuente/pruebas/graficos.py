# El panel de gráficos: abre, guarda, aplica; los cuatro niveles arrancan y dibujan sin errores; un chip que pinta mal se queda con el dibujo sencillo.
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
    for n,gf,ex,es in(('mínimo',{'nivel':0},'',[0,True]),('bajo',{'nivel':1},'',[1,False]),('medio',{'nivel':2},'',[2,False]),('alto',{'nivel':3},'',[3,False]),('automático',None,'',[2,False]),('chip del Infinix',None,CH,[0,True]),('Infinix puesto en alto',{'nivel':3},CH,[3,True]),('chip que pinta mal',{'nivel':2},MAL,[2,True])):
        g,err=abre(gf,ex);r=g.evaluate("async()=>{$('vent').hidden=true;S.cam=1;let c=0;for(const z of[0,iZ('colonial'),iZ('puerto')]){if(z||z===0){salir(z);while(trans)await new Promise(r=>setTimeout(r,20));$('vent').hidden=true}for(const t of[.42,.93]){S.t=t;setSky(t);for(let i=0;i<12;i++){actualizar(1/30);camara(1/30);dibujar()}c+=gl.getError()}}const q=new Uint8Array(4*64);dibujar();gl.readPixels(cv.width>>1,cv.height>>2,8,8,gl.RGBA,gl.UNSIGNED_BYTE,q);let l=0;for(let i=0;i<256;i+=4)l+=q[i]+q[i+1]+q[i+2];return{n:[NIV,SEG],c,l:l/192|0,p:PRUEBA}}")
        ve('nivel '+n,r['n']==es and r['c']==0 and r['l']>4 and not err,json.dumps(r,ensure_ascii=False)+' '+str(err))
        if n=='medio':
            g.evaluate("()=>abrirAjustes()");g.click('[data-s="gra"]');ve('al tocar Gráficos se abre el panel',g.inner_text('#vT')=='Gráficos');g.click('[data-gk="hie"][data-gv="0"]');g.click('[data-gk="ver"][data-gv="1"]');g.click('[data-ga]');ve('hierba y contador se aplican sin reiniciar',g.evaluate("()=>GQ.hie===0&&$('vent').hidden&&!!document.getElementById('vel')"))
            g.evaluate("()=>abrirGraficos()");g.click('[data-gn="0"]');g.evaluate("()=>{window.__f=null}");g.click('[data-ga]');g.wait_for_timeout(1500);g.wait_for_function("!!window.__f",timeout=90000,polling=200);ve('pasar a mínimo reinicia y queda guardado',g.evaluate("()=>NIV===0&&SEG&&GF.nivel===0"))
        g.context.close()
    b.close();print('fallas:',fa);sys.exit(fa>0)
