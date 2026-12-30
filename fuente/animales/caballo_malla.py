"""Arma el caballo con el diseño del dueño (caballo-diseno.jpg): malla con huesos, cola y cernejas de pelo suelto, estribos y pintura de las cuatro vistas.
Uso: python3 caballo_malla.py ../../publico/p"""
import sys,os,json,base64
import numpy as np,cv2
from scipy import ndimage as nd
import caballo_figura as FG
from caballo_figura import elip,cono,une,junta,tubo,sim,curva,sobre,EJ
from perro_malla import reduce,trozos,entero
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'../vehiculos'))
q_=1248/1536;K=321*q_;C={'lado':(561.3*q_,718.2*q_),'arriba':(561.3*q_,873*q_),'frente':(1056.9*q_,718.2*q_),'atras':(1322.4*q_,718.2*q_)}
# ---------- forma: la de la plantilla, ajustada a lo que pintó el diseño ----------
def cuerpo(p):
    p=sim(p)
    tr=junta([elip(p,(0,1.215,.44),(.235,.335,.36),-.10),elip(p,(0,1.20,.04),(.275,.300,.50)),elip(p,(0,1.265,-.42),(.255,.285,.36),.12),elip(p,(.115,1.20,-.52),(.150,.275,.265),.1),elip(p,(0,1.44,.40),(.075,.135,.24),.12),elip(p,(.095,1.12,.66),(.115,.170,.150))],.12)
    c=p*np.array((1.32,1,1),'f4');cu=junta([cono(c,(0,1.30,.56),(0,1.62,.83),.215,.140),cono(c,(0,1.44,.46),(0,1.76,.80),.105,.085),cono(c,(0,1.62,.83),(0,1.865,1.01),.140,.105)],.12)*.80
    ca=junta([elip(p,(0,1.905,1.065),(.092,.098,.120),.5),elip(p,(.050,1.800,1.075),(.048,.118,.110),.35),cono(p,(0,1.865,1.13),(0,1.625,1.345),.080,.052),cono(p,(.018,1.775,1.12),(.010,1.590,1.300),.066,.040),elip(p,(0,1.590,1.362),(.054,.060,.062),.5),elip(p,(.030,1.612,1.378),(.026,.036,.034),.5),elip(p,(.066,1.880,1.150),(.026,.022,.038),.5)],.040)
    ca=np.maximum(ca,-elip(p,(.049,1.600,1.402),(.012,.015,.010),.5)*.8)                          # hueco de la nariz
    ca=np.maximum(ca,-elip(p,(.092,1.870,1.170),(.018,.0135,.022),.5)*.9);ca=np.minimum(ca,elip(p,(.066,1.870,1.168),(.0205,.0195,.0215)))   # cuenca y ojo
    qu=junta([cono(p,(0,1.655,1.235),(0,1.545,1.318),.040,.032),elip(p,(0,1.530,1.330),(.036,.026,.036))],.02);ca=une(ca,qu,.008)
    d=une(junta([tr,cu],.16),ca,.055)
    q=p.copy();o=cono(q,(.056,1.965,1.045),(.070,2.105,1.075),.036,.006);o=une(o,elip(q,(.063,2.02,1.058),(.028,.060,.026),.2),.02);h=cono(p,(.064,1.985,1.090),(.071,2.080,1.090),.020,.004);d=une(d,np.maximum(o,-h),.025)
    x=.150;m=junta([elip(p,(.165,1.080,.500),(.092,.230,.150),.12),cono(p,(.160,.930,.478),(x,.640,.473),.094,.060),elip(p,(.156,.870,.500),(.070,.150,.078))],.07)
    m2=junta([cono(p,(x,.640,.470),(x,.500,.478),.057,.052),elip(p,(x,.545,.482),(.050,.068,.054)),cono(p,(x,.470,.474),(x,.215,.474),.040,.036),elip(p,(x,.200,.470),(.041,.046,.050)),cono(p,(x,.180,.482),(x,.095,.530),.040,.047)],.020)
    t=junta([elip(p,(.150,1.050,-.560),(.118,.290,.225),-.18),elip(p,(.158,.930,-.520),(.088,.170,.125),-.15),cono(p,(.155,.840,-.590),(x,.600,-.695),.093,.053)],.09)
    t2=junta([cono(p,(x,.600,-.690),(x,.500,-.735),.054,.047),elip(p,(x,.525,-.745),(.043,.080,.060),-.2),cono(p,(x,.470,-.728),(x,.215,-.702),.045,.038),elip(p,(x,.200,-.702),(.043,.047,.050)),cono(p,(x,.180,-.688),(x,.095,-.640),.041,.048)],.020)
    d=une(d,une(m,m2,.05),.07);d=une(d,une(t,t2,.05),.075)
    for z in(.553,-.617):
        y=p[:,1];r=np.interp(y,[0,.10],[.068,.054]);k=np.hypot(p[:,0]-x,(p[:,2]-(z-.004-(y-.05)*.36))*.86)-r;ch=np.maximum(k,np.maximum(-y,y-.095));d=une(d,ch,.010)
    return d
