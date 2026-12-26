"""x200u-camera-mod: High Resolution RAW in Pro photo is a real 50 MP DNG at every ISO.
libvivo.vas.adapter.vcf.so, VASAdapterMetadataConvertVCF::fillCaptureControlInfo, only runs this when the app sends vivo.control.advance_fullsize=1:
stock takes 50 MP frames up to ISO 500 and 12.5 MP frames above it. The branch for more than 500 now first reads the property debug.x200u-camera-mod.raw50.
1 (set by the app when the format is RAW, see Iq.raw50): 50 MP frames.
2 (front camera, RAW, default resolution): the ISO that stock compares belongs to the preview, which uses a short shutter speed and more gain when the photo has a long one.
So look at the ISO set by hand (android.sensor.sensitivity in the photo request, 0 when automatic): 50 MP frames from 1 to 500. Anything else, also unset: as stock.
Usage: vas_patcher.py <stock .so> <patched .so>   (needs keystone-engine)"""
import hashlib, struct, sys
from keystone import Ks, KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN
ks = Ks(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN); asm = lambda s, at=0: bytes(ks.asm(s, at)[0])
b = bytearray(open(sys.argv[1], 'rb').read()); GETINT = int(sys.argv[3], 16)      # plt stub of property_get_int32
assert hashlib.sha256(b).hexdigest() == '1e06fbed4e3e140658e368e4d5337562fcc08bf8bceb78548aa605446fdd9037', 'not the stock file of build 17.2.13.3'
ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
i, x = next((ph + i*56, s) for i in range(n) for s in [struct.unpack_from('<IIQQQQQ', b, ph + i*56)] if s[0] == 1 and s[1] & 1)
d = x[3] - x[2]; assert x[5] == x[6]; at = x[3] + x[5] + 15 & ~15                # x[2] file offset, x[3] address, x[5] size of the code segment
SITE, FULL, SMALL = 0xf61a8, 0xf61ac, 0xf61c4
META = 0x12e8b0                                                                  # plt stub: get a metadata value (this, metadata, tag, out, size), as isAdvanceModuleHighResolution calls it
assert b[SITE-4-d:SITE-d] == asm('cmp w6, #0x1f4') and b[SITE-d:SITE-d+4] == asm(f'b.gt {SMALL:#x}', SITE)
blob = asm(f'''stp x6, x30, [sp, #-32]!
 adr x0, prop
 mov w1, wzr
 bl {GETINT:#x}
 cmp w0, #2
 b.eq iso
 ldp x6, x30, [sp], #32
 cmp w0, #1
 b.eq {FULL:#x}
 b {SMALL:#x}
iso: str wzr, [sp, #16]
 mov x0, x21
 ldr x1, [x28]
 mov w2, #2
 movk w2, #0xe, lsl #16
 add x3, sp, #16
 mov w4, #4
 bl {META:#x}
 ldr w0, [sp, #16]
 ldp x6, x30, [sp], #32
 sub w0, w0, #1
 cmp w0, #500
 b.lo {FULL:#x}
 b {SMALL:#x}
prop: .asciz "debug.x200u-camera-mod.raw50"
''', at)
o = at - d; nxt = min(s[2] for k in range(n) for s in [struct.unpack_from('<IIQQQQQ', b, ph + k*56)] if s[0] == 1 and s[2] > x[2])
assert not any(b[o:o+len(blob)]) and o + len(blob) <= nxt and at + len(blob) <= x[3] + x[5] + 0xFFF & ~0xFFF, 'no room'
b[o:o+len(blob)] = blob; b[SITE-d:SITE-d+4] = asm(f'b.gt {at:#x}', SITE); end = at + len(blob) - x[3]; struct.pack_into('<QQ', b, i + 32, end, end)
open(sys.argv[2], 'wb').write(b); print('code', hex(at), len(blob), 'bytes ->', hashlib.sha256(b).hexdigest())
