import sys;src=open('/tmp/pan.py').read();exec(src.split("S=[(")[0]);import json,io
SOLO=[int(x) for x in sys.argv[1].split(',')]
JS="""async([zi,T,N])=>{const esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,20))};if(zi>=0){salir(zi);await esp();$('vent').hidden=true}S.t=.42;setSky(.42);const E=E0;G.cielo=false;
 window.tira1=(cx,cz,h)=>{const D=100;cam([cx,0,cz],D,1.5705,0,.5,1);const v=M4.look([cx,D,cz+.02],[cx,0,cz],[0,0,-1]);M4.mul(G.vp,M4.ortho(h,h,1,260),v);G.foc=[cx,0,cz];G.clave='';E0.chars.length=0;const l=E0.extra;E0.extra=null;render(E0,3);E0.extra=l};
 return{n:zi>=0?ZONAS[zi].n:'Campamento',id:zi>=0?ZONAS[zi].id:'camp',lim:E.lim,ws:E.ws,ciu:zi>=0?ZONAS[zi].ciu||'':'',sal:E.salida?[E.salida.x,E.salida.z]:null}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    M=[]
    g=b.new_page(viewport={'width':640,'height':640});g.on('pageerror',lambda e:print('ERR',str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1};const gc=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,o){return gc.call(this,t,Object.assign({},o,{preserveDrawingBuffer:true}))}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);g.wait_for_timeout(900)
    g.add_style_tag(content='body>*:not(#gl){visibility:hidden!important}')
    for zi in SOLO:
        o=g.evaluate(JS,[zi,0,0]);L=o['lim']+8 if zi>=0 else 66;h=26;n=-(-int(L*2)//(2*h));PX=5;t=2*h*PX;W=Image.new('RGB',(n*t,n*t))
        for j in range(n):
            for i in range(n):
                g.evaluate(f"tira1({(i-n/2+.5)*2*h},{(j-n/2+.5)*2*h},{h})");W.paste(Image.open(io.BytesIO(g.screenshot())).convert('RGB').resize((t,t),Image.LANCZOS),(i*t,j*t))
        c=n*t/2;q=L*PX;W.crop((int(c-q),int(c-q),int(c+q),int(c+q))).save(f"/tmp/aire/{o['id']}.png");o['L']=L;M.append(o);print(o,flush=True)
        if zi>=0:g.evaluate("async()=>{finSalida(true);while(trans)await new Promise(r=>setTimeout(r,20));$('vent').hidden=true}")
    b.close()
json.dump(M,open(f'/tmp/aire/m{SOLO[0]}.json','w'))
