"""x200u-camera-mod: 4:3 video reads 3024 rows instead of 3072 (24 fewer at the top and at the bottom), so that 4032x3024 video is cut out of
the sensor picture 1:1, without scaling. Photo modes keep 3072 rows, byte for byte.
Rear: the LOG modes (30 and 60 fps) and the 60 fps copies from plain_modes.py are video only and are changed. The 30 fps copies (35 mm: 25,
14 mm: 31, 85 mm: 39) stay as they are for Pro photo, and a new mode at the end (27, 33, 41) is the same with 3024 rows, for Pro video with LOG off.
The LOG mode and the photo copy share stream and registers, so the LOG mode gets its own objects, which the new mode uses too.
Front: mode 1 (4:3, 30 fps) is for photos, the new mode 7 is the same with 3024 rows, for Pro video. Its focus data comes out of the normal picture
path, which checks it against a table (29 words per entry: 1 = size in blocks of 8 rows, 14 = key). A mode names its key in its header (0x174).
With the entry of mode 1 the camera does not start ("Invalid Post-LE crop"), so mode 7 gets its own entry with key 7. The sensor has focus pixels in
rows 8 to 3063 of 3072: mode 1 sends 3056 rows of them and its pattern starts at row 8, the 3024 rows of mode 7 all have them and start at row 0. The rear 4:3 video modes use
entries that are smaller than their focus data, as before, and nothing checks that.
New data goes to the end of the file, under table ids that no mode reads (count 0 in the header). 85 mm at 60 fps has 3024 rows from sensor_43.py.
Usage: video_rows.py <camera dir from plain_modes.py> <dir with the stock front file> <out dir>   (checks that nothing else changed)"""
import struct, sys, zlib
from collections import Counter
from pathlib import Path
u32 = lambda b, o: struct.unpack_from('<I', b, o)[0]
SZ, ROWS = 0x1A0, 3024
# sensor, LOG 30 fps, photo mode, modes to change in place (60 fps LOG and copy)
JOBS = {'imx06c': ('imx', 12, 25, (5, 26)), 'imx06c_wide': ('imx', 10, 31, (5, 32)), 'imx06c_wide_cnc': ('imx', 10, 31, (5, 32)),
        's5khp9sp': ('hp9', 23, 39, ()), 's5khp9sp_cnc': ('hp9', 23, 39, ()), 's5kjn1': ('jn1', None, 1, ())}
# registers: first and last sensor row (0x344), on IMX06C also the size of the output (0x34C) and the crop inside the sensor (0x408). Old and new
REGS = {'imx': {0x344: ((0, 0, 0, 0, 0x1F, 0xFF, 0x17, 0xFF), (0, 0, 0, 0x30, 0x1F, 0xFF, 0x17, 0xCF)), 0x34C: ((0x10, 0, 0x0C, 0), (0x10, 0, 0x0B, 0xD0)),
                0x408: ((0, 0, 0, 0, 0x10, 0, 0x0C, 0), (0, 0, 0, 0, 0x10, 0, 0x0B, 0xD0))},
        'jn1': {0x344: ((0, 0, 0x1FFF, 0x181F, 0xFF0, 0xC00, 8, 8), (0, 0x30, 0x1FFF, 0x17EF, 0xFF0, 0xBD0, 8, 8))}, 'hp9': {}}
SRAM = {21: (0xC00, 0xBD0), 39: (0x10, 0x70), 41: (0x300F, 0x2FAF), 43: (0xC00, 0xBD0), 47: (0x300, 0x2F4), 49: (0x300, 0x2F4)}      # S5KHP9: words of the table at 0xF000
PD = {'imx': (768, 756), 'hp9': (768, 756), 'jn1': (3056, 3024)}                    # rows of focus data
Y = {'imx': 48, 'hp9': 96, 'jn1': 48}                                              # first row, in rows of the full sensor
GAP = {'imx': lambda v: v + 48, 'hp9': lambda v: v, 'jn1': lambda v: 130}          # shortest gap after the picture (vivo's front modes: rows + gap = 3154)

