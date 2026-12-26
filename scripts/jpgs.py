import sys
from PIL import Image, ImageOps
o=sys.argv[1]; r=[]
for p in sys.argv[2:]:
    i=ImageOps.exif_transpose(Image.open(p)); print(p[-24:],i.size); i.thumbnail((700,700)); r.append(i)
W=sum(i.width for i in r); s=Image.new('RGB',(W,700)); x=0
for i in r: s.paste(i,(x,0)); x+=i.width
s.save(o)
