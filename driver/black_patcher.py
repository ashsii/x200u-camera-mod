"""x200u-camera-mod: black level for the added 14-bit modes in Pro photo.
vivo's tuning files (com.qti.tuned.*.bin) say per sensor mode and gain which black level the image processor subtracts. The added modes
have no entry there, so they got the default, made for 10-bit readouts: at ISO 12800 up to 1037 on 14 mm and 1029 on 35 mm. The 14-bit modes sit
at 1024 at every gain, so dark pictures lost up to 13 codes in every colour: blue and red went to zero, green stayed.
This adds mode nodes with nothing but the two black level tables (front end and OFE). All other tuning still comes from the default, and no
existing entry changes. The tables are copies of the default ones with new values: 1024 at low gain, 1027 from gain 120 on. Exactly 1024
leaves clipped noise that white balance turns purple; vivo's 10-bit tables sit above the real black level for the same reason. 1027 was chosen by
comparing with High Resolution (10-bit) at fixed and automatic white balance, and one code more or less per colour where that came closer.
File: header, then the sections 0 records (60 bytes), 3 table of data objects (16), 2 mode tree (24), 1 data; CRC32 at the end.
Usage: black_patcher.py <stock dir> <out dir>"""
import hashlib, struct, sys, zlib
from pathlib import Path
# input (stock), added modes, correction of the black level per colour (R Gr Gb B) at high gain
JOBS = {'com.qti.tuned.pd2454_imx06c_wide.bin': ('5b838c10dda76182', (31, 32), (1, 0, 0, 0)), 'com.qti.tuned.pd2454_imx06c.bin': ('0a2e433edc0d067b', (25, 26), (0, 0, 0, -1))}
MODULES = {b'demuxblklevel142_tfe_v2': 11, b'demuxblklevel142_ofe_v2': 17}      # module group (leaf) that holds the module
def level(gain): return 1024 if gain < 45 else 1025 if gain < 75 else 1026 if gain < 115 else 1027
REC, U = '<I32s6I', '<I'

def sections(b): return {k: (s, z) for k, s, z in (struct.unpack_from('<3I', b, struct.unpack_from(U, b, 0xA0)[0] + i*12) for i in range(struct.unpack_from(U, b, 0xA4)[0]))}

def build(name, b):
    sha, modes, fix = JOBS[name]; assert hashlib.sha256(b).hexdigest()[:16] == sha, name + ': unexpected input'
    assert zlib.crc32(b[:-4]) == struct.unpack_from(U, b, len(b)-4)[0] and struct.unpack_from(U, b, 0x1C)[0] == len(b) - 4
    sec = sections(b); order = [0, 3, 2, 1]; assert sorted(sec, key=lambda k: sec[k][0]) == order
    S = {k: bytearray(b[s:s+z]) for k, (s, z) in sec.items()}; head = bytearray(b[:sec[0][0]]); assert sum(map(len, S.values())) + len(head) + 4 == len(b)
    R = [struct.unpack_from(REC, S[0], k) for k in range(0, len(S[0]), 60)]; T = [struct.unpack_from('<4I', S[3], k) for k in range(0, len(S[3]), 16)]
    assert all(t[0] == i + 1 for i, t in enumerate(T)) and all(r[0] <= len(R) for r in R);   # column 4 of T: first object with the same data
    nodes = (len(S[2]) - 56)//24; assert struct.unpack_from('<6i', S[2], 56 + 24*(nodes-1))[0] == nodes
    tree = [struct.unpack_from('<6i', S[2], 56 + 24*i) for i in range(nodes)]; assert not any(n[3] == 0 and n[1] >> 16 in modes and n[1] & 0xFFFF == 1 for n in tree)
    words = lambda i: list(struct.unpack_from(f'<{T[i-1][2]//4}I', S[1], T[i-1][1])); values = []
    def add(data):                                                              # new data object, returns its id
        i = len(T) + 1; T.append((i, len(S[1]), len(data), i)); S[3].extend(struct.pack('<4I', *T[-1])); S[1].extend(data); return i
    def raw(i): return bytes(S[1][T[i-1][1]:T[i-1][1] + T[i-1][2]])
    def regions(i, depth, gain):                                                # copy of a trigger table: rows of start, end, count, next table, count, values
        w = words(i); assert len(w) % 6 == 0
        for k in range(0, len(w), 6):
            lo, hi = struct.unpack('<2f', struct.pack('<2I', *w[k:k+2])); g = lo if depth == 4 else gain
            w[k+3] = regions(w[k+3], depth + 1, g) if w[k+2] else add(raw(w[k+3]))
            if w[k+4]:
                v = struct.unpack('<5f', raw(w[k+5])); assert depth == 5 and abs(v[0] - 480) < .01 and all(540 < x < 562 for x in v[1:]), v
                n = [level(g) + (x if level(g) == 1027 else 0) for x in fix]; values.append((g, *n)); w[k+5] = add(struct.pack('<5f', 480, *[x - 480 for x in n]))
            else: w[k+5] = add(raw(w[k+5]))
        return add(struct.pack(f'<{len(w)}I', *w))
    next_rec = max(r[0] for r in R) + 1
    for m in modes:
        top = nodes + 1
        for v in range(21): nodes += 1; S[2].extend(struct.pack('<6i', nodes, m << 16 | 1, v, top if v else 0, -1, 0))   # the mode, then its 20 module groups
        for mod, group in MODULES.items():
            r, = [r for r in R if r[1].split(b'\0')[0] == mod and r[4] == group]; assert r[6] == 64
            w = list(struct.unpack_from('<16I', S[1], r[5])); assert w[0] == 1 and w[14] == 1
            w[5], w[7] = add(raw(w[5])), add(raw(w[7])); w[15] = regions(w[15], 1, 0)
            S[0].extend(struct.pack(REC, next_rec, r[1], r[2], r[3], top + group, len(S[1]), 64, next_rec)); S[1].extend(struct.pack('<16I', *w)); next_rec += 1
    at = len(head); tab = struct.unpack_from(U, head, 0xA0)[0]
    for k in order:
        i = next(i for i in range(len(sec)) if struct.unpack_from(U, head, tab + i*12)[0] == k); struct.pack_into('<3I', head, tab + i*12, k, at, len(S[k])); at += len(S[k])
    struct.pack_into(U, head, 0x1C, at); out = bytes(head) + b''.join(bytes(S[k]) for k in order)
    out += struct.pack(U, zlib.crc32(out)); n = sections(out)
    assert all(out[n[k][0]:n[k][0] + sec[k][1]] == b[sec[k][0]:sec[k][0] + sec[k][1]] for k in sec), 'old content changed'      # every old section is still there, unchanged, as the start of the new one
    return out, sorted(set(values))

if __name__ == '__main__':
    src, dst = map(Path, sys.argv[1:3]); dst.mkdir(parents=True, exist_ok=True)
    for name in JOBS:
        b = (src/name).read_bytes(); out, v = build(name, b); (dst/name).write_bytes(out); print(name, len(b), '->', len(out), hashlib.sha256(out).hexdigest()[:16], 'gain: black', v)
