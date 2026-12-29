src=open('/tmp/mapa.py').read().split("# 1. mapa entero")[0];exec(src)
import cv2
from scipy.ndimage import gaussian_filter,distance_transform_edt
random.seed(11);np.random.seed(11)
NOM={i:M[i] for i in M}
rd=np.load('/tmp/rd.npy').astype('f4')
def fr(W,H,esc,o=5):
    s=np.zeros((H,W),'f4');a=1;t=0
    for i in range(o):
        e=max(2,int(esc/2**i));s+=a*ruido(W,H,e);t+=a;a*=.5
    return s/t
def tierra(px0,py0,px1,py1,W,H,am):
    # forma del país ampliada: borde suave con recortes finos
    A=cv2.getAffineTransform(np.float32([[px0,py0],[px1,py0],[px0,py1]]),np.float32([[0,0],[W,0],[0,H]]));q=gaussian_filter(rd,.8);m=cv2.warpAffine(q,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);return m+(fr(W,H,W*.05)-.5)*am
def suelo(W,H,k,ar,monte):
    g=tapiz(IM['aeropuerto'],W,H,k,(300,50,440,190)).astype('f4');n=fr(W,H,190*k);h=gaussian_filter(fr(W,H,240*k,5),3*k)*monte
    gy,gx=np.gradient(h*300*k);luz=np.clip(1+(-gx*.75-gy*.75)*.5,.62,1.38)[...,None];g=g*np.array([.80,.80,.80])*(.82+.3*n[...,None]);a=np.array([190,152,100],'f4')*(.86+.22*ruido(W,H,max(2,int(5*k)))[...,None]);ar=np.clip(ar+(n-.5)*1.4,0,1)[...,None]*.92
    return(g*(1-ar)+a*ar)*luz
def agua(im,m,k,W,H):
    # m>.5 tierra. orilla de arena, agua clara y después honda
    t=m>.5;de=distance_transform_edt(~t)/k;dt=distance_transform_edt(t)/k;are=np.clip(1-(dt-5)/8,0,1)[...,None];im=im*(1-are)+np.array([224,204,156])*are
    p=np.clip(de/110,0,1)[...,None];w=np.array([62,170,172])*(1-p)+np.array([16,96,132])*p;w=w*(.94+.12*fr(W,H,26*k,3)[...,None]);es=(np.clip(1-abs(de-3)/3,0,1)*.6)[...,None];w=w*(1-es)+255*es
    return np.where(t[...,None],im,w),de,dt
# ---------- Santo Domingo ----------
k=1.3;Q=31.;PX=(330,214,414,268);TW,TH=(PX[2]-PX[0])*Q,(PX[3]-PX[1])*Q;W,H=int(TW*k),int(TH*k)
m=tierra(*PX,W,H,.30)
P={'chatarra':(330,190),'cuervo':(960,165),'trono':(1640,175),'oxido':(2280,200),'bosque':(690,480),'fortaleza':(1270,440),'barrio':(320,770),'autopista':(760,800),'hospital':(1180,790),'universidad':(1590,740),'base':(1990,700),'bunker':(2390,640),
 'ambar':(400,1130),'puerto':(800,1200),'colonial':(1160,1080),'faro':(1640,1080),'aeropuerto':(2010,1050),'puerto2':(2380,1100)}
col=lambda x:next(z for z in range(int(TH)-2,0,-1) if m[int(z*k),int(x*k)]>.5)
def rell(cx,cz,L):  # que la ciudad no caiga al agua
    y,x=np.mgrid[0:H,0:W]/k;d=np.maximum(abs(x-cx),abs(y-cz))-L-14;return np.clip(.5-d/18,0,1)
print({i:col(P[i][0]) for i in('ambar','puerto','colonial','faro','aeropuerto','puerto2')})
c=col(2380);P['puerto2']=(2380,c-56);P['puerto']=(800,col(800)-86);P['colonial']=(1160,col(1160)-122)
for i in P:
    if i not in('puerto2','puerto'):m=np.maximum(m,rell(*P[i],M[i]['L']))
yy,xx=np.mgrid[0:H,0:W]/k
norte=np.clip((330-yy)/160,0,1);d=np.hypot(xx-1270,yy-440);norte=np.maximum(norte,np.clip((170-d)/90,0,1))
im=suelo(W,H,k,norte*1.25,1.);im,de,dt=agua(im,m,k,W,H);im=Image.fromarray(np.clip(im,0,255).astype('u1'))
def cur(p,n=90):
    p=[np.array(q,'f8') for q in p];p=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]];o=[]
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        for t in np.linspace(0,1,n,endpoint=False):o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3))
    return[tuple(q) for q in o+[p[-2]]]
