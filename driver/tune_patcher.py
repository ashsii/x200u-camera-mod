"""x200u-camera-mod: image tuning for the added 14-bit modes in Pro video. vivo's tuning files have no entry for the added sensor modes,
so Pro video fell back to a default look with more contrast than stock. ChxUtils::FillTuningModeData writes the sensor mode number that
the tuning is looked up with; in Pro video (scene 77) it now writes the number of the stock mode that would have been used.
Only the lookup changes, not the sensor. Many driver libraries contain this function, but at run time the video features all call the
copy in com.qti.feature2.gs.sm8750.so (checked with scripts/whichlib.py; patching the other copies has no effect).
The number does not say which lens it is for. That is safe in scene 77: the only other mode there with one of these numbers is 32 on the
85 mm with the teleconverter, and that is the same readout as mode 8, which it is mapped to. Photos (scene 48) keep their number.
Usage: tune_patcher.py <in dir> <out dir>"""
import hashlib, struct, sys
from pathlib import Path
# input (stock) and the instruction that stores the last lookup value
JOBS = {'com.qti.feature2.gs.sm8750.so': ('3d03a50a6ffaebd3', 0x13379C)}
SCENE, FIRST = 77, 25
MAP = {25: 8, 26: 10, 27: 8,  31: 6, 32: 8, 33: 6,  39: 9, 40: 16, 41: 9}      # 35, 14, 85 mm: added 30, 60 and video 30 fps modes -> stock Pro video modes
LAST = max(MAP)
OP = 0xB90077E0                                            # str w0, [sp, #0x74]
CODE = [OP, 0xB9406FE8, 0x71000108 | 0x17 | SCENE << 10, 0x54000141,        # (original); ldr w8,[sp,#0x6c] (scene); cmp w8,#77; b.ne ret
        0x79409BE8, 0x51000109 | FIRST << 10, 0x7100013F | LAST - FIRST << 10, 0x540000C8,       # ldrh w8,[sp,#0x4c] (mode); sub w9,w8,#25; cmp w9,#16; b.hi ret
        0x100000CA, 0x38694949, 0x34000069,                                 # adr x10,table; ldrb w9,[x10,w9,uxtw]; cbz w9,ret
        0x79009BE9, 0x2A0903F3, 0xD65F03C0]                                 # strh w9,[sp,#0x4c]; mov w19,w9 (for the log); ret
TABLE = bytes(MAP.get(FIRST + i, 0) for i in range(LAST - FIRST + 1 + 3 & ~3))

def build(name, orig):
    sha, site = JOBS[name]; b = bytearray(orig); assert hashlib.sha256(b).hexdigest()[:16] == sha, name + ': unexpected input'
    assert struct.unpack_from('<I', b, site)[0] == OP, 'code differs'
    ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
    i, x = next((ph + i*56, s) for i in range(n) for s in [struct.unpack_from('<IIQQQQQ', b, ph + i*56)] if s[0] == 1 and s[1] & 1)
    assert x[2] == x[3] and x[5] == x[6]; at = x[2] + x[5] + 15 & ~15; code = struct.pack(f'<{len(CODE)}I', *CODE) + TABLE
    assert not any(b[at:at+len(code)]) and at + len(code) <= x[2] + x[5] + 0xFFF & ~0xFFF, 'no room'
    b[at:at+len(code)] = code; struct.pack_into('<I', b, site, 0x94000000 | (at - site)//4 & 0x3FFFFFF)
    end = at + len(code) - x[2]; struct.pack_into('<QQ', b, i + 32, end, end); return bytes(b), site, at

if __name__ == '__main__':
    src, dst = map(Path, sys.argv[1:3])
    for name in JOBS:
        out, site, at = build(name, (src/name).read_bytes()); p = dst/name; p.write_bytes(out)
        print(name, hex(site), '->', hex(at), hashlib.sha256(out).hexdigest()[:16])
