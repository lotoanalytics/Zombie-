"""M4A1 Carbine: el arma 'mira' del juego, del diseño del dueño (disenos/mira.jpg).  python3 mira.py"""
from foto_arma import *
A=Arma('mira',(136,58,898,358),(-36,30));Y,Z,X=A.Y,A.Z,A.X;R,Q,S_=A.rec,A.pol,A.sil
# cañón
CB=133.5
A.tubo(140,180.5,CB,11.4);A.tubo(180,199,CB,8);A.tubo(182.5,187,CB,11);A.tubo(189,198,CB,11.5);A.tubo(198,249,CB,8.4);A.tubo(248,272,CB,7.3);A.tubo(270,352,CB,8.2)
A.tubo(130,172,CB,7.4,quita=1)
for a in range(6):   # las ranuras del tapallamas
    t=a*np.pi/3;u=X*np.cos(t)+(Y-CB)[None]*np.sin(t);w=-X*np.sin(t)+(Y-CB)[None]*np.cos(t);A.resta(np.maximum(np.maximum(np.abs(w)-2.1,3-u),(np.abs(Z-161)-14)[None]))
# mira delantera, anilla de la correa y tope
A.pon(S_(R(300,352,58,130)),8,1.6);A.pon(S_(R(303,350,118,147)),10,2);A.pon(S_(R(290,316,145,162)),4,1);A.pon(S_(R(336,350,140,165)),3,1)
an=np.maximum(np.maximum(np.abs(X)-18,(np.abs(Y-171.5)-8.5)[None]),(np.abs(Z-343)-2.6)[None]);A.suma(np.maximum(an,-np.maximum(np.abs(X)-14.5,(np.abs(Y-171.5)-5)[None])))
# guardamano
A.tubo(349,358,136,21,21.5,1.5);cy=I(Z,(357,136.6),(519,143));rx=I(Z,(357,24.5),(519,27));ry=I(Z,(357,29.6),(519,32.2));A.tubo(356.5,520,cy,rx,ry,2.5)
ra=np.minimum(np.abs((Z-371+6.05)%12.1-6.05)-.9,99);A.resta(np.maximum(np.maximum(ra[None],((np.sqrt((X/rx)**2+((Y-cy)/ry)[None]**2)-1)*rx+1.3)*-1),np.maximum(np.abs(Z-437)-72,4-np.abs(Y-cy))[None]))
A.tubo(519,540.5,145.5,I(Z,(519,19),(538,22.5)),I(Z,(519,24),(538,27.5)),1.5);A.tubo(539,546,146,14,18)
# receptor de arriba, riel y de abajo
A.pon(S_(R(542,735,108,167)),I(Y,(112,10.5),(127,11),(137,15),(166,15)),2);A.pon(S_(R(542,737,160,240)),13,2);A.pon(S_(Q([(540,160),(622,160),(622,240),(540,226)])),14.6,2);A.pon(S_(Q([(548,216),(622,232),(622,240),(548,225)])),15.6,1.5)
# guardamonte y gatillo: más finos
A.Vo['s']=np.where((R(616.5,669,200.5,240)<=0)[None]&(np.abs(X)>6),np.maximum(A.Vo['s'],np.maximum(np.abs(X)-6,-R(616.5,669,200.5,240)[None])*1.0+.0),A.Vo['s']).astype('f4')
A.Vo['s']=np.where((S_(R(640,660,201,233))<=.5)[None]&(R(643,660,203,233)<=0)[None]&(np.abs(X)>3.2),np.maximum(A.Vo['s'],np.abs(X)-3.2),A.Vo['s']).astype('f4')
# empuñadura
A.pon(S_(Q([(668,198),(712,198),(760,300),(758,316),(700,318),(680,262),(672,240)])),13.2,6)
# tubo y culata
A.tubo(728,741.5,151.5,17,17.3);A.tubo(740,760,151.5,14.2,14.5)
A.pon(S_(R(757.5,894,130,177)),I(Z,(758,16.5),(870,16.8),(893,18.5)),7);A.pon(S_(Q([(780,170),(894,170),(894,215),(884,258),(872,256),(780,212)])),8.5,2.5);A.pon(S_(R(880,894,133,262)),I(Y,(150,17.5),(195,16),(255,9)),3);A.pon(S_(R(782,826,180,205)),11,2);A.pon(S_(R(858,874,236,264)),3,1);A.pon(S_(R(796,810,198,212)),5,1.5)
# asa de cargar con su mira trasera
A.pon(S_(R(542,716,66,116)),I(Y,(70,8.6),(100,8.8),(112,10.5)),1.8);A.pon(S_(R(660,704,66,112)),10.2,1.5);A.resta(np.maximum(np.abs(X)-6.3,Q([(670,60),(710,60),(710,83),(670,83)])[None]));A.pon(R(689,692.5,74,86),3.2,1)
A.vara((-16.5,82,689.5),(-9,82,689.5),8.2);A.vara((9,82,689.5),(11.6,82,689.5),4);A.suma(np.maximum(np.hypot(X,(Z-688)[None])-11.6,(np.abs(Y-102.5)-4.6)[None]))
for z in(557.5,664.5):A.cruza(z,115.5,9,8,25.5,2.5)
A.pon(R(543,567,108,121),9,1.5,13);A.pon(R(651,675,108,121),9,1.5,13)
# palanca de montar
A.pon(R(703,722.5,118,129),22,2.2,24);A.pon(R(690,722,121,134),12,1.5)
# lado derecho: defensor de casquillos, empujador y tapa de la ventana
p=np.maximum(np.maximum(np.maximum((np.abs(Y-134)-10.5)[None]+np.maximum(-X-16,0)*.35,(630-Z)[None]+np.maximum(-X-14,0)*.15),(Z-650)[None]+np.maximum(-X-14,0)*.95),np.maximum(-X-27,X+8));A.suma(p)
A.vara((-13,149,676),(-25,149,714),7.4);A.vara((-24.5,149,712),(-29.5,149,725),7.0)
A.pon(Q([(545,159),(634,159),(634,173),(545,173)]),0,1.5,17);A.resta(np.maximum(X+13.4,Q([(549,134),(632,134),(632,151),(549,151)])[None]));A.cruza(624,186,5,-15.5,0)
# lado izquierdo: retén del cerrojo, botón del cargador y seguro
A.pon(Q([(616,152),(628,152),(628,185),(617,185)]),16.2,1.5,0);A.cruza(598.5,187,6.2,0,17);A.cruza(682,187.5,6,0,16);A.pon(R(682,701,184,191),16.6,1.5,0)
# cargador
li=Q([(540,218.5),(548,221),(617,236.5),(617,400),(500,400),(500,218.5)]);A.pon(S_(li),9.4,1.5,p='c');A.pon(Q([(557,172),(613,172),(612,262),(551,262)]),8.6,1.5,p='c')
# el hueco del cargador no se mezcla con el arma
A.Vo['s']=np.maximum(A.Vo['s'],-(A.pol([(552,225.5),(614,239),(614,400),(500,400),(500,225.5)])[None])).astype('f4')
A.osc=lambda c,n:(np.hypot(c[:,0],c[:,1]-CB)<7.9)&(c[:,2]<176)&(c[:,2]>141.5)
if __name__=='__main__':A.atlas(2);A.guarda()
