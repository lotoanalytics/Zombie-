"""Calcula cómo agarra cada mano cada arma: dónde va la muñeca y cuánto dobla cada dedo para tocar el arma sin atravesarla.
Saca las armas del propio juego, así que al cambiar el dibujo de un arma (o sumar una) se corre otra vez:  python3 agarres.py [arma ...]
Deja ../juego/2c-manos.js. Todo está en las medidas del arma: x hacia la izquierda, y hacia arriba, z hacia la punta."""
import json,sys,os,re,http.server,threading,functools,numpy as np
from scipy.ndimage import distance_transform_edt as edt,map_coordinates as mc
from scipy.optimize import minimize
from pon_dedos import D,C,cuerpo,puno,rot,M4
AQ=os.path.dirname(os.path.abspath(__file__));SAL=AQ+'/../juego/2c-manos.js'
# dónde va el gatillo y el centro de la mano de apoyo
INFO={'pistola':dict(gat=(0,-.046,.076),emp=(0,-.100,-.018),web=(0,-.040,-.046)),'rifle':dict(gat=(0,-0.1018,0.0499),emp=(0,-0.1485,-0.0217),web=(0,-0.0813,-0.0436),apo=0.345),'mira':dict(gat=(0,-.112,.060),emp=(0,-.150,-.020),web=(0,-.106,-.036),apo=.345),
 'sub':dict(gat=(0,-0.0687,0.063),emp=(0,-0.1031,-0.0264),web=(0,-0.0596,-0.0447),apo=0.333),'escopeta':dict(gat=(0,-0.0715,0.0424),emp=(0,-0.0993,-0.012),web=(0,-0.0667,-0.0423),apo=0.347),'fran':dict(gat=(0,-0.0698,0.0352),emp=(0,-0.0952,-0.0096),web=(0,-0.0593,-0.0454),apo=0.33)}
def saca():
    from playwright.sync_api import sync_playwright
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=AQ+'/../../publico'));threading.Thread(target=sv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}");g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function('!!window.__f',timeout=90000,polling=200)
        r=g.evaluate("()=>Object.fromEntries(Object.keys(W).map(k=>{const B=new MB();B.fina=1;arma(B,k);const v=[];for(let i=0;i<B.v.length;i+=13)v.push(+B.v[i].toFixed(5),+B.v[i+1].toFixed(5),+B.v[i+2].toFixed(5));return[k,{E:AGARRE[k].E,v}]}))");b.close();return r
H_=.0015
class Campo:
    """distancia al arma (negativa adentro), en una rejilla de milímetro y medio"""
    def __init__(s,tris,lo,hi):
        s.lo=np.array(lo);n=np.ceil((np.array(hi)-s.lo)/H_).astype(int);V=np.zeros(n,'i2');ys=s.lo[1]+np.arange(n[1])*H_+1e-5;zs=s.lo[2]+np.arange(n[2])*H_+1.3e-5
        for t in tris:
            y,z=t[:,1],t[:,2];j0,j1=np.searchsorted(ys,[y.min(),y.max()]);k0,k1=np.searchsorted(zs,[z.min(),z.max()])
            if j1<=j0 or k1<=k0:continue
            d=(y[1]-y[0])*(z[2]-z[0])-(y[2]-y[0])*(z[1]-z[0])
            if abs(d)<1e-14:continue
            Y,Z=np.meshgrid(ys[j0:j1],zs[k0:k1],indexing='ij');b=((Y-y[0])*(z[2]-z[0])-(y[2]-y[0])*(Z-z[0]))/d;c=((y[1]-y[0])*(Z-z[0])-(Y-y[0])*(z[1]-z[0]))/d;m=(b>=0)&(c>=0)&(b+c<=1)
            if not m.any():continue
            x=t[0,0]+b*(t[1,0]-t[0,0])+c*(t[2,0]-t[0,0]);i=np.clip(np.ceil((x-s.lo[0])/H_).astype(int),0,n[0]-1);jj,kk=np.nonzero(m);np.add.at(V,(i[m],jj+j0,kk+k0),1 if d<0 else -1)
        W=np.cumsum(V,0);den=W!=0;s.den=den;s.d=((edt(~den)-edt(den))*H_).astype('f4')
    def junta(s,o):
        q=Campo.__new__(Campo);q.lo=s.lo;q.den=s.den|o.den;q.d=((edt(~q.den)-edt(q.den))*H_).astype('f4');return q
    def __call__(s,P):return mc(s.d,((P-s.lo)/H_).T,order=1,mode='nearest')
