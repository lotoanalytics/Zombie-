"""Arma el paquete de sonidos del juego (publico/p/son.mp3 + fuente/juego/2s-son.js).
Fuentes, las dos de dominio público (CC0):
  - Free Firearm Sound Library (Ben Jaszczak), espejo github.com/buddingmonkey/FreeFirearmsSFXLibrary: armas reales
  - Kenney Impact Sounds, espejo github.com/Boyquotes/kenney-impact-sounds-for-godot: pasos y golpes
Voces de zombi, sirena, explosión y roce de ropa: hechas aquí con cuentas.
uso: python3 arma_sonidos.py <carpeta armas> <carpeta kenney> <repo>"""
import sys,os,glob,subprocess,json,numpy as np,scipy.signal as S
AR,KE,RE=sys.argv[1:4];r=44100;rn=np.random.default_rng(7);M=AR+'/Master Tracks/'
def lee(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(r),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def fil(x,f,t,o=2):return S.sosfilt(S.butter(o,np.array(f)/(r/2),t,output='sos'),x)
def onda(x,f,g,q=1.):  # campana de ecualizador en dB
    A=10**(g/40);w=2*np.pi*f/r;a=np.sin(w)/2/q;c=np.cos(w);return S.lfilter([1+a*A,-2*c,1-a*A],[1+a/A,-2*c,1-a/A],x)
def golpes(x,mn=1.0,um=.35):
    h=110;e=np.array([np.abs(x[i:i+h]).max() for i in range(0,len(x)-h,h)]);p=e.max();o=[]
    for i in np.where(e>p*um)[0]:
        if not o or i*h/r-o[-1]>mn:o.append(i*h/r)
    return o
def corta(x,t,d,pre=.004,cola=None,entra=.002):
    i=max(0,int((t-pre)*r));s=x[i:i+int(d*r)].copy();n=int(entra*r);s[:n]*=np.linspace(0,1,n);k=int((cola or d*.5)*r);k=min(k,len(s));s[-k:]*=np.linspace(1,0,k)**2;return s
def nor(s,v):return s/np.abs(s).max()*v
def sat(s,g):return np.tanh(s/np.abs(s).max()*g)/np.tanh(g)
def forma(s,pts):  # conserva el timbre de la grabación real y le pone la caída medida en el video de referencia: pts=[(segundos, dB)]
    n=int(.006*r);e=np.sqrt(np.maximum(S.filtfilt(np.ones(n)/n,1,s*s),0));e=e/e.max();t=np.arange(len(s))/r;q=np.interp(t,[p[0] for p in pts],[p[1] for p in pts]);return s/(e+4e-4)*10**(q/20)
SO={}
def pon(n,s,v):SO.setdefault(n,[]).append(nor(s,v))
def tiros(n,fs,cuantos,d,pts,eq,v,g=2.,tono=1.):
    q=[]
    for f in fs:
        x=lee(M+f)
        for t in golpes(x):
            if t*r+d*r*1.2<len(x):q.append((x,t))
    for k in range(cuantos):
        x,t=q[k*len(q)//cuantos];s=corta(x,t,d*1.05,.001,d*.4,.0004);s=fil(s,60,'high')
        if tono!=1:s=S.resample(s,int(len(s)/tono))
        s=forma(sat(s,2.5),pts)
        for f,b,a in eq:s=onda(s,f,b,a)
        t=np.arange(len(s))/r;l=fil(s,2600,'low');w=np.clip((t-.04)/.18,0,1);s=fil(s*(1-w)+l*w,13000,'low');pon(n,sat(s,g),v)
MED=[(110,4,.8),(950,4,.7),(3500,-2,.8),(8000,-5,.7)]
tiros('pistola',['Walther PPQ/X_40.wav','Walther PPQ/X_38.wav'],3,.55,[(0,0),(.012,0),(.05,-9),(.10,-16),(.25,-27),(.55,-46)],[(170,7,.7),(900,7,.6),(4500,-3,.7),(9000,-5,.7)],.80)
tiros('rifle',['AR-15/D_29.wav','AR-15/D_27.wav'],3,.70,[(0,0),(.018,0),(.05,-7),(.10,-13),(.25,-24),(.70,-46)],MED,.88)
tiros('mira',['AK-47/C_42.wav','AK-47/C_39.wav'],3,.75,[(0,0),(.020,0),(.05,-6),(.10,-12),(.28,-23),(.75,-46)],MED,.90)
tiros('sub',['Carl Gustav M45_Swedish K/G_26.wav','Carl Gustav M45_Swedish K/G_32.wav'],3,.42,[(0,0),(.010,0),(.04,-8),(.09,-16),(.20,-26),(.42,-46)],[(200,6,.7),(1000,6,.6),(5000,-3,.7),(9000,-5,.7)],.76,2.,1.04)
tiros('escopeta',['Nova/O_18.wav','Nova/O_20.wav'],2,1.0,[(0,0),(.035,0),(.09,-6),(.18,-13),(.45,-25),(1.,-46)],[(90,6,.8),(700,4,.7),(6000,-4,.7)],.97,2.4)
tiros('fran',['Tikka/W_26.wav','Tikka/W_28.wav'],2,1.8,[(0,0),(.035,0),(.09,-6),(.20,-13),(.60,-22),(1.8,-46)],[(90,4,.8),(900,5,.7),(6000,-3,.7)],.98,2.4)
tiros('lejos',['AK-47/C_17.wav','AK-47/C_23.wav'],3,1.2,[(0,0),(.03,-1),(.10,-8),(.30,-17),(1.2,-44)],[(250,4,.7),(1000,3,.7),(5000,-8,.6)],.80,1.8)
# mecanismo: recorta el silencio y deja el sonido entero
def mec(n,f,v,a=None,b=None,um=.012,eq=()):
    x=lee(M+f if not f.startswith('/') else f);x=fil(x,120,'high');x=x[int((a or 0)*r):int(b*r) if b else None];e=S.lfilter(np.ones(441)/441,1,np.abs(x));m=np.where(e>e.max()*um)[0];s=x[max(0,m[0]-700):m[-1]+900].copy();k=400;s[:120]*=np.linspace(0,1,120);s[-k:]*=np.linspace(1,0,k)
    for q in eq:s=onda(s,*q)
    pon(n,sat(s,3.),v);return len(s)/r
mec('quita','AR-15/D_5.wav',.50,1.2,1.95);mec('mete','AR-15/D_4.wav',.62,1.05,1.75);mec('monta','AR-15/D_14.wav',.60)
mec('quitap','Walther PPQ/X_5.wav',.42,1.2,1.75);mec('metep','Walther PPQ/X_4.wav',.52,2.75,3.45);mec('montap','Walther PPQ/X_21.wav',.55,.6,1.5)
mec('cerrojo','Tikka/W_16.wav',.62);mec('bomba','Nova/O_6.wav',.68);mec('vacio','AK-47/C_7.wav',.42,.2,.6);mec('segur','AR-15/D_20.wav',.40)
def ken(n,k,v,idx=range(5),tono=1.,eq=(),d=None):
    for i in idx:
        f=glob.glob(f'{KE}/**/{k}_00{i}.ogg',recursive=True)[0];s=lee(f)
        if tono!=1:s=S.resample(s,int(len(s)/tono))
        m=np.where(np.abs(s)>np.abs(s).max()*.004)[0];s=s[max(0,m[0]-60):m[-1]+200].copy()
        if d:s=s[:int(d*r)].copy()
        k2=min(len(s)//3,1500);s[-k2:]*=np.linspace(1,0,k2)
        for q in eq:s=onda(s,*q)
        pon(n,sat(s,2.6),v)
GR=[(150,-5,.6),(1200,7,.6),(3200,9,.6)];ken('paso','footstep_concrete',.60,eq=GR);ken('hierba','footstep_grass',.60,eq=GR);ken('tabla','footstep_wood',.60,range(4),eq=[(120,-14,.5),(700,10,.6),(2500,8,.6)])
ken('cuerpo','impact_punch_medium',.62,range(4),1.0,[(1400,10,.6)]);ken('caer','footstep_concrete',.78,(1,2),.68,[(250,3,.6),(1000,8,.6),(2600,6,.6)]);ken('polvo','impact_mining',.40,range(3),1.3,[(120,-16,.6),(1500,12,.6)],.26)
ken('metal','impact_metal_light',.45,range(3))
ken('madera','impact_wood_medium',.60,range(3));ken('no','impact_wood_light',.45,range(1),.8);ken('campana','impact_bell_heavy',.50,range(1),1.0,d=1.6);ken('toma','impact_generic_light',.50,range(3))
# roce de ropa y correa
def ropa(d,f):
    n=int(d*r);x=fil(rn.normal(size=n),[f,f*4.5],'band');t=np.linspace(0,1,n);m=np.abs(fil(rn.normal(size=n),26,'low'));m/=m.max();return x*np.sin(np.pi*t)**1.4*(.35+.65*m)
for i in range(3):pon('ropa',ropa(.24+.05*i,600+150*i),.40)
def sil(d,f1,f2):
    n=int(d*r);x=rn.normal(size=n);t=np.linspace(0,1,n);y=np.zeros(n);b=441
    for c in range(6):
        fc=f1*(f2/f1)**((c+.5)/6);y+=fil(x,[fc*.75,fc*1.3],'band')*np.exp(-((t-(c+.5)/6)*5)**2)
    return y*np.sin(np.pi*t)
pon('machete',sil(.26,500,2600),.5)
# voces de zombi: cuerdas flojas + garganta + aire
def zom(d,f0,fin,ron,vo):
    n=int(d*r);t=np.arange(n)/r;u=t/d;dr=np.cumsum(rn.normal(size=n//400+2))*.01;f=f0*(1+(fin-1)*u)*(1+.05*np.sin(2*np.pi*5.1*t+1)+np.interp(np.arange(n),np.arange(len(dr))*400,dr-dr.mean()))
    fa=np.cumsum(f)/r;g=(1-np.abs(2*(fa%1)-1)**.6)-.4;g*=1+.5*np.sign(np.sin(np.pi*fa))*ron;am=np.abs(fil(rn.normal(size=n),34,'low'));am/=am.max();g=g*(1-ron*.6+ron*.9*am)+fil(rn.normal(size=n),[300,3500],'band')*.16*(1+ron)
    y=np.zeros(n)
    for fr,bw,a in vo:y+=S.lfilter([1-np.exp(-np.pi*bw/r)],[1,-2*np.exp(-np.pi*bw/r)*np.cos(2*np.pi*fr/r),np.exp(-2*np.pi*bw/r)],g)*a
    e=np.minimum(1,u/.12)*np.minimum(1,(1-u)/.45)**1.3;y=onda(onda(fil(y,[110,5200],'band'),1300,11,.6),2900,7,.8)*e*(.55+.45*am);return sat(y,2.4)
OO=[(420,90,1),(830,120,.7),(2400,250,.25)];AA=[(640,110,1),(1080,140,.8),(2500,260,.35)];UU=[(330,80,1),(700,110,.5),(2200,260,.18)]
for d,f0,fi,ro,v in[(1.1,92,.72,.8,OO),(.85,78,.85,.95,UU),(1.35,104,.66,.7,AA)]:pon('gemido',zom(d,f0,fi,ro,v),.55)
for d,f0,fi,ro,v in[(.55,135,1.25,.9,AA),(.62,118,1.15,1.,AA)]:pon('ataca',zom(d,f0,fi,ro,v),.62)
for d,f0,fi,ro,v in[(.70,120,.50,1.,AA),(.80,98,.55,1.,OO)]:pon('muere',zom(d,f0,fi,ro,v),.62)
for d,f0,fi,v in[(.34,165,.75,AA),(.42,150,.65,OO)]:pon('queja',zom(d,f0,fi,.35,v),.5)
# explosión: cañonazo real a menos de media velocidad + trueno
x=lee(M+'Nova/O_18.wav');t0=golpes(x)[0];s=corta(x,t0,1.0,.002,.5,.001);s=S.resample(sat(s,3),int(len(s)*2.4));n=len(s);tr=fil(rn.normal(size=n),110,'low');tr/=np.abs(tr).max();s=nor(s,1)+tr*.8*np.exp(-np.arange(n)/r/.55);pon('boom',sat(fil(onda(s,60,6,.8),6000,'low'),2.),1.)
n=int(2.6*r);t=np.arange(n)/r;f=360+330*np.clip(np.sin(np.pi*t/2.6)*1.5,0,1);fa=2*np.pi*np.cumsum(f)/r;s=fil(np.tanh(2*np.sin(fa)),[300,2600],'band');s=s+.35*np.roll(s,int(.11*r))+.2*np.roll(s,int(.23*r));pon('alarma',s*np.minimum(1,t/.5)*np.minimum(1,(2.6-t)/.7),.42)
# motor diésel de 4 cilindros (hecho aquí): cada explosión empuja el tubo de escape, y encima van el golpeteo y el aire. Da la vuelta sin costura
def motor(exps,hz,sd):
    g=np.random.default_rng(sd);n=int(round(exps/hz*r));x=np.zeros(n);cl=np.zeros(n);cil=[1.,.84,.95,.76]
    for i in range(exps):
        p=(i/hz+g.normal()*.0006)*r;a=cil[i%4]*(1+g.normal()*.07);q=int(p)%n;m=int(.011*r);e=np.sin(np.pi*np.arange(m)/m)**2*np.exp(-np.arange(m)/m*2.2);x[(q+np.arange(m))%n]+=a*e
        m=int(.012*r);cl[(q+int(.0016*r)+np.arange(m))%n]+=a*(.6+.4*g.random())*g.normal(size=m)*np.exp(-np.arange(m)/r/.0022)
    w3=lambda y,fn:fn(np.tile(y,3))[n:2*n]
    def tubo(y):
        o=np.zeros(len(y))
        for fr,bw,k in[(58,26,1.),(112,34,.8),(188,50,.55),(327,80,.34),(540,130,.20),(860,220,.10)]:
            q=np.exp(-np.pi*bw/r);o+=S.lfilter([1-q],[1,-2*q*np.cos(2*np.pi*fr/r),q*q],y)*k*(fr/60)**1.75
        return o
    b=w3(x-x.mean(),tubo);b/=np.abs(b).max();c=w3(cl,lambda y:fil(y,[900,3600],'band'));c/=np.abs(c).max();am=w3(x,lambda y:fil(y,30,'low'));am/=am.max();air=w3(g.normal(size=n),lambda y:fil(y,[160,1500],'band'));air/=np.abs(air).max()
    y=np.tanh((b+.42*c+.22*air*(.35+.65*am))*1.7);y=w3(y,lambda y:fil(fil(y,[95,5600],'band'),150,'high'));y=np.tanh(y/np.abs(y).max()*1.6);k=int(.12*r);return np.concatenate([y[-k:],y,y[:k]])
pon('motor',motor(96,44.,3),.62)
# helicóptero (hecho aquí): cada pala que pasa golpea el aire (13 por segundo), con la turbina y el viento debajo. Da la vuelta sin costura
def rotor(pal,hz,sd):
    g=np.random.default_rng(sd);n=int(round(pal/hz*r));t=np.arange(n)/r;w3=lambda y,fn:fn(np.tile(y,3))[n:2*n];ru=g.normal(size=n);sor=np.zeros(n);aire=np.zeros(n)
    for i in range(pal):
        p=int(i/hz*r+g.normal()*.0008*r);a=[1,.90,.97,.86][i%4]*(1+g.normal()*.04);m=int(.060*r);k=np.arange(m)/r;e=np.exp(-k/.013)*np.minimum(1,k/.0022);sor[(p+np.arange(m))%n]+=a*e*np.sin(2*np.pi*(118*k-420*k*k));m=int(.070*r);k=np.arange(m)/r;aire[(p+np.arange(m)-int(.010*r))%n]+=a*np.sin(np.pi*k/.070)**2
    b=w3(sor,lambda y:fil(y,[70,900],'band'));b/=np.abs(b).max();c=w3(ru*(.20+aire),lambda y:fil(y,[180,1500],'band'));c/=np.abs(c).max();cy=round(1180*n/r)*r/n;c2=round(2360*n/r)*r/n
    tu=.5*np.sin(2*np.pi*cy*t+.5*np.sin(2*np.pi*(round(6*n/r)*r/n)*t))+.25*np.sin(2*np.pi*c2*t);so=w3(ru,lambda y:fil(y,[900,3400],'band'));so/=np.abs(so).max()
    y=w3(np.tanh((b*1.0+c*.9+tu*.05+so*.2)*2.8),lambda y:fil(y,150,'high'));y=y/np.abs(y).max();k=int(.12*r);return np.concatenate([y[-k:],y,y[:k]])
pon('rotor',rotor(26,13.,8),.70)
# corneta de camión: dos membranas desafinadas con su boca de metal
n=int(.62*r);t=np.arange(n)/r;y=np.zeros(n)
for f0,k in((311,1.),(392,.85)):
    fa=2*np.pi*np.cumsum(f0*(1-.05*np.exp(-t/.02))*(1+.0025*np.cumsum(rn.normal(size=n))/300))/r
    y+=k*np.tanh(3.2*np.sin(fa)+1.1*np.sin(2*fa+.6))
y+=.10*fil(rn.normal(size=n),[800,4000],'band');y=onda(onda(onda(fil(y,[220,5200],'band'),620,7,.8),1450,8,.9),2700,5,.9);e=np.minimum(1,t/.018)*np.minimum(1,(.62-t)/.07);y=y*e;y=y+.22*np.roll(y,int(.047*r))*(t>.047)+.12*np.roll(y,int(.103*r))*(t>.103);pon('bocina',sat(y,1.8),.7)
# todo seguido en un solo archivo con una marca al principio para no depender del descompresor
mar=np.zeros(int(.2*r));mar[int(.1*r):int(.1*r)+44]=.95;P=[mar];o=len(mar);I={}
for k,l in SO.items():
    I[k]=[]
    for s in l:I[k].append([round((o-.1*r)/r,4),round(len(s)/r,3)]);h=np.zeros(int(.07*r));P+=[s,h];o+=len(s)+len(h)
y=np.concatenate(P);W=RE+'/publico/p/son.mp3';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(r),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','112k',W],input=y.astype(np.float32).tobytes(),check=True)
open(RE+'/fuente/juego/2s-son.js','w').write('/* índice del paquete de sonidos: [inicio, duración] desde la marca. Lo escribe fuente/sonidos/arma_sonidos.py */\nconst SONES='+json.dumps(I,separators=(',',':'))+';\n')
print(round(o/r,1),'s',os.path.getsize(W)//1024,'KB');np.save('/tmp/r/so.npy',np.array([(k,i,s) for k,l in SO.items() for i,s in enumerate(l)],dtype=object),allow_pickle=True)
