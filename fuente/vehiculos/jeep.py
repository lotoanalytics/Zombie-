"""Arma el jeep con el diseño del dueño (disenos/jeep.jpg): forma por piezas, medida sobre las cuatro vistas, y pintura sacada de la imagen misma.
Uso: python3 jeep.py ../../publico/p   → jeep.js (malla) y jeep.webp (pintura). Con VER=/tmp/x.png deja la pintura para mirarla."""
import sys,os,json,base64
import numpy as np,cv2
from scipy import ndimage as nd
AQ=os.path.dirname(os.path.abspath(__file__));K=151.94;S=2
IM=cv2.cvtColor(cv2.imread(os.path.join(AQ,'disenos/jeep.jpg')),cv2.COLOR_BGR2RGB)
C={'lado':(428.9,399.9),'arriba':(428.9,614.9),'frente':(1000.6,397.3),'atras':(1000.6,797.1)}
def uv(v,p):
    x,y,z=p;a,b=C[v]
    return {'lado':(a-z*K,b-y*K),'arriba':(a-z*K,b+x*K),'frente':(a+x*K,b-y*K),'atras':(a-x*K,b-y*K)}[v]
# puntos leídos en los recortes ampliados: lado (x2, desde 60,100), frente y atrás (x4)
lz=lambda X:(428.9-(60+X/2))/K
ly=lambda Y:(399.9-(100+Y/2))/K
lad=lambda X,Y:(60+X/2,100+Y/2)
fre=lambda X,Y:(815+X/4,110+Y/4)
atr=lambda X,Y:(815+X/4,510+Y/4)

# ---------- 1. PINTURA ----------
a=IM.astype(np.float32)
verde=(a[...,1]>a[...,0]+45)&(a[...,1]>a[...,2]+35);verde=nd.binary_dilation(verde,iterations=2)
def nitida(im,s):
    """agranda sin que se vea borroso: quita el ruido de la foto, agranda y afila el borde sin dejar halo"""
    q=cv2.bilateralFilter(im.astype(np.uint8),5,14,2.0).astype(np.float32)*.7+im.astype(np.float32)*.3
    g=cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for sg,k in((1.6,1.5),(.9,.8)):
        b=cv2.GaussianBlur(g,(0,0),sg);n=np.ones((5,5),np.uint8);lo,hi=cv2.erode(g,n),cv2.dilate(g,n);g=np.clip(g+(g-b)*k,lo,hi)
    return g
def relleno(im,x0,y0,x1,y1,eje):
    """borra una pieza estirando la pintura de sus dos orillas"""
    x0,y0,x1,y1=[int(round(v)) for v in(x0,y0,x1,y1)]
    if eje=='h':
        A=im[y0:y1,x0-3:x0].mean(1);B=im[y0:y1,x1:x1+3].mean(1);t=np.linspace(0,1,x1-x0)[None,:,None];im[y0:y1,x0:x1]=A[:,None]*(1-t)+B[:,None]*t
    else:
        A=im[y0-3:y0,x0:x1].mean(0);B=im[y1:y1+3,x0:x1].mean(0);t=np.linspace(0,1,y1-y0)[:,None,None];im[y0:y1,x0:x1]=A[None]*(1-t)+B[None]*t
    r=np.random.default_rng(3).normal(0,2.2,(y1-y0,x1-x0,1));im[y0:y1,x0:x1]+=nd.gaussian_filter(r,(.6,.6,0))*1.5
limpia=a.copy()
fila=nd.distance_transform_edt(verde,return_distances=False,return_indices=True);limpia=limpia[fila[0],fila[1]]
# defensa por delante de la parrilla
u0,v0=fre(462,400);u1,v1=fre(1026,456);relleno(limpia,u0,v0-1,u1,v1+2,'v')
for X,q in((458,534),(966,952)):   # se copia de la chapa que queda del lado de la parrilla, no del aro del faro
    u0,v0=[int(round(c)) for c in fre(X,396)];u1,v1=[int(round(c)) for c in fre(X+62,676)];u2=int(round(fre(q,0)[0]));limpia[v0:v1,u0:u1]=limpia[v0:v1,u2-2:u2+1].mean(1)[:,None]
    uf=fre(377 if X<700 else 1108,590);yy,xx=np.mgrid[0:limpia.shape[0],0:limpia.shape[1]];m=(np.hypot(xx-uf[0],yy-uf[1])<20)&~verde;limpia[m]=a[m]
