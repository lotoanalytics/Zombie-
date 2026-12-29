"""Figura del caballo ensillado y su lámina (1536 x 1024), con cuatro vistas. Frente hacia +z.
Se dibuja en metros de verdad y se agranda por ES, igual que los personajes del juego (miden 1.25 veces lo real).
Proporciones medidas en las capturas del dueño (29 dic 2026). De aquí mismo saldrá la malla cuando llegue el diseño."""
import numpy as np,json,os,sys
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from perro_figura import elip,cono,une,junta,EJ,AQ
ES=1.22
def tubo(p,P,R,k=.004):return junta([cono(p,P[i],P[i+1],R[i],R[i+1]) for i in range(len(P)-1)],k)
def sim(p):q=p.copy();q[:,0]=np.abs(q[:,0]);return q
def curva(P,n):
    P=np.array(P,'f4');t=np.linspace(0,len(P)-1,n);o=[]
    for u in t:
        i=min(int(u),len(P)-2);f=u-i;a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)];o.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return np.array(o,'f4')
CRIN=[(1.985,1.03),(1.945,.925),(1.865,.80),(1.765,.68),(1.680,.565),(1.625,.45)]   # filo de arriba del cuello (y,z)
def cuerpo(p):
    p=sim(p)
    # tronco: pecho hondo, lomo un poco hundido, barriga y anca redonda
    tr=junta([elip(p,(0,1.215,.44),(.235,.335,.36),-.10),elip(p,(0,1.20,.04),(.275,.300,.50)),elip(p,(0,1.265,-.42),(.255,.285,.36),.12),elip(p,(.115,1.20,-.52),(.150,.275,.265),.1),elip(p,(0,1.44,.40),(.075,.135,.24),.12),elip(p,(.095,1.12,.66),(.115,.170,.150))],.12)
    c=p*np.array((1.32,1,1),'f4');cu=junta([cono(c,(0,1.30,.56),(0,1.62,.83),.215,.140),cono(c,(0,1.44,.46),(0,1.76,.80),.105,.085),cono(c,(0,1.62,.83),(0,1.865,1.01),.140,.105)],.12)*.80
    ca=junta([elip(p,(0,1.905,1.065),(.092,.098,.120),.5),elip(p,(.050,1.800,1.075),(.048,.118,.110),.35),cono(p,(0,1.865,1.13),(0,1.625,1.345),.080,.052),cono(p,(.018,1.775,1.12),(.010,1.590,1.300),.066,.040),elip(p,(0,1.590,1.362),(.054,.060,.062),.5),elip(p,(.030,1.612,1.378),(.026,.036,.034),.5),elip(p,(.066,1.858,1.150),(.026,.026,.036),.5)],.040)
    qu=junta([cono(p,(0,1.655,1.235),(0,1.545,1.318),.040,.032),elip(p,(0,1.530,1.330),(.036,.026,.036))],.02);ca=une(ca,qu,.008)
    d=une(junta([tr,cu],.16),ca,.055)
    q=p.copy();o=cono(q,(.056,1.965,1.045),(.070,2.105,1.075),.036,.006);o=une(o,elip(q,(.063,2.02,1.058),(.028,.060,.026),.2),.02);h=cono(p,(.064,1.985,1.090),(.071,2.080,1.090),.020,.004);d=une(d,np.maximum(o,-h),.025)
    # manos
    x=.150;m=junta([elip(p,(.165,1.080,.500),(.092,.230,.150),.12),cono(p,(.160,.930,.470),(x,.640,.470),.092,.058)],.08)
    m2=junta([cono(p,(x,.640,.470),(x,.500,.478),.057,.052),elip(p,(x,.505,.484),(.050,.068,.054)),cono(p,(x,.440,.474),(x,.215,.474),.038,.034),elip(p,(x,.195,.468),(.040,.044,.047)),cono(p,(x,.180,.474),(x,.095,.520),.034,.037)],.020)
    # patas: muslo, corvejón y caña
    t=junta([elip(p,(.150,1.035,-.545),(.118,.300,.225),-.18),elip(p,(.160,.880,-.480),(.092,.190,.140),.10),cono(p,(.155,.840,-.560),(x,.600,-.690),.098,.055)],.10)
    t2=junta([cono(p,(x,.600,-.690),(x,.500,-.735),.054,.046),elip(p,(x,.525,-.745),(.043,.080,.060),-.2),cono(p,(x,.470,-.728),(x,.215,-.700),.043,.036),elip(p,(x,.195,-.704),(.042,.045,.049)),cono(p,(x,.180,-.696),(x,.095,-.650),.036,.039)],.020)
    d=une(d,une(m,m2,.05),.07);d=une(d,une(t,t2,.05),.08)
    # cascos: más anchos abajo y planos
    for z in(.553,-.617):
        y=p[:,1];r=np.interp(y,[0,.10],[.066,.050]);k=np.hypot(p[:,0]-x,(p[:,2]-(z-(y-.05)*.36))*.88)-r;ch=np.maximum(k,np.maximum(-y,y-.095));d=une(d,ch,.014)
    return d+.0025*np.sin(p[:,2]*0)
