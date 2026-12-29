"""Arma el perro infectado con el diseño del dueño (perro-diseno.jpg): malla con huesos, boca abierta con dientes y pintura de las cuatro vistas.
Uso: python3 perro_malla.py ../../publico/p"""
import sys,os,json,base64,heapq
import numpy as np,cv2
from scipy import ndimage as nd
from perro_figura import elip,cono,une,junta
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(AQ,'../vehiculos'))
K=440.8;C={'lado':(421.9,561.5),'arriba':(421.9,679.5),'frente':(944.5,561.5),'atras':(1136.5,561.5)}
def tramo(p,Z,Y,HX,HY,r):
    """pieza alargada en z con corte de rectángulo redondeado"""
    z=np.clip(p[:,2],Z[0],Z[-1]);f=lambda q:np.interp(z,Z,q).astype('f4');a=np.abs(p[:,0])-f(HX)+r;b=np.abs(p[:,1]-f(Y))-f(HY)+r;d=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r;e=np.maximum(p[:,2]-Z[-1],Z[0]-p[:,2])
    return np.where(e>0,np.hypot(np.maximum(d,0),np.maximum(e,0))+np.minimum(np.maximum(d,e),0),d)
def perro(p):
    p=p.copy();p[:,0]=np.abs(p[:,0])
    tr=junta([elip(p,(0,.660,.20),(.125,.182,.235),-.10),elip(p,(0,.688,-.02),(.122,.152,.26),.06),elip(p,(0,.745,-.24),(.082,.078,.17)),elip(p,(0,.718,-.36),(.100,.106,.140)),elip(p,(0,.795,.17),(.060,.050,.17)),elip(p,(0,.560,.02),(.075,.075,.20))],.06)
    cu=junta([cono(p,(0,.715,.32),(0,.905,.525),.115,.074),cono(p,(0,.66,.36),(0,.800,.535),.082,.050)],.05)
    ca=junta([elip(p,(0,.948,.590),(.080,.074,.110)),elip(p,(.040,.898,.605),(.044,.060,.074)),elip(p,(.040,.968,.664),(.029,.025,.044)),elip(p,(0,.950,.670),(.040,.034,.060)),tramo(p,[.64,.70,.78,.82,.845],[.915,.917,.913,.909,.908],[.066,.057,.048,.043,.032],[.045,.040,.033,.030,.024],.022)],.022)
    ojo=elip(p,(.053,.950,.694),(.0135,.0125,.0145));ca=np.maximum(ca,-elip(p,(.060,.950,.702),(.0175,.0150,.0250)));ca=np.minimum(ca,ojo)
    qu=tramo(p,[.60,.68,.74,.80,.822],[.852,.836,.829,.8255,.826],[.056,.049,.042,.034,.022],[.026,.018,.015,.0135,.010],.0125)
    d=une(junta([tr,cu],.07),une(ca,qu,.010),.040)
    o=cono(p,(.064,.985,.560),(.080,1.086,.541),.041,.007);h=cono(p,(.092,.985,.588),(.087,1.074,.556),.030,.005);o=np.maximum(o,-h);d=une(d,o,.016)
    de=junta([elip(p,(.088,.655,.265),(.050,.130,.084),.25),cono(p,(.100,.585,.235),(.108,.465,.240),.056,.045)],.05);an=junta([cono(p,(.108,.465,.243),(.108,.330,.268),.043,.032),cono(p,(.108,.330,.268),(.106,.165,.290),.032,.025),elip(p,(.106,.165,.290),(.025,.034,.027)),cono(p,(.106,.165,.290),(.107,.055,.312),.025,.026)],.010)
    tz=junta([elip(p,(.084,.625,-.365),(.056,.150,.112),-.28),cono(p,(.096,.520,-.320),(.104,.440,-.312),.070,.052)],.05);tb=junta([cono(p,(.104,.440,-.318),(.104,.225,-.475),.050,.025),elip(p,(.104,.216,-.480),(.021,.038,.026)),cono(p,(.104,.205,-.474),(.107,.055,-.443),.026,.025)],.010)
    def pata(z):return junta([elip(p,(.107,.034,z),(.034,.033,.044))]+[elip(p,(.107+x,.021,z+.032-abs(x)*.35),(.0125,.021,.034)) for x in(-.0275,-.0095,.0095,.0275)],.008)
    d=une(d,une(de,an,.04),.045);d=une(d,une(tz,tb,.04),.045);d=une(d,une(pata(.335),pata(-.422),.001),.018)
    tt=np.linspace(0,1,9);cz=-.46-.455*tt;cy=.768-.03*tt-.193*np.sin(tt*np.pi/2)**1.5;cr=.034-.025*tt**.9;d=une(d,junta([cono(p,(0,cy[i],cz[i]),(0,cy[i+1],cz[i+1]),cr[i],cr[i+1]) for i in range(8)],.002),.035)
    d=une(d,elip(p,(0,.922,.842),(.020,.016,.020)),.006)
    w=np.exp(-((p[:,2]-.02)/.15)**2-((p[:,1]-.66)/.085)**2);return d+.0050*w*np.sin((p[:,2]+.30*p[:,1])*112)
