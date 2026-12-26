# dngblack.py <dng>... : per colour channel, level of the darkest and the middle tiles relative to the black level written in the DNG (codes), levels, neutral
import sys, tifffile, numpy as np
for f in sys.argv[1:]:
    t = tifffile.TiffFile(f); ps = [p for p in t.pages] + [s for p in t.pages if p.pages for s in p.pages]
    p = max((q for q in ps if q.tags.get('PhotometricInterpretation') and int(q.tags['PhotometricInterpretation'].value) == 32803), key=lambda q: q.shape[0]*q.shape[1])
    a = p.asarray(); g = lambda n: (p.tags.get(n) or t.pages[0].tags.get(n)); bl = np.array(g('BlackLevel').value, float); bl = bl[::2]/bl[1::2] if bl.size == 8 else bl
    cfa = bytes(p.tags[33422].value); e = t.pages[0].tags['ExifTag'].value; n = np.array(t.pages[0].tags['AsShotNeutral'].value, float); n = n[::2]/n[1::2]
    bg = t.pages[0].tags.get('BaselineExposure'); bld = p.tags.get(50715)
    print(f.split('/')[-1], a.shape, 'black', bl, 'white', p.tags[50717].value, 'ISO', np.ravel(e['ISOSpeedRatings'])[0], 'exp', e['ExposureTime'], 'neutral', n.round(3), 'baseline', bg.value if bg else None, 'delta', bld is not None)
    N = 64; b0 = bl if bl.size == 4 else np.repeat(bl[:1], 4)
    for k, (i, j) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
        c = a[i::2, j::2].astype(np.float32); H, W = c.shape[0]//N*N, c.shape[1]//N*N; m = c[:H, :W].reshape(H//N, N, W//N, N).mean((1, 3)).ravel() - b0[k]
        print('   ', 'RGB'[cfa[k]], 'tiles p1 %.2f p10 %.2f p50 %.2f p90 %.2f p99 %.2f' % tuple(np.percentile(m, [1, 10, 50, 90, 99])), 'min code', int(c.min()), 'std(dark) %.2f' % (np.diff(c[:, :200], axis=1).std()/2**.5))
