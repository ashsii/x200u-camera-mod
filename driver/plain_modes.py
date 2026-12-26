"""x200u-camera-mod: append ordinary (non-HDR) copies of the 4:3 14-bit DCG sensor modes.

A mode tagged DCG makes the driver expect two exposures, which stalls every live-processed session. 14-bit DCG is
merged in the sensor, so a copy tagged as single exposure works everywhere. The copies use vivo's 'super EIS' tag (26,
single exposure 4:3) because no other 14-bit mode has it, so the selection rules can name them. The DCG originals stay for LOG.
Gain limits: a DCG mode has two exposure records, high gain (35 mm: 22.88 to 256) and low gain (1.43 to 16). With the first one the
driver never goes below ISO 1144 (85 mm: 400). The copies get one normal record, 1.43 to 256 (85 mm: 1 to 128), like the 10-bit modes;
gain_patcher.py turns that into sensor settings.
Usage: plain_modes.py <camera dir from sensor_43.py> <out dir>
"""
import struct, sys, zlib
from pathlib import Path
SZ = 0x1A0
JOBS = {'imx06c': (12, 5, 19), 'imx06c_wide': (10, 5, 18), 'imx06c_wide_cnc': (10, 5, 18), 's5khp9sp': (23, 12, 8), 's5khp9sp_cnc': (23, 12, 8)}  # 30 fps, 60 fps, donor
RECORD = {'imx06c': (19, None), 'imx06c_wide': (18, None), 'imx06c_wide_cnc': (18, None), 's5khp9sp': (None, None), 's5khp9sp_cnc': (None, None)}  # mode whose exposure record fits, None = make one

def patch(orig, m30, m60, donor, record):
    k_is_hp9 = donor == 8
    b = bytearray(orig); u = lambda o: struct.unpack_from('<I', b, o)[0]; end = len(b) - 4
    assert zlib.crc32(b[:-4]) == u(end) and u(0x1C) == end
    secs = {u(u(0xA0) + i*12): u(0xA0) + i*12 for i in range(u(0xA4))}
    ts, tz, do, dz = u(secs[3]+4), u(secs[3]+8), u(secs[1]+4), u(secs[1]+8)
    assert do + dz == end, 'data section is not last'
    ent = {u(ts+k*16): ts+k*16 for k in range(tz//16)}; e = ent[35]; obj = lambda i: do + u(ent[i]+4)
    n = u(e+8)//SZ; tab = bytes(b[obj(35):obj(35)+n*SZ])
    ref = [o for o in range(do, end-8) if u(o+4) == 35 and u(o) == n and not obj(35) <= o < obj(35)+n*SZ]
    assert len(ref) == 1, ref
    f = lambda m, o: struct.unpack_from('<I', tab, m*SZ+o)[0]
    assert f(donor, 0x140) == 1 and u(obj(f(donor, 0x144))) == 26 and f(donor, 0x100) == 0
    val = lambda i: b[obj(i):obj(i)+u(ent[i]+8)]                    # content of a small table
    rec = lambda m, k: struct.unpack_from('<23I', b, obj(f(m, 0xDC)) + 92*k)
    def same(x, y):                                                 # equal except for the minimum gain
        return all(p == q if k in (0, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21) else k == 10 or val(p) == val(q) for k, (p, q) in enumerate(zip(x, y)) if k != 9)
    new, extra = b'', []
    for m, src_mode in zip((m30, m60), record):
        assert f(m, 0x140) == 1 and u(obj(f(m, 0x144))) == 19 and f(m, 0x100) == 1 and u(obj(f(m, 0x104))) == 1
        r = bytearray(tab[m*SZ:(m+1)*SZ])
        for o in (0x144, 0x100, 0x104): struct.pack_into('<I', r, o, f(donor, o))
        assert f(m, 0xD8) == 2 and rec(m, 0)[9] == 1
        if src_mode is not None: assert same(rec(m, 0), rec(src_mode, 0)); rid = f(src_mode, 0xDC)
        else:                                                       # own record: high-gain one with the low-gain minimum, stored under a table id this mode leaves empty
            o = next(o for o in (0x154, 0xB4, 0x104, 0x14) if f(m, o-4) == 0 and u(ent[f(m, o)]+8) == 0); rid = f(m, o)
            assert sum(struct.unpack_from('<I', tab, q)[0] == rid for q in range(0, len(tab), 4)) == 1
            x = list(rec(m, 0)); x[10] = rec(m, 1)[10]; assert abs(struct.unpack('<d', val(x[10]))[0] - (1 if k_is_hp9 else 1.43)) < .001; extra.append((rid, struct.pack('<23I', *x)))
        struct.pack_into('<II', r, 0xD8, 1, rid)
        new += r
    pad = -(end - do) % 8
    b[end:] = bytes(pad) + tab + new
    for rid, x in extra: struct.pack_into('<III', b, ent[rid]+4, len(b) - do, len(x), rid); b += x
    ne = len(b)
    struct.pack_into('<II', b, e+4, end + pad - do, len(tab) + len(new)); struct.pack_into('<I', b, ref[0], n + 2)
    struct.pack_into('<I', b, secs[1]+8, ne - do); struct.pack_into('<I', b, 0x1C, ne)
    b += struct.pack('<I', zlib.crc32(b)); return bytes(b), n

src, dst = Path(sys.argv[1]), Path(sys.argv[2]); dst.mkdir(parents=True, exist_ok=True)
for k, j in JOBS.items():
    name = f'com.qti.sensormodule.pd2454_{k}.bin'; out, n = patch((src/name).read_bytes(), *j, RECORD[k]); (dst/name).write_bytes(out); print(k, 'new modes', n, n+1)