def trozos(f,P,n=400000):return np.concatenate([f(P[i:i+n]) for i in range(0,len(P),n)])
def gradiente(P,e=.0015):
    I=np.eye(3,dtype='f4')*e;N=np.stack([trozos(perro,P+I[a])-trozos(perro,P-I[a]) for a in range(3)],1);return N/(np.linalg.norm(N,axis=1)[:,None]+1e-9)
# ---------- reducir la malla sin perder la forma ----------
def reduce(V,F,meta,peso,borde):
    V=V.astype(float).copy();F=F.copy();nV=len(V);Q=np.zeros((nV,4,4));a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];n=np.cross(b-a,c-a);ar=np.linalg.norm(n,axis=1)+1e-15;n/=ar[:,None];pl=np.concatenate([n,-(n*a).sum(1)[:,None]],1);q=pl[:,:,None]*pl[:,None,:]*(ar*peso(V[F].mean(1)))[:,None,None]
    for i in range(3):np.add.at(Q,F[:,i],q)
    bo=borde(V);Q[bo]+=np.diag([1,0,0,0])*1e-2
    ve=[set() for _ in range(nV)];cr=[set() for _ in range(nV)]
    for i,f in enumerate(F):
        for j in range(3):cr[f[j]].add(i);ve[f[j]].update((f[(j+1)%3],f[(j+2)%3]))
    F=[list(f) for f in F];viva=[True]*len(F);ver=[0]*nV;vv=[True]*nV
    def costo(u,v):
        q=Q[u]+Q[v];bu,bv=bo[u],bo[v];cs=[V[u],V[v],(V[u]+V[v])/2] if bu==bv else [V[u]] if bu else [V[v]]
        if bu==bv:
            A=q[:3,:3]+np.eye(3)*1e-9
            try:
                x=np.linalg.solve(A,-q[:3,3]);
                if np.linalg.norm(x-cs[2])<np.linalg.norm(V[u]-V[v]):
                    if bu:x[0]=0
                    cs.append(x)
            except Exception:pass
        best=min(((float(np.append(x,1)@q@np.append(x,1)),i) for i,x in enumerate(cs)));return best[0]+1e-9*np.sum((V[u]-V[v])**2),cs[best[1]]
    H=[]
    for u in range(nV):
        for v in ve[u]:
            if u<v:k,x=costo(u,v);H.append((k,u,v,0,0,tuple(x)))
    heapq.heapify(H);nf=len(F)
    while nf>meta and H:
        k,u,v,a1,a2,x=heapq.heappop(H)
        if not(vv[u] and vv[v]) or ver[u]!=a1 or ver[v]!=a2:continue
        if len(ve[u]&ve[v])>2:continue
        x=np.array(x);mal=False
        for w,o in((u,v),(v,u)):
            for i in cr[w]:
                f=F[i]
                if o in f:continue
                P=[V[t] for t in f];n0=np.cross(P[1]-P[0],P[2]-P[0]);P=[x if t==w else V[t] for t in f];n1=np.cross(P[1]-P[0],P[2]-P[0])
                if n0@n1<.25*np.linalg.norm(n0)*np.linalg.norm(n1):mal=True;break
            if mal:break
        if mal:continue
        V[u]=x;Q[u]=Q[u]+Q[v];vv[v]=False;bo[u]=bo[u] or bo[v]
        for i in list(cr[v]):
            f=F[i]
            if u in f:
                viva[i]=False;nf-=1
                for t in f:cr[t].discard(i)
            else:
                f[f.index(v)]=u;cr[u].add(i)
        for t in ve[v]:
            ve[t].discard(v)
            if t!=u:ve[t].add(u);ve[u].add(t)
        ve[u].discard(u);ver[u]+=1
        for t in ve[u]:
            k,y=costo(u,t);p,q_=(u,t) if u<t else (t,u);heapq.heappush(H,(k,p,q_,ver[p],ver[q_],tuple(y)))
    m=-np.ones(nV,int);i=[j for j in range(nV) if vv[j] and cr[j]];m[i]=range(len(i));return V[i],np.array([[m[t] for t in f] for f,s in zip(F,viva) if s])
