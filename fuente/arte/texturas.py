"""Pinta las texturas del juego (originales, hechas con código) y el cielo. Uso: python3 texturas.py  -> publico/p/tx_c.webp, tx_a.webp, cielo.webp"""
import numpy as np,cv2,os
from scipy.ndimage import gaussian_filter as gf
N=1024;R=np.random.default_rng(12);P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico/p/')
Y,X=np.mgrid[0:N,0:N]
def ru(s,seed=None,sy=None):
    r=np.random.default_rng(seed) if seed is not None else R;a=gf(r.standard_normal((N,N)).astype(np.float32),(sy or s,s),mode='wrap');return (a-a.mean())/a.std()
def fb(s,n=4,seed=1,k=.55):return sum(ru(max(.6,s/2**i),seed*31+i)*k**i for i in range(n))/sum(k**(2*i) for i in range(n))**.5
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def col(c):return np.array([int(c[i:i+2],16) for i in(1,3,5)],np.float32)/255
def mz(a,b,t):t=np.asarray(t,np.float32);return a*(1-t[...,None])+b*t[...,None]
def lis(v):return np.repeat(np.asarray(v,np.float32)[...,None],3,2)
def pinta(c,s=9,r=.13): # acabado de pincel, sin costura
    q=(np.clip(c,0,1)*255).astype(np.uint8)[...,::-1];p=48;q=cv2.copyMakeBorder(q,p,p,p,p,cv2.BORDER_WRAP);q=cv2.edgePreservingFilter(q,flags=1,sigma_s=s,sigma_r=r);return q[p:-p,p:-p,::-1].astype(np.float32)/255
def som(h,k=1.):return np.clip((np.roll(h,3,0)-np.roll(h,-3,0))*-.5*k+(np.roll(h,3,1)-np.roll(h,-3,1))*-.35*k,-.35,.35) # luz desde arriba a la izquierda
T={};A={}
# 0 liso, 1 hormigón, 7 estuco: limpios, con desgaste suave
T[0]=lis(.95+fb(60,3,1)*.012)
h=fb(90,5,2);T[1]=pinta(lis(.86+h*.035+ru(2,3)*.012-ss(1.3,2.4,fb(40,3,4))*.10))*np.array([1,.985,.955]);j=((Y%512<5)|(X%512<5));T[1][j]*=.80;T[1][((Y%512>=5)&(Y%512<9))]*=1.06
d=fb(70,4,5);chor=ru(5,6,90);T[7]=pinta(lis(.945+d*.018-ss(1.0,2.6,chor)*.055-ss(1.5,2.6,fb(50,4,7))*.10))*np.array([1,.992,.975]);T[7]+=ru(1.5,8)[...,None]*.010
# 2 zinc
w=.5+.5*np.cos(X/N*2*np.pi*20);ox=ss(1.2,2.2,fb(60,5,9)+ .5*ru(3,10,60));T[2]=mz(lis(.70+w*.27+fb(80,3,11)*.02),np.array([.52,.31,.20])*(.75+.45*w[...,None]),ox*.55);e=Y%512<8;T[2][e]*=.62;T[2][(Y%512>=8)&(Y%512<14)]*=1.08
# 3 madera en tablas verticales a lo ancho; 18 tablas horizontales con sombra (fachadas)
def tablas(n,seed,som_=.45):
    H=N/n;f=(Y*n)//N;y=Y-f*H;r=np.random.default_rng(seed);b=r.uniform(.86,1.04,n)[f];off=r.integers(0,N,n)[f];g=ru(1.6,seed+1,1.2);v=ru(46,seed+2,2.6);v=v[Y,(X+off)%N];ju=(X+off)%N<6;q=lis(b*(.88+v*.055+ g*.012));q*=np.array([1,.975,.94]);q=pinta(q,7,.10)
    q*=lis(1-som_*np.exp(-y/ (H*.045))-.10*ss(H*.8,H,y)+.10*np.exp(-((y-H*.16)/(H*.05))**2));q[ju]*=.6;return q
T[3]=tablas(12,21);T[18]=tablas(9,41,.6)
# 4 ladrillo, 16 piedra en bloques, 19 baldosa de acera, 15 teja
def bloques(filas,an,seed,mort,jt=.10,redondo=7,ch=.5):
    H=N/filas;f=(Y*filas)//N;x=(X+(f%2)*an//2)%N;c=x//an;y=Y-f*H;u=x%an;r=np.random.default_rng(seed);b=r.uniform(1-jt,1+jt*.55,(filas,N//an));t=r.uniform(-1,1,(filas,N//an));dx=np.minimum(u,an-1-u)+ru(6,seed+1)*1.6;dy=np.minimum(y,H-1-y)+ru(6,seed+2)*1.6;e=ss(1.5,redondo,np.minimum(dx,dy));s=fb(26,5,seed+3)
    q=lis(b[f,c]*(.90+s*.05));q*=np.stack([1+t[f,c]*.02,.985+0*t[f,c],.945-t[f,c]*.035],-1);luz=np.exp(-((dy-redondo)/5)**2)*np.where(y<H/2,.12,-.14);q=pinta(q*lis(1+luz),8,.12);return mz(np.array(mort,np.float32)*lis(np.ones((N,N))),q,e)
