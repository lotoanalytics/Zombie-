"""Saca del juego la forma del jeep y del helicóptero, y arma la del avión, en triángulos (x, y, z, parte). Parte: 0 cuerpo, 1 vidrio o línea, 2 pieza que se mueve.
Deja figuras.npz. Frente hacia +z, medidas en metros del juego."""
import http.server,threading,functools,os,json
import numpy as np
from playwright.sync_api import sync_playwright
AQ=os.path.dirname(os.path.abspath(__file__))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
JS=r"""(FUENTE)=>{const out={},v0=VEJ;VEJ=0;const saca=(B,az)=>{const r=[];const v=B.v;for(let i=0;i<v.length;i+=39){const p=[0,13,26].map(k=>[v[i+k],v[i+k+1],v[i+k+2]]);const osc=(v[i+6]+v[i+7]+v[i+8])/3<.05||v[i+12]>=6.9&&v[i+12]<7.1;r.push([...p.flat(),az(p,i)?2:osc?1:0])}return r};
 {let s=FUENTE;const a=s.indexOf('/* parrilla de techo con carga */'),b=s.indexOf('B.push(.22,.98,-2.22,PI/2)'),c=s.indexOf('B.beam([-.62,1.70,-1.9]'),d=s.indexOf('B.pop();',c);if(a<0||b<0||c<0)throw 'corte';s=s.slice(0,a)+s.slice(b,c)+s.slice(d);const R0=VH.rueda,mk=[];const B=new MB();B.rnd=RNG(8);VH.rueda=(B,x,y,z,...o)=>{const i0=B.v.length;R0(B,x,y,z,...o);if(Math.abs(x)>.01)mk.push([i0,B.v.length])};eval('('+s+')')(B,'#7d7350',0);VH.rueda=R0;out.jeep=saca(B,(p,i)=>mk.some(q=>i>=q[0]&&i<q[1]))}
 {const B=new MB();B.rnd=RNG(8);VH.heli(B,{l:4});out.heli=saca(B,p=>p.every(q=>q[1]>3.0&&Math.abs(q[0])<.25&&Math.abs(q[2])<.4))}
 {const B=new MB();B.rnd=RNG(8);M.avion(B,{});out.avion_viejo=saca(B,p=>0)}
 {const B=new MB();B.rnd=RNG(8);VH.heli(B,{l:5});out.heli_todo=saca(B,p=>0)}{const B=new MB();B.rnd=RNG(8);VH.jeep(B);out.jeep_todo=saca(B,p=>0)}VEJ=v0;return out}"""