FG.cuerpo=cuerpo
def crin(p,d):
    q=sim(p);D=FG.pelo(p,d);co=tubo(p,FG_COLA,[r+.02 for r in FG_COLR],.01);return np.where((p[:,2]<-.55),9.,D)
FG_COLA=[(0,a,b) for a,b in curva([(1.425,-.735),(1.400,-.835),(1.240,-.925),(.980,-.965),(.700,-.970),(.450,-.955),(.300,-.945)],16)];FG_COLR=list(np.interp(np.linspace(0,1,16),[0,.08,.3,.6,.85,1],[.046,.052,.078,.086,.060,.014]))
def montura(p,d):
    s=FG.silla(p,d);q=sim(p);X=.306
    # sin el estribo: ese va aparte
    return np.where((q[:,0]>.262)&(q[:,1]<1.0),9.,s)
def todo(p):d=cuerpo(p);return np.stack([d,crin(p,d),montura(p,d)],1)
def forma(p):
    d=todo(p);return np.minimum(une(d[:,0],d[:,1],.012),d[:,2])
def grad(f,P,e=.002):
    I=np.eye(3,dtype='f4')*e;N=np.stack([trozos(f,P+I[a])-trozos(f,P-I[a]) for a in range(3)],1);return N/(np.linalg.norm(N,axis=1)[:,None]+1e-9)
def cubos(f,lo,hi,h):
    from skimage.measure import marching_cubes
    X,Y,Z=[np.arange(a,b,h) for a,b in zip(lo,hi)];G=np.stack(np.meshgrid(X,Y,Z,indexing='ij'),-1).reshape(-1,3).astype('f4');D=trozos(f,G).reshape(len(X),len(Y),len(Z));V,F,_,_=marching_cubes(D,0.);V=V*h+np.array(lo)
    c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=grad(f,V[F].mean(1).astype('f4'));return V,(F if (c*N).sum(1).mean()>0 else F[:,::-1])
def medio():
    V,F=cubos(forma,(0,-.012,-.86),(.36,2.14,1.45),.0072);V[V[:,0]<1e-5,0]=0;print('fina',len(F),flush=True);return V,F
# ---------- huesos: nombre, de (x,y,z) a (x,y,z), grueso ----------
HU=[('pelvis',(0,1.26,-.38),(0,1.26,-.60),.22),('pecho',(0,1.24,.38),(0,1.24,.60),.20),('silla',(0,1.28,-.18),(0,1.28,.20),.25),('cuello1',(0,1.42,.58),(0,1.60,.78),.15),('cuello2',(0,1.66,.84),(0,1.82,.97),.11),('cabeza',(0,1.90,1.05),(0,1.60,1.36),.075),
    ('orejaI',(.063,1.995,1.055),(.070,2.10,1.072),.022),('orejaD',(-.063,1.995,1.055),(-.070,2.10,1.072),.022)]
for s in(1,-1):HU+=[('hombro',(s*.165,1.20,.44),(s*.162,.98,.47),.090),('antebrazo',(s*.158,.84,.480),(s*.150,.62,.475),.062),('canaD',(s*.150,.50,.476),(s*.150,.26,.474),.044),('cascoD',(s*.150,.150,.500),(s*.150,.05,.555),.050),
    ('muslo',(s*.150,1.16,-.52),(s*.158,1.00,-.45),.110),('pierna',(s*.156,.86,-.55),(s*.150,.64,-.675),.066),('canaT',(s*.150,.51,-.738),(s*.150,.26,-.706),.046),('cascoT',(s*.150,.150,-.668),(s*.150,.05,-.612),.050)]
