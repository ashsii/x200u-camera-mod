# heads.py <heads.bin> <names.txt> : black and white level, ISO, lens of many DNGs, from their first 48 KB
import sys, struct, collections
b = open(sys.argv[1], 'rb').read(); names = open(sys.argv[2]).read().split(); N = 49152; T = {1:1,2:1,3:2,4:4,5:8,7:1,9:4,10:8,12:8}; res = collections.defaultdict(list)
def ifd(h, o, e, tags, depth=0):
    if o + 2 > len(h) or depth > 3: return
    n = struct.unpack_from(e+'H', h, o)[0]
    for i in range(n):
        if o + 2 + i*12 + 12 > len(h): return
        t, ty, c, v = struct.unpack_from(e+'HHII', h, o + 2 + i*12); sz = T.get(ty, 1) * c; p = v if sz > 4 else o + 2 + i*12 + 8
        if t in (330, 34665):
            for k in range(min(c, 4)):
                q = struct.unpack_from(e+'I', h, p + 4*k)[0] if p + 4*k + 4 <= len(h) else 0
                if q: ifd(h, q, e, tags, depth + 1)
        elif t in (256, 257, 258, 34855, 50714, 50717, 37386, 50712) and p + sz <= len(h):
            f = {3:'H',4:'I'}.get(ty); val = struct.unpack_from(e+f, h, p)[0] if f else round(struct.unpack_from(e+'I', h, p)[0] / max(1, struct.unpack_from(e+'I', h, p+4)[0]), 2) if ty in (5,10) else None
            tags[t] = max(tags.get(t, 0), val) if t in (256, 257) else val
for i, n in enumerate(names):
    h = b[i*N:(i+1)*N]
    if h[:2] not in (b'II', b'MM'): res['unreadable'].append((n, 0)); continue
    e = '<' if h[:2] == b'II' else '>'; g = {}; ifd(h, struct.unpack_from(e+'I', h, 4)[0], e, g)
    res[(g.get(256), g.get(257), 'bits/sample', g.get(258), 'black', g.get(50714), 'white', g.get(50717), 'focal', g.get(37386), 'curve' if 50712 in g else 'no curve')].append((n, g.get(34855) or 0))
for k, v in sorted(res.items(), key=lambda x: -len(x[1])): print(len(v), k, 'ISO', min(x[1] for x in v), 'to', max(x[1] for x in v), v[0][0], v[len(v)//2][0], v[-1][0])