class Mano:
    def __init__(s,sx,L):
        s.L=L;s.g=1 if L=='L' else -1;q=D[sx][L];s.pal=np.array(q['palma']);s.med=np.array(C[sx]['br'][L]['med']);s.med/=np.linalg.norm(s.med);s.dd=q['d'];s.mu=np.array(C[sx]['h']['wrist.'+L])
        P,N,w=cuerpo(sx);M=np.concatenate([puno(sx),np.eye(4)[None]]);m=np.linalg.inv(np.einsum('vb,bij->vij',w,M));P=np.einsum('vij,vj->vi',m[:,:3,:3],P)+m[:,:3,3];N=np.einsum('vij,vj->vi',m[:,:3,:3],N);N/=np.linalg.norm(N,axis=1,keepdims=True)
        k=(P[:,0]*s.g>0);P,N,w=P[k],N[k],w[k];o=0 if L=='L' else 15;w=np.c_[w[:,o:o+15],w[:,30]];_,u=np.unique(np.round(P*2e4).astype(int),axis=0,return_index=True);s.P,s.N,s.w=P[u],N[u],w[u]
        k=((s.P-s.mu)@s.med>.004);s.P,s.N,s.w=s.P[k],s.N[k],s.w[k];s.hu=s.w.argmax(1);s.ded=np.where(s.hu==15,-1,s.hu//3);x=np.cross(s.pal,s.med);s.ej=x
        # lado de la palma de cada hueso: para saber qué parte tiene que tocar
        s.pad=(s.N@s.pal>.45)
    def mats(s,a):
        o=[];k=0
        for i in range(5):
            ab=a[k]*s.g;k+=1;gi=0
            if i==0:gi=a[k]*s.g;k+=1
            for j in range(3):
                d=s.dd[i*3+j];R=rot(d['e'],a[k]);k+=1
                if j==0:R=rot(s.pal,ab)@R;R=rot(s.med,gi)@R if gi else R
                m=M4(R,d['h']) if j==0 else m@M4(R,d['h']);o.append(m)
        return np.array(o+[np.eye(4)])
    def pon(s,a,R,T,sel=None):
        M=s.mats(a);w=s.w if sel is None else s.w[sel];P=s.P if sel is None else s.P[sel];m=np.einsum('vb,bij->vij',w,M);return (np.einsum('vij,vj->vi',m[:,:3,:3],P)+m[:,:3,3]-s.mu)@R.T+T
IX=[0]+[5+4*i for i in range(4)]   # dónde empieza cada dedo en los 21 números
LIM={0:[(-.85,.7),(-.4,1.35),(-.2,.6),(-.15,.9),(-.1,1.2)]}
for i in range(1,5):LIM[i]=[(-.24,.24),(-.15,1.55),(0,1.75),(0,1.15)]
def gira(M,d,n):
    """gira la mano para que apunte a d con la palma hacia n"""
    d=np.array(d,float);d/=np.linalg.norm(d);n=np.array(n,float);n-=d*(n@d);n/=np.linalg.norm(n);p=M.pal-M.med*(M.pal@M.med);p/=np.linalg.norm(p);A=np.stack([d,np.cross(n,d),n],1);B=np.stack([M.med,np.cross(p,M.med),p],1);return A@B.T
def cierra(M,F,a,R,T,quien=(1,2,3,4),tol=.0012,paso=.09):
    """cierra cada dedo, coyuntura por coyuntura, hasta tocar"""
    a=np.array(a,float)
    for i in quien:
        k=IX[i];sel=np.where(M.ded==i)[0];hu=M.hu[sel]%3
        for j in range(3):
            lim=LIM[i][j+1][1];s2=sel[hu>=j]
            pa=paso;to=min(-tol,F(M.pon(a,R,T,s2)).min()-.0008)
            while pa>.02:
                b=a.copy();b[k+1+j]=min(lim,a[k+1+j]+pa)
                if j==0:b[k+2]=max(a[k+2],.28);b[k+3]=max(a[k+3],.15)
                if F(M.pon(b,R,T,s2)).min()<to or a[k+1+j]>=lim:pa/=2
                else:a=b
    return a
def toca(M,F,a,R,T,quien):
    """qué tan pegado queda cada hueso (0 = tocando) y cuánto se mete"""
    sel=np.isin(M.ded,quien);P=M.pon(a,R,T,sel);f=F(P);hu=M.hu[sel];c=sum(min(max(f[hu==h].min(),0),.02) for h in np.unique(hu));return c,np.maximum(-f-.001,0)
def dedo(M,F,a,R,T,i,meta=None,x0s=None,pesoM=1,hondo=.0015,pulg=np.array([.0,.3,.1,.25,.3]),junto=0):
    """busca las vueltas de un dedo para que toque (o llegue a una meta) sin atravesar"""
    k=IX[i];n=len(LIM[i]);sel=np.where(M.ded==i)[0];hu=M.hu[sel]%3;yema=(hu==2)&M.pad[sel];lo,hi=np.array(LIM[i]).T
    def E(x):
        b=a.copy();y=np.clip(x,lo,hi);b[k:k+n]=y;P=M.pon(b,R,T,sel);f=F(P);e=((x-y)**2).sum()*5+np.maximum(-f-hondo,0).sum()*6+(np.maximum(-f-hondo,0).max()*60)
        if meta is not None:
            c=P[yema].mean(0);e+=pesoM*40*np.linalg.norm(c-meta)+junto*(abs(f[hu==2].min())+.6*abs(f[hu==1].min()))
        else:
            for h in(1,2):e+=18*abs(f[(hu==h)].min())
        dist=(y-pulg)*np.array([3,1,1,1,1]) if i==0 else y-np.array([0,.5,.6,.35]);return e+.05*(dist**2).sum()+(.25*max(0,y[-1]-y[-2]*.9-.1) if i else 0)
    best=None
    for x0 in x0s:
        r=minimize(E,x0,method='Nelder-Mead',options=dict(maxiter=500,xatol=.004,fatol=1e-4,initial_simplex=np.array([x0]+[np.array(x0)+np.eye(n)[q]*.3 for q in range(n)])))
        if best is None or r.fun<best.fun:best=r
    a=a.copy();a[k:k+n]=np.clip(best.x,lo,hi);return a,best.fun
def envuelve(M,F,a,R,T,quien,guia=(0,.75,.8,.45),peso=.10):
    a=cierra(M,F,a,R,T,quien,paso=.05);g=np.array(guia,float)
    for i in quien:
        k=IX[i];sel=np.where(M.ded==i)[0];hu=M.hu[sel]%3;pd=M.pad[sel];lo,hi=np.array(LIM[i]).T;ab=BASE[k]
        def E(x):
            y=np.clip(x,lo,hi);b=a.copy();b[k:k+4]=y;f=F(M.pon(b,R,T,sel));pe=np.maximum(-f-.0015,0);e=((x-y)**2).sum()*5+pe.sum()*5+pe.max()*90
            for h,w in((0,6),(1,16),(2,22)):e+=w*min(.014,max(0,np.sort(f[(hu==h)&pd])[:6].mean()))
            return e+peso*((y[1:]-g[1:])**2).sum()+.8*(y[0]-ab)**2+.3*max(0,y[3]-y[2]*.85-.1)
        best=None
        for x0 in(a[k:k+4],np.r_[ab,g[1:]],np.r_[ab,g[1:]*1.15],np.array([ab,1.0,1.0,.6]),np.array([ab,.4,1.2,.7])):
            r=minimize(E,x0,method='Nelder-Mead',options=dict(maxiter=400,xatol=.004,fatol=1e-4,initial_simplex=np.array([x0]+[np.array(x0)+np.eye(4)[q]*(.08 if q==0 else .25) for q in range(4)])))
            if best is None or r.fun<best.fun:best=r
        a=a.copy();a[k:k+4]=np.clip(best.x,lo,hi);g=a[k:k+4].copy();peso=max(peso,.35)
    return a
BASE=np.array([.1,.3,.1,.2,.2, .03,.0,.25,.15, 0,.0,.25,.15, -.03,0,.25,.15, -.06,0,.25,.15])
def euler(v):return rot([1,0,0],v[0])@rot([0,1,0],v[1])@rot([0,0,1],v[2])
def busca(M,F,d,n,T0,fn,tam=.012):
    R0=gira(M,d,n)
    def E(x):R=euler(x[3:])@R0;return fn(R,np.array(T0)+x[:3])+.35*(x[3:]**2).sum()
    best=None
    for s in(1,-1):
        S=np.zeros((7,6));[S[i+1].__setitem__(i,(tam if i<3 else .18)*s) for i in range(6)];r=minimize(E,np.zeros(6),method='Nelder-Mead',options=dict(maxiter=170,initial_simplex=S,xatol=.0005,fatol=1e-3))
        if best is None or r.fun<best.fun:best=r
    return euler(best.x[3:])@R0,np.array(T0)+best.x[:3],best.fun
def hunde(M,F,R,T):
    sel=M.ded==-1;return np.maximum(-F(M.pon(BASE,R,T,sel))-.0015,0)
def derecha(M,F,I,E,k_):
    wb=np.array(I['web'])*E;em=np.array(I['emp'])*E;gt=np.array(I['gat'])*E;pal=np.where((M.ded==-1)&M.pad)[0];idx=np.array(M.dd[3]['h'])-M.mu
    # el hueco entre pulgar e índice
    we=np.where((M.ded==-1))[0];h1,h2=np.array(M.dd[1]['h']),np.array(M.dd[3]['h']);web=M.P[we][np.argmin(np.linalg.norm(M.P[we]-(h1*.5+h2*.5),axis=1))]-M.mu
    d0,n0=np.array([.22,-.28,1]),np.array([1,.05,-.25]);R0=gira(M,d0,n0);T0=em-R0@((M.P[pal]-M.mu).mean(0))+np.array([-.012,0,0])
    def fn(R,T):
        hu=hunde(M,F,R,T);e=hu.sum()*5+hu.max()*120
        fp=F(M.pon(BASE,R,T,pal));e+=22*np.sort(np.maximum(fp,0))[:len(fp)//2].mean()          # la palma pegada
        a=cierra(M,F,BASE,R,T,(2,3,4),paso=.18);c,h=toca(M,F,a,R,T,(2,3,4));e+=c*14+h.max()*60
        k=R@idx+T;e+=6*abs(k[1]-(gt[1]-.004))      # el nudillo del índice a la altura del gatillo
        return e+26*np.linalg.norm((R@web+T-wb)*[.6,1,1])
    R,T,f=busca(M,F,d0,n0,T0,fn);a=envuelve(M,F,BASE,R,T,(2,3,4));a,f1=dedo(M,F,a,R,T,0,None,[[0,.5,.1,.2,.2],[-.2,.9,.2,.4,.4],[.3,.2,.1,.5,.5]])
    g1,f2=dedo(M,F,a,R,T,1,gt+np.array([0,0,.007]),[[0,.3,.7,.3],[.1,.1,.9,.5],[0,.6,.4,.2]],2)
    # sin apuntar: el índice estirado por fuera del gatillo
    me=np.array([-.016,gt[1]+(.022 if k_=='pistola' else .020),gt[2]+.022]);g2,f3=dedo(M,F,a,R,T,1,me,[[0,.15,.2,.1],[.1,.0,.1,.1],[-.1,.3,.1,.1],[.2,.5,.3,.2],[-.2,.1,.5,.3]],.5,junto=40)
    print('   derecha',round(f,3),'pulgar',round(f1,3),'gatillo',round(f2,3),'afuera',round(f3,3));return R,T,g1,g2
def izquierda(M,F,I,E,corre=0):
    z=(I['apo']+corre)*E;col=F.den[:,:,int((z-F.lo[2])/H_)-6:int((z-F.lo[2])/H_)+6].any(2);xs,ys=np.nonzero(col);yb=F.lo[1]+ys.min()*H_;pal=np.where((M.ded==-1)&M.pad)[0]
    d0,n0=np.array([-.66,-.16,.73]),np.array([-.31,.95,0]);R0=gira(M,d0,n0);ce=(M.P[pal]-M.mu).mean(0);T0=np.array([.030,yb+.002,z])-R0@ce;nu=np.array(M.dd[6]['h'])-M.mu
    def fn(R,T):
        hu=hunde(M,F,R,T);e=hu.sum()*5+hu.max()*120;fp=F(M.pon(BASE,R,T,pal));e+=26*np.sort(np.maximum(fp,0))[:len(fp)//2].mean()
        a=cierra(M,F,BASE,R,T,(1,2,3,4),paso=.18);c,h=toca(M,F,a,R,T,(1,2,3,4));c_=R@ce+T;return e+c*9+h.max()*60+9*max(0,abs(c_[2]-z)-.01)+14*max(0,abs(c_[0]-.030)-.005)
    R,T,f=busca(M,F,d0,n0,T0,fn);a=envuelve(M,F,BASE,R,T,(1,2,3,4));a,f1=dedo(M,F,a,R,T,0,None,[[-.3,.1,.0,.1,.1],[-.3,.5,.0,.2,.2],[0,.0,.1,.1,.1]],pulg=np.array([-.35,.2,0,.15,.2]));print('   izquierda',round(f,3),'pulgar',round(f1,3));return R,T,a
def izq_pistola(M,F,I,E,Mr,Rr,Tr,ar):
    """la mano de apoyo de la pistola: tapa los dedos de la derecha por delante, con el pulgar hacia adelante"""
    em=np.array(I['emp'])*E;pal=np.where((M.ded==-1)&M.pad)[0];d0,n0=np.array([-.50,-.30,.80]),np.array([-1,.05,-.45]);R0=gira(M,d0,n0);ce=(M.P[pal]-M.mu).mean(0);T0=em+np.array([.022,.008,.010])-R0@ce
    def fn(R,T):
        hu=hunde(M,F,R,T);e=hu.sum()*5+hu.max()*120;fp=F(M.pon(BASE,R,T,pal));e+=22*np.sort(np.maximum(fp,0))[:len(fp)//2].mean()
        a=cierra(M,F,BASE,R,T,(1,2,3,4),paso=.18);c,h=toca(M,F,a,R,T,(1,2,3,4));c_=R@ce+T;return e+c*11+h.max()*60+6*max(0,abs(c_[1]-em[1]-.012)-.006)+8*max(0,em[2]+.026-c_[2])
    R,T,f=busca(M,F,d0,n0,T0,fn);a=envuelve(M,F,BASE,R,T,(1,2,3,4));a,f1=dedo(M,F,a,R,T,0,np.array([.030*E+.006,-.020*E,.070*E]),[[-.3,.1,.0,.1,.1],[-.4,.5,.0,.1,.1],[-.1,.3,.0,.1,.1],[-.4,0,.3,.3,.2]],.7,pulg=np.array([-.35,.2,0,.1,.1]),junto=12);print('   izquierda',round(f,3),'pulgar',round(f1,3));return R,T,a
def malla_mano(sx,M,a,R,T):
    """la mano derecha cerrada, como cosa dura, para que la otra se apoye en ella: bolitas en cada punto"""
    return M.pon(a,R,T)
def solo(arg):
    sx,k,v,E=arg;t=np.array(v).reshape(-1,3,3)*E;lo,hi=t.reshape(-1,3).min(0)-.06,t.reshape(-1,3).max(0)+.06;lo[0]=min(lo[0],-.10);hi[0]=max(hi[0],.10);F=Campo(t,lo,hi);print(sx,k,'arma lista',F.den.mean().round(4),flush=True)
    Mr,Ml=Mano(sx,'R'),Mano(sx,'L');I=INFO[k];R,T,g1,g2=derecha(Mr,F,I,E,k);o=dict(R=dict(p=T/E,d=R@Mr.med,n=R@Mr.pal,g=g1,s=g2))
    if k=='pistola':
        q=Campo.__new__(Campo);q.lo=F.lo;q.den=np.zeros_like(F.den)
        for a in(g1,):
            P=Mr.pon(a,R,T);nn=np.round((P-F.lo)/H_).astype(int);q.den[tuple(np.clip(nn,0,np.array(F.den.shape)-1).T)]=1
        from scipy.ndimage import binary_closing,binary_fill_holes
        q.den=binary_closing(q.den,iterations=4);q.den=np.stack([binary_fill_holes(x) for x in q.den]);F2=F.junta(q);R,T,a=izq_pistola(Ml,F2,I,E,Mr,R,T,g1)
    else:R,T,a=izquierda(Ml,F,I,E,-.07 if sx=='m' else 0)
    o['L']=dict(p=T/E,d=R@Ml.med,n=R@Ml.pal,g=a);return sx,k,{m:{c:[round(float(x),4) for x in y] for c,y in q.items()} for m,q in o.items()}
if __name__=='__main__':
    from multiprocessing import Pool
    A=saca();cu=sys.argv[1:] or list(A);J=json.loads(re.search(r'=(\{.*\});',open(SAL).read(),re.S).group(1)) if os.path.exists(SAL) else {'h':{},'m':{}}
    with Pool(2) as p:
        for sx,k,o in p.imap_unordered(solo,[(s,k,A[k]['v'],A[k]['E']) for k in cu for s in 'hm']):J[s_:=sx][k]=o
    open(SAL,'w').write('/* ===== 2c. CÓMO AGARRA CADA MANO CADA ARMA. Lo escribe fuente/ropa-y-armas/agarres.py; no se toca a mano =====\n   h: hombre, m: mujer. R derecha, L izquierda. p: la muñeca, d: hacia dónde apunta la mano, n: hacia dónde mira la palma, g: los dedos, s: los dedos sin apuntar */\nconst AGM='+json.dumps(J,separators=(',',':'))+';\n')