# espejo por delante del paral
u0,v0=lad(489,134);u1,v1=lad(560,247);p=limpia[int(lad(0,100)[1]):int(lad(0,130)[1]),int(lad(540,0)[0]):int(lad(552,0)[0])].reshape(-1,3).mean(0);m=np.zeros(limpia.shape[:2],np.uint8);cv2.rectangle(m,(int(u0),int(v0)),(int(u1)-2,int(v1)),255,-1);limpia[m>0]=p
cv2.line(limpia,*[tuple(int(round(c*8)) for c in lad(*q)) for q in((490,238),(560,240))],(70,58,44),1,cv2.LINE_AA,3)
# repuesto por delante de la puerta de atrás
u0,v0=atr(364,270);u1,v1=atr(892,738);relleno(limpia,u0,v0,u1,v1,'h')
u0,v0=atr(560,730);u1,v1=atr(700,770);relleno(limpia,u0,v0,u1,v1,'h')
# lo que brilla: vidrio 90, plástico y metal 200, pintura 255
al=np.full(limpia.shape[:2],255,np.uint8);sat=limpia.max(2)-limpia.min(2);al[(sat<24)]=200
def pol(f,P,v=90):cv2.fillPoly(al,[np.round(np.array([f(*q) for q in P])).astype(np.int32)],v)
pol(lad,[(582,90),(726,84),(726,208),(560,208)]);pol(lad,[(786,86),(1002,86),(1002,206),(786,206)]);pol(lad,[(1070,90),(1280,94),(1291,208),(1068,208)])
pol(fre,[(316,106),(1160,106),(1198,360),(288,360)]);pol(atr,[(384,132),(1106,132),(1130,418),(362,418)])
OX,OY,AW,AH=62,112,1128,692
base=np.dstack([limpia,al.astype(np.float32)])[OY:OY+AH,OX:OX+AW]
# goma vista de lado con la luz pareja, porque da vueltas
def disco(im,cx,cy,R,n):
    y,x=np.mgrid[0:n,0:n]-(n-1)/2;q=np.dstack([nd.map_coordinates(im[...,c],[cy+y,cx+x],order=3,mode='nearest') for c in range(3)]);r=np.hypot(x,y);t=np.arctan2(y,x);l=q.mean(2);o=q.copy()
    for k in range(0,int(R)+2):
        w=np.exp(-((r-k)/1.6)**2);A=np.stack([np.ones_like(t),np.cos(t),np.sin(t)],-1);W=w[...,None]*A;co=np.linalg.lstsq((W*np.sqrt(1)).reshape(-1,3)[w.ravel()>.05],(w*l)[w>.05],rcond=None)[0];m=(r>=k-.5)&(r<k+.5);pr=(A[m]@co);o[m]*=(co[0]/np.maximum(pr,8))[:,None].clip(.6,1.7)
    R=R-2.5;b=r>R;e=np.where(b,R/np.maximum(r,1),1);cc=(n-1)/2;return np.dstack([nd.map_coordinates(o[...,c],[cc+y*e,cc+x*e],order=1) for c in range(3)])
RP=65.0;cw=lad(1133,467);sp=atr(608,515);RS=59.0
EX={};fila2=np.zeros((136,AW,4),np.float32);fila2[...,:3]=(34,34,36);fila2[...,3]=200;x=0
def suma(n,im):
    global x
    h,w=im.shape[:2];fila2[:h,x:x+w,:3]=im;
    if x+w<AW:fila2[:h,x+w:x+w+2,:3]=im[:,-1:]
    fila2[h:h+2,x:x+w,:3]=im[-1:];EX[n]=(x,AH,w,h);x+=w+4
lim2=a[fila[0],fila[1]]
suma('goma',disco(lim2,*cw,RP,134));suma('repuesto',disco(lim2,*sp,RS,122))
def corte(n,f,X0,Y0,X1,Y1):
    u0,v0=[int(round(c)) for c in f(X0,Y0)];u1,v1=[int(round(c)) for c in f(X1,Y1)];suma(n,lim2[v0:v1,u0:u1]);EX[n+'_o']=(u0,v0)
