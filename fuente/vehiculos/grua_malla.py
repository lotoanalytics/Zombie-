"""Arma la grúa del muelle con el diseño del dueño (disenos/grua.jpg) sobre la figura de grua.py. Partes: torre (se estira según la altura), arriba y cuelga (se mece).
Uso: python3 grua_malla.py ../../publico/p"""
import sys,os
import numpy as np,cv2
from scipy import ndimage as nd
from comun import *
AQ=os.path.dirname(os.path.abspath(__file__))
IM=cv2.cvtColor(cv2.imread(os.path.join(AQ,'disenos/grua.jpg')),cv2.COLOR_BGR2RGB);a=IM.astype(np.float32)
verde=(a[...,1]>a[...,0]+40)&(a[...,1]>a[...,2]+30);fondo=nd.binary_dilation(verde,iterations=2);f=nd.distance_transform_edt(fondo,return_distances=False,return_indices=True)
L=a[f[0],f[1]].copy();L[...,1]=np.minimum(L[...,1],np.maximum(L[...,0],L[...,2])+4)
AW,AH=1100,760;T=np.zeros((AH,AW,3),np.float32)+60;BR=np.full((AH,AW),235.,np.float32);EX={};cx=cy=fila=0
def suma(n,im,br=235):
    global cx,cy,fila
    h,w=im.shape[:2]
    if cx+w+4>AW:cx=0;cy+=fila+4;fila=0
    assert cy+h+4<=AH,n
    T[cy:cy+h+4,cx:cx+w+4]=np.pad(im,((2,2),(2,2),(0,0)),'edge');BR[cy:cy+h+4,cx:cx+w+4]=br if np.isscalar(br) else np.pad(br,2,'edge');EX[n]=(cx+2,cy+2,w,h);cx+=w+6;fila=max(fila,h+2)
def corte(n,x0,y0,x1,y1,s=4,vid=()):
    im=nitida(L[y0:y1,x0:x1],s);b=np.full(im.shape[:2],235.,np.float32)
    for p,q,r,t in vid:b[(q-y0)*s:(t-y0)*s,(p-x0)*s:(r-x0)*s]=90
    suma(n,im,b)
r=np.random.default_rng(4)
def ruido(h,w,s):q=nd.gaussian_filter(r.normal(0,1,(h,w)),s);return q/q.std()
am=np.median(L[270:640,570:577].reshape(-1,3),0);AJ=np.array([.95,.83,.98]);am=am*AJ;m_=(L[...,0]>L[...,2]*1.6)&(L[...,1]>L[...,2]*1.25);L=np.where(m_[...,None],L*AJ,L)   # la luz del juego pone el mostaza como limón: se compensa
def hierro(col,ox=1.45):
    """8 metros de perfil pintado: orillas gastadas, óxido y chorreras"""
    h,w=22,1080;X=np.full((h,w,3),1.)*col;X*=(1+.05*ruido(h,w,(1,12)))[...,None]*(1+.03*ruido(h,w,.6))[...,None];X[:2]*=1.22;X[2:4]*=1.08;X[-3:]*=.66
    m=np.clip((ruido(h,w,(2,5))+.35*ruido(h,w,1)-ox)*1.8,0,.9)[...,None];return(X*(1-m)+np.array([92,56,34.])*m).clip(0,255)
