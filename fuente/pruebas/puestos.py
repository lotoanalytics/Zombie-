"""En el campamento nadie anda regado: cada persona está en su puesto, en lo suyo, no metida en otra cosa, y uno puede llegar caminando y hablarle.
Prueba la base del principio, la completa y muchas bases armadas al azar (con las construcciones volteadas), y mover y mejorar cosas."""
import http.server,threading,functools,os,sys
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
JS="""async(c)=>{const f=[],r=RNG(900+c),N=Object.keys(BD).filter(t=>!BD[t].deco);S.libre=1;$('vent').hidden=true;S.cam=1;
 if(c===0){const q=NUEVA();S.b=q.b;S.gente=1;S.m=3}else{S.m=c%4===1?HIST.length:20+r.i(0,130);S.gente=r.i(2,9);S.b=[];const po=poner;const L=c<3?N:N.filter(()=>r()<.8);if(!L.includes('comando'))L.unshift('comando');for(const t of [...L.sort((a,b)=>BD[b].w*BD[b].d-BD[a].w*BD[a].d),'fogata','jeep','tienda','palma']){for(let k=0;k<500;k++){poner={t,x:Math.round(r.r(-22,22)*2)/2,z:Math.round(r.r(-22,22)*2)/2,r:r.i(0,3),it:{}};if(revisa()){S.b.push({t,l:r.i(1,5),x:poner.x,z:poner.z,r:poner.r});break}}}poner=null}
 P1.x=0;P1.z=20;P1.base=P1.bv=0;rehacerCampo();poblar();zs=[];const mira=q=>{for(const n of npc){const nm=q+' '+n.nom;if(!n.nom)f.push(q+' alguien sin nombre');for(const k of camp.col){if(k.ed&&k.ed===n.ed||k.gate)continue;const d=k.r?hyp(n.x-k.x,n.z-k.z)-k.r:Math.max(Math.abs(n.x-k.x)-k.hx,Math.abs(n.z-k.z)-k.hz);if(d<.12)f.push(nm+' metido en '+(k.ed?k.ed.t:k.kit?'kit':k.jeep?'jeep':'algo')+' '+d.toFixed(2))}
   for(const m of npc)if(m!==n&&hyp(m.x-n.x,m.z-n.z)<1.2)f.push(nm+' pegado a '+m.nom);const b=n.pu.b&&S.b.find(q=>q.t===n.pu.b);if(b){const[w,d]=huella(b),l=Math.max(Math.abs(n.x-b.x)-w/2,Math.abs(n.z-b.z)-d/2);if(l>6)f.push(nm+' lejos de '+b.t+' '+l.toFixed(1))}
   /* llegar y hablar */flujo(0,20);let ok=0;for(let a=0;a<TAU&&!ok;a+=.35)for(const d of[1.15,1.7,2.3]){const x=n.x+Math.sin(a)*d,z=n.z+Math.cos(a)*d;if(!alcanza(x,z)||tapado(camp,x,z,0))continue;P1.x=x;P1.z=z;choca(camp,P1,P1.r);junT=0;cerquita(1);if(junto&&junto.f&&/^Hablar/.test(junto.t)){hablar(npc.filter(q=>1).sort((a,b)=>hyp(a.x-P1.x,a.z-P1.z)-hyp(b.x-P1.x,b.z-P1.z))[0]);if(conQ===n)ok=1;/* el de oficio abre su inventario */if(INV[n.pk]&&$('panel').hidden&&$('vent').hidden)f.push(nm+' no abrió nada');cerrarTodo();if(ok)break}}
   if(!ok)f.push(nm+' no se le puede hablar')}};
 mira('inicio');P1.x=0;P1.z=20;const p0=npc.map(n=>[n.x,n.z]);for(let k=0;k<150;k++){zs=[];actualizar(1/10)}npc.forEach((n,i)=>{if(hyp(n.x-p0[i][0],n.z-p0[i][1])>.02)f.push(n.nom+' se fue de su puesto')});
 /* mover una construcción: su gente se va con ella */const n=npc.find(q=>q.ed);if(n&&c){const b=n.ed;empezarPoner(b.t,b);for(let k=0;k<400;k++){poner.x=Math.round(r.r(-22,22)*2)/2;poner.z=Math.round(r.r(-22,22)*2)/2;if(revisa())break}if(poner.ok)finPoner(true);else finPoner(false);mira('tras mover')}
 /* al acercarse se voltea */const q=npc.find(q=>q.pu.fa);if(q){P1.x=q.x-Math.sin(q.ry0)*1.3;P1.z=q.z-Math.cos(q.ry0)*1.3;const X=P1.x,Z=P1.z;for(let k=0;k<60;k++){zs=[];P1.x=X;P1.z=Z;actualizar(1/30)}const a=Math.abs(angD(q.ry,Math.atan2(P1.x-q.x,P1.z-q.z)));if(a>.5||q.tk>.1)f.push(q.nom+' no atiende '+a.toFixed(2)+' '+q.tk.toFixed(2))}
 /* en la horda los porteros tiran */if(c===1){empezarHorda();for(let k=0;k<1200&&hordaOn;k++)actualizar(1/30);hordaOn=null;poblar()}
 return[c,S.b.length,npc.length,f]}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':400,'height':180});e=[];g.on('pageerror',lambda x:e.append(str(x)[:300]));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);n=t=0
    for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 30):
        r=g.evaluate("(z)=>("+JS+")(z)",i);n+=len(r[3]);t+=r[2]
        if r[3] or i<2:print(r[:3],r[3][:6],flush=True)
    print('PERSONAS:',t,' FALLAS:',n,'errores',e[:3]);b.close()
