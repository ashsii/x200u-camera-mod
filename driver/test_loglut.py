"""Runs vivo's and the patched table loop of liblog_lut.so in an emulator and compares them. Usage: test_loglut.py <stock .so> <patched .so> <Log_LUT.txt>"""
import re, struct, sys
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM
from unicorn.arm64_const import UC_ARM64_REG_SP, UC_ARM64_REG_X20
lut = [int(x) for x in re.findall(r'\d+', open(sys.argv[3]).read())][:16384]; assert len(lut) == 16384
def run(path, shift):
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM); d = open(path, 'rb').read()
    u.mem_map(0, 0x210000); u.mem_write(0, d[:0x204824]); u.mem_map(0x414000, 0x1000); u.mem_write(0x414190, struct.pack('<I', shift))
    u.mem_map(0x10000000, 0x100000); sp, vec, tab, obj, out = 0x10001000, 0x10002000, 0x10010000, 0x10003000, 0x10040000
    u.mem_write(sp + 0x78, struct.pack('<Q', vec)); u.mem_write(vec, struct.pack('<Q', tab)); u.mem_write(tab, struct.pack('<16384H', *lut)); u.mem_write(obj, struct.pack('<Q', out))
    u.reg_write(UC_ARM64_REG_SP, sp); u.reg_write(UC_ARM64_REG_X20, obj); u.emu_start(0x54910, 0x54948)
    assert bytes(u.mem_read(out + 131072, 64)) == bytes(64), 'wrote too far'; return struct.unpack('<65536H', bytes(u.mem_read(out, 131072)))
a, b, c = run(sys.argv[1], 0), run(sys.argv[2], 0), run(sys.argv[2], 2)
print('stock = file << 4:', list(a) == [lut[min(i, 16383)] << 4 for i in range(65536)]); print('patched, shift 0 = stock:', a == b)
print('patched, shift 2 = curve at a quarter:', list(c) == [lut[min(i >> 2, 16383)] << 4 for i in range(65536)]); print('RAW 0, 1024, 16383 ->', [x >> 4 for x in (a[0], a[1024], a[16383])], 'shift 2 ->', [x >> 4 for x in (c[0], c[1024], c[16383])])
