"""Figura y lámina de la grúa del muelle (M.grua, en 3b-lugares.js). Mismo largo, ancho y alto, pero con forma de grúa torre de verdad: torre y pluma en celosía, cabina, contrapeso y tirantes.
Corre: python3 grua.py  ->  laminas/5-plantilla-grua.png, /home/claude/plantillas-vehiculos/ y plantillas.json"""
import numpy as np,json,os
import plantillas as P,barco as BA
from PIL import Image,ImageDraw,ImageFont
T=BA.T;T.clear();caja,barra,quad=BA.caja,BA.barra,BA.quad
YT=17.1;PL=17.7;an=lambda y:1.0-.25*y/YT      # medio ancho de la torre a esa altura
E4=[(-1,-1),(1,-1),(1,1),(-1,1)]
# base y torre
caja(0,0,0,2.6,.45,2.6);
for a,b in E4:caja(a*1.0,.45,b*1.0,.42,.14,.42,1)
for a,b in E4:barra((a*an(.45),.45,b*an(.45)),(a*an(YT),YT,b*an(YT)),.10)
N=9;ys=np.linspace(.75,YT,N+1)
for i in range(N+1):
    y=ys[i];w=an(y)
    for (a,b),(c,d) in zip(E4,E4[1:]+E4[:1]):
        barra((a*w,y,b*w),(c*w,y,d*w),.06)
        if i<N:
            y2=ys[i+1];v=an(y2);barra((a*w,y,b*w),(c*v,y2,d*v),.055) if i%2 else barra((c*w,y,d*w),(a*v,y2,b*v),.055)
# escalera, por atrás
zb=lambda y:-an(y)-.10
for s in(-.24,.24):barra((s,.5,zb(.5)),(s,YT,zb(YT)),.04,1)
for y in np.arange(.8,YT,.42):barra((-.24,y,zb(y)),(.24,y,zb(y)),.03,1)
# corona giratoria y cabina
caja(0,YT,0,1.9,.28,1.9,1);caja(0,YT+.28,0,1.6,.32,1.6)
caja(.0,15.55,1.95,1.5,1.95,1.6);caja(0,17.5,1.95,1.62,.1,1.72,1);caja(0,16.35,2.76,1.26,.95,.05,1)
for s in(1,-1):caja(s*.76,16.35,2.2,.05,.95,.9,1);caja(s*.76,15.65,1.42,.05,1.7,.5,1)
caja(0,15.75,2.76,1.26,.4,.05,1)
# pluma en celosía
def larguero(z0,z1,n,h,alto=1.0):
    Z=np.linspace(z0,z1,n+1);t=lambda z:PL+alto*(1 if abs(z)<abs(z1)-1.6 else .45)
    for s in(1,-1):barra((s*.55,PL,z0),(s*.55,PL,z1),.075)
    for a,b in zip(Z,Z[1:]):
        barra((0,t(a),a),(0,t(b),b),.075)
        m=(a+b)/2
        for s in(1,-1):barra((s*.55,PL,a),(0,t(m) if t(a)==t(b) else (t(a)+t(b))/2,m),.045);barra((0,t(m) if t(a)==t(b) else (t(a)+t(b))/2,m),(s*.55,PL,b),.045)
        barra((-.55,PL,a),(.55,PL,a),.045);barra((-.55,PL,a),(.55,PL,b),.04)
    barra((-.55,PL,z1),(.55,PL,z1),.075);barra((.55,PL,z1),(0,t(z1),z1),.05);barra((-.55,PL,z1),(0,t(z1),z1),.05)
larguero(.5,13.93,9,1)
# contrapluma: pasillo, baranda, motor y contrapeso
caja(0,PL-.09,-4.4,1.25,.16,7.6)
for s in(1,-1):
    for h in(.45,.9):barra((s*.6,PL+h,-.8),(s*.6,PL+h,-5.6),.03)
    for z in np.linspace(-.8,-5.6,6):barra((s*.6,PL,z),(s*.6,PL+.9,z),.03)
caja(0,PL+.07,-3.9,.85,.75,1.3,1);caja(0,PL+.07,-2.55,.5,.5,.6,1)
for i in range(3):caja(0,16.55,-6.33-i*.74,2.0,2.0,.68);
for z in(-6.70,-7.44):caja(0,16.55,z,1.9,1.94,.06,1)
# punta y tirantes
for a,b in E4:barra((a*.62,PL,b*.62),(a*.08,20.95,b*.08),.07)
for y in(18.75,19.8):
    k=.62+(.08-.62)*(y-PL)/(20.95-PL)
    for (a,b),(c,d) in zip(E4,E4[1:]+E4[:1]):barra((a*k,y,b*k),(c*k,y,d*k),.045)
