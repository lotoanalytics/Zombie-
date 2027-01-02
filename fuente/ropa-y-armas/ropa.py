"""Ropa civil completa desde una lámina de tres vistas (con zapatos incluidos).
uso: python3 ropa.py <ficha.json> <carpeta p del juego>
La ficha dice la lámina, el cuerpo (h o m) y lo que cuelga: bolsos, sogas, pañuelos. Lo demás sale solo de la silueta."""
import json,sys,os
from base import *
from traje_comun import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,distance_transform_edt as edt,map_coordinates
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ+'/dom');from bajos import agranda
FI=json.load(open(sys.argv[1]));OUT=sys.argv[2]+'/';NO=FI['nombre'];VER=os.environ.get('VER')
im=cv2.imread(AQ+'/laminas/'+FI['lamina'])[:,:,::-1];im=cv2.resize(im,(1248,832),interpolation=cv2.INTER_AREA) if im.shape[1]!=1248 else im
f_=im.astype('f4');r,gg,b=f_[...,0],f_[...,1],f_[...,2];verde=gg-np.maximum(r,b)>26;fuc=np.minimum(r,b)-gg>38
hay=cv2.morphologyEx((~verde&~fuc).astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'));n_,l_,st,_=cv2.connectedComponentsWithStats(hay);hay=np.isin(l_,[i for i in range(1,n_) if st[i,4]>300]);fuc=cv2.morphologyEx(fuc.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'))>0
B=cuerpo(FI['cuerpo']);P0,N0_,T,W=B['P'],B['N'],B['T'],B['W'];nom=B['nom'];gr=lambda *a:W[:,[i for i,n in enumerate(nom) if n.startswith(a)]].sum(1);bra=gr('upperarm','lowerarm','wrist','finger');J=B['d']['h'];pt=lambda n:np.array(J[n])
# 1. los brazos de la lámina vienen un poco girados: se busca cuánto
def gira(P,w,t,N=None):
    Q=P.copy();M=None if N is None else N.copy()
    for s,x in(('L',1),('R',-1)):
        c=pt('upperarm01.'+s);a=-t*x;R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);k=(P[:,0]*x>0)&(w>0);Q[k]=P[k]*(1-w[k,None])+((P[k]-c)@R.T+c)*w[k,None]
        if N is not None:M[k]=N[k]*(1-w[k,None])+(N[k]@R.T)*w[k,None]
    return Q if N is None else (Q,M/np.linalg.norm(M,axis=1,keepdims=True))
def falla(t):
    s=silueta(fr(gira(P0,bra,t)),T,1)>0;z=np.zeros_like(s);z[190:360,60:155]=1;z[190:360,365:460]=1;f=(hay|fuc);return (s&~f&z).sum()*3+(f&~s&z).sum()*(1.)
ts=np.radians(np.arange(-4,12.1,.5));te=ts[np.argmin([falla(t) for t in ts])];print('brazos girados',round(np.degrees(te),1));P,N=gira(P0,bra,te,N0_)
jo={n:gira(pt(n)[None],np.array([1.]),te)[0] for n in J if n.startswith(('lowerarm','wrist'))}
# 2. cuánto se separa la tela del cuerpo
tela=hay.copy()
for v,x0,y0,x1,y1 in FI.get('tapa',[]):tela[y0:y1,x0:x1]=0
off=np.full(len(P),np.nan);S=4;sue=FI.get('zapato',727);tob=FI.get('tobillo',sue);cab=FI.get('cabeza',0)  # cabeza: 1 si la lámina trae pañuelo, máscara o vendas en la cabeza
def camina(m,xy,n2,mx=52):
    d=np.arange(0,mx,.25);q=xy[None]+n2[None]*d[:,None];x=np.round(q).astype(int);ok=m[np.clip(x[:,1],0,831),np.clip(x[:,0],0,1247)]
    if not ok[:10].any():return np.nan
    k=np.where(ok)[0];j=np.where(~ok[k[0]:])[0];return d[k[0]+j[0]]/K if len(j) else np.nan
for f,eje,sg,sel in((fr,0,1,np.ones(len(P),bool)),(es,0,-1,np.ones(len(P),bool)),(la,2,-1,bra<.5)):
    xy=f(P);sil=silueta(xy,T[sel[T].all(1)],S);dn=cv2.distanceTransform(sil,cv2.DIST_L2,5)/S;n2=np.stack([N[:,eje]*sg,-N[:,1]],1);pro=np.linalg.norm(n2,axis=1);xi=np.clip(np.round(xy*S).astype(int),0,[1248*S-1,832*S-1])
    for i in np.where(sel&(pro>.9)&(dn[xi[:,1],xi[:,0]]<1.6))[0]:
        x,y=xy[i]
        if y>sue-2 or f is la and (165 if cab else 0)<=y<250 or not cab and y<120 or any(a<=x<=c and b_<=y<=d for _,a,b_,c,d in FI.get('tapa',[])):continue
        v=camina(tela,xy[i],n2[i]/pro[i])
        if not np.isnan(v) and v<(.075 if y<165 else .12):off[i]=v if np.isnan(off[i]) else (off[i]+v)/2
