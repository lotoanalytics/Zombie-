"""Traje militar completo: tela + equipo con volumen, a partir de la lámina de tres vistas."""
from base import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,distance_transform_edt as edt,gaussian_filter1d
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
from skimage.measure import marching_cubes
import ctypes,sys
def son(a,b,x):k=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return k*k*(3-2*k)
B=cuerpo();P,N,T,W=B['P'],B['N'],B['T'],B['W'];nom=B['nom'];gr=lambda *a:W[:,[i for i,n in enumerate(nom) if n.startswith(a)]].sum(1)
bra=gr('upperarm','lowerarm','wrist','finger');mano=gr('wrist','finger');pie=gr('foot')
im=np.array(Image.open('traje.jpg').convert('RGB')).astype('f4');r,gg,b=im[...,0],im[...,1],im[...,2]
verde=(gg-np.maximum(r,b)>28);fuc=(np.minimum(r,b)-gg>40);hay=~verde&~fuc
hay=cv2.morphologyEx(hay.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'))>0
n_,l_,st,_=cv2.connectedComponentsWithStats(hay.astype('u1'));hay=np.isin(l_,[i for i in range(1,n_) if st[i,4]>400])
tela=hay.copy()
# el equipo que cuelga no cuenta para la medida de la tela
tela[405:520,135:167]=0;tela[405:520,869:905]=0;tela[330:455,160:186]&=False;tela[330:455,848:872]&=False
# 1. cuánto se separa la tela: se camina desde la orilla del cuerpo hasta la orilla de la prenda
off=np.full(len(P),np.nan)
def camina(m,xy,n2):
    d=np.arange(0,42,.25);q=xy[None]+n2[None]*d[:,None];x=np.round(q).astype(int);ok=m[np.clip(x[:,1],0,831),np.clip(x[:,0],0,1247)];
    if not ok[:8].any():return np.nan
    k=np.where(ok)[0];j=np.where(~ok[k[0]:])[0];return d[k[0]+j[0]]/K if len(j) else np.nan
S=4
for f,eje,sg,sel in((fr,0,1,np.ones(len(P),bool)),(es,0,-1,np.ones(len(P),bool)),(la,2,-1,bra<.5)):
    xy=f(P);sil=silueta(xy,T[sel[T].all(1)],S);dn=cv2.distanceTransform(sil,cv2.DIST_L2,5)/S
    n2=np.stack([N[:,eje]*sg,-N[:,1]],1);pro=np.linalg.norm(n2,axis=1);xi=np.clip(np.round(xy*S).astype(int),0,[1248*S-1,832*S-1]);cand=np.where(sel&(pro>.9)&(dn[xi[:,1],xi[:,0]]<1.6))[0]
    for i in cand:
        y=xy[i,1];x=xy[i,0]
        if f is not la and bra[i]<.5 and 250<y<332:continue      # ahí manda el equipo
        if f is la and (y<332 or 395<y<470 and False):continue
        if y>697:continue
        v=camina(tela,xy[i],n2[i]/pro[i])
        if not np.isnan(v) and v<.095:off[i]=v if np.isnan(off[i]) else (off[i]+v)/2
tor=(bra<.5)&(P[:,1]>ypx(332))
off[tor&np.isnan(off)&(np.arange(len(P))%5==0)]=.010
print('medidos',int((~np.isnan(off)).sum()),'media',np.nanmean(off).round(4))
_,rep=np.unique(np.round(P*1e4).astype(int),axis=0,return_inverse=True);rep=rep.reshape(-1);nr=rep.max()+1
e=np.unique(np.sort(np.concatenate([rep[T[:,[0,1]]],rep[T[:,[1,2]]],rep[T[:,[2,0]]]]),1),axis=0);A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(nr,nr)).tocsr();Lp=diags(np.asarray(A.sum(1)).ravel()+1e-6)-A
o=np.zeros(nr);c=np.zeros(nr);k=~np.isnan(off);np.add.at(o,rep[k],off[k]);np.add.at(c,rep[k],1);w=c*.5
off=np.maximum(spsolve((Lp+diags(w)).tocsc(),w*(o/np.maximum(c,1)))[rep],.006)
# 2. el espacio en cuadritos de 4.5 mm
H=.0045;gx,gy,gz=np.arange(-.60,.6001,H),np.arange(ypx(727),.80,H),np.arange(-.215,.30,H);X,Y,Z=np.meshgrid(gx,gy,gz,indexing='ij');sh=X.shape;Q=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1);print('cuadros',sh)
# cuerpo más denso para que la distancia salga fina
mi=(P[T].mean(1));Pd=np.concatenate([P,mi]);nm=N[T].mean(1);Nd=np.concatenate([N,nm/np.linalg.norm(nm,axis=1,keepdims=True)]);od=np.concatenate([off,off[T].mean(1)]);bd=np.concatenate([bra,bra[T].mean(1)]);md=np.concatenate([mano,mano[T].mean(1)])
tr=cKDTree(Pd);d,j=tr.query(Q,k=4,workers=-1,distance_upper_bound=.14);far=~np.isfinite(d[:,0]);j[~np.isfinite(d)]=0;w=np.where(np.isfinite(d),1/(d+.002)**2,0);w/=w.sum(1,keepdims=True)+1e-12
cb=(Pd[j]*w[...,None]).sum(1);cn=(Nd[j]*w[...,None]).sum(1);cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-9;s=((Q-cb)*cn).sum(1);sd=np.sign(s)*np.maximum(np.abs(s),d[:,0]*.97);sd[far]=.14
oq=(od[j]*w).sum(1);bq=(bd[j]*w).sum(1)
db=gaussian_filter(sd.reshape(sh),1.4);oq=gaussian_filter(oq.reshape(sh),1.5);bq=bq.reshape(sh);dT=np.minimum(db,gaussian_filter(db,4)+.003)-oq
smin=lambda a,b_,k=.006:(lambda h:b_*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b_-a)/k,0,1))
smax=lambda a,b_,k=.004:-smin(-a,-b_,k)
# puño, cuello y ruedo: planos de corte
cuello=lambda:Y-(ypx(150)+(ypx(133)-ypx(150))*np.clip((zl(1122)-Z)/(zl(1122)-zl(1165)),-.3,1.3))
dT=smax(dT,cuello(),.002)
J_=B['d']['h']
for sg,L_ in((1,'L'),(-1,'R')):
    co,mu=np.array(J_['lowerarm01.'+L_]),np.array(J_['wrist.'+L_]);u=(mu-co)/np.linalg.norm(mu-co);c_=mu-u*.004;dT=np.where((X*sg>.25)&(Y>ypx(400)),smax(dT,(X-c_[0])*u[0]+(Y-c_[1])*u[1]+(Z-c_[2])*u[2],.002),dT)
