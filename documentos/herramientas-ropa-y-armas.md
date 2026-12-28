# Herramientas de ropa y armas

Código para repetir el trabajo. Cómo se usa, en `claude/guia-personajes-ropa-y-armas.md`.

Orden: `ver.py` y `saca_cuerpo.py`, `bota.py`, `traje.py`, `empaca_traje.py`. Para las plantillas de armas: `posturas.py` y `plantilla_armas.py`. `bota.py` necesita una carpeta `dom/` con copias de `botas.py`, `bajos.py`, `molde.py`, `vuelo.py`, `malla.json`, `maniqui.json` y `moldes/` del dominó, y en `botas.py` cambiar `np.arange(.0, .16, .0005)` por `np.arange(.0, .20, .0005)`.

## ver.py

```python
import http.server,threading,functools,sys,time,json
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def abre(fn,w=700,h=1100):
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/domino-del-barrio-/publico'));threading.Thread(target=sv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        g=b.new_page(viewport={'width':w,'height':h});g.on('pageerror',lambda e:print('ERR',str(e)[:300]))
        g.add_init_script("window.__prueba=1");g.goto(f'http://localhost:{sv.server_port}/')
        g.wait_for_function('()=>!!window.__listo',timeout=120000);time.sleep(1);fn(g);b.close()
```

## base.py

```python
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
```

## saca_cuerpo.py

```python
import sys;sys.path.insert(0,'/home/claude/traer')
from ver import *
import base64
JS=r"""async ([s,pelo,todo])=>{
 Object.assign(Domino.AV,{sexo:s,camisa:11,jean:5,zapato:0,gorro:0,lentes:0,barba:0,cuerpo:0,tono:3,tinte:0,rostro:s==='m'?1:0,pelo});await Domino.aplicar();const p=Domino.yo,b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let r='';for(let i=0;i<u.length;i+=32768)r+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(r)};
 for(const n in p.b)p.b[n].quaternion.identity();const V=THREE.Vector3,Q=THREE.Quaternion,inv={};
 for(const n in p.b){p.b[n].scale.set(1,1,1)}
 // reposo: cada hueso en su sitio
 const nombres=Object.keys(p.b);for(const n of nombres){const o=p.b[n],pa=o.parent;o.position.copy(p.h[n]);if(pa.isBone){const k=nombres.find(q=>p.b[q]===pa);o.position.sub(p.h[k])}}
 const R0=p.g.rotation.clone(),P0=p.g.position.clone();p.g.rotation.set(0,0,0);p.g.position.set(0,0,0);p.g.updateMatrixWorld(true);
 // puño medio cerrado
 const cur=[.45,.95,1.05,1.1,1.15];for(const L of 'LR')for(const o of p.brazo[L].dedos){const c=cur[o.i-1]*(o.i===1?[.6,.8,.8]:[1,1.15,.8])[o.k-1];o.b.quaternion.setFromAxisAngle(o.e,c);if(o.k===1&&o.i>1)o.b.quaternion.premultiply(new Q().setFromAxisAngle(p.brazo[L].palma,o.fi*Math.min(1,cur[o.i-1]/1.1)))}
 p.g.updateMatrixWorld(true);const SM=p.esq.bones.map((b,i)=>new THREE.Matrix4().multiplyMatrices(b.matrixWorld,p.esq.boneInverses[i]));
 const lista=[];p.g.traverse(o=>{if(o.isSkinnedMesh&&o.visible&&o.material.visible)lista.push(o)});const sal=[];
 const foto=(im)=>{const c=document.createElement('canvas');c.width=im.width;c.height=im.height;c.getContext('2d').drawImage(im,0,0);return c.toDataURL('image/png')};
 for(const o of lista){const n=Object.keys(p.m).find(k=>p.m[k]===o)||'extra';if(!todo&&!(n.startsWith('pelo')||n==='extra'))continue;const g=o.geometry,a=g.attributes,P=Float32Array.from(a.position.array),N=Float32Array.from({length:a.normal.count*3},(_,i)=>a.normal.array[i]),nv=a.position.count;
  const mo=g.morphAttributes.position,inf=o.morphTargetInfluences;let ges=[];if(mo)mo.forEach((q,i)=>{const nm=q.name;const w=nm==='blink'&&p.rostros?.13*p.rostros.d.parpadeo[p.rostro||0]:0;ges.push([nm,w]);if(w)for(let j=0;j<P.length;j++)P[j]+=q.array[j]*w});
  const v=new V,t=new V,si=a.skinIndex.array,sw=a.skinWeight.array,D=/wrist|finger/;
  for(let i=0;i<nv;i++){let to=0,fi=0;for(let e=0;e<4;e++){to+=sw[i*4+e];if(sw[i*4+e]&&nombres[si[i*4+e]].startsWith('finger'))fi=1}if(!fi)continue;v.set(0,0,0);const nn=new V;for(let e=0;e<4;e++){const w=sw[i*4+e]/to;if(!w)continue;t.fromArray(P,i*3).applyMatrix4(SM[si[i*4+e]]);v.addScaledVector(t,w);t.fromArray(N,i*3).transformDirection(SM[si[i*4+e]]);nn.addScaledVector(t,w)}v.toArray(P,i*3);nn.normalize().toArray(N,i*3)}
  const M=o.material,m=M.map,ti=[];sal.push({capa:a.capa?b64(Float32Array.from(a.capa.array)):null,borde:a.borde?b64(Float32Array.from(a.borde.array)):null,n,mk:M.type,nv,P:b64(P),N:b64(Float32Array.from(N)),U:b64(Float32Array.from({length:nv*2},(_,i)=>a.uv.normalized?a.uv.array[i]/65535:a.uv.array[i])),I:b64(Uint8Array.from(si)),W:b64(Uint8Array.from(sw)),T:b64(Uint32Array.from(g.index.array)),col:M.color.toArray(),em:M.emissive.toArray(),emap:!!M.emissiveMap,at:M.alphaTest,tr:M.transparent,side:M.side,rep:m?[m.repeat.x,m.repeat.y,m.offset.x,m.offset.y,m.flipY?1:0]:null,ges,tex:m?foto(m.image):null})}
 const br={};for(const L of 'LR'){const B=p.brazo[L];br[L]={u0:B.u0.toArray(),f0:B.f0.toArray(),n0:B.n0.toArray(),med:B.med.toArray(),palma:B.palma.toArray()}}
 const h={};for(const n of nombres)h[n]=p.h[n].toArray();return{nombres,h,br,sal,pads:nombres.map(n=>{const pa=p.b[n].parent;return pa.isBone?nombres.findIndex(k=>p.b[k]===pa):-1})}}"""
TONO=r"""async ([s,t,pelo])=>{Object.assign(Domino.AV,{sexo:s,tono:t,pelo});await Domino.aplicar();const o={};for(const n of['head','cuerpo']){o[n]=Domino.yo.m[n].material.map.image.toDataURL('image/png')}return o}"""
EXTRA=r"""async ([s,c])=>{Object.assign(Domino.AV,{sexo:s,camisa:c});await Domino.aplicar();const i=Domino.yo.m.camisa.material.map.image;return i.toDataURL('image/png')}"""
PELO={'h':['short02','short04','culturalibre_hair_02'],'m':['bob02','elvs_double_mh_braid','culturalibre_hair_01','rehmanpolanski_hair_bun_brown']}
import pickle
def f(g):
    g.fill('#nombre','Prueba',timeout=3000);g.evaluate("document.getElementById('listo').click()");time.sleep(1);S={}
    J2=JS.replace("const lista=[]","{const o=p.m.cuerpo,u=o.userData;o.geometry.attributes.position.array.set(u.base);o.geometry.setIndex(new THREE.BufferAttribute(Uint32Array.from(u.todo),1))}const lista=[]").replace("sal.push({","sal.push({bra:a.bra?b64(Float32Array.from({length:nv},(_,i)=>a.bra.getX(i))):null,")
    assert J2!=JS
    for s in 'hm':
        d=g.evaluate(J2,[s,PELO[s][0],True]);d['sal']=[{k:v for k,v in x.items() if k!='tex'} for x in d['sal'] if x['n'] in('cuerpo','head')];S[s]=d;print(s,[(x['n'],x['nv'],len(x['T'])) for x in d['sal']])
    pickle.dump(S,open('/home/claude/trajes/cuerpo.pkl','wb'))
abre(f)
```

