# tunetree.py <tuned.bin> : mode tree of a CamX tuning file. Node = (id, type, value, parent); types 0 sensor mode, 1 use case, 2 feature 1, 3 feature 2, 4 scene, 5 effect
import struct, sys, collections
b = open(sys.argv[1], 'rb').read(); u = lambda o: struct.unpack_from('<I', b, o)[0]
sec = {k: (s, z) for k, s, z in (struct.unpack_from('<3I', b, u(0xA0) + i*12) for i in range(u(0xA4)))}; s, z = sec[2]
I = struct.unpack_from(f'<{z//4}i', b, s); N = {0: (0, 0, -1)}
for k in range(14, len(I) - 3, 6): N[I[k]] = (I[k+1], I[k+2], I[k+3])
def path(i):
    out = []
    while i > 0: t, v, p = N[i]; out.append((t & 0xffff, v)); i = p
    return tuple(reversed(out))
if __name__ == '__main__':
    ts, tz = sec[3]; E = [struct.unpack_from('<4I', b, ts + k*16) for k in range(tz//16)]
    print('nodes', len(N), 'types', collections.Counter(t & 0xffff for t, _, _ in N.values()), 'table entries', len(E))
    kids = collections.defaultdict(list); [kids[p].append(i) for i, (t, v, p) in N.items()]
    print('children of default:', [(N[i][0] & 0xffff, N[i][1], len(kids[i])) for i in kids[0]])
    for q in sys.argv[2:]:
        want = [int(x) for x in q.split('/')]; print(q, [(i, path(i)) for i in N if [v for _, v in path(i)] == want][:5])
    print('id 21', N[21], path(21), 'id 42', N[42], path(42), 'last', path(max(N)))
