#!/usr/bin/env python3
"""LOG set for the front camera's image tuning.

vivo's tuning file of the 35 mm camera has a set for LOG: use case 2 (video), feature 1 = 2 and feature 2 = 118 (LOG)
or 172 (LOG with the normal-looking preview). Its set for that sensor mode switches off everything that would change the LOG curve:
tone mapping, gamma, the 2D colour table, colour boost and grain. The front camera's file has no such set, so
its normal gamma and tone mapping came on top of the LOG curve and black came out at 180 of 255.
This adds, for the front sensor modes 1 to 4 (4:3, 4:3 cropped, 16:9, 16:9 at 60 fps):
  mode/2/2       the LOG set. Steps that are off: the front's own entries with the switch at 0. Colour conversion, companding, noise
                 reduction and sharpening: copies of the 35 mm LOG entries. Colour matrix: computed, see matrix().
  mode/2/2/172   only the gamma of the normal-looking preview, a copy of the 35 mm one.
  black level    the front's own values, written the way the LOG pipeline needs them, see black().
Everything that is not listed (lens shading, focus, exposure, white balance) still comes from the front's own sets, and no
existing entry changes. frontlog_patcher.py makes the driver ask for the set.
Sensor mode 7 (4080x3024, added by video_rows.py for Pro video) gets everything that mode 2 has, LOG set included: 4K video used mode 2 before, so the
look stays the same. Only focus (PDLib) comes from mode 1, which is the same readout with 48 more rows. Lens shading (lsc502_tfe_v2) stays the one of
mode 2, which fades out earlier in the dark. With the one of mode 1 the edges got brighter and noisier in the dark. LOG cannot have its own: the sensor
pipeline uses the same set with LOG on and off.
Without entries mode 7 would get a default look.
Usage: uv run --with numpy python driver/fronttune_patcher.py <front stock .bin> <35 mm stock .bin> <out .bin>"""
import collections, hashlib, struct, sys, zlib
from pathlib import Path
import numpy as np

FRONT, REAR = '12fc0ad0ff3864db', '0a2e433edc0d067b'
REC, U = '<I32s6I', '<I'
MODES = (1, 2, 3, 4)
OTHER = {((2,), 'PDLib'): (1,)}                                                # mode 7: what does not come from mode 2
LOG_CHAIN = ((5, 2, 2, 118, 77), (5, 2), ())                                    # where the 35 mm camera takes its LOG values from
OFF = {'gamma152_ipe_v2': (), 'gamma152_ofe_v2': (), 'gamma162_ofe_ai_v2': (), 'gtm133_ofe_v2': (), 'gtm133_ofe_ai_v2': (),
       'ltm203_ipe_v2': range(12, 20), 'ltm203_ofe_v2': range(12, 20), 'tmc20_sw_v2': (10, 11, 16), 'tdl12_ipe_v2': (),
       'cs20_ipe_v2': (), 'sce11_ipe_v2': (), 'gra10_ipe_v2': ()}               # switched off; words of the entry that are 0 as well
COPY = {'cst12_ipe': (5,), 'cst12_ofe_yuv_out_12b': (5,), 'compand20_sw': (5,), 'decompand20_ofe': (5,), 'cv12_ipe_v2': (5, 7, 11),
        'anr142_ipe_v2': (9, 11, 15, 17), 'asf352_ipe_v2': (8, 10, 37), 'hnr11_ipe_v2': (8, 10, 41), 'tf24_ipe_v2': (7, 9, 20, 22)}  # words that are data ids
MONITOR = {'gamma152_ipe_v2': (5, 7, 11)}

