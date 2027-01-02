"""Zapatos desde la lámina de tres vistas, con horma de pie de verdad (nada de cruzar siluetas, que sale una caja).
El largo, el empeine, la suela y el tacón salen de la vista de lado; el ancho, de la de frente; la planta es una horma."""
import numpy as np
from base import *
from traje_comun import son,red
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from scipy.sparse import coo_matrix,diags
from skimage.measure import marching_cubes
# horma: de talón (0) a punta (1), medio ancho y cuánto se corre hacia el dedo gordo
HT=[0,.008,.025,.055,.11,.20,.32,.45,.58,.70,.78,.86,.92,.96,.985,1];HW=[0,.24,.42,.56,.67,.73,.74,.77,.88,.98,1,.95,.82,.62,.38,0]
row=lambda y:416-(y-YC)*K
def orillas(hay,s_,y):  # orillas del pie en la vista de frente
    a,b=(262,400) if s_=='L' else (120,258);q=np.where(hay[min(y,831),a:b])[0];return (q[0]+a,q[-1]+a+1) if len(q)>3 else None
def hace(hay,FI,s_):
    x=1 if s_=='L' else -1;sue=FI.get('bota_y',FI.get('zapato',727));fi=FI.get('pie',{});h=.0024
    l0,l1=1055,1222;S_=hay[:,l0:l1];fin=np.where(S_[700:].any(1))[0][-1]+700
    R_=np.arange(sue,fin+1);izq=np.array([np.where(S_[y])[0][0]+l0 for y in R_]);der=np.array([np.where(S_[y])[0][-1]+l0+1 for y in R_])
    zf,zb=zl(izq),zl(der);base=np.median(zf[2:8]);ya=R_[np.where(zf>base+fi.get('quiebre',.026))[0][0]]  # donde la caña se vuelve empeine
    zt,zh=zf.max(),zb[R_>ya+8].min();La=zt-zh
    cols=np.arange(l0,l1);zc=zl(cols);ok=S_[700:].any(0);top=np.array([np.where(S_[sue:,i])[0][0]+sue if S_[sue:,i].any() else 9999 for i in range(len(cols))]);bot=np.array([np.where(S_[:,i])[0][-1]+1 if S_[sue:,i].any() else 0 for i in range(len(cols))]);o=np.argsort(zc);zc,top,bot,ok=zc[o],top[o],bot[o],(top<9999)[o]
    yT=gaussian_filter1d(ypx(np.maximum(top[ok],ya)),1.2);yB=ypx(bot[ok]);zo=zc[ok]
    fr_=[orillas(hay,s_,y) for y in R_];bu=[i for i,q in enumerate(fr_) if q];fr_=[fr_[i] if fr_[i] else fr_[min(bu,key=lambda j:abs(j-i))] for i in range(len(fr_))];X0=np.array([xf(q[0]) for q in fr_]);X1=np.array([xf(q[1]) for q in fr_]);aj=R_>fin-26;bx0,bx1=X0[aj].min(),X1[aj].max();W=(bx1-bx0)/2;cb=(bx0+bx1)/2;ca=np.median((X0+X1)[np.abs(R_-ya)<4])/2
    # el talón queda bajo el tobillo y la parte ancha donde la enseña el frente
    cen=lambda t:ca+(cb-ca)*np.clip((t-.12)/.63,-.1,1.12)-x*W*.16*np.clip((t-.72)/.28,0,1)**1.6
    wel=fi.get('vira',.004);W-=wel;n=fi.get('n',2.5);hs=fi.get('suela',12)/K
    gx=np.arange(min(bx0,ca-.07)-.02,max(bx1,ca+.07)+.02,h);gy=np.arange(ypx(fin)-.012,ypx(sue-9)+.012,h);gz=np.arange(zh-.02,zt+.02,h);X,Y,Z=np.meshgrid(gx,gy,gz,indexing='ij')
    t=(gz-zh)/La;w=np.interp(t,HT,HW)*W;w=gaussian_filter1d(w,1.0)*((t>0)&(t<1));c=cen(t);yt=np.interp(gz,zo,yT);yb=np.interp(gz,zo,yB);ys=ypx(fin)+hs+np.clip(yb-ypx(fin),0,.03)*fi.get('puntera',1)*(t>.6)
    dx=np.abs(X-c[None,None]);ww=np.maximum(w,1e-4)[None,None]
    H_=np.maximum(yt-ys,.004)[None,None];v=np.maximum(Y-ys[None,None],0)/H_;g=((dx/ww)**n+v**n)**(1/n)-1;up=g*np.minimum(ww,H_);up=np.maximum(up,(ys-.004)[None,None]-Y)
    so=np.maximum(dx-(w+wel*(w>.004))[None,None],np.maximum(Y-(ys+.001)[None,None],(yb[None,None]-Y)))
    smin=lambda a,b_,k:(lambda q:b_*(1-q)+a*q-k*q*(1-q))(np.clip(.5+.5*(b_-a)/k,0,1))
    # caña: óvalos por fila, sin pasar del empeine
    fq=np.minimum(zf,np.median(zf[np.abs(R_-ya)<2])+.010);a0=np.where(R_<=ya,X0,np.median(X0[np.abs(R_-ya)<4]));a1=np.where(R_<=ya,X1,np.median(X1[np.abs(R_-ya)<4]));sm=lambda q:gaussian_filter1d(q,1.5,mode='nearest')
    rr=row(Y);it=lambda q:np.interp(rr,R_[3:],sm(q)[3:]);A0,A1,ZF,ZB=it(a0),it(a1),it(fq),it(zb);aa=(A1-A0)/2;cc=(ZF-ZB)/2;l=(np.abs((X-(A0+A1)/2)/aa)**2.2+np.abs((Z-(ZF+ZB)/2)/cc)**2.2)**(1/2.2);ca_=(l-1)*np.minimum(aa,cc);ca_=np.maximum(ca_,np.maximum(ypx(fin-fi.get('suela',12)-6)-Y,Y-ypx(sue-9)))
    up=np.maximum(up,it(zb)-.0015-Z)  # el talón no se pasa de la silueta de lado
    V=smin(up,ca_,.014)
    for q in fi.get('correas',[]):V=np.where(np.abs(rr-(q[0]+q[1])/2)<(q[1]-q[0])/2,V-q[2],V)
    if fi.get('dedo'):  # zapato de dedo partido
        d=fi['dedo'];xg=c+(-x)*w*d;V=np.maximum(V,(.0035-np.abs(X-xg[None,None]))*np.where((t>.80)[None,None],1,-1)*1.0) if 0 else np.where((t>.78)[None,None],np.maximum(V,.0042-np.hypot(X-xg[None,None],(Y-(yt+.001)[None,None])*.45)),V)
    V=np.minimum(V,so);V=gaussian_filter(V.astype('f4'),.8);G,T,_,_=marching_cubes(V,0,spacing=(h,)*3,allow_degenerate=False);G=G+[gx[0],gy[0],gz[0]];T=T.astype('i4')
    from scipy.sparse.csgraph import connected_components
    _,cc_=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(G),)*2),False);q=np.bincount(cc_[T[:,0]]);T=T[cc_[T[:,0]]==q.argmax()]
    fn=np.cross(G[T[:,1]]-G[T[:,0]],G[T[:,2]]-G[T[:,0]])
    if (fn*(G[T].mean(1)-G.mean(0))).sum()<0:T=T[:,::-1].copy()
    def nor(P,T):
        f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);A=np.zeros_like(P);[np.add.at(A,T[:,e],f) for e in range(3)];return A/(np.linalg.norm(A,axis=1,keepdims=True)+1e-12)
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(G),)*2).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for i in range(5):G=G+.5*(A@G-G);G=G-.53*(A@G-G)
    N=nor(G,T);T1=red(G,N,T,fi.get('cerca',4200));T2=red(G,N,T1,fi.get('lejos',1500));us=np.unique(np.r_[T1.ravel(),T2.ravel()]);re_=np.full(len(G),-1);re_[us]=np.arange(len(us));P,N=G[us],N[us]
    # pintura. lado: la vista de lado tal cual. frente y espalda: fila por fila, de orilla a orilla
    yr=np.clip(row(P[:,1]),sue-9,fin-1.5);fila=np.round(yr).astype(int);lado=np.stack([np.clip(1415*F-(P[:,2]-.02)*K,izq.min()+1.5,der.max()-1.5),yr],1)
    i0=np.interp(yr,R_,izq)+1.5;i1=np.interp(yr,R_,der)-1.5;lado[:,0]=np.clip(lado[:,0],i0,i1)
    def orden(vista):
        ms=np.array([np.nan]*len(R_));mx=ms.copy();sel=N[:,2]>-.05 if vista=='f' else N[:,2]<.05
        for i,y in enumerate(R_):
            k=sel&(np.abs(yr-y)<1.6)
            if k.any():ms[i],mx[i]=P[k,0].min(),P[k,0].max()
        k=~np.isnan(ms);return np.interp(R_,R_[k],gaussian_filter1d(ms[k],1)),np.interp(R_,R_[k],gaussian_filter1d(mx[k],1))
    m0,m1=orden('f');E0=np.array([q[0] for q in fr_],float);E1=np.array([q[1] for q in fr_],float);u=(P[:,0]-np.interp(yr,R_,m0))/np.maximum(np.interp(yr,R_,m1)-np.interp(yr,R_,m0),.01);e0,e1=np.interp(yr,R_,E0)+2,np.interp(yr,R_,E1)-2;frente=np.stack([e0+np.clip(u,0,1)*(e1-e0),yr],1)
    a,b=(560,775) if s_=='L' else (777,1000);B_=[np.where(hay[y,a:b])[0] for y in R_];bo=np.array([[q[0]+a,q[-1]+a+1] if len(q)>3 else [np.nan]*2 for q in B_]);kb=~np.isnan(bo[:,0]);m0,m1=orden('e');u=(np.interp(yr,R_,m1)-P[:,0])/np.maximum(np.interp(yr,R_,m1)-np.interp(yr,R_,m0),.01);e0,e1=np.interp(yr,R_[kb],bo[kb,0])+2,np.interp(yr,R_[kb],bo[kb,1])-2;atras=np.stack([e0+np.clip(u,0,1)*(e1-e0),yr],1)
    nn=np.linalg.norm(N,axis=1);tp=(P[:,2]-zh)/La;m=son(fi.get('m0',.48),fi.get('m1',.64),np.abs(N[:,0])/nn)
    # la punta vista desde arriba casi no sale de frente (se estiraría en rayas): se pinta con la vista de lado, y el frente solo en la nariz del zapato
    if fi.get('punta','lado')=='lado':kt=son(.56,.70,tp);m=m*(1-kt)+(1-son(.50,.72,N[:,2]/nn))*kt
    lado[:,1]=np.maximum(lado[:,1],np.interp(P[:,2],zo,top[ok])+1.8)  # sin salirse por arriba del empeine
    m=np.where(N[:,1]<-.6,1,m)
    # parche de la punta: s a lo largo (del empeine a la nariz), b a lo ancho. Se pinta en pinta_punta
    par=None
    if fi.get('punta','lado')=='lado':
        ini=.52;cp=cen(tp);ta=np.linspace(.3,1,500);wa=np.interp(ta,HT,HW)*W;tl=np.array([ta[np.where(wa>=min(d_,W*.97))[0][-1]] for d_ in np.abs(P[:,0]-cp)]);t_=np.where(tp>ini,np.clip(1-(tl-tp)*(1-ini)/np.maximum(tl-ini,.1),0,1),tp)
        zz=np.linspace(0,1,600);al=np.maximum(np.interp(zh+zz*La,zo,yT),ypx(fin)+hs);al[-1]=ypx(fin)+hs;S=np.r_[0,np.cumsum(np.hypot(np.diff(zz)*La,np.diff(al)))];s0=np.interp(ini-.05,zz,S);ss=(np.interp(t_,zz,S)-s0)/(S[-1]-s0)
        pla=gaussian_filter1d(np.abs(np.gradient(al,S+np.arange(600)*1e-9)),9);b=(P[:,0]-cp)/(W*1.08);par=dict(s=ss,b=b,pla=(np.linspace(0,1,120),np.interp(np.linspace(0,1,120)*(S[-1]-s0)+s0,S,pla)),t=np.interp(np.linspace(0,1,120)*(S[-1]-s0)+s0,S,zz))
        F_=P[re_[T1]] if 0 else None;par['ok']=(tp>ini-.02)&(P[:,1]>ypx(fin)+hs-.003);m=son(fi.get('m0',.50),fi.get('m1',.66),np.abs(N[:,0])/nn);m=np.where(N[:,1]<-.6,1,m)
    par_=par
    print('zapato',s_,len(T1),len(T2),'tobillo',ya,'largo',round(La,3),'ancho',round(2*W,3))
    return dict(P=P,N=N,T1=re_[T1],T2=re_[T2],lado=lado,frente=frente,atras=atras,m=m,par=par_,suave=fi.get('suave',[9,26]),plano=fi.get('plano',[.55,.85]),cuero=(int(der[R_>ya+10].max()),int(fin)))

