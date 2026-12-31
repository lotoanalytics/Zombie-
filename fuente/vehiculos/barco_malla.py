"""Arma el barco de carga con el diseño del dueño (disenos/barco.jpg) sobre la figura de barco.py. Deja barco.js y barco.webp.
Uso: python3 barco_malla.py ../../publico/p"""
import sys,os
import numpy as np,cv2
from scipy import ndimage as nd
from comun import *
import barco as BA
AQ=os.path.dirname(os.path.abspath(__file__));E_=1248/1536;K=39.5*E_;S=2;R2=np.pi*2
IM=cv2.cvtColor(cv2.imread(os.path.join(AQ,'disenos/barco.jpg')),cv2.COLOR_BGR2RGB)
C={'lado':(606.8*E_,548.6*E_),'arriba':(606.8*E_,756.6*E_),'frente':(1304.5*E_,465.3*E_),'atras':(1304.5*E_,954.5*E_)}
def uv(v,p):
    x,y,z=p;a,b=C[v];return {'lado':(a-z*K,b-y*K),'arriba':(a-z*K,b+x*K),'frente':(a+x*K,b-y*K),'atras':(a-x*K,b-y*K)}[v]
a=IM.astype(np.float32);verde=(a[...,1]>a[...,0]+40)&(a[...,1]>a[...,2]+30);fondo=nd.binary_dilation(verde,iterations=2)
f=nd.distance_transform_edt(fondo,return_distances=False,return_indices=True);L=a[f[0],f[1]].copy();L[...,1]=np.minimum(L[...,1],np.maximum(L[...,0],L[...,2])+5)
bote=L[266:294,688:782].copy()
def px(v,z0,z1,y0,y1):
    """rectángulo en puntos de la imagen: z (o x) y altura"""
    P=[uv(v,(z0,y0,z0)),uv(v,(z1,y1,z1))];return[int(round(q)) for q in(min(P[0][0],P[1][0]),min(P[0][1],P[1][1]),max(P[0][0],P[1][0]),max(P[0][1],P[1][1]))]
def borra(m):
    global L
    L[:]=cv2.inpaint(L.clip(0,255).astype(np.uint8),m.astype(np.uint8)*255,4,cv2.INPAINT_TELEA).astype(np.float32)*m[...,None]+L*(1-m[...,None])
# lo que tapa las paredes se quita de la pintura, porque va como pieza aparte
v=L[281:309,772:798].copy();relleno(L,680,261,771,320,'h')
for y0,y1 in((503,534),(696,727)):   # los botes, vistos desde arriba: queda la cubierta sola
    relleno(L,682,y0,790,y1,'h')
for x in(695,733):L[281:309,x:x+26]=v
m=np.zeros(L.shape[:2])
for x0,x1,ys in((648,818,(228,239,251)),):   # baranda de abajo, de lado
    for y in ys:m[y-1:y+2,x0:x1]=1
for x in range(648,818):
    if (L[226:252,x].mean()<95) and not 747<x<775:m[226:253,x]=1
m[226:253,747:775]=0
for y in(558,570,581):m[y-1:y+2,980:1140]=1
m[556:583,1018:1044]=0
borra(m)
X0=int(C['frente'][0]);w=L[128:166,1098:1112].copy()
relleno(L,X0-5,120,X0+7,184,'h')
al=np.full(L.shape[:2],235,np.uint8)
for x0,y0,x1,y1 in((660,201,693,228),(697,201,730,228),(774,283,796,306),(697,283,719,306),(735,283,757,306),(1005,134,1024,162),(1029,134,1091,162),(1096,134,1115,162),(1077,536,1100,557),(998,616,1019,640),(1100,616,1121,640)):al[y0:y1,x0:x1]=95
OX,OY,AW,AH=70,30,1108,772;HX=96
base=np.dstack([L,al])[OY:OY+AH,OX:OX+AW];f2=np.zeros((HX,AW,4),np.float32);f2[...,:3]=60;f2[...,3]=235;EX={};x=0
def suma(n,im):
    global x
    h,w=im.shape[:2];assert h<=HX and x+w<=AW,n;f2[:h,x:x+w,:3]=im;f2[h:h+2,x:x+w,:3]=im[-1:]
    if x+w+2<AW:f2[:h,x+w:x+w+2,:3]=im[:,-1:]
    EX[n]=(x,AH,w,h);x+=w+4
