import pickle,base64,io,json,ctypes,os,re
import numpy as np
from PIL import Image
L=ctypes.CDLL('./qem.so');S=pickle.load(open('crudo.pkl','rb'));OUT='/home/claude/juego/pub/p/';os.makedirs(OUT,exist_ok=True)
g=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy()
def im(u):return Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')
def red(P,N,T,meta):
    _,inv,c=np.unique(np.round(P*20000).astype(int),axis=0,return_inverse=True,return_counts=True);lock=(c[inv.reshape(-1)]>1).astype('u1')
    # bordes fijos
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);k=np.sort(e,1);uq,ix,ct=np.unique(k,axis=0,return_inverse=True,return_counts=True);b=uq[ct==1];lock[b.reshape(-1)]=1
    t=T.astype('i4').copy();p=lambda a,q:a.ctypes.data_as(ctypes.POINTER(q));P=P.astype('f4');N=N.astype('f4')
    n=L.reduce(p(P,ctypes.c_float),p(N,ctypes.c_float),len(P),p(t,ctypes.c_int),len(t),int(meta),p(lock,ctypes.c_ubyte));return t[:n]
G=['root','abdomen','pecho','cuello','cabeza']+[x+'.'+s for s in 'LR' for x in('clav','brazo','ante','mano','muslo','pierna','pie')]
def grupo(n):
    s=n[-2:] if n[-2] == '.' else ''
    for a,b in(('spine05','abdomen'),('spine04','abdomen'),('spine0','pecho'),('neck','cuello'),('head','cabeza'),('eye','cabeza'),('clavicle','clav'),('upperarm','brazo'),('lowerarm','ante'),('wrist','mano'),('finger','mano'),('upperleg','muslo'),('lowerleg','pierna'),('foot','pie'),('root','root')):
        if n.startswith(a): return G.index(b+(s if b in('clav','brazo','ante','mano','muslo','pierna','pie') else ''))
    raise Exception(n)
CAB={'root':'root','abdomen':'spine05','pecho':'spine03','cuello':'neck01','cabeza':'head','clav':'clavicle','brazo':'upperarm01','ante':'lowerarm01','mano':'wrist','muslo':'upperleg01','pierna':'lowerleg01','pie':'foot'}
PAD={'root':None,'abdomen':'root','pecho':'abdomen','cuello':'pecho','cabeza':'cuello','clav':'pecho','brazo':'clav','ante':'brazo','mano':'ante','muslo':'root','pierna':'muslo','pie':'pierna'}
def malla(ms,mapa,frac,lod):
    V=[];H=[];LO=[];pa=[];base=0
    for m in ms:
        n=m['n'];P=g(m['P'],'f4').reshape(-1,3);N=g(m['N'],'f4').reshape(-1,3);U=g(m['U'],'f4').reshape(-1,2);I=g(m['I'],'u1').reshape(-1,4);W=g(m['W'],'u1').reshape(-1,4).astype('f4');T=g(m['T'],'u4').reshape(-1,3).astype('i4')
        N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        if m.get('capa'):
            c=g(m['capa'],'f4')[T].max(1);b=g(m['borde'],'f4')[T].max(1);print('   capas',np.unique(c,return_counts=True));T=T[(c<.5)&(b>=0)]
        r=m['rep'];U=U*[r[0],r[1]]+[r[2],r[3]]
        if r[4]:U[:,1]=1-U[:,1]
        w=np.zeros((len(P),len(G)),'f4')
        for e in range(4):np.add.at(w,(np.arange(len(P)),mapa[I[:,e]]),W[:,e])
        w/=np.maximum(w.sum(1,keepdims=True),1e-9);top=np.argsort(-w,axis=1)[:,:4];tw=np.take_along_axis(w,top,1);tw/=tw.sum(1,keepdims=True);q=np.round(tw*255).astype(int);q[:,0]+=255-q.sum(1)
        key='pelo' if n.startswith('pelo') else n
        T1=red(P,N,T,len(T)*frac.get(key,1)) if frac.get(key,1)<1 else T;T2=red(P,N,T1,lod.get(key,1e9)) if lod.get(key,1e9)<len(T1) else T1
        us=np.unique(T1);re_=np.full(len(P),-1);re_[us]=np.arange(len(us));T1=re_[T1];T2=re_[T2]
        z=np.zeros(len(us),dtype=[('p','<i2',4),('n','i1',4),('u','<i2',2),('i','u1',4),('w','u1',4)])
        z['p'][:,:3]=np.round(P[us]*20000);z['n'][:,:3]=np.round(N[us]*127);z['u']=np.round(np.clip(U[us],-1.99,1.99)*16384);z['i']=top[us];z['w']=q[us]
        V.append(z);pa.append([key,len(T1)*3,len(T2)*3]);H.append(T1+base);LO.append(T2+base);base+=len(us);print('  ',n,len(us),len(T),len(T1),len(T2),'uv',U[us].min(0).round(2),U[us].max(0).round(2))
    assert base<65536
    h=0;l=0;o=[]
    for k,a,b in pa:o.append([k,h,a,l,b]);h+=a;l+=b
    v=np.concatenate(V).tobytes();x=np.concatenate(H).reshape(-1).astype('<u2').tobytes()+np.concatenate(LO).reshape(-1).astype('<u2').tobytes()
    return dict(nv=base,ni=h+l,ini=h,p=o,d=base64.b64encode(v+x).decode())
