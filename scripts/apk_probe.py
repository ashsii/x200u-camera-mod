import sys, zipfile, re, struct
z = zipfile.ZipFile(sys.argv[1])
dex = [i for i in z.infolist() if re.fullmatch(r'classes\d*\.dex', i.filename)]
print('entries', len(z.infolist()), 'dex', len(dex), 'dexMB', round(sum(i.file_size for i in dex)/1e6, 1))
classes = set(); strings = set()
def uleb(b, o):
    r = s = 0
    while True:
        c = b[o]; o += 1
        r |= (c & 0x7f) << s
        if c < 0x80: return r, o
        s += 7
for i in dex:
    b = z.read(i)
    n, off = struct.unpack_from('<II', b, 0x38)
    s = []
    for k in range(n):
        o, = struct.unpack_from('<I', b, off + 4*k)
        _, p = uleb(b, o)
        s.append(b[p:b.index(b'\0', p)].decode('utf-8', 'replace'))
    strings.update(s)
    tn, toff = struct.unpack_from('<II', b, 0x40)
    t = [struct.unpack_from('<I', b, toff + 4*k)[0] for k in range(tn)]
    cn, coff = struct.unpack_from('<II', b, 0x60)
    for k in range(cn):
        classes.add(s[t[struct.unpack_from('<I', b, coff + 32*k)[0]]])
app = [c for c in classes if c.startswith(('Lcom/android/camera', 'Lcom/vivo', 'Lvivo'))]
short = [c for c in classes if re.search(r'/[a-zA-Z]{1,2}\d?(\$\w+)?;$', c)]
print('classes', len(classes), 'camera/vivo-named', len(app), 'short-named', len(short))
def show(title, rx, n=40, src=strings):
    m = sorted(x for x in src if len(x) < 90 and re.search(rx, x))
    print(f'\n== {title}: {len(m)}'); print('\n'.join(m[:n]))
show('feature/config classes', r'(?i)(feature|config|ability|support)[A-Za-z]*;$', 45, app)
show('system property switches', r'^(persist|ro|debug|vendor|sys)\.[\w.]*(cam|video|log|raw|photo)[\w.]*$', 60)
show('integrity checks', r'(?i)(checkSign|verifySign|signatureCheck|apkSign|tamper|integrity|isRooted|SHA-?256withRSA)', 30)
show('support flags', r'(?i)^(is|feature_|support_?)\w*(log|raw|4k120|8k|bitrate|10bit|openGate)\w*$', 60)
