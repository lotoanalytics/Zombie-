"""Figura y lámina del barco de carga de los muelles (M.barco, en 3b-lugares.js). Mismo largo, ancho y alto que el del juego, pero con forma de barco: proa en punta, borda, casa de mando y barandas.
Corre: python3 barco.py  ->  laminas/4-plantilla-barco.png, /home/claude/plantillas-vehiculos/ y plantillas.json"""
import numpy as np,json,os
import plantillas as P
from PIL import Image,ImageDraw,ImageFont
T=[]
def quad(a,b,c,d,p=0):T.append([*a,*b,*c,p]);T.append([*a,*c,*d,p])
def caja(x,y,z,w,h,d,p=0):
    a,b,c,e=x-w/2,x+w/2,z-d/2,z+d/2;t=y+h
    quad((a,y,c),(b,y,c),(b,t,c),(a,t,c),p);quad((a,y,e),(b,y,e),(b,t,e),(a,t,e),p);quad((a,y,c),(a,y,e),(a,t,e),(a,t,c),p);quad((b,y,c),(b,y,e),(b,t,e),(b,t,c),p);quad((a,t,c),(b,t,c),(b,t,e),(a,t,e),p);quad((a,y,c),(b,y,c),(b,y,e),(a,y,e),p)
def cil(x,y,z,r,h,p=0,r1=None,n=24):
    r1=r if r1 is None else r1;C=[(np.cos(a),np.sin(a)) for a in np.linspace(0,2*np.pi,n+1)]
    for (a,b),(c,d) in zip(C,C[1:]):quad((x+a*r,y,z+b*r),(x+c*r,y,z+d*r),(x+c*r1,y+h,z+d*r1),(x+a*r1,y+h,z+b*r1),p);T.append([x,y+h,z,x+a*r1,y+h,z+b*r1,x+c*r1,y+h,z+d*r1,p])
def barra(a,b,r=.035,p=0):
    a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);u=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]);u/=np.linalg.norm(u);v=np.cross(d,u);K=[(u+v)*r,(u-v)*r,(-u-v)*r,(v-u)*r]
    for i in range(4):quad(a+K[i],a+K[(i+1)%4],b+K[(i+1)%4],b+K[i],p)
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# --- casco: t sube de la quilla (0) a la borda (1), u va de popa (0) a proa (1)
Y0=-.6;CUB=2.95
borda=lambda u:3.40+.95*sst(.76,.84,u)+.25*sst(.84,1,u)+.45*(1-sst(.0,.10,u))*0
def punto(u,y,s,ad=0):
    k=np.clip((y-Y0)/3.0,0,1);k2=np.clip((y-Y0)/(borda(1)-Y0),0,1);ze=10.6+2.4*k2;zs=-12.1-.9*np.clip(k*1.3,0,1);z=zs+(ze-zs)*u
    f=1-np.clip((u-.70)/.30,0,1)**(2.0+.5*k);f*=.86+.14*sst(0,.09,u)
    return(s*((2.7+.77*k**.8)*f+ad*(f>0)),y,z)
U=np.concatenate([np.linspace(0,.7,29),np.linspace(.7,1,31)[1:]])
for s in(1,-1):
    for a,b in zip(U,U[1:]):
        for i in range(10):
            t0,t1=i/10,(i+1)/10;h=lambda u,t:Y0+(borda(u)-Y0)*t;quad(punto(a,h(a,t0),s),punto(b,h(b,t0),s),punto(b,h(b,t1),s),punto(a,h(a,t1),s))
        # tapa de la borda y cordón de defensa a media altura
        q=lambda u,ad,dy=0:punto(u,borda(u)+dy,s,ad);quad(q(a,.0),q(b,.0),q(b,-.16),q(a,-.16),1)
        if a<.97:quad(punto(a,2.30,s,.03),punto(b,2.30,s,.03),punto(b,2.44,s,.03),punto(a,2.44,s,.03),1)
    # cubierta
    for a,b in zip(U,U[1:]):
        m=lambda u:CUB+.75*sst(.77,.80,u);A,B=punto(a,m(a),s,-.05),punto(b,m(b),s,-.05);quad(A,B,(0,B[1],B[2]),(0,A[1],A[2]))
    # espejo de popa
    for i in range(10):
        y=[Y0+(borda(0)-Y0)*t for t in(i/10,(i+1)/10)];A,B=punto(0,y[0],s),punto(0,y[1],s);quad(A,B,(0,B[1],B[2]),(0,A[1],A[2]))