def medio():
    from skimage.measure import marching_cubes
    h=.0045;X=np.arange(0,.185,h);Y=np.arange(-.012,1.112,h);Z=np.arange(-.945,.885,h);G=np.stack(np.meshgrid(X,Y,Z,indexing='ij'),-1).reshape(-1,3).astype('f4');D=trozos(perro,G).reshape(len(X),len(Y),len(Z));V,F,_,_=marching_cubes(D,0.);V=V*h+np.array([0,-.012,-.945]);V[V[:,0]<1e-5,0]=0
    P=V.astype('f4')
    c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=gradiente(P[F].mean(1));F=F if (c*N).sum(1).mean()>0 else F[:,::-1];print('fina',len(F));return V,F
# ---------- huesos: nombre, coyuntura (y,z), trozo que mueve ----------
HU=[('pelvis',(0,.73,-.15),(0,.73,-.42),.10),('pecho',(0,.69,.02),(0,.70,.28),.15),('cuello',(0,.76,.38),(0,.88,.50),.080),('cabeza',(0,.94,.58),(0,.912,.82),.066),('quijada',(0,.838,.67),(0,.826,.81),.016)]
for s in(1,-1):HU+=[('brazo',(s*.090,.66,.28),(s*.108,.48,.240),.046),('antebrazo',(s*.108,.445,.245),(s*.106,.19,.288),.030),('mano',(s*.107,.14,.297),(s*.107,.03,.335),.030),('muslo',(s*.088,.66,-.37),(s*.104,.47,-.318),.068),('pierna',(s*.104,.425,-.33),(s*.104,.24,-.468),.034),('cana',(s*.104,.195,-.472),(s*.107,.075,-.447),.026),('pie',(s*.107,.035,-.435),(s*.107,.025,-.40),.034)]
HU+=[('cola1',(0,.765,-.48),(0,.700,-.62),.030),('cola2',(0,.690,-.64),(0,.615,-.76),.024),('cola3',(0,.60,-.78),(0,.55,-.91),.016)]
def pesos(V,F):
    d=np.stack([np.maximum(np.linalg.norm(V-(np.array(a)+np.clip((V-np.array(a))@(np.array(b)-np.array(a))/np.sum((np.array(b)-np.array(a))**2),0,1)[:,None]*(np.array(b)-np.array(a))),axis=1)-r,0) for _,a,b,r in HU],1);boca=(V[:,2]>.665)&(V[:,1]<.90)
    e=np.where(boca,.004,.022)[:,None];w=(e/(d+e))**4;w/=w.sum(1)[:,None]
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]])
    for _ in range(3):
        s=np.zeros_like(w);n=np.zeros(len(V));np.add.at(s,E[:,0],w[E[:,1]]);np.add.at(n,E[:,0],1);q=s/n[:,None];w=np.where(boca[:,None],w,.5*w+.5*q)
    return w
