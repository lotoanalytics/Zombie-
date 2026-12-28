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
nl=30;c=np.zeros((3072,2560,3),np.uint8);a=np.full((3072,2560),128,np.uint8)
LISO=set(range(20))|{22,23,29}
for i in range(nl):
    if i not in T:continue
    y,x=i//5*512,i%5*512;t=np.clip(T[i],0,1)
    t=t[::-1] if i in LISO else t
    t=cv2.resize(t.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)
    c[y:y+512,x:x+512]=t*255+.5
    if i in A:a[y:y+512,x:x+512]=cv2.resize(np.clip(A[i][::-1] if i in LISO else A[i],0,1).astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)*255
from PIL import Image
Image.fromarray(c).save(P+'tx_c.webp',quality=86,method=6);Image.fromarray(a).save(P+'tx_a.webp',quality=80,method=6)
cv2.imwrite('/tmp/tx.jpg',c[...,::-1])
