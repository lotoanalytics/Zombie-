"""Lámina de la pistola con el diseño del dueño ya puesto en cuatro vistas y el lado derecho en fucsia, para que se diseñe aparte."""
import os,numpy as np,cv2
AQ=os.path.dirname(os.path.abspath(__file__));im=cv2.imread(AQ+'/disenos/pistola.jpg').astype(np.float32);v=im[...,1]-np.maximum(im[...,0],im[...,2]);al=np.clip((48-cv2.GaussianBlur(v,(0,0),.7))/24,0,1)
im[...,1]-=np.maximum(v,0)*(al>0);F=1.10;VE=np.array([64,177,0.]);O=np.ones((1024,1536,3))*VE;FU,FO=np.array([205,20,236.]),np.array([128,8,150.])
def pega(caja,cx,cy,img,a):
    x0,y0,x1,y1=caja;t=(int(round((x1-x0)*F)),int(round((y1-y0)*F)));q=cv2.resize(img[y0:y1,x0:x1],t,interpolation=cv2.INTER_CUBIC);m=cv2.resize(a[y0:y1,x0:x1],t,interpolation=cv2.INTER_CUBIC).clip(0,1)[...,None];x,y=int(cx-t[0]/2),int(cy-t[1]/2);O[y:y+t[1],x:x+t[0]]=O[y:y+t[1],x:x+t[0]]*(1-m)+q.clip(0,255)*m
LA=(390,38,860,402)
D=np.ones_like(im)*FU
# lo que se sabe del otro lado: cachas, gatillo, martillo, miras y base
for P in([(692,133),(697,125),(722,124),(724,113),(812,113),(816,118),(819,131),(806,149),(801,163),(800,185),(806,215),(818,262),(836,326),(843,360),(841,378),(836,381),(766,381),(757,365),(738,300),(716,222),(711,205),(702,165)],[(612,143),(664,143),(664,165),(630,200),(604,202)],[(821,58),(846,55),(846,80),(829,98)],[(417,53),(417,40),(443,40),(443,53)],[(784,58),(784,40),(804,40),(804,58)],[(738,383),(842,383),(842,400),(738,400)]):cv2.fillPoly(D,[np.array(P,np.int32)],FO.tolist(),cv2.LINE_AA)
R=D[:,::-1].copy();AR=al[:,::-1].copy();W=im.shape[1];LD=(W-LA[2],LA[1],W-LA[0],LA[3]);cx=560
pega(LA,cx,236,im,al);pega(LD,cx,672,R,AR);pega((278,588,748,672),cx,944,im,al);pega((792,444,858,812),980,454,im,al);pega((900,444,974,812),1130,454,im,al)
cv2.imwrite(AQ+'/laminas/1-plantilla-pistola.png',O.clip(0,255).astype('u1'))