## qem.c

```c
#include <stdlib.h>
#include <math.h>
#include <string.h>
// colapsa aristas u->v sin mover puntos. T: indices, devuelve nuevo numero de triangulos
typedef struct{double q[10];}Q;
static double ev(const Q*a,const Q*b,const float*p){double q[10];for(int i=0;i<10;i++)q[i]=a->q[i]+b->q[i];double x=p[0],y=p[1],z=p[2];return q[0]*x*x+2*q[1]*x*y+2*q[2]*x*z+2*q[3]*x+q[4]*y*y+2*q[5]*y*z+2*q[6]*y+q[7]*z*z+2*q[8]*z+q[9];}
static void nor(const float*P,int a,int b,int c,double*n){double u[3],v[3];for(int i=0;i<3;i++){u[i]=P[b*3+i]-P[a*3+i];v[i]=P[c*3+i]-P[a*3+i];}n[0]=u[1]*v[2]-u[2]*v[1];n[1]=u[2]*v[0]-u[0]*v[2];n[2]=u[0]*v[1]-u[1]*v[0];}
typedef struct{double c;int u,v;}E;static int cmp(const void*a,const void*b){double x=((E*)a)->c,y=((E*)b)->c;return x<y?-1:x>y;}
int reduce(const float*P,const float*N,int nv,int*T,int nt,int meta,const unsigned char*lockIn){
 Q*q=calloc(nv,sizeof(Q));for(int t=0;t<nt;t++){int*a=T+t*3;double n[3];nor(P,a[0],a[1],a[2],n);double l=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]);if(l<1e-14)continue;double w=l;for(int i=0;i<3;i++)n[i]/=l;double d=-(n[0]*P[a[0]*3]+n[1]*P[a[0]*3+1]+n[2]*P[a[0]*3+2]);double k[10]={n[0]*n[0],n[0]*n[1],n[0]*n[2],n[0]*d,n[1]*n[1],n[1]*n[2],n[1]*d,n[2]*n[2],n[2]*d,d*d};for(int j=0;j<3;j++)for(int i=0;i<10;i++)q[a[j]].q[i]+=k[i]*w;}
 int*st=malloc((nv+1)*sizeof(int)),*ad=malloc(nt*3*sizeof(int));char*to=malloc(nv);E*e=malloc(nt*6*sizeof(E));
 for(int pas=0;pas<60&&nt>meta;pas++){memset(st,0,(nv+1)*sizeof(int));for(int i=0;i<nt*3;i++)st[T[i]+1]++;for(int i=0;i<nv;i++)st[i+1]+=st[i];int*c=malloc(nv*sizeof(int));memcpy(c,st,nv*sizeof(int));for(int i=0;i<nt*3;i++)ad[c[T[i]]++]=i/3;free(c);
  int ne=0;for(int t=0;t<nt;t++)for(int j=0;j<6;j++){int u=T[t*3+j%3],v=T[t*3+(j<3?(j+1)%3:(j+2)%3)];if(lockIn[u])continue;double d=0,nn=0;for(int i=0;i<3;i++){double x=P[u*3+i]-P[v*3+i];d+=x*x;nn+=N[u*3+i]*N[v*3+i];}e[ne].c=ev(&q[u],&q[v],P+v*3)+d*d*.02+(1-nn)*d*.02;e[ne].u=u;e[ne++].v=v;}
  qsort(e,ne,sizeof(E),cmp);memset(to,0,nv);int hechos=0,quiero=(nt-meta)/2+1;if(quiero>nt/6)quiero=nt/6+1;
  for(int k=0;k<ne&&hechos<quiero;k++){int u=e[k].u,v=e[k].v;if(to[u]||to[v])continue;int ok=1,comp=0;
   for(int i=st[u];i<st[u+1]&&ok;i++){int*a=T+ad[i]*3;if(a[0]==v||a[1]==v||a[2]==v){comp++;continue;}double n0[3],n1[3];nor(P,a[0],a[1],a[2],n0);nor(P,a[0]==u?v:a[0],a[1]==u?v:a[1],a[2]==u?v:a[2],n1);double d=n0[0]*n1[0]+n0[1]*n1[1]+n0[2]*n1[2],l=sqrt((n0[0]*n0[0]+n0[1]*n0[1]+n0[2]*n0[2])*(n1[0]*n1[0]+n1[1]*n1[1]+n1[2]*n1[2]));if(d<.35*l||l<1e-16)ok=0;}
   if(!ok||comp!=2)continue;for(int i=st[u];i<st[u+1];i++){int*a=T+ad[i]*3;for(int j=0;j<3;j++)to[a[j]]=1;}for(int i=st[v];i<st[v+1];i++){int*a=T+ad[i]*3;for(int j=0;j<3;j++)to[a[j]]=1;}
   for(int i=st[u];i<st[u+1];i++){int*a=T+ad[i]*3;for(int j=0;j<3;j++)if(a[j]==u)a[j]=v;}for(int i=0;i<10;i++)q[v].q[i]+=q[u].q[i];hechos++;}
  int m=0;for(int t=0;t<nt;t++){int*a=T+t*3;if(a[0]==a[1]||a[1]==a[2]||a[0]==a[2])continue;memmove(T+m*3,a,12);m++;}nt=m;if(!hechos)break;}
 free(q);free(st);free(ad);free(to);free(e);return nt;}
```

