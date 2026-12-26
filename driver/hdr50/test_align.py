# test_align.py <merged 50 MP .dng> ... : runs align.h on the PC. Makes a normal and a 4 stops darker, moved frame out of a real photo (with noise and 10-bit steps), merges them
# and compares with the photo. Prints the shifts found and the error in the bright pixels, with and without the alignment.
import ctypes, os, subprocess, sys, tempfile, time, numpy as np, tifffile
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); t = tempfile.mkdtemp(); c = os.path.join(t, 't.c'); dll = os.path.join(t, 't.dll')
open(c, 'w').write('''typedef unsigned long long u64; typedef unsigned int u32; typedef unsigned short u16; typedef int i32;
#define BLACK 1024
#define WHITE 16368
#include "align.h"
__declspec(dllexport) int go(u16 *p, const u16 *q, u32 w, i32 *out, int use) { struct shift o; for (u32 i = 0; i < sizeof o / 4; i++) ((i32 *)&o)[i] = 0; if (use) align(p, q, w, &o);
 u64 hn; i32 r = ratio(p, q, w, &o, &hn); blend(p, q, w, &o, r ? r : 16 << 12); for (int j = 0; j < TY; j++) for (int i = 0; i < TX; i++) { out[j * TX + i] = atx(&o, j) / 2; out[12 + j * TX + i] = aty(&o, i) / 2; } out[24] = o.vx; out[25] = o.vy; return r; }''')
subprocess.run([sys.executable, '-I', '-m', 'ziglang', 'cc', '-target', 'x86_64-windows-gnu', '-mcpu=x86_64_v3', '-O3', '-shared', '-I', here, '-o', dll, c], check=True); L = ctypes.CDLL(dll)
def load(f):
    with tifffile.TiffFile(f) as T: return max([s for p in T.pages for s in [p, *(p.pages or [])]], key=lambda p: p.imagewidth * p.imagelength).asarray().astype(np.float32) - 1024
def move(a, dx, dy, rot):                                     # even shifts per 64 x 64 block, rotation in degrees
    h, w = a.shape; y, x = np.mgrid[0:h:64, 0:w:64]; r = np.deg2rad(rot); sx = 2 * np.rint((dx - (y - h / 2) * r) / 2).astype(int); sy = 2 * np.rint((dy + (x - w / 2) * r) / 2).astype(int); o = np.empty_like(a)
    for j in range(y.shape[0]):
        for i in range(y.shape[1]):
            Y = np.clip(np.arange(j * 64, min(h, j * 64 + 64)) - sy[j, i], 0, h - 1); X = np.clip(np.arange(i * 64, min(w, i * 64 + 64)) - sx[j, i], 0, w - 1)
            Y += (Y ^ np.arange(j * 64, min(h, j * 64 + 64))) & 1; X += (X ^ np.arange(i * 64, min(w, i * 64 + 64))) & 1; o[j * 64:j * 64 + 64, i * 64:i * 64 + 64] = a[np.ix_(np.minimum(Y, h - 1), np.minimum(X, w - 1))]
    return o
def one(job):
    name, a, dx, dy, rot, gain = job; g = np.random.default_rng(1); a = a * gain; h, w = a.shape
    n = np.clip(np.rint(a + g.standard_normal(a.shape, np.float32) * np.sqrt(np.maximum(a, 0) * .3 + 1)) + 64, 0, 1023).astype(np.uint16)
    d = move(a, dx, dy, rot) / 16; d = np.clip(np.rint(d + g.standard_normal(a.shape, np.float32) * np.sqrt(np.maximum(d, 0) * .3 + .6)) + 64, 0, 1023).astype(np.uint16); res = []
    k = (a[8:] > 900) & (a[8:] < 14000)
    for use in (0, 1):
        p = n.copy(); out = np.zeros(26, np.int32); s = time.time(); r = L.go(p.ctypes.data_as(ctypes.c_void_p), d.ctypes.data_as(ctypes.c_void_p), w, out.ctypes.data_as(ctypes.c_void_p), use); s = time.time() - s
        e = np.abs(p[8:].astype(np.float32) - 1024 - a[8:])[k] / a[8:][k] if k.any() else np.zeros(1); res.append('ratio %.2f, mean error %.1f %%, %.2f %% of bright pixels off by > 30 %%' % (r / 4096, 100 * e.mean(), 100 * (e > .3).mean()))
    return f'{name} moved {dx:4d} {dy:4d}, turned {rot:.2f}, x{gain}: found x {(out[:12:4] * 2).tolist()} votes {out[24]}  y {(out[12:16] * 2).tolist()} votes {out[25]}, {s*1000:.0f} ms\n    without: {res[0]}\n    with:    {res[1]}'
F = {os.path.basename(f)[:-4]: load(f) for f in sys.argv[1:]}
jobs = [(n, a, *m) for n, a in F.items() for m in ((0, 0, 0, 1), (6, -14, 0, 1), (-40, 22, .1, 1), (12, 8, 0, 4), (8, 0, -.25, 1))]
with ThreadPoolExecutor(3) as x:
    for r in x.map(one, jobs): print(r, flush=True)
