"""Arma el helicóptero con el diseño del dueño (disenos/helicoptero.jpg): puerta corrediza abierta de los dos lados, cabina por dentro y aspas aparte.
Uso: python3 heli.py ../../publico/p"""
import sys,os
import numpy as np,cv2
from scipy import ndimage as nd
from comun import *
AQ=os.path.dirname(os.path.abspath(__file__));K=84.09;S=2;R2=np.pi*2
IM=cv2.cvtColor(cv2.imread(os.path.join(AQ,'disenos/helicoptero.jpg')),cv2.COLOR_BGR2RGB)
C={'lado':(340.5,464.35),'arriba':(340.5,615.8),'frente':(1061.0,398.6),'atras':(1061.0,798.4)}
def uv(v,p):
    x,y,z=p;a,b=C[v];return {'lado':(a-z*K,b-y*K),'arriba':(a-z*K,b+x*K),'frente':(a+x*K,b-y*K),'atras':(a-x*K,b-y*K)}[v]
lad=lambda X,Y:(60+X/3,100+Y/3)      # recorte ampliado x3 del lado
arr=lambda X,Y:(60+X/3,490+Y/3)
fre=lambda X,Y:(930+X/3,40+Y/3)
a=IM.astype(np.float32)
# el verde del fondo y el que se cuela por los vidrios
verde=(a[...,1]>a[...,0]+45)&(a[...,1]>a[...,2]+35);fondo=nd.binary_dilation(verde,iterations=2)
fila=nd.distance_transform_edt(fondo,return_distances=False,return_indices=True);limpia=a[fila[0],fila[1]].copy()
g=limpia[...,1];tope=np.maximum(limpia[...,0],limpia[...,2])+5;limpia[...,1]=np.minimum(g,tope)
al=np.full(limpia.shape[:2],235,np.uint8)
def pol(f,P,v=90):cv2.fillPoly(al,[np.round(np.array([f(*q) for q in P])).astype(np.int32)],v)
pol(lad,[(125,640),(200,560),(385,470),(385,495),(255,690),(245,800),(125,812)]);pol(lad,[(310,690),(390,522),(518,514),(518,660),(322,698)]);pol(lad,[(600,528),(668,528),(668,652),(600,652)]);pol(lad,[(1020,530),(1204,530),(1208,650),(1020,650)])
for m in(0,1):
    q=(lambda X:786-X) if m else (lambda X:X)
    pol(fre,[(q(X),Y) for X,Y in((175,770),(167,680),(200,480),(230,456),(380,450),(380,600),(250,640),(225,775))]);pol(fre,[(q(X),Y) for X,Y in((116,658),(140,502),(160,502),(152,678))])
    r=(lambda Y:756-Y) if m else (lambda Y:Y)
    pol(arr,[(X,r(Y)) for X,Y in((130,363),(130,216),(250,152),(368,182),(384,200),(384,363))]);pol(arr,[(X,r(Y)) for X,Y in((412,188),(536,188),(536,264),(412,264))])
OX,OY,AW,AH=62,40,1124,765;HX=120
base=np.dstack([limpia,al.astype(np.float32)])[OY:OY+AH,OX:OX+AW]
EX={};f2=np.zeros((HX,AW,4),np.float32);f2[...,:3]=(30,31,34);f2[...,3]=215;x=0
def suma(n,im,br=215):
    global x
    h,w=im.shape[:2];f2[:h,x:x+w,:3]=im;f2[:h+2,x:x+w,3]=br
    if x+w+2<AW:f2[:h,x+w:x+w+2,:3]=im[:,-1:]
    f2[h:h+2,x:x+w,:3]=im[-1:];EX[n]=(x,AH,w,h);x+=w+4
def corte(n,f,X0,Y0,X1,Y1,k=1,esc=1):
    u0,v0=[int(round(c)) for c in f(X0,Y0)];u1,v1=[int(round(c)) for c in f(X1,Y1)];im=limpia[v0:v1,u0:u1]*k
    if esc>1:im=cv2.resize(im,None,fx=esc,fy=esc,interpolation=cv2.INTER_CUBIC)
    suma(n,im)
