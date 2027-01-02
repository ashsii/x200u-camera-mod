import sys, struct
from pathlib import Path
from unicorn import *; from unicorn.arm64_const import *
from elftools.elf.elffile import ELFFile
def run(p, fn, idx, w1=0):
    d = Path(p).read_bytes(); e = ELFFile(open(p,'rb')); u = Uc(UC_ARCH_ARM64, UC_MODE_ARM); u.mem_map(0, 0x40000); u.mem_map(0x100000, 0x10000)
    for g in e.iter_segments():
        if g['p_type'] == 'PT_LOAD': u.mem_write(g['p_vaddr'], d[g['p_offset']:g['p_offset']+g['p_filesz']])
    a = next(s['st_value'] for s in e.get_section_by_name('.dynsym').iter_symbols() if s.name == fn)
    u.reg_write(UC_ARM64_REG_SP, 0x108000); u.reg_write(UC_ARM64_REG_LR, 0x100000); u.reg_write(UC_ARM64_REG_X0, idx); u.reg_write(UC_ARM64_REG_X1, w1)
    try: u.emu_start(a, 0x100000, count=200)
    except UcError as x: return 'fault'
    return u.reg_read(UC_ARM64_REG_X0) if u.reg_read(UC_ARM64_REG_PC) == 0x100000 else 'stopped'
s, o = sys.argv[1:3]; bad = 0
for n, fn, cols in (('tuning_s5khp9sp_pdlib.so','get_pdlib_tuning',1), ('tuning_s5khp9sp_vivohaf.so','get_hybrid_tuning',5)):
    for c in range(cols):
        ref = [run(f'{s}/{n}', fn, i, c) for i in range(39)]; got = [run(f'{o}/{n}', fn, i, c) for i in range(42)]
        ok = got[:39] == ref and got[39] == ref[23] and got[40] == ref[12] and got[41] == ref[23] and all(isinstance(r, int) for r in ref); bad += not ok
        print(n, c, 'PASS' if ok else 'FAIL', 'stock 39 ->', run(f'{s}/{n}', fn, 39, c) if c == 0 else '')
n, fn = 'tuning_imx06c_pdlib.so', 'get_pdlib_tuning'; ref = [run(f'{s}/{n}', fn, i) for i in range(34)]; got = [run(f'{o}/{n}', fn, i) for i in range(64)]; ok = len(set(ref[:33])) == 1 and not isinstance(ref[33], int) and set(got) == {ref[0]} and isinstance(ref[0], int); bad += not ok; print(n, 'PASS' if ok else 'FAIL', 'stock 33 ->', ref[33])
sys.exit(bad)
