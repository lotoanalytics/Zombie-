"""Camina por todos los lugares como lo haría una persona y busca dónde se hunde, dónde se traba y si puede salir del agua."""
import http.server,threading,functools,os,sys
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
JS="""async(i)=>{const esp=async()=>{while(trans)await new Promise(r=>setTimeout(r,10))};await esp();if(sac){finSalida(true);await esp();$('vent').hidden=true}S.cam=1;S.m=0;if(i>=0){salir(i);await esp()}zs.length=0;npc.length=0;if(sac)sac.cd=1e9;
 const r=RNG(77+i),hun=new Map(),tra=[];let pasos=0,dist=0;P1.hp=1e9;for(let v=0;v<(E0.lim>80?46:34);v++){let a=r()*TAU,qui=0;const ini=v%4?null:1;if(ini||v===0){for(let k=0;k<400;k++){const x=r.r(-E0.lim+4,E0.lim-4),z=r.r(-E0.lim+4,E0.lim-4);if(alcanza(x,z)&&!casaDe(E0,{x,z})&&!estorba(E0,x,z,0)&&pisoMapa(E0,x,z,0,9)<.6){P1.x=x;P1.z=z;P1.y=P1.vy=0;P1.base=P1.bv=pisoMapa(E0,x,z,0);break}}}
  for(let k=0;k<330;k++){if(r()<.03)a+=r.r(-1.2,1.2);const x=P1.x,z=P1.z;cama.a=ter.a=a+PI;joy.x=0;joy.y=-1;mando.auto=0;actualizar(1/30);P1.hp=1e9;pasos++;const d=hyp(P1.x-x,P1.z-z);dist+=d;
   const H=E0.alt,ci=Math.floor((P1.x-H.o)*4),cj=Math.floor((P1.z-H.o)*4),A=H.A[cj*H.n+ci],b=pisoDe(E0,P1)+P1.y;if(!P1.nada&&A>b+.07&&A<=1.25){const q=Math.round(P1.x/3)*3+','+Math.round(P1.z/3)*3;hun.set(q,Math.max(hun.get(q)||0,+(A-b).toFixed(2)))}
   if(d<.02){qui++;if(qui>8){a+=r.r(.8,2.4);let l=0;for(let j=0;j<8&&l<.3;j++){const u=P1.x,w=P1.z;cama.a=ter.a=a+j*PI/4+PI;for(let m=0;m<10;m++)actualizar(1/30);l=hyp(P1.x-u,P1.z-w);if(l>=.3)a+=j*PI/4}if(l<.3)tra.push([+P1.x.toFixed(1),+P1.z.toFixed(1)]);if(l<.3)break;qui=0}}else qui=0}}joy.x=joy.y=0;
 let sale='';if(E0.agua&&i===11){P1.x=-8;P1.z=70;P1.base=P1.bv=-1.32;P1.y=0;cama.a=ter.a=0;joy.y=-1;for(let k=0;k<900&&P1.z>37;k++)actualizar(1/30);sale='sale del agua: '+(P1.z<39&&P1.base>-.1);P1.x=-28;P1.z=70;P1.base=P1.bv=.37;P1.y=0;cama.a=ter.a=PI;for(let k=0;k<900;k++)actualizar(1/30);sale+=', llega nadando hasta z='+P1.z.toFixed(0);cama.a=ter.a=PI+PI/2;for(let k=0;k<200;k++)actualizar(1/30);ter.a=0;for(let k=0;k<1500&&!(P1.base>.2);k++){cama.a=ter.a=Math.atan2(P1.x+28,P1.z-70);actualizar(1/30)}sale+=', sube al muelle: '+(P1.base>.2);joy.y=0}
 return[i<0?'Campamento':ZONAS[i].n,Math.round(dist)+' m',[...hun].slice(0,12),'trabado:',tra,sale]}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':800,'height':360});g.on('pageerror',lambda e:print('ERR',str(e)[:500],flush=True));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);n=t=0
    for i in ([int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(-1,18)):
        r=g.evaluate("(i)=>("+JS+")(i)",i);print(r,flush=True);n+=len(r[2]);t+=len(r[4])
    print('SITIOS DONDE SE HUNDE:',n,' DONDE SE TRABA:',t);b.close()
