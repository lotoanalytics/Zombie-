"""Aligera la malla, reparte la pintura de las tres vistas, pone los huesos y guarda p/h_comando.js"""
from base import *
from traje_comun import *
import json,ctypes,os
from scipy.spatial import cKDTree
OUT='/home/claude/juego/pub/p/'
B=cuerpo();d=np.load('traje_malla.npz');G0,T0,eq0=d['G'],d['T'].astype('i4'),d['eq']
def nor(P,T):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);A=np.zeros_like(P);[np.add.at(A,T[:,e],f) for e in range(3)];return A/(np.linalg.norm(A,axis=1,keepdims=True)+1e-12)
# suaviza un poquito sin encoger (quita los escalones de los cuadritos)
from scipy.sparse import coo_matrix,diags
e=np.concatenate([T0[:,[0,1]],T0[:,[1,2]],T0[:,[2,0]]]);A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(G0),)*2).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for i in range(6):G0=G0+.5*(A@G0-G0);G0=G0-.53*(A@G0-G0)
N0=nor(G0,T0)
T1=red(G0,N0,T0,36000);T2=red(G0,N0,T1,6500);us=np.unique(np.r_[T1.ravel(),T2.ravel()]);re_=np.full(len(G0),-1);re_[us]=np.arange(len(us));P,N,eq=G0[us],N0[us],eq0[us];T1,T2=re_[T1],re_[T2]
# pesos: los del cuerpo que tiene debajo; lo duro va pegado a un solo hueso
Wg=junta(B['W'],B['nom']);dd,j=cKDTree(B['P']).query(P,k=8);w=1/(dd+.004);w/=w.sum(1,keepdims=True);W=(Wg[j]*w[...,None]).sum(1);g=lambda n:GR.index(n)
brazo=W[:,[i for i,n in enumerate(GR) if n[:-2] in('brazo','ante','mano')]].sum(1);Y=P[:,1]
def fija(m,**k):W[m]=0;[W.__setitem__((m,g(a.replace('_','.'))),v) for a,v in k.items()]
fija(eq&(Y>ypx(333))&(np.abs(P[:,0])<.235)&(brazo<.8),pecho=1)
fija(eq&(P[:,0]<-.215)&(Y<ypx(405))&(Y>ypx(530)),muslo_R=1)
kn=eq&(Y<ypx(545))&(Y>ypx(610));fija(kn&(P[:,0]>0),muslo_L=.5,pierna_L=.5);fija(kn&(P[:,0]<0),muslo_R=.5,pierna_R=.5)
# pintura: cada punto toma la vista que lo mira de frente (o de espalda) y se mezcla con la de lado
nx,nz=N[:,0],N[:,2];hx=np.hypot(nx,nz)+1e-6
ms=((son(.60,.86,np.abs(nx)/hx))*(np.abs(N[:,1])<.9)*(nx*P[:,0]>0)*(brazo<.35)*~(eq&(P[:,0]<0)&(Y<ypx(400))))
J=B['d']['h'];pt=lambda n:np.array(J[n])
def al_eje(P,ps):
    d=np.full(len(P),9.)
    for a,b in zip(ps[:-1],ps[1:]):u=b-a;t=np.clip(((P-a)@u)/(u@u),0,1);d=np.minimum(d,np.linalg.norm(P-a-t[:,None]*u,axis=1))
    return d
rb=np.minimum(*[al_eje(P,[pt('upperarm01.'+s),pt('lowerarm01.'+s),pt('wrist.'+s)]) for s in 'LR']);rl=np.minimum(*[al_eje(P,[pt('upperleg01.'+s),pt('lowerleg01.'+s),pt('foot.'+s)]) for s in 'LR'])
cb=son(.15,.55,brazo);cl=son(0,.5,-nx*np.sign(P[:,0]))*(~eq)*(Y<ypx(430))*(1-cb);rad=np.where(cb>0,rb,rl)*K;abre=np.maximum(cb,cl)
def baja(q):y=q[:,1];q=q.copy();q[:,1]=np.where(y>655,655+(y-655)*(693-655)/(724-655),y);return q
def uv_de(V,k):   # k: 0 frente, 1 espalda; hacia la orilla se corre un poco adentro para no coger el filo oscuro
    f=(fr,es)[k];q=f(P[V]);sg=1 if k==0 else -1;n2=np.stack([N[V,0]*sg,-N[V,1]],1);a=1-np.abs(N[V,2]);sf=np.linalg.norm(n2,axis=1);fi=np.arcsin(np.clip(sf,0,1))/(np.pi/2);c=abre[V];m=(1-c)*a**2*5.5+c*rad[V]*(sf-.93*fi)/np.maximum(sf,1e-6);return baja(q-n2*m[:,None])
