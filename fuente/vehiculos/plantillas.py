"""Hace las láminas de los vehículos (1536 x 1024): lado izquierdo arriba, desde arriba abajo, frente y atrás a la derecha. Todo a la misma escala. Además la hoja de medidas."""
import numpy as np,json,os
from PIL import Image,ImageDraw,ImageFont
AQ=os.path.dirname(os.path.abspath(__file__));F=np.load(os.path.join(AQ,'figuras.npz'))
W,H,SS=1536,1024,3;VERDE=(0,177,64);FUC=np.array([224,0,192.]);AZ=np.array([30,90,255.])
# nombre: figura, alto libre arriba para lo que se le ponga en el techo
V={'avion':0,'jeep':.55,'helicoptero':.15}
FIG={'avion':'avion','jeep':'jeep','helicoptero':'heli'}
# vista: ejes de la imagen (u derecha, v abajo) y profundidad hacia quien mira
EJES={'lado':(lambda p:(-p[...,2],-p[...,1],p[...,0])),'arriba':(lambda p:(-p[...,2],p[...,0],p[...,1])),'frente':(lambda p:(p[...,0],-p[...,1],p[...,2])),'atras':(lambda p:(-p[...,0],-p[...,1],-p[...,2]))}
def pinta(im,zb,ids,T,vista,cx,cy,k):
    P=T[:,:9].reshape(-1,3,3);u,v,d=EJES[vista](P);u=(cx+u*k)*SS;v=(cy+v*k)*SS
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1);n=n/np.maximum(l,1e-9)[:,None]
    eje={'lado':0,'arriba':1,'frente':2,'atras':2}[vista];sg=-1 if vista=='atras' else 1;fac=np.abs(n[:,eje]);luz=.62+.38*np.clip(fac*.75+np.abs(n[:,1])*.25,0,1)
    for i in range(len(T)):
        if l[i]<1e-9:continue
        a,b=u[i],v[i];x0,x1=int(max(0,np.floor(a.min()))),int(min(W*SS-1,np.ceil(a.max())));y0,y1=int(max(0,np.floor(b.min()))),int(min(H*SS-1,np.ceil(b.max())))
        if x1<x0 or y1<y0:continue
        D=(b[1]-b[2])*(a[0]-a[2])+(a[2]-a[1])*(b[0]-b[2])
        if abs(D)<1e-6:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);p=((b[1]-b[2])*(X-a[2])+(a[2]-a[1])*(Y-b[2]))/D;q=((b[2]-b[0])*(X-a[2])+(a[0]-a[2])*(Y-b[2]))/D;r=1-p-q
        m=(p>=-1e-3)&(q>=-1e-3)&(r>=-1e-3)
        if not m.any():continue
        z=p*d[i,0]+q*d[i,1]+r*d[i,2];s=zb[y0:y1+1,x0:x1+1];m&=z>s
        if not m.any():continue
        c=(AZ if T[i,9]==2 else FUC*(.52 if T[i,9]==1 else 1))*luz[i];s[m]=z[m];im[y0:y1+1,x0:x1+1][m]=c;ids[y0:y1+1,x0:x1+1][m]=T[i,9]+1+np.round(fac[i]*3)*4
def limpia_jeep(T):
    '''los tambores negros de adentro de las gomas llegan al piso: se dejan solo por encima, como hueco de la goma'''
    P=T[:,:9].reshape(-1,3,3).copy();Y=.50;borra=np.zeros(len(T),bool)
    for z in(1.32,-1.30):
        r=np.hypot(P[...,1]-Y,P[...,2]-z);d=(T[:,9]!=2)&(np.abs(P[...,0])<=.82).all(1)&(r<=.56).all(1)&(r.max(1)>.4)|((T[:,9]!=2)&(np.abs(P[...,0])<=.82).all(1)&(r<=.08).all(1))
        borra|=d&(P[...,1].mean(1)<Y-.02);k=d&~borra;Q=P[k];Q[...,1]=np.maximum(Q[...,1],Y-.06);e=Q-[0,Y,z];e[...,1:]*=1.07;P[k]=e+[0,Y,z]
    T=T.copy();T[:,:9]=P.reshape(-1,9);return T[~borra]