CO=np.array(FG_COLA)
NC=[0,2,4,6,8,10,12,15]
for i in range(7):HU.append(('cola%d'%(i+1),tuple(CO[NC[i]]),tuple(CO[NC[i+1]]),.04))
HU+=[('estriboI',(.306,1.03,.045),(.306,.80,.045),.03),('estriboD',(-.306,1.03,.045),(-.306,.80,.045),.03)]
NH=len(HU);H={n:i for i,(n,*_) in enumerate(HU)}
def pesos(V,F=None,mat=None):
    d=np.stack([np.maximum(np.linalg.norm(V-(np.array(a)+np.clip((V-np.array(a))@(np.array(b)-np.array(a))/np.sum((np.array(b)-np.array(a))**2),0,1)[:,None]*(np.array(b)-np.array(a))),axis=1)-r,0) for _,a,b,r in HU],1)
    d[:,-9:]+=9;or_=(V[:,1]>1.985)&(V[:,2]>.99);d[:,[H['orejaI'],H['orejaD']]]+=np.where(or_,0,.10)[:,None]
    w=(.030/(d+.030))**4;w/=w.sum(1)[:,None]
    if F is not None:
        E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);n=np.zeros(len(V));np.add.at(n,E[:,0],1)
        for _ in range(4):
            s=np.zeros_like(w);np.add.at(s,E[:,0],w[E[:,1]]);w=.5*w+.5*s/n[:,None]
    if mat is not None:
        s=(mat==2)&(np.abs(V[:,2])<.325)&(V[:,1]>1.0);w[s]=0;w[s,H['silla']]=1
        ca=(V[:,1]<.105);z=V[:,2]>0
        for x in(1,-1):
            for de in(0,1):
                i=ca&(V[:,0]*x>0)&(z==(de==0));w[i]=0;w[i,8+(0 if x>0 else 8)+(3 if de==0 else 7)]=1
    return w
HACIA=np.array([(1,0,0),(0,1,0),(0,0,1),(0,0,-1)],'f4')
def vistas(V,N,F):
    w=np.stack([np.abs(N[:,0])**2.4+.02,np.maximum(N[:,1],0)**3,np.maximum(N[:,2],0)**3,np.maximum(-N[:,2],0)**3],1);w[:,0]+=np.maximum(-N[:,1],0)*1.2
    for k in(1,2,3):
        t=np.full(len(V),9.,'f4')
        for s in np.arange(.03,2.3,.025):t=np.minimum(t,trozos(forma,(V+HACIA[k]*s+N*.006).astype('f4')))
        w[:,k]*=(t>.001)|((k>1)&(V[:,1]<.72))        # las patas tapadas usan la pintura de la otra pata, que cae en el mismo sitio
    z,y=V[:,2],V[:,1];w[:,3]*=np.where(y>1.44,.35,1);w[:,2]*=np.where((z<.45)&(y>.75),.15,1)
    sil=(np.abs(z)<.33)&(y>1.40);w[:,1]*=np.where(sil,2.2,1)
    w/=w.sum(1)[:,None];E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]]);n=np.zeros(len(V));np.add.at(n,E[:,0],1)
    for _ in range(2):s=np.zeros_like(w);np.add.at(s,E[:,0],w[E[:,1]]);w=.6*w+.4*s/n[:,None]
    return w/w.sum(1)[:,None]
def arma(V,F):
    P=V.astype('f4');N=grad(forma,P);D=trozos(todo,P);mat=D.argmin(1);W=pesos(V,F,mat);U=vistas(V,N,F);ao=np.ones(len(V))
    for s,k in((.02,.30),(.05,.30),(.12,.25)):ao-=k*np.clip(1-trozos(forma,(P+N*s).astype('f4'))/s,0,1)
    ao=np.clip(ao,.3,1);ao[(N[:,1]<-.6)&(V[:,1]<.03)]=.30;T=V.copy();ab=np.clip(-N[:,1]-.40,0,.5)*2;T[:,1]+=ab*np.clip(.23-np.abs(V[:,0]),0,.2)*np.where((V[:,1]>.80)&(V[:,2]<.75),.8,.08)
    k=np.zeros(len(V),int);e=(np.linalg.norm(np.stack([np.abs(V[:,0])-.066,V[:,1]-1.870,V[:,2]-1.168],1),axis=1)<.0235)&(np.abs(V[:,0])>.070);k[e]=1
    return dict(P=V,N=N,W=W,U=U,ao=ao,T=T,k=k,F=F)
