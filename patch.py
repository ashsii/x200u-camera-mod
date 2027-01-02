"""x200u-camera-mod: in-place patches for the stock VivoCamera 13.0.55.17. No bytes move.

Open gate: Frame "Wide" records 4:3 instead of 2.39:1.
Usage: patch.py <stock.apk> <patched.apk>"""
import hashlib, shutil, struct, sys, zipfile, zlib
SRC, DST = sys.argv[1:3]
WANT = '3c9dbba1ec676581c5827a6b7a06e0551b1ec5a6a85f2e133a8d3aea7f8593a1'
assert hashlib.sha256(open(SRC, 'rb').read()).hexdigest() == WANT, 'unexpected source APK'
U = 'Lcom/android/camera/utils/SizeUtil;'

class Dex:
    def __init__(s, b): s.b = bytearray(b); assert s.b[:4] == b'dex\n'; print('dex version', bytes(s.b[4:7]))
    def u32(s, o): return struct.unpack_from('<I', s.b, o)[0]
    def u16(s, o): return struct.unpack_from('<H', s.b, o)[0]
    def string(s, k):
        o = s.u32(s.u32(0x3c) + 4*k)
        while s.b[o] & 0x80: o += 1
        return bytes(s.b[o+1:s.b.index(b'\0', o+1)]).decode('utf-8', 'replace')
    def typ(s, k): return s.string(s.u32(s.u32(0x44) + 4*k))
    def field(s, cls, name):
        r = [k for k in range(s.u32(0x50)) if s.typ(s.u16(s.u32(0x54)+8*k)) == cls and s.string(s.u32(s.u32(0x54)+8*k+4)) == name]
        assert len(r) == 1, (name, r); return r[0]
    def method(s, cls, name):
        r = [k for k in range(s.u32(0x58)) if s.typ(s.u16(s.u32(0x5c)+8*k)) == cls and s.string(s.u32(s.u32(0x5c)+8*k+4)) == name]
        assert len(r) == 1, (name, r); return r[0]
    def sub(s, what, old, new):
        assert len(old) == len(new) and s.b.count(old) == 1, (what, 'matches', s.b.count(old))
        o = s.b.index(old); s.b[o:o+len(old)] = new; print(f'  {what} @ {o:#x}\n    - {old.hex(" ")}\n    + {new.hex(" ")}')
    def seal(s):
        s.b[12:32] = hashlib.sha1(s.b[32:]).digest(); struct.pack_into('<I', s.b, 8, zlib.adler32(s.b[12:])); return bytes(s.b)

c16 = lambda r, v: struct.pack('<BBH', 0x13, r, v)
sput = lambda r, f: struct.pack('<BBH', 0x69, r, f)

z = zipfile.ZipFile(SRC); info = {i.filename: i for i in z.infolist()}; out = {}

d = Dex(z.read('classes3.dex')); F = lambda n: d.field(U, n)
m1080, m4k, v4k, ic = map(F, ('SIZE_VIDEO_MOVIE_1080P', 'SIZE_VIDEO_MOVIE_4K', 'SIZE_VIDEO_4K', 'SIZE_VIDEO_IC_4K_LOWER_POWER'))
# Take p0's register and the Size constructor index from the film-4K block itself.
o = d.b.index(c16(0, 0x640) + c16(3, 0xf00)); inv = bytes(d.b[o+8:o+14]); p0 = inv[4] & 15
assert inv[0] == 0x70 and inv[1] == 0x30 and inv[4] >> 4 == 3 and inv[5] == 0 and d.b[o+14:o+18] == sput(p0, m4k)
call = lambda a, b: inv[:4] + bytes([a << 4 | p0, b])
d.sub('film 1080p 1920x800 -> 1920x1440', c16(0, 0x320)+c16(2, 0x780)+call(2, 0)+sput(p0, m1080), c16(0, 0x5a0)+c16(2, 0x780)+call(2, 0)+sput(p0, m1080))
d.sub('film 4K 3840x1600 -> 4032x3024', c16(0, 0x640)+c16(3, 0xf00)+call(3, 0)+sput(p0, m4k), c16(0, 0xfc0)+c16(3, 0xbd0)+call(0, 3)+sput(p0, m4k))
d.sub('slot A: normal 4K -> IC 3072x1728', c16(0, 0x870)+call(3, 0)+sput(p0, v4k), c16(0, 0x6c0)+call(3, 0)+sput(p0, ic))
d.sub('slot B: IC -> normal 4K 3840x2160', c16(0, 0xc00)+c16(1, 0x6c0)+call(0, 1)+sput(p0, ic), c16(0, 0xf00)+c16(1, 0x870)+call(0, 1)+sput(p0, v4k))
out['classes3.dex'] = d.seal()

d = Dex(z.read('classes2.dex')); g = struct.pack('<H', d.method(U, 'getPreviewArea'))
tail = lambda k: bytes([0x12, k << 4 | 7, 0x28, 2, 0x12, 0x47, 0x71, 0x10]) + g + b'\x07\x00'
d.sub('film preview area 2.39:1 -> 4:3', tail(6), tail(0))
out['classes2.dex'] = d.seal()

shutil.copyfile(SRC, DST)
with open(DST, 'r+b') as f:
    f.seek(z.start_dir); cd = f.read(); cdoff = z.start_dir
    for n, b in out.items():
        i = info[n]; assert i.compress_type == 0 and i.file_size == len(b)
        f.seek(i.header_offset); h = f.read(30); assert h[:4] == b'PK\3\4'
        nl, el = struct.unpack_from('<HH', h, 26); crc = struct.pack('<I', zlib.crc32(b))
        if not struct.unpack_from('<H', h, 6)[0] & 8: f.seek(i.header_offset+14); f.write(crc)
        f.seek(i.header_offset+30+nl+el); f.write(b)
        p = 0
        while cd[p:p+4] == b'PK\1\2':
            a, e, c = struct.unpack_from('<HHH', cd, p+28)
            if cd[p+46:p+46+a] == n.encode(): f.seek(cdoff+p+16); f.write(crc); break
            p += 46 + a + e + c
        else: raise SystemExit('central entry missing')
print('wrote', DST)