def lamina(n):
    T=F[FIG[n]]
    if n=='jeep':T=limpia_jeep(T)
    q=T[:,:9].reshape(-1,3);a,b=q.min(0),q.max(0);lib=V[n];an,al,la=b[0]-a[0],b[1]-a[1]+lib,b[2]-a[2];M,G=42,46
    k=min((W-2*M-G)/(la+an),(H-2*M-G)/max(al+an,2*al));k=np.floor(k*2)/2
    x0=(W-(la+an)*k-G)/2;hL=(al+an)*k+G;yL=(H-hL)/2;hR=2*al*k+G;yR=(H-hR)/2;xr=x0+la*k+G+an*k/2
    # centro: donde cae el punto (0,0,0) del vehículo en cada vista
    C={'lado':(x0+b[2]*k,yL+(b[1]+lib)*k),'arriba':(x0+b[2]*k,yL+al*k+G-a[0]*k),'frente':(xr,yR+(b[1]+lib)*k),'atras':(xr,yR+al*k+G+(b[1]+lib)*k)}
    im=np.zeros((H*SS,W*SS,3));im[:]=VERDE;zb=np.full((H*SS,W*SS),-1e9);ids=np.zeros((H*SS,W*SS))
    for v,(cx,cy) in C.items():pinta(im,zb,ids,T,v,cx,cy,k)
    # línea fina donde cambia la profundidad o termina una pieza
    dz=lambda ax:np.abs(np.diff(zb,axis=ax));umb=.05 if n!='avion' else .22
    e=np.zeros(zb.shape,bool);g=dz(0)>umb;e[1:][g]=1;g=dz(1)>umb;e[:,1:][g]=1;fondo=zb<-1e8;im[e&~fondo]*=.45
    I=Image.fromarray(im.clip(0,255).astype('u1')).resize((W,H),Image.LANCZOS)
    return I,dict(escala=float(k),centros={v:[round(float(x),1),round(float(y),1)] for v,(x,y) in C.items()},largo=round(float(la),2),ancho=round(float(an),2),alto=round(float(b[1]-a[1]),2),caja=[x0,yL,xr,yR,lib])
def medidas(L):
    """hoja para el dueño: las tres láminas con flechas y metros. No es para la IA."""
    f=lambda t,b=1:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if b else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',t);TT={'avion':'1. Avión','jeep':'2. Jeep','helicoptero':'3. Helicóptero'}
    PIE={'avion':'','jeep':'Lo del techo (parrilla, arma, antena) puede subir hasta 3.2 m','helicoptero':'Las aspas van aparte: 10.3 m de punta a punta'}
    A=130;I=Image.new('RGB',(W,(H+A)*3),(27,28,24));d=ImageDraw.Draw(I)
    for i,(n,(im,m)) in enumerate(L.items()):
        y=i*(H+A);I.paste(im,(0,y+A));d.text((42,y+18),TT[n],font=f(46),fill='#ffc53d');d.text((42,y+80),f"Largo {m['largo']:.1f} m   ·   Ancho {m['ancho']:.1f} m   ·   Alto {m['alto']:.1f} m"+('   ·   '+PIE[n] if PIE[n] else ''),font=f(24,0),fill='white');y+=A
        q=F[FIG[n]][:,:9].reshape(-1,3);a,b=q.min(0),q.max(0);k=m['escala'];C=m['centros']
        def cota(p,r,t):
            d.line([p,r],fill='white',width=3)
            h=p[1]==r[1]
            for e in(p,r):d.line([(e[0],e[1]-9),(e[0],e[1]+9)] if h else [(e[0]-9,e[1]),(e[0]+9,e[1])],fill='white',width=3)
            w=d.textlength(t,font=f(24));cx,cy=(p[0]+r[0])/2,(p[1]+r[1])/2;d.rectangle([cx-w/2-8,cy-17,cx+w/2+8,cy+17],fill=(12,60,28));d.text((cx,cy),t,font=f(24),fill='white',anchor='mm')
        lx,ly=C['lado'];cota((lx-b[2]*k,y+ly+22),(lx-a[2]*k,y+ly+22),f"{m['largo']:.1f} m de largo")
        fx,fy=C['frente'];cota((fx+a[0]*k,y+fy+20),(fx+b[0]*k,y+fy+20),f"{m['ancho']:.1f} m");xx=fx+b[0]*k+(26 if n!='avion' else -60);yy=y+fy-b[1]*k;cota((xx,yy),(xx,y+fy),f"{m['alto']:.1f} m")
        for v,t in(('lado','Lado izquierdo'),('arriba','Desde arriba'),('frente','Frente'),('atras','Atrás')):
            cx,cy=C[v];X=46 if v in('lado','arriba') else fx+a[0]*k;yt={'arriba':cy+b[0]*k+(-70 if n=='avion' else 4),'atras':cy+4}.get(v,cy-b[1]*k-34);d.text((max(8,X),y+max(6,yt)),t,font=f(22),fill='#ffe9a8')
    return I
if __name__=='__main__':
    J={};L={};S='/home/claude/plantillas-vehiculos';os.makedirs(S,exist_ok=True)
    for i,n in enumerate(V,1):
        I,m=lamina(n);J[n]={q:w for q,w in m.items() if q!='caja'};L[n]=(I,m);I.save(f'{S}/{i}-plantilla-{n}.png')
    medidas(L).save(f'{S}/medidas-solo-para-ti.jpg',quality=90);json.dump(J,open(os.path.join(AQ,'plantillas.json'),'w'),indent=1);print(J)
