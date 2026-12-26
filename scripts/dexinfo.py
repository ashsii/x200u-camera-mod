import sys,zipfile,struct
z=zipfile.ZipFile(sys.argv[1]); want=sys.argv[2:]
for n in sorted(x for x in z.namelist() if x.endswith('.dex')):
    b=z.read(n); u=lambda o:struct.unpack_from('<I',b,o)[0]
    def s(k):
        o=u(u(0x3c)+4*k)
        while b[o]&0x80:o+=1
        return b[o+1:b.index(b'\0',o+1)].decode('utf-8','replace')
    cls={s(u(u(0x44)+4*u(u(0x64)+32*k))) for k in range(u(0x60))}
    print(n,b[4:7],'methods',u(0x58),'fields',u(0x50),'types',u(0x40),[w for w in want if f'L{w};' in cls])