def parse(b):
    assert u32(b, 0x1C) == len(b) - 4 and zlib.crc32(b[:-4]) == u32(b, len(b) - 4)
    d = u32(b, 0xA0); sec = {u32(b, d + i*12): (u32(b, d + i*12 + 4), u32(b, d + i*12 + 8), d + i*12) for i in range(u32(b, 0xA4))}
    ts, tz, _ = sec[3]; do, dz, dd = sec[1]; assert do + dz == len(b) - 4, 'data section is not last'
    T = [None] + [struct.unpack_from('<4I', b, ts + k*16) for k in range(tz//16)]; assert all(t[0] == i + 1 for i, t in enumerate(T[1:]))
    return do, ts, dd, T, [None] + [b[do + t[1]:do + t[1] + t[2]] for t in T[1:]]

def build(orig, kind, log, photo, inplace):
    do, ts, dd, T, V = parse(orig); b = bytearray(orig[:-4]); H = do + T[35][1]; n = T[35][2]//SZ; w = lambda m, o: u32(V[35], m*SZ + o)
    def put(off, old, new): assert u32(b, off) == old, (hex(off), u32(b, off), old); struct.pack_into('<I', b, off, new)
    # free ids: every mode that names them has count 0 there, they have no data, and no other data that is in use names them
    named = Counter(x for t in T[1:] if t[0] != 35 and t[2] >= 4 for x in struct.unpack_from(f'<{t[2]//4}I', V[t[0]])); canon = {t[3] for t in T[1:]}; user = log if log is not None else photo
    free = [i for o in range(4, SZ, 4) for i in (w(user, o),) if 0 < i < len(T) and w(user, o-4) == 0 and T[i][2] == 0 and i not in canon]
    free = [i for i in free if all(w(m, o-4) == 0 for m in range(n) for o in range(4, SZ, 4) if w(m, o) == i) and not named[i]]
    touched = []
    def add(data):
        i = free.pop(0); b.extend(bytes(-(len(b) - do) % 8)); struct.pack_into('<3I', b, ts + (i-1)*16 + 4, len(b) - do, len(data), i); b.extend(data); touched.append(i); return i
    def stream(x):
        x = bytearray(x); assert [u32(x, o) for o in (16, 24, 108)] == [0, 3072, PD[kind][0]]
        for o, v in ((16, Y[kind]), (24, ROWS), (108, PD[kind][1])): struct.pack_into('<I', x, o, v)
        return bytes(x)
    new = {a: add(struct.pack(f'<{len(p)}I', *p)) for a, (_, p) in REGS[kind].items()}
    def regs(x):
        x = bytearray(x); seen = 0
        for k in range(0, len(x), 56):
            a, c, i = struct.unpack_from('<3I', x, k + 24)
            if a in new: assert V[i] == struct.pack(f'<{c}I', *REGS[kind][a][0]), hex(a); struct.pack_into('<I', x, k + 32, new[a]); seen += 1
            if kind == 'hp9' and a == 0xF000 and c == 54:
                t = list(struct.unpack('<54I', V[i]))
                for q, (o, v) in SRAM.items(): assert t[q] == o, (q, hex(t[q])); t[q] = v
                assert t[23] == t[45] == 0; struct.pack_into('<I', x, k + 32, add(struct.pack('<54I', *t))); seen += 1
        assert seen == (len(new) or 1); return bytes(x)
    sid, rid = w(photo, 0x20), w(photo, 0xAC); s2, r2 = add(stream(V[sid])), add(regs(V[rid])); head = set(inplace)
    if log is not None: assert w(log, 0x20) == sid and w(log, 0xAC) == rid; put(H + log*SZ + 0x20, sid, s2); put(H + log*SZ + 0xAC, rid, r2); head.add(log)
    for m in inplace:
        s, r = w(m, 0x20), w(m, 0xAC)
        if (s, r) != (w(inplace[0], 0x20), w(inplace[0], 0xAC)): raise SystemExit('the 60 fps modes do not share their data')
        assert {k for k in range(n) if w(k, 0x20) == s} == {k for k in range(n) if w(k, 0xAC) == r} == set(inplace)
        assert all(T[i][3] == i and not any(t[3] == i and t[0] != i for t in T[1:]) for i in (s, r))
        if m == inplace[0]: b[do + T[s][1]:do + T[s][1] + T[s][2]] = stream(V[s]); b[do + T[r][1]:do + T[r][1] + T[r][2]] = regs(V[r]); touched += [s, r]
    for m in head: put(H + m*SZ + 0x38, w(m, 0x38), GAP[kind](w(m, 0x38)))
    extra = set()
    if kind == 'jn1':                                                                  # focus table: entry 0 (key 1, mode 1) again, with key n and fewer rows
        E = 116; tid = [i for i in range(1, len(T)) if T[i][2] == 4*E and T[u32(V[i], 4)][2] == 44 and u32(V[i], 0) == 1]; assert len(tid) == 1; tid = tid[0]; e = list(struct.unpack('<29I', V[tid][:E]))
        g = V[e[1]]; old, new_ = (PD[kind][k]//8 for k in (0, 1)); assert u32(g, 4) == old and V[e[14]] == struct.pack('<I', photo) and [u32(V[u32(V[tid], k*E + 56)], 0) for k in range(4)] == [1, 2, 3, 4]
        lay = list(struct.unpack('<7I', V[u32(g, 12)])); pat = list(struct.unpack('<40I', V[lay[2]])); off = lay[6]; assert off == 8 == (3072 - PD[kind][0])//2 and min(pat[1::5]) == 8
        for q in range(1, 40, 5): pat[q] -= off                                            # focus pixels of one block: x, y, type, 0, next
        lay[2], lay[6] = add(struct.pack('<40I', *pat)), 0; lid = add(struct.pack('<7I', *lay))
        e[1] = add(g[:4] + struct.pack('<I', new_) + g[8:12] + struct.pack('<I', lid) + g[16:]); e[14] = add(struct.pack('<I', n)); root = min(t[1] for t in T[1:] if t[2])      # the pair (4, table) is in the root record, which lies before the first object
        cnt = [do + o for o in range(0, root - 4, 4) if u32(orig, do + o) == 4 and u32(orig, do + o + 4) == tid]; assert len(cnt) == 1, cnt; tab = V[tid] + struct.pack('<29I', *e); b.extend(bytes(-(len(b) - do) % 8)); struct.pack_into('<2I', b, ts + (tid-1)*16 + 4, len(b) - do, len(tab)); b.extend(tab); put(cnt[0], 4, 5)
        assert w(photo, 0x170) == 1 and u32(V[w(photo, 0x174)], 0) == 1; extra = {tid}
    # the mode table moves to the end of the file with the new mode
    x = bytearray(V[35][photo*SZ:(photo+1)*SZ]); struct.pack_into('<I', x, 0x20, s2); struct.pack_into('<I', x, 0xAC, r2); struct.pack_into('<I', x, 0x38, GAP[kind](w(photo, 0x38)))
    if extra: struct.pack_into('<I', x, 0x174, e[14])
    # its counter: the pair (n, 35) inside an object that is in use (the old table that plain_modes.py left behind is not)
    ref = [do + t[1] + o for t in T[1:] if t[0] != 35 for o in range(0, t[2] - 4, 4) if u32(V[t[0]], o) == n and u32(V[t[0]], o + 4) == 35]; assert len(ref) == 1, ref
    tab = bytes(b[H:H + n*SZ]) + bytes(x); b.extend(bytes(-(len(b) - do) % 8)); struct.pack_into('<2I', b, ts + 34*16 + 4, len(b) - do, len(tab)); b.extend(tab); put(ref[0], n, n + 1)
    struct.pack_into('<I', b, dd + 8, len(b) - do); struct.pack_into('<I', b, 0x1C, len(b)); b += struct.pack('<I', zlib.crc32(b)); b = bytes(b)
    # check: only the touched objects, the mode table and its counter differ, and no old mode outside "head" reads a touched object
    do2, _, _, T2, V2 = parse(b); assert do2 == do and len(T2) == len(T) and T2[35][2] == (n + 1)*SZ
    owner = next(i for i in range(1, len(T)) if do + T[i][1] <= ref[0] < do + T[i][1] + T[i][2])
    diff = {k for k in range(1, len(T)) if T[k] != T2[k] or V[k] != V2[k]}; want = set(touched) | {35, owner} | extra; assert diff == want, diff ^ want
    root = min(t[1] for t in T[1:] if t[2]); assert [o for o in range(0, root, 4) if orig[do+o:do+o+4] != b[do+o:do+o+4]] == ([cnt[0] - do] if extra else [])
    if extra: assert V2[tid][:len(V[tid])] == V[tid] and len(V2[tid]) == len(V[tid]) + E
    for m in range(n):
        same = V[35][m*SZ:(m+1)*SZ] == V2[35][m*SZ:(m+1)*SZ]; assert same == (m not in head), m
        if m not in head: assert not [o for o in range(4, SZ, 4) if w(m, o) in touched and w(m, o-4)], m
    return b, sorted(head), n

if __name__ == '__main__':
    src, front, dst = map(Path, sys.argv[1:4]); dst.mkdir(parents=True, exist_ok=True)
    for k, j in JOBS.items():
        name = f'com.qti.sensormodule.pd2454_{k}.bin'; o = ((front if k == 's5kjn1' else src)/name).read_bytes(); out, m, new = build(o, *j); (dst/name).write_bytes(out)
        print(f'{k}: {ROWS} rows in modes {m}, new mode {new} (copy of {j[2]}), all other modes unchanged, {len(o)} -> {len(out)}')
