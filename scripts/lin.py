# lin.py <dng>... : mean light per channel as a fraction of full scale, and the same divided by ISO x time (sensitivity of the readout)
import sys, tifffile, numpy as np
for f in sys.argv[1:]:
    t = tifffile.TiffFile(f); ps = [p for p in t.pages] + [s for p in t.pages if p.pages for s in p.pages]
    p = max((q for q in ps if q.tags.get('PhotometricInterpretation') and int(q.tags['PhotometricInterpretation'].value) == 32803), key=lambda q: q.shape[0]*q.shape[1])
    a = p.asarray().astype(float); bl = p.tags[50714].value; b = bl[0]/bl[1] if len(bl) == 8 else float(np.ravel(bl)[0]); w = float(np.ravel(p.tags[50717].value)[0])
    e = t.pages[0].tags['ExifTag'].value; x = e['ExposureTime']; s = x[0]/x[1]; iso = np.ravel(e['ISOSpeedRatings'])[0]
    m = [(a[i::2, j::2].mean() - b)/(w - b) for i in (0, 1) for j in (0, 1)]
    print(f[-19:], f'black {b:.0f} white {w:.0f} 1/{1/s:.0f}s ISO {iso} full-scale %', [round(100*v, 3) for v in m], 'per ISO*s x1e6', [round(1e6*v/(iso*s), 3) for v in m])