def junta_mallas(L):
    o={k:np.concatenate([l[k] for l in L]) for k in('P','N','W','U','ao','T','k')};n=0;f=[]
    for l in L:f.append(l['F']+n);n+=len(l['P'])
    o['F']=np.concatenate(f);return o
def suelto(P,N,F,k,W,T=None,vi=0,ao=1.):
    P=np.array(P,float);n=len(P)
    if np.isscalar(W):w=np.zeros((n,NH));w[:,W]=1;W=w
    U=np.zeros((n,4));U[:,vi]=1;return dict(P=P,N=np.array(N,float),W=np.array(W),U=U,ao=np.broadcast_to(np.array(ao,float),(n,)).copy(),T=P.copy() if T is None else np.array(T,float),k=np.full(n,k),F=np.array(F,int))
def pcola(t):
    """a cuál hueso de la cola va cada punto (t de 0 a 1)"""
    n=NC;s=t*15;w=np.zeros((len(t),NH));m=[(n[i]+n[i+1])/2 for i in range(7)]
    for i in range(7):w[:,H['cola1']+i]=np.clip(np.minimum((s-m[i-1])/(m[i]-m[i-1]) if i else 1.,(m[i+1]-s)/(m[i+1]-m[i]) if i<6 else 1.),0,1)
    w/=w.sum(1)[:,None];b=np.clip(1-s/1.6,0,1)[:,None];w*=1-b;w[:,0]+=b[:,0];return w