S4=lambda p:[(x*k,z*k) for x,z in p]
mar0=im.copy()
rio=cur([(1470,-40),(1455,230),(1475,440),(1395,610),(1385,790),(1425,930),(1395,1080),(1400,col(1400)+30)]);d=ImageDraw.Draw(im)
for w,co in((50,(206,190,140)),(38,(70,160,160)),(24,(40,132,146))):[d.ellipse((x*k-w*k/2,z*k-w*k/2,x*k+w*k/2,z*k+w*k/2),fill=co) for x,z in rio]
im.paste(mar0,(0,0),Image.fromarray(((m<=.5)*255).astype('u1')).filter(ImageFilter.GaussianBlur(3)))
LA={'N':(0,-1),'S':(0,1),'E':(1,0),'O':(-1,0)}
def bo(i,l,e=-5):
    if i=='ent':return(-20,770)
    if i=='barrio' and l in 'ES':return{'E':(462,783),'S':(336,912)}[l]
    a=LA[l];L=M[i]['L']+e;return(P[i][0]+a[0]*L,P[i][1]+a[1]*L)
def ruta(a,l,b,q):
    A,B=np.array(bo(a,l)),np.array(bo(b,q));u=np.array(LA[l]);v=np.array(LA[q]);D_=np.linalg.norm(B-A);r=D_*.45;o=[]
    s=np.array([-(B-A)[1],(B-A)[0]])/D_*random.uniform(-.10,.10)*D_
    for t in np.linspace(0,1,40):o.append(tuple((1-t)**3*A+3*(1-t)**2*t*(A+u*r)+3*(1-t)*t*t*(B+v*r)+t**3*B+s*np.sin(np.pi*t)**2))
    return o
RU=[('ent','E','barrio','O'),('barrio','E','autopista','O'),('autopista','E','hospital','O'),('hospital','E','universidad','O'),('universidad','E','base','O'),('base','E','bunker','O'),('autopista','N','bosque','S'),('bosque','O','chatarra','S'),('bosque','E','fortaleza','O'),('fortaleza','N','cuervo','S'),('fortaleza','E','trono','S'),('base','N','oxido','S'),('chatarra','E','cuervo','O'),('cuervo','E','trono','O'),('trono','E','oxido','O'),
 ('autopista','S','puerto','N'),('barrio','S','ambar','N'),('ambar','E','puerto','O'),('puerto','E','colonial','O'),('hospital','S','colonial','N'),('colonial','E','faro','O'),('faro','N','universidad','S'),('faro','E','aeropuerto','O'),('aeropuerto','N','base','S'),('aeropuerto','E','puerto2','N'),('puerto2','N','bunker','S')]
V=[ruta(*r) for r in RU]+[cur([(320+a,770+b) for a,b in q],12) for q in([(72,0),(108,5),(150,13)],[(0,72),(5,112),(17,150)])];vm=Image.new('L',(W,H),0);dv=ImageDraw.Draw(vm)
for v in V:dv.line(S4(v),fill=255,width=3)
dv.line(S4(rio),fill=255,width=int(36*k));dc=distance_transform_edt(np.asarray(vm)==0)/k
def cabe(x,z,g,v):
    if not(4<x<TW-4 and 4<z<TH-4):return False
    a,b=int(z*k),int(x*k);return m[a,b]>.5 and dt[a,b]>g*.6+8 and dc[a,b]>v and all(max(abs(x-u),abs(z-w))>M[i]['L']+g for i,(u,w) in P.items())
# ruinas: pedazos de los barrios viejos, comidos por el monte
rec=[('barrio',(165,165,335,335)),('barrio',(345,345,515,515)),('barrio',(165,345,335,515)),('hospital',(165,165,335,335)),('hospital',(370,350,540,520)),('autopista',(165,165,335,335)),('puerto',(165,345,335,515)),('cuervo',(720,300,900,470)),('oxido',(60,280,260,480))]
ru=[]
for _ in range(9000):
    if len(ru)>=44:break
    x,z=random.uniform(20,TW-20),random.uniform(20,TH-20);t=random.uniform(44,66)
    if cabe(x,z,t*.6,t*.5+8) and dc[int(z*k),int(x*k)]<120 and all(np.hypot(x-a,z-b)>105 for a,b,_ in ru):ru.append((x,z,t))