corte('defensa',fre,456,404,1030,704);corte('espejo',lad,495,136,560,220);corte('banda',fre,112,790,278,1112)
suma('negro',np.full((14,14,3),30.));suma('metal',np.full((14,14,3),58.))
todo=np.vstack([base,fila2]);T=nitida(todo[...,:3],S);A=cv2.resize(todo[...,3],None,fx=S,fy=S,interpolation=cv2.INTER_LINEAR)
ATW,ATH=AW*S,(AH+136)*S
at=lambda u,v:((u-OX)/AW,(v-OY)/(AH+136))
ex=lambda n,fx,fy:((EX[n][0]+.5+fx*(EX[n][2]-1))/AW,(EX[n][1]+.5+fy*(EX[n][3]-1))/(AH+136))
exo=lambda n,u,v:((EX[n][0]+u-EX[n+'_o'][0])/AW,(EX[n][1]+v-EX[n+'_o'][1])/(AH+136))
NEG=ex('negro',.5,.5);MET=ex('metal',.5,.5)

# ---------- 2. FORMA ----------
class Malla:
    def __init__(s):s.t=[];s.g=0
    def tri(s,P,U,hacia=None,k=0,ao=(1,1,1)):
        P=[np.array(p,float) for p in P];n=np.cross(P[1]-P[0],P[2]-P[0])
        if np.linalg.norm(n)<1e-9:return
        if hacia is not None and n@np.array(hacia,float)<0:P=[P[0],P[2],P[1]];U=[U[0],U[2],U[1]];ao=(ao[0],ao[2],ao[1])
        s.t.append((P,U,s.g,k,ao))
    def quad(s,P,U,h=None,k=0,ao=(1,1,1,1)):
        s.tri([P[0],P[1],P[2]],[U[0],U[1],U[2]],h,k,(ao[0],ao[1],ao[2]));s.tri([P[0],P[2],P[3]],[U[0],U[2],U[3]],h,k,(ao[0],ao[2],ao[3]))
    def pieza(s):s.g+=1
    def rejilla(s,G,U,h=None,k=0,ao=None):
        """G[i][j] puntos; h: función del centro que dice hacia dónde mira"""
        for i in range(len(G)-1):
            for j in range(len(G[0])-1):
                P=[G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]];c=np.mean(P,0);q=[U(p) if callable(U) else p for p in P] if callable(U) else [U[i][j],U[i+1][j],U[i+1][j+1],U[i][j+1]]
                s.quad(P,q,h(c) if callable(h) else h,k,[ao(p) for p in P] if ao else (1,1,1,1))
    def caja(s,x0,x1,y0,y1,z0,z1,cara,k=0,sin=''):
        """cara: por cada lado (x+ x- y+ y- z+ z-) qué vista lo pinta"""
        s.pieza()
        for n,h,P in(('x+',(1,0,0),[(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)]),('x-',(-1,0,0),[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)]),('y+',(0,1,0),[(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)]),('y-',(0,-1,0),[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)]),('z+',(0,0,1),[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]),('z-',(0,0,-1),[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)])):
            if n in sin.split():continue
            v=cara.get(n,'negro');s.pieza();s.quad(P,[v(p) if callable(v) else NEG if v=='negro' else MET if v=='metal' else at(*uv(v,p)) for p in P],h,k)
    def tubo(s,A,B,r,U,n=10,k=0,tapa=True):
        s.pieza();A,B=np.array(A,float),np.array(B,float);d=B-A;d/=np.linalg.norm(d);e=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0));e/=np.linalg.norm(e);f=np.cross(d,e)
        R=[e*np.cos(t)+f*np.sin(t) for t in np.linspace(0,2*np.pi,n+1)];G=[[A+q*r for q in R],[B+q*r for q in R]];s.rejilla(G,U,lambda c:c-A-d*((c-A)@d),k)
        if tapa:
            for c,sg in((A,-1),(B,1)):
                s.pieza()
                for i in range(n):s.tri([c,c+R[i]*r,c+R[i+1]*r],[U(c)]*3 if callable(U) else [U]*3,d*sg,k)
    def saca(s):
        """junta los puntos iguales de una misma pieza y suaviza donde el doblez es poco"""
        D={}
        for i,(P,U,g,k,ao) in enumerate(s.t):
            n=np.cross(P[1]-P[0],P[2]-P[0]);l=np.linalg.norm(n)
            for p in P:D.setdefault((g,)+tuple(np.round(p,4)),[]).append((n,n/l))
        V={};L=[];I=[]
        for P,U,g,k,ao in s.t:
            n=np.cross(P[1]-P[0],P[2]-P[0]);n/=np.linalg.norm(n)
            for p,u,o in zip(P,U,ao):
                m=sum(q for q,w in D[(g,)+tuple(np.round(p,4))] if w@n>.80);m=m/np.linalg.norm(m);c=(*np.round(p*8000).astype(int),*np.round(m*127).astype(int),*np.round(np.array(u)*65535).astype(int),k,int(round(o*255)))
                if c not in V:V[c]=len(L);L.append(c)
                I.append(V[c])
        return L,I
