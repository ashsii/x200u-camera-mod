"""Emulates each patched site: camera with HDR/DCG on keeps RAW14, off gives RAW16; sp and other saved registers unchanged."""
import sys
from pathlib import Path
from unicorn import *
from unicorn.arm64_const import *
sys.path.insert(0, str(Path(__file__).parent)); import raw16_patcher as P
X = lambda n: UC_ARM64_REG_X0 + n if n < 29 else {29: UC_ARM64_REG_X29, 30: UC_ARM64_REG_X30}[n]
fails = 0
for name, (_, inst, any_hdr, sites) in P.JOBS.items():
    code, out = P.build(name, Path('dcg14/ref', name).read_bytes())
    for (a, r, at), (_, _, info) in zip(out, sites):
        for hdr in (0, 1):
            u = Uc(UC_ARCH_ARM64, UC_MODE_ARM); u.mem_map(0, 0x200000); u.mem_write(0, code[:0x200000]); u.mem_map(0x10000000, 0x10000)
            this, cam, sp = 0x10001000, 0x10002000, 0x10008000; w = lambda p, v: u.mem_write(p, v.to_bytes(8, 'little'))
            w(cam + 0x184, 5); w(this + 0x200, cam); w(0x10003000, cam)                      # 0x10003000: struct whose first field is cam
            saved = {n: 0x1111*n for n in range(19, 29)}; saved[21] = this if info is P.THIS21 else saved[21]; saved[20] = 0x10003000 if info is P.X20 else saved[20]
            for n, v in saved.items(): u.reg_write(X(n), v)
            u.reg_write(X(29), 0x10009000); w(sp + 0xE0, 0x10003000); w(sp + 0x70, this); u.reg_write(UC_ARM64_REG_SP, sp); seen = []
            def hook(u, pc, size, _):
                if pc == inst: u.reg_write(X(0), 0xABC000); 
                elif pc == any_hdr: seen.append((u.reg_read(X(0)), u.reg_read(X(1)))); u.reg_write(X(0), hdr)
                else: return
                for t in range(2, 19): u.reg_write(X(t), 0xDEAD)
                u.reg_write(UC_ARM64_REG_PC, u.reg_read(X(30)))
            u.hook_add(UC_HOOK_CODE, hook); u.emu_start(a, a + 4)
            saved[r] = 0x144 if hdr else 0x20
            ok = seen == [(0xABC000, 5)] and u.reg_read(UC_ARM64_REG_SP) == sp and u.reg_read(X(29)) == 0x10009000 and all(u.reg_read(X(n)) == v for n, v in saved.items())
            fails += not ok; print('PASS' if ok else 'FAIL', name[17:24], hex(a), 'LOG on ' if hdr else 'LOG off', hex(u.reg_read(X(r))))
sys.exit(fails)
