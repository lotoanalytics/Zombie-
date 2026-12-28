import numpy as np,ctypes,base64,json
L_=ctypes.CDLL('/home/claude/traer/qem.so')
def son(a,b,x):k=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return k*k*(3-2*k)
g_=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy()
def red(P,N,T,meta):
    _,inv,c=np.unique(np.round(P*20000).astype(int),axis=0,return_inverse=True,return_counts=True);lock=(c[inv.reshape(-1)]>1).astype('u1');e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);u,n=np.unique(e,axis=0,return_counts=True);lock[u[n==1].reshape(-1)]=1
    t=np.ascontiguousarray(T,'i4').copy();p=lambda a,q:a.ctypes.data_as(ctypes.POINTER(q));P=np.ascontiguousarray(P,'f4');N=np.ascontiguousarray(N,'f4');n=L_.reduce(p(P,ctypes.c_float),p(N,ctypes.c_float),len(P),p(t,ctypes.c_int),len(t),int(meta),p(lock,ctypes.c_ubyte));return t[:n]
GR=['root','abdomen','pecho','cuello','cabeza']+[x+'.'+s for s in 'LR' for x in('clav','brazo','ante','mano','muslo','pierna','pie')]
def grupo(n):
    s=n[-2:] if n[-2]=='.' else ''
    for a,b in(('spine05','abdomen'),('spine04','abdomen'),('spine0','pecho'),('neck','cuello'),('head','cabeza'),('eye','cabeza'),('root','root')):
        if n.startswith(a):return GR.index(b)
    for a,b in(('clavicle','clav'),('upperarm','brazo'),('lowerarm','ante'),('wrist','mano'),('finger','mano'),('upperleg','muslo'),('lowerleg','pierna'),('foot','pie')):
        if n.startswith(a):return GR.index(b+s)
    raise Exception(n)
def junta(W,nom):
    o=np.zeros((len(W),len(GR)))
    for i,n in enumerate(nom):o[:,grupo(n)]+=W[:,i]
    return o
def guarda_malla(ruta,clave,partes,extra):
    V=[];h=[];l=[];pa=[];b=0
    for q in partes:
        n=len(q['P']);z=np.zeros(n,dtype=[('p','<i2',4),('n','i1',4),('u','<i2',2),('i','u1',4),('w','u1',4),('v','<i2',2),('m','u1',4)]);w=q['W']/q['W'].sum(1,keepdims=True);t=np.argsort(-w,1)[:,:4];tw=np.take_along_axis(w,t,1);tw/=tw.sum(1,keepdims=True);k=np.round(tw*255).astype(int);k[:,0]+=255-k.sum(1)
        z['p'][:,:3]=np.round(q['P']*20000);z['n'][:,:3]=np.round(q['N']*127);z['u']=np.round(np.clip(q['U'],-1.9,1.9)*16384);z['v']=np.round(np.clip(q['V'],-1.9,1.9)*16384);z['i']=t;z['w']=k;z['m'][:,0]=np.round(q['M']*255)
        V.append(z);h.append(q['T1']+b);l.append(q['T2']+b);pa.append([q['n'],q['T1'].size,q['T2'].size]);b+=n;print('  ',q['n'],n,len(q['T1']),len(q['T2']))
    assert b<65536;o=[];i=j=0
    for n,a,c in pa:o.append([n,i,a,j,c]);i+=a;j+=c
    d=np.concatenate(V).tobytes()+np.concatenate(h).ravel().astype('<u2').tobytes()+np.concatenate(l).ravel().astype('<u2').tobytes();open(ruta,'w').write(f'(window.PERS=window.PERS||{{}}).{clave}='+json.dumps(dict(nv=b,ini=i,p=o,paso=32,d=base64.b64encode(d).decode(),**extra),separators=(',',':'))+';\n')
