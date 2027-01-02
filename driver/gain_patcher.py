"""x200u-camera-mod: a 14-bit DCG mode has 4 extra bits on top of the 10-bit range, so the same light at the same gain fills
1/16 of its range. vivo's driver makes up for that in DCG (LOG) sessions only. In vCalculateExposure, for the plain copies of those
modes (plain_modes.py), do the same:
14 and 35 mm (imx06c): the sensor takes the high-gain value, 16 times the normal gain (vivo's sensor data: 22.88 = 16 x 1.43). Multiply
  the total gain by 16. The library then splits it as usual: sensor gain first, the rest as ISP gain. The sensor gain it reports is
  divided by 16 again: the driver publishes it with the photo and feeds it back as the next total gain. Registers keep the factor.
85 mm (s5khp9sp): the sensor takes the low-gain value, which is the normal gain, but only up to 16 (vivo's sensor data: 1 to 16).
  Limit the sensor gain to 16; the library passes the rest on as ISP gain.
Usage: gain_patcher.py <stock dir> <out dir>"""
import hashlib, struct, sys
from pathlib import Path
# each patch: offset, original instruction, code that replaces it (runs as a subroutine; the flags are kept where the caller needs them)
def load(mode, n):      # ldr s<n>, [x20]: total gain
    return [0xBD400280 | n, 0xB9401A88, 0x51000108 | mode << 10, 0x53027D08,   # ldr s<n>,[x20]; ldr w8,[x20,#0x18] (sensor mode); sub w8,w8,#mode; lsr w8,w8,#2 (0 for mode to mode+3)
            0x35000068, 0x1E261010, 0x1E300800 | n << 5 | n, 0xD65F03C0]       # cbnz w8,ret; fmov s16,#16.0; fmul s<n>,s<n>,s16; ret
def store(mode, n):     # str s<n>, [x19]: reported sensor gain
    return [0xB9401A90, 0x51000210 | mode << 10, 0x53027E10, 0x350000B0,       # ldr w16,[x20,#0x18]; sub w16,w16,#mode; lsr w16,w16,#2; cbnz w16,plain
            0x1E261010, 0x1E301810 | n << 5, 0xBD000270, 0xD65F03C0,           # fmov s16,#16.0; fdiv s16,s<n>,s16; str s16,[x19]; ret
            0xBD000260 | n, 0xD65F03C0]                                        # plain: str s<n>,[x19]; ret
def limit(mode, _):     # fcsel d9, d4, d8, gt: highest sensor gain
    return [0x1E68CC89, 0xB9401A88, 0x51000108 | mode << 10, 0x53027D08,       # fcsel d9,d4,d8,gt; ldr w8,[x20,#0x18]; sub w8,w8,#mode; lsr w8,w8,#2
            0x35000068, 0x1E661010, 0x1E707929, 0xD65F03C0]                    # cbnz w8,ret; fmov d16,#16.0; fminnm d9,d9,d16; ret
# sha, first copied mode, patches. The copies are the last modes of each sensor: photo and video at 30 fps, then 60 fps (plain_modes.py), then video at 30 fps (video_rows.py)
JOBS = {'com.qti.sensor.imx06c.so': ('9edbc585848db7d1', 25, [(0x45f4, 0xBD400281, load, 1), (0x4688, 0xBD000262, store, 2)]),
        'com.qti.sensor.imx06c_wide.so': ('5e5f4ebb70ef3ba0', 31, [(0x4798, 0xBD400281, load, 1), (0x482c, 0xBD000262, store, 2)]),
        'com.qti.sensor.s5khp9sp.so': ('16ff635649664077', 39, [(0x419c, 0x1E68CC89, limit, 9)])}

def build(name, orig):
    sha, mode, patches = JOBS[name]; b = bytearray(orig); assert hashlib.sha256(b).hexdigest()[:16] == sha, name
    ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
    i, x = next((ph + i*56, s) for i in range(n) for s in [struct.unpack_from('<IIQQQQQ', b, ph + i*56)] if s[0] == 1 and s[1] & 1)
    assert x[2] == x[3] and x[5] == x[6]; at = x[2] + x[5] + 15 & ~15; out = []
    for a, op, make, r in patches:
        assert struct.unpack_from('<I', b, a)[0] == op, hex(a)
        c = make(mode, r); code = struct.pack(f'<{len(c)}I', *c); assert not any(b[at:at+len(code)]) and at + len(code) <= x[2] + x[5] + 0xFFF & ~0xFFF
        b[at:at+len(code)] = code; struct.pack_into('<I', b, a, 0x94000000 | (at - a)//4 & 0x3FFFFFF); out.append((a, at)); at += len(code)
    struct.pack_into('<QQ', b, i + 32, at - x[2], at - x[2]); return bytes(b), out

if __name__ == '__main__':
    src, dst = map(Path, sys.argv[1:3]); dst.mkdir(parents=True, exist_ok=True)
    for name in JOBS:
        b, out = build(name, (src/name).read_bytes()); (dst/name).write_bytes(b); print(name, [tuple(map(hex, o)) for o in out])
