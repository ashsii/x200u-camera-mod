"""Report declared and real bit depth of a DNG's raw image. Usage: dng_depth.py <file.dng>..."""
import sys, tifffile, numpy as np
from math import gcd
for p in sys.argv[1:]:
    with tifffile.TiffFile(p) as t:
        pages = []
        for pg in t.pages:
            pages.append(pg); pages += list(pg.pages or [])
        print('\n###', p.replace('\\', '/').split('/')[-1])
        g = t.pages[0].tags
        for n in ('Make', 'Model', 'UniqueCameraModel', 'Software', 'DNGVersion', 'DateTime'):
            if n in g: print(' ', n, g[n].value)
        ex = g['ExifTag'].value if 'ExifTag' in g else {}
        print('  exif', {k: ex.get(k) for k in ('ExposureTime', 'ISOSpeedRatings', 'PhotographicSensitivity', 'FocalLength', 'FocalLengthIn35mmFilm') if ex.get(k)})
        for pg in pages:
            tg = {x.name: x.value for x in pg.tags.values()}
            print('  IFD', pg.shape, 'photometric', tg.get('PhotometricInterpretation'), 'bits', tg.get('BitsPerSample'), 'compr', tg.get('Compression'), 'black', tg.get('BlackLevel'), 'white', tg.get('WhiteLevel'), 'linTable', len(tg['LinearizationTable']) if 'LinearizationTable' in tg else None, 'opcodes', [k for k in tg if 'Opcode' in k], 'noise', str(tg.get('NoiseProfile'))[:90])
            if int(tg.get('PhotometricInterpretation', 0)) not in (32803, 34892): continue
            a = pg.asarray(); print('   array', a.shape, a.dtype, 'min', a.min(), 'max', a.max(), 'at max %', round(float((a == a.max()).mean())*100, 3))
            planes = {'R/G/B': a} if a.ndim == 3 else {f'{y}{x}': a[y::2, x::2] for y in (0, 1) for x in (0, 1)}
            for n, c in planes.items():
                h = np.bincount(c.ravel()); u = np.flatnonzero(h); d = np.diff(u); 
                lo, hi = np.percentile(c, [1, 99]).astype(int); seg = np.arange(lo, hi+1)
                print(f'   {n}: used codes {len(u)}, code gcd {int(np.gcd.reduce(u - u[0]))}, 1-99% = {lo}..{hi}, filled {100*(h[lo:hi+1] > 0).mean():.1f}%, share by code mod 16: {np.round(np.bincount(c.ravel() % 16, minlength=16)/c.size*100, 1).tolist()}')