suma('am1',hierro(am*1.06));suma('am2',hierro(am*.98,1.25));suma('osc',hierro(np.array([62,60,58.]),1.5))
corte('cabL',514,146,562,205,4,[(516,151,543,199),(546,151,561,182)]);corte('cabF',902,150,945,203,4,[(904,154,943,199)]);corte('cajaL',208,346,256,380,4);suma('cajaA',(lambda q:np.where((np.arange(q.shape[0])[:,None]<7)[...,None]|(np.arange(q.shape[0])[:,None]>q.shape[0]-8)[...,None],q*.6,q*.95))(nitida(L[349:376,214:250],4)))
corte('peso',1010,117,1066,174,3);corte('pesoL',782,117,801,174,3);corte('pesoA',782,727,801,784,3);corte('gancho',226,296,238,316,4)
corte('piso',738,740,778,771,4);corte('motor',698,117,736,136,4);corte('baseL',560,668,635,678,4);corte('baseA',560,718,634,725,4)
suma('amP',np.clip(np.full((40,40,3),1.)*am*(1+.04*ruido(40,40,2))[...,None],0,255));suma('oscP',np.full((20,20,3),1.)*np.array([48,47,46]));suma('vid',np.full((20,20,3),1.)*np.array([44,56,58]),90)
ex=lambda n,u=.5,v=.5:((EX[n][0]+.5+np.clip(u,0,1)*(EX[n][2]-1))/AW,(EX[n][1]+.5+np.clip(v,0,1)*(EX[n][3]-1))/AH)
def barra(M,a,b,r_,n='am1'):
    a,b=np.array(a,float),np.array(b,float);d=b-a;l=np.linalg.norm(d);d/=l;u=np.cross(d,(0,1,0) if abs(d[1])<.9 else (0,0,1));u/=np.linalg.norm(u);v=np.cross(d,u);o=r.random()*max(0,1-l/8)
    for p,q in((u,v),(v,-u),(-u,-v),(-v,u)):M.pieza();M.quad([a+(p+q)*r_,b+(p+q)*r_,b+(p-q)*r_,a+(p-q)*r_],[ex(n,o,0),ex(n,o+l/8,0),ex(n,o+l/8,1),ex(n,o,1)],p)
def caja(M,x,y,z,w,h,d,c,sin=''):
    """c: textura de cada lado, o una sola"""
    c=c if isinstance(c,dict) else {k:c for k in('x','y','z')};q=lambda k:c.get(k,c.get(k[0],'oscP'))
    X=lambda p:((p[2]-z)/d+.5);Y=lambda p:1-(p[1]-y)/h;Z=lambda p:(p[0]-x)/w+.5
    M.caja(x-w/2,x+w/2,y,y+h,z-d/2,z+d/2,{'x+':lambda p:ex(q('x+'),1-X(p),Y(p)),'x-':lambda p:ex(q('x-'),1-X(p),Y(p)),'z+':lambda p:ex(q('z+'),Z(p),Y(p)),'z-':lambda p:ex(q('z-'),1-Z(p),Y(p)),'y+':lambda p:ex(q('y+'),1-X(p),Z(p)),'y-':lambda p:ex(q('y-') if 'y-' in c else 'oscP',X(p),Z(p))},0,sin)
nueva=lambda:Malla(None,(0,0),(0,0));YT,PL=17.1,17.7;an=lambda y:1.0-.25*y/YT;E4=[(-1,-1),(1,-1),(1,1),(-1,1)];pares=list(zip(E4,E4[1:]+E4[:1]))
# --- torre
M=nueva();caja(M,0,0,0,2.6,.45,2.6,{'x':'baseL','z':'baseL','y':'baseA'},'y-')
N=9;ys=np.linspace(.75,YT,N+1)
for p,q in E4:
    caja(M,p,.45,q,.44,.12,.44,'osc','y-');Y=[.45]+list(ys)
    for y0,y1 in zip(Y,Y[1:]):barra(M,(p*an(y0),y0,q*an(y0)),(p*an(y1),y1,q*an(y1)),.10)
    for y in ys[1:-1]:caja(M,p*an(y),y-.17,q*an(y),.245,.34,.245,'amP','y+ y-')
for i in range(N+1):
    y=ys[i];w=an(y)
    for (p,q),(c,d) in pares:
        barra(M,(p*w,y,q*w),(c*w,y,d*w),.055,'am2')
        if i<N:
            y2=ys[i+1];v=an(y2);A,B=((p*w,y,q*w),(c*v,y2,d*v)) if i%2 else ((c*w,y,d*w),(p*v,y2,q*v));barra(M,A,B,.05,'am2')
zb=lambda y:-an(y)-.10
for s in(-.24,.24):
    Y=np.linspace(.5,YT,4)
    for y0,y1 in zip(Y,Y[1:]):barra(M,(s,y0,zb(y0)),(s,y1,zb(y1)),.032,'osc')
