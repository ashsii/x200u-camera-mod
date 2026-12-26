import sys, zipfile, re, struct
z = zipfile.ZipFile(sys.argv[1]); rx = re.compile(sys.argv[2])
def uleb(b, o):
    r = s = 0
    while True:
        c = b[o]; o += 1
        r |= (c & 0x7f) << s
        if c < 0x80: return r, o
        s += 7
hits = {}
for i in z.infolist():
    if not re.fullmatch(r'classes\d*\.dex', i.filename): continue
    b = z.read(i); n, off = struct.unpack_from('<II', b, 0x38)
    for k in range(n):
        o, = struct.unpack_from('<I', b, off + 4*k); _, p = uleb(b, o)
        s = b[p:b.index(b'\0', p)].decode('utf-8', 'replace')
        if len(s) < 140 and rx.search(s): hits.setdefault(s, set()).add(i.filename)
for s in sorted(hits): print(','.join(sorted(hits[s])), '|', s)
