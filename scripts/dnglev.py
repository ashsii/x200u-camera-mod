"""One line per DNG: size, levels, ISO, BaselineExposure (must be a few stops at most, see dngfix.py) and the range of the picture data. Usage: dnglev.py <dng>... (needs numpy)"""
import os, struct, sys, numpy as np
for p in sys.argv[1:]:
    b = open(p, 'rb').read(); o = struct.unpack_from('<I', b, 4)[0]; d = {}
    for i in range(struct.unpack_from('<H', b, o)[0]): t, ty, n, v = struct.unpack_from('<HHII', b, o + 2 + 12*i); d[t] = (ty, n, v)
    w, h = d[256][2], d[257][2]; r = lambda t, f='<ii': (lambda x: x[0]/x[1])(struct.unpack_from(f, b, d[t][2])); off = struct.unpack_from('<I', b, d[273][2])[0] if d[273][1] > 1 else d[273][2]
    a = np.frombuffer(b, np.uint16, w*h, off)[::7]; be = r(50730)
    print(f"{os.path.basename(p)}: {w}x{h} black {r(50714, '<II'):.1f} white {d[50717][2]} ISO {d[34855][2]} BaselineExposure {be:.2f}{' <<< BROKEN' if abs(be) > 20 else ''}, data {a.min()} to {a.max()}, median {np.median(a):.0f}, multiples of 4: {np.mean(a % 4 == 0):.2f}")