suma('bote',bote)
# costado largo de cada contenedor: chapa ondulada con marco, cerrojos y óxido
def costado(col,sem):
    h,w=70,170;r=np.random.default_rng(sem);X=np.full((h,w,3),1.)*np.array(col,float);o=np.cos(np.arange(w)/w*R2*22);X*=(1+.17*np.clip(o*1.6,-1,1))[None,:,None]
    s=nd.gaussian_filter(r.normal(0,1,(h,w)),(7,1.2));s/=s.std();X*=(1+.05*s)[...,None];q=nd.gaussian_filter(r.normal(0,1,(h,w)),3.2);q/=q.std();ox=np.clip((q-1.35)*2.2,0,.8)[...,None];X=X*(1-ox)+np.array([98,62,42.])*ox
    M=np.array(col,float)*.72;X[:4]=M*1.15;X[-5:]=M*.8;X[:,:5]=M;X[:,-5:]=M;X[4:5]*=.6;X[-6:-5]*=.6
    for c in(0,w-6):
        for d in(0,h-6):X[d:d+6,c:c+6]=M*.7
    return X.clip(0,255)
for n,c,s in(('gris',(88,94,101),1),('amarillo',(178,138,62),2),('rojo',(150,66,58),3),('azul',(84,120,158),4)):suma(n,costado(c,s))
suma('casco',L[343:366,560:680]);suma('pared',L[262:276,790:812])
for n,c in(('metal',(82,82,80)),('negro',(20,20,21)),('oxido',(74,56,44)),('cap',(66,68,72)),('soga',(48,46,43)),('foco',(196,190,170))):suma(n,np.full((14,14,3),1.)*np.array(c))
todo=np.vstack([base,f2]);T=nitida(todo[...,:3],S);A=cv2.resize(todo[...,3],None,fx=S,fy=S,interpolation=cv2.INTER_LINEAR)
at=lambda u,v:((u-OX)/AW,(v-OY)/(AH+HX));vista=lambda v,p:at(*uv(v,p));ex=lambda n,a=.5,b=.5:((EX[n][0]+.5+np.clip(a,0,1)*(EX[n][2]-1))/AW,(EX[n][1]+.5+np.clip(b,0,1)*(EX[n][3]-1))/(AH+HX))
MET=ex('metal');NEG=ex('negro');M=Malla(vista,NEG,MET);pt,bo=BA.punto,BA.borda;Y0,CUB=BA.Y0,BA.CUB
cub=lambda u:CUB+.75*BA.sst(.77,.80,u)
U=np.concatenate([np.linspace(0,.09,5),np.linspace(.09,.7,12)[1:],np.linspace(.7,1,22)[1:]])
lado=lambda p:vista('lado',p)
for s in(1,-1):
    N=8;G=[[pt(u,Y0+(bo(u)-Y0)*i/N,s) for i in range(N+1)] for u in U]
    M.pieza();M.rejilla(G,lado,lambda c:(c[0] or s*.01,0,.3 if c[2]>9 else 0),0,lambda p:.72+.28*min(1,max(0,(p[1]-Y0)/1.6)))
    # borda: orilla de arriba y cara de adentro
    d=lambda u,ad,y:pt(u,y,s,ad) if u<.985 else (0,y,pt(u,y,s)[2]-(.0 if ad==0 else .25))
    M.pieza();M.rejilla([[d(u,0,bo(u)),d(u,-.15,bo(u))] for u in U],lambda p:vista('arriba',p),(0,1,0))
    M.pieza();M.rejilla([[d(u,-.15,bo(u)),d(u,-.15,min(cub(u),bo(u)-.05))] for u in U],lambda p:ex('casco',(p[2]*.31)%1*.98,.5),lambda c:(-s,0,-.2),0,lambda p:.62)
    # cordón de defensa
    k=[u for u in U if u<.965];M.pieza();M.rejilla([[pt(u,2.29,s,0),pt(u,2.31,s,.055),pt(u,2.43,s,.055),pt(u,2.45,s,0)] for u in k],lado,lambda c:(s,0,.05))
    # cubierta
    M.pieza();M.rejilla([[pt(u,cub(u),s,-.12) if u<.985 else (0,cub(u),pt(u,cub(u),s)[2]-.2),(0,cub(u),pt(u,cub(u),s)[2])] for u in U],lambda p:vista('arriba',p),(0,1,-.01),0,lambda p:.93)
    # popa
    H=[Y0+(bo(0)-Y0)*i/N for i in range(N+1)];M.pieza();M.rejilla([[pt(0,y,s) for y in H],[(0,y,pt(0,y,s)[2]) for y in H]],lambda p:vista('atras',p),(0,0,-1),0,lambda p:.72+.28*min(1,max(0,(p[1]-Y0)/1.6)))
    M.pieza();M.quad([pt(0,bo(0),s,-.15),(0,bo(0),-13.0),(0,CUB,-13.0),pt(0,CUB,s,-.15)],[ex('casco',0,.2),ex('casco',1,.2),ex('casco',1,.9),ex('casco',0,.9)],(0,0,1),0,(.6,)*4)