# el ruedo baja hasta tapar la boca de la bota, y ahí la tela le da la vuelta por fuera
bt=np.load('bota.npz')['P'];bt=bt[(bt[:,1]>ypx(745))];q_=cKDTree(bt);cerca=(Y<ypx(680));pp=np.stack([X[cerca],np.clip(Y[cerca],None,bt[:,1].max()-.004),Z[cerca]],1);d_,_=q_.query(pp,workers=-1,distance_upper_bound=.05);r_=np.full(sh,.05);r_[cerca]=np.minimum(d_,.05);dT=np.where(cerca,smin(dT,r_-.013,.012),dT)
dT=smax(dT,ypx(722)-Y,.003)
to=(np.abs(X)<.235)&(bq<.5)
dtor=np.where(to,dT,.2)
def sd2(pol,vista,red=0):
    """distancia con signo (m) a un dibujo hecho sobre la lámina"""
    m=np.zeros((832*3,1248*3),'u1')
    for q in pol:cv2.fillPoly(m,[np.round(np.array(q,float)*3).astype(np.int32)],1)
    if red:e_=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(red*3)+1,)*2);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,e_)
    D=(edt(m==0)-edt(m>0))/3/K;q=(X,Y,Z);u=260+X*K if vista=='f' else 955*F-X*K if vista=='e' else 1415*F-(Z-.02)*K;v=416-(Y-YC)*K
    from scipy.ndimage import map_coordinates
    return map_coordinates(D.astype('f4'),[np.clip(v*3,0,2495).astype('f4'),np.clip(u*3,0,3743).astype('f4')],order=1)
