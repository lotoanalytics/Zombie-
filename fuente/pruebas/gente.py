# El personaje se ve siempre, nadie sale en bloques, los 64 oficios están y se les puede hablar, comprar y cumplir sus encargos.
import pathlib;PUB=str(pathlib.Path(__file__).resolve().parents[2]/'publico')
from playwright.sync_api import sync_playwright
import http.server,threading,functools
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':640,'height':300});err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]));g.route('**/*googleapis*',lambda r:r.abort())
    g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=PUB));threading.Thread(target=sv.serve_forever,daemon=True).start()
    g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function("!!window.__f",timeout=90000,polling=200)
    E=lambda s:g.evaluate("async()=>{"+s+"}");fallas=0
    E("""window.pa=n=>{for(let i=0;i<n;i++){actualizar(1/30);camara(1/30)}};window.esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,20))};
    window.seve=()=>{dibujar();const p=P1,ok=p.per&&p.kb&&p.kb.every(Number.isFinite)&&Number.isFinite(G.eye[0])&&E0.chars.includes(p),c=[proj(p.x,(p.base||0)+1,p.z)],h=hyp(p.kb[4*16+12]-p.x,p.kb[4*16+14]-p.z);return ok&&h<3&&c[0][0]>0&&c[0][0]<innerWidth?'':'NO SE VE '+[!!p.per,p.kb&&p.kb.every(Number.isFinite),h,c]};
    window.cargaG=async()=>{for(let i=0;i<200;i++){dibujar();const f=[...npc.filter(c=>!c._ves?.per),...zs.filter(c=>!c.animal&&hyp(c.x-P1.x,c.z-P1.z)<60&&!c.per)];if(!f.length)return'';await new Promise(r=>setTimeout(r,60))}return'SIN CUERPO '+[...npc,...zs].filter(c=>!c.per&&!c.animal).length}""")
    def ver(n,s):
        global fallas
        if s:fallas+=1;print('  FALLA',n,s)
    ver('recién entrado',E("for(let i=0;i<5;i++){pa(1);const s=seve();if(s)return s}return ''"))
    ver('campamento caminando',E("S.cam=1;for(let i=0;i<60;i++){joy.on=1;joy.y=-1;pa(2);if(i%10==0){const s=seve();if(s)return s}}joy.on=0;joy.y=0;return ''"))
    ver('cámara alta',E("S.cam=0;pa(30);const s=seve();S.cam=1;pa(30);return s||seve()"))
    ver('gente del campamento',E("return await cargaG()"))
    tot=0
    for zi in range(18):
        r=E("if(sac){finSalida(true);await esp();$('vent').hidden=true}pa(60);const c=seve();salir(%d);await esp();pa(70);const a=c||seve(),b=await cargaG();/* camina alrededor de la gente y nadie se cae a la forma vieja */let m='';for(const n of npc.slice(0,12)){P1.x=n.x+1;P1.z=n.z+1.4;P1.base=P1.bv=n.base||0;for(let k=0;k<4;k++){ter.a=k*PI/2;pa(2);dibujar();if(!m&&npc.some(q=>E0.chars.includes(q)?!q.per:hyp(q.x-G.eye[0],q.z-G.eye[2])<40))m='pierde el cuerpo '+n.nom}}return [a||b||m,npc.length,npc.filter(n=>n.of).length,ZONAS[%d].n,(E0.estat||[]).length]"%(zi,zi))
        ver(r[3],r[0]);tot+=r[2];print(f'  {r[3]}: {r[1]} personas, {r[2]} con puesto, {r[4]} de bronce')
        if r[2]:
            q=E("""const f=[];for(const n of npc.filter(n=>n.of)){const s=Math.sin(n.ry0),k=Math.cos(n.ry0);let l=0;for(const d of[1.7,2.1,2.4]){const x=n.x+s*d,z=n.z+k*d;if(alcanza(x,z))l=1}flujo(E0.ini.x,E0.ini.z);if(!l&&![1.7,2.1,2.4].some(d=>alcanza(n.x+s*d,n.z+k*d)))f.push('no se llega a '+n.nom);P1.x=n.x+s*1.9;P1.z=n.z+k*1.9;P1.base=P1.bv=0;pa(8);cerquita(1);if(!junto||!junto.t.startsWith('Hablar'))f.push('no sale el botón de '+n.nom+' '+(junto&&junto.t)+' a '+hyp(P1.x-n.x,P1.z-n.z).toFixed(1));
            hablar(n);const v=VENTA[n.of.g];if(!v)f.push('no vende '+n.nom);else for(let i=0;i<v.length;i++){for(const r in S.res)S.res[r]=300;S.bot=5;P1.hp=20;const a=JSON.stringify([S.res,S.bot,S.gr,P1.hp]);const b=document.querySelector(`#vC [data-cp="${i}"]`);if(!b){f.push('sin botón '+n.nom);continue}b.click();if(a===JSON.stringify([S.res,S.bot,S.gr,P1.hp]))f.push('no vendió '+n.nom)}}$('vent').hidden=true;return f""")
            for x in q:ver(r[3],x)
    print('puestos en total',tot);ver('total',''if tot==64 else 'faltan puestos')
    r=E("""const f=[];S.xp=0;S.hechos=[];S.enc={};S.libre=1;let mo=0,h=0;for(const o of Object.values(OFICIO)){if(!o.e)continue;const ir=async c=>{const i=iZ(c);if(sac&&sac.i===i)return;if(sac){finSalida(true);await esp();$('vent').hidden=true}salir(i);await esp();P1.hp=9999};await ir(o.ciu);let n=npc.find(q=>q.of===o);S.res.monedas=0;hablar(n);const a=document.querySelector('#vC [data-en=si]');if(!a){f.push('no ofrece '+o.nom);continue}for(const r in S.res)S.res[r]=0;a.click();if(!S.enc[o.id]){f.push('no acepta '+o.nom);continue}const e=o.e[2];
      if(e.k==='trae'){for(const r in e.c)S.res[r]=e.c[r]}else if(e.k==='mata'){await ir(e.z);for(let k=0;k<e.n;k++)misMata({t:e.t||'cam'})}else if(e.k==='busca'){await ir(e.z);const c=E0.loot.filter(l=>l.k===e.r).length;if(c<e.n)f.push(o.nom+': solo hay '+c+' de '+e.r+' en '+e.z);for(let k=0;k<e.n;k++)encSuma('busca',e.r)}else{await ir(encCiu(e.a));n=npc.find(q=>q.nom===e.a);if(!n){f.push('no existe '+e.a);continue}hablar(n);const b=document.querySelector('#vC [data-en=lleva]');if(!b){f.push('no recibe '+e.a);continue}b.click()}
      if(e.k!=='lleva'){await ir(o.ciu);n=npc.find(q=>q.of===o);hablar(n);const b=document.querySelector('#vC [data-en=cobra]');if(!b){f.push('no paga '+o.nom);continue}b.click()}if(!S.hechos.includes(o.id)||S.res.monedas<o.e[3])f.push('no cobró '+o.nom);else h++;$('vent').hidden=true}return [f,h,S.xp,niv()]""")
    for x in r[0]:ver('encargo',x)
    print('encargos cumplidos',r[1],'experiencia',r[2],'nivel',r[3]);print('FALLAS:',fallas,'errores',err[:3]);b.close()
