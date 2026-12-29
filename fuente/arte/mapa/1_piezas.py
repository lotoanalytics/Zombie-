from PIL import Image,ImageDraw,ImageFont,ImageFilter
import json,glob,numpy as np,random
random.seed(4);np.random.seed(4)
M={}
for f in glob.glob('/tmp/aire/m*.json'):
    for o in json.load(open(f)):M[o['id']]=o
if 'barrio' not in M:M['barrio']={'n':'El Barrio','id':'barrio','L':68,'ciu':''}
D=290
G=[['chatarra','cuervo','trono','oxido'],['bunker','base','fortaleza','aeropuerto'],['bosque','camp','barrio','autopista'],['faro','ambar','universidad','hospital'],[None,'colonial','puerto2','puerto']]
P={id:((c+.5)*D,(r+.5)*D) for r,l in enumerate(G) for c,id in enumerate(l) if id}
fn=lambda s:ImageFont.truetype(next(iter(glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True))),s)
IM={i:Image.open(f'/tmp/aire/{i}.png') for i in P}
def tapiz(src,W,H,k,box):
    t=src.crop(box);n=int(t.width*k/5);t=t.resize((n,n),1);a=np.asarray(t).astype('f4');a=a-np.asarray(t.filter(ImageFilter.GaussianBlur(n/4))).astype('f4')+a.mean((0,1));q=np.concatenate([np.concatenate([a,a[:,::-1]],1),np.concatenate([a[::-1],a[::-1,::-1]],1)],0)
    q=np.tile(q,(H//q.shape[0]+1,W//q.shape[1]+1,1))[:H,:W];return np.clip(q,0,255)
def ruido(W,H,e):
    z=np.random.rand(H//e+3,W//e+3).astype('f4')*255;return np.asarray(Image.fromarray(z.astype('u1')).resize((W+2*e,H+2*e),3))[:H,:W]/255.
def base(x0,z0,x1,z1,k):
    W,H=int((x1-x0)*k),int((z1-z0)*k);a=IM['aeropuerto'];g=tapiz(a,W,H,k,(300,50,440,190));s=tapiz(IM['chatarra'],W,H,k,(15*5,170*5,15*5+90,170*5+90)) if 0 else None
    n=ruido(W,H,int(60*k))*.6+ruido(W,H,int(22*k))*.4;g=g*(.9+.2*n[...,None]);zz=z0+np.arange(H)[:,None]/k+(n-.5)*46
    ar=np.array([196,158,104],'f4')*(.88+.2*ruido(W,H,max(2,int(5*k)))[...,None]);m=np.clip((D*1.02-zz)/45,0,1)[...,None];m2=np.clip((n-.60)*9,0,.75)[...,None];g=g*(1-np.maximum(m,m2))+ar*np.maximum(m,m2)
    xx=x0+np.arange(W)[None,:]/k;co=D*4.5+110-52*np.clip((xx-D*1.93)/30,0,1);w=np.clip((zz-co-14)/3,0,1)[...,None] if 1 else 0;pl=np.clip((zz-co)/6,0,1)[...,None];g=g*(1-pl)+np.array([222,200,150],'f4')*pl
    g=g*(1-w)+np.array([28,128,150],'f4')*(.92+.16*ruido(W,H,max(2,int(9*k)))[...,None])*w
    return Image.fromarray(np.clip(g,0,255).astype('u1'))
def arboles(im,x0,z0,k,pts):
    b=IM['bosque'];
    for x,z in pts:
        for _ in range(20):
            u,v=random.randint(100,400),random.randint(300,760);c=b.crop((u,v,u+110,v+110));
            if np.asarray(c.convert('L')).mean()<118:break
        n=int(22*k);c=c.resize((n,n),1);m=Image.new('L',(n,n),0);ImageDraw.Draw(m).ellipse((n*.12,n*.12,n*.88,n*.88),fill=255);im.paste(c,(int((x-x0)*k-n/2),int((z-z0)*k-n/2)),m.filter(ImageFilter.GaussianBlur(n*.07)))
def pega(im,id,x0,z0,k):
    L=M[id]['L'];n=int(2*L*k);c=IM[id].resize((n,n),1);f=int(7*k);m=Image.new('L',(n,n),0);ImageDraw.Draw(m).rectangle((f*.8,f*.8,n-f*.8,n-f*.8),fill=255);x,z=P[id];im.paste(c,(int((x-L-x0)*k),int((z-L-z0)*k)),m.filter(ImageFilter.GaussianBlur(f*.35)))
def suave(p,r=9):
    o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        A,B,C=map(np.array,(a,b,c));l1,l2=np.linalg.norm(A-B),np.linalg.norm(C-B);q=min(r,l1/2,l2/2);s,e=B+(A-B)/l1*q,B+(C-B)/l2*q
        for t in np.linspace(0,1,9):o.append(tuple((1-t)**2*s+2*t*(1-t)*B+t*t*e))
    return o+[p[-1]]
def via(im,p,x0,z0,k,w=9):
    d=ImageDraw.Draw(im);q=[((x-x0)*k,(z-z0)*k) for x,z in suave(p)]
    for ww,c in((w+5,(176,146,100)),(w,(143,139,138)),):
        d.line(q,fill=c,width=max(1,int(ww*k)),joint='curve')
    raya(d,q,max(1,int(.35*k)),(232,226,205),3*k,3*k)
def raya(d,q,w,c,a,b):
    ac=0
    for (x0,y0),(x1,y1) in zip(q,q[1:]):
        L=((x1-x0)**2+(y1-y0)**2)**.5;t=0
        while t<L:
            f=ac%(a+b);s=min((a-f) if f<a else (a+b-f),L-t);s=max(s,.01)
            if f<a:d.line((x0+(x1-x0)*t/L,y0+(y1-y0)*t/L,x0+(x1-x0)*(t+s)/L,y0+(y1-y0)*(t+s)/L),fill=c,width=int(w))
            t+=s;ac+=s
def letra(im,x,y,t,s,bg,fg=(255,255,255)):
    d=ImageDraw.Draw(im,'RGBA');f=fn(s);b=d.textbbox((0,0),t,font=f);w,h=b[2]-b[0],b[3]-b[1];q=s*.4;d.rounded_rectangle((x-w/2-q,y-h/2-q*.8,x+w/2+q,y+h/2+q*.8),radius=s*.35,fill=bg+(235,));d.text((x-w/2-b[0],y-h/2-b[1]),t,font=f,fill=fg)
def enl(a,b):
    (x,z),(u,v)=P[a],P[b];A,B=M[a]['L']-5,M[b]['L']-5
    if a=='camp' and b=='barrio':return[(x+A,z+43),(x+A+50,z+43),(u-B-50,v+40),(u-B,v+40)]
    s=1 if u+v>x+z else -1
    return[(x+s*A,z),(u-s*B,v)] if z==v else [(x,z+s*A),(u,v-s*B)]
R=[('barrio','autopista'),('autopista','hospital'),('hospital','puerto'),('hospital','universidad'),('camp','bosque'),('camp','base'),('base','bunker'),('base','fortaleza'),('fortaleza','aeropuerto'),('aeropuerto','autopista'),('universidad','ambar'),('camp','ambar'),('ambar','faro'),('faro','bosque'),('ambar','colonial'),('colonial','puerto2'),('puerto2','puerto'),('fortaleza','trono'),('trono','oxido'),('trono','cuervo'),('cuervo','chatarra')]
CO={'sob':(24,92,168),'saq':(128,24,18),'':(60,60,54),'camp':(196,130,0)}
# 1. mapa entero
k=1.7;H1=D*4.5+165;W,H=int(4*D*k),int(H1*k);im=base(0,0,4*D,H1,k)
lib=[]
def libre(x,z,g=13):
    if z>D*4.5+20 or z<D*1.05:return False
    for i,(u,v) in P.items():
        if max(abs(x-u),abs(z-v))<M[i]['L']+g:return False
    return min(abs((x/D-.5)%1),1-(x/D-.5)%1)*D>16 and min(abs((z/D-.5)%1),1-(z/D-.5)%1)*D>16 and not(abs(z-(D*2.5+42))<16)
while len(lib)<330:
    x,z=random.uniform(6,4*D-6),random.uniform(D,D*4.6)
    if libre(x,z):lib.append((x,z))
arboles(im,0,0,k,lib)
for a,b in R+[('camp','barrio')]:via(im,enl(a,b),0,0,k)
for i in P:pega(im,i,0,0,k)
d=ImageDraw.Draw(im)
for a,b in R:raya(d,[(x*k,z*k) for x,z in enl(a,b)],8,(255,140,20),20,11)
x,z=P['camp'];u,v=P['barrio'];ru=[(x-4,z+11),(x,z+15),(x,z+43),(x+110,z+43),(u-118,v+40),(u,v+40)]
q=[(a*k,b*k) for a,b in suave(ru,6)];d.line(q,fill=(30,24,0),width=17,joint='curve');d.line(q,fill=(255,214,0),width=11,joint='curve')
for i,(x,z) in P.items():
    o=M[i];letra(im,x*k,(z-o['L']-(10 if z>D else -8))*k,o['n'],34 if len(o['n'])<17 else 28,CO['camp' if i=='camp' else o['ciu']])
letra(im,.5*D*k,(D*4.5+145)*k,'Mar Caribe',38,(10,84,104))
im.save('/home/claude/mapa-del-mundo.jpg',quality=90);print(im.size)
# 2. campamento y barrio de cerca
k=5;x,z=P['camp'];u,v=P['barrio'];x0,z0,x1,z1=x-72,z-74,u+74,z+74;im=base(x0,z0,x1,z1,k)
pt=[]
while len(pt)<60:
    a,b=random.uniform(x+66,u-68),random.uniform(z0+4,z1-4)
    if abs(b-(z+42))>18:pt.append((a,b))
arboles(im,x0,z0,k,pt);via(im,enl('camp','barrio'),x0,z0,k)
for i in('camp','barrio'):pega(im,i,x0,z0,k)
ov=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(ov);q=[((a-x0)*k,(b-z0)*k) for a,b in suave(ru,6)];d.line(q,fill=(30,24,0,190),width=22,joint='curve');d.line(q,fill=(255,214,0,225),width=13,joint='curve')
a,b=q[-1];d.polygon([(a+30,b),(a-14,b-26),(a-14,b+26)],fill=(255,214,0,255),outline=(30,24,0,255))
im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB')
S=lambda a,b:((a-x0)*k,(b-z0)*k)
for (a,b),t,c in((S(x,z-56),'Campamento',CO['camp']),(S(u,v-58),'El Barrio',CO['']),(S((x+u)/2,z+24),'Camino en jeep',(196,130,0)),(S(x-24,z+22),'Sale el jeep',(30,30,30)),(S(x+30,z+28),'Portón',(30,30,30))):letra(im,a,b,t,48 if c!=(30,30,30) else 34,c)
im.save('/home/claude/camino-campamento-barrio.jpg',quality=90);print(im.size)
