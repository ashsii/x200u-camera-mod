"""x200u-camera-mod: with a 14-bit sensor mode the driver makes its internal RAW stream RAW14 (0x144). LOG (DCG session) needs
that, but the snapshot converter of Pro video with LOG off does not accept it and the session fails. At each of the five
places that pick RAW14, ask the driver whether HDR/DCG is on for this camera: yes -> RAW14 as before, no -> RAW16 (0x20).
10-bit and 12-bit modes take other branches and are not affected.
Usage: raw16_patcher.py <stock dir> <out dir>"""
import hashlib, struct, sys
from pathlib import Path
# site (offset of `mov wN, #0x144`), N, code that puts the logical camera info pointer in x1 (sp is 16 lower inside the check)
LDR = lambda rt, rn, off: 0xF9400000 | off//8 << 10 | rn << 5 | rt      # ldr x<rt>, [x<rn>, #off]
THIS21, SPE0, SP70, X20 = [LDR(1, 21, 0x200)], [LDR(1, 31, 0xF0), LDR(1, 1, 0)], [LDR(1, 31, 0x80), LDR(1, 1, 0x200)], [LDR(1, 20, 0)]
JOBS = {'com.qti.feature2.generic.sm8750.so': ('faef6248de5e836e', 0xdef30, 0xdf0b0, [(0x38e80, 25, THIS21), (0x39cbc, 24, THIS21), (0x52c44, 24, SPE0)]),
        'com.qti.feature2.rtmcx.sm8750.so': ('eb649ebe7a3a45b4', 0xcd618, 0xce0c8, [(0x58494, 19, SP70), (0x7a578, 22, X20)])}

def bl(a, t): return 0x94000000 | (t - a)//4 & 0x3FFFFFF

def check(at, reg, info, inst, any_hdr):
    c = [0xA9BF7BFD, None] + info + [0xB9400000 | 0x184//4 << 10 | 1 << 5 | 1, None,        # stp; bl GetInstance; info; ldr w1,[x1,#0x184]; bl isAny
         0x7100001F, 0x52802888, 0x52800409, 0x1A890100 | 1 << 12 | reg, 0xA8C17BFD, 0xD65F03C0]  # cmp w0,#0; 0x144; 0x20; csel ne; ldp; ret
    n = [i for i, w in enumerate(c) if w is None]
    c[n[0]], c[n[1]] = bl(at + n[0]*4, inst), bl(at + n[1]*4, any_hdr)
    return struct.pack(f'<{len(c)}I', *c)

def build(name, orig):
    sha, inst, any_hdr, sites = JOBS[name]; b = bytearray(orig); assert hashlib.sha256(b).hexdigest()[:16] == sha, name
    ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
    i, x = next((ph + i*56, s) for i in range(n) for s in [struct.unpack_from('<IIQQQQQ', b, ph + i*56)] if s[0] == 1 and s[1] & 1)
    assert x[2] == x[3] and x[5] == x[6]; at = x[2] + x[5] + 15 & ~15; out = []
    for a, r, info in sites:
        assert struct.unpack_from('<I', b, a)[0] == 0x52802880 | r, hex(a)
        code = check(at, r, info, inst, any_hdr); assert not any(b[at:at+len(code)]) and at + len(code) <= x[2] + x[5] + 0xFFF & ~0xFFF
        b[at:at+len(code)] = code; struct.pack_into('<I', b, a, bl(a, at)); out.append((a, r, at)); at += len(code)
    struct.pack_into('<QQ', b, i + 32, at - x[2], at - x[2]); return bytes(b), out

if __name__ == '__main__':
    src, dst = map(Path, sys.argv[1:3]); dst.mkdir(parents=True, exist_ok=True)
    for name in JOBS:
        b, out = build(name, (src/name).read_bytes()); (dst/name).write_bytes(b); print(name, [tuple(map(hex, o)) for o in out])