V=lambda v:(lambda p:at(*uv(v,p)))
def espejo(M,i0):
    """lo mismo del otro lado"""
    g=M.g+1
    for P,U,q,k,ao in M.t[i0:]:M.t.append(([np.array([-P[0][0],*P[0][1:]]),np.array([-P[2][0],*P[2][1:]]),np.array([-P[1][0],*P[1][1:]])],[U[0],U[2],U[1]],q+10000,k,(ao[0],ao[2],ao[1])))
    M.g+=1
M=Malla();li=lambda T,z:float(np.interp(-z,[-q[0] for q in T],[q[1] for q in T]))
MA=[(2.073,.757),(2.046,.775),(2.0,.79),(1.9,.812),(1.704,.845),(1.507,.862),(1.243,.885),(1.013,.895),(.8,.90),(-1.95,.90),(-2.02,.885),(-2.07,.855)]   # medio ancho
CA=[(2.04,1.075),(1.98,1.105),(1.9,1.135),(1.737,1.172),(1.4,1.198),(1.013,1.210),(.80,1.216)]   # capó
AI=[[(lz(X),ly(Y)) for X,Y in P] for P in([(208,445),(213,385),(253,334),(335,306),(416,326),(455,365),(484,432)],[(1008,432),(1032,372),(1070,328),(1132,306),(1200,326),(1240,374),(1282,445)])]
AO=[[(lz(X),ly(Y)) for X,Y in P] for P in([(168,445),(190,385),(243,311),(335,285),(434,305),(471,350),(499,430)],[(974,428),(1001,368),(1049,306),(1131,284),(1217,305),(1266,370),(1304,446)])]
def piso(z):
    y=.657 if z>AO[0][0][0]-.02 else .60 if z<AO[1][-1][0]+.02 else .565
    for i,o in zip(AI,AO):
        m=[((p[0]+q[0])/2,(p[1]+q[1])/2) for p,q in zip(i,o)]
        if m[-1][0]<=z<=m[0][0]:y=max(y,li(m,z))
    return y
hombro=lambda z:li(CA,z)-.085 if z>.80 else 1.184
def ao_y(p):return .55+.45*np.clip((p[1]-.35)/.5,0,1)
# costados
zs=sorted({q[0] for q in MA}|{q[0] for q in CA if q[0]<2.07}|{(p[0]+q[0])/2 for i,o in zip(AI,AO) for p,q in zip(i,o)}|{lz(X) for X in(160,175,500,968,1312)}|{.8,.4,0,-.4,-.8},reverse=True);zs=[z for i,z in enumerate(zs) if i==0 or zs[i-1]-z>.004]
i0=len(M.t);M.pieza();G=[]
for z in zs:
    b,t,w=piso(z),hombro(z),li(MA,z);G.append([(w*(.965+.035*np.sin(min(1,max(0,(y-.5)/.45))*np.pi/2)-(.012 if j==5 else 0)),y,z) for j,y in enumerate(np.linspace(b,t,6))])
M.rejilla(G,V('lado'),(1,0,0),ao=ao_y)
# cabina: costado y canto del techo
M.pieza();zf=lambda y:np.interp(y,[1.184,1.216,1.743,1.805],[.812,.808,.590,.562]);zt=lambda y:np.interp(y,[1.184,1.805],[-1.982,-1.916]);xc=lambda y:np.interp(y,[1.184,1.743,1.805],[.872,.783,.728])
G=[]
for y in(1.184,1.36,1.55,1.743):
    f,b=zf(y),zt(y);G.append([(xc(y),y,f+(b-f)*t) for t in np.linspace(0,1,9)])
