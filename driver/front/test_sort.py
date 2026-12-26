"""Builds test_sort.c for the phone, runs it there on a real front frame (a quad Bayer 50 MP DNG) and on a picture with known colours, checks the results.
Usage, from the project folder: test_sort.py <quad dng> <sharp picture.jpg> <out folder> (needs ziglang, numpy, tifffile, imagecodecs, pillow)"""
import os, subprocess, sys
import numpy as np, tifffile
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
W, H = 8160, 6144; D = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(D, '../../../rawr-x200u/.rawr-tools/platform-tools/adb.exe'); T = '/data/local/tmp/x200u_sort'; dng, jpg, out = sys.argv[1:]
def run(*a): r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr; return r.stdout + r.stderr
exe = os.path.join(out, 'test_sort'); o = run(sys.executable, '-I', '-m', 'ziglang', 'cc', '-target', 'aarch64-linux-musl', '-mcpu=generic+v8a', '-O3', '-static', '-fno-builtin', '-fno-sanitize=all', '-Wall', '-o', exe, os.path.join(D, 'test_sort.c')); print(o)
def mosaic(rgb, quad):                                          # G R / B G, or the same in 2x2 groups
    n = 2 if quad else 1; y, x = np.ogrid[:H, :W]; r, c = y // n & 1, x // n & 1; return np.where(r == c, rgb[..., 1], np.where(r == 0, rgb[..., 0], rgb[..., 2]))
real = tifffile.TiffFile(dng).pages[0].asarray().astype(np.uint16); assert real.shape == (H, W)
im = Image.open(jpg).convert('RGB'); im = im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im; rgb = (np.asarray(im).astype(np.float32) / 255) ** 2.2 * 900 + 64; rng = np.random.default_rng(1)
frames = {'real': real, 'known': np.clip(np.rint(mosaic(rgb, True) + rng.normal(0, 1, (H, W))), 0, 1023).astype(np.uint16)}
run(A, 'shell', f'mkdir -p {T}'); run(A, 'push', exe, T + '/t'); res = {}
for n, q in frames.items():
    q.tofile(os.path.join(out, 'q.bin')); run(A, 'push', os.path.join(out, 'q.bin'), T + '/q'); print(n, run(A, 'shell', f'cd {T}; chmod 755 t; ./t q s h'))
    for k in 'sh': run(A, 'pull', f'{T}/{k}', os.path.join(out, k))
    s = np.fromfile(os.path.join(out, 's'), np.uint16).reshape(H, W); h = np.fromfile(os.path.join(out, 'h'), np.uint16).reshape(H // 2, W // 2); res[n] = s
    ref = q.reshape(H // 2, 2, W // 2, 2).astype(np.uint32).sum((1, 3)) * 4; print(n, 'sum right:', bool((ref == h).all()), 'range', h.min(), h.max(), 'sorted range', s.min(), s.max())
    m = lambda a: [round(float(a[i::2, j::2].mean()), 2) for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))]; print(n, 'mean per colour G R B G: sorted', m(s), 'sum/16', [round(v / 16, 2) for v in m(h)])
    np.save(os.path.join(out, n + '.npy'), s)
run(A, 'shell', f'rm -rf {T}')
truth = mosaic(rgb, False); q = frames['known'].astype(np.float32); sw = q.reshape(H // 4, 4, W // 4, 4).copy()                                    # sw: only swap pixels within each cell, for comparison
for (a, b), (c, d) in (((0, 1), (0, 2)), ((3, 1), (3, 2)), ((1, 0), (2, 0)), ((1, 3), (2, 3)), ((1, 2), (2, 1))): t = sw[:, a, :, b].copy(); sw[:, a, :, b] = sw[:, c, :, d]; sw[:, c, :, d] = t
ps = lambda a: round(float(10 * np.log10(959 ** 2 / ((a - truth) ** 2)[8:-8, 8:-8].mean())), 2)
print('error against the known picture (PSNR, dB): sorted', ps(res['known']), 'swapped pixels only', ps(sw.reshape(H, W)), 'not sorted', ps(q))
