"""x200u-camera-mod: LOG video on the front camera reads vivo's LOG curve at 1/4 of the RAW value.

On the rear cameras vivo takes 16 times less gain in LOG, so normal white sits at 1/16 of the RAW range and the rest is room for highlights. The
front sensor has no such mode. The app takes 4 times less gain there (Front.java), and this patch makes the curve start 2 stops lower on the RAW
scale. Together: normal brightness as on the rear, 2 stops of room for highlights.

Two files, which only work together:
  wrapper  libvivo.vaf.algo.loglut.so   before vivoLogLutInit: property debug.x200u-camera-mod.frontlog = 1 -> shift 2, otherwise 0; stored in an unused
                                        word of liblog_lut.so (found relative to the address of vivoLogLutInit)
  table    liblog_lut.so                the loop that fills the table for the graphics chip: out[i] = curve[min(i >> shift, 16383)] << 4
                                        (needs 2 instructions more than vivo's loop, so it moves over a debug message)
Shift 0 gives vivo's table. Usage: loglut_patcher.py <in dir> <out dir>   (needs keystone-engine and pyelftools)"""
import hashlib, sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
from keystone import Ks, KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN
KS = Ks(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN)
WRAP, TABLE = 'libvivo.vaf.algo.loglut.so', 'liblog_lut.so'
CELL, INIT = 0x414190, 0x4eff4                                     # in liblog_lut.so: zeroed gap between .data and .bss; vivoLogLutInit
def asm(code, at): return bytes(KS.asm(code, at)[0])

def table(d):
    f = ELFFile(open(Path(sys.argv[1]) / TABLE, 'rb'))
    assert [s['st_value'] for s in f.get_section_by_name('.dynsym').iter_symbols() if s.name == 'vivoLogLutInit'] == [INIT]
    data, bss = f.get_section_by_name('.data'), f.get_section_by_name('.bss')
    assert data['sh_addr'] + data['sh_size'] <= CELL and CELL + 4 <= bss['sh_addr']
    loop = asm('''mov x8, xzr
 mov w9, #0x3fff
l: ldr x10, [sp, #0x78]
 cmp x8, x9
 csel x11, x8, x9, lo
 and x11, x11, #0xffff
 ldr x10, [x10]
 ldrh w10, [x10, x11, lsl #1]
 ldr x11, [x20]
 lsl w10, w10, #4
 strh w10, [x11, x8, lsl #1]
 add x8, x8, #1
 cmp x8, #0x10, lsl #12
 b.ne l''', 0x54910)
    assert d[0x54910:0x54948] == loop
    # the debug message "LUT ion buffer" from 0x54894 to 0x548c8 is skipped, its place holds the new loop
    new = asm(f'''b #0x548c8
 adrp x12, #{CELL & ~0xfff}
 ldr w12, [x12, #{CELL & 0xfff}]
 b #0x54910''', 0x54894)
    d[0x54894:0x54894 + len(new)] = new
    body = asm('''b #0x54898
 mov x8, xzr
 mov w9, #0x3fff
 ldr x10, [sp, #0x78]
 ldr x10, [x10]
 ldr x13, [x20]
l: lsr x11, x8, x12
 cmp x11, x9
 csel x11, x11, x9, lo
 ldrh w11, [x10, x11, lsl #1]
 lsl w11, w11, #4
 strh w11, [x13, x8, lsl #1]
 add x8, x8, #1
 tbz x8, #16, l''', 0x54910)
    assert len(body) == 0x38; d[0x54910:0x54948] = body
    back = asm('b #0x54914', 0x548a0); d[0x548a0:0x548a4] = back    # the jump above goes to the first instruction of the loop, not to itself

def wrapper(d):
    CALL, FREE = 0x44c0, 0x5640
    assert not any(d[FREE:FREE + 0x100])
    f = ELFFile(open(Path(sys.argv[1]) / WRAP, 'rb')); sym = f.get_section_by_name('.dynsym'); got = {}
    for s in f.iter_sections():
        if s['sh_type'] == 'SHT_RELA':
            for r in s.iter_relocations(): got[sym.get_symbol(r['r_info_sym']).name] = r['r_offset']
    # the wrapper's own jump to vivoLogLutInit, and the one for getPropertyRefAlgo(name, value, default)
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM); plt = {}
    for a in range(0x5280, FREE, 4):
        i = list(cs.disasm(bytes(d[a:a + 8]), a))
        if len(i) == 2 and i[0].mnemonic == 'adrp' and i[1].mnemonic == 'ldr' and i[1].op_str.startswith('x17'):
            t = int(i[0].op_str.split('#')[1], 16) + int((i[1].op_str.split('#') + ['0'])[1].rstrip(']'), 16)
            plt.update({n: a for n, g in got.items() if g == t})
    # an entry may start with a "bti c" one instruction earlier
    entry = {n: a - 4 if d[a - 4:a] == bytes.fromhex('5f2403d5') else a for n, a in plt.items()}
    init, prop = entry['vivoLogLutInit'], entry['_Z18getPropertyRefAlgoPKcPcS0_']
    assert d[CALL:CALL + 4] == asm(f'bl #{init}', CALL), (hex(init), d[CALL:CALL + 4].hex())
    g = got['vivoLogLutInit']; off = CELL - INIT
    code = asm(f'''stp x29, x30, [sp, #-0x90]!
 mov x29, sp
 str x0, [sp, #0x10]
 str xzr, [sp, #0x20]
 adr x0, name
 add x1, sp, #0x20
 adr x2, none
 bl #{prop}
 ldrb w8, [sp, #0x20]
 mov w9, #2
 cmp w8, #0x31
 csel w9, w9, wzr, eq
 adrp x10, #{g & ~0xfff}
 ldr x10, [x10, #{g & 0xfff}]
 mov w11, #{off & 0xffff}
 movk w11, #{off >> 16}, lsl #16
 str w9, [x10, x11]
 ldr x0, [sp, #0x10]
 bl #{init}
 ldp x29, x30, [sp], #0x90
 ret
name: .asciz "debug.x200u-camera-mod.frontlog"
none: .asciz "0"''', FREE)
    d[FREE:FREE + len(code)] = code; d[CALL:CALL + 4] = asm(f'bl #{FREE}', CALL)
    print('init', hex(init), 'property', hex(prop), 'got', hex(g), len(code), 'bytes')

for name, fn, want in ((TABLE, table, '__T__'), (WRAP, wrapper, '__W__')):
    d = bytearray((Path(sys.argv[1]) / name).read_bytes()); have = hashlib.sha256(d).hexdigest()
    assert want.startswith('__') or have.startswith(want), have
    fn(d); (Path(sys.argv[2]) / name).write_bytes(d); print(name, have[:16], '->', hashlib.sha256(d).hexdigest()[:16])