def pelo(p,d):
    """crin a los dos lados del cuello, copete y cola"""
    q=sim(p);C=curva(CRIN,25);yz=q[:,1:];m=np.full(len(p),99.,'f4');s=np.zeros(len(p),'f4')
    for i in range(24):
        a,b=C[i],C[i+1];w=b-a;t=np.clip((yz-a)@w/(w@w),0,1);k=np.linalg.norm(yz-a-t[:,None]*w,axis=1);h=k<m;m=np.where(h,k,m);s=np.where(h,(i+t)/24,s)
    n0=C[1]-C[0];n0=n0/np.linalg.norm(n0);n1=C[-1]-C[-2];n1=n1/np.linalg.norm(n1);tapa=np.maximum(-(yz-C[0])@n0+.004,(yz-C[-1])@n1+(m*.25));ph=.45*s+.55*(1.03-q[:,2])/.58
    lar=(.120+.115*np.maximum(np.sin(np.pi*np.clip(s*.95+.05,0,1)),0)**.7);punta=.030*np.abs(np.sin(ph*38))+.014*np.sin(ph*97)
    cae=m-(lar-punta);hebra=.0045*np.sin(ph*125);cr=np.maximum(np.abs(d-.012)-.012-.012*np.clip((1-s)*5,0,1)-hebra,np.maximum(cae,tapa))*.8
    cr=np.maximum(cr,(q[:,1]-np.interp(q[:,2],C[::-1,1],C[::-1,0])-.030+6.5*q[:,0]**2)*.6)
    cr=np.minimum(cr,tubo(q,[(0,a+.004,b) for a,b in C[::4]],[.026]*5+[.020,.010]))
    co=tubo(p,[(0,1.985,1.055),(0,1.975,1.135),(.010,1.900,1.190),(.004,1.835,1.215)],[.030,.034,.026,.008])
    Q=curva([(1.425,-.735),(1.400,-.835),(1.240,-.925),(.980,-.965),(.700,-.970),(.450,-.955),(.300,-.945)],16);R=np.interp(np.linspace(0,1,16),[0,.08,.3,.6,.85,1],[.046,.052,.078,.086,.060,.014]);cl=tubo(p,[(0,a,b) for a,b in Q],R,.01)
    st=.0045*np.sin(p[:,0]*150)*np.clip((1.35-p[:,1])*6,0,1);return np.minimum(np.minimum(cr,co),cl+st)