print('medidos',int((~np.isnan(off)).sum()),'media',np.nanmean(off).round(4))
_,rep=np.unique(np.round(P0*1e4).astype(int),axis=0,return_inverse=True);rep=rep.reshape(-1);nr=rep.max()+1;e=np.unique(np.sort(np.concatenate([rep[T[:,[0,1]]],rep[T[:,[1,2]]],rep[T[:,[2,0]]]]),1),axis=0);A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(nr,nr)).tocsr();Lp=diags(np.asarray(A.sum(1)).ravel()+1e-6)-A
o=np.zeros(nr);c=np.zeros(nr);k=~np.isnan(off);np.add.at(o,rep[k],off[k]);np.add.at(c,rep[k],1);w=c*.5;off=np.clip(spsolve((Lp+diags(w)).tocsc(),w*(o/np.maximum(c,1)))[rep],.006,.10)
if cab:off=np.maximum(off,.015*(P[:,1]>ypx(112))+.009*(P[:,1]>ypx(165)))  # en la cabeza la tela va despegada para que la piel no asome
# 3. el espacio en cuadritos
H=FI.get('fino',.0045);y0,y1=ypx(800),ypx(36 if cab else 118);gx,gy,gz=np.arange(-.62,.6201,H),np.arange(y0,y1,H),np.arange(-.23,.32,H);gx,gy,gz=(q.astype('f4') for q in(gx,gy,gz));X,Y,Z=np.meshgrid(gx,gy,gz,indexing='ij');sh=X.shape
mi=P[T].mean(1);Pd=np.concatenate([P,mi]);nm=N[T].mean(1);Nd=np.concatenate([N,nm/np.linalg.norm(nm,axis=1,keepdims=True)]);od=np.concatenate([off,off[T].mean(1)]);bd=np.concatenate([bra,bra[T].mean(1)])
kd=cKDTree(Pd);sd=np.empty(sh,'f4');oq=np.empty(sh,'f4');bq=np.empty(sh,'f4')
for i0 in range(0,sh[0],24):  # por tajadas, para no llenar la memoria
    Q=np.stack([c_[i0:i0+24].ravel() for c_ in(X,Y,Z)],1);d,j=kd.query(Q,k=4,workers=-1,distance_upper_bound=.15);ok_=np.isfinite(d);far=~ok_[:,0];j[~ok_]=0;w=np.where(ok_,1/(np.minimum(d,9)+.002)**2,0);w/=w.sum(1,keepdims=True)+1e-12;cb=(Pd[j]*w[...,None]).sum(1);cn=(Nd[j]*w[...,None]).sum(1);cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-9;s=((Q-cb)*cn).sum(1);q=np.sign(s)*np.maximum(np.abs(s),np.minimum(d[:,0],9)*.97);q[far]=.15
    p3=(-1,)+sh[1:];sd[i0:i0+24]=q.reshape(p3);oq[i0:i0+24]=(od[j]*w).sum(1).reshape(p3);bq[i0:i0+24]=(bd[j]*w).sum(1).reshape(p3)
del Q,d,j,w,cb,cn,s,q
db=gaussian_filter(sd,1.2);oq=gaussian_filter(oq,1.8);dT=np.minimum(db,gaussian_filter(db,4)+.003)-oq;del sd,oq
smin=lambda a,b_,k=.006:(lambda h:b_*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b_-a)/k,0,1));smax=lambda a,b_,k=.004:-smin(-a,-b_,k)
def mapa(m,vista):
    D=(edt(m==0)-edt(m>0))/K;u=260+X*K if vista=='f' else 955*F-X*K if vista=='e' else 1415*F-(Z-.02)*K;v=416-(Y-YC)*K;return map_coordinates(D.astype('f4'),[np.clip(v,0,831).astype('f4'),np.clip(u,0,1247).astype('f4')],order=1).astype('f4')
def pol(q,vista):m=np.zeros((832,1248),'u1');cv2.fillPoly(m,[np.round(np.array(q)).astype(np.int32)],1);return mapa(cv2.GaussianBlur(m*255,(0,0),1.5)>127,vista)
# escote: lo fucsia de frente y de espalda no lleva tela. Mangas: se cortan donde la lámina enseña el brazo
cu=np.zeros((832,1248),'u1');cu[30:260,200:320]=fuc[30:260,200:320];cu[30:260,716:836]=fuc[30:260,716:836];cu=cv2.dilate(cu,np.ones((3,3),'u1'))
dT=np.where(np.abs(X)<.20,np.where(Z>.035,smax(dT,-mapa(cu,'f'),.003),smax(dT,-mapa(cu,'e'),.003)),dT)
cs=np.zeros_like(cu);cs[:165,1060:1215]=fuc[:165,1060:1215] if cab else 1;cs[hay]=0
if cab:  # por encima de la venda no va nada
    fil=np.arange(832)[:,None];pr=np.where(hay.any(0),hay.argmax(0),0);cols=np.arange(1060,1215);t_=np.full(1248,0);ok_=[c for c in cols if hay[:165,c].any()][8:-8];t_[1060:1215]=np.interp(cols,ok_,[pr[c] for c in ok_]);cs[(fil<t_[None])&(np.arange(1248)[None]>=1060)&(np.arange(1248)[None]<1215)]=1
dT=np.where(np.abs(X)<.16,smax(dT,-mapa(cs,'l'),.003),dT)
corte={}
for s_,x in(('L',1),('R',-1)):
    a,m=jo['lowerarm01.'+s_],jo['wrist.'+s_];u=(m-a)/np.linalg.norm(m-a);L_=np.linalg.norm(m-a);t=np.arange(-.12,L_+.02,.002);q=fr(a+u*t[:,None]);z=hay[np.clip(q[:,1].round().astype(int),0,831),np.clip(q[:,0].round().astype(int),0,1247)];k=np.where(z)[0];fin=t[k[-1]] if len(k) else -.12;corte[s_]=(a,u,fin);print('manga',s_,round(fin,3),'de',round(L_,3))
    dT=np.where((X*x>.22)&(Y>ypx(400)),smax(dT,(X-a[0])*u[0]+(Y-a[1])*u[1]+(Z-a[2])*u[2]-fin,.003),dT)
