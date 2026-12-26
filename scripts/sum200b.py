# sum200b.py <folder> : frames <d|e><0|18>_<iso>_0..3 with one gain each. Noise from differences of neighbouring frames, middle value of three, per 50 MP pixel in steps of the 10-bit data
import sys, numpy as np
D = sys.argv[1]; load = lambda n: [np.fromfile(f'{D}/{n}_{i}_2048x2048.raw', '<u2').reshape(2048, 2048).astype(np.float64) - 64 for i in range(4)]
bin2 = lambda a: (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2])[256:768, 256:768] / 4
print('b0 frame means', [round(float(np.fromfile(f'{D}/b0_{i}_2048x2048.raw', "<u2").mean()) - 64, 1) for i in range(4)])
for e, l in (('d', '1 ms (nearly black)'), ('e', '100 ms')):
    for g in (100, 400):
        r = []
        for n, f in (('0', bin2), ('18', lambda a: a[768:1280, 768:1280])):
            q = [f(v) for v in load(f'{e}{n}_{g}')]; ns = float(np.median([(x - y).std() / 2**.5 for x, y in zip(q, q[1:])])); r.append((np.mean([v.mean() for v in q]), ns))
        (m0, n0), (m1, n1) = r; print(f'{l:20} ISO {g}: 200 MP summed signal {m0:7.2f} noise {n0:.3f} | 50 MP signal {m1:7.2f} noise {n1:.3f} | noise ratio 50/200: {n1 / n0:.2f} = {np.log2(n1 / n0):+.2f} stops')
