"""La pistola del dueño: forma y pintura salen de su diseño (disenos/pistola.jpg).  python3 pistola.py
Deja publico/p/pistola.js y .webp (la que se ve de cerca), publico/p/w_pistola.webp (el icono) y juego/2c-pistola.js (versión liviana, para de lejos y vitrinas).
Medidas en píxeles de la lámina de 1248 x 832. Vista de lado: la punta a la izquierda. x del arma: ancho, medido en las vistas de frente y de atrás."""
import os,sys,json,base64,ctypes,numpy as np,cv2
from scipy import ndimage as nd
from skimage.measure import marching_cubes
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ+'/../vehiculos');from comun import nitida
PUB=AQ+'/../../publico/p/';J=json.load(open(AQ+'/plantillas.json'))['pistola'];PU=J['px_por_unidad']*.8125;CZ,CY=[v*.8125 for v in J['vistas']['izquierda']];CE=J['centro']
ZA,YF,XF,XB,YA=-112.,409.,823.5,936.5,626.   # corrimiento de la vista de arriba, y de las de frente y atrás
IM=cv2.imread(AQ+'/disenos/pistola.jpg').astype(np.float32);B_,G_,R_=IM[...,0],IM[...,1],IM[...,2];verde=G_-np.maximum(R_,B_)
verde=cv2.GaussianBlur(verde,(0,0),.7)
Z0,Y0,X0=390.,38.,-34.;NZ,NY,NX=468,364,69;zz=Z0+np.arange(NZ);yy=Y0+np.arange(NY);xx=X0+np.arange(NX)
Y,Z=np.meshgrid(yy,zz,indexing='ij')   # [y,z]
K=4
def dist(m):return (nd.distance_transform_edt(m==0)-nd.distance_transform_edt(m>0))/K
big=cv2.resize(verde[int(Y0):int(Y0)+NY,int(Z0):int(Z0)+NZ],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)<48
n_,l_,st,_=cv2.connectedComponentsWithStats(big.astype('u1'));big=l_==1+st[1:,4].argmax()+0
# la base del cargador puede venir separada por una rayita
for i in range(1,n_):
    if st[i,4]>800:big|=l_==i
muestra=lambda D:nd.map_coordinates(D,[(Y-Y0+.5)*K-.5,(Z-Z0+.5)*K-.5],order=1,mode='nearest')
SIL=muestra(dist(big))
def pol(P):
    m=np.zeros(big.shape,'u1');cv2.fillPoly(m,[np.round((np.array(P,float)-[Z0,Y0]+.5)*K).astype(np.int32)],1);return muestra(dist(m))
def caja(a,b,c,d):return pol([(a,c),(b,c),(b,d),(a,d)])
smax=lambda a,b,k:(lambda h:b*(1-h)+a*h+k*h*(1-h))(np.clip(.5+.5*(a-b)/k,0,1)) if k else np.maximum(a,b)
AX=np.abs(xx)[:,None,None]
V=np.full((NX,NY,NZ),40.,'f4');C=V.copy()
def pon(d2,h,k=1.2,a=0.,cual=None):
    """una pieza: dibujo de lado d2, media anchura h (número o mapa) y redondeo k; a: por dentro va vacía hasta ahí"""
    q=smax(AX-h,d2[None],k).astype('f4')
    if a:q=np.maximum(q,a-AX)
    np.minimum(V if cual is None else cual,q,out=V if cual is None else cual)
