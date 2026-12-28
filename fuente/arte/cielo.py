"""Pinta el cielo: R = cuánta nube, G = luz de la nube. Da la vuelta completa. -> publico/p/cielo.webp"""
import numpy as np,cv2,os
from scipy.ndimage import gaussian_filter as gf
from PIL import Image
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico/p/');W,H=2048,512;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nW(s,seed,sy=None):a=gf(np.random.default_rng(seed).standard_normal((H,W)).astype(np.float32),(sy or s,s),mode=('reflect','wrap'));return(a-a.mean())/a.std()
def fbm(s,sy,seed,n=7,k=.56,bill=0):
    o=0
    for i in range(n):q=nW(max(.6,s/2**i),seed+i,max(.6,sy/2**i));o=o+(q if i<1 or not bill else (1.25-np.abs(q)*1.6))*k**i
    return(o-o.mean())/o.std()
el=1-yy/H # 0 abajo (horizonte) .. 1 arriba
f=fbm(62,30,400,bill=1)*.95+fbm(150,60,500,3)*.55;u=.55+1.5*np.abs(el-.33)**1.2+1.2*ss(.14,.02,el);d=f-u;cov=ss(0,.55,d)
de=np.clip(d,0,1.6);tau=np.zeros_like(de)
for k in range(1,15):tau+=np.roll(np.vstack([np.zeros((k*3,W),np.float32),de[:-k*3]]),k*2,1)
l=.56+.46*np.exp(-tau*.16)+.05*np.clip(de-gf(de,5),-1,1);l=gf(l,1.2)
ci=ss(.9,2.8,nW(80,300,7)+.45*nW(22,301,3))*.35*ss(.25,.7,el);l=np.where(ci>cov,.95,l);cov=np.maximum(cov*.96,ci);l=np.clip(l,0,1)
Image.fromarray((np.stack([cov,l,cov*0],-1)*255).astype(np.uint8)).save(P+'cielo.webp',quality=82,method=6)
sky=np.stack([.80-.42*el,.62-.2*el,.45-.27*el],-1);cv2.imwrite('/tmp/cie.jpg',(sky*(1-cov[...,None])+cov[...,None]*l[...,None])*255)
