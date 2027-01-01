"""x200u-camera-mod: make every 14-bit DCG mode full 4:3 (3072 rows) at vivo's own 30 and 60 fps timing. Exception: 85 mm at 50/60 fps
reads 3024 rows (48 fewer, 1.6 %). With 3072 rows it only reaches 58.5 fps: the sensor makes no row shorter than length 10400 (5.19 us)
and waits about 172 rows after the picture, so 3072 rows take 16.84 ms and 3024 rows 16.59 ms (WORKLOG.md, "85 mm at 60 fps in 4:3").
Usage: sensor_43.py <stock camera dir> <out dir>   (helpers from the rawr-dcg14 module's chromatix_patcher)"""
import struct, sys, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chromatix_patcher as C
u32 = C._u32
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)

def patch(name, jobs, hp9):
    orig = (src/name).read_bytes(); do, table, val = C._parse_chromatix(orig); buf = bytearray(orig)
    def put(off, old, new, what, fmt='<I'):
        o, n = struct.pack(fmt, old), struct.pack(fmt, new)
        assert bytes(buf[off:off+len(o)]) == o, (name, what, bytes(buf[off:off+len(o)]).hex(), o.hex())
        buf[off:off+len(n)] = n; print(f'  {what}: {old} -> {new}')
    tail = bytearray(); end = len(orig) - 4
    for mode, rows, y, fll, vblank, newfll, *more in jobs:
        rd, line = more or (3072, None); cut = (3072 - rd)//2*4     # rows to read, row length, sensor rows left out at the top and at the bottom
        print(name, 'mode', mode); m = do + table[35][1] + mode*0x1A0
        assert u32(orig, m+0x30) == fll
        sid, rid = u32(orig, m+0x20), u32(orig, m+0xAC)
        C._assert_private_object(sid, table, val); C._assert_private_object(rid, table, val)
        st, reg = do + table[sid][1], do + table[rid][1]
        put(st+16, y, cut, 'y_start'); put(st+24, rows, rd, 'rows'); put(st+108, rows//4 if not hp9 else {2616: 652, 2296: 572}[rows], rd//4, 'PDAF rows')
        if not hp9: put(m+0x38, vblank, vblank - (rd - rows), 'min vertical blanking')
        if newfll != fll:
            fps = struct.unpack_from('<d', orig, m+0x48)[0]
            old = u32(orig, m+0x2C); put(m+0x2C, old, line or old, 'row length')
            put(m+0x30, fll, newfll, 'frame length'); put(m+0x48, fps, fps*fll*old/newfll/(line or old), 'max fps', '<d')
        recs = {u32(orig, reg+i*56+24): reg+i*56 for i in range(table[rid][2]//56)}
        if hp9:
            i = next(reg+i*56 for i in range(table[rid][2]//56) if u32(orig, reg+i*56+24) == 0xF000 and u32(orig, reg+i*56+28) == 54)
            sram = u32(orig, i+32); C._assert_private_object(sram, table, val); so = do + table[sram][1]
            ya, ye, pd = {2616: (0x390, 0x2C8F, 0x28C), 2296: (0x610, 0x2A0F, 0x23C)}[rows]
            for w, old, new, what in ((21, 0xA38, rd, 'readout height'), (23, 4, 0, 'crop enable'), (39, ya, 0x10 + cut, 'Y start'), (41, ye, 0x300F - cut, 'Y end'),
                                      (43, rows, rd, 'Y output'), (45, 4, 0, 'crop flag'), (47, pd, rd//4, 'PD height'), (49, pd, rd//4, 'PD height 2')):
                put(so+w*4, old, new, what)
            if newfll != fll:
                off = lambda i: do + table[i][1]; ent = lambda i: C.TABLE_OFFSET + (i-1)*16
                f, l = u32(orig, recs[0x340]+32), u32(orig, recs[0x342]+32); same = lambda i: [k for k in range(1, len(table)) if k != i and table[k][3] == i]
                assert table[f][3] == f and not same(f) and table[l][3] == l and len(same(l)) == 1     # the frame length is this mode's own, mode 23 (30 fps) shares the row length
                put(off(f), fll, newfll, 'frame length register')
                put(ent(same(l)[0])+4, table[same(l)[0]][1], table[l][1], 'mode 23 keeps the old row length: data'); put(ent(same(l)[0])+8, table[same(l)[0]][2], 4, 'size'); put(ent(same(l)[0])+12, l, same(l)[0], 'own entry')
                put(ent(l)+4, table[l][1], end - do, 'row length register: new data'); tail += struct.pack('<2I', line, 0)
        else:
            assert newfll == fll
            for a, pay in ((0x344, (0, 0, 0, 0, 0x1F, 0xFF, 0x17, 0xFF)), (0x34C, (0x10, 0, 0x0C, 0)), (0x408, (0, 0, 0, 0, 0x10, 0, 0x0C, 0))):
                put(recs[a]+32, u32(orig, recs[a]+32), C._find_canonical_id(val, table, struct.pack(f'<{len(pay)}I', *pay)), f'register {a:#x} object')
    if tail:
        buf[end:] = tail + bytes(4); i = next(q for q in range(4) if u32(orig, 0xA8+q*12) == 1)
        struct.pack_into('<I', buf, 0xA8+i*12+8, len(buf)-4-do); struct.pack_into('<I', buf, 0x1C, len(buf)-4)
    struct.pack_into('<I', buf, len(buf)-4, zlib.crc32(buf[:-4])); C._parse_chromatix(bytes(buf)); (dst/name).write_bytes(buf)

P = 'com.qti.sensormodule.pd2454_'
for f, a in (('imx06c', 12), ('imx06c_wide', 10), ('imx06c_wide_cnc', 10)):
    patch(P+f+'.bin', [(a, 2632, 440, 7804, 5104, 7804), (5, 2304, 768, 3900, 1552, 3900)], False)
for f in ('s5khp9sp', 's5khp9sp_cnc'):
    patch(P+f+'.bin', [(23, 2616, 912, 6292, 0, 6292), (12, 2296, 1552, 3152, 0, 3200, 3024, 10400)], True)
