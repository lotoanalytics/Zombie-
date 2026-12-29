from PIL import Image,ImageDraw,ImageFilter
import os,numpy as np
a=Image.open('/tmp/sd_limpio.png').convert('RGB');f=70;m=Image.new('L',a.size,0);ImageDraw.Draw(m).rectangle((f,f,a.width-f,a.height-f),fill=255);m=m.filter(ImageFilter.GaussianBlur(26));n=np.asarray(m).astype('f4');y=np.arange(a.height)[:,None];x=np.arange(a.width)[None,:];n=n*np.clip((a.height-20-y)/250,0,1)**.8*np.clip((a.width-10-x)/170,0,1)**.7;m=Image.fromarray(n.astype('u1'));w=2560;h=round(w*a.height/a.width);P='/home/claude/zombie-/publico/p/'
a.resize((w,h),1).save('/tmp/ver0.png');a.putalpha(m);a=a.resize((w,h),1);a.save(P+'mapa_sd.webp',quality=78,method=6);Image.open('/tmp/rd_limpio.png').resize((1428,984),1).save(P+'mapa_rd.webp',quality=74,method=6)
print([os.path.getsize(P+n)//1024 for n in('mapa_sd.webp','mapa_rd.webp')],a.size);Image.open('/tmp/ver0.png').crop((0,450,1000,1050)).save('/tmp/ver.png')