caja(0,20.85,0,.42,.25,.42,1)
for z,y in((5.2,PL+1.0),(10.4,PL+1.0)):barra((0,20.95,.1),(0,y,z),.04,1)
for s in(1,-1):barra((s*.1,20.95,-.1),(s*.55,PL+.05,-6.0),.04,1)
# carrito, y lo que cuelga (azul: se mueve)
caja(0,PL-.32,12,1.3,.24,1.0,1)
for s in(1,-1):barra((s*.14,PL-.3,12),(s*.14,12.55,12),.035,2)
caja(0,12.0,12,.55,.6,.34,2);barra((0,12.0,12),(0,11.62,12),.07,2)
for a,b in E4:barra((0,11.65,12),(a*.72,11.0,12+b*.72),.03,2)
caja(0,9.8,12,1.6,1.2,1.6,2)
for s in(1,-1):
    for d in(-.45,.45):caja(d,9.8,12+s*.81,.08,1.2,.03,1);caja(s*.81,9.8,12+d,.03,1.2,.08,1)
A=np.array(T,float);W,H,SS=P.W,P.H,P.SS
def lamina():
    q=A[:,:9].reshape(-1,3);a,b=q.min(0),q.max(0);an_,al,la=b-a;M,G=42,44
    k=np.floor(min((W-2*M-2*G)/(la+2*an_),(H-2*M-G)/(al+an_))*2)/2
    x0=(W-(la+2*an_)*k-2*G)/2;y0=(H-(al+an_)*k-G)/2;x1=x0+la*k+G+an_*k/2
    C={'lado':(x0+b[2]*k,y0+b[1]*k),'arriba':(x0+b[2]*k,y0+al*k+G-a[0]*k),'frente':(x1,y0+b[1]*k),'atras':(x1+an_*k+G,y0+b[1]*k)}
    im=np.zeros((H*SS,W*SS,3));im[:]=P.VERDE;zb_=np.full((H*SS,W*SS),-1e9);ids=np.zeros((H*SS,W*SS))
    for v,(cx,cy) in C.items():P.pinta(im,zb_,ids,A,v,cx,cy,k)
    e=np.zeros(zb_.shape,bool)
    for ax in(0,1):
        g=np.abs(np.diff(zb_,axis=ax))>.12
        if ax==0:e[1:][g]=1
        else:e[:,1:][g]=1
    im[e&~(zb_<-1e8)]*=.6
    return Image.fromarray(im.clip(0,255).astype('u1')).resize((W,H),Image.LANCZOS),k,C,a,b
if __name__=='__main__':
    I,k,C,a,b=lamina();d_=b-a;print(len(A),d_.round(2),a.round(2),b.round(2),k)
    S='/home/claude/plantillas-vehiculos';os.makedirs(S,exist_ok=True)
    for f in(f'{S}/5-plantilla-grua.png',os.path.join(P.AQ,'laminas/5-plantilla-grua.png')):I.save(f)
    j=os.path.join(P.AQ,'plantillas.json');J=json.load(open(j));J['grua']=dict(escala=float(k),centros={v:[round(float(x),1),round(float(y),1)] for v,(x,y) in C.items()},largo=round(float(d_[2]),2),ancho=round(float(d_[0]),2),alto=round(float(d_[1]),2));json.dump(J,open(j,'w'),indent=1)
    f=lambda t:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',t);O=Image.new('RGB',(W,H+110),(27,28,24));O.paste(I,(0,110));d=ImageDraw.Draw(O)
    d.text((42,16),'5. Grúa del muelle',font=f(42),fill='#ffc53d');d.text((42,70),f"Largo {d_[2]:.1f} m   ·   Ancho {d_[0]:.1f} m   ·   Alto {d_[1]:.1f} m",font=f(24),fill='white')
    def cota(p,r,t):
        h=p[1]==r[1];d.line([p,r],fill='white',width=3)
        for e in(p,r):d.line([(e[0],e[1]-9),(e[0],e[1]+9)] if h else [(e[0]-9,e[1]),(e[0]+9,e[1])],fill='white',width=3)
        w=d.textlength(t,font=f(22));x,y=(p[0]+r[0])/2,(p[1]+r[1])/2;d.rectangle([x-w/2-7,y-16,x+w/2+7,y+16],fill=(12,60,28));d.text((x,y),t,font=f(22),fill='white',anchor='mm')
    lx,ly=C['lado'];ly+=110;fx=C['frente'][0];ax=C['atras'][0];cota((lx-b[2]*k,ly+20),(lx-a[2]*k,ly+20),f"{d_[2]:.1f} m de largo");X=lx-a[2]*k-14;cota((X,ly-b[1]*k),(X,ly),f"{d_[1]:.1f} m");cota((fx+a[0]*k,ly+22),(fx+b[0]*k,ly+22),f"{d_[0]:.1f} m")
    for t,x,y in(('Lado izquierdo',46,ly-b[1]*k),('Desde arriba',lx-6*k,C['arriba'][1]+110+b[0]*k+4),('Frente',fx-40,ly+46),('Atrás',ax-34,ly+46)):d.text((x,y),t,font=f(22),fill='#ffe9a8')
    O.save(f'{S}/5-medidas-grua-solo-para-ti.jpg',quality=92)
