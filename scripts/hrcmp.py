# hrcmp.py <out.png> <a.jpg> <b.jpg> ... : mean brightness and colour, fine detail (spread of luma after removing a blur of 1, 2 and 4 px) in the sharpest 1024 px tile of the first photo, crops side by side
import sys, numpy as np
from PIL import Image, ImageFilter
fs=sys.argv[2:]; ims=[Image.open(f).convert('RGB') for f in fs]; T=1024
def det(im,r): y=im.convert('L'); return np.asarray(y,np.float32)-np.asarray(y.filter(ImageFilter.GaussianBlur(r)),np.float32)
d=det(ims[0].resize((ims[0].width//4,ims[0].height//4)),2); t=T//4
b=max(((d[y:y+t,x:x+t].std(),x*4,y*4) for y in range(t//2,d.shape[0]-t-t//2,t//2) for x in range(t//2,d.shape[1]-t-t//2,t//2)))
o=Image.new('RGB',(480*len(ims),960))
for i,(f,im) in enumerate(zip(fs,ims)):
    x,y=int(b[1]*im.width/ims[0].width),int(b[2]*im.height/ims[0].height); c=im.crop((x,y,x+T,y+T)); m=np.asarray(im.resize((im.width//16,im.height//16)),np.float32).mean((0,1)); L=np.asarray(c.convert('L'),np.float32).mean()
    print(f.replace('\\','/').split('/')[-1],im.size,'mean',m.round(1),'tile',(x,y),'luma %.1f'%L,'detail r1/2/4 as %% of luma',[round(float(det(c,r).std()/L*100),2) for r in (1,2,4)])
    o.paste(im.resize((480,480*im.height//im.width)).crop((0,80,480,560)),(480*i,0)); o.paste(c.crop((272,272,752,752)),(480*i,480))
o.save(sys.argv[1])