I=lambda v,*p:np.interp(v,[q[0] for q in p],[q[1] for q in p])
# corredera
ab=[(444,40),(449,60),(455,67),(462,72),(470,73.6),(600,74),(606,77.4),(658,77.4),(663,74),(664.5,40)]
co=pol([(414,40)]+ab+[(840,40),(840,70),(825,109.5),(414,109.5)]);h=I(Y,(53,10.5),(55,13.5),(58,16),(63,18),(70,19.3),(78,20.6),(81,25.8),(109,26.2));h=np.minimum(h,I(Z,(414,18.6),(436,19),(446,22),(458,26.3),(814,26.3),(822,22),(830,20)))
co=np.maximum(co,np.maximum(SIL,-999))
hueco=np.maximum(caja(450,664.5,20,92)[None],AX-16.2)
q=smax(AX-h,co[None],1.6);V=np.minimum(V,np.maximum(q,-hueco).astype('f4'))
# cañón y guía del resorte
def tubo(z0,z1,cy,r,ri=0,zi=0):
    d=np.sqrt(AX**2+(Y-cy)[None]**2)-r;d=smax(d,np.maximum(z0-Z,Z-z1)[None],1.5)
    if ri:d=np.maximum(d,-np.maximum(np.sqrt(AX**2+(Y-cy)[None]**2)-ri,(Z-zi)[None]))
    np.minimum(V,d.astype('f4'),out=V)
tubo(396.3,668,76.2,15,9.6,430);tubo(411.5,420,124,7)
pon(np.maximum(caja(414,448,100,140),SIL),np.sqrt(np.maximum(14.2**2-np.maximum(Y-119,0)**2,.01)),1.5)
# armazón: cañonera, puño, cola de castor
gu=pol([(556,143),(566,143),(700,143),(690,214),(640,222),(560,205),(540,143)])
ar=np.maximum(caja(445,860,107,384),SIL);pon(np.maximum(ar,-gu),18.6,5)
pon(np.maximum(np.maximum(ar,gu-1.5),caja(540,692,136,225)),I(Y,(143,15),(156,7.8)),2.4)     # guardamonte
pon(np.maximum(np.maximum(ar,caja(676,720,136,225)),-1+0*ar),I(Z,(678,7.8),(694,18.6)),3)
# cachas
ca=pol([(692,133),(697,125),(722,124),(724,113),(812,113),(816,118),(819,131),(806,149),(801,163),(800,185),(806,215),(818,262),(836,326),(843,360),(841,378),(836,381.5),(766,381.5),(757,365),(738,300),(716,222),(711,205),(702,165)]);pon(ca+.8,25.4,5.5)
# botones y palancas
pon(pol([(638,118),(644,112),(718,109),(721,118),(716,121),(686,124),(684,129),(644,129)]),27.4,2);pon(pol([(692,110),(719,110),(721,117),(716,121),(694,120)]),30,2)
pon(np.minimum(pol([(579,113),(585,110),(604,110),(604,125),(598,131),(589,134),(581,131)]),caja(600,624,111,118)),22.5,2)
bo=np.sqrt((Z-703)**2+(Y-192)**2);pon(np.minimum(bo-10,np.sqrt((Z-697)**2+(Y-193)**2)-11.5),23.5,2);pon(bo-7,25.5,1.5)
pon(np.minimum(np.sqrt((Z-800)**2+(Y-72)**2)-13.5,pol([(769,76),(776,72),(800,72),(806,82),(798,88),(774,86)])),25.4,2);pon(pol([(769,77),(776,73),(795,73),(806,76),(800,87),(774,85)]),29.5,2.5)
pon(np.sqrt((Z-742.5)**2+(Y-143)**2)-9.8,25.9,1);pon(np.sqrt((Z-797.5)**2+(Y-345)**2)-9.2,25.9,1);pon(np.sqrt((Z-642.5)**2+(Y-136)**2)-4.5,19.6,1)
# martillo, miras, gatillo
pon(np.maximum(pol([(812,58),(846,55),(846,80),(828,98),(812,98)]),SIL),8.4,1.6);pon(np.maximum(caja(412,446,40,58),SIL),3.6,1)
mi=np.maximum(caja(780,806,38,60),SIL);q=np.maximum(smax(AX-17,mi[None],1.2),-np.maximum(AX-6,(Y-51)[None]));V=np.minimum(V,q.astype('f4'))
pon(np.maximum(pol([(600,134),(662,134),(662,160),(630,202),(600,202)]),SIL),5.6,2.2)
# el cargador: la base que se ve y el cuerpo que va escondido
pon(np.maximum(caja(738,842,382.6,400),SIL-.2),22,2.5,cual=C)
ca2=pol([(712,150),(790,150),(832,386),(764,386)]);pon(ca2,14,2,cual=C)
V=nd.gaussian_filter(V,.45);C=nd.gaussian_filter(C,.45)
L_=ctypes.CDLL('/home/claude/traer/qem.so')
def reduce(P,N,T,meta,lo=None):
    t=np.ascontiguousarray(T,'i4').copy();p=lambda a,q:a.ctypes.data_as(ctypes.POINTER(q));P=np.ascontiguousarray(P,'f4')/100;N=np.ascontiguousarray(N,'f4');lo=np.zeros(len(P),'u1') if lo is None else lo;n=L_.reduce(p(P,ctypes.c_float),p(N,ctypes.c_float),len(P),p(t,ctypes.c_int),len(t),int(meta),p(lo,ctypes.c_ubyte));return t[:n]