M.pieza();M.quad([(-2.6,Y0,-12.1),(2.6,Y0,-12.1),(1.6,Y0,9),(-1.6,Y0,9)],[NEG]*4,(0,-1,0))
# casa de mando. Lo que la borda tapa en el diseño se pinta con la pared lisa
def bloque(w,z0,z1,y0,y1,yc,fr):
    for s in(1,-1):
        for a0,a1,l in((y0,yc,1),(yc,y1,0)):
            if a1-a0<.01:continue
            q=(lambda p:ex('pared',(p[2]*.37)%1,.5)) if l else lado;M.pieza();P=[(s*w/2,a0,z0),(s*w/2,a0,z1),(s*w/2,a1,z1),(s*w/2,a1,z0)];M.quad(P,[ex('pared',.1,.6),ex('pared',.9,.6),ex('pared',.9,.2),ex('pared',.1,.2)] if l else [q(p) for p in P],(s,0,0),0,(.7,.7,1,1) if l else (1,)*4)
            for sg,z,vi in((1,z1,fr),(-1,z0,'atras')):
                if s<0:continue
                P=[(-w/2,a0,z),(w/2,a0,z),(w/2,a1,z),(-w/2,a1,z)];M.pieza();M.quad(P,[ex('pared',.1,.6),ex('pared',.9,.6),ex('pared',.9,.2),ex('pared',.1,.2)] if l else [vista(vi,p) for p in P],(0,0,sg),0,(.7,.7,1,1) if l else (1,)*4)
bloque(5,-10,-4,CUB,5.9,3.46,'atras');bloque(4,-9,-5,5.95,8.12,5.95,'frente')
tap={'x+':'lado','x-':'lado','z+':lambda p:ex('pared',p[0]*.1+.5,.9),'z-':lambda p:ex('pared',p[0]*.1+.5,.9),'y+':'arriba','y-':lambda p:ex('pared',.5,.9)}
M.caja(-2.68,2.68,5.86,5.98,-10.15,-3.85,tap);M.caja(-2.15,2.15,8.10,8.2,-9.15,-4.85,tap)
# chimenea
n=24;an=np.linspace(0,R2,n+1);on=lambda t:-8+.62*(1-4*abs(((t/R2)%1)-.5))
def aro(r,y):return[(np.sin(t)*r,y,-8+np.cos(t)*r) for t in an]
def anillo(F,Uf,h):
    M.pieza()
    for A1,B1,ya,yb in F:
        for i in range(n):M.quad([A1[i],A1[i+1],B1[i+1],B1[i]],[Uf(an[i],ya),Uf(an[i+1],ya),Uf(an[i+1],yb),Uf(an[i],yb)],h((np.array(A1[i])+A1[i+1])/2))
fu=lambda c:c-np.array((0,c[1],-8))
anillo([(aro(.7,y0),aro(.7,y1),y0,y1) for y0,y1 in((8.2,9.4),(9.4,10.6))],lambda t,y:lado((0,min(y,10.52),on(t))),fu)
anillo([(aro(.74,9.36),aro(.74,9.46),0,0)],lambda t,y:MET,fu);anillo([(aro(.74,9.46),aro(.70,9.46),0,0)],lambda t,y:MET,lambda c:np.array((0,1.,0)))
anillo([(aro(.7,10.6),aro(.58,10.6),0,0)],lambda t,y:MET,lambda c:np.array((0,1.,0)));anillo([(aro(.58,10.6),aro(.58,10.0),0,0)],lambda t,y:NEG,lambda c:-fu(c));M.pieza()
for i in range(n):M.tri([(0,10.0,-8),aro(.58,10)[i],aro(.58,10)[i+1]],[NEG]*3,(0,1,0))
# contenedores
for i,c in enumerate(('gris','amarillo','rojo','azul')):
    z=-1.9+i*2.42;q=lambda p,c=c:ex(c,(p[0]+2.8)/5.6,1-(p[1]-3)/2.2)
    e=lambda p,z=z:lado((0,3.42+(p[1]-3)*(5.17-3.42)/2.2,z+(p[2]-z)*.96));t=lambda p,z=z:vista('arriba',(p[0]*.985,0,z+(p[2]-z)*.965))
    M.caja(-2.8,2.8,3.0,5.2,z-1.15,z+1.15,{'x+':e,'x-':e,'z+':q,'z-':q,'y+':t},0,'y-')
