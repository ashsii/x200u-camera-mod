import re, sys
L = open(sys.argv[1], encoding='utf-8', errors='replace').read().split('\n'); cur = None
for i, s in enumerate(L):
    m = re.search(r'device@1\.1/(\w+)/(\d+) .*static information', s)
    if m: cur = m[1] + '/' + m[2]
    if 'SensorModeTable (' in s and cur in ('vendor_qti/1', 'vendor_qti/3', 'vendor_qti/4', 'vendor_qti/5'):
        v = []; j = i + 1
        while L[j].strip().startswith('['): v += map(int, L[j].strip().strip('[]').split()); j += 1
        n, k = v[:2]; r = [tuple(v[2+a*k:2+a*k+3]) for a in range(n)]
        print(cur, n, 'modes; 4:3 modes:', sorted({x for x in r if x[1] and abs(x[0]/x[1]-4/3) < .02}, key=lambda x: (x[2], x[0])))
        print('   60 fps+:', sorted({x for x in r if x[2] >= 59}, key=lambda x: (x[2], x[0])))
