# black.py <stock.dng> <mod.dng>... : same scene, same settings. Fits mod = a*stock + b per colour channel over tiles; b is the black offset in 14-bit codes
import sys, tifffile, numpy as np
def load(f):
    t = tifffile.TiffFile(f); ps = [p for p in t.pages] + [s for p in t.pages if p.pages for s in p.pages]
    p = max((q for q in ps if q.tags.get('PhotometricInterpretation') and int(q.tags['PhotometricInterpretation'].value) == 32803), key=lambda q: q.shape[0]*q.shape[1])
    a = p.asarray().astype(float); bl = p.tags[50714].value; b = bl[0]/bl[1] if len(bl) == 8 else float(np.ravel(bl)[0]); w = float(np.ravel(p.tags[50717].value)[0]); h, v = a.shape[0]//2*2, a.shape[1]//2*2; a = a[:h, :v] - b
    n = 64; out = []
    for i in (0, 1):
        for j in (0, 1):
            c = a[i::2, j::2]; H, W = c.shape[0]//n*n, c.shape[1]//n*n; out.append(c[:H, :W].reshape(H//n, n, W//n, n).mean((1, 3)).ravel())
    return np.array(out), w - b, f
s, sw, _ = load(sys.argv[1]); print('stock darkest tiles (codes)', np.percentile(s, 1, axis=1).round(2), 'mean', s.mean(1).round(1))
for f in sys.argv[2:]:
    m, mw, _ = load(f); print(f[-19:], 'darkest tiles', np.percentile(m, 1, axis=1).round(2), 'mean', m.mean(1).round(1))
    for k, c in enumerate('R Gr Gb B'.split() if True else ''):
        lo = s[k] < np.percentile(s[k], 60); a, b = np.polyfit(s[k][lo]*mw/sw, m[k][lo], 1); print('   ch', k, 'slope %.3f offset %.2f codes' % (a, b))
