# mode_raw.py <module.bin> <mode> ... : every field of the output streams of these sensor modes (sensor_modes.py shows only type and size)
import struct, sys
b = open(sys.argv[1], 'rb').read(); u = lambda o: struct.unpack_from('<I', b, o)[0]; so = u(0xA0); sec = {k: (s, z) for k, s, z in (struct.unpack_from('<3I', b, so + i*12) for i in range(u(0xA4)))}
ts, tz = sec[3]; do = sec[1][0]; T = {i: (r, z) for i, r, z, c in (struct.unpack_from('<4I', b, ts + k*16) for k in range(tz // 16))}; r, z = T[35]
for m in map(int, sys.argv[2:]):
    o = do + r + m*0x1A0; n, sid = u(o + 0x1c), u(o + 0x20); sr, sz = T[sid]
    print('mode', m, 'header', ' '.join(f'{x:x}' for x in struct.unpack_from('<104I', b, o) if x)[:420])
    for k in range(sz // 84): print('   stream', k, [x for x in struct.unpack_from('<21I', b, do + sr + k*84)])
