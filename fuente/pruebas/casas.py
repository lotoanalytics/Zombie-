"""Entra caminando a todas las casas abiertas de todos los lugares, sube las escaleras y salta por una ventana. También revisa que nadie aparezca dentro de un muro."""
import http.server,threading,functools,os
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':800,'height':360});g.on('pageerror',lambda e:print('ERR',str(e)[:500],flush=True));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);mal=0
    for i in range(18):
        r=g.evaluate("""async()=>{while(trans)await new Promise(r=>setTimeout(r,20));if(sac){finSalida(true);while(trans)await new Promise(r=>setTimeout(r,20));$('vent').hidden=true}S.cam=1;S.m=0;salir(%d);while(trans)await new Promise(r=>setTimeout(r,20));zs.length=0;npc.length=0;sac.cd=1e9;
          const F=[],n=E0.casas.length;const x0=P1.x,z0=P1.z;joy.x=joy.y=0;for(let k=0;k<5;k++)actualizar(1/30);if(hyp(P1.x-x0,P1.z-z0)>.3)F.push('aparece dentro de algo');
          // caminar contra las cuatro murallas
          if(E0.puntos)for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){P1.x=a?a*(E0.lim-12):31;P1.z=b?b*(E0.lim-12):31;P1.r=.42;}
          const via=(H,a,b)=>[H.x+a*H.cs+b*H.sn,H.z-a*H.sn+b*H.cs],anda=(H,P)=>{for(const[a,b]of P){for(let k=0;k<140;k++){const[x,z]=via(H,a,b),l=hyp(x-P1.x,z-P1.z);if(l<.12)break;const v=Math.min(4,l*20);P1.base=P1.base||0;const u0=P1.base,u=pisoDe(E0,P1);P1.base=u;mover(P1,(x-P1.x)/l*v,(z-P1.z)/l*v,1/30);P1.base=pisoDe(E0,P1)}const[x,z]=via(H,a,b);if(hyp(x-P1.x,z-P1.z)>.5)return false}return true};
          let esc=0,ven=0;for(const H of E0.casas){const c=E0.col;P1.y=0;P1.base=0;const hz=H.d/2;
            // buscar la puerta del frente
            let pu=null;for(let a=-H.w/2+1.1;a<H.w/2-1;a+=.1){const[x,z]=via(H,a,hz-.1);if([-.9,0,.9].every(q=>{const[X,Z]=via(H,a+q,hz-.1);return!c.some(k=>k.casa&&!k.bajo&&!k.r&&!k.si&&(k.y0||0)<1&&Math.abs(k.x-X)<k.hx&&Math.abs(k.z-Z)<k.hz)})){pu=a+.0;let e=a;while(e<H.w/2-1){const[X,Z]=via(H,e+.9,hz-.1);if(c.some(k=>k.casa&&!k.bajo&&!k.r&&!k.si&&(k.y0||0)<1&&Math.abs(k.x-X)<k.hx&&Math.abs(k.z-Z)<k.hz))break;e+=.1}
              const vent=[-.5,0,.5].some(q=>{const[X,Z]=via(H,a+q,hz-.1);return c.some(k=>k.casa&&k.bajo&&(k.y0||0)<1&&Math.abs(k.x-X)<k.hx&&Math.abs(k.z-Z)<k.hz)});if(vent){pu=null;continue}pu=(a+e)/2;break}}
            const id='casa '+[...'ABCDEFGHIJ'][clamp(Math.floor((H.x+E0.lim)/(2*E0.lim)*10),0,9)]+(clamp(Math.floor((H.z+E0.lim)/(2*E0.lim)*10),0,9)+1);
            if(pu==null){F.push(id+' sin puerta');continue}[P1.x,P1.z]=via(H,pu,hz+1.3);if(!anda(H,[[pu,hz-1.2]])||!P1.dentro){F.push(id+' no deja entrar');continue}
            // puerta de atrás: que nada la tape
            if(H.w>9){P1.base=P1.y=0;const a=1.7;[P1.x,P1.z]=via(H,a,-hz+2.3);if(!anda(H,[[a,-hz-1.0]]))F.push(id+' puerta de atrás tapada')}
            // ventana de un lado: caminando no se pasa, saltando sí
            {const v=c.filter(k=>k.casa&&k.bajo&&k.alto===0&&k.y1-k.y0>4.2&&Math.min(k.hx,k.hz)<.16&&!k.y0&&casaDe(E0,{x:k.x,z:k.z})&&0||k.casa&&k.bajo&&!k.y0&&Math.abs(Math.min(k.hx,k.hz)-.15)<.01&&Math.abs(Math.abs(enCasa(H,k.x,k.z)[0])-H.w/2)<.2&&Math.abs(enCasa(H,k.x,k.z)[1])<H.d/2);
              let libre=false,frena=true;for(const k of v){const[a,q]=enCasa(H,k.x,k.z),s=Math.sign(a);for(const sal of[0,1]){[P1.x,P1.z]=via(H,a+s*.9,q);if(c.some(o=>o!==k&&!o.bajo&&!o.si&&!o.casa&&(o.r?hyp(o.x-P1.x,o.z-P1.z)<o.r+.4:Math.abs(o.x-P1.x)<o.hx+.4&&Math.abs(o.z-P1.z)<o.hz+.4)))break;P1.y=0;P1.vy=0;P1.base=0;joy.x=joy.y=0;if(sal)saltar();const[X,Z]=via(H,a-s*.9,q),l=hyp(X-P1.x,Z-P1.z),dx=(X-P1.x)/l,dz=(Z-P1.z)/l;for(let i=0;i<24;i++){mover(P1,dx*4,dz*4,1/30);actualizar(1/30)}const d=!!casaDe(E0,P1);if(sal&&d)libre=true;if(!sal&&d)frena=false}}
              P1.y=0;P1.vy=0;ven+=libre;if(!frena)F.push(id+' atraviesa ventana caminando')}
            [P1.x,P1.z]=via(H,pu,hz-1.2);P1.base=0;if(H.es){esc++;if(!anda(H,[[H.es.x+2,H.es.z0+.75],[H.es.x,H.es.z0+.75],[H.es.x,H.es.z1-.9]])||P1.base<4){F.push(id+' escalera '+P1.base.toFixed(1)+' '+enCasa(H,P1.x,P1.z).map(v=>v.toFixed(1))+' es '+JSON.stringify(H.es));continue}if(!anda(H,[[H.w/2-3.4,H.es.z1-.9]])||P1.base<4)F.push(id+' arriba no camina '+enCasa(H,P1.x,P1.z).map(v=>v.toFixed(1)));}}
          return[ZONAS[%d].n,n,esc,F,ven]}"""%(i,i));mal+=len(r[3]);print(r,flush=True)
    print('FALLAS:',mal);b.close()