VI=['lado','arriba','frente','atras'];HACIA=np.array([(1,0,0),(0,1,0),(0,0,1),(0,0,-1)],'f4')
def vistas(V,N,F):
    """cuánto pinta cada vista en cada punto, sin que se cuele lo que esa vista tapa"""
    w=np.stack([np.abs(N[:,0])**2.6+.02,np.maximum(N[:,1],0)**3,np.maximum(N[:,2],0)**3,np.maximum(-N[:,2],0)**3],1);w[:,0]+=np.maximum(-N[:,1],0)*1.2
    for k in(1,2,3):
        t=np.full(len(V),9.,'f4')
        for s in np.arange(.03,1.7,.02):t=np.minimum(t,perro((V+HACIA[k]*s+N*.004).astype('f4')))
        w[:,k]*=(t>.001)|((k>1)&(V[:,1]<.50)&(V[:,2]<.45)&(V[:,2]>-.52))   # las patas tapadas usan la pintura de la otra pata, que cae en el mismo sitio
    # la cara se mira mejor de lado y de frente que desde arriba
    w[:,2]*=np.where((V[:,2]>.55),1.6,1);w/=w.sum(1)[:,None];E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]])
    for _ in range(2):s=np.zeros_like(w);n=np.zeros(len(V));np.add.at(s,E[:,0],w[E[:,1]]);np.add.at(n,E[:,0],1);w=.6*w+.4*s/n[:,None]
    return w/w.sum(1)[:,None]
def entero(V,F):
    b=V[:,0]<1e-6;n=len(V);m=np.arange(n);o=np.where(~b)[0];m2=m.copy();m2[o]=n+np.arange(len(o));V=np.concatenate([V,V[o]*[-1,1,1]]);return V,np.concatenate([F,m2[F][:,::-1]])
def arma(V,F):
    P=V.astype('f4');N=gradiente(P);W=pesos(V,F);U=vistas(V,N,F);ao=np.ones(len(V))
    for s,k in((.02,.35),(.05,.35),(.10,.30)):ao-=k*np.clip(1-trozos(perro,(P+N*s).astype('f4'))/s,0,1)
    ao=np.clip(ao,.25,1);T=V.copy()
    # la barriga y lo de abajo toman la pintura de un poco más arriba, para que no salga en rayas
    ab=np.clip(-N[:,1]-.45,0,.5)*2;T[:,1]+=ab*np.clip(.115-np.abs(V[:,0]),0,.1)*np.where((V[:,1]>.45)&(V[:,2]<.45),.9,.1)
    k=np.zeros(len(V),int);z,y=V[:,2],V[:,1];ip=np.interp(z,[.66,.70,.78,.845],[.872,.8775,.880,.884]);qq=np.interp(z,[.62,.68,.74,.80,.822],[.862,.846,.839,.8355,.832]);k[(z>.672)&(y<ip)&(y>qq-.001)&((np.abs(N[:,0])<.75))]=1
    T[k==1]=V[k==1];return dict(P=V,N=N,W=W,U=U,ao=ao,T=T,k=k,F=F)
def junta_mallas(L):
    o={k:np.concatenate([l[k] for l in L]) for k in('P','N','W','U','ao','T','k')};n=0;f=[]
    for l in L:f.append(l['F']+n);n+=len(l['P'])
    o['F']=np.concatenate(f);return o
def suelto(P,N,F,k,hueso,ao=1.):
    P=np.array(P,float);n=len(P);W=np.zeros((n,len(HU)));W[:,hueso]=1;U=np.zeros((n,4));U[:,0]=1;return dict(P=P,N=np.array(N,float),W=W,U=U,ao=np.full(n,float(ao)),T=P.copy(),k=np.full(n,k),F=np.array(F))
