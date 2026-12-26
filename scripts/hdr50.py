# hdr50.py <prefix>... : noise of alternating frames <prefix>_0..3.raw (ISO 100, 1600, 100, 1600), from the difference of two frames with the same gain. Run with python -I
import sys, numpy as np
for p in sys.argv[1:]:
    f=[np.fromfile(f'{p}_{i}.raw','<u2').reshape(2048,2048).astype(np.float64) for i in range(4)]
    if f[0].std()>f[1].std(): f=[f[1],f[0],f[3],f[2]]
    lo=(f[0]-f[2]).std()/2**.5; hi=(f[1]-f[3]).std()/2**.5
    print(p.split('/')[-1],f'means {f[0].mean():.2f} {f[1].mean():.2f}  noise ISO 100: {lo:.3f}  ISO 1600: {hi:.3f} = {hi/16:.3f} in ISO 100 steps  -> {np.log2(lo/(hi/16)):.2f} stops cleaner shadows')