def guarda(i,n,t,q=82,rgb=True):
    if rgb:i=i.convert('RGB')
    i=i.resize(t,Image.LANCZOS);i.save(OUT+n,quality=q,method=5,exact=not rgb);print('  ',n,os.path.getsize(OUT+n)//1024,'KB')
for s in 'hm':
    d=S[s];mapa=np.array([grupo(n) for n in d['nombres']]);print(s,len(G))
    def cab(n):
        b,_,q=n.partition('.');return CAB[b]+('.'+q if q else '')
    hs=[[round(v,5) for v in d['h'][cab(n)]] for n in G];pad=[(-1 if PAD[n.split('.')[0]] is None else G.index(PAD[n.split('.')[0]]+('.'+n.split('.')[1] if '.' in n and PAD[n.split('.')[0]] in('clav','brazo','ante','muslo','pierna') else ''))) for n in G]
    cu=[m for m in d['sal'] if not m['n'].startswith('pelo')];orden=['head','cuerpo','eyes','camisa','pants','zapatos','brow','lash'];cu.sort(key=lambda m:orden.index(m['n']))
    M=malla(cu,mapa,{'cuerpo':.6,'camisa':.5,'pants':.5,'zapatos':.25},{'head':1700,'cuerpo':1700,'camisa':2200,'pants':1700,'zapatos':900})
    pel={k:malla([x for x in v if x['n'].startswith('pelo')],mapa,{},{}) for k,v in d['pelos'].items()}
    suelo=min(float(g(m['P'],'f4').reshape(-1,3)[:,1].min()) for m in cu);J=dict(huesos=G,h=hs,pad=pad,br=d['br'],suelo=round(suelo,4),cuerpo=M,pelos=pel)
    open(OUT+f'{s}.js','w').write('(window.PERS=window.PERS||{}).'+s+'='+json.dumps(J,separators=(',',':'))+';\n');print(s,os.path.getsize(OUT+f'{s}.js')//1024,'KB suelo',suelo)
    for t,q in enumerate(d['tonos']):guarda(im(q['head']),f'{s}_cara{t}.webp',(1024,1536) if 0 else (832,1248),80);guarda(im(q['cuerpo']),f'{s}_piel{t}.webp',(768,768),78)
    for m in cu:
        if m['n'] in('eyes','brow','lash'):guarda(im(m['tex']),f"{s}_{m['n']}.webp",(256,256),85,m['n']=='eyes')
        if m['n']=='camisa':i=im(m['tex']);guarda(i,f'{s}_camu.webp',(1024,1024),80,False)
        if m['n']=='pants':guarda(im(m['tex']),f'{s}_pants.webp',(1024,1024),80,False)
        if m['n']=='zapatos':guarda(im(m['tex']),f'{s}_zapatos.webp',(1024,512),78,False)
    guarda(im(d['negra']),f'{s}_lisa.webp',(768,768),78,False)
    for k,v in d['pelos'].items():q=im(v[0]['tex']);R,_,_,A=q.split();guarda(Image.merge('RGBA',(R,R,R,A)),f'{s}_pelo_{k}.webp',(1024,1024),70,False)