# barandas
def ba(L_,y,alto):
    for A1,B1 in zip(L_,L_[1:]):
        for h in(alto,alto*.52):M.tubo((A1[0],y+h,A1[1]),(B1[0],y+h,B1[1]),.027,lambda p:MET,5,0,False)
        m=max(1,int(round(np.hypot(B1[0]-A1[0],B1[1]-A1[1])/1.25)))
        for i in range(m):x_=A1[0]+(B1[0]-A1[0])*i/m;z=A1[1]+(B1[1]-A1[1])*i/m;M.tubo((x_,y,z),(x_,y+alto,z),.027,lambda p:MET,5,0,False)
ba([(-2.6,-4.9),(-2.6,-10.07),(2.6,-10.07),(2.6,-4.9)],5.98,.75);ba([(-2.05,-4.95),(-2.05,-9.05),(2.05,-9.05),(2.05,-4.95),(-2.05,-4.95)],8.2,.6)
# palo, radar, molinete, bitas y botes
yp=cub(.95);tm=lambda *P,r=.05,u=MET,k=8:M.tubo(P[0],P[1],r,(lambda p:u),k)
tm((0,yp,11),(0,8.95,11),r=.10,k=10);tm((-.8,7.6,11),(.8,7.6,11),r=.045);M.caja(-.14,.14,8.25,8.5,10.86,11.14,{q:(lambda p:ex('foco')) for q in('x+','x-','z+','z-')}|{'y+':'metal','y-':'metal'});tm((0,8.6,11),(0,yp,8.9),r=.018,u=ex('soga'),k=4)
tm((0,8.2,-6),(0,9.3,-6),r=.05);M.caja(-.85,.85,9.3,9.44,-6.08,-5.92,{q:(lambda p:ex('pared')) for q in('x+','x-','y+','y-','z+','z-')});tm((1.5,8.2,-5.6),(1.5,8.5,-5.6),r=.16,k=10)
OXI=ex('oxido');tm((-.95,yp+.3,9.4),(.95,yp+.3,9.4),r=.24,u=OXI,k=12)
for q in(-.98,-.4,.4,.98):tm((q-.04,yp+.3,9.4),(q+.04,yp+.3,9.4),r=.34,k=12)
for q in(-.7,.7):M.caja(q-.09,q+.09,yp,yp+.3,9.2,9.6,{w:'metal' for w in('x+','x-','y+','z+','z-')},0,'y-')
for x_,z,y in((-2.33,8.66,yp),(2.33,8.66,yp),(-2.33,-11.2,CUB),(2.33,-11.2,CUB)):
    for d in(-.32,.32):
        if y>3 and abs(x_)>2:x_=np.sign(x_)*2.05
        tm((x_,y,z+d),(x_,y+.42,z+d),r=.12,k=9);tm((x_,y+.42,z+d),(x_,y+.48,z+d),r=.15,k=9)
M.caja(-.55,.55,CUB,CUB+.16,-11.85,-10.9,{w:'metal' for w in('x+','x-','z+','z-')}|{'y+':'arriba'},0,'y-')
for s in(1,-1):
    M.pieza();F=[]
    for k in np.linspace(-1,1,15):
        r=.36*max(0,1-abs(k)**3.2)**.5;F.append([(s*2.98+np.sin(t)*r,5.16+np.cos(t)*r*1.0,-7.53+k*1.42) for t in np.linspace(0,R2,13)])
    M.rejilla(F,lambda p:ex('bote',.5-(p[2]+7.53)/2.84*.96,.5-(p[1]-5.16)/.76),lambda c:c-np.array((s*2.98,5.16,c[2])))
    for z in(-8.6,-6.5):tm((s*2.5,4.5,z),(s*2.62,5.75,z),r=.045);tm((s*2.62,5.75,z),(s*2.98,5.98,z),r=.045);tm((s*2.98,5.98,z),(s*2.98,5.45,z),r=.02,k=4)
guarda('barco',{'todo':M},T,A,sys.argv[1] if len(sys.argv)>1 else os.path.join(AQ,'../../publico/p'),2400)
