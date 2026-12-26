"""x200u-camera-mod: tell vivo's photo engine that Pro mode RAW frames are 14-bit, so JPGs are built correctly.

PhysicalPipelineDevice::updateStreamConfig marks offline RAW input as 10-bit unless a known "raw14 scene" is active.
Two small stubs add one more scene: Pro mode (currentModeEx bit 8) with a RAW16 stream at most 4096 wide, which
leaves the 50 MP option alone. For libvcf_platform.so of PD2454C_A_17.2.13.3. Usage: rawbits_patcher.py <in.so> <out.so>
"""
import hashlib, struct, sys
IN_SHA = "fc9eedd779887089cbfc6bb74856f71b9c271f044cb6253455a3b34c74f4b2b0"
FMT, CMP_A, BNE, CMP_B = 0x1EDC14, 0x1EDDDC, 0x1EDDE0, 0x1EDF20
KEEP10, NOT10, RAW14 = 0x1EDDE4, 0x1EDF28, 0x1EDF38
u = lambda v: v & 0xFFFFFFFF
def b(pc, to): return 0x14000000 | (((to - pc) >> 2) & 0x3FFFFFF)
def bcond(c, pc, to):
    assert -(1 << 20) <= to - pc < 1 << 20
    return 0x54000000 | ((((to - pc) >> 2) & 0x7FFFF) << 5) | c
def tb(nz, rt, bit, pc, to): return 0x36000000 | (nz << 24) | (bit << 19) | ((((to - pc) >> 2) & 0x3FFF) << 5) | rt

def patch(o):
    assert hashlib.sha256(o).hexdigest() == IN_SHA, "unexpected input file"
    w = lambda a: struct.unpack_from("<I", o, a)[0]
    assert w(FMT) == 0xB940111A and w(CMP_A) == 0x71002AFF and w(CMP_B) == 0x71002AFF   # ldr w26,[x8,#16] / cmp w23,#10
    assert w(BNE) == bcond(1, BNE, NOT10) and w(CMP_B + 4) == bcond(0, CMP_B + 4, KEEP10)
    ph, (es, n) = struct.unpack_from("<Q", o, 32)[0], struct.unpack_from("<HH", o, 54)
    for i in range(n):
        p = ph + i * es; t, f, off, va, _, fsz, msz, _ = struct.unpack_from("<IIQQQQQQ", o, p)
        if t == 1 and f & 1: break
    assert off == va and fsz == msz
    s = (off + fsz + 15) & ~15; s2 = s + 7 * 4
    code = [tb(0, 26, 8, s, s + 20),               # not Pro -> skip
            0xB9400909,                            # ldr w9, [x8, #8]   (width)
            0x7140053F,                            # cmp w9, #1, lsl #12 (4096)
            bcond(8, s + 12, s + 20),              # b.hi skip
            0x321F0318,                            # orr w24, w24, #2
            0xB940111A, b(s + 24, FMT + 4),        # original ldr w26, [x8, #16]
            tb(0, 24, 1, s2, s2 + 16),             # no flag -> original test
            0x7100835F,                            # cmp w26, #0x20 (RAW16)
            bcond(1, s2 + 8, s2 + 16),
            b(s2 + 12, RAW14),
            0x71002AFF, bcond(1, s2 + 20, s2 + 28), b(s2 + 24, KEEP10), b(s2 + 28, NOT10)]   # KEEP10 is out of b.eq range
    out = bytearray(o); end = s + 4 * len(code)
    assert end <= (off + fsz + 0xFFF) & ~0xFFF and not any(o[s:end])
    struct.pack_into(f"<{len(code)}I", out, s, *code)
    struct.pack_into("<QQ", out, p + 32, end - off, end - off)
    struct.pack_into("<I", out, FMT, b(FMT, s)); struct.pack_into("<I", out, CMP_A, b(CMP_A, s2)); struct.pack_into("<I", out, CMP_B, b(CMP_B, s2))
    return bytes(out), s, end

if __name__ == "__main__":
    out, s, e = patch(open(sys.argv[1], "rb").read()); open(sys.argv[2], "wb").write(out)
    print("stub", hex(s), hex(e), hashlib.sha256(out).hexdigest())