M.rejilla(G,V('lado'),(1,0,0))
G=[[(xc(y),y,zf(y)+(zt(y)-zf(y))*t) for t in np.linspace(0,1,9)] for y in(1.743,1.778,1.805)];G[1]=[(.760,1.779,p[2]) for p in G[1]];M.rejilla(G,V('lado'),(1,.8,0))
# repisa entre puerta y vidrio
M.pieza();M.rejilla([[(li(MA,z)*.988,1.184,z) for z in(.80,0,-1,-1.95)],[(.872,1.186,z) for z in(.812,0,-1,-1.982)]],V('lado'),(0,1,0))
# guardafangos
for i,o in zip(AI,AO):
    X=1.095
    for a1,b1 in zip(o,o[1:]):
        nz=b1[1]-a1[1];st=abs(b1[1]-a1[1])>abs(b1[0]-a1[0])*1.1;M.quad([(.86,a1[1],a1[0]),(X,a1[1],a1[0]),(X,b1[1],b1[0]),(.86,b1[1],b1[0])],[at(*uv('frente' if st else 'arriba',(max(.935,p) if p<1 else X-.01,y,z))) for p,y,z in((.86,a1[1],a1[0]),(X,a1[1],a1[0]),(X,b1[1],b1[0]),(.86,b1[1],b1[0]))],(0,.6,nz*3))
    M.pieza();cc=[(np.array(p)*.5+np.array(q)*.5) for p,q in zip(i,o)]
    for (a1,b1),(c1,d1) in zip(zip(o,o[1:]),zip(i,i[1:])):
        P=[(X,a1[1],a1[0]),(X,b1[1],b1[0]),(X-.004,d1[1],d1[0]),(X-.004,c1[1],c1[0])];M.quad(P,[at(*uv('lado',p)) for p in P],(1,0,0))
    M.pieza()
    for c1,d1 in zip(i,i[1:]):M.quad([(X-.004,c1[1],c1[0]),(X-.004,d1[1],d1[0]),(.55,d1[1],d1[0]),(.55,c1[1],c1[0])],[NEG]*4,(0,-1,0),ao=(.6,.6,.3,.3))
    for q,w in((0,1),(-1,-1)):M.pieza();P=[(.86,o[q][1],o[q][0]),(X,o[q][1],o[q][0]),(X,i[q][1],i[q][0]),(.86,i[q][1],i[q][0])];M.quad(P,[NEG]*4,(0,-1,w*.3))
# estribo
M.caja(.84,1.055,.498,.563,lz(968),lz(500),{'x+':'lado','y+':lambda p:at(*uv('arriba',(min(1.04,max(.94,p[0])),p[1],p[2])))})
# manillas, bisagras, base del espejo y ganchos: en relieve
def relieve(X0,Y0,X1,Y1,h):
    z1,z0,y1,y0=lz(X0),lz(X1),ly(Y0),ly(Y1);x=li(MA,(z0+z1)/2)*.985 if y0<1.18 else .87;f=lambda p:at(*uv('lado',(0,np.clip(p[1],y0+.006,y1-.006),np.clip(p[2],z0+.006,z1-.006))));M.caja(x-.01,x+h,y0,y1,z0,z1,{n:f for n in('x+','y+','y-','z+','z-')},sin='x-')
for q in((719,271,768,286,.045),(980,271,1030,286,.045),(518,267,557,296,.022),(518,364,558,393,.022),(794,267,834,296,.022),(794,364,834,393,.022),(501,219,527,242,.05),(143,268,158,302,.03),(1285,272,1340,322,.016)):relieve(*q)
# espejos
f=lambda p:exo('espejo',np.clip(428.9-p[2]*K,309.5,336),np.clip(399.9-p[1]*K,170.5,207));y0,y1=1.275,1.505;z0,z1=lz(555),lz(498)
M.caja(1.145,1.212,y0,y1,z0,z1,{'x+':f,'y+':f,'y-':'negro','z+':'metal','z-':'negro','x-':'negro'});M.tubo((.89,1.27,.72),(1.16,1.385,.70),.018,lambda p:MET,7)
# lucecitas de atrás en la esquina y antenas
M.tubo((.892,1.17,lz(1208)),(.892,ly(196),lz(1208)),.011,lambda p:NEG,6)
espejo(M,i0)
# capó, con su lomo del medio
M.pieza();zc=[2.04,1.98,1.935,1.88,1.82,1.737,1.55,1.4,1.2,1.02,1.0,.90,.80];xf=[-1,-.965,-.90,-.62,-.52,-.47,-.25,0,.25,.47,.52,.62,.90,.965,1]
def alto(x,z):
    w=li(MA,z)*.988;t=x/w;y=li(CA,z)+.012*(1-t*t);e=min(1,max(0,(1.93-z)/.07))*min(1,max(0,(z-1.0)/.03));return y+.022*e*min(1,max(0,(.45+.03*(1.9-z)-abs(x))/.05))
G=[]
for z in zc:
    w=li(MA,z)*.988;f=[]
    for t in xf:
        q=abs(t);y=hombro(z) if q==1 else hombro(z)+.052 if q>.95 else li(CA,z)-.006 if q>.89 else alto(t*w,z);f.append((t*w,y,z))
    G.append(f)