def sobre(p,d,g):return np.abs(d-g*.5)-g*.5        # capa de grueso g pegada al cuerpo
def silla(p,d):
    """silla vaquera, manta, cinchas, pechera, cabezada y riendas"""
    q=sim(p);x,y,z=q.T
    manta=np.maximum(sobre(p,d,.022),np.maximum(np.maximum(z-.300,-.310-z),1.165-y))
    # asiento: sube atrás y adelante; faldones redondos a los lados
    alt=1.522+.085*np.clip((-z-.04)/.19,0,1)**1.7+.045*np.clip((z-.04)/.17,0,1)**1.5
    fal=np.maximum(sobre(p,d,.046),(((np.abs(z-.0)/.248)**3.2+(np.abs(np.minimum(y-1.46,0))/.205)**3.2)**(1/3.2)-1)*.15)
    anc=np.interp(z,[-.25,-.12,.06,.22],[.165,.150,.100,.085]);as_=np.maximum(np.maximum(y-alt+.60*x*x/anc,1.42-y),np.maximum(np.abs(z)-.225,x-anc))*.7
    tr=tubo(q,curva([(.175,1.475,-.185),(.150,1.560,-.225),(.085,1.622,-.250),(0,1.642,-.256)],9),[.020]*9);de=tubo(q,curva([(.150,1.470,.165),(.105,1.555,.195),(.050,1.595,.210),(0,1.602,.212)],8),[.032]*8)
    cu=junta([cono(p,(0,1.590,.212),(0,1.668,.250),.024,.019),elip(p,(0,1.684,.256),(.036,.017,.039))],.012)
    s=une(junta([fal,as_,tr,de],.035),cu,.02)
    # aletas y estribos
    ac=np.maximum(sobre(p,d,.062),np.maximum(np.abs(z-.045)-np.interp(y,[1.0,1.12,1.4],[.026,.062,.075]),np.maximum(1.0-y,y-1.42)));X=.306
    tira=cono(q,(X-.004,1.02,.045),(X,.935,.045),.013,.012);P=[(X,.940,.045),(X,.900,-.018),(X,.800,-.026),(X,.782,.045),(X,.800,.116),(X,.900,.108),(X,.940,.045)]
    es=np.minimum(tira,junta([cono(q,P[k],P[k+1],r,r) for k,r in enumerate([.010,.011,.013,.013,.011,.010])],.004))
    ci=np.maximum(sobre(p,d,.016),np.minimum(np.abs(z-.165)-.024,np.abs(z+.175)-.020));ci=np.maximum(ci,y-1.27)
    # pechera: de la silla al pecho
    pe=np.maximum(sobre(p,d,.016),np.abs(y-(1.330-(z-.25)*.42))-.022);pe=np.maximum(pe,np.maximum(.22-z,y-1.36))
    return junta([manta,s,ac,es,ci,pe],.002)
E1,E2=np.array((0,.735,-.678)),np.array((0,.678,.735))
_ri=None
def riendas():
    """van de la argolla a la silla, siempre por fuera del cuello y de la crin"""
    global _ri
    if _ri is None:
        R=curva([(.054,1.622,1.280),(.090,1.500,1.12),(.120,1.440,.92),(.120,1.500,.66),(.090,1.610,.42),(.020,1.640,.262)],22)
        for _ in range(90):
            d=cuerpo(R);d=np.minimum(d,pelo(R,d));f=(d<.013);f[[0,-1]]=0;R[f,0]+=.006;R[1:-1,0]=np.maximum(R[1:-1,0],(R[:-2,0]+2*R[1:-1,0]+R[2:,0])/4)
        R[1:-1,0]=(R[:-2,0]+2*R[1:-1,0]+R[2:,0])/4+.003;_ri=R
    return _ri
def cabezada(p,d):
    q=sim(p);c=(q-np.array((0,1.905,1.085),'f4'));u=c@np.array((0,-.745,.667),'f4');v=c@np.array((0,.667,.745),'f4')   # u baja por la cara, v sale por delante
    cap=sobre(p,d,.013);z=q[:,2];y=q[:,1]
    f=np.abs(u-.012)-.011;mu=np.abs(u-.275)-.011;ln=np.maximum(np.abs(v-.012+(u-.1)*.10)-.010,np.maximum(-.075-u,u-.365));nu=np.maximum(np.abs(u+.060+v*.15)-.011,-v-.11)
    t=np.minimum(np.minimum(f,mu),np.minimum(ln,nu));t=np.maximum(t,np.maximum(1.00-z+(1.9-y)*.0,y-2.0));t=np.maximum(t,np.maximum(-.085-u,u-.40));t=np.maximum(cap,t)
    an=q-np.array((.050,1.632,1.292),'f4');ar=np.sqrt((np.hypot(an[:,1],an[:,2])-.026)**2+an[:,0]**2)-.0065
    ri=tubo(q,riendas(),[.0085]*22)
    return np.minimum(np.minimum(t,ar),ri)
def todo(p):
    d=cuerpo(p);return np.stack([d,pelo(p,d),silla(p,d),cabezada(p,d)],1)
def dist(p):return todo(p).min(1)
def marca(p):
    q=sim(p);m=elip(q,(.080,1.862,1.158),(.018,.0175,.024),.5)<.006
    m|=elip(q,(.040,1.606,1.398),(.022,.022,.014),.6)<.003
    a,b=np.array((1.600,1.262)),np.array((1.553,1.352));w=q[:,1:]-a;t=np.clip(w@(b-a)/((b-a)@(b-a)),0,1);m|=(np.linalg.norm(w-t[:,None]*(b-a),axis=1)<.0045)
    m|=(cono(q,(.064,1.985,1.090),(.071,2.080,1.090),.020,.004)<.0025);m|=q[:,1]<.088
    return m