for x,z,t in ru:
    i,b=random.choice(rec[:7] if z>380 else rec[7:]);c=IM[i].crop(b).rotate(random.choice((0,0,90,180)));n=int(t*k);c=c.resize((n,n),1);a=np.asarray(c).astype('f4');a=(a*.80+a.mean(2,keepdims=True)*.14)*np.array([1.,.98,.9]);c=Image.fromarray(np.clip(a,0,255).astype('u1'))
    mk=np.zeros((n,n),'f4');mk[int(n*.06):int(n*.94),int(n*.06):int(n*.94)]=1;mk=gaussian_filter(mk,n*.03)*np.clip((fr(n,n,n*.35,3)-.22)*9,0,1);im.paste(c,(int(x*k-n/2),int(z*k-n/2)),Image.fromarray((mk*255).astype('u1')))
import json as J_
g_=10;ny,nx=int(TH//g_)+1,int(TW//g_)+1;sg=np.where(m>.5,dt,-de);SD=[[int(np.clip(round(float(sg[min(H-1,int(j*g_*k)),min(W-1,int(i*g_*k))])/2),-20,35)) for i in range(nx)] for j in range(ny)]
J_.dump({'P':{i:[round(a),round(b)] for i,(a,b) in P.items()},'RU':RU,'V':[[[round(a,1),round(b,1)] for a,b in v] for v in V],'rio':[[round(a,1),round(b,1)] for a,b in rio[::30]+[rio[-1]]],'ru':[[round(x),round(z),round(t)] for x,z,t in ru],'SD':SD,'g':g_},open('/tmp/mundo.json','w'))
# monte
mo=fr(W,H,200*k,4);ar_=[]
for _ in range(60000):
    if len(ar_)>2600:break
    x,z=random.uniform(4,TW-4),random.uniform(4,TH-4)
    if not cabe(x,z,7,13):continue
    v=mo[int(z*k),int(x*k)];p=np.clip((v-.40)*6,.06,1)*(.10 if z<300 else 1)
    if random.random()<p and all(abs(x-a)>t*.42 or abs(z-b)>t*.42 for a,b,t in ru):ar_.append((x,z))
ar_.sort(key=lambda q:q[1]);b=IM['bosque'];cs=[]
while len(cs)<60:
    u,v=random.randint(60,430),random.randint(120,800);c=b.crop((u,v,u+110,v+110));a=np.asarray(c.convert('L'))
    if a.mean()<112:cs.append(c)
for x,z in ar_:
    n=int(random.uniform(15,25)*k);c=random.choice(cs).resize((n,n),1);a=np.asarray(c).astype('f4');osc=1-np.clip((a.mean(2)-95)/45,0,1);mk=Image.new('L',(n,n),0);ImageDraw.Draw(mk).ellipse((n*.08,n*.08,n*.92,n*.92),fill=255);mk=np.asarray(mk.filter(ImageFilter.GaussianBlur(n*.06)))/255.*osc;im.paste(c,(int(x*k-n/2),int(z*k-n/2)),Image.fromarray((mk*255).astype('u1')))
# caminos y puentes
d=ImageDraw.Draw(im)
for w,co in((17,(168,140,96)),(11,(140,137,136))):
    for v in V:d.line(S4(v),fill=co,width=int(w*k),joint='curve')
ra=np.array(rio)
for v in V:
    q=np.array(v);on=[i for i in range(len(q)) if np.min(np.hypot(*(ra-q[i]).T))<27]
    if on:
        a,e=max(0,on[0]-1),min(len(q),on[-1]+2)
        if e-a<20:d.line(S4(v[a:e]),fill=(214,208,192),width=int(17*k));d.line(S4(v[a:e]),fill=(120,117,116),width=int(11*k))
for v in V:raya(d,S4(v),2,(236,226,190),6*k,6*k)
for i in P:
    if i!='barrio':pega(im,i,0,0,k)
# El Barrio y sus afueras: la foto de verdad del juego
c=Image.open('/tmp/aire/ruta.png').convert('RGB').resize((int(495*k),int(300*k)),1);X_,Y_=int(-25*k),int(620*k);u=Image.new('RGB',c.size);u.paste(im.crop((0,Y_,c.width+X_,Y_+c.height)),(-X_,0));u=np.asarray(u).astype('f4');A=np.asarray(c).astype('f4')
bl=lambda q:np.stack([gaussian_filter(q[...,i],34*k,mode='nearest') for i in range(3)],2)
A=np.clip(A*(bl(u)/bl(A))**.8,0,255);yy2,xx2=np.mgrid[0:c.height,0:c.width]/k;e=np.minimum.reduce([yy2,300-yy2,495-xx2])+(fr(c.width,c.height,40*k,4)-.5)*34;mk=np.clip((e-8)/22,0,1);im.paste(Image.fromarray(A.astype('u1')),(X_,Y_),Image.fromarray((mk*255).astype('u1')))
im.save('/tmp/sd_limpio.png')
d=ImageDraw.Draw(im)
v=S4(V[0]);d.line((v[0],v[-1]),fill=(30,24,0),width=30);d.line((v[0],v[-1]),fill=(255,214,0),width=18);a,e=v[-1];d.polygon([(a+8,e),(a-44,e-34),(a-44,e+34)],fill=(255,214,0),outline=(30,24,0))
for i,(x,z) in P.items():
    o=M[i];z1=(z-o['L']-12)*k;letra(im,x*k,max(34,z1),o['n'],46 if len(o['n'])<17 else 40,CO[o['ciu']])
letra(im,212*k,874*k,'Llegas del campamento',32,(196,130,0));letra(im,1478*k,560*k,'Río Ozama',30,(10,84,104))
letra(im,590*k,1500*k,'Haina',38,(150,30,30));letra(im,2445*k,1560*k,'Boca Chica',38,(150,30,30));letra(im,1500*k,1520*k,'Mar Caribe',56,(10,84,104))
im.save('/home/claude/mapa-santo-domingo.jpg',quality=88);print(im.size,len(ar_),len(ru))

# ---------- el país ----------
x0,y0,x1,y1=96,52,572,380;k2=5.;W,H=int((x1-x0)*k2),int((y1-y0)*k2);np.random.seed(5)
m=tierra(x0,y0,x1,y1,W,H,.22);n=fr(W,H,260,5);yy,xx=np.mgrid[0:H,0:W];X=x0+xx/k2;Y=y0+yy/k2
def cord(p,w):
    dd=np.full((H,W),1e9)
    for a,b in zip(p,p[1:]):
        a,b=np.array(a,'f8'),np.array(b,'f8');u=b-a;t=np.clip(((X-a[0])*u[0]+(Y-a[1])*u[1])/(u@u),0,1);dd=np.minimum(dd,np.hypot(X-a[0]-t*u[0],Y-a[1]-t*u[1]))
    return np.exp(-(dd/w)**2)
al=np.maximum.reduce([cord([(140,120),(200,165),(250,200),(300,225)],26),cord([(165,90),(230,95),(290,105),(330,125)],9)*.6,cord([(140,215),(200,235),(235,225)],10)*.75,cord([(135,285),(185,275),(200,262)],14)*.8,cord([(395,185),(470,200),(520,205)],10)*.45])
h=gaussian_filter(al*(.55+.9*fr(W,H,70,5))+.16*fr(W,H,45,4),1.1);gy,gx=np.gradient(h*34);lz=np.clip(1+(-gx*.8-gy*.8)*.6,.5,1.5)[...,None]
c1,c2,c3=np.array([128,158,72.]),np.array([74,108,48.]),np.array([150,122,82.]);a=np.clip(al*1.3+(n-.5)*1.4,0,1)[...,None];pc=np.clip((h-.72)*4,0,.8)[...,None]
im=(c1*(1-a)+c2*a);im=(im*(1-pc)+c3*pc)*lz*(.9+.2*fr(W,H,9,3)[...,None]);k_=k;im,_,_=agua(im,m,2.2,W,H)
Image.fromarray(np.clip(im,0,255).astype('u1')).save('/tmp/rd_limpio.png')
S2=lambda a,b:((a-x0)*k2,(b-y0)*k2);a,b=S2(PX[0],PX[1]);c,e=S2(PX[2],PX[3]);im=im.copy();fu=np.ones((H,W,1))*.80;fu[int(b):int(e),int(a):int(c)]=1.12;im=Image.fromarray(np.clip(im*fu,0,255).astype('u1'))
d=ImageDraw.Draw(im);d.rectangle((a,b,c,e),outline=(30,24,0),width=14);d.rectangle((a+3,b+3,c-3,e-3),outline=(255,214,0),width=8)
for i,(x,z) in P.items():
    if M[i]['ciu']:
        q,w=S2(PX[0]+x/Q,PX[1]+z/Q);d.ellipse((q-13,w-13,q+13,w+13),fill=CO[M[i]['ciu']],outline=(255,255,255),width=4)
letra(im,(a+c)/2,b-46,'Santo Domingo',64,(196,130,0));letra(im,(a+c)/2,e+44,'Aquí se juega por ahora',40,(30,30,30));letra(im,*S2(210,185),'El resto del país: más adelante',44,(60,60,54));letra(im,*S2(300,352),'Mar Caribe',52,(10,84,104));letra(im,*S2(440,80),'Océano Atlántico',52,(10,84,104))
im.save('/home/claude/mapa-del-pais.jpg',quality=90);print(im.size)