# popa: letrero, y dos imbornales
zp=lambda y:-12.1-.9*np.clip((y-Y0)/3*1.3,0,1)
for y in(1.70,2.30):caja(0,y,-12.985,3.2,.05,.03,1)
for s in(1,-1):
    caja(s*1.6,1.70,-12.985,.05,.65,.03,1);caja(s*2.45,1.85,-12.98,.36,.36,.03,1)
    # ancla y ojos de buey de la proa, a flor de casco
    def disco(u,y,r,p=1,n=16):
        c=np.array(punto(u,y,s));du=np.array(punto(u+.01,y,s))-punto(u-.01,y,s);du/=np.linalg.norm(du);dy=np.array(punto(u,y+.1,s))-punto(u,y-.1,s);dy/=np.linalg.norm(dy);dy-=du*np.dot(du,dy);dy/=np.linalg.norm(dy);nn=np.cross(du,dy);nn*=np.sign(nn[0]*s) or 1;c=c+nn*.05
        for a in range(n):t,w=a*2*np.pi/n,(a+1)*2*np.pi/n;T.append([*c,*(c+(du*np.cos(t)+dy*np.sin(t))*r),*(c+(du*np.cos(w)+dy*np.sin(w))*r),p])
    disco(.895,2.95,.24)
    for z in np.linspace(.09,.27,5):disco(z,1.55,.15)
    c=punto(.905,2.0,s,.06);barra((c[0],2.8,punto(.90,2.8,s)[2]),(c[0],1.62,c[2]),.05,1);barra((c[0],1.62,c[2]-.38),(c[0],1.62,c[2]+.38),.06,1)
# --- casa de mando
caja(0,CUB,-7,5,3.05,6);caja(0,6,-7,4,2.2,4);caja(0,5.86,-7,5.3,.12,6.3,1);caja(0,8.10,-7,4.3,.08,4.3,1)
caja(0,6.7,-5.0,3.5,.95,.06,1)
for x in(-1.05,0,1.05):caja(x,6.7,-4.95,.07,.95,.04)
for s in(1,-1):
    caja(s*2.0,6.7,-6.3,.06,.95,2.2,1);caja(s*2.02,6.7,-6.3,.08,.95,.07);caja(s*2.02,6.05,-8.35,.06,1.75,.75,1)
    for z in(-9.1,-7.9,-6.7):caja(s*2.5,4.35,z,.06,.75,.7,1)
    caja(s*2.5,3.05,-4.75,.06,1.95,.85,1)
    # bote salvavidas con sus brazos
    n=12
    for i in range(n):
        g=lambda k:(.36*np.sqrt(max(0,1-(2*k/n-1)**4)),-9.0+2.9*k/n);(ra,za),(rb,zb)=g(i),g(i+1);W=np.linspace(0,2*np.pi,13)
        for a,b in zip(W,W[1:]):f=lambda r,z,w:(s*2.98+r*np.cos(w),5.15+r*1.05*np.sin(w),z);quad(f(ra,za,a),f(rb,zb,a),f(rb,zb,b),f(ra,za,b))
    caja(s*2.98,5.12,-7.55,.76,.07,2.7,1)
    for z in(-8.6,-6.5):barra((s*2.5,4.5,z),(s*2.95,5.9,z),.05,1);barra((s*2.95,5.9,z),(s*2.98,5.5,z),.03,1)
for x in(-1.6,1.6):caja(x,4.2,-4.0,.75,.8,.06,1);caja(x,4.2,-10.0,.75,.8,.06,1)
caja(0,3.05,-10.0,.85,1.95,.06,1);caja(0,3.05,-4.0,.85,1.95,.06,1);caja(-.9,6.7,-9.0,.8,.8,.06,1);caja(.9,6.05,-9.0,.75,1.75,.06,1)
# chimenea, radar y luces
cil(0,8.2,-8,.7,2.4);cil(0,9.95,-8,.715,.28,1);cil(0,10.6,-8,.55,.02,1)
barra((0,8.2,-6),(0,9.5,-6),.06);caja(0,9.35,-6,1.7,.14,.16,1);cil(1.5,8.2,-5.6,.16,.35,0)
# --- cuatro contenedores atravesados (azul: van sueltos)
for i in range(4):
    z=-1.9+i*2.42;caja(0,CUB+.05,z,5.6,2.2,2.3,2)
    for x in np.arange(-2.6,2.7,.4):
        for k in(1,-1):caja(x,CUB+.15,z+k*1.15,.05,2.0,.04,1)
        caja(x,CUB+2.25,z,.05,.02,2.2,1)
    for k in(1,-1):
        caja(k*2.8,CUB+.12,z,.04,2.06,.05,1)
        for q in(-.75,-.35,.35,.75):caja(k*2.8,CUB+.2,z+q,.05,1.9,.035,1)