corte('chapa',lad,862,508,962,636,1.7,2);corte('panel',lad,766,518,828,820,1.7);corte('lona',lad,862,648,944,716,1.9,3);
def lamina(h,w):
    """piso de chapa antirresbalante: rombitos en relieve, juntas, tornillos y desgaste en el paso"""
    X=np.full((h,w,3),1.,np.float32)*np.array([84,87,92.]);y,x=np.mgrid[0:h,0:w].astype(np.float32);r=np.random.default_rng(9)
    for ox,oy,s in((0,0,1),(9,9,-1)):
        u=(x+ox)%18-9;v=(y+oy)%18-9;d=np.abs(u*.707+s*v*.707)/6.2+np.abs(-s*u*.707+v*.707)/2.1;k=np.clip((1-d)*2.2,0,1);X+=k[...,None]*34;d2=np.abs((u-1)*.707+s*(v-1.4)*.707)/6.2+np.abs(-s*(u-1)*.707+(v-1.4)*.707)/2.1;X-=(np.clip((1-d2)*2.2,0,1)*(1-k))[...,None]*30
    m=nd.gaussian_filter(r.normal(0,1,(h,w)),14)*14*2.2;X*=np.clip(1+m*.16,.72,1.22)[...,None]
    for c in range(0,w,w//3):X[:,max(0,c-1):c+2]*=.38;X[:,c+2:c+4]*=1.2
    for c in(0,h//2,h-3):X[c:c+3]*=.42
    for a in range(12,w,36):
        for b in(9,h//2-9,h//2+11,h-12):cv2.circle(X,(a,b),3,(128,130,134),-1);cv2.circle(X,(a,b),3,(44,45,48),1)
    return X
suma('piso',lamina(116,330));corte('cojin',arr,860,132,960,164,1.35,2);corte('escape',lad,1186,342,1300,390,1,1);corte('casco',lad,760,344,1010,420,1)
suma('negro',np.full((14,14,3),24.));suma('metal',np.full((14,14,3),62.)+np.array([0,1,4]));suma('pala',np.full((14,14,3),44.)+np.array([0,1,3]));suma('caqui',np.full((14,14,3),1.)*np.array([128,112,88]));suma('rojo',np.full((14,14,3),1.)*np.array([190,40,34]));suma('verdeL',np.full((14,14,3),1.)*np.array([40,170,80]))
todo=np.vstack([base,f2]);T=nitida(todo[...,:3],S);A=cv2.resize(todo[...,3],None,fx=S,fy=S,interpolation=cv2.INTER_LINEAR)
at=lambda u,v:((u-OX)/AW,(v-OY)/(AH+HX));vista=lambda v,p:at(*uv(v,p));ex=lambda n,fx,fy:((EX[n][0]+.5+np.clip(fx,0,1)*(EX[n][2]-1))/AW,(EX[n][1]+.5+np.clip(fy,0,1)*(EX[n][3]-1))/(AH+HX))
NEG,MET,PAL,CAQ=ex('negro',.5,.5),ex('metal',.5,.5),ex('pala',.5,.5),ex('caqui',.5,.5)
nueva=lambda:Malla(vista,NEG,MET);M=nueva()
def por(p,n,sec=None):
    """la vista que mira de frente a esa cara"""
    n=np.abs(n),n;q,s=n
    if s[1]<-.55 and q[1]>q[0]:
        return vista('lado',(0,p[1]+.10+.12*abs(p[0]),p[2]))
    if s[2]>.62 and p[2]>1.2:return vista('frente',p)
    if q[1]>q[0]*1.05 and s[1]>0:return vista('arriba',p)
    return vista('lado',p)
def forma(G,hacia,ao=None,uvf=None,k=0,M=None):
    M=M or globals()['M']
    for i in range(len(G)-1):
        for j in range(len(G[0])-1):
            P=[np.array(q,float) for q in(G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1])];c=np.mean(P,0);n=np.cross(P[2]-P[0],P[3]-P[1]);l=np.linalg.norm(n)
            if l<1e-9:continue
            n/=l;h=np.array(hacia(c) if callable(hacia) else hacia,float)
            if n@h<0:n=-n
            f=uvf or por;U=[f(p,n) for p in P];M.quad(P,U,h,k,[ao(p) for p in P] if ao else (1,1,1,1))
# ---------- fuselaje: los mismos cortes de la lámina ----------
TT=[[-6.05,.10,2.62,.15],[-5.6,.13,2.52,.19],[-3.4,.24,2.28,.29],[-2.0,.42,2.12,.42],[-1.45,.80,1.92,.72],[-1.05,1.10,1.78,.90],[-.55,1.20,1.74,.96],[.55,1.22,1.72,.98],[1.15,1.20,1.70,.98],[1.75,1.12,1.62,.92],[2.35,.95,1.48,.78],[2.85,.66,1.32,.55],[3.12,.36,1.22,.30],[3.20,.04,1.19,.03]]
TT=np.array(TT);sec=lambda z:[np.interp(z,TT[:,0],TT[:,c]) for c in(1,2,3)]
Y0,Y1=1.04,2.37;ZA,ZB=.541,-.529;PE=2.7
def lado_x(z,y):
    w,c,h=sec(z);h=h*(.92 if y<c else 1);return w*max(0,1-min(1,abs(y-c)/h)**PE)**(1/PE)
def anillo(z,k=1):
    """media vuelta por la izquierda, de abajo hacia arriba, con puntos fijos en el piso y el techo de la puerta"""
    w,c,h=sec(z);b,t=c-h*.92,c+h;ya=np.clip(Y0,b+(t-b)*.10,b+(t-b)*.45);yb=np.clip(Y1,b+(t-b)*.55,b+(t-b)*.90)
    ys=[];q=lambda a,b2,n,e:[a+(b2-a)*(i/n)**e for i in range(n)]
    ys=[b+(ya-b)*u for u in(0,.02,.10,.28,.60)]+[ya+(yb-ya)*i/8 for i in range(8)]+[t-(t-yb)*u for u in(1,.62,.34,.14,.04,0)]
    o=[]
    for i,y in enumerate(ys):
        X=0 if i in(0,len(ys)-1) else lado_x(z,y);o.append((X*k,c+(y-c)*k,z))
    return o
IA,IB=5,13   # filas del piso y del techo de la puerta
zs=sorted(set(list(TT[:,0])+[ZA,ZB,0,-1.25,-1.75,-2.7,-4.5,-5.0,.85,1.45,2.05,2.6,3.0,-.8]),reverse=True)
i0=len(M.t);M.pieza();G=[anillo(z) for z in zs]
cen=lambda c:(c[0],c[1]-sec(c[2])[1],.6 if c[2]>2.2 else 0)
for i in range(len(zs)-1):
    z=(zs[i]+zs[i+1])/2
    for j in range(len(G[0])-1):
        if ZB<z<ZA and IA<=j<IB:continue
        bajo=-1.58<z<ZB and IA<=j<IB   # lo que tapa la puerta corrida: se pinta con la vista de atrás
        forma([[G[i][j],G[i][j+1]],[G[i+1][j],G[i+1][j+1]]],cen,uvf=(lambda p,n:vista('atras',(p[0]*.90,p[1],0))) if bajo else None)
# canto de la puerta
M.pieza();X=lambda y,z=0:lado_x(z,y);bor=[(X(Y0,ZA),Y0,ZA)]+[(X(y,ZA),y,ZA) for y in np.linspace(Y0,Y1,7)[1:]]+[(X(y,ZB),y,ZB) for y in np.linspace(Y1,Y0,7)]+[(X(Y0,ZA),Y0,ZA)]
for p,q in zip(bor,bor[1:]):
    if np.allclose(p,q):continue
    M.quad([p,q,(q[0]-.07,q[1],q[2]),(p[0]-.07,p[1],p[2])],[MET]*4,(0,-((p[1]+q[1])/2-1.7),-(p[2]+q[2])/2))
# punta de la cola: tapa redonda, para que no se vea el hueco del tubo
M.pieza();w9,c9,h9=sec(-6.05);forma([[(np.sin(t)*w9*k,c9+(np.cos(t)*h9 if np.cos(t)>0 else np.cos(t)*h9*.92)*k,z) for t in np.linspace(0,np.pi,13)] for z,k in((-6.05,1),(-6.10,.93),(-6.145,.76),(-6.17,.48),(-6.18,0))],lambda c:(c[0],c[1]-c9,-.25),uvf=lambda p,n:MET)
# puerta corrida hacia atrás, un dedo por fuera del casco
M.pieza();zd=np.linspace(-.535,-1.575,6);xd=lambda z:np.interp(-z,[.535,1.0,1.575],[1.245,1.18,1.03]);GG=[[(xd(z)*(X(y)/1.22)**.9,y,z) for y in np.linspace(1.045,2.365,9)] for z in zd]
forma(GG,(1,0,0),uvf=lambda p,n:vista('lado',p));M.pieza();GI=[[(p[0]-.045,p[1],p[2]) for p in f] for f in GG];forma(GI,(-1,0,0),uvf=lambda p,n:ex('panel',(-.535-p[2])/1.04,(2.365-p[1])/1.32))
M.pieza()
for f,h in((lambda i:(GG[0][i],GI[0][i]),(0,0,1)),(lambda i:(GG[-1][i],GI[-1][i]),(0,0,-1))):
    for i in range(8):M.quad([f(i)[0],f(i+1)[0],f(i+1)[1],f(i)[1]],[MET]*4,h)
for j,h in((0,(0,-1,0)),(8,(0,1,0))):
    for i in range(5):M.quad([GG[i][j],GG[i+1][j],GI[i+1][j],GI[i][j]],[MET]*4,h)
# rieles, manilla y escalón
M.tubo((X(Y1)+.10,2.405,.54),(1.235,2.405,-1.16),.020,lambda p:MET,6);M.tubo((X(Y0)+.02,1.03,.54),(1.20,1.03,-.60),.018,lambda p:MET,6);M.caja(1.215,1.25,1.62,1.66,-.76,-.62,{n:'metal' for n in('x+','y+','y-','z+','z-')},sin='x-')
# piso, techo y mamparos de la cabina
D0,D1=.60,-1.02
M.pieza();forma([[(0,Y0-.002,z),(.6,Y0-.002,z),(X(Y0,min(.5,max(z,-.5)))-.012,Y0-.002,z)] for z in(D0,.3,0,-.3,D1+.42,D1)],(0,1,0),uvf=lambda p,n:ex('piso',(D0-p[2])/1.62,abs(p[0])/1.2),ao=lambda p:.72+.28*(p[0]/1.2))
M.pieza();forma([[(0,2.44,z),(.55,2.43,z),(X(Y1)-.03,Y1+.004,z)] for z in(D0,.2,-.4,D1)],(0,-1,0),uvf=lambda p,n:ex('chapa',abs(p[0])/1.1,(D0-p[2])/1.62),ao=lambda p:.55)
for zc,h,n in((D0,(0,0,-1),'panel'),(D1,(0,0,1),'chapa')):
    M.pieza();ys=np.linspace(Y0,2.40,7);zq=.5 if zc>0 else -.5
    forma([[(q*(X(min(y,Y1),zq)-.02),y,zc) for q in(0,.35,.7,1)] for y in ys],h,uvf=lambda p,nn,n=n:ex(n,.05+.9*((abs(p[0])*(1.6 if n=='panel' else .8))%1.0001),(2.40-p[1])/1.36),ao=lambda p:.62+.3*(abs(p[0])/1.2))
# banco de atrás con su lona, y patas
M.caja(0,1.08,1.46,1.53,-.98,-.56,{'y+':lambda p:ex('cojin',(p[0]*1.85)%1.0001,(-.56-p[2])/.42),'z+':'metal','x+':'metal','y-':'negro'},sin='x- z-');M.pieza();P=[(0,1.53,-.96),(1.06,1.53,-.96),(1.02,2.10,-1.0),(0,2.10,-1.0)];M.quad(P,[ex('lona',p[0]*.9,(2.10-p[1])/.57) for p in P],(0,0,1),ao=(.8,1,1,.8));M.tubo((0,2.11,-.99),(1.02,2.11,-.99),.018,lambda p:MET,6)
for xx in(.12,1.02):M.tubo((xx,1.05,-.60),(xx,1.46,-.60),.016,lambda p:MET,6);M.tubo((xx,1.05,-.94),(xx,1.46,-.60),.012,lambda p:MET,5)
M.tubo((X(1.5,.5)-.04,1.30,.585),(X(2.0,.5)-.05,2.0,.585),.017,lambda p:CAQ,6)   # asidero junto a la puerta
# patín: tubo largo con la punta doblada y sus dos patas
sk=[(1.32,.075,-1.35),(1.32,.07,1.95),(1.32,.14,2.25),(1.32,.32,2.48)]
for p,q in zip(sk,sk[1:]):M.tubo(p,q,.055,lambda p:at(*uv('lado',(0,np.clip(p[1],.045,.11)if p[2]<1.9 else p[1],np.clip(p[2],-1.33,2.44)))),10)
for z in(-.72,1.18):
    for p,q in(((.45,.96,z),(1.02,.70,z)),((1.02,.70,z),(1.32,.09,z))):M.tubo(p,q,.045,lambda p:MET,9)
    M.caja(1.24,1.40,.03,.135,z-.12,z+.12,{n:'metal' for n in('x+','x-','y+','y-','z+','z-')})
# lucecita de costado
M.caja(1.13,1.17,1.03,1.07,1.88,1.94,{n:(lambda p:ex('rojo',.5,.5)) for n in('x+','y+','z+','z-','y-')},2)
espejo(M,i0)
# capó del motor
M.pieza();Zc=[(-1.75,.16,.10),(-1.45,.40,.34),(-1.05,.52,.43),(-.7,.62,.50),(.0,.64,.53),(.3,.64,.54),(.62,.58,.50),(.85,.52,.44),(1.02,.34,.27),(1.15,.20,.12)];pw=lambda q:np.sign(q)*abs(q)**.7
G=[[(pw(np.sin(t))*w,2.46+pw(np.cos(t))*h*1.05+.04,z) for t in np.linspace(-np.pi/2,np.pi/2,15)] for z,w,h in Zc];forma(G,lambda c:(c[0],max(.05,c[1]-2.5),.25 if c[2]>.7 else -.2 if c[2]<-1.3 else 0))
i1=len(M.t)
# tomas de aire y escapes
M.pieza();G=[[(.44+np.sin(t)*r,2.82+np.cos(t)*r,z) for t in np.linspace(0,R2,17)] for z,r in((-.05,.10),(.30,.175),(.90,.19),(.925,.175),(.92,.145))];forma(G,lambda c:(c[0]-.44,c[1]-2.82,.3 if c[2]>.9 else 0),uvf=lambda p,n:vista('frente',p) if n[2]>.6 else por(p,n))
M.pieza();G=[[(.44+np.sin(t)*r,2.82+np.cos(t)*r,z) for t in np.linspace(0,R2,17)] for z,r in((.92,.145),(.74,.12),(.74,0))];forma(G,lambda c:(.44-c[0],2.82-c[1],.6),uvf=lambda p,n:NEG)
e0,e1=np.array((.40,2.84,-1.27)),np.array((.60,2.93,-1.86));d=(e1-e0)/np.linalg.norm(e1-e0);u1=np.cross(d,(0,1,0));u1/=np.linalg.norm(u1);v1=np.cross(d,u1);aro=lambda c,r:[tuple(c+(u1*np.cos(t)+v1*np.sin(t))*r) for t in np.linspace(0,R2,17)]
M.pieza();forma([aro(e0,.12),aro(e0+(e1-e0)*.5,.125),aro(e1,.13)],lambda c:c-e0-d*((c-e0)@d),uvf=lambda p,n:ex('escape',((p-e0)@d)/.63,.5+.5*n[1]));M.pieza();forma([aro(e1,.13),aro(e1,.108)],d,uvf=lambda p,n:MET);M.pieza();forma([aro(e1,.108),aro(e1-d*.3,.10),aro(e1-d*.3,0)],lambda c:e1-c+d*.3,uvf=lambda p,n:NEG)
# rendijas en relieve del costado del capó
espejo(M,i1)
# mástil con su plato
for A1,B1,r in(((0,3.0,.054),(0,3.08,.054),.17),((0,3.08,.054),(0,3.62,.054),.052),((0,3.24,.054),(0,3.30,.054),.13)):M.tubo(A1,B1,r,lambda p:MET,14)
for t in np.linspace(0,R2,5)[:-1]:M.tubo((.12*np.cos(t),3.06,.054+.12*np.sin(t)),(.115*np.cos(t),3.27,.054+.115*np.sin(t)),.012,lambda p:MET,5)
# collar de la cola
M.pieza();G=[[(np.sin(t)*r,2.36+np.cos(t)*r,z) for t in np.linspace(0,R2,21)] for z,r in((-3.68,.245),(-3.685,.30),(-4.10,.288),(-4.105,.235))];forma(G,lambda c:(c[0],c[1]-2.36,0))
# estabilizador con perfil
def perfil(P0,P1,g0,g1,uvf,h):
    """P: (borde de ataque, borde de salida); g: grueso"""
    U=[0,.03,.12,.35,.7,1];e=[0,.45,.85,1,.6,.08]
    for s in(1,-1):
        M.pieza();forma([[tuple(np.array(a0)+(np.array(b0)-np.array(a0))*u+np.array(h)*s*g*k*.5) for u,k in zip(U,e)] for (a0,b0),g in((P0,g0),(P1,g1))],np.array(h,float)*s,uvf=uvf)
    for (a0,b0),g,q in((P0,g0,-1),(P1,g1,1)):
        M.pieza();c=(np.array(a0)+np.array(b0))/2;o=np.array(P1[0])-np.array(P0[0]);A2=[np.array(a0)+(np.array(b0)-np.array(a0))*u+np.array(h)*g*k*.5 for u,k in zip(U,e)];B2=[np.array(a0)+(np.array(b0)-np.array(a0))*u-np.array(h)*g*k*.5 for u,k in zip(U,e)]
        for i in range(5):M.quad([A2[i],A2[i+1],B2[i+1],B2[i]],[MET]*4,o*q)
perfil(((-1.25,2.36,-4.265),(-1.25,2.36,-4.825)),((1.25,2.36,-4.265),(1.25,2.36,-4.825)),.08,.08,lambda p,n:vista('arriba',p),(0,1,0))
ly=lambda v:(464.35-v)/K;lz=lambda u:(340.5-u)/K;fin=lambda p,n:vista('lado',p)
perfil(((0,ly(240),lz(797)),(0,ly(240),lz(849))),((0,ly(125),lz(866)),(0,ly(125),lz(906))),.13,.10,fin,(1,0,0));perfil(((0,ly(258),lz(808)),(0,ly(255),lz(847))),((0,ly(299),lz(838)),(0,ly(299),lz(859))),.09,.07,fin,(1,0,0))
# luz de cola, antena, cámara de la barriga y caja
def bola(c,r,U,k=0,n=10):
    M.pieza();forma([[(c[0]+np.sin(t)*np.sin(f)*r,c[1]+np.cos(f)*r,c[2]+np.cos(t)*np.sin(f)*r) for t in np.linspace(0,R2,n+1)] for f in np.linspace(0,np.pi,7)],lambda q:q-np.array(c),uvf=U,k=k)
bola((0,4.115,-6.49),.05,lambda p,n:ex('rojo',.5,.5),2);M.tubo((0,2.58,-3.19),(0,3.0,-3.34),.012,lambda p:NEG,5);M.caja(-.16,.16,.80,.90,1.42,1.72,{n:'metal' for n in('x+','x-','y-','z+','z-')});M.tubo((0,.82,2.20),(0,.70,2.20),.07,lambda p:MET,9);bola((0,.655,2.21),.115,lambda p,n:vista('frente',(p[0],p[1],0)) if n[2]>.3 else MET)
# ---------- aspas ----------
R=nueva();R.tubo((0,-.06,0),(0,.10,0),.15,lambda p:MET,14);R.tubo((0,.10,0),(0,.17,0),.07,lambda p:MET,10)
def asp(m,L0,L1,w,g,n,eje,tors=.10):
    for q in range(n):
        t=q*R2/n;e=np.array((np.cos(t),0,np.sin(t)));o=np.array((-np.sin(t),0,np.cos(t)));up=np.array((0,1.,0))
        if eje=='x':e,o,up=[np.array((v[1],v[0],v[2])) for v in(e,o,up)]
        ls=[L0,L0+(L1-L0)*.07,L0+(L1-L0)*.5,L1*.90,L1*.901,L1];F=[]
        for l in ls:
            ww=w*(.45 if l==L0 else 1);inc=tors*(1-l/L1)+.03;ca,sa=np.cos(inc),np.sin(inc);oo=o*ca+up*sa;uu=up*ca-o*sa;dr=up*(-.055*(1-(l/L1))*0+.0)
            F.append([tuple(e*l+oo*(np.cos(b)*ww/2)+uu*(np.sin(b)*g*(1-.4*np.cos(b)))+dr) for b in np.linspace(0,R2,9)])
        for i in range(len(F)-1):
            m.pieza() if i in(0,3,4) else None;forma(F[i:i+2],lambda c,e=e:c-e*(c@e),uvf=lambda p,nn,i=i:(CAQ if i==4 and eje=='y' else ex('rojo',.5,.5) if i==4 else PAL),M=m)
        c=e*L1
        for i in range(8):m.tri([c,F[-1][i],F[-1][i+1]],[PAL]*3,e)
        if eje=='y':m.tubo(tuple(e*.10),tuple(e*(L0+.05)),.045,lambda p:MET,7);m.tubo(tuple(e*.30+o*.10-up*.05),tuple(e*.12+o*.12-up*.38),.012,lambda p:MET,5)
asp(R,.42,5.10,.34,.030,4,'y')
CO=nueva();CO.tubo((-.02,0,0),(.16,0,0),.055,lambda p:MET,9);asp(CO,.08,.68,.13,.014,4,'x')
guarda('heli',{'cuerpo':M,'aspas':R,'cola':CO},T,A,sys.argv[1] if len(sys.argv)>1 else os.path.join(AQ,'../../publico/p'),4500)