## traje_comun.py

```python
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
```

## tela.py

```python
import sys,numpy as np
sys.path.insert(0,'/home/claude/trajes')
import base
SX='h';_b=base.cuerpo('h');K_={k:i for i,k in enumerate(_b['nom'])}
class B:pass
B.V=_b['P'];B.W=_b['W'];B.R={'cuerpo-':np.zeros_like(B.V),'cuerpo+':np.zeros_like(B.V)};B.bra=B.W[:,[i for k,i in K_.items() if k.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1);B.T=_b['T'];B.N=_b['N']
cuerpo=lambda:B
```

## pies.py

```python
CANA=None;HM=1;H=1
```

## bota.py

```python
import sys;sys.path.insert(0,'dom')
import numpy as np,json
from PIL import Image
import botas
e=lambda q:[[round(v*.8125,2) for v in p] for p in q]
AJ={'bota':{'vira':e([(140,350),(152,362),(175,374),(200,381),(250,386),(300,388),(350,385),(400,379),(440,368),(480,362),(520,363),(560,361),(600,357),(640,353),(662,350)]),
'piso':e([(140,397),(165,405),(200,413),(250,421),(300,428),(350,428),(385,424),(405,420),(414,412),(450,409),(480,410),(496,410),(497.5,428),(560,428),(610,426),(640,416),(667,402)]),
'boca':e([(461,84),(475,88),(490,96),(500,106),(520,111),(545,115),(570,119),(585,125),(600,133),(620,143),(640,153)]),
'punta':150*.8125,'punta_y':345*.8125,'talon_y':[156*.8125,345*.8125],'cana':440*.8125,'tacon':497*.8125,'talon':[699,488,609],'cana_y':560,'forro':(58,46,33),
'oreja':[537,566,557,602],'tira':e([(631,190),(633,170),(637,150),(645,139),(653,135),(660,140),(661,150),(655,163),(646,175),(637,185),(631,192)])}}
if __name__=='__main__':
    im=np.array(Image.open('botas.jpg').convert('RGB'));P,N,T,L,U,tex,_=botas.hace(im,AJ);np.savez('bota.npz',P=P,N=N,T=T,W=L[1],U=U);Image.fromarray(tex).save('bota.png');json.dump(AJ,open('bota_ajustes.json','w'));print(tex.shape,P.min(0),P.max(0))
    from ve import ve;s=P[:,0]>0;t=T[s[T].all(1)];uv=U[t].mean(1);h,w=tex.shape[:2];C=tex[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)][:,::-1].astype(float)*1.25
    ve(P-[P[s][:,0].mean(),0,0],t,[-1.4,-.6,0,2.2,3.14],'/tmp/v.png',C,e=2400,alto=620,inc=.3,cy=-.76)
```

## traje.py