def malla(F,cerca,lejos):
    P,T,_,_=marching_cubes(F,0,allow_degenerate=False);g=nd.gaussian_filter(F,.6);gr=np.stack([nd.map_coordinates(a,P.T,order=1) for a in np.gradient(g)],1);N=gr/(np.linalg.norm(gr,axis=1,keepdims=True)+1e-9)
    T=T.astype('i4');f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    if (f*N[T].mean(1)).sum()<0:T=T[:,::-1].copy()
    P=P+[X0,Y0,Z0];return P,N,T
def parejo(T,o,P,veces=10):
    """quita los picos de la frontera entre vistas: cada triángulo toma lo que dice la mayoría de sus vecinos"""
    K_=sorted(set(o));W=np.stack([(o==k) for k in K_],1).astype('f4')
    from scipy.sparse import coo_matrix,diags
    M=coo_matrix((np.ones(T.size),(T.reshape(-1),np.repeat(np.arange(len(T)),3))),shape=(len(P),len(T))).tocsr();D=diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))
    for _ in range(veces):W=(M.T@(D@(M@W)))/3
    return np.array(K_)[W.argmax(1)]
def aligera(P,N,T,o,meta):
    """aligera cada vista por su lado sin mover la orilla entre una y otra"""
    v=[set() for _ in range(0)];cu=np.zeros(len(P),int)
    for k in set(o):u=np.unique(T[o==k]);cu[u]+=1
    lo=(cu>1).astype('u1');R=[];O=[]
    for k in sorted(set(o)):
        t=T[o==k];m=int(lo[t].any(1).sum()*1.0+meta*len(t)/len(T));r=reduce(P,N,t,m,lo);R.append(r);O+= [k]*len(r)
    return np.concatenate(R),np.array(O)
# pintura: las cuatro vistas, sin verde, agrandadas al triple
S=3
def vista(x0,y0,x1,y1,er=1.6):
    a=IM[y0:y1,x0:x1].copy();m=(verde[y0:y1,x0:x1]<30);n_,l_,st,_=cv2.connectedComponentsWithStats(m.astype('u1'));m=np.isin(l_,[i for i in range(1,n_) if st[i,4]>150]);d=nd.distance_transform_edt(m);ok=d>er;i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);a=a[i[0],i[1]]
    # quita el reflejo verde que dejó el fondo
    ex=np.maximum(a[...,1]-np.maximum(a[...,0],a[...,2]),0);a[...,1]-=ex;return nitida(a,S),ok
