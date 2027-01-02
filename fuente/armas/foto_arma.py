"""Lo común de las armas hechas con la foto del dueño (lámina de cinco vistas, 1248 x 832).
Se arma el volumen con piezas medidas sobre la lámina y se pinta con la foto misma: cada lado con su propia vista.
z: a lo largo, en píxeles de la vista izquierda (la punta a la izquierda). y: hacia abajo. x: ancho, positivo hacia el lado izquierdo del arma."""
import os,sys,json,base64,ctypes,subprocess,numpy as np,cv2
from scipy import ndimage as nd
from scipy.sparse import coo_matrix,diags
from skimage.measure import marching_cubes
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ+'/../vehiculos');from comun import nitida
PUB=AQ+'/../../publico/p/'
so='/tmp/qem.so'
if not os.path.exists(so):subprocess.check_call(['cc','-O2','-shared','-fPIC','-o',so,AQ+'/../traer-personajes/qem.c','-lm'])
L_=ctypes.CDLL(so)
I=lambda v,*p:np.interp(v,[q[0] for q in p],[q[1] for q in p])
def smax(a,b,k):
    if not k:return np.maximum(a,b)
    h=np.clip(.5+.5*(a-b)/k,0,1);return b*(1-h)+a*h+k*h*(1-h)
def reduce(P,N,T,meta,lo=None):
    t=np.ascontiguousarray(T,'i4').copy();p=lambda a,q:a.ctypes.data_as(ctypes.POINTER(q));P=np.ascontiguousarray(P,'f4')/100;N=np.ascontiguousarray(N,'f4');lo=np.zeros(len(P),'u1') if lo is None else lo;n=L_.reduce(p(P,ctypes.c_float),p(N,ctypes.c_float),len(P),p(t,ctypes.c_int),len(t),int(meta),p(lo,ctypes.c_ubyte));return t[:n]