# lo de abajo: el ruedo se corta y los zapatos se hacen aparte, con horma (zapato.py)
pant=smax(dT,ypx(FI.get('corte',sue+2))-Y,.003);V=pant
# casco o cabeza tapada entera: sale de cruzar las tres siluetas, para que el filo del casco quede marcado
yc=FI.get('casco')
if yc:
    zc=np.zeros((832,1248),'u1');zc[:yc+10]=hay[:yc+10];q1=zc.copy();q1[:,340:]=0;q1[:,:190]=0;q2=zc.copy();q2[:,:700]=0;q2[:,860:]=0;q3=zc.copy();q3[:,:1060]=0
    for m_ in(q1,q2,q3):  # tapa agujeritos
        m_[:]=cv2.morphologyEx(m_,cv2.MORPH_CLOSE,np.ones((9,9),'u1'))
    hc=smax(smax(mapa(q1,'f'),mapa(q2,'e'),.004),mapa(q3,'l'),.016);hc=smax(hc,gaussian_filter(db,1.5)-FI.get('casco_g',.050),.012);V=np.where(Y>ypx(yc-2),hc,smin(V,np.where(Y>ypx(yc+8),hc,.2),.004))
def ovalo(filas,n=2.2):
    """cuerpo de secciones ovaladas: por cada fila de la lámina, orillas del frente (x0,x1) y del lado (adelante, atrás)"""
    q=np.array(filas,float);yp_=416-(Y-YC)*K;i=lambda c:np.interp(yp_,q[:,0],q[:,c]).astype('f4');x0,x1=(i(1)-260)/K,(i(2)-260)/K;zf,zb=.02+(1415*F-i(3))/K,.02+(1415*F-i(4))/K
    a,cx,c_,cz=(x1-x0)/2,(x1+x0)/2,(zf-zb)/2,(zf+zb)/2;l=(np.abs((X-cx)/a)**n+np.abs((Z-cz)/c_)**n)**(1/n);r_=np.hypot(X-cx,Z-cz);return ((l-1)*np.where(l>1e-3,r_/np.maximum(l,1e-3),np.minimum(a,c_))).astype('f4')
eq=np.full(sh,.2,'f4')
if FI.get('capucha'):  # capucha: óvalos sacados fila por fila de las tres siluetas, y el hueco de los ojos donde la lámina es fucsia
    fin=FI['capucha'];fl=[]
    for y in range(20,fin+1):
        a=np.where(hay[y,190:340]|fuc[y,190:340])[0];l=np.where(hay[y,1060:1215]|fuc[y,1060:1215])[0]
        if len(a)>3 and len(l)>3:fl.append([y,a[0]+190,a[-1]+191,l[0]+1060,l[-1]+1061])
    fl=np.array(fl,float);ya_=fl[0,0]
    hd_=smax(ovalo(fl,FI.get('capucha_n',2.15)),np.maximum(Y-ypx(ya_),ypx(fin)-Y),.006)
    hd_=smin(hd_,np.where(Y>ypx(fin),db-.009,.2),.006);V=np.where(Y>ypx(FI.get('capucha_sola',132)),hd_,smin(V,np.where(Y>ypx(fin+6),hd_,.2),.005))
if FI.get('ojos'):
    x0,y0_,x1,y1_=FI['ojos'];oj=np.zeros((832,1248),'u1');oj[y0_:y1_,x0:x1]=fuc[y0_:y1_,x0:x1];oj=cv2.morphologyEx(oj,cv2.MORPH_CLOSE,np.ones((5,5),'u1'));hoyo=smax(mapa(oj,'f')-.001,.05-Z,.002);V=smax(V,-smax(hoyo,-(db+.014),.003),.002)
def pega(q,k=.004):
    global V,eq;q=np.asarray(q,'f4');V=smin(V,q,k);eq=np.minimum(eq,q)