M.rejilla(G,lambda p:at(*uv('arriba',(np.clip(p[0],-li(MA,p[2])*.965,li(MA,p[2])*.965),p[1],p[2]))),(0,1,0))
# cara: parrilla y faros
M.pieza();ys=[.657,.80,1.0,1.045,1.075];zz=[2.073,2.076,2.076,2.066,2.04];xs=[-1,-.96,-.5,0,.5,.96,1]
G=[[(t*(.757 if abs(t)<1 else .757)*(1 if abs(t)<1 else 1),y,z-(.016 if abs(t)==1 else 0)) for t in xs] for y,z in zip(ys,zz)];M.rejilla(G,V('frente'),(0,0,1),ao=ao_y)
def domo(cx,cy,z,r,h,v,k=0,n=20,sg=1,aro=0):
    M.pieza();f=lambda p:at(*uv(v,p));R=[(0,1),(.45,.86),(.80,.42),(1,0)];G=[[(cx+np.sin(t)*r*q,cy+np.cos(t)*r*q,z+sg*h*w) for t in np.linspace(0,2*np.pi,n+1)] for q,w in R];M.rejilla(G,f,(0,0,sg),k)
    if aro:
        M.pieza();G=[[(cx+np.sin(t)*r*1.0,cy+np.cos(t)*r*1.0,z+sg*0) for t in np.linspace(0,2*np.pi,n+1)],[(cx+np.sin(t)*r*1.17,cy+np.cos(t)*r*1.17,z+sg*.012) for t in np.linspace(0,2*np.pi,n+1)],[(cx+np.sin(t)*r*1.20,cy+np.cos(t)*r*1.20,z-sg*aro) for t in np.linspace(0,2*np.pi,n+1)]];M.rejilla(G,lambda p:at(*uv(v,(cx+(p[0]-cx)*.97,cy+(p[1]-cy)*.97,0))),lambda c:(c[0]-cx,c[1]-cy,.4*sg))
for X in(377,1108):
    u,w=fre(X,590);domo((u-1000.6)/K,(397.3-w)/K,2.098,.104,.030,'frente',1,aro=.03)
# ranuras de la parrilla hacia adentro
for X in(560,620,681,741,802,863,922):
    u0,w0=fre(X-15,512);u1,w1=fre(X+15,668);x0,x1,y1,y0=(u0-1000.6)/K,(u1-1000.6)/K,(397.3-w0)/K,(397.3-w1)/K
    for q in(x0-.012,x1):M.caja(q,q+.012,y0,y1,2.07,2.092,{'z+':lambda p,q=q:at(*uv('frente',(q-.02 if q<(x0+x1)/2 else q+.032,p[1],0))),'x+':lambda p,q=q:at(*uv('frente',(q-.02 if q<(x0+x1)/2 else q+.032,p[1],0))),'x-':lambda p,q=q:at(*uv('frente',(q-.02 if q<(x0+x1)/2 else q+.032,p[1],0)))},sin='z- y+ y-')
# parabrisas, luneta y techo
M.pieza();G=[[(t*np.interp(y,[1.216,1.743,1.805],[.862,.783,.728]),y,zf(y)+.012*(1-t*t)) for t in np.linspace(-1,1,9)] for y in(1.216,1.4,1.6,1.743,1.805)];M.rejilla(G,V('frente'),(0,.3,1))
M.pieza();G=[[(t*xc(y),y,zt(y)) for t in np.linspace(-1,1,7)] for y in(1.184,1.45,1.743,1.805)];M.rejilla(G,V('atras'),(0,.1,-1))
M.pieza();G=[[(t*.728,1.805+.022*(1-abs(t)**2.5)*min(1,(1-abs(2*q-1))*9),.562+(-1.916-.562)*q) for t in(-1,-.9,-.7,-.35,0,.35,.7,.9,1)] for q in(0,.04,.12,.3,.5,.7,.88,.96,1)];M.rejilla(G,V('arriba'),(0,1,0))
# gomitas de los limpiaparabrisas quedan pintadas; atrás: tapa, repisa y cola
M.pieza();G=[[(t*w,y,z) for t in(-1,-.6,0,.6,1)] for y,z,w in((1.184,-1.982,.872),(1.176,-2.03,.868),(1.150,-2.07,.855))];M.rejilla(G,lambda p:at(*uv('atras',(p[0],min(p[1],1.150),p[2]))),(0,1,-.4))
M.pieza();G=[[(t*.855,y,z) for t in(-1,-.92,-.4,0,.4,.92,1)] for y,z in((1.150,-2.07),(1.10,-2.085),(.90,-2.085),(.655,-2.07))];M.rejilla(G,V('atras'),(0,0,-1),ao=ao_y)
M.pieza();M.quad([(-.88,.657,2.07),(.88,.657,2.07),(.88,.60,-2.07),(-.88,.60,-2.07)],[NEG]*4,(0,-1,0),ao=(.4,)*4)
for X0,X1 in((226,280),(1202,1256)):
    u0,w0=atr(X0,512);u1,w1=atr(X1,598);xs2=sorted([(1000.6-u0)/K,(1000.6-u1)/K]);M.caja(xs2[0],xs2[1],(797.1-w1)/K,(797.1-w0)/K,-2.105,-2.08,{n:'atras' for n in('x+','x-','y+','y-','z-')},2,sin='z+')
