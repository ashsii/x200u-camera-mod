import re, sys
L = open(sys.argv[1], encoding='utf-8', errors='replace').read().split('\n')
cur = None; i = 0
def block(i):
    out = []; i += 1
    while i < len(L) and L[i].strip().startswith('['):
        out += L[i].strip().strip('[]').split(); i += 1
    return out
while i < len(L):
    m = re.search(r'device@1\.1/vendor_qti/(\d+) .*static information', L[i])
    if m: cur = m[1]; print(f'\n### camera {cur}')
    s = L[i]
    if cur:
        if 'Facing:' in s: print(s.strip())
        if re.search(r'android\.lens\.info\.availableFocalLengths \(', s) or re.search(r'android\.sensor\.info\.(activeArraySize|physicalSize|activeArraySizeMaximumResolution) \(', s): print(s.strip().split(' ')[0], block(i))
        if 'android.logicalMultiCamera.physicalIds (' in s: print('physical', block(i))
        if re.search(r'availableMinFrameDurations \(', s):
            v = block(i); seen = {}
            for k in range(0, len(v) - 3, 4):
                f, w, h, d = v[k:k+4]
                try: w, h, d = int(w), int(h), int(d)
                except ValueError: continue
                if h and w >= 1900 and 1.25 < w/h < 1.6: seen.setdefault(f, []).append(f'{w}x{h}@{1e9/d:.0f}' if d else f'{w}x{h}@?')
            for f in seen: print('  fmt', f, seen[f])
    i += 1
