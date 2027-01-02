"""Plantillas de las armas con los dos lados: una lámina por arma, sacada del arma que tiene el juego. Corre:  python3 plantillas.py
Fucsia: el cuerpo. Fucsia oscuro: piezas y huecos. Azul: lo que se mueve aparte (el cargador). Deja laminas/ y plantillas.json"""
import sys,os,json,base64,io,http.server,threading,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
AQ=os.path.dirname(os.path.abspath(__file__));SAL=AQ+'/laminas/'
NOM=[('pistola','Pistola'),('sub','Subfusil'),('rifle','Fusil'),('mira','Fusil con mira'),('fran','Francotirador'),('escopeta','Escopeta')]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=AQ+'/../../publico'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1000,'height':500});g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}");g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function('!!window.__f',timeout=90000,polling=200)
    A=g.evaluate("()=>Object.fromEntries(Object.keys(W).map(k=>[k,['s','c'].map(q=>{const B=new MB();arma(B,k,q);return B.v.filter((v,i)=>i%13<9)})]))")
    F=g.evaluate("""async()=>{while(trans)await new Promise(r=>setTimeout(r,20));const f=env.fog,o={};setSky(.45);env.fog=[.60,.62,.60];env.sc=[6.5,6.2,5.8];env.sky=[2.6,2.7,2.9];for(const k in W){const B=new MB();arma(B,k);B.ex=0;const m=mesh(B),w=1000,h=420,c=document.createElement('canvas');c.width=w;c.height=h;cv.width=w*2;cv.height=h*2;const g=AGARRE[k],z0=-(g.cul||.07),z1=g.boca,zc=(z0+z1)/2,L=z1-z0;const E={items:[{m,x:0,y:300,z:0,ry:0}],chars:[],lights:[],mk:camp.mk,dc:camp.dc,ws:150,ground:groundM};cam([0,300-.06,zc],L*1.2+.73,.16,1.42,.27,w/h);G.clave='';G.ord=null;render(E,0);c.getContext('2d').drawImage(cv,0,0,w,h);o[k]=c.toDataURL('image/png')}return o}""");b.close()
VERDE,FU,FO,AZ=(0,177,64),np.array([236,20,205.]),np.array([150,8,128.]),np.array([40,110,235.]);AN,AL,SS=1536,1024,2
def pinta(im,zb,t,c,px,ejes,S):
    r,u,m=map(np.array,ejes);q=t.reshape(-1,3);x=(px[0]+q@r*S)*SS;y=(px[1]-q@u*S)*SS;z=q@m;n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;so=.62+.38*np.clip(n@m,0,1)+.12*np.clip(n@u,-1,1);X,Y,Z=(a.reshape(-1,3) for a in(x,y,z))
    for i in np.where(n@m>1e-4)[0]:
        a,b_=X[i],Y[i];x0,x1=int(max(0,np.floor(a.min()))),int(min(AN*SS-1,np.ceil(a.max())));y0,y1=int(max(0,np.floor(b_.min()))),int(min(AL*SS-1,np.ceil(b_.max())));d=(a[1]-a[0])*(b_[2]-b_[0])-(a[2]-a[0])*(b_[1]-b_[0])
        if x1<x0 or y1<y0 or abs(d)<1e-9:continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1]+.5;s=((xx-a[0])*(b_[2]-b_[0])-(a[2]-a[0])*(yy-b_[0]))/d;v=((a[1]-a[0])*(yy-b_[0])-(xx-a[0])*(b_[1]-b_[0]))/d;k=(s>=-1e-3)&(v>=-1e-3)&(s+v<=1.001);zz=Z[i,0]+s*(Z[i,1]-Z[i,0])+v*(Z[i,2]-Z[i,0]);W=zb[y0:y1+1,x0:x1+1];k&=zz>W
        if k.any():W[k]=zz[k];im[y0:y1+1,x0:x1+1][k]=np.clip(c[i]*so[i],0,255)
J={}
for n,(k,nom) in enumerate(NOM,1):
    if k=='pistola':continue   # la suya la hace plantilla_pistola.py, con el diseño ya puesto
    T=[];C=[]
    for q in(0,1):
        v=np.array(A[k][q]).reshape(-1,3,9);T.append(v[:,:,:3]);lu=v[:,0,6:9].max(1)
        C.append(np.where((lu<.022)[:,None],FO,FU) if q==0 else np.repeat(AZ[None],len(v),0)*(np.where(lu<.022,1,.8)[:,None]))
    t,c=np.concatenate(T),np.concatenate(C);
    if k in('sub','rifle','mira'):   # la ventana de los casquillos va solo en el lado derecho
        q=t.mean(1);c[(q[:,0]>.016)&(q[:,2]>.04)&(q[:,2]<.18)&(q[:,1]>-.02)&(q[:,1]<.055)]=FU
    lo,hi=t.reshape(-1,3).min(0),t.reshape(-1,3).max(0);ce=(lo+hi)/2;L=hi[2]-lo[2];H_=hi[1]-lo[1];An=hi[0]-lo[0];t=t-ce
    # los dos lados y arriba en una columna; frente y atrás en la otra
    S=min((AL-4*44)/(2*H_+An),(AN-2*50-2*70)/(L+2*An));g=(AL-(2*H_+An)*S)/4;x0=(AN-(L*S+2*An*S+140))/2;cx=x0+L*S/2;y1=g+H_*S/2;y2=2*g+1.5*H_*S;y3=3*g+2*H_*S+An*S/2;ym=(y1+y2)/2;xf=x0+L*S+70+An*S/2
    if L*S<AN*.5:xf+=60
    V=dict(izquierda=((cx,y1),((0,0,-1),(0,1,0),(1,0,0))),derecha=((cx,y2),((0,0,1),(0,1,0),(-1,0,0))),arriba=((cx,y3),((0,0,-1),(-1,0,0),(0,1,0))),frente=((xf,ym),((1,0,0),(0,1,0),(0,0,1))),atras=((xf+70+An*S,ym),((-1,0,0),(0,1,0),(0,0,-1))))
    im=np.ones((AL*SS,AN*SS,3))*np.array(VERDE,float);zb=np.full((AL*SS,AN*SS),-1e9)
    for px,ej in V.values():pinta(im,zb,t,c,px,ej,S)
    Image.fromarray(im.clip(0,255).astype('u1')).resize((AN,AL),Image.LANCZOS).save(f'{SAL}{n}-plantilla-{nom.lower().replace(" ","-")}.png')
    J[k]=dict(nombre=nom,px_por_unidad=round(S,2),centro=[round(float(v),5) for v in ce],vistas={a:[round(float(z),1) for z in b_[0]] for a,b_ in V.items()},largo=round(float(L),4),alto=round(float(H_),4));print(k,round(S),J[k]['vistas'],'abajo',round(y3+An*S/2))
json.dump(J,open(AQ+'/plantillas-dos-lados.json','w'),indent=1,ensure_ascii=False)
# la hoja con las seis, como se ven en el juego
o=Image.new('RGB',(1640,1500),(36,38,36));d=ImageDraw.Draw(o);fo=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s);d.text((40,24),'Armas que hay en el juego',font=fo(40),fill=(240,236,222))
for i,(k,nom) in enumerate(NOM):
    f=Image.open(io.BytesIO(base64.b64decode(F[k].split(',')[1]))).convert('RGB').resize((760,319),Image.LANCZOS);x,y=40+i%2*800,100+i//2*460;o.paste(f,(x,y));d.text((x,y+330),f'{i+1}. {nom}',font=fo(30),fill=(240,196,70))
o.save(SAL+'0-armas-del-juego.png')