def reparte(T,mapa,L):
    k=(N[T][:,:,2].sum(1)<0).astype(int);O=np.zeros_like(T)
    for c in range(3):
        for i,(v,q) in enumerate(zip(T[:,c],k)):
            key=(int(v),int(q))
            if key not in mapa:mapa[key]=len(L);L.append(key)
            O[i,c]=mapa[key]
    return O
mapa,L={},[];H1=reparte(T1,mapa,L);H2=reparte(T2,mapa,L);L=np.array(L);v,k=L.T;uv=np.where((k==0)[:,None],uv_de(v,0),uv_de(v,1));u2=la(P[v]);u2=baja(u2-np.stack([-N[v,2],-N[v,1]],1)*((1-np.abs(N[v,0]))**2*4)[:,None])
TA=np.array([1248,832.]);partes=[dict(n='traje',P=P[v],N=N[v],U=uv/TA,V=u2/TA,M=ms[v],W=W[v],T1=H1,T2=H2)]
# manos y cuello: la piel de verdad que asoma
BP,BN,BT=B['P'],B['N'],B['T'];a0,a1=B['q']['cuerpo'];cu=[m for m in B['d']['sal'] if m['n']=='cuerpo'][0];U=g_(cu['U'],'f4').reshape(-1,2);r=cu['rep'];U=U*[r[0],r[1]]+[r[2],r[3]];U[:,1]=1-U[:,1] if r[4] else U[:,1];UU=np.zeros((len(BP),2));UU[a0:a1]=U
J=B['d']['h'];di=np.full(len(BP),-9.)
for s,x in(('L',1),('R',-1)):
    c,m=np.array(J['lowerarm01.'+s]),np.array(J['wrist.'+s]);u=(m-c)/np.linalg.norm(m-c);k_=BP[:,0]*x>.3;di[k_]=((BP[k_]-m)@u)
sel=(di>-.035)|((BP[:,1]>.655)&(np.abs(BP[:,0])<.085));t=BT[(BT>=a0).all(1)&sel[BT].all(1)];us=np.unique(t);re_=np.full(len(BP),-1);re_[us]=np.arange(len(us));t=re_[t].astype('i4');tl=red(BP[us],BN[us],t,700)
partes.append(dict(n='manos',P=BP[us],N=BN[us],U=UU[us],V=UU[us],M=np.zeros(len(us)),W=Wg[us],T1=t,T2=tl))
b=np.load('bota.npz');bt=b['T'].astype('i4');bh=red(b['P'],b['N'],bt,11000);bl=red(b['P'],b['N'],bh,1600);us=np.unique(np.r_[bh.ravel(),bl.ravel()]);re_=np.full(len(b['P']),-1);re_[us]=np.arange(len(us))
partes.append(dict(n='botas',P=b['P'][us],N=b['N'][us],U=b['U'][us],V=b['U'][us],M=np.zeros(len(us)),W=junta(b['W'],B['nom'])[us],T1=re_[bh],T2=re_[bl]))
guarda_malla(OUT+'h_comando.js','h_comando',partes,dict(suelo=round(float(b['P'][:,1].min()),4)))
# la lámina: el color se extiende fuera de la silueta y se agranda como en el dominó
import sys;sys.path.insert(0,'dom');from bajos import agranda
im=np.array(Image.open('traje.jpg').convert('RGB'));hay=cv2.imread('hay.png',0)>0;hay=cv2.erode(hay.astype('u1'),np.ones((5,5),'u1'))>0
x=agranda(im,hay);x=cv2.resize(x.astype('f4'),(2048,1365),interpolation=cv2.INTER_AREA).clip(0,255).astype('u1');Image.fromarray(x).save(OUT+'h_comando.webp',quality=82,method=5);Image.open('bota.png').resize((1024,587),3).save(OUT+'h_comando_botas.webp',quality=80,method=5)
print([(f,os.path.getsize(OUT+f)//1024) for f in('h_comando.js','h_comando.webp','h_comando_botas.webp')])
