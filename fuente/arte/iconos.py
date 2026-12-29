"""Convierte las siluetas (fondo magenta) en iconos de una sola línea. uso: python3 iconos.py <carpeta con sil_*.png> <salida.js>"""
import sys,cv2,numpy as np,json
D,S=sys.argv[1:3];O={}
def sil(f):
    m=cv2.imread(f).astype(int);k=((m[...,2]<140)&(m[...,0]<140)).astype(np.uint8)*255;return k
def camino(k,W,H,marg,gordo=0,tol=.9,minA=60):
    if gordo:k=cv2.dilate(k,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(gordo*2+1,)*2))
    k=cv2.GaussianBlur(k,(0,0),1.6);k=(k>127).astype(np.uint8)*255;y,x=np.where(k);x0,x1,y0,y1=x.min(),x.max(),y.min(),y.max();e=min((W-2*marg)/(x1-x0),(H-2*marg)/(y1-y0));ox=(W-(x1-x0)*e)/2;oy=(H-(y1-y0)*e)/2
    C,_=cv2.findContours(k,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);d=''
    for c in C:
        if abs(cv2.contourArea(c))<minA:continue
        p=cv2.approxPolyDP(c,tol,True)[:,0].astype(float);p=(p-[x0,y0])*e+[ox,oy];q=np.round(p*10).astype(int);d+='M%s %s'%tuple(q[0]/10)
        u=q[0]
        for v in q[1:]:
            w=v-u;u=v
            if w.any():d+='l%g %g'%(w[0]/10,w[1]/10)
        d+='z'
    return d.replace('.0 ',' ').replace(' 0.',' .').replace('l0.','l.').replace('-0.','-.')
for n,a in(('corre','corre2'),('salta','salta'),('agacha','agacha'),('acuesta','acuesta')):O[n]=[96,96,camino(sil(f'{D}/sil_{a}.png'),96,96,2,2,1.1)]
for n in('pistola','sub','rifle','mira','fran','escopeta'):O['w_'+n]=[150,56,camino(sil(f'{D}/sil_w_{n}.png'),150,56,2,1,1.0,30)]
open(S,'w').write('/* siluetas sacadas de las posturas del propio personaje y de nuestras armas: [ancho, alto, trazo]. Lo escribe fuente/arte/iconos.py */\nconst SILU='+json.dumps(O,separators=(',',':'))+';\n')
print({k:len(v[2]) for k,v in O.items()})
