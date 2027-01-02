"""Runs the code added by tune_patcher.py in an emulator for every scene and mode number, Usage: test_tune.py <in dir> <out dir>"""
import struct, sys
from pathlib import Path
from unicorn import *; from unicorn.arm64_const import *
import tune_patcher as T
R = [globals()[f'UC_ARM64_REG_X{i}'] for i in range(29)]; SP = 0x10008000
for name in T.JOBS:
    src = Path(sys.argv[1], name).read_bytes(); out = Path(sys.argv[2], name).read_bytes()
    built, site, at = T.build(name, src); assert built == out, name; cave = range(at, at + 4*len(T.CODE) + len(T.TABLE))
    changed = [i for i in range(0, len(src), 4) if src[i:i+4] != out[i:i+4]]; assert len(src) == len(out) and all(i == site or i in cave or i < 0x400 for i in changed)
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM); u.mem_map(0, len(out) + 0xFFF & ~0xFFF); u.mem_write(0, out); u.mem_map(0x10000000, 0x10000); n = 0
    for scene in [*range(0, 100), 255, 333, 0xFFFFFFFF]:
        for mode in [*range(0, 64), 255, 1000, 0xFFFF]:
            stack = bytearray(range(256)); struct.pack_into('<H', stack, 0x4C, mode); struct.pack_into('<I', stack, 0x6C, scene); u.mem_write(SP, bytes(stack))
            for i, r in enumerate(R): u.reg_write(r, 0xABC0000 + i)
            u.reg_write(UC_ARM64_REG_X19, mode); u.reg_write(UC_ARM64_REG_SP, SP); u.reg_write(UC_ARM64_REG_X0, 0x1234); u.emu_start(site, site + 4, count=30)
            want = T.MAP.get(mode, mode) if scene == 77 else mode
            struct.pack_into('<H', stack, 0x4C, want); struct.pack_into('<I', stack, 0x74, 0x1234)
            assert u.reg_read(UC_ARM64_REG_PC) == site + 4 and u.reg_read(UC_ARM64_REG_SP) == SP and bytes(u.mem_read(SP, 256)) == bytes(stack), (name, scene, mode)
            assert u.reg_read(UC_ARM64_REG_X19) == want and all(u.reg_read(r) == 0xABC0000 + i for i, r in enumerate(R) if i not in (0, 8, 9, 10, 19)); n += 1
    print('PASS', name, n, 'cases;', len(changed), 'words changed')