VI={'l':(390,36,860,402),'a':(278,588,748,672),'f':(792,444,858,812),'b':(900,444,974,812)};TA={k:vista(*v)[0] for k,v in VI.items()}
LA,LH=1664,366*S+84*S+12;T=np.zeros((LH,LA,3),'f4');PO={'l':(0,0),'a':(0,366*S+8),'f':(470*S+8,0),'b':(470*S+8,368*S-0)}
LA=470*S+8+74*S;LA=max(LA,470*S+16+66*S+74*S);LH=366*S+8+84*S;T=np.zeros((LH+44,LA+4,3),'f4');PO={'l':(0,0),'a':(0,366*S+8),'f':(470*S+8,0),'b':(470*S+12+66*S,0)}
for k,(x,y) in PO.items():h_,w_=TA[k].shape[:2];T[y:y+h_,x:x+w_]=TA[k]
NEG=(470*S*.5/1,366*S+8+84*S+22);T[int(NEG[1])-20:int(NEG[1])+20]=(16,15,15)
def uv(k,P):
    """P: puntos (x,y,z) en píxeles"""
    x,y,z=P[...,0],P[...,1],P[...,2];u,v={'l':(z,y),'a':(z+ZA,YA+x),'f':(XF+x,y+YF),'b':(XB-x,y+YF)}[k];a,b,c,d=VI[k];u=np.clip(u+.5-a,1,c-a-1)*S+PO[k][0];v=np.clip(v+.5-b,1,d-b-1)*S+PO[k][1];return np.stack([u/T.shape[1],v/T.shape[0]],-1)
def primero(F,eje,rev):
    m=F<0;m=np.flip(m,eje) if rev else m;i=m.argmax(eje).astype(float);i[~m.any(eje)]=1e6;n=F.shape[eje];return n-1-i if rev else i
U_=np.minimum(V,C);ARR,FRE,ATR=primero(U_,1,0),primero(U_,2,0),primero(U_,2,1)
def pinta(P,N,T):
    """a cada triángulo, la vista que mejor lo mira"""
    c=P[T].mean(1);q=P[T];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;ix=np.round(c-[X0,Y0,Z0]).astype(int);ix=np.clip(ix,0,[NX-1,NY-1,NZ-1]);x,y,z=ix.T;o=np.array(['l']*len(T));ax=np.abs(n[:,0])
    va=np.abs(ARR[x,z]-y)<4;vf=np.abs(FRE[x,y]-z)<5;vb=np.abs(ATR[x,y]-z)<5
    o[(-n[:,1]>.80)&va]='a';o[(-n[:,1]>.45)&va&(c[:,2]>452)&(c[:,2]<664)&(c[:,1]<78)&(np.abs(c[:,0])<15.5)]='a'
    o[(-n[:,2]>.72)&vf]='f';o[(n[:,2]>.72)&vb&(c[:,1]>56)]='b'
    # dentro del cañón y del hueco de la corredera: oscuro
    r=np.hypot(c[:,0],c[:,1]-76.2);o[(r<10.2)&(c[:,2]<440)&(c[:,2]>397.5)]='n'
    den=(c[:,2]>453)&(c[:,2]<662)&(np.abs(c[:,0])<17)&(c[:,1]>80)&(c[:,1]<96);o[den]='n';return o
def esquinas(P,N,T,o):
    """puntos sin repetir con su pintura. Lo que mira hacia abajo o queda de canto toma el color de un poco más adentro"""
    q=P[T].copy();nn=N[T];U=np.zeros(q.shape[:2]+(2,))
    for k in 'lafb':
        m=o==k
        if not m.any():continue
        p=q[m].copy()
        if k=='l':
            a=1-np.abs(nn[m][...,0]);p[...,1]-=nn[m][...,1]*a*a*3.8;p[...,2]-=nn[m][...,2]*a*a*3.8
        else:
            w=1-np.abs(nn[m][...,{'a':1,'f':2,'b':2}[k]]);p[...,0]-=nn[m][...,0]*w*2
        U[m]=uv(k,p)
    U[o=='n']=(NEG[0]/globals()['T'].shape[1],NEG[1]/globals()['T'].shape[0]);return U
def arma_(P):   # a las medidas del arma en el juego, por cien
    return np.stack([P[...,0]+CE[0]*PU,(CY-P[...,1])+CE[1]*PU,(CZ-P[...,2])+CE[2]*PU],-1)/100