for X0,Y0,X1,Y1 in((992,484,1174,542),(992,640,1174,698)):
    u0,w0=atr(X0,Y0);u1,w1=atr(X1,Y1);M.caja((1000.6-u1)/K,(1000.6-u0)/K,(797.1-w1)/K,(797.1-w0)/K,-2.108,-2.08,{n:(lambda p,a=(1000.6-u1)/K+.006,b=(1000.6-u0)/K-.006,c=(797.1-w1)/K+.006,d=(797.1-w0)/K-.006:at(*uv('atras',(np.clip(p[0],a,b),np.clip(p[1],c,d),0)))) for n in('x+','x-','y+','y-','z-')},sin='z+')
# interior oscuro y chasis
M.caja(-.56,.56,.42,1.05,-1.98,1.98,{},sin='y+');M.caja(-.70,.70,.44,.56,-1.0,1.0,{'x+':'metal','x-':'metal'})
for z in(1.319,-1.30):M.tubo((-.80,.437,z),(.80,.437,z),.055,lambda p:NEG,8)
# defensa delantera, exploradoras, placa, protector y barras
M.caja(-.930,.930,.628,.785,2.145,2.297,{'z+':'frente','y+':lambda p:at(*uv('arriba',(np.clip(p[0],-.90,.90),p[1],np.clip(p[2],2.155,2.285)))),'x+':'metal','x-':'metal','y-':'negro','z-':'negro'})
for s in(-1,1):M.caja(s*.55-.06,s*.55+.06,.60,.72,2.0,2.16,{'x+':'metal','x-':'metal'})
for X in(440,1046):
    u,w=fre(X,779);domo((u-1000.6)/K,(397.3-w)/K,2.312,.052,.022,'frente',1,16,aro=.03)
