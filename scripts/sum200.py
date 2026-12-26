# sum200.py <200 MP prefix> <50 MP prefix> : frames <prefix>_0..3 (gain alternates low, high), same light and settings. Four 200 MP pixels of one colour are summed to one 50 MP pixel. Noise from the difference of two frames with the same gain
import sys, numpy as np
def load(p): return [np.fromfile(f'{p}_{i}_2048x2048.raw', '<u2').reshape(2048, 2048).astype(np.float64) - 64 for i in range(4)]
def pair(f):
    g = sorted(range(4), key=lambda i: f[i].mean()); return (f[g[0]], f[g[1]]), (f[g[2]], f[g[3]])
bin2 = lambda a: a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]
a, b = load(sys.argv[1]), load(sys.argv[2])
for name, x, y in zip(('low ISO', 'high ISO'), pair(a), pair(b)):
    s = [bin2(v)[256:768, 256:768] for v in x]; c = [v[768:1280, 768:1280] for v in y]
    for lab, q, top in (('200 MP summed', s, 959 * 4), ('50 MP', c, 959)):
        m = (q[0].mean() + q[1].mean()) / 2; n = (q[0] - q[1]).std() / 2**.5
        print(f'{name:8} {lab:14} signal {m:8.2f}  noise {n:6.3f}  signal/noise {m / n:6.2f}  clips at {top / m:6.1f} x this light  max pixel {max(v.max() for v in q):.0f} of {top}')
