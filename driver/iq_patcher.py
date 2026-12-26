"""x200u-camera-mod: separate switches for the image processing in LOG video.
The property debug.x200u-camera-mod.iq holds one digit per switch; '1' turns that step OFF, anything else (also unset) leaves it as stock:
  digit 0 RAW noise filter   (OFE module 5, ABF)       digit 1 noise reduction within a frame   (IPE ANR)
  digit 2 noise reduction across frames (IPE TF)       digit 3 extra noise reduction pass       (IPE HNR)
  digit 4 sharpening         (IPE ASF)                 digit 5 vignette correction (OFE module 7, LSC)
  digit 6 lens distortion correction, which only video stabilisation applies (vivo stabiliser, libeis_process.so)
Only stages whose name starts with the LOG pipeline VivoOfflineReprocessVideoLog20 look at it. Each hook makes the module take the
"disabled" path that the driver already has. The stabiliser does not know the pipeline name, so digit 6 acts on any mode: the app keeps it at
0 outside LOG. Usage: iq_patcher.py <in dir> <out dir>   (needs keystone-engine)"""
import hashlib, struct, sys
from pathlib import Path
from keystone import Ks, KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN
PROP, PIPE = 'debug.x200u-camera-mod.iq', 'VivoOfflineReprocessVideoLog20'
# check: x0 = stage name, w1 = digit -> w0 = 1 if this step is to be off. Clobbers caller-saved registers.
CHECK = f'''
check: cbz x0, no
 adr x10, pipe
 ldp x11, x12, [x10]
 ldr x9, [x0]
 cmp x9, x11
 b.ne no
 ldr x9, [x0, #8]
 cmp x9, x12
 b.ne no
 ldp x11, x12, [x10, #16]
 ldr x9, [x0, #16]
 cmp x9, x11
 b.ne no
 ldr w9, [x0, #24]
 cmp w9, w12
 b.ne no
 sub sp, sp, #0x80
 stp x29, x30, [sp, #0x70]
 str x1, [sp, #0x60]
 str xzr, [sp]
 adr x0, prop
 mov x1, sp
 bl GETPROP
 ldr x1, [sp, #0x60]
 ldrb w0, [sp, x1]
 cmp w0, #0x31
 cset w0, eq
 ldp x29, x30, [sp, #0x70]
 add sp, sp, #0x80
 ret
no: mov w0, wzr
 ret
'''
# RAW stage: 1 in w9 = the dispatcher's own "force this module off". Caller-saved registers are free here (just after a call).
OFE = '''
hook0: stp x29, x30, [sp, #-16]!
 ldr w9, [x19, #0x18]
 mov w1, #0
 cmp w9, #5
 b.eq ask
 mov w1, #5
 cmp w9, #7
 b.ne stock
ask: ldr x0, [x19, #8]
 bl check
 cbz w0, stock
 mov w9, #1
 b out
stock: ldr w9, [x19, #0x118]
out: ldp x29, x30, [sp], #16
 ret
''' + CHECK
Q = [(a, a + 1) for a in (0, 2, 4, 6, 16, 18, 20, 22, 24, 26, 28, 30)]; X = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11), (12, 13), (14, 15), (17, 18)]
FULL = 'full: sub sp, sp, #0x220\n str x30, [sp, #0x210]\n' + ''.join(f' stp x{a}, x{b}, [sp, #{i*16}]\n' for i, (a, b) in enumerate(X)) \
     + ''.join(f' stp q{a}, q{b}, [sp, #{0x90 + i*32}]\n' for i, (a, b) in enumerate(Q)) + ' ldr x0, [x19, #8]\n mov w1, w16\n bl check\n mov w16, w0\n' \
     + ''.join(f' ldp q{a}, q{b}, [sp, #{0x90 + i*32}]\n' for i, (a, b) in enumerate(Q)) + ''.join(f' ldp x{a}, x{b}, [sp, #{i*16}]\n' for i, (a, b) in enumerate(X)) \
     + ' ldr x30, [sp, #0x210]\n add sp, sp, #0x220\n ret\n'