caja(0,CUB+.02,1.73,6.1,.06,10.0,1)
# --- proa: molinete, bitas, escotilla y palo
yp=CUB+.75
cil(0,yp,11,.1,9-yp);barra((-.8,7.6,11),(.8,7.6,11),.05);caja(0,8.2,11,.3,.3,.3,1);barra((0,8.6,11),(0,yp,8.9),.02,1)
caja(0,yp,9.4,1.5,.45,.6,1);cil(-1.0,yp,9.4,.22,.55,1);cil(1.0,yp,9.4,.22,.55,1)
for s in(1,-1):
    for z in(-11.6,-10.9):cil(s*2.35,CUB,z,.14,.5,1)
caja(0,CUB,-11.4,1.1,.4,.9,1)
# --- barandas: popa, techos
def baranda(L,y,alto=.85):
    for a,b in zip(L,L[1:]):
        for h in(alto,alto*.5):barra((a[0],y+h,a[1]),(b[0],y+h,b[1]),.032)
        m=max(1,int(round(np.hypot(b[0]-a[0],b[1]-a[1])/1.0)))
        for i in range(m+1):x=a[0]+(b[0]-a[0])*i/m;z=a[1]+(b[1]-a[1])*i/m;barra((x,y,z),(x,y+alto,z),.032)
baranda([(-2.5,-4.9),(-2.5,-10),(2.5,-10),(2.5,-4.9)],6.05,.75);baranda([(-2,-5),(-2,-9),(2,-9),(2,-5),(-2,-5)],8.2,.6)
A=np.array(T,float)
if __name__=='__main__':
    q=A[:,:9].reshape(-1,3);print('triángulos',len(A),'ancho alto largo',np.ptp(q,0).round(2),q.min(0).round(2),q.max(0).round(2))
    F={k:P.F[k] for k in P.F.files};F['barco']=A;P.F=F;P.V['barco']=0;P.FIG['barco']='barco'
    I,m=P.lamina('barco');S='/home/claude/plantillas-vehiculos';os.makedirs(S,exist_ok=True)
    for f in(f'{S}/4-plantilla-barco.png',os.path.join(P.AQ,'laminas/4-plantilla-barco.png')):I.save(f)
    j=os.path.join(P.AQ,'plantillas.json');J=json.load(open(j));J['barco']={k:v for k,v in m.items() if k!='caja'};json.dump(J,open(j,'w'),indent=1);print(J['barco'])
    # hoja de medidas para el dueño
    W,H=P.W,P.H;f=lambda t:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',t);O=Image.new('RGB',(W,H+110),(27,28,24));O.paste(I,(0,110));d=ImageDraw.Draw(O)
    d.text((42,16),'4. Barco de carga',font=f(42),fill='#ffc53d');d.text((42,70),f"Largo {m['largo']:.1f} m   ·   Ancho {m['ancho']:.1f} m   ·   Alto {m['alto']:.1f} m",font=f(24),fill='white')
    k=m['escala'];C=m['centros'];a,b=q.min(0),q.max(0)
    def cota(p,r,t):
        h=p[1]==r[1];d.line([p,r],fill='white',width=3)
        for e in(p,r):d.line([(e[0],e[1]-9),(e[0],e[1]+9)] if h else [(e[0]-9,e[1]),(e[0]+9,e[1])],fill='white',width=3)
        w=d.textlength(t,font=f(22));x,y=(p[0]+r[0])/2,(p[1]+r[1])/2;d.rectangle([x-w/2-7,y-16,x+w/2+7,y+16],fill=(12,60,28));d.text((x,y),t,font=f(22),fill='white',anchor='mm')
    lx,ly=C['lado'];fx,fy=C['frente'];ly+=110;fy+=110
    cota((lx-b[2]*k,ly-a[1]*k+22),(lx-a[2]*k,ly-a[1]*k+22),f"{m['largo']:.1f} m de largo");cota((fx+a[0]*k,fy-a[1]*k+22),(fx+b[0]*k,fy-a[1]*k+22),f"{m['ancho']:.1f} m");X=fx-b[0]*k-24;cota((X,fy-b[1]*k),(X,fy-a[1]*k),f"{m['alto']:.1f} m")
    for v,t,x,y in(('lado','Lado izquierdo',46,ly-b[1]*k-60),('arriba','Desde arriba',46,C['arriba'][1]+110-a[0]*k+14),('frente','Frente',fx+44,fy-b[1]*k-4),('atras','Atrás',fx+44,C['atras'][1]+110-b[1]*k-4)):d.text((x,y),t,font=f(22),fill='#ffe9a8')
    O.save(f'{S}/4-medidas-barco-solo-para-ti.jpg',quality=92)
