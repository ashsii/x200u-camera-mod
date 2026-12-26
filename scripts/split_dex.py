import sys, zipfile
src, outdir = sys.argv[1:3]
z = zipfile.ZipFile(src)
need = {b'Lcom/android/camera/utils/SizeUtil;': 'size', b'Lcom/android/camera/setting/SettingCameraCharacteristicsManager;': 'chars'}
import struct
for i in z.infolist():
    if not i.filename.endswith('.dex') or '/' in i.filename: continue
    b = z.read(i)
    def u32(o): return struct.unpack_from('<I', b, o)[0]
    def s(k):
        o = u32(u32(0x3c) + 4*k)
        while b[o] & 0x80: o += 1
        o += 1; return b[o:b.index(b'\0', o)]
    for k in range(u32(0x60)):
        d = s(u32(u32(0x44) + 4*u32(u32(0x64) + 32*k)))
        if d in need: print(need[d], i.filename)
    with zipfile.ZipFile(f'{outdir}/{i.filename}.apk', 'w') as o:
        o.writestr('classes.dex', b); o.writestr('AndroidManifest.xml', z.read('AndroidManifest.xml'))
