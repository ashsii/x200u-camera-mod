"""x200u-camera-mod: the engine picks the video pipeline from an exact {width, fps} table. 4:3 video is 4032 wide and misses
the 3840 entries, which gives a pipeline without a still output (photo while recording aborts the camera).
Look 4032 up as 3840. The entry also names a mode 0 to 7 = Qualcomm's own functions (bit 2 exposure, bit 1 lens alignment QSAT, bit 0 face
detection). QSAT (LOG off, 50 and 60 fps) warps the 14 and 85 mm picture onto the 35 mm one, which scales it (1.001 and 1.016). For 4032 wide video
bit 1 is cleared: the lenses are then lined up by vivo's VivoSAT, as at 30 fps, and the picture stays 1:1. The other two bits are kept.
Without QSAT the image processor has no output for a photo while recording (port 9): the request is lost and the service aborts after 4 s. At 24 to
30 fps (scene 0x401) a software step copies the video picture instead. fitCameraSceneMode gives Pro video (UI mode 51) scene 0x1300 at 50 and 60 fps:
4032 wide video on the combined rear camera (camera 2, LOG off) gets 0x401 there too. LOG (one lens), 1080p and the front camera are unchanged.
Also: Pro photo always gets the stream map of the rear cameras (scene 0x600), so a front session has no sensor stream at all.
With the front camera take the same branch as vivo's front photo mode (scene 0x100). Usage: qsol_patcher.py <stock libvcf_configure.so> <out>"""
import hashlib, struct, sys
from pathlib import Path
b = bytearray(Path(sys.argv[1]).read_bytes()); assert hashlib.sha256(b).hexdigest().startswith('56415cd702d95a9d')
ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
segs = [struct.unpack_from('<IIQQQQQQ', b, ph + i*56) + (ph + i*56,) for i in range(n)]
x = next(s for s in segs if s[0] == 1 and s[1] & 1); d = x[2] - x[3]; end = x[3] + x[5]
nxt = min(s[2] for s in segs if s[0] == 1 and s[2] > x[2]); cave = (end + 15) & ~15
SIZE = 84; assert cave + SIZE + d <= nxt and not any(b[end+d:cave+SIZE+d]), 'no room after code'
assert cave // 0x1000 == (end - 1) // 0x1000 or all(s[3] >= cave + SIZE for s in segs if s[0] == 1 and s[3] > x[3])
H = 0x6acf4; assert struct.unpack_from('<I', b, H + d)[0] == 0xB942BA8A   # ldr w10, [x20, #0x2b8]
br = lambda a, t: 0x14000000 | ((t - a) >> 2 & 0x3FFFFFF)
code = [0xB942BA8A, 0x713F015F,          # ldr w10, [x20, #0x2b8]; cmp w10, #4032
        0x5281E00C, 0x1A8A018A,          # mov w12, #3840;         csel w10, w12, w10, eq
        br(cave + 16, H + 4)]
struct.pack_into('<5I', b, cave + d, *code); struct.pack_into('<I', b, H + d, br(H, cave))
M = 0x6ad24; assert struct.unpack_from('<2I', b, M + d) == (0xB9400908, 0x7100001F)      # ldr w8, [x8, #8]; cmp w0, #0
code = [0xB9400908, 0xB942BA89, 0x713F013F,                                            # ldr w8, [x8, #8]; ldr w9, [x20, #0x2b8]; cmp w9, #4032
        0x121E790A, 0x1A880148, br(cave + 40, M + 4)]                                  # and w10, w8, #~2; csel w8, w10, w8, eq
struct.pack_into('<6I', b, cave + 20 + d, *code); struct.pack_into('<I', b, M + d, br(M, cave + 20))
C = 0x641fc; assert struct.unpack_from('<3I', b, C + d)[:2] == (0x52808028, 0x52826009)    # mov w8, #0x401; mov w9, #0x1300 (the flags are used later)
code = [0xB942BA6B, 0xB9414269, 0x513F016B, 0x51000929, 0x2A09016B,                     # w11 = (width - 4032) | (camera - 2)
        0x52826009, 0x3500004B, 0x52808029, br(cave + 76, C + 8)]                      # mov w9, #0x1300; cbnz w11, +8; mov w9, #0x401
struct.pack_into('<9I', b, cave + 44 + d, *code); struct.pack_into('<I', b, C + 4 + d, br(C + 4, cave + 44))
# fitCameraSceneMode: w9 = facing (0 front). The next word, 0x640ec (cinc w8, w8, ne), is shared with another branch; the flags are "equal" here
P = 0x640e0; assert struct.unpack_from('<4I', b, P + d) == (0x39462268, 0x7100011F, 0x5280C008, 0x1A880508)
struct.pack_into('<3I', b, P + d, 0x34000009 | (0x650d0 - P) >> 2 << 5,   # cbz w9, front
                 0x39462268, 0x11180108)                                  # ldrb w8, [x19, #0x188]; add w8, w8, #0x600
struct.pack_into('<QQ', b, x[8] + 32, cave + 80 - x[3], cave + 80 - x[3])
Path(sys.argv[2]).write_bytes(b); print('ok', hex(cave))
