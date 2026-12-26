# tintcmp.py <High Resolution reference.png> <screenshot.png>... : colour of a preview against the reference, same scene and settings. Preview in 28 x 40 blocks (controls left out), sorted by the reference's
# brightness; per group: green level, then R/G and B/G relative to the reference (1.00 = same colour); darkest group as R G B in % linear light
import sys, numpy as np; from PIL import Image
def load(f):
    a = np.asarray(Image.open(f).convert('RGB'), float)[520:1480, 40:960]/255; l = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)*100
    return l[:, :920].reshape(40, 24, 40, 23, 3).mean((1, 3)).reshape(-1, 3)
r = load(sys.argv[1]); o = np.argsort(r.sum(1)); G = np.array_split(o, 5)
print('reference'.ljust(12), ' | '.join('/'.join(f'{x:.2f}' for x in r[g].mean(0)) for g in G))
for f in sys.argv[2:]:
    t = load(f); s = f.replace('\\', '/').split('/')[-1][:-4].ljust(12) + ' dark ' + '/'.join(f'{x:.2f}' for x in t[G[0]].mean(0))
    for n, g in zip(('20-40%', '40-60%', '60-80%', '80-100%'), G[1:]): a, b = t[g].mean(0), r[g].mean(0); s += f' | {n} G {a[1]:.2f} R {a[0]/a[1]/(b[0]/b[1]):.2f} B {a[2]/a[1]/(b[2]/b[1]):.2f}'
    print(s)