class Arma:
    def __init__(s,nom,caja,ancho,K=4,borra=()):
        """caja: (z0,y0,z1,y1) de la vista izquierda con 4 píxeles de aire; ancho: (x menor, x mayor)"""
        s.nom=nom;j=json.load(open(AQ+'/plantillas-dos-lados.json'))[nom];s.PU=j['px_por_unidad']*.8125;V={k:np.array(v)*.8125 for k,v in j['vistas'].items()};s.CE=j['centro'];s.CZ,s.CY=V['izquierda'];s.V=V;dx=s.CE[0]*s.PU;s.EJ={'a':V['arriba'][1]-dx,'f':V['frente'][0]-dx,'b':V['atras'][0]+dx}   # x=0 es el centro del cañón; EJ: dónde cae en cada vista
        s.IM=cv2.imread(f'{AQ}/disenos/{nom}.jpg').astype(np.float32)
        B,G,R=s.IM[...,0],s.IM[...,1],s.IM[...,2];s.ve=cv2.GaussianBlur(G-np.maximum(R,B),(0,0),.6);s.caja=caja;s.K=K
        s.Z0,s.Y0,s.X0=float(caja[0]),float(caja[1]),float(ancho[0]);s.NZ,s.NY,s.NX=caja[2]-caja[0],caja[3]-caja[1],ancho[1]-ancho[0]+1
        s.xx=s.X0+np.arange(s.NX);s.Y,s.Z=np.meshgrid(s.Y0+np.arange(s.NY),s.Z0+np.arange(s.NZ),indexing='ij');s.X=s.xx[:,None,None]
        big=cv2.resize(s.ve[caja[1]:caja[3],caja[0]:caja[2]],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)<46;n,l,st,_=cv2.connectedComponentsWithStats(big.astype('u1'));big=np.isin(l,[i for i in range(1,n) if st[i,4]>500])
        s.SIL=s.muestra(s.dist(big));s.Vo={'s':np.full((s.NX,s.NY,s.NZ),40.,'f4'),'c':np.full((s.NX,s.NY,s.NZ),40.,'f4')}
    def dist(s,m):return (nd.distance_transform_edt(m==0)-nd.distance_transform_edt(m>0))/s.K
    def muestra(s,D):return nd.map_coordinates(D,[(s.Y-s.Y0+.5)*s.K-.5,(s.Z-s.Z0+.5)*s.K-.5],order=1,mode='nearest')
    def pol(s,P):
        m=np.zeros((s.NY*s.K,s.NZ*s.K),'u1');cv2.fillPoly(m,[np.round((np.array(P,float)-[s.Z0,s.Y0]+.5)*s.K).astype(np.int32)],1);return s.muestra(s.dist(m))
    def rec(s,a,b,c,d):return s.pol([(a,c),(b,c),(b,d),(a,d)])
    def cir(s,z,y,r):return np.hypot(s.Z-z,s.Y-y)-r
    def sil(s,d):return np.maximum(d,s.SIL)
    def suma(s,d,p='s'):np.minimum(s.Vo[p],d.astype('f4'),out=s.Vo[p])
    def resta(s,d,p='s'):np.maximum(s.Vo[p],-d.astype('f4'),out=s.Vo[p])
    def pon(s,d2,h,k=1.2,hd=None,p='s'):
        """dibujo de lado d2; llega hasta h por la izquierda y hasta hd por la derecha (si no se dice, lo mismo)"""
        hd=h if hd is None else hd;s.suma(smax(np.maximum(s.X-h,-s.X-hd),np.broadcast_to(d2[None],s.Vo['s'].shape),k),p)
    def tubo(s,z0,z1,cy,rx,ry=None,k=1.2,p='s',quita=0):
        """redondo a lo largo; cy, rx y ry pueden cambiar con z"""
        ry=rx if ry is None else ry;m=np.minimum(rx,ry);d=(np.sqrt((s.X/rx)**2+((s.Y-cy)/ry)[None]**2)-1)*m;d=smax(d,np.broadcast_to(np.maximum(z0-s.Z,s.Z-z1)[None],d.shape),k);(s.resta if quita else s.suma)(d,p)
    def cruza(s,z,y,r,x0,x1,k=1.5,p='s'):
        """redondo atravesado: tornillos y perillas"""
        s.suma(smax(np.broadcast_to(s.cir(z,y,r)[None],s.Vo['s'].shape),np.broadcast_to(np.maximum(x0-s.X,s.X-x1),s.Vo['s'].shape),k),p)
    def vara(s,A,B,r,k=0,p='s'):
        """cilindro entre dos puntos (x,y,z)"""
        A,B=np.array(A,float),np.array(B,float);d=B-A;l=np.linalg.norm(d);d/=l;t=(s.X-A[0])*d[0]+(s.Y[None]-A[1])*d[1]+(s.Z[None]-A[2])*d[2];q=np.sqrt(np.maximum((s.X-A[0])**2+(s.Y[None]-A[1])**2+(s.Z[None]-A[2])**2-t*t,0))-r;s.suma(smax(q,np.maximum(-t,t-l),1.2),p)
    def bola(s,x,y,z,r,p='s'):s.suma(np.sqrt((s.X-x)**2+(s.Y-y)[None]**2+(s.Z-z)[None]**2)-r,p)
    def parado(s,z,y0,y1,r,x=0,p='s'):
        """cilindro parado"""
        s.suma(smax(np.hypot(s.X-x,(s.Z-z)[None])-r,np.broadcast_to(np.maximum(y0-s.Y,s.Y-y1)[None],s.Vo['s'].shape),1.2),p)
    def delgado(s,d2,h):
        """lo que haya dentro del dibujo d2 no puede ser más ancho que h (guardamonte, gatillo)"""
        s.Vo['s']=np.where((d2<=0)[None]&(np.abs(s.X)>h),np.maximum(s.Vo['s'],np.abs(s.X)-h),s.Vo['s']).astype('f4')
    def hoyo(s,d2,x0,x1):s.resta(np.maximum(np.maximum(x0-s.X,s.X-x1),d2[None]))
    def saca(s,d2):
        """el sitio del cargador: ahí no hay arma"""
        s.Vo['s']=np.maximum(s.Vo['s'],-d2[None]).astype('f4')
    def tapallamas(s,cy,r,z0,z1,zc,lar,ri,n=6,an=2.1,giro=0):
        s.tubo(z0-9,z1,cy,ri,quita=1)
        for a in range(n):t=a*2*np.pi/n+giro;u=s.X*np.cos(t)+(s.Y-cy)[None]*np.sin(t);w=-s.X*np.sin(t)+(s.Y-cy)[None]*np.cos(t);s.resta(np.maximum(np.maximum(np.abs(w)-an,3-u),(np.abs(s.Z-zc)-lar)[None]))
    # ----- pintura -----
    def atlas(s,S=2,vent=None):
        a,b,c,d=s.caja;V=s.V;e=lambda k,w,y:(int(s.EJ[k]-w),y[0],int(s.EJ[k]+w),y[1]);dr=V['derecha'][1]-s.CY;df=V['frente'][1]-s.CY;w=int(max(abs(s.X0),abs(s.xx[-1])))+2
        r0=int(2*s.CZ-c);s.VI={'l':(a,b,c,d),'r':(r0,int(b+dr),r0+c-a,int(d+dr)),'a':(a+int(V['arriba'][0]-s.CZ),int(s.EJ['a']-w),c+int(V['arriba'][0]-s.CZ),int(s.EJ['a']+w)),'f':e('f',w,(int(b+df),int(d+df))),'b':e('b',w,(int(b+df),int(d+df)))}
        s.S=S;T={k:s.vista(*v) for k,v in s.VI.items()};hl,wl=T['l'].shape[:2];ha=T['a'].shape[0];wf=T['f'].shape[1];g=8;s.PO={'l':(0,0),'r':(0,hl+g),'a':(0,2*(hl+g)),'f':(wl+g,0),'b':(wl+g,hl+g)};s.T=np.zeros((2*(hl+g)+ha,wl+g+wf,3),'f4')
        for k,(x,y) in s.PO.items():h_,w_=T[k].shape[:2];s.T[y:y+h_,x:x+w_]=T[k]
        s.NEG=(wl+g+wf/2,2*(hl+g)+ha/2);s.T[2*(hl+g)+4:,wl+g+4:]=(15,14,14)
    def vista(s,x0,y0,x1,y1,er=1.5):
        H_,W_=s.IM.shape[:2];q=lambda A:A[np.clip(np.arange(y0,y1),0,H_-1)][:,np.clip(np.arange(x0,x1),0,W_-1)];a=q(s.IM).copy();m=(q(s.ve)<s.lim);n,l,st,_=cv2.connectedComponentsWithStats(m.astype('u1'));m=np.isin(l,[i for i in range(1,n) if st[i,4]>120]);ok=nd.distance_transform_edt(m)>er;i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);a=a[i[0],i[1]];a[...,1]-=np.maximum(a[...,1]-np.maximum(a[...,0],a[...,2]),0);# el borde de la foto trae un reflejo del fondo: ahí manda lo más oscuro de al lado
        if s.borde:
            d=nd.distance_transform_edt(m);o_=np.stack([nd.minimum_filter(a[...,j],5) for j in range(3)],-1);w=np.clip((s.borde-d)/1.2,0,1)[...,None];a=a*(1-w)+o_*w
        return nitida(a,s.S)
    def uv(s,k,P):
        x,y,z=P[...,0],P[...,1],P[...,2];V=s.V;dy=V['frente'][1]-s.CY
        u,v={'l':lambda:(z,y),'r':lambda:(2*s.CZ-z+V['derecha'][0]-s.CZ,y+V['derecha'][1]-s.CY),'a':lambda:(z+V['arriba'][0]-s.CZ,s.EJ['a']+x),'f':lambda:(s.EJ['f']+x,y+dy),'b':lambda:(s.EJ['b']-x,y+dy)}[k]();a,b,c,d=s.VI[k];u=np.clip(u+.5-a,1,c-a-1)*s.S+s.PO[k][0];v=np.clip(v+.5-b,1,d-b-1)*s.S+s.PO[k][1];return np.stack([u/s.T.shape[1],v/s.T.shape[0]],-1)
    def pinta(s,P,N,T):
        """a cada triángulo, la vista que mejor lo mira y que de verdad lo ve"""
        q=P[T];c=q.mean(1);n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;o0=[s.X0,s.Y0,s.Z0];x,y,z=np.clip(np.round(c-o0).astype(int),0,[s.NX-1,s.NY-1,s.NZ-1]).T
        U=np.minimum(s.Vo['s'],s.Vo['c'])
        def pri(eje,rev):
            m=np.flip(U<0,eje) if rev else U<0;i=m.argmax(eje).astype(float);i[~m.any(eje)]=1e6;return U.shape[eje]-1-i if rev else i
        vl,vr=np.abs(pri(0,1)[y,z]-x)<3.5,np.abs(pri(0,0)[y,z]-x)<3.5;va,vf,vb=np.abs(pri(1,0)[x,z]-y)<4,np.abs(pri(2,0)[x,y]-z)<5,np.abs(pri(2,1)[x,y]-z)<5
        o=np.where(n[:,0]>=0,'l','r');cu=s.ar
        o[(-n[:,1]>cu)&va]='a';o[(-n[:,2]>.75)&vf]='f';o[(n[:,2]>.75)&vb]='b'
        if s.osc is not None:o[s.osc(c,n)]='n'
        return o
    ar=.78;osc=None;lim=16;borde=3.4   # borde: píxeles que se limpian en la orilla
    def parejo(s,T,o,P,veces=10):
        K_=sorted(set(o));W=np.stack([(o==k) for k in K_],1).astype('f4');M=coo_matrix((np.ones(T.size),(T.reshape(-1),np.repeat(np.arange(len(T)),3))),shape=(len(P),len(T))).tocsr();D=diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))
        for _ in range(veces):W=(M.T@(D@(M@W)))/3
        return np.array(K_)[W.argmax(1)]
    def aligera(s,P,N,T,o,meta):
        cu=np.zeros(len(P),int)
        for k in set(o):cu[np.unique(T[o==k])]+=1
        lo=(cu>1).astype('u1');R=[];O=[]
        for k in sorted(set(o)):t=T[o==k];r=reduce(P,N,t,int(lo[t].any(1).sum()+meta*len(t)/len(T)),lo);R.append(r);O+=[k]*len(r)
        return np.concatenate(R),np.array(O)
    def malla(s,p):
        F=nd.gaussian_filter(s.Vo[p],.42);P,T,_,_=marching_cubes(F,0,allow_degenerate=False);g=nd.gaussian_filter(F,.5);N=np.stack([nd.map_coordinates(a,P.T,order=1) for a in np.gradient(g)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;T=T.astype('i4');f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
        if (f*N[T].mean(1)).sum()<0:T=T[:,::-1].copy()
        return P+[s.X0,s.Y0,s.Z0],N,T
    def esquinas(s,P,N,T,o):
        q=P[T].copy();nn=N[T];U=np.zeros(q.shape[:2]+(2,))
        for k in 'lrafb':
            m=o==k
            if not m.any():continue
            p=q[m].copy();e={'l':0,'r':0,'a':1,'f':2,'b':2}[k];a=1-np.abs(nn[m][...,e])
            for j in range(3):
                if j!=e:p[...,j]-=nn[m][...,j]*a*a*3.2
            U[m]=s.uv(k,p)
        U[o=='n']=(s.NEG[0]/s.T.shape[1],s.NEG[1]/s.T.shape[0]);return U
    def juego(s,P):return np.stack([P[...,0],s.CY-P[...,1]+s.CE[1]*s.PU,s.CZ-P[...,2]+s.CE[2]*s.PU],-1)/100
    def empaca(s,P,N,T,o):
        U=s.esquinas(P,N,T,o);A=s.juego(P)[T];M=N[T]*[1,-1,-1];b=np.zeros(T.size,dtype=[('p','<i2',3),('k','u1'),('o','u1'),('n','i1',3),('_','u1'),('u','<u2',2)]);b['p']=np.round(A.reshape(-1,3)*s.ESC);b['n']=np.round(M.reshape(-1,3)*127);b['u']=np.round(U.reshape(-1,2)*65535);b['o']=255;r,i=np.unique(b.view('V16'),return_inverse=True);assert len(r)<65536;return dict(nv=len(r),n=T.size,v=base64.b64encode(r.tobytes()).decode(),i=base64.b64encode(i.reshape(-1).astype('<u2').tobytes()).decode())
    ESC=4000
    def liviana(s,P,N,T):
        U=s.esquinas(P,N,T,s.pinta(P,N,T));t=cv2.GaussianBlur(s.T,(0,0),4);h,w=t.shape[:2];c=t[np.clip((U[...,1]*h).astype(int),0,h-1),np.clip((U[...,0]*w).astype(int),0,w-1)][...,::-1].mean(1);A=s.juego(P)*100/s.PU;us=np.unique(T);re=np.zeros(len(P),int);re[us]=np.arange(len(us));b=lambda a,t:base64.b64encode(a.astype(t).tobytes()).decode();return dict(v=b(np.round(A[us]*30000),'<i2'),m=b(np.round(N[us]*[127,-127,-127]),'i1'),i=b(re[T],'<u2'),c=b(c.clip(0,255),'u1'),e=30000)
    def guarda(s,cerca=14000,lejos=1500,cargador=(900,120),fino=90000):
        out={'esc':round(s.ESC*s.PU/100,2)};lev={}
        for p,ce,le in(('s',cerca,lejos),('c',*cargador)):
            P,N,t0=s.malla(p);t=reduce(P,N,t0,fino if p=='s' else 9000);o=s.parejo(t,s.pinta(P,N,t),P);T1,O1=s.aligera(P,N,t,o,ce);T2=reduce(P,N,reduce(P,N,t0,20000),le);out[p]=s.empaca(P,N,T1,O1);lev[p]=s.liviana(P,N,T2);print(p,len(t0),len(T1),len(T2),{str(q):int((O1==q).sum()) for q in set(O1)})
        open(f'{PUB}{s.nom}.js','w').write(f'(window.VEHI=window.VEHI||{{}}).{s.nom}='+json.dumps(out,separators=(',',':'))+';');cv2.imwrite(f'{PUB}{s.nom}.webp',s.T.clip(0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,94])
        open(f'{AQ}/../juego/2c-{s.nom}.js','w').write(f'/* arma del dueño, versión liviana. La escribe fuente/armas/{s.nom}.py */\nARL_.{s.nom}='+json.dumps(lev,separators=(',',':'))+';\n')
        a,b,c,d=s.caja;im=nitida(s.IM[b:d,a:c],2);m=cv2.resize(np.clip((46-s.ve[b:d,a:c])/28,0,1),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).clip(0,1);im[...,1]-=np.maximum(im[...,1]-np.maximum(im[...,0],im[...,2]),0);im=255*(im.clip(0,255)/255)**s.clar;f=560/(c-a)/2;im=cv2.resize(np.dstack([im,m*255]),None,fx=f,fy=f,interpolation=cv2.INTER_AREA);cv2.imwrite(f'{PUB}w_{s.nom}.webp',im.clip(0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,92]);print({f:os.path.getsize(PUB+f)//1024 for f in(s.nom+'.js',s.nom+'.webp',f'w_{s.nom}.webp')},s.T.shape)
    clar=.72