def cola(n=20,mechas=104,seg=11,semilla=5):
    """cola de mechones: un centro macizo y encima mechones de verdad, cada uno con su largo y su punta fina.
    El borde lo hace la forma y no una pintura recortada (así no sale con escalones). U = (a lo ancho, a lo largo, suerte, brillo)"""
    r=np.random.default_rng(semilla);c=curva([a[1:] for a in FG_COLA],n);t=np.linspace(0,1,n);R=np.interp(t*15,range(16),FG_COLR)
    c=np.vstack([c,c[-1]+(c[-1]-c[-3])/2*np.arange(1,6)[:,None]]);R=np.append(R,R[-1]*np.array([.92,.82,.70,.6,.5]));t=np.linspace(0,1+5/(n-1),n+5)
    tan=np.gradient(c,axis=0);tan/=np.linalg.norm(tan,axis=1)[:,None];nor=np.stack([tan[:,1],-tan[:,0]],1);nor*=np.where(nor[:,1:2]>0,-1,1)
    I=lambda A,x:np.interp(x,t,A);eje=lambda x:np.stack([I(c[:,0],x),I(c[:,1],x)],-1);no=lambda x:np.stack([I(nor[:,0],x),I(nor[:,1],x)],-1)
    P,N,F,U,ts,ao=[],[],[],[],[],[]
    def pon(p,q,u,x,o):P.append(p);N.append(q);U.append(u);ts.append(x);ao.append(o)
    # centro: nace grueso en el maslo y se afina hasta desaparecer entre los mechones
    M=10;K=13
    for i in range(K):
        x=i/(K-1)*.90;a0=eje(x);n0=no(x);ra=I(R,x)*np.interp(x,[0,.10,.35,.70,.90],[.96,.86,.66,.36,.02])
        for j in range(M):a=j/M*2*np.pi;pon((np.sin(a)*ra,a0[0]+n0[0]*np.cos(a)*ra,a0[1]+n0[1]*np.cos(a)*ra),(np.sin(a),n0[0]*np.cos(a),n0[1]*np.cos(a)),(abs(j/M*2-1),x*.8,.35,.2),x,.55)
    for i in range(K-1):
        for j in range(M):a,b=i*M+j,i*M+(j+1)%M;F+=[[a,b,b+M],[a,b+M,a+M]]
    for h in range(mechas):
        capa=h/mechas;an=(h*2.39996+r.uniform(-.25,.25))%(2*np.pi);x0=max(0.,r.uniform(-.10,.46)) if h>9 else 0.
        x1=r.uniform(.72,1.04) if h%3 else r.uniform(.96,1.20);x1=max(x1,x0+.42);fino=h%4==3;w=r.uniform(.0045,.0085) if fino else r.uniform(.010,.020)*(1.35 if h<24 else 1);su=r.random();ab=r.uniform(.62,1.04)+(.10 if fino else 0)
        on,fa=r.uniform(.08,.30),r.uniform(0,6.28);gi=r.uniform(-.35,.35);o=len(P)
        for k in range(seg+1):
            v=k/seg;x=x0+(x1-x0)*v;a0=eje(x);n0=no(x);A=an+gi*v+on*np.sin(v*5+fa)
            ra=I(R,x)*np.interp(x,[0,.10,.40,.80,1.2],[.98,.90,.92,1.12,1.22])*(ab if v>.12 else ab*.9+.1*v/.12)*(1-.12*v)+.004;ra*=np.interp(v,[0,.10,1],[.80 if x0>0 else 1,1,1])
            wi=w*np.interp(v,[0,.12,.45,.78,.93,1],[.55 if x0>0 else 1.,.95,1.,.66,.28,.0]);s_,c_=np.sin(A),np.cos(A)
            for e in(-1,0,1):
                q=e*wi;b=ra+(.0065 if e==0 else 0.)*(1-v*.6);px_=s_*b+c_*q;pn=c_*b-s_*q
                nx,nn=s_+c_*e*.55,c_-s_*e*.55;pon((px_,a0[0]+n0[0]*pn,a0[1]+n0[1]*pn),(nx,n0[0]*nn+.10,n0[1]*nn),(e*.5+.5,min(1,x/1.2),su,ab*.9 if e==0 else ab*.7),x,np.interp(x,[0,.3,1.2],[.80,.95,1.])*(.45+.55*min(1,max(0,(ab-.60)/.40))))
            if k:
                b=o+(k-1)*3
                for q in(0,1):F+=[[b+q,b+q+3,b+q+4],[b+q,b+q+4,b+q+1]]
    P=np.array(P);W=pcola(np.clip(np.array(ts),0,1));m=suelto(P,N,F,2,W,ao=np.array(ao));m['U']=np.clip(np.array(U),0,1)
    # hacia dónde corre el pelo en cada punta: con eso brilla parejo a lo largo
    D=np.zeros_like(P);D[:M*(K-1)]=P[M:M*K]-P[:M*(K-1)];D[M*(K-1):M*K]=D[M*(K-2):M*(K-1)]
    G=P[M*K:].reshape(-1,seg+1,3,3);C=G[:,:,1:2];E=np.gradient(C,axis=1);D[M*K:]=np.broadcast_to(E,G.shape).reshape(-1,3);m['T']=D/(np.linalg.norm(D,axis=1)[:,None]+1e-9);return m
def cinta(P,F,hueso,k=2,ao=.95,N=None):return suelto(P,N if N is not None else np.tile((.4,.9,0),(len(P),1)),F,k,hueso,ao=ao)
def riendas3d(n):
    P,F=[],[]
    for s in(1,-1):
        o=len(P)
        for i in range(n+1):
            for j in range(5):P.append((i/n,j/5,s))
        for i in range(n):
            for j in range(5):a,b=o+i*5+j,o+i*5+(j+1)%5;F+=[[a,b,b+5],[a,b+5,a+5]]
    return suelto(P,np.tile((0,1.,0),(len(P),1)),F,5,0)
def melena():
    """crin suelta por los dos lados: nace en el filo del cuello y las puntas se mueven solas en el juego"""
    C=curva(FG.CRIN,25)[1:];P,T,U,F=[],[],[],[];X=np.arange(0,.32,.003)
    for s in(1,-1):
        for i,(y0,z0) in enumerate(C):
            a=i/(len(C)-1);la=(.135+.115*np.sin(np.pi*min(1,a*.95+.05))**.7)*1.12
            for j in range(5):
                v=j/4;y=y0+.012-v*la;z=z0-.012*v;d=cuerpo_crin(np.stack([X,np.full_like(X,y),np.full_like(X,z)],1).astype('f4'));k=np.where(d<0)[0];x=(X[k.max()] if len(k) else 0)+.006+.016*v**.6
                P.append((s*x if j else 0,y+(.014 if not j else 0),z));T.append((s*x,max(y,y0-la*.80),z));U.append((1-v,v,0,0))
        o=0 if s>0 else len(C)*5
        for i in range(len(C)-1):
            for j in range(4):a=o+i*5+j;F+=[[a,a+5,a+6],[a,a+6,a+1]]
    P=np.array(P);m=suelto(P,np.stack([np.sign(P[:,0])*.85,np.full(len(P),.5),0*P[:,0]],1),F,6,pesos(P),T,0,.92);m['U']=np.array(U);return m