def pico(b,t,r,k,hueso,n=5,cur=None):
    """diente o uña: cono, con curva si se pide"""
    b,t=np.array(b,float),np.array(t,float);d=t-b;l=np.linalg.norm(d);d/=l;e=np.cross(d,(0,0,1.) if abs(d[2])<.8 else (0,1.,0));e/=np.linalg.norm(e);f=np.cross(d,e);A=np.linspace(0,2*np.pi,n,endpoint=False);P,N,F=[],[],[];S=[(0,1),(.55,.62)]
    for s,q in S:
        c=b+d*l*s+(np.array(cur)*s*(1-s)*4 if cur is not None else 0)
        for a in A:v=e*np.cos(a)+f*np.sin(a);P.append(c+v*r*q);N.append(v)
    P.append(t);N.append(d)
    for i in range(n):j=(i+1)%n;F+=[[i,j,n+j],[i,n+j,n+i],[n+i,n+j,2*n]]
    return suelto(P,N,F,k,hueso)
def detalles():
    L=[]
    for s in(1,-1):
        L+=[pico((s*.027,.886,.803),(s*.029,.846,.806),.0062,2,3,6,(0,0,.003)),pico((s*.022,.832,.812),(s*.023,.871,.815),.0056,2,4,6,(0,0,.003))]
        for i,x in enumerate((.004,.012,.0195)):L+=[pico((s*x,.886,.834-i*.004),(s*x,.869-(i==2)*.004,.836-i*.004),.0036,2,3,4),pico((s*x*.85,.833,.822-i*.003),(s*x*.85,.848,.824-i*.003),.0032,2,4,4)]
        for i in range(5):z=.780-i*.021;x=.036+i*.0032;g=.012+.004*(i>2);L+=[pico((s*x,.884-i*.001,z),(s*x,.884-g,z-.002),.0068,2,3,4),pico((s*(x-.004),.836+i*.003,z+.008),(s*(x-.004),.836+i*.003+g,z+.006),.0064,2,4,4)]
        for zp,h in((.335,7 if s>0 else 14),(-.422,11 if s>0 else 18)):
            for x in(-.0275,-.0095,.0095,.0275):q=zp+.060-abs(x)*.35;L.append(pico((s*(.107+x),.021,q),(s*(.107+x*1.1),.004,q+.024),.0052,5,h,5,(0,.004,0)))
    # lengua
    G,N,F=[],[],[];Zt=np.linspace(.685,.808,5)
    for i,z in enumerate(Zt):
        for j,a in enumerate(np.linspace(-1,1,5)):w=.026*(1 if i<4 else .55);G.append((a*w,.843+.006*np.sin(i)-.004*(1-a*a)+(.004 if i==4 else 0)+.004*(4-i)/4,z));N.append((a*.4,.9,.1))
    for i in range(4):
        for j in range(4):q=i*5+j;F+=[[q,q+5,q+6],[q,q+6,q+1]]
    L.append(suelto(G,N,F,3,4,.8))
    # crin: una cinta fina en el lomo con los pelos recortados del diseño
    zs=np.linspace(.50,-.50,26);P,N,F=[],[],[]
    for z in zs:
        Y=np.arange(.6,1.06,.002);d=perro(np.stack([np.zeros_like(Y),Y,np.full_like(Y,z)],1).astype('f4'));t=Y[np.where(d<0)[0].max()]
        for y in(t-.012,t+.040):P.append((0,y,z));N.append((0,1,0))
    for i in range(len(zs)-1):F+=[[2*i,2*i+2,2*i+3],[2*i,2*i+3,2*i+1]]
    P=np.array(P);m=suelto(P,N,F,4,0);m['W']=pesos(P,np.array(F));L.append(m);return L
