"""x200u-camera-mod: the engine picks the video pipeline from an exact {width, fps} table. 4:3 video is 4080 wide and misses
the 3840 entries, which gives a pipeline without a still output (photo while recording aborts the camera).
Look 4080 up as 3840. Usage: qsol_patcher.py <stock libvcf_configure.so> <out>"""
import hashlib, struct, sys
from pathlib import Path
b = bytearray(Path(sys.argv[1]).read_bytes()); assert hashlib.sha256(b).hexdigest().startswith('56415cd702d95a9d')
ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
segs = [struct.unpack_from('<IIQQQQQQ', b, ph + i*56) + (ph + i*56,) for i in range(n)]
x = next(s for s in segs if s[0] == 1 and s[1] & 1); d = x[2] - x[3]; end = x[3] + x[5]
nxt = min(s[2] for s in segs if s[0] == 1 and s[2] > x[2]); cave = (end + 15) & ~15
assert cave + 24 + d <= nxt and not any(b[end+d:cave+24+d]), 'no room after code'
assert cave // 0x1000 == (end - 1) // 0x1000 or all(s[3] >= cave + 24 for s in segs if s[0] == 1 and s[3] > x[3])
H = 0x6acf4; assert struct.unpack_from('<I', b, H + d)[0] == 0xB942BA8A   # ldr w10, [x20, #0x2b8]
br = lambda a, t: 0x14000000 | ((t - a) >> 2 & 0x3FFFFFF)
code = [0xB942BA8A, 0x713FC15F,          # ldr w10, [x20, #0x2b8]; cmp w10, #4080
        0x5281E00C, 0x1A8A018A,          # mov w12, #3840;         csel w10, w12, w10, eq
        br(cave + 16, H + 4)]
struct.pack_into('<5I', b, cave + d, *code); struct.pack_into('<I', b, H + d, br(H, cave))
struct.pack_into('<QQ', b, x[8] + 32, cave + 20 - x[3], cave + 20 - x[3])
Path(sys.argv[2]).write_bytes(b); print('ok', hex(cave))
