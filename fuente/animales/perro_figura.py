"""Figura del perro infectado y su lámina (1536 x 1024). Mide lo mismo que el del juego. Frente hacia +z, metros del juego.
La forma es una función de distancia: de aquí mismo saldrá la malla cuando llegue el diseño."""
import numpy as np,json,os
from PIL import Image
AQ=os.path.dirname(os.path.abspath(__file__))
def elip(p,c,r,g=0):
    """bola estirada; g la inclina en el plano de lado"""
    q=p-np.array(c,'f4')
    if g:a,b=np.cos(g),np.sin(g);q=np.stack([q[:,0],a*q[:,1]-b*q[:,2],b*q[:,1]+a*q[:,2]],1)
    r=np.array(r,'f4');k0=np.linalg.norm(q/r,axis=1);k1=np.linalg.norm(q/(r*r),axis=1);return np.where(k0<1e-4,-r.min(),k0*(k0-1)/np.maximum(k1,1e-6))
def cono(p,a,b,ra,rb):
    a,b=np.array(a,'f4'),np.array(b,'f4');d=b-a;t=np.clip((p-a)@d/(d@d),0,1);return np.linalg.norm(p-a-t[:,None]*d,axis=1)-(ra+(rb-ra)*t)
def une(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def junta(l,k):
    d=l[0]
    for x in l[1:]:d=une(d,x,k)
    return d
def perro(p):
    p=p.copy();p[:,0]=np.abs(p[:,0])
    tr=junta([elip(p,(0,.660,.20),(.128,.182,.235),-.10),elip(p,(0,.690,-.02),(.118,.150,.26),.06),elip(p,(0,.735,-.22),(.090,.100,.17)),elip(p,(0,.725,-.37),(.103,.112,.145)),elip(p,(0,.80,.17),(.060,.055,.17))],.07)
    cu=junta([cono(p,(0,.720,.32),(0,.905,.525),.118,.074),cono(p,(0,.66,.36),(0,.80,.47),.080,.060)],.05)
    ca=junta([elip(p,(0,.948,.590),(.082,.074,.112)),elip(p,(.040,.900,.605),(.046,.056,.080)),elip(p,(.036,.972,.655),(.028,.018,.040)),cono(p,(0,.918,.665),(0,.908,.815),.060,.041),cono(p,(.017,.902,.68),(.014,.892,.808),.046,.032)],.026)
    qu=junta([cono(p,(0,.868,.62),(0,.855,.790),.044,.026),cono(p,(.026,.876,.61),(.008,.856,.775),.034,.021)],.02)
    d=une(junta([tr,cu],.07),une(ca,qu,.007),.045)
    # oreja parada, hueca por delante
    q=p.copy();q[:,2]=.556+(q[:,2]-.556)*1.35;o=cono(q,(.052,.990,.556),(.078,1.086,.545),.040,.008)*.75;h=cono(p,(.056,1.005,.592),(.079,1.076,.566),.021,.004);o=np.maximum(o,-h);d=une(d,o,.018)
    de=junta([elip(p,(.088,.655,.265),(.050,.130,.082),.25),cono(p,(.100,.585,.225),(.108,.465,.235),.056,.043)],.05);an=junta([cono(p,(.108,.465,.235),(.108,.330,.262),.043,.031),cono(p,(.108,.330,.262),(.106,.165,.285),.031,.024),elip(p,(.106,.165,.287),(.025,.034,.027)),cono(p,(.106,.165,.287),(.107,.055,.312),.024,.025)],.010)
    tz=junta([elip(p,(.084,.625,-.365),(.056,.150,.112),-.28),cono(p,(.096,.520,-.315),(.104,.440,-.310),.066,.050)],.05);tb=junta([cono(p,(.104,.440,-.318),(.104,.225,-.478),.048,.024),elip(p,(.104,.216,-.484),(.021,.038,.025)),cono(p,(.104,.205,-.480),(.107,.055,-.445),.024,.024)],.010)
    def pata(z):return junta([elip(p,(.107,.034,z),(.034,.033,.044))]+[elip(p,(.107+x,.022,z+.030-abs(x)*.35),(.0125,.022,.034)) for x in(-.0275,-.0095,.0095,.0275)],.009)
    d=une(d,une(de,an,.04),.045);d=une(d,une(tz,tb,.04),.045);d=une(d,une(pata(.330),pata(-.425),.001),.018)
    tt=np.linspace(0,1,9);cz_=-.46-.455*tt;cy=.785-.05*tt-.19*np.sin(tt*np.pi/2)**1.6;cr=.036-.027*tt**.9;co=junta([cono(p,(0,cy[i],cz_[i]),(0,cy[i+1],cz_[i+1]),cr[i],cr[i+1]) for i in range(8)],.002);d=une(d,co,.04)
    d=une(d,elip(p,(0,.922,.842),(.021,.017,.020)),.006)
    # costillas, apenas marcadas
    cz=np.exp(-((p[:,2]-.06)/.17)**2-((p[:,1]-.655)/.075)**2);return d+.0032*cz*np.sin((p[:,2]+.35*p[:,1])*125)
def marca(p):
    """lo oscuro: ojos, hocico, boca, hueco de la oreja y uñas"""
    q=p.copy();q[:,0]=np.abs(q[:,0]);x,y,z=q.T;m=elip(q,(.053,.950,.690),(.013,.0115,.017),-.2)<.004
    m|=elip(q,(0,.923,.846),(.022,.017,.021))<.0025
    yb=np.interp(z,[.672,.71,.76,.80,.84],[.884,.8755,.873,.8745,.879]);m|=(np.abs(y-yb)<.0042)&(z>.672)
    m|=(cono(q,(.056,1.005,.592),(.079,1.076,.566),.021,.004)<.0025)&(z>.548)&(y>1.012+.35*np.maximum(z-.578,0))
    for zp in(.330,-.425):
        for d in(-.0275,-.0095,.0095,.0275):m|=elip(q,(.107+d,.014,zp+.063-abs(d)*.35),(.0065,.010,.013))<.001
    return m
EJ={'lado':((0,0,-1),(0,-1,0),(1,0,0)),'arriba':((0,0,-1),(1,0,0),(0,1,0)),'frente':((1,0,0),(0,-1,0),(0,0,1)),'atras':((-1,0,0),(0,-1,0),(0,0,-1))}   # derecha, abajo, hacia quien mira
W,H=1536,1024;SS=2
def lamina():
    LZ,LY,LX=(-.918,.872),(0,1.096),.168;M,G=46,54;k=min((W-2*M-2*G)/(LZ[1]-LZ[0]+4*LX),(H-2*M-G)/(LY[1]+2*LX));k=np.floor(k*2)/2;an=(LZ[1]-LZ[0]+4*LX)*k+2*G;al=(LY[1]+2*LX)*k+G;x0,y0=(W-an)/2,(H-al)/2;xl=x0+LZ[1]*k;xr=x0+(LZ[1]-LZ[0])*k+G+LX*k
    C={'lado':(xl,y0+LY[1]*k),'arriba':(xl,y0+LY[1]*k+G+LX*k),'frente':(xr,y0+LY[1]*k),'atras':(xr+2*LX*k+G,y0+LY[1]*k)};im=np.zeros((H*SS,W*SS,3),'f4');im[:]=(0,177,64);zb=np.full((H*SS,W*SS),-9.,'f4')
    for v,(cx,cy) in C.items():
        r,b,n=[np.array(q,'f4') for q in EJ[v]];ex=lambda q:sorted([q@np.array(P) for P in((-LX,0,LZ[0]),(LX,LY[1],LZ[1]))]);u,w=ex(r),ex(b);X=np.arange(int((cx+u[0]*k-6)*SS),int((cx+u[1]*k+6)*SS));Y=np.arange(int((cy+w[0]*k-6)*SS),int((cy+w[1]*k+6)*SS));xx,yy=np.meshgrid(X,Y);xx,yy=xx.ravel(),yy.ravel()
        O=((xx+.5)/SS-cx)[:,None]/k*r+((yy+.5)/SS-cy)[:,None]/k*b;O=O.astype('f4');t=np.full(len(xx),1.3,'f4');act=np.arange(len(xx));ok=np.zeros(len(xx),bool)
        for _ in range(260):
            d=perro(O[act]+t[act,None]*n);h=d<.0008;ok[act[h]]=1;t[act]-=np.where(h,0,d*.8);act=act[~h&(t[act]>-1.3)]
            if not len(act):break
        i=np.where(ok)[0];P=O[i]+t[i,None]*n;e=.002;N=np.stack([perro(P+np.eye(3,dtype='f4')[a]*e)-perro(P-np.eye(3,dtype='f4')[a]*e) for a in range(3)],1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        luz=.50+.50*np.clip(np.clip(N@n,0,1)*.70+np.clip(N[:,1],0,1)*.30,0,1);os_=marca(P);c=np.array([232,0,200.])*luz[:,None]*np.where(os_,.38,1.)[:,None];im[yy[i],xx[i]]=c;zb[yy[i],xx[i]]=t[i];print(v,len(i),P.min(0).round(3),P.max(0).round(3))
    e=np.zeros(zb.shape,bool);g=np.abs(np.diff(zb,axis=0))>.03;e[1:][g]=1;e[:-1][g]=1;g=np.abs(np.diff(zb,axis=1))>.03;e[:,1:][g]=1;e[:,:-1][g]=1;im[e&(zb>-8)]*=.5
    return Image.fromarray(im.clip(0,255).astype('u1')).resize((W,H),Image.LANCZOS),dict(escala=float(k),centros={v:[round(float(a),1),round(float(b),1)] for v,(a,b) in C.items()})
if __name__=='__main__':
    I,m=lamina();I.save(os.path.join(AQ,'laminas/plantilla-perro.png'));json.dump(m,open(os.path.join(AQ,'plantilla-perro.json'),'w'),indent=1);print(m)