class Tuning:
    def __init__(s, path, sha):
        b = s.b = open(path, 'rb').read(); assert hashlib.sha256(b).hexdigest()[:16] == sha, path + ': unexpected input'
        assert zlib.crc32(b[:-4]) == struct.unpack_from(U, b, len(b)-4)[0] and struct.unpack_from(U, b, 0x1C)[0] == len(b) - 4
        s.tab, n = struct.unpack_from('<2I', b, 0xA0); s.sec = sec = {k: (a, z) for k, a, z in (struct.unpack_from('<3I', b, s.tab + i*12) for i in range(n))}
        assert sorted(sec, key=lambda k: sec[k][0]) == [0, 3, 2, 1]
        s.S = S = {k: bytearray(b[a:a+z]) for k, (a, z) in sec.items()}; s.head = bytearray(b[:sec[0][0]])
        assert sum(map(len, S.values())) + len(s.head) + 4 == len(b)
        s.R = [struct.unpack_from(REC, S[0], k) for k in range(0, len(S[0]), 60)]           # id, module, , , node, data offset, size, id
        s.T = [struct.unpack_from('<4I', S[3], k) for k in range(0, len(S[3]), 16)]         # id, offset, size, first with the same data
        assert all(t[0] == i + 1 for i, t in enumerate(s.T))
        s.N = {x[0]: x for x in (struct.unpack_from('<6i', S[2], k) for k in range(56, len(S[2]) - 23, 24))}
        assert sorted(s.N) == list(range(1, len(s.N) + 1))
        s.sets = collections.defaultdict(dict); s.top = {}
        for i, x in s.N.items():
            if x[2] == 0: s.top[s.mode(i)] = i
        for r in s.R: s.sets[s.mode(r[4])][r[1].split(b'\0')[0].decode()] = r
    def mode(s, i):                                                             # node -> (sensor mode, use case, feature 1, feature 2, scene, effect)
        o = []
        while i in s.N:
            t, v, p = s.N[i][1:4]
            if t & 0xffff and v == 0: o.append(t >> 16)
            i = p
        return tuple(o[::-1])
    def entry(s, chain, name): return next(s.sets[m][name] for m in chain if name in s.sets.get(m, {}))
    def words(s, r): return list(struct.unpack_from(f'<{r[6]//4}I', s.S[1], r[5]))
    def raw(s, i): return bytes(s.S[1][s.T[i-1][1]:s.T[i-1][1] + s.T[i-1][2]])
    def add(s, data):
        i = len(s.T) + 1; s.T.append((i, len(s.S[1]), len(data), i)); s.S[3].extend(struct.pack('<4I', *s.T[-1])); s.S[1].extend(data); return i
    def copy(s, src, i, leaf=None, depth=0):                                    # copy a data object of src with everything it points to
        d = src.raw(i); n = len(d)
        if depth is None:                                                       # plain data; ids are given out in order, so one that is left would be close to i
            if src is not s and n % 4 == 0 and any(abs(x - i) < 300 for x in struct.unpack(f'<{n//4}I', d)): raise ValueError(f'{i}: data with an id')
            return s.add(d)
        w = list(struct.unpack(f'<{n//4}I', d)); assert n and n % 24 == 0       # table of regions: start, end, count, next table, count, values
        for k in range(0, len(w), 6):
            assert w[k+2] < 256 and w[k+4] < 256 and w[k+2] + w[k+4] > 0
            w[k+3] = s.copy(src, w[k+3], leaf, depth + 1 if w[k+2] else None)
            w[k+5] = s.leaf(src, w[k+5], leaf) if w[k+4] else s.copy(src, w[k+5], None, None)
        return s.add(struct.pack(f'<{len(w)}I', *w))
    def leaf(s, src, i, fn):
        d = src.raw(i)
        if fn: return s.add(fn(d))
        if len(d) == 8:                                                         # count, id of the values
            n, j = struct.unpack('<2I', d); assert 0 < n < 1000 and 0 < j <= len(src.T) and len(src.raw(j)) % n == 0, (n, j)
            return s.add(struct.pack('<2I', n, s.copy(src, j, None, None)))
        return s.copy(src, i, None, None)
    def node(s, value, kind, parent):                                           # a mode and its 20 module groups
        top = len(s.N) + 1
        for v in range(21): i = len(s.N) + 1; s.N[i] = (i, value << 16 | kind, v, top if v else parent, -1, 0); s.S[2].extend(struct.pack('<6i', *s.N[i]))
        return top
    def record(s, top, name, w):
        d = s.sets[()][name]; group = s.N[d[4]][2]; i = max(r[0] for r in s.R) + 1
        s.R.append((i, d[1], d[2], d[3], top + group, len(s.S[1]), len(w)*4, i)); s.S[0].extend(struct.pack(REC, *s.R[-1])); s.S[1].extend(struct.pack(f'<{len(w)}I', *w))
    def twin(s, src, dst, other):                                               # sensor mode dst = all entries of mode src; other = {(set, module): set to take it from}
        new = {}; sets = {m: dict(v) for m, v in s.sets.items()}; assert (dst,) not in s.top
        for m in sorted((m for m in s.top if m[0] == src), key=lambda m: (len(m), m)):
            x = s.N[s.top[m]]; new[m] = s.node(m[-1] if m[1:] else dst, x[1] & 0xffff, new[m[:-1]] if m[1:] else x[3])
        for m in new:
            for name, r in {**sets.get(m, {}), **{n: sets[c][n] for (o, n), c in other.items() if o == m}}.items():
                w = s.words(r); i = max(r[0] for r in s.R) + 1
                s.R.append((i, r[1], r[2], r[3], new[m] + s.N[r[4]][2], len(s.S[1]), len(w)*4, i)); s.S[0].extend(struct.pack(REC, *s.R[-1])); s.S[1].extend(struct.pack(f'<{len(w)}I', *w))
        return len(new)
    def save(s):
        h = bytearray(s.head); at = len(h)
        for k in (0, 3, 2, 1):
            i = next(i for i in range(len(s.sec)) if struct.unpack_from(U, h, s.tab + i*12)[0] == k); struct.pack_into('<3I', h, s.tab + i*12, k, at, len(s.S[k])); at += len(s.S[k])
        struct.pack_into(U, h, 0x1C, at); out = bytes(h) + b''.join(bytes(s.S[k]) for k in (0, 3, 2, 1)); return out + struct.pack(U, zlib.crc32(out))

