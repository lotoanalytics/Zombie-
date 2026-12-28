import sys;sys.path.insert(0,'dom')
import numpy as np,json
from PIL import Image
import botas
e=lambda q:[[round(v*.8125,2) for v in p] for p in q]
AJ={'bota':{'vira':e([(140,350),(152,362),(175,374),(200,381),(250,386),(300,388),(350,385),(400,379),(440,368),(480,362),(520,363),(560,361),(600,357),(640,353),(662,350)]),
'piso':e([(140,397),(165,405),(200,413),(250,421),(300,428),(350,428),(385,424),(405,420),(414,412),(450,409),(480,410),(496,410),(497.5,428),(560,428),(610,426),(640,416),(667,402)]),
'boca':e([(461,84),(475,88),(490,96),(500,106),(520,111),(545,115),(570,119),(585,125),(600,133),(620,143),(640,153)]),
'punta':150*.8125,'punta_y':345*.8125,'talon_y':[156*.8125,345*.8125],'cana':440*.8125,'tacon':497*.8125,'talon':[699,488,609],'cana_y':560,'forro':(58,46,33),
'oreja':[537,566,557,602],'tira':e([(631,190),(633,170),(637,150),(645,139),(653,135),(660,140),(661,150),(655,163),(646,175),(637,185),(631,192)])}}
if __name__=='__main__':
    im=np.array(Image.open('botas.jpg').convert('RGB'));P,N,T,L,U,tex,_=botas.hace(im,AJ);np.savez('bota.npz',P=P,N=N,T=T,W=L[1],U=U);Image.fromarray(tex).save('bota.png');json.dump(AJ,open('bota_ajustes.json','w'));print(tex.shape,P.min(0),P.max(0))
    from ve import ve;s=P[:,0]>0;t=T[s[T].all(1)];uv=U[t].mean(1);h,w=tex.shape[:2];C=tex[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)][:,::-1].astype(float)*1.25
    ve(P-[P[s][:,0].mean(),0,0],t,[-1.4,-.6,0,2.2,3.14],'/tmp/v.png',C,e=2400,alto=620,inc=.3,cy=-.76)
