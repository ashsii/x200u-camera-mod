"""Test version of vas_patcher.py: with debug.x200u-camera-mod.raw50 = 1 the photo is two 50 MP frames. Values of the second frame come from properties:
debug.x200u-camera-mod.f = number of frames (default 1), .ev0/.g0/.s0 (first frame) and .ev1/.g1/.s1 (second frame): exposure value, gain, shutter in 1/1000.
Usage: vas_exp.py <stock .so> <out .so> <plt address of property_get_int32>"""
import hashlib, struct, sys
from keystone import Ks, KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN
ks = Ks(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN); asm = lambda s, at=0: bytes(ks.asm(s, at)[0])
b = bytearray(open(sys.argv[1], 'rb').read()); GETINT = int(sys.argv[3], 16)
assert hashlib.sha256(b).hexdigest() == '1e06fbed4e3e140658e368e4d5337562fcc08bf8bceb78548aa605446fdd9037', 'not the stock file'
ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
i, x = next((ph + i*56, s) for i in range(n) for s in [struct.unpack_from('<IIQQQQQ', b, ph + i*56)] if s[0] == 1 and s[1] & 1)
d = x[3] - x[2]; at = x[3] + x[5] + 15 & ~15
SITE, FULL, SMALL = 0xf61a8, 0xf61ac, 0xf61c4
assert b[SITE-d:SITE-d+4] == asm(f'b.gt {SMALL:#x}', SITE)
get = lambda name, dflt: f' adr x0, p_{name}\n mov w1, #{dflt}\n bl {GETINT:#x}\n'
src = f''' sub sp, sp, #32
 stp x6, x30, [sp]
 str x19, [sp, #16]
{get('raw', 0)} mov w19, w0
 cmp w19, #1
 b.ne out
{get('f', 1)} cmp w0, #1
 b.le out
 ldr x8, [sp, #{0x2b8+32}]
 str x8, [sp, #24]
 str w0, [x8]
 str w0, [x8, #0x54]
 str wzr, [x8, #0xa8]
 mov w9, #1
 str w9, [x8, #0xb8]
''' + ''.join(f'''{get(k, 0)} scvtf s0, w0
 mov w9, #1000
 scvtf s1, w9
 fdiv s0, s0, s1
 ldr x8, [sp, #24]
 str s0, [x8, #{o:#x}]
''' for k, o in (('ev0', 0x98), ('g0', 0x9c), ('s0', 0xa0), ('ev1', 0xac), ('g1', 0xb0), ('s1', 0xb4))) + f'''out: mov w9, w19
 ldp x6, x30, [sp]
 ldr x19, [sp, #16]
 add sp, sp, #32
 cmp w9, #1
 b.eq {FULL:#x}
 cmp w6, #0x1f4
 b.gt {SMALL:#x}
 b {FULL:#x}
''' + ''.join(f'p_{k}: .asciz "debug.x200u-camera-mod.{v}"\n' for k, v in (('raw', 'raw50'), ('f', 'f'), ('ev0', 'ev0'), ('g0', 'g0'), ('s0', 's0'), ('ev1', 'ev1'), ('g1', 'g1'), ('s1', 's1')))
blob = asm(src, at); o = at - d; nxt = min(s[2] for k in range(n) for s in [struct.unpack_from('<IIQQQQQ', b, ph + k*56)] if s[0] == 1 and s[2] > x[2])
assert not any(b[o:o+len(blob)]) and o + len(blob) <= nxt and at + len(blob) <= x[3] + x[5] + 0xFFF & ~0xFFF, f'no room for {len(blob)} at {at:#x}, page ends {x[3]+x[5]+0xFFF & ~0xFFF:#x}, next {nxt:#x}'
b[o:o+len(blob)] = blob; b[SITE-d:SITE-d+4] = asm(f'b {at:#x}', SITE); end = at + len(blob) - x[3]; struct.pack_into('<QQ', b, i + 32, end, end)
open(sys.argv[2], 'wb').write(b); print('code', hex(at), len(blob), 'bytes')