```python
"""Traje militar completo: tela + equipo con volumen, a partir de la lámina de tres vistas."""
from base import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,distance_transform_edt as edt,gaussian_filter1d
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
from skimage.measure import marching_cubes
import ctypes,sys
def son(a,b,x):k=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return k*k*(3-2*k)
B=cuerpo();P,N,T,W=B['P'],B['N'],B['T'],B['W'];nom=B['nom'];gr=lambda *a:W[:,[i for i,n in enumerate(nom) if n.startswith(a)]].sum(1)
bra=gr('upperarm','lowerarm','wrist','finger');mano=gr('wrist','finger');pie=gr('foot')
im=np.array(Image.open('traje.jpg').convert('RGB')).astype('f4');r,gg,b=im[...,0],im[...,1],im[...,2]
verde=(gg-np.maximum(r,b)>28);fuc=(np.minimum(r,b)-gg>40);hay=~verde&~fuc
hay=cv2.morphologyEx(hay.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'))>0
n_,l_,st,_=cv2.connectedComponentsWithStats(hay.astype('u1'));hay=np.isin(l_,[i for i in range(1,n_) if st[i,4]>400])
tela=hay.copy()
# el equipo que cuelga no cuenta para la medida de la tela
tela[405:520,135:167]=0;tela[405:520,869:905]=0;tela[330:455,160:186]&=False;tela[330:455,848:872]&=False
# 1. cuánto se separa la tela: se camina desde la orilla del cuerpo hasta la orilla de la prenda
off=np.full(len(P),np.nan)
def camina(m,xy,n2):
    d=np.arange(0,42,.25);q=xy[None]+n2[None]*d[:,None];x=np.round(q).astype(int);ok=m[np.clip(x[:,1],0,831),np.clip(x[:,0],0,1247)];
    if not ok[:8].any():return np.nan
    k=np.where(ok)[0];j=np.where(~ok[k[0]:])[0];return d[k[0]+j[0]]/K if len(j) else np.nan
S=4
for f,eje,sg,sel in((fr,0,1,np.ones(len(P),bool)),(es,0,-1,np.ones(len(P),bool)),(la,2,-1,bra<.5)):
    xy=f(P);sil=silueta(xy,T[sel[T].all(1)],S);dn=cv2.distanceTransform(sil,cv2.DIST_L2,5)/S
    n2=np.stack([N[:,eje]*sg,-N[:,1]],1);pro=np.linalg.norm(n2,axis=1);xi=np.clip(np.round(xy*S).astype(int),0,[1248*S-1,832*S-1]);cand=np.where(sel&(pro>.9)&(dn[xi[:,1],xi[:,0]]<1.6))[0]
    for i in cand:
        y=xy[i,1];x=xy[i,0]
        if f is not la and bra[i]<.5 and 250<y<332:continue      # ahí manda el equipo
        if f is la and (y<332 or 395<y<470 and False):continue
        if y>697:continue
        v=camina(tela,xy[i],n2[i]/pro[i])
        if not np.isnan(v) and v<.095:off[i]=v if np.isnan(off[i]) else (off[i]+v)/2
tor=(bra<.5)&(P[:,1]>ypx(332))
off[tor&np.isnan(off)&(np.arange(len(P))%5==0)]=.010
print('medidos',int((~np.isnan(off)).sum()),'media',np.nanmean(off).round(4))
_,rep=np.unique(np.round(P*1e4).astype(int),axis=0,return_inverse=True);rep=rep.reshape(-1);nr=rep.max()+1
e=np.unique(np.sort(np.concatenate([rep[T[:,[0,1]]],rep[T[:,[1,2]]],rep[T[:,[2,0]]]]),1),axis=0);A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(nr,nr)).tocsr();Lp=diags(np.asarray(A.sum(1)).ravel()+1e-6)-A
o=np.zeros(nr);c=np.zeros(nr);k=~np.isnan(off);np.add.at(o,rep[k],off[k]);np.add.at(c,rep[k],1);w=c*.5
off=np.maximum(spsolve((Lp+diags(w)).tocsc(),w*(o/np.maximum(c,1)))[rep],.006)
# 2. el espacio en cuadritos de 4.5 mm
H=.0045;gx,gy,gz=np.arange(-.60,.6001,H),np.arange(ypx(727),.80,H),np.arange(-.215,.30,H);X,Y,Z=np.meshgrid(gx,gy,gz,indexing='ij');sh=X.shape;Q=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1);print('cuadros',sh)
# cuerpo más denso para que la distancia salga fina
mi=(P[T].mean(1));Pd=np.concatenate([P,mi]);nm=N[T].mean(1);Nd=np.concatenate([N,nm/np.linalg.norm(nm,axis=1,keepdims=True)]);od=np.concatenate([off,off[T].mean(1)]);bd=np.concatenate([bra,bra[T].mean(1)]);md=np.concatenate([mano,mano[T].mean(1)])
tr=cKDTree(Pd);d,j=tr.query(Q,k=4,workers=-1,distance_upper_bound=.14);far=~np.isfinite(d[:,0]);j[~np.isfinite(d)]=0;w=np.where(np.isfinite(d),1/(d+.002)**2,0);w/=w.sum(1,keepdims=True)+1e-12
cb=(Pd[j]*w[...,None]).sum(1);cn=(Nd[j]*w[...,None]).sum(1);cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-9;s=((Q-cb)*cn).sum(1);sd=np.sign(s)*np.maximum(np.abs(s),d[:,0]*.97);sd[far]=.14
oq=(od[j]*w).sum(1);bq=(bd[j]*w).sum(1)
db=gaussian_filter(sd.reshape(sh),1.4);oq=gaussian_filter(oq.reshape(sh),1.5);bq=bq.reshape(sh);dT=np.minimum(db,gaussian_filter(db,4)+.003)-oq
smin=lambda a,b_,k=.006:(lambda h:b_*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b_-a)/k,0,1))
smax=lambda a,b_,k=.004:-smin(-a,-b_,k)
# puño, cuello y ruedo: planos de corte
cuello=lambda:Y-(ypx(150)+(ypx(133)-ypx(150))*np.clip((zl(1122)-Z)/(zl(1122)-zl(1165)),-.3,1.3))
dT=smax(dT,cuello(),.002)
J_=B['d']['h']
for sg,L_ in((1,'L'),(-1,'R')):
    co,mu=np.array(J_['lowerarm01.'+L_]),np.array(J_['wrist.'+L_]);u=(mu-co)/np.linalg.norm(mu-co);c_=mu-u*.004;dT=np.where((X*sg>.25)&(Y>ypx(400)),smax(dT,(X-c_[0])*u[0]+(Y-c_[1])*u[1]+(Z-c_[2])*u[2],.002),dT)
# el ruedo baja hasta tapar la boca de la bota, y ahí la tela le da la vuelta por fuera
bt=np.load('bota.npz')['P'];bt=bt[(bt[:,1]>ypx(745))];q_=cKDTree(bt);cerca=(Y<ypx(680));pp=np.stack([X[cerca],np.clip(Y[cerca],None,bt[:,1].max()-.004),Z[cerca]],1);d_,_=q_.query(pp,workers=-1,distance_upper_bound=.05);r_=np.full(sh,.05);r_[cerca]=np.minimum(d_,.05);dT=np.where(cerca,smin(dT,r_-.013,.012),dT)
dT=smax(dT,ypx(722)-Y,.003)
to=(np.abs(X)<.235)&(bq<.5)
dtor=np.where(to,dT,.2)
def sd2(pol,vista,red=0):
    """distancia con signo (m) a un dibujo hecho sobre la lámina"""
    m=np.zeros((832*3,1248*3),'u1')
    for q in pol:cv2.fillPoly(m,[np.round(np.array(q,float)*3).astype(np.int32)],1)
    if red:e_=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(red*3)+1,)*2);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,e_)
    D=(edt(m==0)-edt(m>0))/3/K;q=(X,Y,Z);u=260+X*K if vista=='f' else 955*F-X*K if vista=='e' else 1415*F-(Z-.02)*K;v=416-(Y-YC)*K
    from scipy.ndimage import map_coordinates
    return map_coordinates(D.astype('f4'),[np.clip(v*3,0,2495).astype('f4'),np.clip(u*3,0,3743).astype('f4')],order=1)
esp=lambda q,c=520:[(c-x,y) for x,y in q]
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
EQ=[];
def pon(d,k=.005):EQ.append((d,k))
def lamina(pol,v,h,z,red=2,base=None):pon(smax(smax((db if base is None else base)-h,sd2(pol,v,red),.007),z,.006))
fz,bz=-Z-.0,Z-.0
hueco=gaussian_filter(db,5)      # el chaleco no se mete en cada músculo
hueco=np.minimum(db,hueco+.004)
PL=[[(224,187),(294,187),(306,200),(316,222),(317,262),(315,331),(205,331),(203,262),(204,222),(214,202)]]
lamina(PL,'f',.030,.03-Z,3,hueco)
PB=[[(730,196),(822,196),(832,222),(832,326),(721,326),(720,222)]];lamina(PB,'e',.028,Z-.0,3,hueco)
ti=[(203,158),(222,152),(234,188),(228,202),(211,202)];lamina([ti,esp(ti)],'f',.023,.03-Z,1)
te=[(716,160),(738,151),(754,186),(748,202),(728,202)];lamina([te,esp(te,2*955*F)],'e',.023,Z-.045,1)
# faja de la cintura
faja=smax(np.abs(Y-ypx(292))-(ypx(261)-ypx(323))/2,np.where(np.abs(X)<.215,hueco-.024,.2),.006);faja=np.where(bq<.5,faja,.2);pon(faja)
def caja(x0,x1,y0,y1,z0,z1,rd=.008):
    c=lambda v,a,b_:np.abs(v-(a+b_)/2)-abs(b_-a)/2+rd;q=[c(X,x0,x1),c(Y,y0,y1),c(Z,z0,z1)];return np.sqrt(sum(np.maximum(v,0)**2 for v in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-rd
# cargadores del frente (con sus cargadores asomados), y el bolsillo de arriba
for x0,x1 in((210,241),(245,276),(279,310)):pon(caja(xf(x0),xf(x1),ypx(326),ypx(271),.12,zl(1054),.010),.003);pon(caja(xf(x0+2),xf(x1-3),ypx(280),ypx(252.5),.12,zl(1058),.006),.002)
zi=np.interp(Y,[ypx(243),ypx(201)],[zl(1065),zl(1077)]);pon(smax(caja(xf(270.5),xf(289.5),ypx(243.5),ypx(201),.1,.3,.006),Z-zi,.006),.003)
for g_ in(1,-1):
    pon(caja(g_*xf(316),g_*xf(345.5),ypx(328),ypx(265),zl(1108),zl(1077),.010),.003);pon(caja(g_*.13,g_*xf(337),ypx(320),ypx(269),zl(1135),zl(1110),.007),.003)
# mochila: cuerpo y dos bolsillos
def saco(x0,x1,y0,y1,z0,z1,rx,rz):
    m=[[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]];return smax(sd2(m,'e',rx),smax(z1-Z,Z-z0,.004),rz)
pon(saco(736,817,181,329,-.02,zl(1222),17,.016),.004);pon(saco(737,816,183,241.5,-.06,zl(1231.5),15,.018),.003);pon(saco(734,819,243,328.5,-.06,zl(1237),11,.020),.003)
asa=[[(756,183),(758,175),(766,171),(786,171),(794,175),(796,183)]];pon(smax(sd2(asa,'e',0),np.abs(Z-zl(1205))-.010,.004),.003)
# cinturón
cint=np.where((np.abs(X)<.24)&(bq<.5),smax(np.abs(Y-ypx(356))-(ypx(346)-ypx(367))/2,dT-.006,.004),.2);pon(cint,.003)
# rodilleras
rd=[(178,552),(201,552),(211,574),(209,598),(197,604),(181,604),(169,598),(170,574)];lamina([rd,esp(rd)],'f',.012,.0-Z,3,dT)
# pistolera, su placa y las dos correas (pierna derecha)
pon(smax(sd2([[(144,421),(160,421),(164,432),(164,512),(145,512),(142,432)]],'f',2),np.abs(Z+.002)-.026,.010),.004)
pon(caja(xf(160),xf(176),ypx(502),ypx(464),-.02,.016,.005),.004)
der=np.where(X<0,dT,.2);pon(smax(der-.012,sd2([[(163,450),(185,452),(185,512),(164,514)]],'f',1),.004),.003)
for a,b_ in(((163,456),(256,485)),((163,497),(246,518))):
    v=np.where(X<0,np.abs((Y-(ypx(a[1])+(X-xf(a[0]))*(ypx(b_[1]-4)-ypx(a[1]))/(xf(b_[0])-xf(a[0]))*np.where(Z>.02,1,.6)))-(-.0))-.0165,.2);pon(smax(der-.007,v,.003),.003)
# 3. todo junto
V=dT.copy();eq=np.full(sh,.2)
for d_,k_ in EQ:V=smin(V,d_,k_);eq=np.minimum(eq,d_)
V=gaussian_filter(V,.55)
G,TT,_,_=marching_cubes(V,0,spacing=(H,H,H),allow_degenerate=False);G=G+[gx[0],gy[0],gz[0]];TT=TT[:,::-1].astype('i4')
fn=np.cross(G[TT[:,1]]-G[TT[:,0]],G[TT[:,2]]-G[TT[:,0]])
if (fn*(G[TT].mean(1)-[0,.1,.02])).sum()<0:TT=TT[:,::-1].copy()
from scipy.sparse.csgraph import connected_components
_,cc=connected_components(coo_matrix((np.ones(len(TT)*2),(np.r_[TT[:,0],TT[:,1]],np.r_[TT[:,1],TT[:,2]])),shape=(len(G),)*2),False);q=np.bincount(cc[TT[:,0]]);TT=TT[q[cc[TT[:,0]]]>400]
print('malla',len(G),len(TT))
ix=np.stack([(G[:,0]-gx[0])/H,(G[:,1]-gy[0])/H,(G[:,2]-gz[0])/H]);from scipy.ndimage import map_coordinates as mc
esq=mc(eq,ix,order=1)<.004
np.savez('traje_malla.npz',G=G,T=TT,eq=esq);cv2.imwrite('hay.png',(hay*255).astype('u1'))
```

