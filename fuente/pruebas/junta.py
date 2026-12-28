import sys
from PIL import Image
o=sys.argv[1];l=[Image.open(f'/tmp/{k}.png').convert('RGB') for k in sys.argv[2:]]
im=Image.new('RGB',(sum(i.width for i in l),max(i.height for i in l)));x=0
for i in l:im.paste(i,(x,0));x+=i.width
im.save(o)
