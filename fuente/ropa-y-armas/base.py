import pickle,base64,numpy as np,cv2,sys
from PIL import Image
sys.path.insert(0,'/home/claude/traer')
F=.8125;K=505*F;YC=.07546847459151407
g=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy()
def cuerpo(s='h'):
    d=pickle.load(open('/home/claude/trajes/cuerpo.pkl','rb'))[s];P=[];N=[];T=[];I=[];W=[];o=0;q={}
    for m in d['sal']:
        p=g(m['P'],'f4').reshape(-1,3);P.append(p);N.append(g(m['N'],'f4').reshape(-1,3));T.append(g(m['T'],'u4').reshape(-1,3).astype(int)+o);I.append(g(m['I'],'u1').reshape(-1,4));W.append(g(m['W'],'u1').reshape(-1,4)/255.);q[m['n']]=(o,o+len(p));o+=len(p)
    w=np.zeros((o,len(d['nombres'])));i=np.concatenate(I);ww=np.concatenate(W)
    for e in range(4):np.add.at(w,(np.arange(o),i[:,e]),ww[:,e])
    N=np.concatenate(N);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    return dict(P=np.concatenate(P).astype(float),N=N,T=np.concatenate(T),W=w/w.sum(1,keepdims=True),q=q,d=d,nom=d['nombres'])
# de metros a pixeles de la lamina de 1248x832
fr=lambda p:np.stack([260+p[...,0]*K,416-(p[...,1]-YC)*K],-1)
es=lambda p:np.stack([955*F-p[...,0]*K,416-(p[...,1]-YC)*K],-1)
la=lambda p:np.stack([1415*F-(p[...,2]-.02)*K,416-(p[...,1]-YC)*K],-1)
ypx=lambda y:YC+(416-np.asarray(y,float))/K
xf=lambda x:(np.asarray(x,float)-260)/K
xb=lambda x:(955*F-np.asarray(x,float))/K
zl=lambda x:.02+(1415*F-np.asarray(x,float))/K
def silueta(xy,T,S=4):
    m=np.zeros((832*S,1248*S),'u1')
    for t in np.round(xy[T]*S).astype(np.int32):cv2.fillConvexPoly(m,t,1)
    return m