def caja(c,h,g_,rd):
    x_,z_=X-c[0],Z-c[2];a,b_=np.cos(g_),np.sin(g_);q=[np.abs(x_*a-z_*b_)-h[0]+rd,np.abs(Y-c[1])-h[1]+rd,np.abs(x_*b_+z_*a)-h[2]+rd];return np.sqrt(sum(np.maximum(v,0)**2 for v in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-rd
hu=np.minimum(dT,gaussian_filter(dT,3)+.003)
if FI.get('piernas'):  # cada pierna en óvalos sacados fila por fila: así el bombacho, la espinillera y las correas quedan con el ancho de la lámina
    f0_,f1_=FI['piernas']
    for g_s in(1,-1):
        fl=[]
        for y in range(f0_,f1_+1):
            a=np.where(hay[y,130:260] if g_s<0 else hay[y,260:390])[0]+(130 if g_s<0 else 260);l=np.where(hay[y,1060:1215])[0]+1060;fl.append([y,a[0],a[-1]+1,l[0],l[-1]+1])
        fl=np.array(fl,float);h_=ovalo(fl,2.25);h_=np.where(X*g_s>-.03,h_,.2);pi_=smax(h_,np.maximum(Y-ypx(f0_-22),ypx(f1_)-Y),.008);V=smin(V,pi_,.004);hu=np.minimum(hu,np.where((Y<ypx(f0_-10))&(Y>ypx(f1_)),h_,.2))
def lame(a,u,af,q):  # lámina curva de la hombrera, en el eje del brazo: t a lo largo, o hacia afuera, z de frente a espalda
    px,py,pz=X-a[0],Y-a[1],Z-a[2]-q.get('zc',0);t=px*u[0]+py*u[1]+pz*u[2];o_=px*af[0]+py*af[1];k=np.clip((t-q['t'][0])/(q['t'][1]-q['t'][0]),0,1);oo=q['o'][0]+(q['o'][1]-q['o'][0])*k;oi=q['i'][0]+(q['i'][1]-q['i'][0])*k
    c=oo-oi;zh=q['z'][0]+(q['z'][1]-q['z'][0])*k;do=np.maximum(o_-oi,0);l=((do/c)**2.3+(np.abs(pz)/zh)**2.3)**(1/2.3);r_=np.hypot(do,pz);d_=(l-1)*np.where(l>1e-3,r_/np.maximum(l,1e-3),c);tm=(q['t'][0]+q['t'][1])/2
    sg_=q.get('sesgo',0)*np.clip(o_,-.01,.07);return smax(smax(d_,oi-o_,.003),np.maximum(q['t'][0]-sg_-t,t-q['t'][1]+(sg_ if q.get('tira') else 0)),.003)
for q in FI.get('cosas',[]):
    t=q['tipo']
    if t=='lames':
        for s_,x in(('L',1),('R',-1)):
            a=pt('upperarm01.'+s_);e_=jo['lowerarm01.'+s_];u=(e_-a)/np.linalg.norm(e_-a);af=np.array([x*abs(u[1]),abs(u[0]),0.])
            for w_ in q['l']:pega(np.where(X*x>.12,lame(a,u,af,w_),.2),.0012)
    if t=='caja':pega(caja(q['c'],q['h'],np.radians(q.get('giro',0)),q.get('rd',.012)))
    if t=='soga':  # rollo ovalado
        c=q['c'];a,b_=np.cos(np.radians(q['giro'])),np.sin(np.radians(q['giro']));x_,z_=X-c[0],Z-c[2];u=x_*a-z_*b_;n=x_*b_+z_*a;l=np.hypot(u/q['rx'],(Y-c[1])/q['ry']);pega(np.hypot((l-1)*min(q['rx'],q['ry']),n)-q['g'],.003)
    if t=='cuelga':  # placas de la cadera: cada lámina curva, su alto y su ancho salen de la vista de lado, y cuánto se abre sale del frente
        for g_s in(1,-1):
            for y0_,y1_,l0,l1,xa,xb_ in q['laminas']:
                zc_,zh=(zl(l0)+zl(l1))/2,(zl(l0)-zl(l1))/2;yy_=(416-(Y-YC)*K-y0_)/(y1_-y0_);xo=xa+(xb_-xa)*yy_-q['curva']*((Z-zc_)/zh)**2;pega(smax(smax(np.abs(X*g_s-xo+q['g']/2)-q['g']/2,np.abs(Z-zc_)-zh,.004),np.abs(yy_-.5)*(y1_-y0_)/K-(y1_-y0_)/2/K,.004),.0015)
    if t=='falda':  # falda de la túnica: hueca, para que las piernas salgan de adentro
        h_=ovalo(q['filas'],q.get('n',2.4));bo=smax(h_,pol(q['frente'],'f'),.003);ba_=smax(h_,pol(q['espalda'],'e'),.003);m_=np.where(Z>.03,bo,ba_);m_=smax(m_,-(h_+q['g']),.003);V=smin(V,m_,.003)
    if t=='anillo':  # correa o faja que le da la vuelta a la pieza
        pega(smax(hu-q['g'],np.abs(Y-ypx((q['y0']+q['y1'])/2))-(q['y1']-q['y0'])/2/K,.003)+(0 if q.get('brazos') else .3*(bq>.5)),.002)
    if t=='placa':  # pieza dura que abraza (hombrera): mismo contorno por delante y por detrás
        pega(smax(hu-q['g'],pol(q['p'],q.get('vista','f')),.006),.003)
    if t=='pega':  # tela o correa pegada encima: contorno dibujado en la lámina
        v=q['vista'];lado={'f':.01-Z,'e':Z-.0}[v];pega(smax(smax(hu-q['g'],pol(q['p'],v),.004),lado,.004),.002)
if 'corte' in FI:V=smax(V,ypx(FI['corte'])-Y,.003)
V=gaussian_filter(V,.5);G,TT,_,_=marching_cubes(V,0,spacing=(H,)*3,allow_degenerate=False);G=G+[gx[0],gy[0],gz[0]];TT=TT.astype('i4');fn=np.cross(G[TT[:,1]]-G[TT[:,0]],G[TT[:,2]]-G[TT[:,0]])
if (fn*(G[TT].mean(1)-[0,.1,.02])).sum()<0:TT=TT[:,::-1].copy()
_,cc=connected_components(coo_matrix((np.ones(len(TT)*2),(np.r_[TT[:,0],TT[:,1]],np.r_[TT[:,1],TT[:,2]])),shape=(len(G),)*2),False);q=np.bincount(cc[TT[:,0]]);TT=TT[q[cc[TT[:,0]]]>500]
eqv=map_coordinates(eq,[(G[:,0]-gx[0])/H,(G[:,1]-gy[0])/H,(G[:,2]-gz[0])/H],order=1)<.004
def nor(P,T):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);A=np.zeros_like(P);[np.add.at(A,T[:,e],f) for e in range(3)];return A/(np.linalg.norm(A,axis=1,keepdims=True)+1e-12)
e=np.concatenate([TT[:,[0,1]],TT[:,[1,2]],TT[:,[2,0]]]);A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(G),)*2).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for i in range(6):G=G+.5*(A@G-G);G=G-.53*(A@G-G)
NN=nor(G,TT);T1=red(G,NN,TT,FI.get('cerca',16000));T2=red(G,NN,T1,FI.get('lejos',4200));us=np.unique(np.r_[T1.ravel(),T2.ravel()]);re_=np.full(len(G),-1);re_[us]=np.arange(len(us));P1,N1,eqv=G[us],NN[us],eqv[us];T1,T2=re_[T1],re_[T2];usG=us
HO=FI.get('hombro_lado')
def eje_br(q,s_,x):a,e_=(pt('upperarm01.'+s_),jo['lowerarm01.'+s_]) if q['eje']=='brazo' else (jo['lowerarm01.'+s_],jo['wrist.'+s_]);u=(e_-a)/np.linalg.norm(e_-a);return a,u,np.array([x*abs(u[1]),abs(u[0]),0.])
FILO=[]  # donde termina una pieza pintada la malla se corta derechito: si no, el cambio cae a mitad de los triángulos y la orilla sale comida
for q in HO or[]:
    if q['eje']!='brazo' or not q.get('abre'):continue
    for s_,x in(('L',1),('R',-1)):
        a,u,af=eje_br(q,s_,x);tc_=q['t'][-1];FILO.append((a,u,tc_,x));nv=[]
        def parte(T,mem):
            global P1,N1,eqv
            d=(P1-a)@u-tc_;ok=(P1[:,0]*x>.14)&(np.linalg.norm(P1-a-np.outer((P1-a)@u,u),axis=1)<.16);d=np.where(np.abs(d)<1.2e-3,0,d);P1[(d==0)&ok]-=np.outer(((P1-a)@u-tc_)[(d==0)&ok],u);R=[];sale=[]
            def med(i,j):
                global P1,N1,eqv
                k_=(min(i,j),max(i,j))
                if k_ not in mem:
                    f=d[i]/(d[i]-d[j]);n_=N1[i]*(1-f)+N1[j]*f;mem[k_]=len(P1);P1=np.vstack([P1,P1[i]*(1-f)+P1[j]*f]);N1=np.vstack([N1,n_/np.linalg.norm(n_)]);eqv=np.append(eqv,eqv[i]|eqv[j])
                return mem[k_]
            cr=ok[T].all(1)&(d[T].min(1)<0)&(d[T].max(1)>0)
            for t in T[cr]:
                e=d[t]
                if (e==0).any():
                    k=int(np.where(e==0)[0][0]);a0,b0,c0=t[k],t[(k+1)%3],t[(k+2)%3];m=med(b0,c0);R+=[[a0,b0,m],[a0,m,c0]]
                else:
                    k=int(np.where(np.sign(e)==-np.sign(e.sum()-0*e) )[0][0]) if False else int([i for i in range(3) if np.sign(e[i])!=np.sign(e[(i+1)%3]) and np.sign(e[i])!=np.sign(e[(i+2)%3])][0])
                    a0,b0,c0=t[k],t[(k+1)%3],t[(k+2)%3];m1,m2=med(a0,b0),med(c0,a0);R+=[[a0,m1,m2],[m1,b0,c0],[m1,c0,m2]]
            return np.vstack([T[~cr],np.array(R,T.dtype).reshape(-1,3)])
        mem={};T1=parte(T1,mem);T2=parte(T2,mem)
