"""Lo que comparten los vehículos hechos con las láminas del dueño: agrandar sin que se vea borroso, tapar huecos y armar mallas."""
import os,json,base64
import numpy as np,cv2
from scipy import ndimage as nd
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
class Malla:
    def __init__(s,vista=None,neg=(0,0),met=(0,0)):s.t=[];s.g=0;s.vista=vista;s.neg=neg;s.met=met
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
            v=cara.get(n,'negro');s.pieza();s.quad(P,[v(p) if callable(v) else s.neg if v=='negro' else s.met if v=='metal' else s.vista(v,p) for p in P],h,k)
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
def espejo(M,i0):
    """lo mismo del otro lado"""
    g=M.g+1
    for P,U,q,k,ao in M.t[i0:]:M.t.append(([np.array([-P[0][0],*P[0][1:]]),np.array([-P[2][0],*P[2][1:]]),np.array([-P[1][0],*P[1][1:]])],[U[0],U[2],U[1]],q+10000,k,(ao[0],ao[2],ao[1])))
    M.g+=1
def guarda(nombre,partes,T,A,D,esc=8000):
    """partes: {nombre: Malla}. T pintura ya nítida, A brillo"""
    out={}
    for n,m in partes.items():
        L,I=m.saca();L=np.array(L);b=np.zeros(len(L),dtype=[('p','<i2',3),('k','u1'),('o','u1'),('n','i1',3),('_','u1'),('u','<u2',2)]);b['p']=np.round(L[:,:3]*esc/8000);b['n']=L[:,3:6];b['u']=L[:,6:8].clip(0,65535);b['k']=L[:,8];b['o']=L[:,9];assert len(L)<65536
        out[n]={'nv':len(L),'n':len(I),'v':base64.b64encode(b.tobytes()).decode(),'i':base64.b64encode(np.array(I,'<u2').tobytes()).decode()};print(n,len(L),'puntos',len(I)//3,'triángulos')
    out['esc']=esc;open(os.path.join(D,nombre+'.js'),'w').write('(window.VEHI=window.VEHI||{}).'+nombre+'='+json.dumps(out,separators=(',',':'))+';')
    img=np.dstack([T.clip(0,255)[...,::-1],A]).astype(np.uint8);cv2.imwrite(os.path.join(D,nombre+'.webp'),img,[cv2.IMWRITE_WEBP_QUALITY,93]);print(img.shape,os.path.getsize(os.path.join(D,nombre+'.webp'))//1024,'KB',os.path.getsize(os.path.join(D,nombre+'.js'))//1024,'KB')
    if os.environ.get('VER'):cv2.imwrite(os.environ['VER'],img[...,:3])
