"""Arma el avión con el diseño del dueño (disenos/avion.jpg). Partes: frente, atras (se parte por la mitad para el estrellado), alaI, alaD (cada una con su motor), tren, dentro.
Uso: python3 avion.py ../../publico/p"""
import sys,os
import numpy as np,cv2
from scipy import ndimage as nd
from comun import *
AQ=os.path.dirname(os.path.abspath(__file__));K=20.3125;S=4;R2=np.pi*2;pi=np.pi
IM=cv2.cvtColor(cv2.imread(os.path.join(AQ,'disenos/avion.jpg')),cv2.COLOR_BGR2RGB);a=IM.astype(np.float32)
CL=(343.8,255.1);CA=(343.8,522.0);CF=(980.4,397.3)
verde=(a[...,1]>a[...,0]+40)&(a[...,1]>a[...,2]+30)
# ---------- medidas del fuselaje, sacadas de la silueta ----------
ZN=(343.8-39.5)/K;ZT=(343.8-705)/K
def orillas(cy,u,lim=200):
    c=~verde[:,int(round(u))];y=int(cy);t=y
    while c[t-1] and y-t<lim:t-=1
    b=y
    while c[b+1] and b-y<lim:b+=1
    return t,b+1
us=np.arange(41,705,3);to,bo,wi=[],[],[]
for u in us:
    t,b=orillas(np.interp(u,[39,97,560,704],[211,200,200,180]),u)
    if u>594:t=np.interp(u,[594,684,704],[168.6,174.8,179.5])
    if 112<u<136 or 250<u<450:b=237.2
    to.append(t);bo.append(b);q,w=orillas(522,u)
    wi.append(33.9 if 255<u<450 else np.interp(u,[619,676,690,700,705],[24.7,10.2,6.5,3.5,1]) if u>619 else (w-q)/2)
sv=lambda v:nd.gaussian_filter1d(np.array(v,float),1.6,mode='nearest')
to,bo,wi=sv(to),sv(bo),sv(wi)
def sec(z):
    u=CL[0]-z*K;t=np.interp(u,us,to);b=np.interp(u,us,bo);w=np.interp(u,us,wi);f=np.clip((u-39.3)/4,.05,1)**.5 if u<43.3 else 1
    yt,yb=(CL[1]-t)/K,(CL[1]-b)/K;return max(.02,(w/K-.02)*f),(yt+yb)/2,max(.02,((yt-yb)/2-.02)*f)
# ---------- pintura del fuselaje desenrollada: ancho = largo del avión, alto = media vuelta de arriba a la barriga ----------
fila=nd.distance_transform_edt(nd.binary_dilation(verde,iterations=2),return_distances=False,return_indices=True);limpia=a[fila[0],fila[1]].copy();limpia[...,1]=np.minimum(limpia[...,1],np.maximum(limpia[...,0],limpia[...,2])+4)
lado=limpia.copy()
# lo que tapan el ala y el motor: la franja sigue derecha y la barriga se llena con la pintura de al lado
r0=slice(195,238);tr=lado[r0,188:252];n=np.concatenate([tr[:,::-1],tr,tr[:,::-1],tr],1)[:,:198]
A=lado[r0,244:250].mean(1);B=lado[r0,450:456].mean(1);t=np.linspace(0,1,198)[None,:,None];bas=A[:,None]*(1-t)+B[:,None]*t;det=n-n.mean(1,keepdims=True);m=np.ones((43,198,1),np.float32);m[:6]=0;m[:,:4]*=np.linspace(0,1,4)[None,:,None];m[:,-4:]*=np.linspace(1,0,4)[None,:,None]
zona=lado[r0,251:449];q=np.ones((43,198,1),np.float32)
for i in range(198):   # arriba solo se tapa donde de verdad llega el ala
    if 251+i<356:q[:9,i]=0