def arriba_filo(Q):  # 1 = del lado de la pieza
    o=np.zeros(len(Q),int)
    for a,u,tc_,x in FILO:
        t=(Q-a)@u;o|=((Q[:,0]*x>.14)&(t<tc_)&(t>tc_-.12)).astype(int)
    return o
# los zapatos
import zapato
ZA=[zapato.hace(hay,FI,s_) for s_ in 'LR'];zi0=len(P1);ZP={k:np.concatenate([q[k] for q in ZA]) for k in('lado','frente','atras','m')}
for q in ZA:
    b_=len(P1);P1=np.concatenate([P1,q['P']]);N1=np.concatenate([N1,q['N']]);T1=np.concatenate([T1,q['T1']+b_]);T2=np.concatenate([T2,q['T2']+b_]);eqv=np.concatenate([eqv,np.zeros(len(q['P']),bool)])
esz=np.arange(len(P1))>=zi0
pkk=np.zeros(len(P1),bool);pkk[zi0:]=np.concatenate([q['par']['ok'] if q['par'] else np.zeros(len(q['P']),bool) for q in ZA]);PX=[FI.get('parche',[[228,640],[744,640]]),60,100]  # parches de la punta: dónde van en la lámina (entre las piernas), ancho y alto
# 4. huesos
Wg=junta(W,nom);dd,j=cKDTree(P).query(P1,k=8);w=1/(dd+.004);w/=w.sum(1,keepdims=True);W1=(Wg[j]*w[...,None]).sum(1);brz=W1[:,[i for i,n in enumerate(GR) if n[:-2] in('brazo','ante','mano')]].sum(1)
za=P1[:,1]<ypx(sue+6);zw=P1[:,1]<ypx(tob+6)
for s_,x in(('L',1),('R',-1)):
    k=zw&(P1[:,0]*x>0);kk=son(ypx(tob+30),ypx(tob+2),P1[k,1])*.6;W1[k]=0;W1[k,GR.index('pie.'+s_)]=1-kk;W1[k,GR.index('pierna.'+s_)]=kk
for q in FI.get('cosas',[]):
    if 'hueso' in q:
        c=np.array(q.get('c',[0,0,0]));k=eqv&(np.linalg.norm(P1-c,axis=1)<q.get('radio',.12));W1[k]=0
        for n,v in q['hueso'].items():W1[k,GR.index(n)]=v
for q in FI.get('cosas',[]):
    if q['tipo']=='cuelga':
        y0_,y1_=q['laminas'][0][0],q['laminas'][-1][1]
        for s_,x in(('L',1),('R',-1)):
            k=eqv&(P1[:,0]*x>.12)&(P1[:,1]<ypx(y0_-2))&(P1[:,1]>ypx(y1_+3))&(brz<.5);W1[k]=0;W1[k,GR.index('muslo.'+s_)]=q.get('muslo',.55);W1[k,GR.index('root')]=1-q.get('muslo',.55)
if FI.get('capucha'):k=P1[:,1]>ypx(138);W1[k]=0;W1[k,GR.index('cabeza')]=1;k=(P1[:,1]>ypx(154))&(P1[:,1]<=ypx(138))&(P1[:,2]>zl(1122));W1[k]=0;W1[k,GR.index('cabeza')]=1
for (a,u,tc_,x),s_ in zip(FILO,'LR'):  # la hombrera es dura: va con el brazo entero y no se dobla con el codo
    t=(P1-a)@u;k=(P1[:,0]*x>.14)&(t<tc_+.05)&(brz>.3);f=1-son(tc_-.01,tc_+.05,t[k]);i,j=GR.index('brazo.'+s_),GR.index('ante.'+s_);m=W1[k,j]*f;W1[k,i]+=m;W1[k,j]-=m