## empaca_traje.py

```python
"""Aligera la malla, reparte la pintura de las tres vistas, pone los huesos y guarda p/h_comando.js"""
from base import *
from traje_comun import *
import json,ctypes,os
from scipy.spatial import cKDTree
OUT='/home/claude/juego/pub/p/'
B=cuerpo();d=np.load('traje_malla.npz');G0,T0,eq0=d['G'],d['T'].astype('i4'),d['eq']
def nor(P,T):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);A=np.zeros_like(P);[np.add.at(A,T[:,e],f) for e in range(3)];return A/(np.linalg.norm(A,axis=1,keepdims=True)+1e-12)
# suaviza un poquito sin encoger (quita los escalones de los cuadritos)
from scipy.sparse import coo_matrix,diags
e=np.concatenate([T0[:,[0,1]],T0[:,[1,2]],T0[:,[2,0]]]);A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(G0),)*2).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for i in range(6):G0=G0+.5*(A@G0-G0);G0=G0-.53*(A@G0-G0)
N0=nor(G0,T0)
T1=red(G0,N0,T0,36000);T2=red(G0,N0,T1,6500);us=np.unique(np.r_[T1.ravel(),T2.ravel()]);re_=np.full(len(G0),-1);re_[us]=np.arange(len(us));P,N,eq=G0[us],N0[us],eq0[us];T1,T2=re_[T1],re_[T2]
# pesos: los del cuerpo que tiene debajo; lo duro va pegado a un solo hueso
Wg=junta(B['W'],B['nom']);dd,j=cKDTree(B['P']).query(P,k=8);w=1/(dd+.004);w/=w.sum(1,keepdims=True);W=(Wg[j]*w[...,None]).sum(1);g=lambda n:GR.index(n)
brazo=W[:,[i for i,n in enumerate(GR) if n[:-2] in('brazo','ante','mano')]].sum(1);Y=P[:,1]
def fija(m,**k):W[m]=0;[W.__setitem__((m,g(a.replace('_','.'))),v) for a,v in k.items()]
fija(eq&(Y>ypx(333))&(np.abs(P[:,0])<.235)&(brazo<.8),pecho=1)
fija(eq&(P[:,0]<-.215)&(Y<ypx(405))&(Y>ypx(530)),muslo_R=1)
kn=eq&(Y<ypx(545))&(Y>ypx(610));fija(kn&(P[:,0]>0),muslo_L=.5,pierna_L=.5);fija(kn&(P[:,0]<0),muslo_R=.5,pierna_R=.5)
# pintura: cada punto toma la vista que lo mira de frente (o de espalda) y se mezcla con la de lado
nx,nz=N[:,0],N[:,2];hx=np.hypot(nx,nz)+1e-6
ms=((son(.60,.86,np.abs(nx)/hx))*(np.abs(N[:,1])<.9)*(nx*P[:,0]>0)*(brazo<.35)*~(eq&(P[:,0]<0)&(Y<ypx(400))))
J=B['d']['h'];pt=lambda n:np.array(J[n])
def al_eje(P,ps):
    d=np.full(len(P),9.)
    for a,b in zip(ps[:-1],ps[1:]):u=b-a;t=np.clip(((P-a)@u)/(u@u),0,1);d=np.minimum(d,np.linalg.norm(P-a-t[:,None]*u,axis=1))
    return d
rb=np.minimum(*[al_eje(P,[pt('upperarm01.'+s),pt('lowerarm01.'+s),pt('wrist.'+s)]) for s in 'LR']);rl=np.minimum(*[al_eje(P,[pt('upperleg01.'+s),pt('lowerleg01.'+s),pt('foot.'+s)]) for s in 'LR'])
cb=son(.15,.55,brazo);cl=son(0,.5,-nx*np.sign(P[:,0]))*(~eq)*(Y<ypx(430))*(1-cb);rad=np.where(cb>0,rb,rl)*K;abre=np.maximum(cb,cl)
def baja(q):y=q[:,1];q=q.copy();q[:,1]=np.where(y>655,655+(y-655)*(693-655)/(724-655),y);return q
def uv_de(V,k):   # k: 0 frente, 1 espalda; hacia la orilla se corre un poco adentro para no coger el filo oscuro
    f=(fr,es)[k];q=f(P[V]);sg=1 if k==0 else -1;n2=np.stack([N[V,0]*sg,-N[V,1]],1);a=1-np.abs(N[V,2]);sf=np.linalg.norm(n2,axis=1);fi=np.arcsin(np.clip(sf,0,1))/(np.pi/2);c=abre[V];m=(1-c)*a**2*5.5+c*rad[V]*(sf-.93*fi)/np.maximum(sf,1e-6);return baja(q-n2*m[:,None])
def reparte(T,mapa,L):
    k=(N[T][:,:,2].sum(1)<0).astype(int);O=np.zeros_like(T)
    for c in range(3):
        for i,(v,q) in enumerate(zip(T[:,c],k)):
            key=(int(v),int(q))
            if key not in mapa:mapa[key]=len(L);L.append(key)
            O[i,c]=mapa[key]
    return O
mapa,L={},[];H1=reparte(T1,mapa,L);H2=reparte(T2,mapa,L);L=np.array(L);v,k=L.T;uv=np.where((k==0)[:,None],uv_de(v,0),uv_de(v,1));u2=la(P[v]);u2=baja(u2-np.stack([-N[v,2],-N[v,1]],1)*((1-np.abs(N[v,0]))**2*4)[:,None])
TA=np.array([1248,832.]);partes=[dict(n='traje',P=P[v],N=N[v],U=uv/TA,V=u2/TA,M=ms[v],W=W[v],T1=H1,T2=H2)]
# manos y cuello: la piel de verdad que asoma
BP,BN,BT=B['P'],B['N'],B['T'];a0,a1=B['q']['cuerpo'];cu=[m for m in B['d']['sal'] if m['n']=='cuerpo'][0];U=g_(cu['U'],'f4').reshape(-1,2);r=cu['rep'];U=U*[r[0],r[1]]+[r[2],r[3]];U[:,1]=1-U[:,1] if r[4] else U[:,1];UU=np.zeros((len(BP),2));UU[a0:a1]=U
J=B['d']['h'];di=np.full(len(BP),-9.)
for s,x in(('L',1),('R',-1)):
    c,m=np.array(J['lowerarm01.'+s]),np.array(J['wrist.'+s]);u=(m-c)/np.linalg.norm(m-c);k_=BP[:,0]*x>.3;di[k_]=((BP[k_]-m)@u)
sel=(di>-.035)|((BP[:,1]>.655)&(np.abs(BP[:,0])<.085));t=BT[(BT>=a0).all(1)&sel[BT].all(1)];us=np.unique(t);re_=np.full(len(BP),-1);re_[us]=np.arange(len(us));t=re_[t].astype('i4');tl=red(BP[us],BN[us],t,700)
partes.append(dict(n='manos',P=BP[us],N=BN[us],U=UU[us],V=UU[us],M=np.zeros(len(us)),W=Wg[us],T1=t,T2=tl))
b=np.load('bota.npz');bt=b['T'].astype('i4');bh=red(b['P'],b['N'],bt,11000);bl=red(b['P'],b['N'],bh,1600);us=np.unique(np.r_[bh.ravel(),bl.ravel()]);re_=np.full(len(b['P']),-1);re_[us]=np.arange(len(us))
partes.append(dict(n='botas',P=b['P'][us],N=b['N'][us],U=b['U'][us],V=b['U'][us],M=np.zeros(len(us)),W=junta(b['W'],B['nom'])[us],T1=re_[bh],T2=re_[bl]))
guarda_malla(OUT+'h_comando.js','h_comando',partes,dict(suelo=round(float(b['P'][:,1].min()),4)))
# la lámina: el color se extiende fuera de la silueta y se agranda como en el dominó
import sys;sys.path.insert(0,'dom');from bajos import agranda
im=np.array(Image.open('traje.jpg').convert('RGB'));hay=cv2.imread('hay.png',0)>0;hay=cv2.erode(hay.astype('u1'),np.ones((5,5),'u1'))>0
x=agranda(im,hay);x=cv2.resize(x.astype('f4'),(2048,1365),interpolation=cv2.INTER_AREA).clip(0,255).astype('u1');Image.fromarray(x).save(OUT+'h_comando.webp',quality=82,method=5);Image.open('bota.png').resize((1024,587),3).save(OUT+'h_comando_botas.webp',quality=80,method=5)
print([(f,os.path.getsize(OUT+f)//1024) for f in('h_comando.js','h_comando.webp','h_comando_botas.webp')])
```