# ---------- pintura ----------
def pintura(D):
    from comun import nitida
    a=cv2.cvtColor(cv2.imread(os.path.join(AQ,'perro-diseno.jpg')),cv2.COLOR_BGR2RGB).astype('f4');ve=(a[...,1]>a[...,0]+38)&(a[...,1]>a[...,2]+25);fo=nd.binary_dilation(ve,iterations=1);fo2=nd.binary_dilation(ve,iterations=2)
    f=nd.distance_transform_edt(fo2,return_distances=False,return_indices=True);L=a[f[0],f[1]];L[...,1]=np.minimum(L[...,1],np.maximum(L[...,0],L[...,2])+3)
    S=2;R={'lado':(32,68,840,572,0,0),'arriba':(32,600,840,760,0,506),'frente':(868,68,1021,572,812,0),'atras':(1060,68,1213,572,967,0)};W,H=1122,668;T=np.zeros((H*S,W*S,4),'f4');J={}
    r=np.random.default_rng(3)
    for v,(x0,y0,x1,y1,px,py) in R.items():
        q=nitida(L[y0:y1,x0:x1],S);h,w=q.shape[:2];q+=(nd.gaussian_filter(r.normal(0,1,(h,w)),(1.0,.6))*7+nd.gaussian_filter(r.normal(0,1,(h,w)),2.2)*10)[...,None];al=cv2.resize((~ve[y0:y1,x0:x1]).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC);T[py*S:py*S+h,px*S:px*S+w,:3]=q;T[py*S:py*S+h,px*S:px*S+w,3]=np.clip(al,0,1)*255
        cx,cy=C[v];sg={'lado':-1,'arriba':-1,'frente':1,'atras':-1}[v];J[v]=[(cx-x0+px)/W,sg*K/W,(cy-y0+py)/H,(K if v=='arriba' else -K)/H]
    T[T[...,3]<6,3]=1;T=T.clip(0,255);cv2.imwrite(os.path.join(D,'perro.webp'),np.dstack([T[...,2],T[...,1],T[...,0],T[...,3]]).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,92]);print(T.shape,os.path.getsize(os.path.join(D,'perro.webp'))//1024,'KB');return J
def saca(m):
    n=len(m['P']);b=np.zeros(n,dtype=[('p','<i2',3),('k','u1'),('o','u1'),('n','i1',3),('_','u1'),('t','<i2',3),('_2','<i2'),('u','u1',4),('h','u1',4),('w','u1',4)]);b['p']=np.round(m['P']*16000);b['k']=m['k'];b['o']=np.round(m['ao']*255);b['n']=np.round(m['N']*127);b['t']=np.round(m['T']*16000);b['u']=np.round(m['U']*255);i=np.argsort(-m['W'],1)[:,:4];w=np.take_along_axis(m['W'],i,1);w/=w.sum(1)[:,None];w=np.round(w*255);w[:,0]+=255-w.sum(1);b['h']=i;b['w']=w
    return {'nv':n,'n':m['F'].size,'v':base64.b64encode(b.tobytes()).decode(),'i':base64.b64encode(m['F'].astype('<u2').tobytes()).decode()}
if __name__=='__main__':
    D=sys.argv[1] if len(sys.argv)>1 else os.path.join(AQ,'../../publico/p');J=pintura(D);V,F=medio();o={'esc':16000,'vistas':J}
    pe=lambda c:np.where((c[:,2]>.52)&(c[:,1]>.80),7.,np.where(c[:,1]<.07,3.,1.));bo=lambda V:V[:,0]<1e-7;ex=detalles();V1,F1=reduce(V,F,3300,pe,bo);V2,F2=reduce(V1,F1,800,pe,bo)
    for n,(v,f) in(('alta',(V1,F1)),('baja',(V2,F2))):m=arma(*entero(v,f));m=junta_mallas([m]+(ex if n=='alta' else ex[:2]+ex[-1:]));o[n]=saca(m);print(n,len(m['P']),'puntos',len(m['F']),'triángulos')
    open(os.path.join(D,'perro.js'),'w').write('window.PERRO='+json.dumps(o,separators=(',',':'))+';');print(os.path.getsize(os.path.join(D,'perro.js'))//1024,'KB')