# 5. pintura
nx,nz=N1[:,0],N1[:,2];hx=np.hypot(nx,nz)+1e-6;der=P1[:,0]<0;ms=son(.60,.86,np.abs(nx)/hx)*(np.abs(N1[:,1])<.9)*((nx*P1[:,0]>0)|za)*(brz<.35)
LI=FI.get('limpia_lado');LY=(345,sue+10);DX,DY=-628,55  # la vista de lado solo enseña el izquierdo: el derecho usa una copia limpia, sin lo que cuelga ni los parches
if LI:yp=416-(P1[:,1]-YC)*K;ms*=np.where(der,son(LY[0]-14,LY[0]-4,-yp+0)*0+np.where((yp>LY[0])&(yp<LY[1]),son(LY[0],LY[0]+10,yp)*son(-LY[1],-LY[1]+10,-yp),son(-LY[0],-LY[0]+10,-yp)*(yp<LY[0])+son(LY[1],LY[1]+8,yp)*(yp>LY[1])),1)
ejes=lambda ps:np.minimum.reduce([(lambda u,a:np.linalg.norm(P1-a-np.clip(((P1-a)@u)/(u@u),0,1)[:,None]*u,axis=1))(b_-a,a) for a,b_ in zip(ps[:-1],ps[1:])])
rb=np.minimum(*[ejes([pt('upperarm01.'+s_),jo['lowerarm01.'+s_],jo['wrist.'+s_]]) for s_ in 'LR']);rl=np.minimum(*[ejes([pt('upperleg01.'+s_),pt('lowerleg01.'+s_),pt('foot.'+s_)]) for s_ in 'LR'])
cb=son(.15,.55,brz);cl=son(0,.5,-nx*np.sign(P1[:,0]))*(~eqv)*(P1[:,1]<ypx(455))*(1-cb)*(~za);rad=np.where(cb>0,rb,rl)*K;abre=np.maximum(cb,cl)*(1-(eqv&(P1[:,1]>ypx(262))) if FI.get('hombro_lado') else 1)
def uv_de(V,k):
    q=(fr,es)[k](P1[V]);sg=1 if k==0 else -1;n2=np.stack([N1[V,0]*sg,-N1[V,1]],1);a=1-np.abs(N1[V,2]);sf=np.linalg.norm(n2,axis=1);fi=np.arcsin(np.clip(sf,0,1))/(np.pi/2);c=abre[V];m=(1-c)*a**2*5.5+c*rad[V]*(sf-.93*fi)/np.maximum(sf,1e-6);return q-n2*m[:,None]
def reparte(T,mp,L):
    k=np.where(esz[T[:,0]],N1[T][:,:,2].mean(1)<-.30,N1[T][:,:,2].sum(1)<0).astype(int);k[pkk[T].all(1)&(k==0)]=2;k=k+10*arriba_filo(P1[T].mean(1));O=np.zeros_like(T)
    for c in range(3):
        for i,(v,q) in enumerate(zip(T[:,c],k)):
            key=(int(v),int(q))
            if key not in mp:mp[key]=len(L);L.append(key)
            O[i,c]=mp[key]
    return O
mp,L={},[];H1=reparte(T1,mp,L);H2=reparte(T2,mp,L);L=np.array(L);v,k=L.T;rg=k//10;k=k%10;uv=np.where((k==0)[:,None],uv_de(v,0),uv_de(v,1));u2=la(P1[v]);u2=u2-np.stack([-N1[v,2],-N1[v,1]],1)*((1-np.abs(N1[v,0]))**2*4)[:,None]
if LI:cp=der[v]&(yp[v]>LY[0])&(yp[v]<LY[1]);u2[cp]+=[DX,DY]
MV_=ms[v].copy();zz=esz[v];iz=v[zz]-zi0;uv[zz]=np.where((k[zz]==0)[:,None],ZP['frente'][iz],ZP['atras'][iz]);u2[zz]=ZP['lado'][iz];
if pkk.any():
    PS=np.concatenate([q['par']['s'] for q in ZA]);PB=np.concatenate([q['par']['b'] for q in ZA]);lad=np.concatenate([np.full(len(q['P']),i) for i,q in enumerate(ZA)]);kp=np.where(zz&(k==2))[0];ip=v[kp]-zi0;PO_=np.array(PX[0],float)[lad[ip]];uv[kp]=PO_+np.stack([np.clip(PB[ip]*.5+.5,.01,.99)*PX[1],np.clip(PS[ip],.005,.995)*PX[2]],1)
MV_[zz]=ZP['m'][iz]
for q in HO or[]:  # el lado de afuera del brazo no sale en ninguna vista: se pinta con una pieza igual que sí sale de lado (láminas de la cadera, pantalón, espinillera), contada a lo largo del brazo
    for s_,x in(('L',1),('R',-1)):
        a,e_=(pt('upperarm01.'+s_),jo['lowerarm01.'+s_]) if q['eje']=='brazo' else (jo['lowerarm01.'+s_],jo['wrist.'+s_]);u=(e_-a)/np.linalg.norm(e_-a);af=np.array([x*abs(u[1]),abs(u[0]),0.]);p_=P1[v]-a;t=p_@u;t=np.where((np.abs(t-q['t'][-1])<2e-3)&bool(q.get('abre')),q['t'][-1]-np.where(rg>0,1e-5,-1e-5),t);t=np.where((np.abs(t-q['t'][0])<2e-3)&(not q.get('abre')),q['t'][0]-np.where(rg>0,1e-5,-1e-5),t);p_=p_-t[:,None]*u;z_=p_[:,2]-q.get('zc',0);o_=p_@af
        m_=son(q['m'][0],q['m'][1],o_/np.hypot(o_,z_))*(P1[v][:,0]*x>.12)*(brz[v]>.2)*son(q['o'],q['o']+.015,o_)*(t>=q['t'][0]-.02 if q.get('abre') else t>=q['t'][0])*(t<q['t'][-1]);k=m_>0;u2[k]=np.stack([q['cx']-np.clip(z_/q['z'],-1.05,1.05)*q['ancho'],np.interp(t,q['t'],q['y'])],1)[k];MV_[k]=m_[k]
