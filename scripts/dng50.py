# dng50.py <file.dng> [out.png] : what is in a 50 MP DNG: size, levels in the file, value range, how many values are used, share of bright pixels; png = half-size picture with highlights compressed
import sys, numpy as np, tifffile
t = tifffile.TiffFile(sys.argv[1]); pages = [p for q in t.pages for p in [q, *(q.pages or [])]]; p = max(pages, key=lambda p: p.shape[0] * p.shape[1] if p.photometric == 32803 else 0); d = p.asarray()
tag = lambda n: next((q.tags[n].value for q in [p, *pages] if n in q.tags), None); b = tag('BlackLevel'); w = tag('WhiteLevel'); print(p.shape, 'black', b, 'white', w, 'ISO', tag(34855), 'baseline exposure', tag(50730))
first = d[0, :8].copy(); m = bool((first >> 14).any()); print('marker', [int(v >> 14) for v in first], 'range', int(d[8:].min()), int(d[8:].max()), 'values used', len(np.unique(d[8:, ::3])))
v = d[8:].astype(np.int32); print('pixels above 1023: %.2f %%, above 2000: %.3f %%, above 8000: %.3f %%, at 16368: %.4f %%' % tuple(100 * float((v > k).mean()) for k in (1023, 2000, 8000, 16367)))
if len(sys.argv) > 2:
    from PIL import Image
    k = 1024 if v.max() > 1023 else 64; s = 959.0; f = v[::1].astype(np.float32) - k; h = f.shape[0] // 4 * 4; f = f[:h]
    r = lambda y, x: sum(f[y + a::4, x + c::4][:h // 4] for a in (0, 2) for c in (0, 2)) / 4
    q = {'R': None}; cfa = p.tags['CFAPattern'].value if 'CFAPattern' in p.tags else bytes([1, 0, 2, 1]); cfa = list(cfa); ch = [np.zeros_like(r(0, 0)) for _ in range(3)]; n = [0] * 3
    for i, c in enumerate(cfa): ch[c] += r(i // 2, i % 2); n[c] += 1
    im = np.stack([ch[i] / n[i] for i in range(3)], -1); wb = [im[..., 1].mean() / max(im[..., i].mean(), 1) for i in range(3)]; im = np.clip(im * wb / s, 0, None); g = im * float(sys.argv[3]) if len(sys.argv) > 3 else im
    Image.fromarray((np.clip(g / (1 + g) * 1.15, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(sys.argv[2])
