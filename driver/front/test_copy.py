"""Runs the injected copy() of libvcf_features.so in an emulator with random RAW10 frames and compares with a plain unpacker. Usage: test_copy.py <patched .so> <address of copy>"""
import struct, sys, numpy as np
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import *
b = open(sys.argv[1], 'rb').read(); F = int(sys.argv[2], 16); rng = np.random.default_rng(1)
ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
def run(w, h, sa, sb, fa=0x25, fb=0x20):
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM); u.mem_map(0, 0x200000)
    for i in range(n):
        t, fl, o, v, _, fs, *_ = struct.unpack_from('<IIQQQQQ', b, ph + i*56)
        if t == 1: u.mem_write(v, b[o:o+fs])
    IN, OUT, M, ST = 0x10000000, 0x20000000, 0x30000000, 0x40000000; sz = lambda x: (x + 0xffff) & ~0xffff
    u.mem_map(IN, sz(sa*h + 4096)); u.mem_map(OUT, sz(sb*h + 4096)); u.mem_map(M, 0x10000); u.mem_map(ST, 0x10000)
    px = rng.integers(0, 1024, (h, sa // 5 * 4)); raw = np.zeros((h, sa), np.uint8); g = px.reshape(h, -1, 4)
    for k in range(4): raw[:, k:sa//5*5:5] = g[:, :, k] >> 2
    raw[:, 4:sa//5*5:5] = sum((g[:, :, k] & 3) << (2*k) for k in range(4))
    u.mem_write(IN, raw.tobytes()); u.mem_write(OUT, b'\xee' * (sb*h + 4096))
    # two objects with their vtables; every entry is an address in M that the hook answers
    for k in (0, 1):
        u.mem_write(M + 0x100*k, struct.pack('<Q', M + 0x1000*(k+1))); u.mem_write(M + 0x1000*(k+1), b''.join(struct.pack('<Q', M + 0x4000 + 0x1000*k + j*4) for j in range(64))); u.mem_write(M + 0x800 + 16*k, struct.pack('<QQ', M + 0x100*k, 0))
    val = {0x20: (fa, fb), 0xf0: (0, 0), 0xf8: (0, 0), 0x100: (IN, OUT), 0x108: (sa, sb), 0x110: (h, h)}; calls = []; orig = []
    def hook(uc, a, s, d):
        if M + 0x4000 <= a < M + 0x6000: k, j = divmod(a - M - 0x4000, 0x1000); calls.append((k, hex(j*2))); uc.reg_write(UC_ARM64_REG_X0, val[j*2][k]); uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))
        elif a == 0xb4c30: orig.append(1); uc.reg_write(UC_ARM64_REG_X0, 7); uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))
    u.hook_add(UC_HOOK_CODE, hook); u.reg_write(UC_ARM64_REG_CPACR_EL1, 3 << 20); u.reg_write(UC_ARM64_REG_SP, ST + 0x8000); u.reg_write(UC_ARM64_REG_LR, M + 0x7000); u.reg_write(UC_ARM64_REG_X0, M + 0x800); u.reg_write(UC_ARM64_REG_X1, M + 0x810)
    u.emu_start(F, M + 0x7000); r = u.reg_read(UC_ARM64_REG_X0) & 0xffffffff
    out = np.frombuffer(u.mem_read(OUT, sb*h), np.uint16).reshape(h, -1); m = min(sa // 5 * 4, sb // 2); tail = bytes(u.mem_read(OUT + sb*h, 4096)) == bytes([0xee]) * 4096
    if orig: print(f'format {fa:#x} -> {fb:#x}: vivos function, returns {r}, output untouched {bool((out == 0xeeee).all())}'); return
    print(f'{w}x{h} strides {sa}/{sb}: returns {r}, pixels right {bool((out[:, :m] == px[:, :m]).all())}, nothing written after the row {bool((out[:, m:] == 0xeeee).all())} or the frame {tail}')
run(4080, 6, 5120, 8160); run(4080, 6, 5100, 8192); run(8160, 4, 10240, 16320); run(4080, 6, 5120, 8160, 0x20, 0x20)