W,H=1536,1024;SS=int(os.environ.get('SS',2))
COL=np.array([[232,0,200.],[128,0,112.],[40,90,255.],[40,90,255.]])
def lamina():
    LZ,LY,LX=(-1.062,1.428),(0,2.112),.345;M,G=40,44;k=min((W-2*M-2*G)/(LZ[1]-LZ[0]+4*LX),(H-2*M-G)/(LY[1]+2*LX));k=np.floor(k*2)/2;an=(LZ[1]-LZ[0]+4*LX)*k+2*G;al=(LY[1]+2*LX)*k+G;x0,y0=(W-an)/2,(H-al)/2;xl=x0+LZ[1]*k;xr=x0+(LZ[1]-LZ[0])*k+G+LX*k
    C={'lado':(xl,y0+LY[1]*k),'arriba':(xl,y0+LY[1]*k+G+LX*k),'frente':(xr,y0+LY[1]*k),'atras':(xr+2*LX*k+G,y0+LY[1]*k)};im=np.zeros((H*SS,W*SS,3),'f4');im[:]=(0,177,64);zb=np.full((H*SS,W*SS),-9.,'f4');mb=np.full((H*SS,W*SS),-1)
    for v,(cx,cy) in C.items():
        r,b,n=[np.array(q,'f4') for q in EJ[v]];ex=lambda q:sorted([q@np.array(P) for P in((-LX,0,LZ[0]),(LX,LY[1],LZ[1]))]);u,w=ex(r),ex(b);X=np.arange(int((cx+u[0]*k-6)*SS),int((cx+u[1]*k+6)*SS));Y=np.arange(int((cy+w[0]*k-6)*SS),int((cy+w[1]*k+6)*SS));xx,yy=np.meshgrid(X,Y);xx,yy=xx.ravel(),yy.ravel()
        O=((xx+.5)/SS-cx)[:,None]/k*r+((yy+.5)/SS-cy)[:,None]/k*b;O=O.astype('f4');t=np.full(len(xx),2.2,'f4');act=np.arange(len(xx));ok=np.zeros(len(xx),bool)
        for _ in range(230):
            d=dist(O[act]+t[act,None]*n);h=d<.001;ok[act[h]]=1;t[act]-=np.where(h,0,np.maximum(d*.72,.0006));act=act[~h&(t[act]>-1.6)]
            if not len(act):break
        i=np.where(ok)[0];P=O[i]+t[i,None]*n;e=.0025;N=np.stack([dist(P+np.eye(3,dtype='f4')[a]*e)-dist(P-np.eye(3,dtype='f4')[a]*e) for a in range(3)],1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        mt=todo(P).argmin(1);luz=.46+.54*np.clip(np.clip(N@n,0,1)*.70+np.clip(N[:,1],0,1)*.30,0,1);os_=marca(P)&(mt==0);im[yy[i],xx[i]]=COL[mt]*luz[:,None]*np.where(os_,.38,1.)[:,None];zb[yy[i],xx[i]]=t[i];mb[yy[i],xx[i]]=np.minimum(mt,2);print(v,len(i),P.min(0).round(3),P.max(0).round(3),flush=True)
    e=np.zeros(zb.shape,bool)
    for q,l in((zb,.035),(mb,.5)):
        g=np.abs(np.diff(q,axis=0))>l;e[1:][g]=1;e[:-1][g]=1;g=np.abs(np.diff(q,axis=1))>l;e[:,1:][g]=1;e[:,:-1][g]=1
    im[e&(zb>-8)]*=.5
    return Image.fromarray(im.clip(0,255).astype('u1')).resize((W,H),Image.LANCZOS),dict(escala=float(k),es_juego=ES,centros={v:[round(float(a),1),round(float(b),1)] for v,(a,b) in C.items()})
if __name__=='__main__':
    I,m=lamina();I.save(os.path.join(AQ,'laminas/plantilla-caballo.png'));json.dump(m,open(os.path.join(AQ,'plantilla-caballo.json'),'w'),indent=1);print(m)