def ipe(n, digit, also, orig):
    return f'''hook{n}: stp x16, x30, [sp, #-16]!
 mov w16, #{digit}
 bl full
 cbz w16, keep{n}
 str wzr, [x19, #0x98]
 {also}
keep{n}: ldp x16, x30, [sp], #16
 {orig}
 ret
'''
IPE = ipe(0, 1, 'nop', 'ldr w8, [x19, #0x98]') + ipe(1, 2, 'mov w27, wzr', 'ldr w3, [x19, #0x98]') + ipe(2, 3, 'mov w25, wzr', 'ldr w16, [x19, #0x98]') \
    + ipe(3, 4, 'mov w25, wzr', 'ldr w3, [x19, #0x98]') + FULL + CHECK
# stabiliser: after the lens table is loaded, clear the "apply distortion" flag (+0xf8) of every entry (0x120 bytes each)
EIS = '''
hook0: stp x16, x30, [sp, #-16]!
 mov w16, #6
 bl full
 cbz w16, keep0
 ldr w3, [x19, #0x220]
 ldr x4, [x19, #0x208]
 cbz x4, keep0
next: cmp w3, #1
 b.lt keep0
 str wzr, [x4, #0xf8]
 add x4, x4, #0x120
 sub w3, w3, #1
 b next
keep0: ldp x16, x30, [sp], #16
 ldr w3, [x19, #0x55c]
 ret
''' + FULL + CHECK.split('check:')[0] + 'check:' + CHECK[CHECK.index(' sub sp, sp, #0x80'):CHECK.index('no: ')]
# file: stock sha256 start, __system_property_get stub, code, hooked instructions (address, original word)
JOBS = {'libcamxofehwl.so': ('d6518107a7873063', 0x10AC48, OFE, [(0x97440, 'ldr w9, [x19, #0x118]')]),
        # the final stage. camera.qcom.sm8750.so has the same functions, but on this phone they never run (tested 2026-12-25)
        'libcamxhwlipedriver.so': ('5833ebdf93895de1', 0x46E808, IPE, [(0x20AC90, 'ldr w8, [x19, #0x98]'), (0x2514E0, 'ldr w3, [x19, #0x98]'),
                                   (0x22ECE4, 'ldr w16, [x19, #0x98]'), (0x20E8E0, 'ldr w3, [x19, #0x98]')]),
        'libeis_process.so': ('1c920bcf7aeb633c', 0x201D0, EIS, [(0x5B290, 'ldr w3, [x19, #0x55c]')])}
ks = Ks(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN)
asm = lambda s, at=0: bytes(ks.asm(s, at)[0])

def build(name, orig):
    sha, getprop, code, sites = JOBS[name]; b = bytearray(orig); h = hashlib.sha256(b).hexdigest(); assert not sha or h.startswith(sha), name + ': unexpected input ' + h
    ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
    i, x = next((ph + i*56, s) for i in range(n) for s in [struct.unpack_from('<IIQQQQQ', b, ph + i*56)] if s[0] == 1 and s[1] & 1)
    assert x[2] == x[3] and x[5] == x[6]; at = x[2] + x[5] + 15 & ~15
    # hook addresses: assemble once with a marker per hook, by measuring the code before each label
    data = '.balign 8\npipe: .asciz "%s"\n.balign 8\nprop: .asciz "%s"\n' % (PIPE, PROP)
    src = (code + data).replace('GETPROP', hex(getprop)); blob = asm(src, at)
    assert not any(b[at:at+len(blob)]) and at + len(blob) <= x[2] + x[5] + 0xFFF & ~0xFFF, f'no room: {len(blob)}'
    b[at:at+len(blob)] = blob; out = []
    for k, (site, old) in enumerate(sites):
        cut = src.index(f'hook{k}:'); dst = at + (len(asm(tail_free(src[:cut]), at)) if cut > 1 else 0)
        assert b[site:site+4] == asm(old), (hex(site), 'code differs'); struct.pack_into('<I', b, site, 0x94000000 | (dst - site)//4 & 0x3FFFFFF); out.append((hex(site), hex(dst)))
    end = at + len(blob) - x[2]; struct.pack_into('<QQ', b, i + 32, end, end); return bytes(b), at, len(blob), out, h
def tail_free(s):   # code before a hook, with calls to labels further on replaced by a same-size instruction
    return '\n'.join('nop' if l.strip().startswith('bl ') else l for l in s.split('\n'))

if __name__ == '__main__':
    src, dst = map(Path, sys.argv[1:3])
    for name in JOBS:
        o, at, n, out, h = build(name, (src/name).read_bytes()); (dst/name).write_bytes(o)
        print(name, 'stock', h[:16], 'code', hex(at), n, 'bytes; hooks', out, '->', hashlib.sha256(o).hexdigest()[:16])