def cuerpo_crin(p):return forma(p)
def detalles():
    L=[cola(),cola(mechas=34,seg=5)]
    # pelitos sueltos del filo de la crin
    z=np.linspace(.985,.44,30);P=[]
    for a in z:
        Y=np.arange(1.45,2.1,.002);d=forma(np.stack([np.zeros_like(Y),Y,np.full_like(Y,a)],1).astype('f4'));t=Y[np.where(d<0)[0].max()];P+=[(0,t-.020,a),(0,t+.035,a)]
    P=np.array(P);F=[f for i in range(len(z)-1) for f in([2*i,2*i+2,2*i+3],[2*i,2*i+3,2*i+1])];m=cinta(P,F,0);m['W']=pesos(P);L.append(m)
    L.append(melena());L.append(riendas3d(16));
    # estribos: tira de cuero y aro de metal
    X=.306;tira=lambda p:cono(sim(p),(X-.006,1.035,.045),(X,.935,.045),.014,.012);R=[(X,.940,.045),(X,.900,-.018),(X,.800,-.026),(X,.782,.045),(X,.800,.116),(X,.900,.108),(X,.940,.045)]
    def aro(p):
        a=sim(p)*np.array((.62,1,1),'f4');return junta([cono(a,(R[i][0]*.62,)+R[i][1:],(R[i+1][0]*.62,)+R[i+1][1:],.0095,.0095) for i in range(6)],.006)
    for f,k,meta in((tira,3,90),(aro,4,520)):
        V,F=cubos(f,(.25,.74,-.06),(.36,1.07,.16),.0062);V,F=reduce(V,F,meta,lambda c:np.ones(len(c)),lambda V:np.zeros(len(V),bool))
        for s in(1,-1):W=V*[s,1,1];L.append(suelto(W,grad(f,W.astype('f4')),F if s>0 else F[:,::-1],k,H['estriboI' if s>0 else 'estriboD'],ao=.95))
    return L
# ---------- pintura ----------
def recorta(a):
    """quita el verde con su transparencia, para que los pelos no salgan con borde"""
    v=np.median(a[2:14,2:200].reshape(-1,3),0);ex=a[...,1]-np.maximum(a[...,0],a[...,2]);k=np.clip((ex-6)/(v[1]-max(v[0],v[2])-16),0,1);al=1-k;c=np.where(al[...,None]>.08,(a-k[...,None]*v)/np.maximum(al,.08)[...,None],0);c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2])+2);return c.clip(0,255),al
def px(v,P):
    r,b,_=[np.array(e,float) for e in EJ[v]];P=np.array(P,float);return np.stack([C[v][0]+P@r*K,C[v][1]+P@b*K],-1)
def tapa_linea(c,al,L,an,sep):
    """borra una correa: cada lado toma la pintura que tiene al lado"""
    h,w=al.shape;L=np.array(L);yy,xx=np.mgrid[0:h,0:w];m=np.full((h,w),99.);nx=np.zeros((h,w));ny=np.zeros((h,w));sd=np.zeros((h,w))
    for a,b in zip(L[:-1],L[1:]):
        d=b-a;l=np.hypot(*d)+1e-9;t=np.clip(((xx-a[0])*d[0]+(yy-a[1])*d[1])/l**2,0,1);ex,ey=xx-a[0]-t*d[0],yy-a[1]-t*d[1];k=np.hypot(ex,ey);n=(-d[1]/l,d[0]/l);u=k<m;m=np.where(u,k,m);nx=np.where(u,n[0],nx);ny=np.where(u,n[1],ny);sd=np.where(u,ex*n[0]+ey*n[1],sd)
    q=m<an;A=[nd.map_coordinates(c[...,i],[yy+ny*sep-sd*ny*.4,xx+nx*sep-sd*nx*.4],order=1,mode='nearest') for i in range(3)];B=[nd.map_coordinates(c[...,i],[yy-ny*sep-sd*ny*.4,xx-nx*sep-sd*nx*.4],order=1,mode='nearest') for i in range(3)]
    aa=nd.map_coordinates(al,[yy+ny*sep,xx+nx*sep],order=1);ab=nd.map_coordinates(al,[yy-ny*sep,xx-nx*sep],order=1);f=np.clip(sd/an*.9+.5,0,1);f=np.where(ab<.6,1,np.where(aa<.6,0,f));N=np.stack([a_*f+b_*(1-f) for a_,b_ in zip(A,B)],-1);NA=np.maximum(aa,ab)*0+np.where((aa>.6)&(ab>.6),1,np.minimum(aa,ab))
    e=np.clip((an-m)/1.2,0,1)*q;return c*(1-e[...,None])+N*e[...,None],al*(1-e)+NA*e
