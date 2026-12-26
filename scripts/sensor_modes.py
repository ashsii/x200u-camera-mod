"""List sensor modes with their link bit depth from QTI sensormodule .bin files."""
import struct, sys
DT = {0x2a: 'RAW8', 0x2b: 'RAW10', 0x2c: 'RAW12', 0x2d: 'RAW14', 0x2e: 'RAW16', 0x30: 'PD/user0', 0x31: 'user1', 0x32: 'user2', 0x33: 'user3', 0x34: 'user4', 0x35: 'user5', 0x36: 'user6'}
u = lambda b, o: struct.unpack_from('<I', b, o)[0]
for p in sys.argv[1:]:
    b = open(p, 'rb').read(); so = u(b, 0xA0); sec = {k: (s, z) for k, s, z in (struct.unpack_from('<3I', b, so + i*12) for i in range(u(b, 0xA4)))}
    ts, tz = sec[3]; do = sec[1][0]; T = {i: (r, z) for i, r, z, c in (struct.unpack_from('<4I', b, ts + k*16) for k in range(tz // 16))}
    r, z = T[35]; print('\n###', p.replace('\\', '/').split('_', 1)[1], 'modes', z // 0x1A0, 'rem', z % 0x1A0)
    for m in range(z // 0x1A0):
        o = do + r + m*0x1A0; n, sid = u(b, o + 0x1c), u(b, o + 0x20); fps = struct.unpack_from('<d', b, o + 0x48)[0]
        sr, sz = T.get(sid, (0, 0)); st = []
        for k in range(sz // 84):
            w = struct.unpack_from('<21I', b, do + sr + k*84)
            dt = next((x for x in w[:4] if x in DT), None); st.append((DT.get(dt, '?'), w[5], w[6]) if dt else w[:10])
        print(m, f'{fps:.1f}fps', 'n', n, st)
