# jlin.py <image>... : mean brightness of a JPG (sRGB value, and as linear light in %), with its ISO, time and lens
import sys; from PIL import Image; import numpy as np
for f in sys.argv[1:]:
    im = Image.open(f); e = im.getexif().get_ifd(0x8769); a = np.asarray(im.convert('RGB').resize((400, 300)), float)/255
    l = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
    print(f[-19:], 'ISO', e.get(0x8827), '%.4fs' % float(e.get(0x829a) or 0), e.get(0xA405), 'mm sRGB', (255*a.mean((0, 1))).round(1), 'linear %', (100*l.mean((0, 1))).round(2), 'p50/p99 %', (100*np.percentile(l, [50, 99])).round(2))