u0,w0=fre(638,746);u1,w1=fre(846,826);M.caja((u0-1000.6)/K,(u1-1000.6)/K,(397.3-w1)/K,(397.3-w0)/K,2.29,2.335,{n:'frente' for n in('z+','x+','x-','y+','y-')},sin='z-')
M.pieza();P=[(-.665,.628,2.20),(.665,.628,2.20),(.665,.45,1.98),(-.665,.45,1.98)];M.quad(P,[at(*uv('frente',(p[0]*.99,.612 if p[1]>.6 else .492,0))) for p in P],(0,-.2,1))
fd=lambda p:exo('defensa',np.clip(1000.6+p[0]*K,929.6,1071),np.clip(397.3-p[1]*K,211.6,285))
for s in(-1,1):M.tubo((s*.425,.76,2.222),(s*.425,1.205,2.222),.038,fd,12);M.tubo((s*.425,1.205,2.222),(s*.425,1.238,2.222),.034,fd,12)
M.tubo((-.42,1.197,2.222),(.42,1.197,2.222),.034,fd,12,tapa=False)
M.tubo((.519,1.19,1.298),(.519,1.335,1.298),.020,lambda p:NEG,9)   # toma de aire del capó
# defensa de atrás
M.caja(-.805,.805,.507,.677,-2.175,-2.03,{'z-':'atras','x+':'metal','x-':'metal','y+':'metal','y-':'negro'});M.caja(-.35,.35,.43,.51,-2.10,-1.9,{'z-':'metal'})
# goma: cara de lado, tacos y banda
def goma(M,R,w,n,rr,dib,banda,cx=0,cy=0,cz=0,eje='x',dos=True):
    """goma acostada en el eje x (o z). rr: radio del dibujo en su recorte"""
    def P(x,r,t):
        q=(x,np.cos(t)*r,np.sin(t)*r);return (cx+q[0],cy+q[1],cz+q[2]) if eje=='x' else (cx+q[2],cy+q[1],cz-q[0])
    def U(r,t,s=1):return ex(dib,.5+np.sin(t)*-.5*rr*r/R*s,.5-np.cos(t)*.5*rr*r/R)
    H=lambda q:q if eje=='x' else (0,0,-q[0]);T=np.linspace(0,2*np.pi,n*2+1);ta=lambda i:R if i%2 else R-.013
    for s in((1,-1) if dos else (1,)):
        M.pieza();A=[(0,.030),(.17,.030),(.185,.012),(.34,-.030),(.50,-.040),(.565,-.012),(.60,.004),(.80,.014),(.93,.0)]
        an=T[::2] if n>16 else T
        G=[[P(s*(w/2+x),r*R,t) for t in an] for r,x in A];UU=[[U(r*R,t,s) for t in an] for r,x in A];M.rejilla(G,UU,H((s,0,0)))
        M.pieza()
        for i in range(len(T)-1):   # hombro con los tacos
            r=R if i%2 else R-.016;t0,t1=T[i],T[i+1];M.quad([P(s*w/2,.93*R,t0),P(s*w/2,.93*R,t1),P(s*(w/2-.030),r,t1),P(s*(w/2-.030),r,t0)],[U(.93*R,t0,s),U(.93*R,t1,s),U(.985*R,t1,s),U(.985*R,t0,s)],H((s,0,0)))
            if i%2:
                for t in(t0,t1):M.tri([P(s*w/2,.93*R,t),P(s*(w/2-.030),R,t),P(s*(w/2-.030),R-.016,t)],[NEG]*3,None)
    M.pieza();m=6
    for i in range(len(T)-1):
        r=R if i%2 else R-.013;t0,t1=T[i],T[i+1];k=len(T)-1;f0=(i/k*m)%2;f1=f0+m/k;tv=lambda f:f if f<=1 else 2-f;a1=w/2-.030;q=P(0,r,(t0+t1)/2);c=np.array(P(0,0,0));P4=[P(-a1,r,t0),P(a1,r,t0),P(a1,r,t1),P(-a1,r,t1)];M.quad(P4,[banda(0,tv(f0)),banda(1,tv(f0)),banda(1,tv(min(2,f1))),banda(0,tv(min(2,f1)))],np.array(q)-c)
        M.quad([P(-a1,R-.016,t0),P(a1,R-.016,t0),P(a1,R,t0),P(-a1,R,t0)],[NEG]*4,None)   # pared del taco
bd=lambda fx,fy:ex('banda',.06+fx*.88,.02+fy*.96)
goma(M,.390,.230,26,.965,'repuesto',bd,.221,1.042,-2.218,'z',True);M.tubo((.221,1.042,-2.08),(.221,1.042,-2.14),.12,lambda p:NEG,10)
W=Malla();goma(W,.430,.290,30,.965,'goma',bd)
out={}
for n,m in(('cuerpo',M),('goma',W)):
    L,I=m.saca();L=np.array(L);b=np.zeros(len(L),dtype=[('p','<i2',3),('k','u1'),('o','u1'),('n','i1',3),('_','u1'),('u','<u2',2)]);b['p']=L[:,:3];b['n']=L[:,3:6];b['u']=L[:,6:8].clip(0,65535);b['k']=L[:,8];b['o']=L[:,9];assert b.dtype.itemsize==16
    out[n]={'nv':len(L),'n':len(I),'v':base64.b64encode(b.tobytes()).decode(),'i':base64.b64encode(np.array(I,'<u2').tobytes()).decode()};print(n,len(L),'puntos',len(I)//3,'triángulos')
D=sys.argv[1] if len(sys.argv)>1 else os.path.join(AQ,'../../publico/p')
open(os.path.join(D,'jeep.js'),'w').write('(window.VEHI=window.VEHI||{}).jeep='+json.dumps(out,separators=(',',':'))+';')
img=np.dstack([T.clip(0,255)[...,::-1],A]).astype(np.uint8);cv2.imwrite(os.path.join(D,'jeep.webp'),img,[cv2.IMWRITE_WEBP_QUALITY,93]);print(img.shape,os.path.getsize(os.path.join(D,'jeep.webp'))//1024,'KB',os.path.getsize(os.path.join(D,'jeep.js'))//1024,'KB')
if os.environ.get('VER'):cv2.imwrite(os.environ['VER'],img[...,:3])