zona[:]=zona*(1-q)+np.clip(bas+det*.8*m,0,255)*q
relleno(lado,617,177,706,195,'v');lado[236:262,108:140]=lado[234:236,108:140].mean(0)[None]
Ls,La=nitida(lado[150:262,30:715],S),nitida(limpia[480:566,30:715],S)
FW,FH=2040,500;zz=ZN+.0+(ZT-ZN)*(np.arange(FW)+.5)/FW;th=np.pi*(np.arange(FH)+.5)/FH
W,C,H=[np.array(v) for v in zip(*[sec(z) for z in zz])]
x3=np.sin(th)[:,None]*W[None];y3=C[None]+np.cos(th)[:,None]*H[None];u3=np.repeat((CL[0]-zz*K)[None],FH,0)
ys=C[None]+np.clip(np.cos(th),-.80,.80)[:,None]*H[None]
m1=((u3-30)*S).astype(np.float32);fs=cv2.remap(Ls,m1,((CL[1]-ys*K-150)*S).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
fa=cv2.remap(La,m1,((CA[1]+np.minimum(x3,W[None]*.80)*K-480)*S).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# sin la aleta pintada en la vista de arriba
g=np.degrees(th);p=np.clip((g-37)/9,0,1)[:,None,None];cola=(zz<-12.2)[None,:,None];p=np.maximum(p,cola*1.);F=fa*(1-p)+fs*p
# manchas y desgaste finos, que de cerca es lo que hace que no se vea borroso
R=np.random.default_rng(5);gr=lambda h,w,s:(lambda q:q/q.std())(nd.gaussian_filter(R.normal(0,1,(h,w)),s))
def desgaste(X,k=1):
    h,w=X.shape[:2];f=gr(h,w,.7)*2.2+gr(h,w,2.2)*2.0+gr(h,w,(1.2,14))*1.6;ray=(gr(h,w,(.6,9))>3.0);X=X+f[...,None]*k;X[ray]=X[ray]*.86;pic=gr(h,w,1.3)>3.35;X[pic]=X[pic]*.45+np.array([96,62,42])*.5;return X
# la barriga: sin rayas estiradas, con la suciedad corrida hacia atrás
bl=nd.gaussian_filter(F,(3,55,0));bl=bl*(1+.05*gr(FH,FW,(5,30))[...,None]+.03*gr(FH,FW,3)[...,None]);k=np.clip((g-139)/14,0,1)[:,None,None]*np.clip((np.arange(FW)-185)/30,0,1)[None,:,None];F=F*(1-k)+bl*k
F=desgaste(F);AF=np.full((FH,FW),236,np.float32)
ux=lambda u:(ZN-(CL[0]-u)/K)/(ZN-ZT)*FW
def vy(u,v):
    w,c,h=sec((CL[0]-u)/K);return np.degrees(np.arccos(np.clip(((CL[1]-v)/K-c)/h,-1,1)))/180*FH
def caja_red(X,x0,y0,x1,y1,r,col=None,g=None,al=None):
    """rectángulo de puntas redondas, lleno o solo la raya, con borde suave"""
    q=4;ox,oy=int(x0)-8,int(y0)-8;w,h=int(x1-x0)+18,int(y1-y0)+18;m=np.zeros((h*q,w*q),np.uint8);a0,b0,a1,b1=[int(v*q) for v in(x0-ox,y0-oy,x1-ox,y1-oy)];rr=int(r*q)
    def lleno(d):
        o=np.zeros_like(m);R=max(1,rr-d);cv2.rectangle(o,(a0+d+R,b0+d),(a1-d-R,b1-d),255,-1);cv2.rectangle(o,(a0+d,b0+d+R),(a1-d,b1-d-R),255,-1)
        for X0,Y0 in((a0+d+R,b0+d+R),(a1-d-R,b0+d+R),(a0+d+R,b1-d-R),(a1-d-R,b1-d-R)):cv2.circle(o,(X0,Y0),R,255,-1)
        return o
    m=lleno(0)
    if g:m=m-lleno(int(g*q))
    m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255;Z=X[oy:oy+h,ox:ox+w];Z[:]=Z*(1-m[...,None])+(col(h,w) if callable(col) else np.array(col,np.float32))*m[...,None]
    if al is not None:AF[oy:oy+h,ox:ox+w]=AF[oy:oy+h,ox:ox+w]*(1-m)+al*m
# ventanillas y puertas otra vez, con la línea fina
vent=[153.3+17.25*i for i in range(20)]
rng=np.random.default_rng(2)
for i,u in enumerate(vent):
    if i in(9,10):x0,x1=ux(u-5),ux(u+5);caja_red(F,x0,vy(u,183),x1,vy(u,203.6),7,(196,188,176));caja_red(F,x0,vy(u,183),x1,vy(u,203.6),7,(74,66,60),1.6);caja_red(F,x0+3,vy(u,183)+3,x1-3,vy(u,203.6)-3,6,(168,84,76))
    x0,x1,y0,y1=ux(u-3.4),ux(u+3.4),vy(u,187.4),vy(u,197.0);caja_red(F,x0-2.2,y0-2.2,x1+2.2,y1+2.2,8,(92,84,78));caja_red(F,x0-1,y0-1,x1+1,y1+1,7.5,(205,199,188));rota=rng.random()<.16
    caja_red(F,x0+2.5,y0+2.5,x1-2.5,y1-2.5,6,(lambda h,w:np.full((h,w,3),(16.,17,19))) if rota else (lambda h,w:np.array([50,62,70])*(1.35-.75*np.linspace(0,1,h))[:,None,None]*np.ones((h,w,1))),al=200 if rota else 92)
for u0,u1,v0,v1 in((122.6,139.6,177.2,210.8),(563.2,580,178.2,212.2)):
    u=(u0+u1)/2;q=(ux(u0),vy(u,v0),ux(u1),vy(u,v1));caja_red(F,*q,8,(70,62,56),1.8);caja_red(F,q[0]+1.8,q[1]+1.8,q[2]-1.8,q[3]-1.8,7,(212,205,193),1.6);caja_red(F,q[2]-16,(q[1]+q[3])/2+4,q[2]-6,(q[1]+q[3])/2+10,2,(58,54,52))
# uniones de las planchas con sus remaches
for u in(100,144.5,215,285,352,404,455,512,556,600):
    x=int(ux(u));F[:,x-1:x+1]*=np.clip(.62+.12*gr(FH,1,6),.4,.9)[...,None];F[:,x+1:x+2]=F[:,x+1:x+2]*.8+48
    for y in range(6,FH,11):
        for d in(-7,7):F[y-1:y+1,x+d-1:x+d+1]*=.74
for gd in(33,63,122,150):
    y=int(gd/180*FH);F[y:y+1,60:1900]*=.72
    for x in range(64,1900,12):F[y+4:y+6,x:x+2]*=.80
# ---------- alas, cola, motor: recortes ampliados ----------
def recorte(im,u0,v0,u1,v1,s=S,k=1):return desgaste(nitida(im[v0:v1,u0:u1],s)*k,.9)
PZ={'ala':(255,288,450,492),'estab':(616,418,706,514),'aleta':(594,76,718,176)};AT={}
AN=2048;AL=2048;T=np.full((AL,AN,3),40.,np.float32);AA=np.full((AL,AN),232.,np.float32);T[2:2+FH,4:4+FW]=F;T[:2,4:4+FW]=F[:1];T[2+FH:6+FH,4:4+FW]=F[-1:];AA[2:2+FH,4:4+FW]=AF
def pon(n,im,x,y,al=232):h,w=im.shape[:2];T[y:y+h,x:x+w]=im;AA[y:y+h,x:x+w]=al;AT[n]=(x,y,w,h)
pon('ala',recorte(limpia,*PZ['ala']),4,516);pon('estab',recorte(limpia,*PZ['estab'],6),800,516);pon('aleta',recorte(limpia,*PZ['aleta'],5),1350,516)
mo=limpia.copy();mo[205:221,300:330]=mo[222:223,300:330];pon('motor',recorte(mo,264,216,327,250,8),800,1110);pon('tob',recorte(limpia,327,219,349,243,8),1320,1110)
def liso(n,c,x,y,w=60,h=60,al=232,k=3):pon(n,np.clip(np.array(c,np.float32)+gr(h,w,1.5)[...,None]*k,0,255),x,y,al)
for i,(n,c,al) in enumerate((('negro',(20,20,21),215),('metal',(104,102,99),215),('goma',(34,33,32),236),('claro',(178,171,160),232),('rojo',(200,44,36),232),('verde',(40,170,80),232),('vidrio',(40,52,60),86),('aro',(150,147,142),205),('ambar',(210,190,140),232))):liso(n,c,1520+(i%7)*68,1110+(i//7)*68,al=al)
# por dentro: pared con costillas, piso y tela de los asientos
def pared():
    X=np.full((160,512,3),(116.,112,102));X+=gr(160,512,5)[...,None]*8;X[:60]*=.8
    for x in range(0,512,32):X[:,x:x+5]*=.55;X[:,x+5:x+7]*=1.2
    for y in range(20,160,40):X[y:y+3]*=.6
    X[gr(160,512,4)>1.7]*=np.array([.8,.6,.45]);return X
pon('pared',pared(),800,1400);pon('piso',np.clip(np.full((120,512,3),(70.,66,62))+gr(120,512,3)[...,None]*7,0,255),800,1570)
def corte_ala():
    """el larguero que se ve donde se partió: chapa cerrada con juntas, tornillos, óxido y la orilla doblada"""
    X=np.full((128,512,3),(104.,100,94));X+=gr(128,512,4)[...,None]*7;X+=gr(128,512,1)[...,None]*4
    for x in range(0,512,64):X[:,x:x+4]*=.55;X[:,x+4:x+7]*=1.28
    for x in range(10,512,16):
        for y in(16,112):cv2.circle(X,(x,y),3,(150,146,138),-1);cv2.circle(X,(x,y),3,(52,48,44),1)
    X[gr(128,512,7)>1.1]*=np.array([.86,.62,.46]);X[:6]*=1.35;X[-6:]*=.6;return np.clip(X,0,255)
pon('cortea',corte_ala(),1460,1400)
pon('tela',np.clip(np.full((120,120,3),(62.,74,88))+gr(120,120,1.2)[...,None]*5+gr(120,120,9)[...,None]*7,0,255),1330,1400)
# ---------- piezas ----------
def ex(n,fx,fy):x,y,w,h=AT[n];return((x+1+np.clip(fx,0,1)*(w-2))/AN,(y+1+np.clip(fy,0,1)*(h-2))/AL)
cl=lambda n:(lambda p,*q:ex(n,.5,.5));NEG,MET=ex('negro',.5,.5),ex('metal',.5,.5)
nueva=lambda:Malla(None,NEG,MET)
def forma(M,G,hacia,uvf,ao=None,k=0,nuevo=True):
    if nuevo:M.pieza()
    for i in range(len(G)-1):
        for j in range(len(G[0])-1):
            P=[np.array(q,float) for q in(G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1])];c=np.mean(P,0);n=np.cross(P[2]-P[0],P[3]-P[1]);l=np.linalg.norm(n)
            if l<1e-9:continue
            n/=l;h=np.array(hacia(c) if callable(hacia) else hacia,float);n=n if n@h>0 else -n;M.quad(P,[uvf(p,n) for p in P],h,k,[ao(p) for p in P] if ao else (1,1,1,1))
def perfil(M,P0,P1,g0,g1,uvf,h,n=1,ao=None,tapa=1):
    """pieza con forma de ala entre dos cortes (borde de ataque, borde de salida)"""
    U=[0,.012,.05,.14,.32,.6,.85,1];e=[0,.32,.62,.92,1,.72,.32,.06];h=np.array(h,float);P0,P1=[tuple(np.array(q,float) for q in P) for P in(P0,P1)];f=lambda t:(P0[0]+(P1[0]-P0[0])*t,P0[1]+(P1[1]-P0[1])*t,g0+(g1-g0)*t)
    fil=lambda t,s:[tuple(f(t)[0]+(f(t)[1]-f(t)[0])*u+h*s*f(t)[2]*k*.5) for u,k in zip(U,e)]
    for s in(1,-1):forma(M,[fil(t,s) for t in np.linspace(0,1,n+1)],h*s,lambda p,nn,s=s:uvf(p,s),(lambda p,s=s:ao(p,s)) if ao else None)
    o=P1[0]-P0[0]
    if tapa:
        A,B=fil(1,1),fil(1,-1);M.pieza()
        for i in range(len(U)-1):M.quad([A[i],A[i+1],B[i+1],B[i]],[uvf(np.array(q),1) for q in(A[i],A[i+1],B[i+1],B[i])],o)
fus=lambda p,n=None,sg=1:None
NT=22;TH=np.linspace(0,pi,NT+1)
dien=np.array([0,.34,-.10,.42,.05,.55,-.22,.18,.60,-.05,.30,-.30,.25,.05,.45,-.15,.28,.50,-.12,.22,-.2,.3,0])   # el corte, con dientes
ZC=-2.4
def fuv(z,i):return((4+(ZN-z)/(ZN-ZT)*(FW-1)+.5)/AN,(2+i/NT*(FH-1)+.5)/AL)
def pf(z,i,k=1):w,c,h=sec(z);return(np.sin(TH[i])*w*k,c+np.cos(TH[i])*h*k,z)
def fuselaje(M,zs,corte):
    i0=len(M.t);M.pieza()
    for a0,b0 in zip(zs,zs[1:]):
        for i in range(NT):
            za=[a0+(dien[q] if abs(a0-ZC)<1e-6 else 0) for q in(i,i+1)];zb=[b0+(dien[q] if abs(b0-ZC)<1e-6 else 0) for q in(i,i+1)]
            q=[(za[0],i),(zb[0],i),(zb[1],i+1),(za[1],i+1)];P=[pf(*v) for v in q];c=np.mean(P,0);M.quad(P,[fuv(*v) for v in q],(c[0],c[1]-sec(c[2])[1],.5 if c[2]>13 else 0),0,[.62+.38*min(1,(1+np.cos(TH[v[1]]))*1.4) for v in q])
    espejo(M,i0)
FR,AT2,AI,AD,TR=[nueva() for _ in range(5)]
fuselaje(FR,[ZN,ZN-.06,ZN-.18,ZN-.4,ZN-.75,ZN-1.2,ZN-1.7,ZN-2.2,ZN-2.8,ZN-3.5,ZN-4.4,9,6,3,0,-1.5,ZC],1)
fuselaje(AT2,[ZC,-3.4,-5.5,-7.5,-9,-10.5,-12,-13.2,-14.3,-15.4,-16.4,-17.2,ZT+.12,ZT+.02],1)
FR.tri([pf(ZN,0),pf(ZN,11),pf(ZN,22)],[fuv(ZN,5)]*3,(0,0,1))
# ala con su punta, motor y soporte
kx,kz=lambda u:(343.8-u)/K,None
def uala(p,s=1):u=343.8-p[2]*K;v=522-abs(p[0])*K;q=PZ['ala'];return ex('ala',(u-q[0])/(q[2]-q[0]),(v-q[1])/(q[3]-q[1]))
le=lambda x:np.interp(x,[1.71,11.27],[4.10,-3.40]) if x>=1.71 else 4.10+(1.71-x)*.79
te=lambda x:np.interp(x,[1.0,1.71,4.455,11.27],[-2.62,-2.63,-2.89,-4.96]);yy=lambda x:np.interp(x,[1.0,1.71,11.27],[1.62,1.70,2.84]);gg=lambda x:np.interp(x,[1,1.71,4.455,11.27],[.86,.80,.50,.20])
def ala(M):
    X=[1.0,1.71,3.1,4.455,6.7,9.0,11.27]
    for x0,x1 in zip(X,X[1:]):
        g0=M.g;perfil(M,((x0,yy(x0),le(x0)),(x0,yy(x0)-.10,te(x0))),((x1,yy(x1),le(x1)),(x1,yy(x1)-.10,te(x1))),gg(x0),gg(x1),lambda p,s:uala(p),(0,1,0),1,lambda p,s:1 if s>0 else .60,tapa=x1>11)
    # para que se vea lisa: las franjas de arriba son una sola pieza y las de abajo otra
    ex0,ey,z0,z1=4.32,1.157,3.92,.87
    ruta=[(z0-.10,.80),(z0,.86),(z0-.05,.905),(z0-.35,.925),(z0-1.0,.94),(z0-1.9,.90),(z0-2.5,.78),(z1,.62)];N=20
    um=lambda p,n:ex('motor',(z0-p[2])/(z0-z1),.5-.5*np.clip((p[1]-ey)/.93,-.9,.9));G=[[(ex0+np.sin(t)*r,ey+np.cos(t)*r,z) for t in np.linspace(0,R2,N+1)] for z,r in ruta]
    af=lambda p:.72+.28*np.clip((p[1]-ey)/.9*.8+.7,0,1);out=lambda c:(c[0]-ex0,c[1]-ey,.4 if c[2]>z0-.04 else 0)
    forma(M,G[:3],out,lambda p,n:ex('aro',.5,.5));forma(M,G[2:],out,um,af)
    G=[[(ex0+np.sin(t)*r,ey+np.cos(t)*r,z) for t in np.linspace(0,R2,N+1)] for z,r in((z0-.10,.80),(z0-.5,.76),(z0-.95,.76))];forma(M,G,lambda c:(ex0-c[0],ey-c[1],.1),lambda p,n:MET,lambda p:.9 if p[2]>z0-.2 else .5)
    M.pieza();q0=(ex0,ey,z0-.95)
    for i in range(N):P=[q0]+[(ex0+np.sin(t)*.76,ey+np.cos(t)*.76,z0-.95) for t in(R2*i/N,R2*(i+1)/N)];M.tri(P,[NEG]*3,(0,0,1),0,(.6,.6,.6))
    for i in range(18):   # aspas del motor
        t=R2*i/18;f=lambda t,r,z:(ex0+np.sin(t)*r,ey+np.cos(t)*r,z);M.pieza();P=[f(t,.16,z0-.62),f(t+.26,.16,z0-.88),f(t+.34,.75,z0-.90),f(t+.12,.75,z0-.60)];M.quad(P,[MET]*4,(0,0,1),0,(.5,.35,.6,1))
    forma(M,[[(ex0+np.sin(t)*r,ey+np.cos(t)*r,z) for t in np.linspace(0,R2,13)] for z,r in((z0-.36,0),(z0-.42,.08),(z0-.55,.15),(z0-.80,.19))],lambda c:(c[0]-ex0,c[1]-ey,.3),lambda p,n:ex('aro',.5,.5))
    ut=lambda p,n:ex('tob',(z1-p[2])/1.14,.5-.5*np.clip((p[1]-ey)/.62,-.85,.85))
    G=[[(ex0+np.sin(t)*r,ey+np.cos(t)*r,z) for t in np.linspace(0,R2,17)] for z,r in((z1,.62),(z1,.52),(.40,.47),(.02,.38))];forma(M,G,lambda c:(c[0]-ex0,c[1]-ey,-.5 if c[2]>z1-.02 else 0),ut);G=[[(ex0+np.sin(t)*r,ey+np.cos(t)*r,z) for t in np.linspace(0,R2,17)] for z,r in((.02,.38),(.02,.34),(.3,.33),(.3,0))];forma(M,G,lambda c:(ex0-c[0],ey-c[1],-.4),lambda p,n:NEG);forma(M,[[(ex0+np.sin(t)*r,ey+np.cos(t)*r,z) for t in np.linspace(0,R2,11)] for z,r in((.3,.22),(-.27,.05),(-.28,0))],lambda c:(c[0]-ex0,c[1]-ey,-.2),lambda p,n:MET)
    # soporte del motor
    for s in(1,-1):
        M.pieza();P=[(ex0+s*.02,ey+.86,3.1),(ex0+s*.02,yy(ex0)+.06,1.9),(ex0+s*.13,yy(ex0)-.1,.6),(ex0+s*.10,ey+.45,.75),(ex0+s*.13,ey+.80,2.2)];U=[ex('claro',.5,.5)]*5
        for i,j in((1,2),(2,3),(3,4)):M.tri([P[0],P[i],P[j]],[U[0]]*3,(s,0,0),0,(1,.8,.7))
    for x in(3.0,6.2):   # guías de los alerones, por debajo
        zt=te(x);yb=yy(x)-.26;forma(M,[[(x+np.sin(t)*r,yb+np.cos(t)*r*1.15,z) for t in np.linspace(0,R2,9)] for z,r in((zt+1.5,.01),(zt+1.1,.10),(zt+.3,.15),(zt-.25,.10),(zt-.62,.01))],lambda c:(c[0]-x,c[1]-yb,0),lambda p,n:ex('claro',.5,.5),lambda p:.75)
def raiz(M):
    """cierra el ala por donde se une al avión: suelta se le veía lo de adentro"""
    U=np.array([0,.012,.05,.14,.32,.6,.85,1]);e=[0,.32,.62,.92,1,.72,.32,.06];x=1.0;a=np.array((x,yy(x),le(x)));b=np.array((x,yy(x)-.10,te(x)));g=gg(x);A=[a+(b-a)*u+np.array((0,g*k*.5,0)) for u,k in zip(U,e)];B=[a+(b-a)*u-np.array((0,g*k*.5,0)) for u,k in zip(U,e)]
    M.pieza();q=lambda p:ex('cortea',(le(x)-p[2])/(le(x)-te(x)),.5-(p[1]-yy(x))/g)
    for i in range(len(U)-1):M.quad([A[i],A[i+1],B[i+1],B[i]],[q(p) for p in(A[i],A[i+1],B[i+1],B[i])],(-1,0,0),0,(.9,.9,.6,.6))
ala(AI);raiz(AI);M0=len(AI.t)
AI.caja(11.24,11.32,2.74,2.80,-4.0,-3.7,{n:cl('rojo') for n in('x+','x-','y+','y-','z+','z-')},2)
AD.t=[];AD.g=1;tmp=nueva();ala(tmp);raiz(tmp);tmp.caja(11.24,11.32,2.74,2.80,-4.0,-3.7,{n:cl('verde') for n in('x+','x-','y+','y-','z+','z-')});espejo(tmp,0);AD.t=tmp.t[len(tmp.t)//2:]
# cola
def ures(n):
    q=PZ[n]
    def f(p,s=1):
        u=343.8-p[2]*K;v=522-abs(p[0])*K if n=='estab' else CL[1]-p[1]*K;return ex(n,(u-q[0])/(q[2]-q[0]),(v-q[1])/(q[3]-q[1]))
    return f
i0=len(AT2.t);perfil(AT2,((.15,3.50,-13.2),(.15,3.50,-16.25)),((4.86,3.74,-16.10),(4.86,3.74,-17.54)),.26,.09,ures('estab'),(0,1,0),3,lambda p,s:1 if s>0 else .66);espejo(AT2,i0)
perfil(AT2,((0,3.95,-12.25),(0,3.95,-16.62)),((0,8.57,-16.0),(0,8.57,-18.17)),.36,.10,ures('aleta'),(1,0,0),3)
yt=sec(ZT+.15)[1];AT2.tubo((0,yt,ZT+.15),(0,yt,ZT-.22),.03,cl('negro'),6)
# luces, antenas
for M,p,r in((FR,(0,4.33,3.0),.09),(FR,(0,.86,2.2),.09)):forma(M,[[(p[0]+np.sin(t)*np.sin(f)*r,p[1]+np.cos(f)*r,p[2]+np.cos(t)*np.sin(f)*r) for t in np.linspace(0,R2,9)] for f in np.linspace(0,pi,5)],lambda c,p=p:c-np.array(p),lambda *q:ex('rojo',.5,.5),k=2)
for z,y in((8.4,4.24),(-5.5,4.24)):perfil(FR if z>0 else AT2,((0,y,z),(0,y,z-.42)),((0,y+.42,z-.24),(0,y+.42,z-.46)),.05,.03,lambda p,s:ex('claro',.5,.5),(1,0,0))
for s in(1,-1):FR.tubo((s*.95,2.35,13.35),(s*1.12,2.33,13.55),.022,cl('metal'),5)
# tren de aterrizaje
def rueda(M,x,y,z,r,w):
    pr=[(-w/2,r*.52),(-w/2,r*.80),(-w*.42,r*.93),(-w*.27,r),(-w*.12,r),(-w*.10,r*.965),(w*.10,r*.965),(w*.12,r),(w*.27,r),(w*.42,r*.93),(w/2,r*.80),(w/2,r*.52)];N=20
    forma(M,[[(x+d,y+np.cos(t)*q,z+np.sin(t)*q) for t in np.linspace(0,R2,N+1)] for d,q in pr],lambda c:(np.sign(c[0]-x)*.05*(abs(c[0]-x)>w*.45)*20,c[1]-y,c[2]-z),lambda p,n:ex('goma',.5,.5),lambda p:.75+.25*(p[1]-y+r)/(2*r))
    for s in(1,-1):
        for (d0,q0,n0),(d1,q1,n1) in zip([(w/2,r*.52,'aro'),(w*.36,r*.46,'aro'),(w*.36,r*.20,'metal'),(w*.52,r*.16,'metal')],[(w*.36,r*.46,0),(w*.36,r*.20,0),(w*.52,r*.16,0),(w*.52,0,0)]):forma(M,[[(x+s*d,y+np.cos(t)*q,z+np.sin(t)*q) for t in np.linspace(0,R2,13)] for d,q in((d0,q0),(d1,q1))],(s,0,0),lambda p,n,n0=n0:ex(n0,.5,.5),lambda p:.8)
        for t in np.linspace(0,R2,7)[:-1]:M.tubo((x+s*w*.35,y+np.cos(t)*r*.33,z+np.sin(t)*r*.33),(x+s*w*.42,y+np.cos(t)*r*.33,z+np.sin(t)*r*.33),r*.055,cl('negro'),5)
i0=len(TR.t);rueda(TR,.20,.345,10.81,.345,.20);TR.tubo((0,.345,10.81),(.30,.345,10.81),.05,cl('metal'),7);TR.caja(.42,.45,.72,1.12,10.35,11.5,{n:cl('claro') for n in('x+','x-','y+','y-','z+','z-')})
for d in(-.28,.28):rueda(TR,2.59+d,.475,-.88,.475,.30)
TR.tubo((2.3,.475,-.88),(2.88,.475,-.88),.07,cl('metal'),8);TR.tubo((2.59,.475,-.88),(2.59,1.75,-.88),.085,cl('aro'),10);TR.tubo((2.59,1.0,-.88),(2.59,1.75,-.88),.125,cl('metal'),10);TR.tubo((2.59,.95,-.88),(1.75,1.55,-.88),.055,cl('metal'),7);TR.tubo((2.59,.80,-.80),(2.59,1.6,-.15),.045,cl('metal'),7);TR.caja(2.80,2.84,.95,1.62,-1.4,-.35,{n:cl('claro') for n in('x+','x-','y+','y-','z+','z-')});espejo(TR,i0)
TR.tubo((0,.345,10.81),(0,1.1,10.86),.065,cl('aro'),9);TR.tubo((0,.75,10.84),(0,1.15,10.87),.10,cl('metal'),9);TR.tubo((0,.70,10.84),(0,1.1,11.5),.04,cl('metal'),6);forma(TR,[[(np.sin(t)*r,.80+np.cos(t)*r,z) for t in np.linspace(0,R2,11)] for z,r in((10.92,.10),(10.98,.10),(10.98,0))],lambda c:(c[0],c[1]-.8,.5),lambda p,n:ex('ambar',.5,.5),k=1)
# por dentro, para el que está partido
DD=[]
for z0,z1,f in((9.0,ZC,1),(ZC,-9.0,-1)):
    DE=nueva();DD.append(DE);zs=np.linspace(z0,z1,9);zs2=[z+(.0 if abs(z-ZC)>1e-6 else -.35*f*-1) for z in zs]
    forma(DE,[[pf(z,i,.955) for i in range(0,NT+1)] for z in zs2],lambda c:(-c[0],2.6-c[1],0),lambda p,n:ex('pared',((p[2]+40)/6.4)%1.0001,.5-.5*(p[1]-2.6)/1.7),lambda p,f=f:.25+.75*np.clip(1-abs(p[2]-ZC)/7,0,1))
    forma(DE,[[(x,1.78,z) for x in(0,.75,1.44)] for z in zs2],(0,1,0),lambda p,n:ex('piso',((p[2]+40)/6.4)%1.0001,p[0]/1.5),lambda p:.3+.7*np.clip(1-abs(p[2]-ZC)/7,0,1));forma(DE,[[(x,1.72,z) for x in(0,.75,1.42)] for z in zs2],(0,-1,0),cl('metal'),lambda p:.5)
    ze=z0 if f>0 else z1;forma(DE,[[(np.sin(TH[i])*r*1.6,2.6+np.cos(TH[i])*r*1.6,ze) for i in range(0,NT+1,2)] for r in(0,1)],(0,0,-f),cl('negro'),lambda p:.4)
    for k in range(6):
        z=(ZC+1.0+k*.95) if f>0 else (ZC-1.2-k*.95)
        if k==2 and f>0:continue
        a0=np.clip(1-abs(z-ZC)/7.5,.25,1);t={n:(lambda p:ex('tela',(p[0]*1.1)%1,(p[1]*.8)%1)) for n in('x+','x-','y+','y-','z+','z-')};j=len(DE.t);DE.caja(.42,1.34,2.12,2.26,z-.22,z+.24,t);DE.caja(.42,1.34,2.2,2.86,z-.32,z-.20,t)
        for x in(.42,.86,1.30):DE.caja(x-.02,x+.03,2.3,2.44,z-.2,z+.2,{n:'metal' for n in t})
        DE.caja(.6,.66,1.78,2.12,z-.1,z+.05,{n:'metal' for n in t});DE.caja(1.1,1.16,1.78,2.12,z-.1,z+.05,{n:'metal' for n in t});DE.t[j:]=[(P,U,g,k2,tuple(a0 for _ in ao)) for P,U,g,k2,ao in DE.t[j:]]
    espejo(DE,0)
if __name__=='__main__':guarda('avion',{'frente':FR,'atras':AT2,'alaI':AI,'alaD':AD,'tren':TR,'dentroA':DD[0],'dentroB':DD[1]},T,AA,sys.argv[1] if len(sys.argv)>1 else os.path.join(AQ,'../../publico/p'),1700)