esp=lambda q,c=520:[(c-x,y) for x,y in q]
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
EQ=[];
def pon(d,k=.005):EQ.append((d,k))
def lamina(pol,v,h,z,red=2,base=None):pon(smax(smax((db if base is None else base)-h,sd2(pol,v,red),.007),z,.006))
fz,bz=-Z-.0,Z-.0
hueco=gaussian_filter(db,5)      # el chaleco no se mete en cada músculo
hueco=np.minimum(db,hueco+.004)
PL=[[(224,187),(294,187),(306,200),(316,222),(317,262),(315,331),(205,331),(203,262),(204,222),(214,202)]]
lamina(PL,'f',.030,.03-Z,3,hueco)
PB=[[(730,196),(822,196),(832,222),(832,326),(721,326),(720,222)]];lamina(PB,'e',.028,Z-.0,3,hueco)
ti=[(203,158),(222,152),(234,188),(228,202),(211,202)];lamina([ti,esp(ti)],'f',.023,.03-Z,1)
te=[(716,160),(738,151),(754,186),(748,202),(728,202)];lamina([te,esp(te,2*955*F)],'e',.023,Z-.045,1)
# faja de la cintura
faja=smax(np.abs(Y-ypx(292))-(ypx(261)-ypx(323))/2,np.where(np.abs(X)<.215,hueco-.024,.2),.006);faja=np.where(bq<.5,faja,.2);pon(faja)
def caja(x0,x1,y0,y1,z0,z1,rd=.008):
    c=lambda v,a,b_:np.abs(v-(a+b_)/2)-abs(b_-a)/2+rd;q=[c(X,x0,x1),c(Y,y0,y1),c(Z,z0,z1)];return np.sqrt(sum(np.maximum(v,0)**2 for v in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-rd
# cargadores del frente (con sus cargadores asomados), y el bolsillo de arriba
for x0,x1 in((210,241),(245,276),(279,310)):pon(caja(xf(x0),xf(x1),ypx(326),ypx(271),.12,zl(1054),.010),.003);pon(caja(xf(x0+2),xf(x1-3),ypx(280),ypx(252.5),.12,zl(1058),.006),.002)
zi=np.interp(Y,[ypx(243),ypx(201)],[zl(1065),zl(1077)]);pon(smax(caja(xf(270.5),xf(289.5),ypx(243.5),ypx(201),.1,.3,.006),Z-zi,.006),.003)
for g_ in(1,-1):
    pon(caja(g_*xf(316),g_*xf(345.5),ypx(328),ypx(265),zl(1108),zl(1077),.010),.003);pon(caja(g_*.13,g_*xf(337),ypx(320),ypx(269),zl(1135),zl(1110),.007),.003)
# mochila: cuerpo y dos bolsillos
def saco(x0,x1,y0,y1,z0,z1,rx,rz):
    m=[[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]];return smax(sd2(m,'e',rx),smax(z1-Z,Z-z0,.004),rz)
pon(saco(736,817,181,329,-.02,zl(1222),17,.016),.004);pon(saco(737,816,183,241.5,-.06,zl(1231.5),15,.018),.003);pon(saco(734,819,243,328.5,-.06,zl(1237),11,.020),.003)
asa=[[(756,183),(758,175),(766,171),(786,171),(794,175),(796,183)]];pon(smax(sd2(asa,'e',0),np.abs(Z-zl(1205))-.010,.004),.003)
# cinturón
cint=np.where((np.abs(X)<.24)&(bq<.5),smax(np.abs(Y-ypx(356))-(ypx(346)-ypx(367))/2,dT-.006,.004),.2);pon(cint,.003)
# rodilleras
rd=[(178,552),(201,552),(211,574),(209,598),(197,604),(181,604),(169,598),(170,574)];lamina([rd,esp(rd)],'f',.012,.0-Z,3,dT)
# pistolera, su placa y las dos correas (pierna derecha)
pon(smax(sd2([[(144,421),(160,421),(164,432),(164,512),(145,512),(142,432)]],'f',2),np.abs(Z+.002)-.026,.010),.004)
pon(caja(xf(160),xf(176),ypx(502),ypx(464),-.02,.016,.005),.004)
der=np.where(X<0,dT,.2);pon(smax(der-.012,sd2([[(163,450),(185,452),(185,512),(164,514)]],'f',1),.004),.003)
for a,b_ in(((163,456),(256,485)),((163,497),(246,518))):
    v=np.where(X<0,np.abs((Y-(ypx(a[1])+(X-xf(a[0]))*(ypx(b_[1]-4)-ypx(a[1]))/(xf(b_[0])-xf(a[0]))*np.where(Z>.02,1,.6)))-(-.0))-.0165,.2);pon(smax(der-.007,v,.003),.003)
# 3. todo junto
V=dT.copy();eq=np.full(sh,.2)
for d_,k_ in EQ:V=smin(V,d_,k_);eq=np.minimum(eq,d_)
V=gaussian_filter(V,.55)
G,TT,_,_=marching_cubes(V,0,spacing=(H,H,H),allow_degenerate=False);G=G+[gx[0],gy[0],gz[0]];TT=TT[:,::-1].astype('i4')
fn=np.cross(G[TT[:,1]]-G[TT[:,0]],G[TT[:,2]]-G[TT[:,0]])
if (fn*(G[TT].mean(1)-[0,.1,.02])).sum()<0:TT=TT[:,::-1].copy()
from scipy.sparse.csgraph import connected_components
_,cc=connected_components(coo_matrix((np.ones(len(TT)*2),(np.r_[TT[:,0],TT[:,1]],np.r_[TT[:,1],TT[:,2]])),shape=(len(G),)*2),False);q=np.bincount(cc[TT[:,0]]);TT=TT[q[cc[TT[:,0]]]>400]
print('malla',len(G),len(TT))
ix=np.stack([(G[:,0]-gx[0])/H,(G[:,1]-gy[0])/H,(G[:,2]-gz[0])/H]);from scipy.ndimage import map_coordinates as mc
esq=mc(eq,ix,order=1)<.004
np.savez('traje_malla.npz',G=G,T=TT,eq=esq);cv2.imwrite('hay.png',(hay*255).astype('u1'))