def pintura(D):
    from comun import nitida
    a=cv2.cvtColor(cv2.imread(os.path.join(AQ,'caballo-diseno.jpg')),cv2.COLOR_BGR2RGB).astype('f8');c,al=recorta(a);R=FG.riendas();A=R[1:].copy()
    for v in('lado','arriba','frente'):
        for s in((1,) if v=='lado' else (1,-1)):
            P=px(v,(A[:-2] if v=='lado' else A[:-3])*[s,1,1]);c,al=tapa_linea(c,al,P,6.0 if v!='frente' else 6.5,11)
    # estribo sobre la barriga
    X=.306;m=np.zeros(al.shape,'u1')
    for v in('lado','frente','atras'):
        for s in(1,-1):
            P=px(v,np.array([(X,1.02,.045),(X,.940,.045),(X,.900,-.018),(X,.800,-.026),(X,.782,.045),(X,.800,.116),(X,.900,.108),(X,.940,.045)])*[s,1,1]);cv2.polylines(m,[np.round(P*8).astype('i4')],False,255,7 if v=='lado' else 9,cv2.LINE_AA,3)
    y0=int(px('lado',(0,.995,0))[1]);m[:y0]=0;barr=(al>.5);m2=m>60;c2=cv2.inpaint(c.clip(0,255).astype('u1'),(m2*255).astype('u1'),4,cv2.INPAINT_TELEA).astype('f8');yb=px('lado',(0,.905,0))[1];yy=np.arange(al.shape[0])[:,None];c=np.where(m2[...,None],c2,c);al=np.where(m2&(yy>yb),0,al)
    f=nd.distance_transform_edt(al<.93,return_distances=False,return_indices=True);yy,xx=np.mgrid[0:al.shape[0],0:al.shape[1]];d0=f-np.stack([yy,xx]);n0=np.hypot(*d0)+1e-6;L=c[f[0],f[1]]
    for ex in(1.5,3.,5.):   # afuera se refleja el pelo de adentro, para que no quede un color corrido
        e=np.minimum(n0,16)+ex;gy=np.clip(np.round(f[0]+d0[0]/n0*e).astype(int),0,al.shape[0]-1);gx=np.clip(np.round(f[1]+d0[1]/n0*e).astype(int),0,al.shape[1]-1);o=(al[gy,gx]>=.93)&(al<.93)
        L=np.where(o[...,None],c[gy,gx],L);break
    # puntas de la cola en mechones
    r0=np.random.default_rng(8);me=nd.gaussian_filter(r0.normal(0,1,al.shape),(7,.75));me/=me.std();co_=np.zeros(al.shape,bool)
    for v,a_,b_ in(('lado',(0,1.33,-.80),(0,.10,-1.09)),('atras',(-.19,1.0,0),(.19,.10,0))):
        P=px(v,[a_,b_]);x0,x1=sorted(P[:,0]);y0_,y1_=sorted(P[:,1]);co_[int(y0_):int(y1_),int(x0):int(x1)]=1
    al=np.where(co_,np.clip(al+me*.30*np.clip(4*al*(1-al),0,1),0,1),al)
    w=np.clip((al-.84)/.12,0,1)[...,None];L=c*w+L*(1-w);L=np.where((al<.5)[...,None],.55*L+.45*nd.gaussian_filter(L,(1.2,1.2,0)),L)
    S=2;R={'lado':(76,26,744,592,0,0),'arriba':(76,612,744,806,0,568),'frente':(764,26,954,592,670,0),'atras':(980,26,1170,592,862,0)};W,H_=1052,762;T=np.zeros((H_*S,W*S,4),'f4');J={};r=np.random.default_rng(3)
    for v,(x0,y0,x1,y1,qx,qy) in R.items():
        Lc=L[y0:y1,x0:x1].astype('f4');q=.62*nitida(Lc,S)+.38*cv2.resize(Lc,None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4);h,w=q.shape[:2];q+=(nd.gaussian_filter(r.normal(0,1,(h,w)),(1.6,.6))*5+nd.gaussian_filter(r.normal(0,1,(h,w)),(2.6,1.2))*6)[...,None]*np.clip(q.mean(2)/60,.35,1)[...,None]
        A=cv2.resize(al[y0:y1,x0:x1].astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC);T[qy*S:qy*S+h,qx*S:qx*S+w,:3]=q;T[qy*S:qy*S+h,qx*S:qx*S+w,3]=np.clip(A,0,1)*255;cx,cy=C[v];sg={'lado':-1,'arriba':-1,'frente':1,'atras':-1}[v];J[v]=[(cx-x0+qx)/W,sg*K/W,(cy-y0+qy)/H_,(K if v=='arriba' else -K)/H_]
    T[T[...,3]<6,3]=1;T=T.clip(0,255);cv2.imwrite(os.path.join(D,'caballo.webp'),np.dstack([T[...,2],T[...,1],T[...,0],T[...,3]]).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,93]);print(T.shape,os.path.getsize(os.path.join(D,'caballo.webp'))//1024,'KB');return J
ESC=14000
def saca(m):
    n=len(m['P']);assert n<65536;b=np.zeros(n,dtype=[('p','<i2',3),('k','u1'),('o','u1'),('n','i1',3),('_','u1'),('t','<i2',3),('_2','<i2'),('u','u1',4),('h','u1',4),('w','u1',4)]);b['p']=np.round(m['P']*ESC);b['k']=m['k'];b['o']=np.round(np.clip(m['ao'],0,1)*255);nn=m['N']/(np.linalg.norm(m['N'],axis=1)[:,None]+1e-9);b['n']=np.round(nn*127);b['t']=np.round(m['T']*ESC);b['u']=np.round(m['U']*255);i=np.argsort(-m['W'],1)[:,:4];w=np.take_along_axis(m['W'],i,1);w/=w.sum(1)[:,None];w=np.round(w*255);w[:,0]+=255-w.sum(1);b['h']=i;b['w']=w
    return {'nv':n,'n':int(m['F'].size),'v':base64.b64encode(b.tobytes()).decode(),'i':base64.b64encode(m['F'].astype('<u2').tobytes()).decode()}
if __name__=='__main__':
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(AQ,'../../publico/p');J=pintura(D)
    if 'pintura' in sys.argv:
        s=open(os.path.join(D,'caballo.js')).read();o=json.loads(s[s.index('=')+1:-1]);o['vistas']=J
    else:
        V,F=medio();o={'esc':ESC,'vistas':J};pe=lambda c:np.where((c[:,2]>.98)&(c[:,1]>1.45),6.,np.where((np.abs(c[:,2])<.34)&(c[:,1]>1.15),2.2,np.where(c[:,1]<.60,1.8,1.)));bo=lambda V:V[:,0]<1e-7;ex=detalles()
        V1,F1=reduce(V,F,5200,pe,bo);print('alta lista',flush=True);V2,F2=reduce(V1,F1,1300,pe,bo);np.savez('/tmp/cab/m.npz',V1=V1,F1=F1)
        for n,(v,f) in(('alta',(V1,F1)),('baja',(V2,F2))):m=arma(*entero(v,f));m=junta_mallas([m]+(ex[:1]+ex[2:] if n=='alta' else ex[1:3]+ex[-5:]));o[n]=saca(m);print(n,len(m['P']),'puntos',len(m['F']),'triángulos')
    open(os.path.join(D,'caballo.js'),'w').write('window.CABALLO='+json.dumps(o,separators=(',',':'))+';');print(os.path.getsize(os.path.join(D,'caballo.js'))//1024,'KB')
