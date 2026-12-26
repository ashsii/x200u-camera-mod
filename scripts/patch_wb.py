# patch_wb.py <screenshot>... : colour of fixed patches of the test scene (1080 wide screenshot): white table from bright to dark, then two deep shadows. Linear light in % of green, R/G, B/G; shadows as R G B in %
import sys, numpy as np; from PIL import Image
P = {'bright': (690, 860), 'upper': (900, 700), 'mid': (760, 1000), 'low': (560, 1300)}; D = {'dark1': (135, 1437), 'dark2': (225, 1257), 'dark3': (980, 1330)}
for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert('RGB'), float)/255; l = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)*100; s = f.replace('\\', '/').split('/')[-1][:-4].ljust(12)
    m = lambda x, y: l[y-25:y+25, x-25:x+25].reshape(-1, 3).mean(0)
    for n, q in P.items(): v = m(*q); s += f' | {n} {v[1]:5.2f} {v[0]/v[1]:.2f} {v[2]/v[1]:.2f}'
    for n, q in D.items(): s += f' | {n} ' + '/'.join(f'{x:.2f}' for x in m(*q))
    print(s)