def avion():
    """Avión de pasajeros con el mismo largo, ancho y alto del que está en el aeropuerto, pero de forma limpia."""
    T=[]
    def cinta(A,B,p=0):
        for i in range(len(A)-1):
            T.append([*A[i],*B[i],*B[i+1],p]);T.append([*A[i],*B[i+1],*A[i+1],p])
    def tubo(S,n=36,p=0,f=None):
        R=[]
        for z,rx,ry,cy,cx in S:R.append([(cx+rx*np.sin(a),cy+ry*np.cos(a),z) for a in np.linspace(0,2*np.pi,n+1)])
        for q,w in zip(R,R[1:]):
            for i in range(n):
                k=p if f is None else f((q[i][0]+w[i+1][0])/2,(q[i][1]+w[i+1][1])/2,(q[i][2]+w[i][2])/2)
                T.append([*q[i],*w[i],*w[i+1],k]);T.append([*q[i],*w[i+1],*q[i+1],k])
    r=1.7;y=2.6
    S=[(15.05,.03,.03,y-.45,0),(14.9,.32,.30,y-.44,0),(14.5,.66,.60,y-.40,0),(13.8,1.05,1.0,y-.28,0),(12.9,1.38,1.36,y-.14,0),(11.8,1.6,1.6,y-.04,0),(10.6,r,r,y,0)]
    S+=[(z,r,r,y,0) for z in np.arange(10,-7,-.5)]+[(-8.5,1.66,1.62,y+.08,0),(-11,1.42,1.36,y+.32,0),(-13.5,1.05,1.0,y+.62,0),(-16,.58,.55,y+.92,0),(-17.8,.18,.18,y+1.1,0)]
    tubo(S)
    # ventanillas, cabina y puertas, puestas a flor de piel
    def pega(z0,z1,y0,y1,p=1):
        for s in(1,-1):
            c=lambda yy:s*(np.sqrt(max(0,r*r-(yy-y)**2))+.015)
            q=[(c(y0),y0,z0),(c(y0),y0,z1),(c(y1),y1,z1),(c(y1),y1,z0)];T.append([*q[0],*q[1],*q[2],p]);T.append([*q[0],*q[2],*q[3],p])
    for z in np.arange(9.2,-7.5,-.85):pega(z,z+.34,y+.28,y+.72)
    for z in(9.95,-8.0):
        for a in(0,.85):pega(z+a,z+a+.05,y-.75,y+1.0)
    for s in(1,-1):
        P=[(s*.06,y+.62,13.72),(s*.62,y+.55,13.55),(s*1.05,y+.42,13.0),(s*1.0,y+.92,12.65),(s*.62,y+1.08,12.95),(s*.06,y+1.16,13.05)]
        P=[(a*1.02,b+.05,c+.1) for a,b,c in P];
        for i in range(1,5):T.append([*P[0],*P[i],*P[i+1],1])
    def ala(raiz,punta,g0,g1,vert=False,p=0):
        # raiz y punta: (x,y,z adelante,z atrás); perfil de gota
        n=10;U=np.linspace(0,1,n+1);e=lambda u:2.6*(.2969*np.sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1015*u**4)/.26
        def fila(q,g,s):
            o=[]
            for u in U:
                z=q[2]+(q[3]-q[2])*u;d=s*g*e(u)*.5
                o.append((q[0]+d,q[1],z) if vert else (q[0],q[1]+d,z))
            return o
        for s in(1,-1):cinta(fila(raiz,g0,s),fila(punta,g1,s),p)
        cinta(fila(punta,g1,1),fila(punta,g1,-1),p)
    for s in(1,-1):
        ala((s*1.2,y-.95,4.6,-2.6),(s*4.3,y-.62,2.2,-2.9),.75,.5);ala((s*4.3,y-.62,2.2,-2.9),(s*11.3,y+.25,-3.4,-5.0),.5,.2)
        ala((s*.55,y+.85,-13.4,-16.4),(s*4.9,y+1.15,-16.1,-17.6),.32,.14)
        tubo([(3.9,.80,.80,y-1.45,s*4.3),(3.6,.92,.92,y-1.45,s*4.3),(2.4,.95,.95,y-1.45,s*4.3),(.9,.72,.72,y-1.42,s*4.3),(.2,.48,.48,y-1.40,s*4.3),(-.3,.18,.18,y-1.38,s*4.3)],24)
        tubo([(3.88,.72,.72,y-1.45,s*4.3),(3.7,.70,.70,y-1.45,s*4.3),(3.69,.02,.02,y-1.45,s*4.3)],24,1);ala((s*4.3,y-.62,1.9,-1.6),(s*4.3,y-1.0,2.6,-.6),.3,.3,True)
    ala((0,y+1.2,-12.2,-16.6),(0,8.6,-16.0,-18.2),.36,.16,True)
    def rueda(x,z,R,w):
        n=22;C=[(np.cos(a)*R,np.sin(a)*R) for a in np.linspace(0,2*np.pi,n+1)]
        for i in range(n):
            for X in(x-w/2,x+w/2):T.append([X,R,z,X,R+C[i][0],z+C[i][1],X,R+C[i+1][0],z+C[i+1][1],2])
            cinta([(x-w/2,R+C[i][0],z+C[i][1]),(x-w/2,R+C[i+1][0],z+C[i+1][1])],[(x+w/2,R+C[i][0],z+C[i][1]),(x+w/2,R+C[i+1][0],z+C[i+1][1])],2)
    def pata(x,z,Y):
        for a in range(8):
            t,u=a*np.pi/4,(a+1)*np.pi/4;cinta([(x+.09*np.cos(t),.4,z+.09*np.sin(t)),(x+.09*np.cos(u),.4,z+.09*np.sin(u))],[(x+.09*np.cos(t),Y,z+.09*np.sin(t)),(x+.09*np.cos(u),Y,z+.09*np.sin(u))])
    for x in(-.2,.2):rueda(x,10.8,.36,.24)
    pata(0,10.8,1.3)
    for s in(1,-1):
        for d in(-.27,.27):rueda(s*2.6+d,-.9,.50,.34)
        pata(s*2.6,-.9,1.9)
    return T
if __name__=='__main__':
    t=open(os.path.join(AQ,'../juego/2f-vehiculos.js')).read();i=t.index('VH.jeep=')+8;fuente=t[i:t.index('/* caja redondeada a lo largo de z')].strip().rstrip(';')
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=os.path.join(AQ,'../../publico')));threading.Thread(target=sv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=b.new_page(viewport={'width':800,'height':360});g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
        g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);o=g.evaluate(JS,fuente);b.close()
    o['avion']=avion();o={k:np.array(v,float) for k,v in o.items()};np.savez_compressed(os.path.join(AQ,'figuras.npz'),**o)
    for k,v in o.items():
        q=v[:,:9].reshape(-1,3);print(k,len(v),'ancho %.2f alto %.2f largo %.2f'%tuple(np.ptp(q,0)),q.min(0).round(2),q.max(0).round(2))