## posturas.py

```python
"""Saca del juego la postura exacta de cada personaje con cada arma (matrices de los huesos y del arma)."""
import http.server,threading,functools,json
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/juego/pub'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':300,'height':300});g.route('**/*googleapis*',lambda r:r.abort());g.on('pageerror',lambda e:print('ERR',e))
    g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}");g.goto(f'http://127.0.0.1:{sv.server_port}/index.html');g.wait_for_function('!!window.__f',timeout=90000,polling=200)
    r=g.evaluate("""async()=>{const o={};for(const s of[0,1])for(const a of['pistola','rifle']){S.look.cuerpo=s;S.look.traje=0;await visteP1();const c={per:P1.per,x:0,y:0,z:0,ry:0,vel:0,fase:0,apunta:1,ap:1,arma:a,esc:1/1.2};posePer(c,0);const B=new MB();arma(B,a);const v=[];for(let i=0;i<B.v.length;i+=13)v.push(B.v[i],B.v[i+1],B.v[i+2]);o[(s?'m':'h')+'_'+a]={kb:[...c.kb],wm:[...c.wm],arma:v}}return o}""")
    json.dump(r,open('posturas.json','w'));print({k:len(v['arma'])//9 for k,v in r.items()});b.close()
```

## plantilla_armas.py