def pinta_punta(x,e3,q,x0,y0,an,al_):
    """pinta en x (lámina agrandada e3 veces) el parche de arriba de la punta: cerca del empeine y en la nariz es la vista de frente; lo plano lleva el mismo color con el cuero de la vista de lado"""
    from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
    p=q['par'];k=np.where(p['ok'])[0];pts=np.stack([p['s'][k],p['b'][k]],1);h,w=al_*e3,an*e3;S,B=np.meshgrid((np.arange(h)+.5)/h,((np.arange(w)+.5)/w-.5)*2,indexing='ij');Q=np.stack([S.ravel(),B.ravel()],1)
    M=LinearNDInterpolator(pts,q['frente'][k])(Q);n=np.isnan(M[:,0]);M[n]=NearestNDInterpolator(pts,q['frente'][k])(Q[n]);M=(M*e3).reshape(h,w,2).astype('f4');f=cv2.remap(x,M[...,0],M[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f4')
    lo=cv2.GaussianBlur(f,(0,0),sigmaX=q['suave'][0],sigmaY=q['suave'][1]);hx,fi_=q['cuero'];c=x[(fi_-44)*e3:(fi_-19)*e3,(hx-46)*e3:(hx-8)*e3].astype('f4');c=c-cv2.GaussianBlur(c,(0,0),5);am=float(np.clip(np.median(np.abs(c))*1.5,2,7));rg=np.random.default_rng(7)
    R=lambda a,b_:(lambda z:z/z.std())(cv2.GaussianBlur(rg.normal(size=(h,w)).astype('f4'),(0,0),sigmaX=a,sigmaY=b_));c=(R(1.3,1.3)*.55+R(3.2,2.4)*.6+R(9,7)*.7)[...,None]*am*np.array([1,.97,.92])  # grano de cuero, con la misma fuerza que el de la lámina
    sv=(np.arange(h)+.5)/h;pl=np.interp(sv,*p['pla']);t=np.interp(sv,p['pla'][0],p['t']);g=(1-son(q['plano'][0],q['plano'][1],pl))*son(.56,.68,t);g=cv2.GaussianBlur(g.astype('f4')[:,None],(1,0),sigmaX=.1,sigmaY=8).reshape(-1)[:,None,None]
    o=f*(1-g)+(lo+c*.9)*g;x[y0*e3:y0*e3+h,x0*e3:x0*e3+w]=o.clip(0,255).astype('u1')