for y in np.arange(.8,YT,.42):barra(M,(-.24,y,zb(y)),(.24,y,zb(y)),.02,'osc')
TORRE=M
# --- de la corona para arriba (y=0 es el tope de la torre)
M=nueva();o=YT;Q=lambda p:(p[0],p[1]-o,p[2]);ba=lambda a_,b_,r_,n='am1':barra(M,Q(a_),Q(b_),r_,n);cj=lambda x,y,z,w,h,d,c,sin='':caja(M,x,y-o,z,w,h,d,c,sin)
cj(0,YT,0,1.9,.28,1.9,'osc');cj(0,YT+.28,0,1.6,.32,1.6,'amP')
cj(0,15.55,1.95,1.5,1.95,1.6,{'x+':'cabL','x-':'cabL','z+':'cabF','z-':'amP','y':'amP'});cj(0,17.5,1.95,1.62,.1,1.72,'amP')
def larguero(z0,z1,n,alto):
    Z=np.linspace(z0,z1,n+1);t=lambda z:PL+alto*(1 if abs(z)<abs(z1)-1.6 else .45)
    for a_,b_ in zip(Z,Z[1:]):
        m=(a_+b_)/2;tm=(t(a_)+t(b_))/2;ba((0,t(a_),a_),(0,t(b_),b_),.07)
        for s in(1,-1):ba((s*.55,PL,a_),(s*.55,PL,b_),.07);ba((s*.55,PL,a_),(0,tm,m),.04,'am2');ba((0,tm,m),(s*.55,PL,b_),.04,'am2')
        ba((-.55,PL,a_),(.55,PL,a_),.04,'am2');ba((-.55,PL,a_),(.55,PL,b_),.035,'am2')
    ba((-.55,PL,z1),(.55,PL,z1),.07)
    for s in(1,-1):ba((s*.55,PL,z1),(0,t(z1),z1),.045)
larguero(.5,13.93,9,1.0)
cj(0,PL-.09,-4.4,1.25,.16,7.6,{'x':'am1','z':'amP','y':'piso','y-':'amP'})
for s in(1,-1):
    for h in(.45,.9):ba((s*.6,PL+h,-.8),(s*.6,PL+h,-5.6),.024,'am2')
    for z in np.linspace(-.8,-5.6,6):ba((s*.6,PL,z),(s*.6,PL+.9,z),.024,'am2')
cj(0,PL+.07,-3.9,.85,.7,1.3,'motor','y-');cj(0,PL+.07,-2.55,.5,.45,.6,'motor','y-')
for i in range(3):
    z=-6.33-i*.74;cj(0,16.55,z,2.0,2.0,.70,{'x':'pesoL','z':'peso','y':'pesoA','y-':'pesoL'})
    for s in(.5,-.5):ba((s,18.55,z-.12),(s,18.68,z),.025,'osc');ba((s,18.68,z),(s,18.55,z+.12),.025,'osc')
for p,q in E4:ba((p*.62,PL,q*.62),(p*.08,20.95,q*.08),.065)
for y in(18.75,19.8):
    k=.62+(.08-.62)*(y-PL)/(20.95-PL)
    for (p,q),(c,d) in pares:ba((p*k,y,q*k),(c*k,y,d*k),.04,'am2')
cj(0,20.85,0,.42,.25,.42,'osc')
for z in(5.2,10.4):ba((0,20.95,.1),(0,PL+1,z),.028,'osc')
for s in(1,-1):ba((s*.1,20.95,-.1),(s*.55,PL+.05,-6.0),.028,'osc')
cj(0,PL-.32,12,1.3,.24,1.0,'osc');ARR=M
# --- lo que cuelga (y=0 es el carrito)
M=nueva();o=PL-.3;z0=12;W=lambda p:(p[0],p[1]-o,p[2]-z0);b2=lambda a_,b_,r_,n='osc':barra(M,W(a_),W(b_),r_,n)
for s in(1,-1):b2((s*.14,PL-.3,12),(s*.14,12.55,12),.022)
caja(M,0,12-o,0,.42,.62,.30,'gancho');b2((0,12.0,12),(0,11.62,12),.06)
for p,q in E4:b2((0,11.65,12),(p*.72,11.0,12+q*.72),.02)
caja(M,0,9.8-o,0,1.6,1.2,1.6,{'x':'cajaL','z':'cajaL','y':'cajaA'});CU=M
guarda('grua',{'torre':TORRE,'arriba':ARR,'cuelga':CU},T,BR.astype(np.uint8),sys.argv[1] if len(sys.argv)>1 else os.path.join(AQ,'../../publico/p'),1700)