```python
"""Plantillas de los dos personajes sosteniendo pistola y fusil: maniquí fucsia, arma azul de guía, fondo verde. Cuatro vistas por lámina."""
from base import *
from traje_comun import *
import json,os
D=json.load(open('posturas.json'));AN,AL,S=1536,1024,2;FU,AZ,CR=np.array([232,0,200.]),np.array([40,110,235.]),np.array([0,177,64.]);SAL='plantillas/';os.makedirs(SAL,exist_ok=True)
C41=.72
def eje(az,al):   # dirección hacia la cámara, derecha y arriba
    m=np.array([np.sin(az)*np.cos(al),np.sin(al),np.cos(az)*np.cos(al)]);r=np.cross([0,1,0],m);r/=np.linalg.norm(r);return m,r,np.cross(m,r)
VI=[('lado izquierdo',np.pi/2,0,(384,256),(0,1.36,.27)),('lado derecho',-np.pi/2,0,(1152,256),(0,1.36,.27)),('de frente',0,0,(384,768),(0,1.36,0)),('como se ve en el juego',.95,C41,(1152,768),(0,1.36,.27))];E=455
def pinta(im,zb,P,N,T,v,col):
    _,az,al,px,c=v;m,r,u=eje(az,al);q=P-np.array(c);xy=np.stack([px[0]+q@r*E,px[1]-q@u*E],1)*S;z=q@m;L=px[0]-384,px[1]-256;x0_,x1_,y0_,y1_=int(L[0]*S),int((L[0]+768)*S),int(L[1]*S),int((L[1]+512)*S);s=.50+.40*np.clip(N@m,0,1)+.18*np.clip(N@(u*.8-r*.6),-1,1)
    for t in T:
        a=xy[t];x0,y0=np.maximum(np.floor(a.min(0)).astype(int),[x0_,y0_]);x1,y1=np.minimum(np.ceil(a.max(0)).astype(int),[x1_-1,y1_-1])
        if x1<x0 or y1<y0:continue
        d=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(a[1,1]-a[0,1])
        if abs(d)<1e-9:continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1];b=((xx-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(yy-a[0,1]))/d;c_=((a[1,0]-a[0,0])*(yy-a[0,1])-(xx-a[0,0])*(a[1,1]-a[0,1]))/d;k=(b>=-1e-3)&(c_>=-1e-3)&(b+c_<=1.001)
        zz=(1-b-c_)*z[t[0]]+b*z[t[1]]+c_*z[t[2]];Z=zb[y0:y1+1,x0:x1+1];k&=zz>Z
        if k.any():Z[k]=zz[k];im[y0:y1+1,x0:x1+1][k]=np.clip(((1-b-c_)*s[t[0]]+b*s[t[1]]+c_*s[t[2]])[k],0,1.08)[:,None]*col
info={}
for sx in 'hm':
    B=cuerpo(sx);W=junta(B['W'],B['nom']);W/=W.sum(1,keepdims=True)
    for ar in('pistola','rifle'):
        d=D[f'{sx}_{ar}'];M=np.array(d['kb']).reshape(19,4,4).transpose(0,2,1);m=np.einsum('vi,ijk->vjk',W,M);P=np.einsum('vjk,vk->vj',m[:,:3,:3],B['P'])+m[:,:3,3];N=np.einsum('vjk,vk->vj',m[:,:3,:3],B['N']);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        w=np.array(d['wm']).reshape(4,4).T;A=np.array(d['arma']).reshape(-1,3);A=A@w[:3,:3].T+w[:3,3];TA=np.arange(len(A)).reshape(-1,3);n=np.cross(A[1::3]-A[::3],A[2::3]-A[::3]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;NA=np.repeat(n,3,0)
        im=np.ones((AL*S,AN*S,3))*CR;zb=np.full((AL*S,AN*S),-1e9);T=B['T'];T=T[P[T][:,:,1].max(1)>.6]
        for v in VI:pinta(im,zb,P,N,T,v,FU);pinta(im,zb,A,NA,TA,v,AZ)
        # filito oscuro donde cambia la profundidad, para que las manos se lean
        e=(cv2.morphologyEx(np.clip(zb,-3,3).astype('f4'),cv2.MORPH_GRADIENT,np.ones((3,3),'u1'))>.02)&(zb>-1e8);im[e]*=.62
        nom=f"{'hombre' if sx=='h' else 'mujer'}-{'pistola' if ar=='pistola' else 'fusil'}";Image.fromarray(cv2.resize(im.clip(0,255).astype('u1'),(AN,AL),interpolation=cv2.INTER_AREA)).save(SAL+nom+'.png');info[nom]=dict(arma=d['wm'],vistas=[dict(vista=a,giro=float(b),altura=float(c),centro_px=list(p),centro=list(q),escala=E) for a,b,c,p,q in VI])
json.dump(info,open(SAL+'plantillas-armas.json','w'),indent=1)
```
