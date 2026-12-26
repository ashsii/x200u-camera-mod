"""x200u-camera-mod: 85 mm autofocus tuning tables have 39 entries, so the added modes 39/40 (plain_modes.py) crash the
driver or read past the table. Give them the entries of the DCG modes they were copied from (23 and 12).
Usage: pdaf_patcher.py <stock dir> <out dir>   (tuning_s5khp9sp_pdlib.so, tuning_s5khp9sp_vivohaf.so)"""
import hashlib, struct, sys
from pathlib import Path
JOBS = {'tuning_s5khp9sp_pdlib.so': ('9e39581947fe40d7', 0x4024, 0x71009C1F), 'tuning_s5khp9sp_vivohaf.so': ('943877da2b40ade2', 0x4030, 0x71009C1F)}
src, dst = map(Path, sys.argv[1:3]); dst.mkdir(parents=True, exist_ok=True)
for name, (sha, hook, _) in JOBS.items():
    b = bytearray((src/name).read_bytes()); assert hashlib.sha256(b).hexdigest()[:16] == sha, name
    assert struct.unpack_from('<I', b, hook)[0] == 0x71009C1F, 'cmp w0, #0x27'
    ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
    segs = [struct.unpack_from('<IIQQQQQQ', b, ph+i*56) + (ph+i*56,) for i in range(n)]
    x = next(s for s in segs if s[0] == 1 and s[1] & 1); off, va, fs = x[2], x[3], x[5]
    assert off == va, 'segment offset'; cave = (off + fs + 15) & ~15
    assert cave // 0x1000 == (off + fs - 1) // 0x1000 and not any(b[off+fs:cave+32]), 'no room after code'
    br = lambda a, t: 0x14000000 | ((t - a) >> 2 & 0x3FFFFFF)
    code = [0x71009C1F,               # cmp  w0, #39
            0x52800188,               # mov  w8, #12
            0x528002E9,               # mov  w9, #23
            0x1A880129,               # csel w9, w9, w8, eq
            0x1A893000,               # csel w0, w0, w9, lo
            0x71009C1F,               # cmp  w0, #39
            br(cave + 24, hook + 4)]
    struct.pack_into('<7I', b, cave, *code); struct.pack_into('<I', b, hook, br(hook, cave))
    new = cave + 28 - off; struct.pack_into('<QQ', b, x[8] + 32, new, new)
    (dst/name).write_bytes(b); print(name, 'ok', hex(cave))
