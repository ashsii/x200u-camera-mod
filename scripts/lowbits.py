# lowbits.py <file.dng> ... : how many of a RAW file's bits carry data (share of pixels that are multiples of 2, 4, 8, 16, and used values per 64 codes)
import sys, numpy as np, tifffile
for f in sys.argv[1:]:
    t = tifffile.TiffFile(f); pages = [p for q in t.pages for p in [q, *(q.pages or [])]]; p = max((p for p in pages if p.photometric == 32803), key=lambda p: p.shape[0] * p.shape[1])
    g = lambda n: next((q.tags[n].value for q in [p, *pages] if n in q.tags), None); d = p.asarray(); v = d[1000:3000, 1000:3000]; u = np.unique(v); m = int(np.median(v)); print(f.split('/')[-1], p.shape, 'black', g(50714), 'white', g(50717), 'focal', g(37386), 'ISO', g(34855), 'range', int(v.min()), int(v.max()))
    print('   multiples of 2/4/8/16: ' + ' '.join('%.1f %%' % (100 * float((v % k == 0).mean())) for k in (2, 4, 8, 16)), '| values used between', m - 32, 'and', m + 31, ':', int(((u >= m - 32) & (u < m + 32)).sum()), 'of 64')