def empaca(P,N,T,o):
    U=esquinas(P,N,T,o);A=arma_(P)[T];M=N[T]*[1,-1,-1];n=T.size;b=np.zeros(n,dtype=[('p','<i2',3),('k','u1'),('o','u1'),('n','i1',3),('_','u1'),('u','<u2',2)]);b['p']=np.round(A.reshape(-1,3)*8000);b['n']=np.round(M.reshape(-1,3)*127);b['u']=np.round(U.reshape(-1,2)*65535);b['o']=255
    # al voltear dos ejes el triángulo queda al derecho
    r,i=np.unique(b.view('V16'),return_inverse=True);return dict(nv=len(r),n=n,v=base64.b64encode(r.tobytes()).decode(),i=base64.b64encode(i.reshape(-1).astype('<u2').tobytes()).decode())
def liviana(P,N,T):
    """puntos con el color de la foto"""
    o=pinta(P,N,T);U=esquinas(P,N,T,o);tx=globals()['T'];t=cv2.GaussianBlur(tx,(0,0),5);c=t[np.clip((U[...,1]*tx.shape[0]).astype(int),0,tx.shape[0]-1),np.clip((U[...,0]*tx.shape[1]).astype(int),0,tx.shape[1]-1)][...,::-1].mean(1);A=arma_(P)*100/PU
    us=np.unique(T);re=np.zeros(len(P),int);re[us]=np.arange(len(us));v=np.round(A[us]*60000).astype('<i2');return dict(v=base64.b64encode(v.tobytes()).decode(),m=base64.b64encode(np.round(N[us]*[127,-127,-127]).astype('i1').tobytes()).decode(),i=base64.b64encode(re[T].astype('<u2').tobytes()).decode(),c=base64.b64encode(c.clip(0,255).astype('u1').tobytes()).decode()),len(us),len(T)
if __name__=='__main__':
    R={}
    for k,F,ce,le in(('s',V,8500,1100),('c',C,500,110)):
        P,N,t=malla(F,0,0);t0=t;t=reduce(P,N,t,90000) if k=='s' else reduce(P,N,t,9000);o=parejo(t,pinta(P,N,t),P);T1,O1=aligera(P,N,t,o,ce);T2=reduce(P,N,reduce(P,N,t0,20000),le);R[k]=(P,N,T1,O1,T2);print(k,len(t),len(T1),len(T2),{q:int((O1==q).sum()) for q in set(O1)})
    s,c=R['s'],R['c'];out={k:empaca(*R[k][:4]) for k in 'sc'};out.update({'esc':round(8000*PU/100,2)});print({k:(out[k]['nv'],out[k]['n']//3) for k in 'sc'},'esc',out['esc'])
    open(PUB+'pistola.js','w').write('(window.VEHI=window.VEHI||{}).pistola='+json.dumps(out,separators=(',',':'))+';')
    lu=T.max(-1);sa=T.max(-1)-T.min(-1);me=nd.gaussian_filter(((lu>95)&(sa<40)).astype('f4'),2);AL=255*(1-.10*me);cv2.imwrite(PUB+'pistola.webp',np.dstack([T.clip(0,255),AL]).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,94])
    a={};[a.__setitem__(k,liviana(q[0],q[1],q[4])) for k,q in(('s',s),('c',c))];print('liviana',[v[1:] for v in a.values()]);open(AQ+'/../juego/2c-pistola.js','w').write('/* la pistola del dueño, versión liviana. La escribe fuente/armas/pistola.py */\nconst PISTOLA='+json.dumps({k:v[0] for k,v in a.items()},separators=(',',':'))+';\n')
    x0,y0,x1,y1=390,38,860,402;im=nitida(IM[y0:y1,x0:x1],2);m=cv2.resize(np.clip((48-verde[y0:y1,x0:x1])/30,0,1),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).clip(0,1);ex=np.maximum(im[...,1]-np.maximum(im[...,0],im[...,2]),0);im[...,1]-=ex;im=cv2.resize(np.dstack([im.clip(0,255),m*255]),(470,364),interpolation=cv2.INTER_AREA);cv2.imwrite(PUB+'w_pistola.webp',im.astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,92])
    print({f:os.path.getsize(PUB+f)//1024 for f in('pistola.js','pistola.webp','w_pistola.webp')},T.shape)