def matrix(front, rear):
    """Colour matrix for the front in LOG. The 35 mm camera uses one matrix for LOG at every colour temperature. Both cameras' normal matrices turn
    their own sensor colours into the same standard colours, so (normal 35 mm)^-1 x (normal front) turns front colours into 35 mm colours;
    after that the LOG matrix of the 35 mm camera fits. Average over three colour temperatures, basic sets of both files."""
    def leaves(t, i):
        w = struct.unpack(f'<{len(t.raw(i))//4}I', t.raw(i)); f = struct.unpack(f'<{len(w)}f', t.raw(i))
        for k in range(0, len(w), 6):
            if w[k+4]: yield (f[k], f[k+1]), np.array(struct.unpack('<9f', t.raw(w[k+5])[:36])).reshape(3, 3)
            if w[k+2]: yield from leaves(t, w[k+3])
    def at(t, chain, cct): return next(m for (a, b), m in leaves(t, t.words(t.entry(chain, 'cc13_ofe_v2'))[12]) if a <= cct <= b)
    log = at(rear, ((5, 2),), 5000); out = [log @ np.linalg.inv(at(rear, ((),), c)) @ at(front, ((),), c) for c in (3300, 4200, 5500)]
    for c, m in zip((3300, 4200, 5500), out): print(c, 'K', m.round(3).tolist())
    m = sum(out)/3; m = m / m.sum(1, keepdims=True); print('LOG matrix', m.round(4).tolist()); return m

def black(d):
    """Black level: an offset and four values, one per colour. The first step of the LOG pipeline subtracts only the values: with the front's
    480 + 544 black kept 480 of 16383 and came out at 106 of 255. The 35 mm LOG set has 0 + 1024. Same black level, all of it in the values."""
    o, *v = struct.unpack('<5f', d); assert o == 480 and all(540 < x < 562 for x in v), (o, v)
    return struct.pack('<5f', 0, *(o + x for x in v))

if __name__ == '__main__':
    front, rear = Tuning(sys.argv[1], FRONT), Tuning(sys.argv[2], REAR); old = {k: bytes(v) for k, v in front.S.items()}
    cc = struct.pack('<9f', *matrix(front, rear).flatten()); front_sets = {m: dict(v) for m, v in front.sets.items()}; own = lambda m, n: next(front_sets[c][n] for c in ((m, 2), (m,), ()) if n in front_sets.get(c, {}))
    for m in MODES:
        assert (m, 2) in front.top and (m, 2, 2) not in front.top; log = front.node(2, 3, front.top[(m, 2)])
        for n, zero in OFF.items():
            w = front.words(own(m, n)); w[0] = 0
            for k in zero: w[k] = 0
            front.record(log, n, w)
        w = front.words(own(m, 'cc13_ofe_v2')); w[12] = front.copy(front, w[12], lambda d: cc + d[36:]); front.record(log, 'cc13_ofe_v2', w)
        w = front.words(own(m, 'demuxblklevel142_ofe_v2')); w[15] = front.copy(front, w[15], black); front.record(log, 'demuxblklevel142_ofe_v2', w)
        for n, ids in COPY.items():
            r = rear.entry(LOG_CHAIN, n); w = rear.words(r); assert len(w)*4 == front.sets[()][n][6], n
            for k in ids: w[k] = front.copy(rear, w[k], None, 0 if k == ids[-1] and len(ids) > 1 else None)
            front.record(log, n, w)
        mon = front.node(172, 4, log)
        for n, ids in MONITOR.items():
            w = rear.words(rear.sets[(5, 2, 2, 172)][n])
            for k in ids: w[k] = front.copy(rear, w[k], None, 0 if k == ids[-1] and len(ids) > 1 else None)
            front.record(mon, n, w)
    out = front.save(); Path(sys.argv[3]).write_bytes(out); front = Tuning(sys.argv[3], hashlib.sha256(out).hexdigest()[:16])   # read again, so that the LOG sets are copied too
    print('mode 7 = mode 2:', front.twin(2, 7, OTHER), 'sets')
    out = front.save(); Path(sys.argv[3]).write_bytes(out); sha = hashlib.sha256(out).hexdigest()[:16]
    t = Tuning(sys.argv[3], sha); assert all(bytes(t.S[k][:len(v)]) == v for k, v in old.items()), 'old content changed'
    a, b = ({(m[1:], n): t.words(r) for m, v in t.sets.items() if m[:1] == (k,) for n, r in v.items()} for k in (2, 7)); assert len(a) > 200
    a.update({(o[1:], n): t.words(t.sets[c][n]) for (o, n), c in OTHER.items()}); assert a == b
    print(sys.argv[3], sha, len(out), 'bytes,', len(t.N) - max(i for i in range(1, len(t.N)+1) if t.mode(i)[2:3] != (2,) ), 'new nodes'); print({m: len(v) for m, v in t.sets.items() if m[2:3] == (2,)})
