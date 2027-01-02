"""Runs the whole vCalculateExposure of the stock and the patched libraries. Every mode that is not a copy must give exactly the stock
result. Copies: 14/35 mm must equal the stock result for 16 times the total gain, with the reported sensor gain divided by 16; 85 mm must
equal the stock result with the sensor's maximum gain set to 16. The driver feeds the reported total back in, so doing that must give
the same settings."""
import struct, sys
from pathlib import Path
from capstone import *
from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.arm64_const import *
sys.path.insert(0, str(Path(__file__).parent)); import gain_patcher as P
START = {'com.qti.sensor.imx06c.so': 0x4190, 'com.qti.sensor.imx06c_wide.so': 0x4190, 'com.qti.sensor.s5khp9sp.so': 0x4020}
SRC = Path('driver/work/sens'); OUT, IN, INFO, ZERO, STK, STUB, END = 0x10001000, 0x10002000, 0x10003000, 0x10004000, 0x10080000, 0x10005000, 0x20000000

def machine(blob, path):
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM); u.mem_map(0, 0x40000); u.mem_map(0x10000000, 0x100000); u.mem_map(END, 0x1000)
    e = ELFFile(open(path, 'rb')); ph = struct.unpack_from('<Q', blob, 32)[0]
    for i in range(e.num_segments()):
        t, _, off, va, _, fs, _ = struct.unpack_from('<IIQQQQQ', blob, ph + i*56)
        if t == 1: u.mem_write(va, bytes(blob[off:off+fs]))
    for s in e.iter_sections():                                  # imported data and functions -> zeroed page
        if s['sh_type'] in ('SHT_RELA',):
            for r in s.iter_relocations():
                if r['r_info_type'] in (1025, 1026): u.mem_write(r['r_offset'], struct.pack('<Q', ZERO if r['r_info_type'] == 1025 else STUB))
    u.mem_write(STUB, struct.pack('<2I', 0xD2800000, 0xD65F03C0)); return u      # mov x0,#0; ret

def run(u, start, gain, lines, short, mode, fll, info):
    u.mem_write(OUT, bytes(0x200)); u.mem_write(IN, struct.pack('<fIffffIIQQ', gain, lines, 0, 0, short, 0, mode, fll, 0, 0)); u.mem_write(INFO, info)
    keep = {UC_ARM64_REG_X19 + i: 0x1111*(i+1) for i in range(10)}
    for r, v in keep.items(): u.reg_write(r, v)
    for r, v in ((UC_ARM64_REG_X0, OUT), (UC_ARM64_REG_X1, IN), (UC_ARM64_REG_X2, INFO), (UC_ARM64_REG_X30, END), (UC_ARM64_REG_SP, STK), (UC_ARM64_REG_TPIDR_EL0, ZERO)): u.reg_write(r, v)
    u.reg_write(UC_ARM64_REG_CPACR_EL1, 3 << 20); 
    try: u.emu_start(start, END, count=200000)
    except UcError as e: raise SystemExit(f'{e} at {u.reg_read(UC_ARM64_REG_PC):#x}, lr {u.reg_read(UC_ARM64_REG_X30):#x}')
    assert u.reg_read(UC_ARM64_REG_PC) == END and u.reg_read(UC_ARM64_REG_SP) == STK and all(u.reg_read(r) == v for r, v in keep.items()), 'did not return cleanly'
    return bytes(u.mem_read(OUT, 0x60)), bytes(u.mem_read(IN + 4, 0x1c))

def info(top): return struct.pack('<IIddIIIIIIIIII', 1, 0, top, 0.0, 0, 0, 0, 0, 8, 4, 0, 0, 0, 0)

if __name__ == '__main__':
    bad = 0
    for name, (_, mode, _) in P.JOBS.items():
        orig = (SRC/name).read_bytes(); new, _ = P.build(name, orig); a, b = machine(orig, SRC/name), machine(new, SRC/name); n = 0; f0 = bad
        hp9 = 's5k' in name; lo, top = (1.0, 128.0) if hp9 else (1.4287, 256.0)
        for m in range(0, 45):
            for g in (lo, 2.0, 5.3, 15.9, 16.1, 90.5, 150.0, 256.0, 400.0):
                for lines in (12, 2340, 3876):
                    copy = m in (mode, mode+1, mode+2, mode+3); got = run(b, START[name], g, lines, 0.0, m, 4683, info(top))
                    want = run(a, START[name], g*16 if copy and not hp9 else g, lines, 0.0, m, 4683, info(16.0 if copy and hp9 else top))
                    if copy:
                        w = bytearray(want[0]); struct.pack_into('<f', w, 0, struct.unpack_from('<f', w, 0)[0]/(1 if hp9 else 16)); want = bytes(w), want[1]
                        A, D, I = (struct.unpack_from('<f', got[0], k)[0] for k in (0, 8, 0x30)); bad += abs(A*D*I/g - 1) > (.04 if hp9 else .004) or A > 16.001
                        r2 = run(b, START[name], A*D*I, lines, 0.0, m, 4683, info(top))[0]; regs = lambda o: struct.unpack_from('<I', o, 4) + struct.unpack_from('<f', o, 0x30)
                        bad += not all(abs(p - q) <= max(1, .004*abs(q)) if k == 0 else abs(p/q - 1) < .004 for k, (p, q) in enumerate(zip(regs(r2), regs(got[0]))))
                    n += 1; bad += got != want
        for g in (lo, 5.3, 150.0):
            o = run(b, START[name], g, 2340, 0.0, mode, 4683, info(top))[0]; s = run(a, START[name], g, 2340, 0.0, 6, 4683, info(top))[0]
            f = lambda o: 'register %d, sensor %.2f x digital %.2f x ISP %.2f' % (struct.unpack_from('<I', o, 4) + tuple(struct.unpack_from('<f', o, k)[0] for k in (0, 8, 0x30)))
            print('  gain', g, '| normal mode:', f(s), '| 14-bit copy:', f(o))
        print('PASS' if bad == f0 else 'FAIL', name, n, 'cases')
    sys.exit(bool(bad))
