"""Busca caras encimadas (las que parpadean) en los vehículos ya hechos y, con 'arregla', sube la pieza chica unos milímetros.
Uso: python3 encimadas.py [arregla]"""
import json,base64,sys,os
import numpy as np
cr=lambda a,b:a[0]*b[1]-a[1]*b[0]
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico/p/')
AIRE=dict(barco=.05,grua=.021,heli=.012,avion=.015,jeep=.006)
def recorta(P,C):
    s=np.sign(cr(C[1]-C[0],C[2]-C[0])) or 1
    for e in range(3):
        a,b=C[e],C[(e+1)%3];f=[s*((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])) for p in P];o=[]
        for k in range(len(P)):
            m=(k+1)%len(P)
            if f[k]>=0:o.append(P[k])
            if (f[k]>=0)!=(f[m]>=0):o.append(P[k]+(P[m]-P[k])*(f[k]/(f[k]-f[m])))
        P=o
        if len(P)<3:return 0
    return abs(sum(cr(P[k]-P[0],P[k+1]-P[0]) for k in range(1,len(P)-1)))/2
def revisa(b,T,esc,aire,minA=.004):
    P=b[:,:3]/esc;t=P[T];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);A=np.linalg.norm(n,axis=1)/2;ok=A>.0015;n=n/np.maximum(A*2,1e-9)[:,None];_,co=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(P),)*2),False);ct=co[T[:,0]]
    mi,ma=t.min(1),t.max(1);I=np.where(ok)[0];out=[]
    for i in I:
        k=I[(I>i)];k=k[(mi[k]<ma[i]+aire).all(1)&(ma[k]>mi[i]-aire).all(1)];k=k[(ct[k]!=ct[i])|~np.isin(T[k],T[i]).any(1)]
        if not len(k):continue
        k=k[np.abs(n[k]@n[i])>.992]
        if not len(k):continue
        d=np.abs((t[k]-t[i][0])@n[i]).max(1);k=k[d<aire]
        if not len(k):continue
        ax=[q for q in range(3) if q!=np.abs(n[i]).argmax()]
        for j in k:
            a=recorta([q for q in t[i][:,ax]],t[j][:,ax])
            if a>minA:out.append((a,i,j,ct[i],ct[j],float(((t[j]-t[i][0])@n[i]).mean()),float(n[i]@n[j])))
    return out,ct,A,n,co
if __name__=='__main__':
    for nom in AIRE:
        s=open(D+nom+'.js').read();i=s.index('.'+nom+'=')+len(nom)+2;cab,fin=s[:i],s[i:].rstrip()[len(s[i:].rstrip().rstrip(';')):];J=json.loads(s[i:].rstrip().rstrip(';'));cam=0
        for k,o in J.items():
            if not(isinstance(o,dict) and 'v' in o):continue
            b=np.frombuffer(base64.b64decode(o['v']),'i2').reshape(-1,8).copy();T=np.frombuffer(base64.b64decode(o['i']),'u2').reshape(-1,3).astype(int)
            for v in range(8 if 'arregla' in sys.argv else 1):
                r,ct,A,n,co=revisa(b,T,J.get('esc',4500),AIRE[nom]*.92)
                if not v:print(nom,k,'encimadas',len(r),'m2',round(sum(q[0] for q in r),2),[(round(q[0],2),round(q[5],4),round(q[6],1),*(b[T[q[1]][0],:3]/J.get('esc',4500)).round(2)) for q in sorted(r,reverse=True)[:4]])
                if 'arregla' not in sys.argv or not r:break
                S=np.bincount(ct,A);mv={}
                for a,i,j,ci,cj,d,nn in r:  # se mueve la pieza chica, hacia afuera de su propia cara
                    q,f,g=(ci,i,-d) if S[ci]<S[cj] else (cj,j,d*np.sign(nn));mv.setdefault(q,[]).append((a,f,g))
                for q,l in mv.items():
                    f=max(l)[1];m=max(AIRE[nom]-g for a,_,g in l)if nom else 0;m=min(max(m,.0),AIRE[nom]*1.6);ve=np.where(co==q)[0]
                    plano=np.unique(T[[x[1] for x in l]]);N=n[f];b[plano,:3]=np.round(b[plano,:3]+N*m*J.get('esc',4500)).astype('i2')
                cam=1
            if 'arregla' in sys.argv:print('   quedan',len(revisa(b,T,J.get('esc',4500),AIRE[nom]*.5)[0]));o['v']=base64.b64encode(b.tobytes()).decode()
        if cam:open(D+nom+'.js','w').write(cab+json.dumps(J,separators=(',',':'))+(';' if s.rstrip().endswith(';') else ''))