T[4]=bloques(24,128,51,(.66,.62,.56),.18,5);T[16]=bloques(8,256,61,(.52,.48,.42),.12,11);T[19]=bloques(4,256,71,(.60,.58,.54),.05,6)
n=16;H=N/10;f=(Y*10)//N;x=X;u=(x%(N//n))/(N//n);y=(Y-f*H)/H;c=x//(N//n);b=np.random.default_rng(81).uniform(.80,1.08,(11,n))[np.minimum(f,10),c];cur=np.sin(u*np.pi);T[15]=pinta(lis(b*(.50+.52*cur)),5,.08)*lis((1-.50*np.exp(-(y)/.07))*(.90+.16*y)+fb(50,4,82)*.03)
# 5 tela, 6 solar
T[5]=lis(.92+fb(40,4,91)*.035+(((X//2+Y//2)%2)-.5)*.03)
T[6]=mz(np.array([.10,.18,.36])+lis(ss(0,1,((X+Y)%N)/N)*.10),np.array([.80,.83,.86]),((X%256<8)|(Y%256<8))*1.);T[6][((X%64<2)|(Y%128<2))]+=.12
# 8 grama, 9 tierra, 10 asfalto, 17 roca de risco
m=fb(30,3,101);fino=ru(1.3,102,3.2);g=mz(col('#66762f'),col('#93a04b'),ss(-1.6,1.6,m*.7+fino*.75));g=mz(g,col('#4b5f2a'),ss(.9,2.2,fb(22,4,103))*.6);g=mz(g,col('#b5ab62'),ss(1.2,2.4,fb(55,4,104)+fino*.3)*.45);T[8]=pinta(g,5,.10);A[8]=.5+fb(120,3,105)*.2
s=fb(60,5,111);g=mz(col('#a5764a'),col('#c39a68'),ss(-1.6,1.6,s));g=mz(g,col('#8a5f3c'),ss(1,2.4,fb(35,5,112))*.55);g=pinta(g,8,.12);pi=ss(2.35,2.7,ru(4,113));g=mz(g,col('#cdb58f'),pi);g*=lis(1-.35*np.roll(pi,4,0)*(1-pi));T[9]=g+ru(1.3,114)[...,None]*.012;A[9]=.5+fb(40,4,115)*.2
g=mz(col('#6c6a68'),col('#7b7977'),ss(-1.8,1.8,fb(90,5,121)));g+=ru(1.,122)[...,None]*.022;g=mz(g,col('#5b5958'),ss(1.4,2.6,fb(45,4,123))*.5);gr=np.abs(fb(90,5,124));g*=lis(1-.30*(1-ss(.0,.022,gr))*ss(.4,1.3,fb(100,3,125)));T[10]=g;A[10]=.5+fb(30,4,126)*.2
est=ru(120,131,22)+.45*ru(80,132,11);bl=fb(70,5,133);gr=ru(20,134,130);hh=est*.45+bl*.75+ru(26,137,100)*.3-ss(1.2,2.4,gr)*.9
g=mz(col('#8f7463'),col('#bfa28d'),ss(-1.9,1.9,hh));g=mz(g,col('#a08a80'),ss(.2,1.8,ru(150,136,60))*.6);g*=lis(1+som(gf(hh,5,mode='wrap'),1.9));T[17]=pinta(g,12,.18)
# 11 chapa pintada, 12 corteza, 13 vidrio con reflejo
T[11]=lis(.93+fb(110,3,141)*.02);ra=ss(1.9,2.6,fb(24,5,142));T[11]=mz(T[11],np.array([.58,.40,.29]),ra*.7);T[11]+=ru(40,143,1)[...,None]*.008
c=ru(4,151,46);T[12]=pinta(lis(.80+c*.12)*np.array([1,.95,.88]),6,.12)
r1=ss(.55,.6,((X+Y*.6)%512)/512)*(1-ss(.80,.84,((X+Y*.6)%512)/512));T[13]=mz(lis(.70+.35*(1-(Y%512)/512)),np.array([1.,1.,1.]),r1*.25)
# --- láminas con dibujo: 20 ventanas, 21 puertas (cuatro por lámina; el canal A dice qué se pinta del color de la casa) ---
def lam():return np.zeros((N,N,3),np.float32),np.zeros((N,N),np.float32)
def re(q,x,y,w,h,c,a=None,al=0.):
    x,y,w,h=map(int,(x,y,w,h));q[y:y+h,x:x+w]=c
    if a is not None:a[y:y+h,x:x+w]=al
def bis(q,x,y,w,h,g=7,k=.28,up=1): # bisel
    x,y,w,h,g=map(int,(x,y,w,h,g))
    for i in range(g):
        f=k*(1-i/g);q[y+i,x+i:x+w-i]*=1+f*up;q[y+h-1-i,x+i:x+w-i]*=1-f*up;q[y+i:y+h-i,x+i]*=1+f*.5*up;q[y+i:y+h-i,x+w-1-i]*=1-f*.6*up
def cris(q,x,y,w,h,cort=None,seed=0): # vidrio con cielo reflejado y cortina
    x,y,w,h=map(int,(x,y,w,h));yy,xx=np.mgrid[0:h,0:w];t=yy/h;c=mz(np.array([.42,.55,.62]),np.array([.13,.19,.23]),ss(0,1,t))
    if cort is not None:
        pl=.80+.20*np.sin(xx/w*np.pi*2*4.5);k=((xx/w<.30+.05*np.sin(t*3))|(xx/w>.70-.05*np.sin(t*3)));c=np.where(k[...,None],np.array(cort)*(pl*(.80-.25*t))[...,None],c)
    b=((xx+yy*.55)%(w*1.6))/(w*1.6);k=ss(.28,.31,b)*(1-ss(.47,.50,b))+ss(.54,.56,b)*(1-ss(.60,.62,b));c=mz(c,np.array([.80,.88,.92]),k*.26);c*=lis(1-.55*np.exp(-yy/(h*.05))-.35*np.exp(-xx/(w*.05)));q[y:y+h,x:x+w]=c
mad=T[18]
def persiana(q,a,x,y,w,h,n=13):
    x,y,w,h=map(int,(x,y,w,h));re(q,x,y,w,h,np.array([.90]*3),a,1.);bis(q,x,y,w,h,8,.25);ix,iy,iw,ih=x+18,y+22,w-36,h-44
    yy=np.mgrid[0:ih,0:iw][0];t=(yy%(ih/n))/(ih/n);q[iy:iy+ih,ix:ix+iw]=lis(.55+.42*ss(.05,.6,t));q[iy+ih//2-9:iy+ih//2+9,ix:ix+iw]=.92
V,Av=lam();g=N//2
# a) colonial con persianas abiertas  b) moderna de aluminio  c) tapiada con tablas  d) guillotina con marco de madera
re(V,0,0,g,g,np.array([.93]*3)*np.array([1,.97,.9]));cris(V,122,40,268,440,(.93,.89,.80));
for x in(122,250,378):re(V,x-7,40,16,440,.95);bis(V,x-7,40,16,440,4,.2)
for y in(180,330):re(V,122,y,268,12,.95)
persiana(V,Av,6,28,116,464);persiana(V,Av,390,28,116,464);re(V,0,0,g,28,np.array([.95,.92,.85]));bis(V,0,0,g,28,8,.2);re(V,0,488,g,24,np.array([.90,.87,.80]));bis(V,0,488,g,24,8,.25);V[28:44,122:390]*=.62
re(V,g,0,g,g,.80);bis(V,g,0,g,g,10,.2);cris(V,g+24,24,g-48,g-48,(.86,.86,.82));
for x in(g+24+148,g+24+308):re(V,x,24,14,g-48,.84);bis(V,x,24,14,g-48,4,.25)
re(V,g+24,350,g-48,12,.84);V[24:44,g+24:N-24]*=.6
re(V,0,g,g,g,np.array([.62,.52,.42]));cris(V,26,g+26,g-52,g-52);V[g+26:N-26,26:g-26]*=.42
for i,(y,an) in enumerate([(70,-7),(200,5),(330,-4),(430,3)]):
    pts=cv2.boxPoints(((g/2,g+y),(g-20,74),an)).astype(np.int32);mk=np.zeros((N,N),np.uint8);cv2.fillConvexPoly(mk,pts,255);sm=np.roll(mk,14,0)>0;sm&=~(mk>0);sm[:g]=0;V[sm]*=.55;t=mk>0;V[t]=(mad[Y%113+452,X]*np.array([.74,.57,.40])*(.88+.06*i))[t]
re(V,g,g,g,g,.94,Av,1.);bis(V,g,g,g,g,12,.2);cris(V,g+48,g+48,g-96,g-96,(.90,.78,.62))
for x in(g+248,):re(V,x,g+48,18,g-96,.95,Av,1.);bis(V,x,g+48,18,g-96,5,.25)
for y in(g+164,g+250,g+364):re(V,g+48,y,g-96,14 if y!=g+250 else 24,.95,Av,1.)
V[g+48:g+66,g+48:N-48]*=.6
T[20]=V;A[20]=Av
Q,Aq=lam()
def tablero(q,a,x,y,w,h,pan,tint=1.,base=.88):
    re(q,x,y,w,h,base,a,tint);q[y:y+h,x:x+w]*=(.93+.07*mad[(Y[y:y+h,x:x+w]//1)%N,X[y:y+h,x:x+w]][...,:1])
    for(px,py,pw,ph)in pan:
        px,py,pw,ph=int(x+px*w),int(y+py*h),int(pw*w),int(ph*h);q[py:py+ph,px:px+pw]*=.90;bis(q,px,py,pw,ph,9,.45,-1);bis(q,px+16,py+16,pw-32,ph-32,8,.28,1)
def marco(q,x,y,w,h,c):re(q,x,y,w,h,c);bis(q,x,y,w,h,10,.2);q[y+26:y+44,x+34:x+w-34]*=.5
# a) doble hoja con tableros  b) sencilla con vidrio arriba  c) metálica  d) vitrina de colmado
marco(Q,0,0,g,g,np.array([.93,.90,.83]))
for x in(36,258):tablero(Q,Aq,x,30,218,482,[(.14,.05,.72,.26),(.14,.36,.72,.26),(.14,.67,.72,.28)]);bis(Q,x,30,218,482,5,.3)
Q[270:300,240:250]=col('#caa24a');Q[270:300,264:274]=col('#caa24a');Q[30:46,36:476]*=.55
marco(Q,g,0,g,g,np.array([.93,.90,.83]));tablero(Q,Aq,g+36,30,440,482,[(.12,.56,.34,.36),(.54,.56,.34,.36)]);cris(Q,g+90,72,332,190,(.92,.86,.74));re(Q,g+248,72,16,190,.90,Aq,1.);Q[300:324,g+420:g+444]=col('#caa24a');Q[30:46,g+36:g+476]*=.55
marco(Q,0,g,g,g,np.array([.62,.62,.60]));tablero(Q,Aq,30,g+26,452,486,[],1.,.84)
for y in range(g+60,N-20,42):Q[y:y+5,30:482]*=.72;Q[y+5:y+9,30:482]*=1.12
re(Q,410,g+250,40,54,np.array([.25]*3))
re(Q,g,g,g,g,.90,Aq,1.);bis(Q,g,g,g,g,12,.2);cris(Q,g+30,g+30,g-60,300);Q[g+150:g+330,g+30:N-30]*=.92
rg=np.random.default_rng(5)
for ys in(g+190,g+290):
    re(Q,g+34,ys,g-68,8,np.array([.55,.40,.26]))
    for x in range(g+44,N-60,30):hh=int(rg.integers(36,70));c=np.array(rg.choice([[.75,.25,.18],[.85,.65,.22],[.30,.50,.32],[.25,.40,.60],[.86,.82,.72]],axis=0));Q[ys-hh:ys,x:x+24]=c*.8;Q[ys-hh:ys,x:x+5]*=1.25
tablero(Q,Aq,g+20,g+346,g-40,150,[(.04,.14,.28,.70),(.36,.14,.28,.70),(.68,.14,.28,.70)])
T[21]=Q;A[21]=Aq
# --- láminas recortadas: 22 hojas (4 por lámina), 23 palma / pino / hierba / helecho ---
S2=2
def hoja(img,al,x,y,l,w,an,c):
    t=np.linspace(0,1,14);pe=np.sin(np.pi*t**.8)*w/2;a=np.stack([t*l,pe],1);b=np.stack([t[::-1]*l,-pe[::-1]],1);p=np.concatenate([a,b]);ca,sa=np.cos(an),np.sin(an);q=np.stack([x+p[:,0]*ca-p[:,1]*sa,y+p[:,0]*sa+p[:,1]*ca],1)
    cv2.fillPoly(img,[np.round(q*16).astype(np.int32)],c,cv2.LINE_AA,4);cv2.fillPoly(al,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4)
    m=np.array([[x,y],[x+l*.9*ca,y+l*.9*sa]]);cv2.line(img,tuple(np.round(m[0]*16).astype(int)),tuple(np.round(m[1]*16).astype(int)),tuple(float(min(255,v*1.18)) for v in c),2,cv2.LINE_AA,4)
def ramo(cx,cy,rad,n,seed,lmin,lmax,osc,cla,flor=None):
    im=np.zeros((g,g,3),np.uint8);al=np.zeros((g,g),np.uint8);im[:]=np.array(osc)*255;r=np.random.default_rng(seed)
    for i in range(n):
        t=i/n;a=r.uniform(0,6.283);d=rad*np.sqrt(r.uniform(0,1))*(1.0-.25*t)*(1+.12*np.sin(a*5+seed));x=cx+np.cos(a)*d;y=cy+np.sin(a)*d*.92;lum=np.clip(.25+.55*t+(cy-y)/rad*.28+r.uniform(-.12,.12),0,1);c=(np.array(osc)*(1-lum)+np.array(cla)*lum)*255
        l=r.uniform(lmin,lmax);an=a+r.uniform(-1.1,1.1)
        x=np.clip(x,10+l*max(0,-np.cos(an)),g-10-l*max(0,np.cos(an)));y=np.clip(y,10+l*max(0,-np.sin(an)),g-10-l*max(0,np.sin(an)));hoja(im,al,x,y,l,l*.52,an,tuple(float(v) for v in c))
    if flor:
        for i in range(26):
            a=r.uniform(0,6.283);d=rad*.8*np.sqrt(r.uniform(0,1));p=(int(cx+np.cos(a)*d),int(cy+np.sin(a)*d*.9))
            for k in range(5):cv2.circle(im,(int(p[0]+np.cos(k*1.257)*9),int(p[1]+np.sin(k*1.257)*9)),8,(238,236,230),-1,cv2.LINE_AA)
            cv2.circle(im,p,5,(240,205,90),-1,cv2.LINE_AA)
    return im,al
def junta(L):
    c=np.zeros((N,N,3),np.float32);a=np.zeros((N,N),np.float32)
    for i,(im,al) in enumerate(L):y,x=i//2*g,i%2*g;c[y:y+g,x:x+g]=im/255.;a[y:y+g,x:x+g]=al/255.
    k=a[...,None];s=c*k;w=k.copy() # color bajo el recorte, para que los bordes no salgan oscuros
    for q in(4,12,30):
        f=cv2.GaussianBlur(s,(0,0),q);b=cv2.GaussianBlur(w,(0,0),q)[...,None] if w.ndim==2 or w.shape[2]==1 else 0;c=np.where(w>.5,c,np.where(b>.02,f/np.maximum(b,1e-3),c))
    return c,a
osc,cla=(.36,.41,.30),(.90,.95,.78)
T[26],A[26]=junta([ramo(256,256,215,230,1,62,96,osc,cla),ramo(256,256,205,300,2,46,74,osc,cla),ramo(256,262,215,190,3,70,104,osc,cla),ramo(256,262,205,210,4,54,80,(.34,.46,.26),(.72,.86,.50),1)])
def fronda():
    im=np.zeros((g,g,3),np.uint8);al=np.zeros((g,g),np.uint8);im[:]=(110,120,88)
    for i in range(58):
        t=i/57;x=14+t*478;l=(60+175*np.sin(np.pi*min(1,t*.86+.12)))*(1-.35*t**4)
        for s in(-1,1):an=s*(1.18-.75*t);lum=.55+.30*t+(.16 if i%2 else 0);hoja(im,al,x,256,min(l,238/max(.2,abs(np.sin(an)))),17,an,tuple(float(v) for v in np.array([.86,.93,.72])*lum*255))
    cv2.line(im,(4,256),(500,256),(205,200,150),7,cv2.LINE_AA);cv2.line(al,(4,256),(500,256),255,7,cv2.LINE_AA);return im,al
def pinoR():
    im=np.zeros((g,g,3),np.uint8);al=np.zeros((g,g),np.uint8);im[:]=(80,92,66);r=np.random.default_rng(9)
    for b in range(15):
        y=30+b*31;L=70+b*11.5
        for s in(-1,1):
            for i in range(int(L/5)):
                x=256+s*i*5;yy=y+ (i*5)*.42;lum=.42+.4*(i*5/L)+r.uniform(-.08,.1);
                if yy<g-34:hoja(im,al,x,yy,34,8,np.pi/2-s*.55+r.uniform(-.4,.4),tuple(float(v) for v in np.array([.76,.90,.70])*lum*255))
    return im,al
def matojo(seed,n,alto,c0,c1):
    im=np.zeros((g,g,3),np.uint8);al=np.zeros((g,g),np.uint8);im[:]=np.array(c0)*255;r=np.random.default_rng(seed)
    for i in range(n):
        x=256+r.normal()*70;h=alto*r.uniform(.55,1);b=(x-256)*.9+r.uniform(-70,70);t=np.linspace(0,1,12);w=11*(1-t)+1;cx=np.clip(x+b*t**1.8,8,g-8);cy=g-4-h*t;p=np.concatenate([np.stack([cx-w,cy],1),np.stack([cx+w,cy],1)[::-1]]);lum=r.uniform(0,1);c=tuple(float(v) for v in(np.array(c0)*(1-lum)+np.array(c1)*lum)*255);cv2.fillPoly(im,[np.round(p*16).astype(np.int32)],c,cv2.LINE_AA,4);cv2.fillPoly(al,[np.round(p*16).astype(np.int32)],255,cv2.LINE_AA,4)
    f=np.linspace(1,.55,g)[:,None,None];return (im*f).astype(np.uint8),al
T[27],A[27]=junta([fronda(),pinoR(),matojo(3,75,470,(.55,.62,.38),(.93,.97,.70)),matojo(8,60,400,(.62,.50,.36),(.95,.80,.62))])
# ================= TEXTURAS CON MÁS DETALLE (29 dic 2026): menos pincel y más material de verdad =================
def grano(seed,a=.012):return ru(1.0,seed)[...,None]*a
def relieve(h,k):return lis(1+np.clip((np.roll(h,2,0)-np.roll(h,-2,0))*-k+(np.roll(h,2,1)-np.roll(h,-2,1))*-k*.7,-.35,.35))
def rayas_agua(seed,k=1.):return np.clip(ss(.7,2.4,ru(5,seed,110)*.8+ru(14,seed+1,150)*.6)*k,0,1)
def pelos(seed,n,largo=420): # grietas muy finas
    im=np.zeros((N*3,N*3),np.uint8);r=np.random.default_rng(seed)
    for i in range(n):
        x,y=r.uniform(N,2*N,2);an=r.uniform(0,6.28);l=largo*r.uniform(.4,1)
        while l>0:st=r.uniform(8,20);nx,ny=x+np.cos(an)*st,y+np.sin(an)*st;cv2.line(im,(int(x),int(y)),(int(nx),int(ny)),255,1,cv2.LINE_AA);x,y=nx,ny;an+=r.uniform(-.55,.55);l-=st
    q=np.zeros((N,N),np.float32)
    for i in range(3):
        for j in range(3):q=np.maximum(q,im[i*N:i*N+N,j*N:j*N+N]/255.)
    return q
# 7 estuco pintado: llana, remiendos de otro tono, agua que chorrea, grietas finas y picaduras
ll=ru(9,401,30)*.6+ru(30,402,9)*.5;h=ll*.5+ru(1.6,403)*.55+fb(7,3,404)*.4;g=lis(.93+fb(75,4,405)*.022+ll*.010)
r=np.random.default_rng(406)
for i in range(5):
    x,y,w,hh=int(r.uniform(0,N)),int(r.uniform(0,N)),int(r.uniform(150,330)),int(r.uniform(90,240));m=np.zeros((N,N),np.float32);m[np.ix_((np.arange(hh)+y)%N,(np.arange(w)+x)%N)]=1;m=ss(.42,.58,gf(m,9,mode='wrap')+ru(9,410+i)*.05);g*=lis(1+m*r.uniform(-.055,.045))
g=g*relieve(h,.020);ch=rayas_agua(420,.8);g=mz(g,g*np.array([.80,.775,.72]),ch*.55);g*=lis(1-pelos(423,9)*.30);pic=ss(2.5,2.75,ru(3.2,424)+.4*fb(40,3,425));g=mz(g,np.array([.62,.59,.54]),pic*.8);T[7]=np.clip(g*np.array([1,.992,.972])+grano(426),0,1)
# 1 hormigón: poros, juntas del encofrado y manchas
h=ru(1.8,431)*.5+fb(9,3,432)*.5;por=ss(2.35,2.6,ru(2.6,433));g=lis(.84+fb(80,5,434)*.040)*relieve(h,.030);g=mz(g,g*np.array([.72,.69,.62]),rayas_agua(435,.9)*.6);g*=lis(1-por*.35-pelos(436,8)*.35);j=((Y%512<4)|(X%512<4));g[j]*=.70;g[(Y%512>=4)&(Y%512<8)]*=1.07;T[1]=np.clip(g*np.array([1,.985,.95])+grano(437,.016),0,1)
# 2 zinc: onda marcada, solape entre planchas, clavos y óxido que baja de ellos
fz=X/N*2*np.pi*20;w=np.cos(fz);g=lis(.66+.20*w+.10*np.clip(w,0,1)**6+fb(90,3,441)*.03+ru(60,442,2)*.012);y5=Y%512;g*=lis(1-.45*np.exp(-y5/9.)+.10*np.exp(-((y5-16)/7.)**2));ox=np.zeros((N,N),np.float32);r=np.random.default_rng(443)
for yy in(30,286,542,798):
    for c in range(1,20,3):
        x=int((c)*N/20);cv2.circle(ox,(x,yy),5,1.,-1);
        if r.uniform()<.75:l=int(r.uniform(40,200));ww=int(r.uniform(3,9));cv2.line(ox,(x,yy),(x,min(N-1,yy+l)),float(r.uniform(.4,.9)),ww)
ox=np.clip(gf(ox,(9,2.2),mode='wrap')*1.6+ss(1.0,2.3,fb(55,5,444)+.5*ru(3,445,60))*.75+np.exp(-((y5-505)/14.)**2)*.35*ss(-.5,1.,fb(30,3,446)),0,1);T[2]=np.clip(mz(g,np.array([.46,.25,.14])*(.62+.42*(w[...,None]*.5+.5))+fb(12,3,447)[...,None]*.03,ox*.85)+grano(448),0,1)
for yy in(30,286,542,798):
    for c in range(1,20,3):cv2.circle(T[2],(int(c*N/20),yy),3,(.80,.78,.74),-1,cv2.LINE_AA)
# 15 teja de barro: canal y tapa, cada una con su tono, borde, sombra y hongo
nt=14;fi=9;H=N/fi;f=(Y*fi)//N;y=(Y-f*H)/H;ut=(X*nt/N)%1;ct=(X*nt)//N;r=np.random.default_rng(451);to=r.uniform(.70,1.10,(fi,nt));hu=r.uniform(-1,1,(fi,nt));tap=ut<.60;ur=np.where(tap,ut/.60,(ut-.60)/.40);alt=np.where(tap,np.sin(ur*np.pi),-.55*np.sin(ur*np.pi));lum=np.where(tap,.52+.56*np.sin(np.clip(ur*1.04-.02,0,1)*np.pi)**.8-.16*(ur-.42),.34+.20*np.sin(ur*np.pi));yb=y+.05*np.where(tap,-np.sin(ur*np.pi),np.sin(ur*np.pi));bord=np.exp(-((yb-.055)/.028)**2);somb=np.exp(-np.clip(yb,0,1)/.05)*.75+np.exp(-np.clip(yb,0,1)/.22)*.22
g=lis(lum*to[f,ct]);g*=np.stack([1+.015*hu[f,ct],.99-.02*hu[f,ct],.95-.035*hu[f,ct]],-1);g*=lis(1-somb*(yb<.5)+bord*.20)+fb(14,4,452)[...,None]*.035;ho=ss(.7,2.0,fb(60,5,453)+.5*ru(4,454))*np.where(tap,.55,.9);g=mz(g,np.array([.30,.29,.22])*lis(.7+.4*lum),ho*.75);T[15]=np.clip(g*1.06+grano(455,.018),0,1)
# 18 y 3: tablas con veta, clavos y pintura gastada en los bordes
def tablas2(n,seed,som_,gas):
    H=N/n;f=(Y*n)//N;y=Y-f*H;r=np.random.default_rng(seed);b=r.uniform(.84,1.05,n)[f];off=r.integers(0,N,n)[f];xo=(X+off)%N
    v=ru(3.2,seed+1,.7) if 0 else gf(np.random.default_rng(seed+1).standard_normal((N,N)).astype(np.float32),(.9,42),mode='wrap');v=(v-v.mean())/v.std();v=v[(Y+f*37)%N,xo];v2=gf(np.random.default_rng(seed+2).standard_normal((N,N)).astype(np.float32),(3.5,90),mode='wrap');v2=(v2/v2.std())[(Y+f*91)%N,xo];g=lis(b*(.90+v*.030+v2*.045));g*=np.array([1,.975,.94])
    g*=lis(1-som_*np.exp(-y/(H*.05))-.14*ss(H*.72,H,y)+.12*np.exp(-((y-H*.15)/(H*.045))**2));g[xo<5]*=.5
    pe=ss(.9,1.5,fb(26,5,seed+3)+v*.35+1.3*np.exp(-(H-y)/(H*.10)))*gas;g=mz(g,np.array([.66,.60,.52])*lis(b*(.80+v*.05)),pe)
    for i in range(n):
        for x in range(64,N,256):cv2.circle(g,(int((x-off[int(i*H)+2,0])%N),int(i*H+H*.5)),4,(.42,.38,.34),-1,cv2.LINE_AA)
    return np.clip(g+grano(seed+5),0,1),pe
T[18],_=tablas2(9,461,.62,.75);T[3],_=tablas2(12,471,.50,.25)
# 4, 16 y 19: más grano y relieve sobre los bloques
for i,s_,k in((4,481,.030),(16,484,.040),(19,487,.026)):T[i]=np.clip(T[i]*relieve(ru(2.2,s_)*.6+fb(10,3,s_+1)*.6,k)*(1-rayas_agua(s_+2,.6)[...,None]*.12)+grano(s_+2,.018),0,1)
# 12 corteza: grietas hondas a lo largo
a1=ru(5.5,491,46)+.5*ru(2.4,492,20)+.35*ru(14,493,9);cr=np.exp(-(np.abs(a1)/.30)**1.4);pl=ru(2.0,494,14);g=lis(.80+a1*.05+pl*.045-cr*.42);g*=np.array([1,.94,.86]);g=mz(g,np.array([.52,.55,.40]),ss(.9,2.2,fb(60,4,495))*.35);T[12]=np.clip(g*relieve(-cr*2+pl*.4,.05)+grano(496,.02),0,1)
# 20 ventanas: un poco de polvo y agua debajo, sin tocar lo que se pinta
pv=ss(.4,2.2,fb(40,4,498)+ru(6,499,60)*.6);T[20]=np.clip(mz(T[20],T[20]*np.array([.80,.76,.68]),pv*.35),0,1);T[21]=np.clip(mz(T[21],T[21]*np.array([.80,.76,.68]),np.roll(pv,300,1)*.35),0,1)
g=N//2
# --- follaje: ramitas con hojas pequeñas, más oscuras adentro y abajo ---
def hoja2(im,al,x,y,l,w,an,c,cur=0.):
    t=np.linspace(0,1,9);pe=np.sin(np.pi*t**.75)*w/2;ej=np.stack([t*l,cur*l*(t*t)],1);a=ej+np.stack([0*t,pe],1);b=(ej-np.stack([0*t,pe],1))[::-1];ca,sa=np.cos(an),np.sin(an);R_=np.array([[ca,sa],[-sa,ca]]);o=np.array([x,y]);P=lambda q:np.round((q@R_+o)*16).astype(np.int32)
    cv2.fillPoly(im,[P(np.concatenate([a,b]))],tuple(float(v) for v in c),cv2.LINE_AA,4);cv2.fillPoly(al,[P(np.concatenate([a,b]))],255,cv2.LINE_AA,4);cv2.fillPoly(im,[P(np.concatenate([ej,b]))],tuple(float(v*.80) for v in c),cv2.LINE_AA,4);cv2.polylines(im,[P(ej)],False,tuple(float(min(255,v*1.22+8)) for v in c),1,cv2.LINE_AA,4)
def follaje(seed,ramas,largo,ancho,osc,cla,caida=.25,rad=238,paso=.55,flor=None,amar=(.92,.88,.52)):
    im=np.zeros((g2,g2,3),np.uint8);al=np.zeros((g2,g2),np.uint8);im[:]=np.array(osc)*255*.8;r=np.random.default_rng(seed);cx,cy=256,262;L=[]
    for k in range(ramas):
        an=r.uniform(0,6.283);R1=rad*r.uniform(.62,1.0);q0=r.uniform(0,.35)*rad;x,y=cx+np.cos(an)*q0*.6,cy+np.sin(an)*q0*.6;d=an+r.uniform(-.5,.5);n=int(R1/(largo*paso));pr=k/ramas;pts=[(x,y)]
        for i in range(n):
            d+=r.uniform(-.16,.16)+caida*.10*np.cos(d);x+=np.cos(d)*largo*paso;y+=np.sin(d)*largo*paso
            if np.hypot(x-cx,y-cy)>rad:break
            pts.append((x,y))
        L.append((pr,pts,d))
    for pr,pts,_ in L:
        cv2.polylines(im,[np.round(np.array(pts)*16).astype(np.int32)],False,(84,70,52),3,cv2.LINE_AA,4);cv2.polylines(al,[np.round(np.array(pts)*16).astype(np.int32)],False,255,3,cv2.LINE_AA,4)
        for i,(x,y) in enumerate(pts):
            d=np.arctan2(y-pts[i-1][1],x-pts[i-1][0]) if i else np.arctan2(pts[-1][1]-y,pts[-1][0]-x)
            for s in((-1,1) if i<len(pts)-1 else(-1,0,1)):
                l=largo*r.uniform(.75,1.15);a=d+s*r.uniform(.65,1.15)+r.uniform(-.2,.2);ex,ey=x+np.cos(a)*l,y+np.sin(a)*l
                if not(6<ex<g2-6 and 6<ey<g2-6):continue
                lum=np.clip(.10+.62*pr+(cy-y)/rad*.22+i/len(pts)*.16+r.uniform(-.13,.13),0,1);c=np.array(osc)*(1-lum)+np.array(cla)*lum;c=c*(1-(am:=max(0,r.uniform(-.9,.35))))+np.array(amar)*am;hoja2(im,al,x,y,l,l*ancho*r.uniform(.85,1.1),a,c*255,r.uniform(-.12,.12))
        if flor and pr>.25:
            for i in range(flor[1]):
                x,y=pts[int(r.integers(0,len(pts)))];x+=r.uniform(-24,24);y+=r.uniform(-24,24)
                if not(20<x<g2-20 and 20<y<g2-20):continue
                b=np.array(flor[0][int(r.integers(0,len(flor[0])))])*(.62+.38*np.clip(pr+(cy-y)/rad*.3,0,1))*255
                for q in range(5):a=q*1.257+r.uniform(0,.6);hoja2(im,al,x,y,flor[2]*r.uniform(.8,1.2),flor[2]*.72,a,b)
    return im,al
g2=512
T[26],A[26]=junta([follaje(501,46,34,.50,(.20,.26,.14),(.78,.84,.50)),follaje(502,54,28,.46,(.19,.25,.15),(.72,.80,.48)),follaje(503,40,40,.40,(.17,.23,.13),(.70,.78,.44),.6),follaje(504,34,34,.44,(.22,.30,.15),(.66,.78,.40),.2,215,.6,([(.95,.93,.86),(.93,.62,.70),(.95,.80,.35)],3,12))])
def coco(seed=511,n=78,dens=1.): # hoja de palma: hojillas finas, algunas dobladas o partidas
    im=np.zeros((g2,g2,3),np.uint8);al=np.zeros((g2,g2),np.uint8);im[:]=(74,84,48);r=np.random.default_rng(seed)
    for i in range(n):
        t=i/(n-1);x=10+t*486
        for s in(-1,1):
            if r.uniform()<.05:continue
            an=s*(1.22-.80*t+r.uniform(-.09,.09));l=(70+178*np.sin(np.pi*min(1,t*.84+.13)))*(1-.45*t**4)*r.uniform(.86,1.04);l=min(l,244/max(.2,abs(np.sin(an))));lum=np.clip(.42+.34*t+r.uniform(-.16,.16)+(.10 if s<0 else 0),0,1);c=np.array([.30,.36,.17])*(1-lum)+np.array([.84,.88,.54])*lum
            if r.uniform()<.10:c=c*.5+np.array([.80,.68,.40])*.5
            hoja2(im,al,x,256,l,11.5*dens,an,c*255,-s*.10*r.uniform(.4,1.4))
    cv2.line(im,(2,256),(506,256),(196,186,120),8,cv2.LINE_AA);cv2.line(im,(2,253),(506,254),(226,218,160),2,cv2.LINE_AA);cv2.line(al,(2,256),(506,256),255,7,cv2.LINE_AA);return im,al
def pino2():
    im=np.zeros((g2,g2,3),np.uint8);al=np.zeros((g2,g2),np.uint8);im[:]=(46,58,38);r=np.random.default_rng(521);F=[]
    for b in range(13):
        y=22+b*35;Lb=(46+b*14.5)*1.0
        for s in(-1,1):
            q=Lb*r.uniform(.82,1.08);F.append((y+r.uniform(-9,9),s,q))
    for y,s,q in F:
        m=max(4,int(q/9));cv2.line(im,(256,int(y)),(int(256+s*q),int(y+q*.40)),(92,74,54),4,cv2.LINE_AA);cv2.line(al,(256,int(y)),(int(256+s*q),int(y+q*.40)),255,4,cv2.LINE_AA)
        for i in range(m*9):
            u=r.uniform(.04,1.03);x=256+s*q*u;yy=y+q*u*.40;a=(0 if s>0 else np.pi)+s*.38+r.uniform(-1.25,1.25);l=r.uniform(17,30);ex,ey=x+np.cos(a)*l,yy+np.sin(a)*l
            if not(4<ex<g2-4 and 4<ey<g2-6):continue
            lum=np.clip(.16+.58*u+r.uniform(-.18,.20)-(.18 if np.sin(a)>.4 else 0),0,1);c=np.array([.20,.28,.16])*(1-lum)+np.array([.66,.78,.46])*lum;hoja2(im,al,x,yy,l,4.2,a,c*255)
    cv2.line(im,(256,8),(256,490),(88,70,50),7);cv2.line(al,(256,8),(256,490),255,7);return im,al
T[27],A[27]=junta([coco(),pino2(),matojo(3,130,470,(.34,.40,.18),(.86,.90,.56)),matojo(8,105,400,(.44,.34,.22),(.93,.80,.58))])
def platano():
    im=np.zeros((g2,g2,3),np.uint8);al=np.zeros((g2,g2),np.uint8);im[:]=(80,96,44);r=np.random.default_rng(531);x=np.arange(6,506);t=(x-6)/500.
    for s in(-1,1):
        w=(238*np.sin(np.pi*np.clip(t*.93+.05,0,1))**.55);corte=np.zeros(500)
        for k in range(17):c0=int(r.uniform(20,480));wd=int(r.uniform(3,9));corte[c0:c0+wd]=np.maximum(corte[c0:c0+wd],r.uniform(.35,.92))
        for i,xx in enumerate(x):
            q=w[i]*(1-corte[i]*1.0)*(1+.02*np.sin(i*.6));sl=.32
            lum=.58+.20*np.sin(i*.42)+.10*np.sin(i*1.7)+(.10 if s<0 else -.04);c=np.clip(np.array([.40,.50,.18])*(1-lum)+np.array([.78,.86,.42])*lum,0,1)*255
            p0=(int(xx),256);p1=(int(min(508,xx+q*sl)),int(256+s*q));cv2.line(im,p0,p1,tuple(float(v) for v in c),2,cv2.LINE_AA);cv2.line(al,p0,p1,255,2,cv2.LINE_AA)
    e=ss(200,240,np.abs(np.mgrid[0:g2,0:g2][0]-256));im=(im*(1-.25*e[...,None])+np.array([150,120,60])*.25*e[...,None]).astype(np.uint8);cv2.line(im,(0,256),(508,256),(206,210,140),9,cv2.LINE_AA);cv2.line(al,(0,256),(508,256),255,9,cv2.LINE_AA);return im,al
# 30: flamboyán en flor, almendro o mango de hoja grande, trinitaria morada, hoja de plátano
T[30],A[30]=junta([follaje(541,50,22,.34,(.22,.28,.12),(.66,.76,.38),.2,238,.62,([(.92,.20,.08),(.97,.27,.08),(.78,.10,.06)],22,17)),follaje(542,30,62,.42,(.13,.20,.10),(.60,.72,.36),.5,232,.42),follaje(543,46,24,.52,(.20,.28,.13),(.62,.74,.38),.5,232,.6,([(.86,.22,.58),(.94,.36,.68),(.72,.14,.48)],6,13)),platano()])
# ================= LO VIEJO Y ARRUINADO (zonas de peligro) =================
def grie(seed,n,largo=520):
    im=np.zeros((N*3,N*3),np.uint8);r=np.random.default_rng(seed)
    def rama(x,y,an,l,w):
        while l>0:
            s=r.uniform(14,34);nx=x+np.cos(an)*s;ny=y+np.sin(an)*s;cv2.line(im,(int(x),int(y)),(int(nx),int(ny)),255,max(1,int(w)),cv2.LINE_AA)
            if r.uniform()<.13 and w>1.4:rama(nx,ny,an+r.choice([-1,1])*r.uniform(.5,1.1),l*.5,w*.6)
            x,y=nx,ny;an+=r.uniform(-.5,.5);l-=s;w*=.985
    for i in range(n):rama(r.uniform(N,2*N),r.uniform(N,2*N),r.uniform(0,6.28),largo*r.uniform(.5,1),r.uniform(2,4.5))
    q=np.zeros((N,N),np.float32)
    for i in range(3):
        for j in range(3):q=np.maximum(q,im[i*N:i*N+N,j*N:j*N+N]/255.)
    return q
# 22 estuco viejo: pintura gastada, humedad que baja, pedazos caídos con el ladrillo a la vista. A = cuánto se pinta del color de la casa
f1=fb(95,5,301)+.35*fb(22,4,302);hue=ss(1.15,1.24,f1);med=ss(.80,.88,f1);hum=ss(.3,1.9,ru(16,303,150)*.8+fb(80,3,304)*.7);suc=ss(.1,1.8,fb(130,4,305));gt=grie(306,7)
pin=lis(.90+fb(60,4,307)*.035)*np.array([1,.985,.95]);pin=mz(pin,np.array([.46,.44,.36]),hum*.62);pin=mz(pin,np.array([.52,.46,.36]),suc*.35);pin*=lis(1-gt*.62)
ced=lis(.66+fb(16,4,308)*.05)*np.array([1,.95,.86]);lad=np.roll(T[4],37,0)*np.array([.70,.42,.31])*(.80+.12*fb(40,3,309))[...,None]
g=mz(pin,ced,med);g=mz(g,lad,hue);bor=np.clip(np.roll(hue,7,0)-hue,0,1)*.0+np.clip(np.roll(hue,(-9,-6),(0,1))-hue,0,1);g*=lis(1-.0*bor);somh=np.clip(hue-np.roll(hue,(-10,-6),(0,1)),0,1);g*=lis(1-.55*somh);luz=np.clip(np.roll(med,(4,3),(0,1))-med,0,1);g=np.clip(g*(1+.18*luz[...,None]),0,1)
T[22]=pinta(g,6,.10);A[22]=np.clip(1-med*.85-hue-hum*.25,0,1)
# 23 tablas viejas: pintura saltada y alguna tabla caída
q=T[18].copy();H=N/9;f=(Y*9)//N;pel=ss(.2,.5,fb(34,5,311,.6)+ru(3,312,30)*.35);gris=np.array([.55,.50,.44])*lis(.80+ru(2,313,60)*.10);g=mz(q*lis(1-ss(.4,2,fb(80,4,314))*.35),q*gris*1.05,pel*.9)
r=np.random.default_rng(315);fal=np.zeros((N,N),np.float32)
for k,(i,x0,l) in enumerate([(2,120,260),(5,640,330),(7,300,150)]):y0,y1=int(i*H)+6,int((i+1)*H)-4;fal[y0:y1,x0:x0+l]=1
dien=fal*(1-0);edge=ru(5,316)*5;fal=(cv2.GaussianBlur(fal,(0,0),1.2)>.5).astype(np.float32);g=mz(g,np.array([.07,.06,.055])*lis(1+0*Y),fal);T[23]=pinta(g,6,.10);A[23]=np.clip(1-pel*.8-fal,0,1)
g=N//2
def ensucia(q,a,seed,k=1.):
    ch=ss(.2,2.0,ru(7,seed,70)*.7+fb(50,4,seed+1)*.8)*k;mu=ss(1.0,2.2,fb(24,5,seed+2))*k;o=mz(q,q*np.array([.42,.36,.27]),ch*.75);o=mz(o,q*np.array([.62,.55,.44])*.8,mu*.6);return o,np.clip(a*(1-ch*.5),0,1)
def roto(q,x,y,w,h,seed,osc=(.05,.055,.06)): # vidrio roto: hueco oscuro con picos
    r=np.random.default_rng(seed);x,y,w,h=map(int,(x,y,w,h));cx,cy=x+w*r.uniform(.35,.65),y+h*r.uniform(.35,.65);p=[]
    n=16
    for i in range(n):a=i/n*6.283;d=(1.02 if i%2 else r.uniform(.45,.80));p.append((cx+np.cos(a)*w*.62*d,cy+np.sin(a)*h*.62*d))
    m=np.zeros((N,N),np.uint8);cv2.fillPoly(m,[np.array(p,np.int32)],255,cv2.LINE_AA);k=np.zeros((N,N),np.uint8);k[y:y+h,x:x+w]=255;m=(m/255.)*(k/255.);b=cv2.dilate(m.astype(np.float32),np.ones((5,5)))*(k/255.)-m;q[:]=mz(q,np.array([.75,.85,.88])*lis(1+0*Y),np.clip(b,0,1)*.7);q[:]=mz(q,np.array(osc)*lis(1+.6*(Y%512)/512),m)
def tabla(q,a,x,y,w,h,an,to=.9,cl=0):
    p=cv2.boxPoints(((x,y),(w,h),an)).astype(np.int32);mk=np.zeros((N,N),np.uint8);cv2.fillConvexPoly(mk,p,255);sm=(np.roll(mk,(14,8),(0,1))>0)&~(mk>0);cx0,cy0=int(x//512*512),int(y//512*512);lim=np.zeros((N,N),bool);lim[cy0:cy0+512,cx0:cx0+512]=1;q[sm&lim]*=.5;t=(mk>0)&lim;q[t]=(T[18][Y%113+452,(X*1)%N]*np.array([.62,.47,.33])*to)[t];a[t]=0
V=T[20].copy();Av=A[20].copy()
for i,(x,y,w,h) in enumerate([(129,56,121,124),(266,192,112,138),(129,342,121,138)]):roto(V,x,y,w,h,320+i)
V[28:492,390:506]=V[28:492,390:506]*0+np.array([.42,.36,.28])*(.9+.1*T[7][28:492,390:506]);Av[28:492,390:506]=0;tabla(V,Av,452,300,116,250,17,.95) # una persiana se cayó
roto(V,g+24,30,148,315,330);roto(V,g+186,30,146,315,331);roto(V,g+186,364,146,124,333)
roto(V,g+48,g+54,190,105,334);roto(V,g+270,g+180,190,66,335);roto(V,g+48,g+276,190,86,336);roto(V,g+270,g+54,190,105,337);tabla(V,Av,g+250,g+300,560,70,-24,.95);tabla(V,Av,g+260,g+130,560,64,9,.85)
T[24],A[24]=ensucia(V,Av,340);A[24]=np.where(Y<0,0,A[24])
Q=T[21].copy();Aq=A[21].copy()
Q[330:470,300:440]=np.array([.05,.05,.05]);Aq[330:470,300:440]=0;tabla(Q,Aq,250,215,470,64,-14,.9)
roto(Q,g+90,72,158,190,350);roto(Q,g+264,72,158,190,351);tabla(Q,Aq,g+256,330,440,60,11,.9);tabla(Q,Aq,g+256,430,440,60,-6,.8)
ox=ss(-.1,1.5,fb(60,5,352)+.4*ru(4,353,50));m=np.zeros((N,N),bool);m[g:,:g]=1;Q=np.where(m[...,None],mz(Q,Q*np.array([.62,.36,.22]),ox*.9),Q);Aq=np.where(m,Aq*(1-ox*.85),Aq)
Q[g+30:g+330,g+30:N-30]*=.45;roto(Q,g+30,g+30,g-60,300,354);tabla(Q,Aq,g+256,g+120,520,66,-8,.95);tabla(Q,Aq,g+256,g+235,520,66,6,.85)
cv2.setRNGSeed(3);gra=np.zeros((N,N),np.uint8)
cv2.putText(gra,'FUERA',(60,g+260),cv2.FONT_HERSHEY_SCRIPT_COMPLEX,3.6,255,16,cv2.LINE_AA);gm=cv2.GaussianBlur(gra,(0,0),2.5)/255.;Q=mz(Q,np.array([.55,.10,.08]),gm*.85);Aq*=1-gm
T[25],A[25]=ensucia(Q,Aq,356)
# 29 zinc podrido
ox=ss(-.5,1.3,fb(70,5,361)+.55*ru(4,362,60));w=.5+.5*np.cos(X/N*2*np.pi*20);T[29]=mz(T[2]*.86,np.stack([.50+.10*w,.27+.07*w,.15+.05*w],-1)*(.75+.2*fb(20,4,363))[...,None].clip(.5,1.3),ox*.88);hu=ss(1.75,1.85,fb(40,5,364));T[29]=mz(T[29],np.array([.08,.06,.05]),hu);A[29]=1-ox*.45-hu*.5
# 28 calcomanías: enredadera que cuelga, grafiti, pared rota, basura del suelo
def enre():
    im=np.zeros((g,g,3),np.uint8);al=np.zeros((g,g),np.uint8);im[:]=(70,84,48);r=np.random.default_rng(4)
    for k in range(17):
        x=r.uniform(20,g-20);L=r.uniform(120,480)*(1-abs(x-256)/500);y=2
        while y<L:
            nx=np.clip(x+r.uniform(-7,7),14,g-14);cv2.line(al,(int(x),int(y)),(int(nx),int(y+9)),255,3);cv2.line(im,(int(x),int(y)),(int(nx),int(y+9)),(80,66,44),3);x=nx;y+=9
            for s in(-1,1):
                if r.uniform()<.8:l=r.uniform(20,36)*(1-.4*y/500);lum=r.uniform(.35,1)*(1-.3*y/500);hoja(im,al,x,y,l,l*.72,np.pi/2+s*r.uniform(.3,1.4),tuple(float(v) for v in np.array([.60,.74,.36])*lum*255))
    return im,al
def graf():
    im=np.zeros((g,g,3),np.uint8);al=np.zeros((g,g),np.uint8);im[:]=(150,40,32)
    for t,y,s,c,w in[('NO HAY',210,3.3,(168,44,34),15),('SALIDA',330,3.3,(168,44,34),15)]:
        for m,v in((im,c),(al,255)):cv2.putText(m,t,(26,y),cv2.FONT_HERSHEY_DUPLEX,s,v,w,cv2.LINE_AA)
    r=np.random.default_rng(6)
    for i in range(12):x=int(r.uniform(40,470));y=int(r.choice([212,332]));cv2.line(al,(x,y-10),(x,y+int(r.uniform(15,80))),255,3)
    cv2.line(im,(40,392),(470,376),(40,44,48),13);cv2.line(al,(40,392),(470,376),255,13);return im,al
def hoyo():
    yy,xx=np.mgrid[0:g,0:g];n=cv2.resize(fb(60,5,371)[:g,:g],(g,g));d=np.hypot((xx-256)/215,(yy-256)/190)+n*.13;k1=ss(.80,.78,d);k2=ss(.98,.96,d);br=np.roll(T[4],20,0)[:g,:g]*np.array([.66,.38,.28]);ce=T[1][:g,:g]*np.array([.66,.62,.55]);dd=ss(.42,.38,d);c=mz(ce,br,k1);c=mz(c,np.array([.05,.045,.04]),dd);som1=np.clip(k1-np.roll(k1,(-10,-7),(0,1)),0,1)+np.clip(dd-np.roll(dd,(-12,-8),(0,1)),0,1);c*=lis(1-.5*np.clip(som1,0,1));return (np.clip(c,0,1)*255).astype(np.uint8),(k2*255).astype(np.uint8)
def basu():
    im=np.zeros((g,g,3),np.uint8);al=np.zeros((g,g),np.uint8);im[:]=(150,140,120);r=np.random.default_rng(8)
    for i in range(46):
        x,y=r.uniform(40,470),r.uniform(40,470);k=r.uniform();c=[(214,208,192),(188,176,150),(122,104,78),(96,120,132),(150,62,48)][int(r.integers(0,5))]
        if k<.5:p=cv2.boxPoints(((x,y),(r.uniform(16,52),r.uniform(14,38)),r.uniform(0,180))).astype(np.int32);cv2.fillConvexPoly(im,p,tuple(int(v*r.uniform(.7,1)) for v in c),cv2.LINE_AA);cv2.fillConvexPoly(al,p,255,cv2.LINE_AA)
        else:l=r.uniform(18,34);hoja(im,al,x,y,l,l*.55,r.uniform(0,6.28),tuple(float(v) for v in np.array([.62,.46,.26])*r.uniform(.6,1.1)*255))
    return im,al
T[28],A[28]=junta([enre(),graf(),hoyo(),basu()])
# hoja de láminas de 5 a lo ancho y 6 a lo alto, de 512
nl=31;c=np.zeros((3584,2560,3),np.uint8);a=np.full((3584,2560),128,np.uint8)
LISO=set(range(20))|{22,23,29}
for i in range(nl):
    if i not in T:continue
    y,x=i//5*512,i%5*512;t=np.clip(T[i],0,1)
    t=t[::-1] if i in LISO else t
    t=cv2.resize(t.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)
    c[y:y+512,x:x+512]=t*255+.5
    if i in A:a[y:y+512,x:x+512]=cv2.resize(np.clip(A[i][::-1] if i in LISO else A[i],0,1).astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)*255
from PIL import Image
Image.fromarray(c).save(P+'tx_c.webp',quality=88,method=6);Image.fromarray(a).save(P+'tx_a.webp',quality=80,method=6)
cv2.imwrite('/tmp/tx.jpg',c[...,::-1])
