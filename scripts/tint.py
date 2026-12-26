# tint.py <screenshot or JPG>... : colour of the picture by brightness. Preview area only for screenshots (1080 wide). Linear light in %, per brightness decile: R G B and G/((R+B)/2)
import sys, numpy as np; from PIL import Image
for f in sys.argv[1:]:
    im = Image.open(f).convert('RGB')
    if im.size[0] == 1080: im = im.crop((120, 560, 960, 1480))
    a = np.asarray(im.resize((im.size[0]//4, im.size[1]//4), Image.BOX), float).reshape(-1, 3)/255
    l = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)*100; o = np.argsort(l.sum(1)); m = l.mean(0)
    print(f.replace('\\', '/').split('/')[-1], 'mean', m.round(2), 'G/RB %.2f' % (2*m[1]/(m[0]+m[2]+1e-9)))
    for i, q in enumerate(np.array_split(o, 10)):
        if i % 3 == 0: v = l[q].mean(0); print('   decile', i, v.round(2), 'G/RB %.2f' % (2*v[1]/(v[0]+v[2]+1e-9)))