# los brazos vuelven a la postura del cuerpo
Pf,Nf=gira(P1,brz,-te,N1);TA=np.array([1248,832.]);partes=[dict(n='traje',P=Pf[v],N=Nf[v],U=uv/TA,V=u2/TA,M=MV_,W=W1[v],T1=H1,T2=H2)]
# 6. la piel que asoma: donde la lámina es fucsia, con un poco de margen por debajo de la tela
BT=T;a0,_=B['q']['cuerpo'];cu_=[m for m in B['d']['sal'] if m['n']=='cuerpo'][0];U=g_(cu_['U'],'f4').reshape(-1,2);r_=cu_['rep'];U=U*[r_[0],r_[1]]+[r_[2],r_[3]];U[:,1]=1-U[:,1] if r_[4] else U[:,1];UU=np.zeros((len(P),2));UU[a0:]=U
at=lambda m,q:m[np.clip(q[:,1].round().astype(int),0,831),np.clip(q[:,0].round().astype(int),0,1247)];ke=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15));fd=cv2.dilate(fuc.astype('u1'),ke)>0;sel=np.where(N[:,2]>=0,at(fd,fr(P)),at(fd,es(P)))|((P[:,1]>ypx(172))&(np.abs(P[:,0])<.10)&(not FI.get('capucha')))
if FI.get('capucha'):sel[bra<.3]=0
for s_,x in(('L',1),('R',-1)):a,u,fin=corte[s_];k=(P[:,0]*x>.2)&(bra>.5);sel[k]=((P[k]-a)@u)>fin-.03
sel[P[:,1]<ypx(500)]=0;t=BT[(BT>=a0).all(1)&sel[BT].all(1)];us=np.unique(t);re_=np.full(len(P),-1);re_[us]=np.arange(len(us));t=re_[t].astype('i4');tl=red(P0[us],N0_[us],t,900);partes.append(dict(n='manos',P=P0[us],N=N0_[us],U=UU[us],V=UU[us],M=np.zeros(len(us)),W=Wg[us],T1=t,T2=tl))
# de la cara solo va lo que se ve por el hueco de los ojos
def uvc(C):
    m=[q for q in C['d']['sal'] if q['n']=='head'][0];h0,h1=C['q']['head'];U=g_(m['U'],'f4').reshape(-1,2);r_=m['rep'];U=U*[r_[0],r_[1]]+[r_[2],r_[3]];U[:,1]=1-U[:,1] if r_[4] else U[:,1];o=np.zeros((len(C['P']),2));o[h0:h1]=U;return o
if FI.get('ojos'):
    h0,h1=B['q']['head'];x0,y0_,x1,y1_=FI['ojos'];qf=fr(P);se=(qf[:,0]>x0-5)&(qf[:,0]<x1+5)&(qf[:,1]>y0_-7)&(qf[:,1]<y1_+7)&(P[:,2]>.045);tc=T[((T>=h0)&(T<h1)).all(1)&se[T].all(1)];uc=np.unique(tc);re_=np.full(len(P),-1);re_[uc]=np.arange(len(uc));tc=re_[tc].astype('i4');Uh=uvc(B);partes.append(dict(n='cara',P=P0[uc],N=N0_[uc],U=Uh[uc],V=Uh[uc],M=np.zeros(len(uc)),W=Wg[uc],T1=tc,T2=tc))
guarda_malla(OUT+NO+'.js',NO,partes,dict(suelo=round(float(Pf[:,1].min()),4)))
# la misma ropa para el otro cuerpo: los dos tienen los mismos puntos, así que cada punto de la tela se muda con el pedazo de cuerpo que tapa
if FI.get('tambien'):
    n2=FI['tambien'];O=cuerpo(n2[0]);PO,NO_=O['P'],O['N'];dd,j=cKDTree(P0).query(Pf,k=24);w=1/(dd+.012)**2;w/=w.sum(1,keepdims=True);Pm=Pf+((PO[j]-P0[j])*w[...,None]).sum(1)
    ps=P1[:,1]<ypx(tob+6);Pm[ps]=Pm[ps]  # el zapato conserva su piso parejo
    f0=Pf[:,1]<ypx(tob+20);ba=(PO[:,1].min()-P0[:,1].min());Pm[f0,1]=np.where(True,Pf[f0,1]+ba,0)
    if cab:c=PO[P0[:,1]>ypx(98)].mean(0);k_=son(ypx(101),ypx(97),Pf[:,1]);dv=Pm-c;dv[:,1]=0;dv/=np.linalg.norm(dv,axis=1,keepdims=True)+1e-9;Pm=Pm+dv*(k_*FI.get('venda_pelo',.020))[:,None]  # la venda va por fuera del pelo
    for x in(1,-1):  # el zapato no se deforma: se achica entero y se pone donde queda el otro pie
        p0=P0[(P0[:,1]<ypx(740))&(P0[:,0]*x>0)];p1=PO[(P0[:,1]<ypx(740))&(P0[:,0]*x>0)];k=esz&(Pf[:,0]*x>0);e_=(p1.max(0)-p1.min(0))/(p0.max(0)-p0.min(0));e_=np.array([(e_[0]*e_[2])**.5]*3);e_[1]=1
        ty=son(ypx(758),ypx(FI.get('bota_y',sue)),Pf[k,1])[:,None]*np.array([1,0,1]);r_=(p1.max(0)+p1.min(0))/2+(Pf[k]-(p0.max(0)+p0.min(0))/2)*e_;r_[:,1]=Pf[k,1]+ba;Pm[k]=r_*(1-ty)+Pm[k]*ty
    NM=nor(Pm,np.concatenate([T1]));bad=np.linalg.norm(NM,axis=1)<.5;NM[bad]=Nf[bad]
    pa=[dict(partes[0],P=Pm[v],N=NM[v]),dict(partes[1],P=PO[us],N=NO_[us])];cuo=[m for m in O['d']['sal'] if m['n']=='cuerpo'][0];Uo=g_(cuo['U'],'f4').reshape(-1,2);r_=cuo['rep'];Uo=Uo*[r_[0],r_[1]]+[r_[2],r_[3]];Uo[:,1]=1-Uo[:,1] if r_[4] else Uo[:,1];U3=np.zeros((len(P),2));U3[a0:]=Uo;pa[1]['U']=pa[1]['V']=U3[us]
    if FI.get('ojos'):Uh=uvc(O);pa.append(dict(partes[2],P=PO[uc],N=NO_[uc],U=Uh[uc],V=Uh[uc]))
    guarda_malla(OUT+n2+'.js',n2,pa,dict(suelo=round(float(Pm[:,1].min()),4)))
