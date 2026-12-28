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
