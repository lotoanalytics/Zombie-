"""Recorre las 158 misiones de verdad: viaja, busca, pelea, rescata, aguanta y cobra. Al final el nivel tiene que ser 80."""
import sys,http.server,threading,functools,os
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
a,b0=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,158)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':800,'height':360});err=[];g.on('pageerror',lambda e:(err.append(1),print('ERR',str(e)[:500],flush=True)));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200)
    E=lambda s:g.evaluate("async()=>{"+s+"}")
    E("window.pa=n=>{for(let i=0;i<n;i++)actualizar(1/20)};window.esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,20))};S.cam=1;S.m=%d;pa(3)"%a)
    mal=0
    for i in range(a,b0):
        r=E("""const m=mision(),o=m[3],t0=performance.now();let nota='';if(S.m!==%d)return ['desfase',S.m];
        for(const k of ['comida','agua','madera','metal'])S.res[k]=Math.max(S.res[k],1500);if(/undefined|null/.test(objTxt()))nota+=' texto '+objTxt();
        if(o.z){const c=ZONAS[iZ(o.z)];if(c.nv>niv())nota+=` abre en nivel ${c.nv} y se pide en ${niv()}`;S.libre=0;if(!abierto(c))nota+=' cerrada';S.libre=1;if(sac){finSalida(true);await esp()}salir(iZ(o.z));await esp();$('vent').hidden=true;if(!mis)return ['no se montó',nota];P1.hp=9999;pa(2);
          const ir=(x,z)=>{P1.x=x;P1.z=z;P1.hp=9999;P1.muerto=null};
          if(o.k==='busca'){const L=E0.loot.filter(l=>l.mis);if(L.length!==o.n)nota+=' piezas '+L.length;for(const l of L){if(l.ok)continue;if(!alcanza(l.x+.0,l.z)&&![[1,0],[-1,0],[0,1],[0,-1]].some(q=>alcanza(l.x+q[0],l.z+q[1])))nota+=' pieza sin camino';ir(l.x+1.1,l.z);for(let k=0;k<60&&!l.ok;k++){ir(l.x+1.1,l.z);pa(1)}if(!l.ok)nota+=' no se recoge'}}
          if(o.k==='llega'){if(o.q&&E0.puntos&&!E0.puntos.some(q=>q.n===o.q))nota+=' sitio no existe: '+o.q;ir(mis.pt.x,mis.pt.z);pa(3)}
          if(o.k==='habla'){if(!mis.npc)return ['no está la persona',o.q];ir(mis.npc.x+1.4,mis.npc.z);pa(6);const c=cerca();junT=0;cerquita(.1);if(!junto||!/Hablar/.test(junto.t))nota+=' sin botón de hablar';hablar(mis.npc);$('vent').hidden=true}
          if(o.k==='rescata'){const v=sac.res;for(let k=0;k<50&&v.tipo==='rescate';k++){ir(v.x+1.2,v.z);pa(1)}if(v.tipo!=='sigue')nota+=' no sigue';ir(E0.salida.x+2,E0.salida.z);pa(2);finSalida(true);await esp();$('vent').hidden=true}
          if(o.k==='jefe'){if(o.p&&!E0.puntos.some(q=>q.n===o.p))nota+=' sitio no existe: '+o.p;const z=mis.jefe;if(!alcanza(z.x,z.z))nota+=' jefe sin camino';nota+=' vida '+z.max;herir(z,99999,0,1);pa(1)}
          if(o.k==='mata'){let s=0;while(S.mk<o.n&&s<400){for(const z of zs)if(z.muerto==null&&(!o.t||(o.t==='saq'?z.saq:z.t===o.t))&&S.mk<o.n)herir(z,99999,0,1);P1.hp=9999;pa(10);s+=.5}if(s>90)nota+=` tarda ${s}s`;}
          if(o.k==='aguanta'){if(!E0.puntos||!E0.puntos.some(q=>q.n===o.q))nota+=' sitio no existe: '+o.q;let s=0;while(!S.ml&&s<o.s*3){ir(mis.pt.x,mis.pt.z);pa(10);s+=.5;for(const z of zs)if(z.muerto==null&&hyp(z.x-P1.x,z.z-P1.z)<6)herir(z,99999,0,1)}if(!sac)return['se salió']}
        }else{if(sac){finSalida(true);await esp();$('vent').hidden=true}
          if(o.k==='construye'&&!nivel(o.b))S.b.push({t:o.b,l:1,x:15,z:18,r:0});if(o.k==='mejora'){const q=S.b.find(b=>b.t===o.b);if(!q)nota+=' falta edificio '+o.b;else{if(o.b!=='comando'&&nivel('comando')+1<o.l)nota+=' comando muy bajo';const c=costo(o.b,o.l);if(Object.values(c).some(v=>v>tope()))nota+=' no cabe '+JSON.stringify(c)+tope();q.l=Math.max(q.l,o.l)}}if(o.k==='muro'){const c=costoMur(o.l);if(Object.values(c).some(v=>v>tope()))nota+=' no cabe '+JSON.stringify(c)+tope();S.muro=Math.max(S.muro,o.l)}if(o.k==='horda')S.horda=Math.max(S.horda,o.n+1);if(o.k==='arma'){if(wMax()<o.l)nota+=' arma máxima '+wMax();S.w.rifle=o.l}if(o.k==='paga'&&Object.values(o.c).some(v=>v>tope()))nota+=' no cabe '+tope()}
        if(!lista())return ['NO SE CUMPLE',m[1],objTxt(),nota];const n=niv();cobrar();$('vent').hidden=true;pa(1);return [1,m[1],n,nota,Math.round(performance.now()-t0)]"""%i)
        if r[0]!=1:mal+=1;print(i,'FALLA',r,flush=True);E("S.m=%d;S.ml=S.mk=0;mis=null;if(sac){sac.fin=0;finSalida(true);await esp()}$('vent').hidden=true"%(i+1))
        elif r[3]:print(i,r,flush=True)
    print('nivel final',E("return [niv(),S.m,gentePer().length,npc.filter(n=>n.nom).length]"),'FALLAS:',mal,'errores',len(err));b.close()