hh=cv2.erode(hay.astype('u1'),np.ones((5,5),'u1'))>0
hh[FI.get('bota_y',sue):]=cv2.erode(hay.astype('u1'),np.ones((3,3),'u1'))[FI.get('bota_y',sue):]>0;im=im.copy();y0_=0 if FI.get('limpia_orilla') else FI.get('bota_y',sue);q=im[y0_:].astype('f4');q[...,1]=np.minimum(q[...,1],(q[...,0]+q[...,2])/2*1.01+1);gr_=FI.get('pie',{}).get('gris',0);y2_=FI.get('bota_y',sue)-y0_;q[y2_:]=q[y2_:]*(1-gr_)+q[y2_:].mean(2,keepdims=True)*gr_;im[y0_:]=q.clip(0,255).astype('u1')  # en el calzado se conserva hasta la orilla (ahí está la suela) y se le quita el reflejo verde

if FI.get('limpia_orilla'):  # quita el reflejo verde y fucsia que la foto deja en las orillas de la ropa
    lu=im.astype('f4').mean(2);de=cv2.distanceTransform(hh.astype('u1'),cv2.DIST_L2,5);ti_=np.array([cv2.GaussianBlur(np.where(de>6,im[...,c]/np.maximum(lu,1),0).astype('f4'),(0,0),9)/np.maximum(cv2.GaussianBlur((de>6).astype('f4'),(0,0),9),1e-3) for c in range(3)]).transpose(1,2,0);ti_=np.where(cv2.GaussianBlur((de>6).astype('f4'),(0,0),9)[...,None]>.004,ti_,1.);k=son(9,4,de)[...,None] if 0 else (1-son(4,9,de))[...,None];im=(im*(1-k)+lu[...,None]*ti_*k).clip(0,255).astype('u1')
x=agranda(im,hh)
if LI:
    _,lb=cv2.distanceTransformWithLabels(1-hh.astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(hh);tt=np.zeros((lb.max()+1,2),int);tt[lb[yy,xx]]=np.stack([yy,xx],1);q=im[tt[lb][...,0],tt[lb][...,1]][:,:,::-1].copy()  # lo verde se tapa con el color de la orilla antes de copiar tela
    for a,b_,c,d,sx,sy in LI:
        h2,w2=d-b_,c-a;src=q[sy:sy+min(h2,40 if sy>600 else h2),sx:sx+w2];src=np.concatenate([src if i%2==0 else src[::-1] for i in range(-(-h2//len(src)))])[:h2];q[:]=cv2.seamlessClone(src,q,np.full(src.shape[:2],255,'u1'),((a+c)//2,(b_+d)//2),cv2.NORMAL_CLONE)
    q=q[:,:,::-1];h3=hh.copy()
    for a,b_,c,d,_,_ in LI:h3[b_:d,a:c]|=hay[b_:d,a:c]
    y=agranda(q,h3);x=np.array(x);e3=3;x[(LY[0]+DY-6)*e3:(LY[1]+DY+6)*e3,(1050+DX)*e3:(1206+DX)*e3]=np.array(y)[(LY[0]-6)*e3:(LY[1]+6)*e3,1050*e3:1206*e3]
if pkk.any():
    x=np.array(x);e3=x.shape[1]//1248
    for q,(a,b_) in zip(ZA,PX[0]):
        assert not hay[b_-3:b_+PX[2]+3,a-3:a+PX[1]+3].any(),'el parche de la punta cae sobre la ropa';zapato.pinta_punta(x,e3,q,a,b_,PX[1],PX[2])
an=FI.get('tinta',1792);x=cv2.resize(x.astype('f4'),(an,round(an*832/1248)),interpolation=cv2.INTER_AREA);x=x+FI.get('nitidez',0)*(x-cv2.GaussianBlur(x,(0,0),1.6));x=x.clip(0,255).astype('u1');Image.fromarray(x).save(OUT+NO+'.webp',quality=FI.get('calidad',80),method=6)
print([(f,os.path.getsize(OUT+f)//1024) for f in(NO+'.js',NO+'.webp')])
if VER:
    from ve import ve
    h_,w_=x.shape[:2];sam=lambda q:x[np.clip((q[:,1]*h_).astype(int),0,h_-1),np.clip((q[:,0]*w_).astype(int),0,w_-1)][:,::-1].astype(float);c1=sam((uv/TA)[H1].mean(1));c2=sam((u2/TA)[H1].mean(1));mm=ms[v][H1].mean(1)[:,None];ve(Pf[v],H1,[0,.8,1.57,3.14,-1.57],VER,(c1*(1-mm)+c2*mm)*1.15,e=470,alto=900,inc=.05,cy=.0)
