"""Le pone los 30 huesos de los dedos a las mallas de publico/p. Las manos venían hechas con un puño a medio cerrar; aquí se abren
y cada punto queda amarrado a su dedo. Correr después de hacer ropa nueva con ropa.py (las que ya los tienen se dejan igual).
Huesos 19 a 33: mano izquierda; 34 a 48: derecha. Orden: pulgar 1,2,3, índice 1,2,3, medio, anular, meñique."""
import json,base64,pickle,os,numpy as np
from scipy.spatial import cKDTree
OUT='../../publico/p/';D=json.load(open('dedos.json'));C=pickle.load(open('cuerpo.pkl','rb'));g=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy()
def rot(e,a):
    e=np.array(e,float);e/=np.linalg.norm(e);K=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def M4(R,h):m=np.eye(4);m[:3,:3]=R;m[:3,3]=np.array(h)-R@np.array(h);return m
CUR=[.45,.95,1.05,1.1,1.15]
def puno(s):
    """matrices del puño con que se hicieron las mallas"""
    o=[]
    for L in 'LR':
        q=D[s][L];m=None
        for d in q['d']:
            c=CUR[d['i']-1]*([.6,.8,.8] if d['i']==1 else [1,1.15,.8])[d['k']-1];R=rot(d['e'],c)
            if d['k']==1:
                if d['i']>1:R=rot(q['palma'],d['fi']*min(1,CUR[d['i']-1]/1.1))@R
                m=M4(R,d['h'])
            else:m=m@M4(R,d['h'])
            o.append(m)
    return np.array(o)
def cuerpo(s):
    """puntos del cuerpo (con el puño puesto), y cuánto les toca de cada dedo"""
    d=C[s];P=np.concatenate([g(m['P'],'f4').reshape(-1,3) for m in d['sal']]);N=np.concatenate([g(m['N'],'f4').reshape(-1,3) for m in d['sal']]);I=np.concatenate([g(m['I'],'u1').reshape(-1,4) for m in d['sal']]);W=np.concatenate([g(m['W'],'u1').reshape(-1,4) for m in d['sal']]).astype(float)
    id_=np.full(len(d['nombres']),-1)
    for i,n in enumerate(d['nombres']):
        if n.startswith('finger'):id_[i]=(0 if n[-1]=='L' else 15)+(int(n[6])-1)*3+int(n[8])-1
        elif n.startswith('wrist'):id_[i]=30
    w=np.zeros((len(P),32));[np.add.at(w,(np.arange(len(P)),id_[I[:,e]]),W[:,e]) for e in range(4)];k=w[:,:31].sum(1)>0
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;v=w[:,:31]/np.maximum(w[:,:31].sum(1,keepdims=True),1e-9);return P[k],N[k],v[k]
def hace(f):
    s=f[0];r=OUT+f;t=open(r).read();i=t.index('=',t.index(')'))+1;cab,j=t[:i],json.loads(t[i:].rstrip().rstrip(';'));c=j.get('cuerpo',j)
    if c.get('dedos'):print(f,'ya tiene');return
    Z=c.get('paso',24);b=bytearray(base64.b64decode(c['d']));V=np.frombuffer(b,'u1',c['nv']*Z).reshape(-1,Z);P=V[:,:6].copy().view('<i2')/20000.;N=V[:,8:11].copy().view('i1')/127.;I=V[:,16:20].copy();W=V[:,20:24]/255.
    w=np.zeros((len(V),49));[np.add.at(w,(np.arange(len(V)),I[:,e].astype(int)),W[:,e]) for e in range(4)];ma=w[:,8]+w[:,15];k=np.where(ma>.004)[0]
    BP,BN,BW=cuerpo(s);e=.006;tr=cKDTree(np.c_[BP,BN*e]);N1=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9);dd,q=tr.query(np.c_[P[k],N1[k]*e],k=3);ww=1/(dd+1e-4)**2;ww/=ww.sum(1,keepdims=True);fw=(BW[q]*ww[...,None]).sum(1)
    M=np.concatenate([puno(s),np.eye(4)[None]]);m=np.einsum('vb,bij->vij',fw,M);im=np.linalg.inv(m);P0=np.einsum('vij,vj->vi',im[:,:3,:3],P[k])+im[:,:3,3];N0=np.einsum('vij,vj->vi',im[:,:3,:3],N1[k]);N0/=np.linalg.norm(N0,axis=1,keepdims=True)+1e-9
    w[k]=np.c_[np.where(np.isin(np.arange(19),[8,15]),0,1)*w[k,:19],fw[:,:30]*ma[k,None]];w[k,8]+=fw[:,30]*ma[k]*(P[k,0]>0);w[k,15]+=fw[:,30]*ma[k]*(P[k,0]<=0)
    top=np.argsort(-w[k],1)[:,:4];tw=np.take_along_axis(w[k],top,1);tw/=tw.sum(1,keepdims=True);qz=np.round(tw*255).astype(int);qz[:,0]+=255-qz.sum(1)
    X=np.frombuffer(b,'u1',c['nv']*Z).reshape(-1,Z);X[k,:6]=np.round(P0*20000).astype('<i2').view('u1').reshape(-1,6);X[k,8:11]=np.round(N0*127).astype('i1').view('u1').reshape(-1,3);X[k,16:20]=top;X[k,20:24]=qz
    # comprobación: con el puño puesto tiene que quedar donde estaba
    wf=np.zeros((len(k),49));np.put_along_axis(wf,top,qz/255.,1);MM=np.concatenate([np.repeat(np.eye(4)[None],19,0),puno(s)]);mm=np.einsum('vb,bij->vij',wf,MM);re=np.einsum('vij,vj->vi',mm[:,:3,:3],P0)+mm[:,:3,3];er=np.linalg.norm(re-P[k],axis=1)
    c['d']=base64.b64encode(bytes(b)).decode();c['dedos']=1
    if 'cuerpo' in j:j['dedos']={L:dict(palma=[round(v,5) for v in D[s][L]['palma']],d=[[[round(v,5) for v in d['h']],[round(v,5) for v in d['e']],round(d['fi'],4)] for d in D[s][L]['d']]) for L in 'LR'}
    open(r,'w').write(cab+json.dumps(j,separators=(',',':'))+';\n');print(f,len(k),'dist al cuerpo mm',(dd[:,0]*1000).mean().round(2),(dd[:,0]*1000).max().round(1),'error mm',(er*1000).mean().round(3),(er*1000).max().round(2))
if __name__=='__main__':
    for f in('h.js','m.js','h_comando.js','h_300.js','m_300.js','h_81.js','h_201.js','m_201.js','h_202.js','m_202.js'):hace(f)
