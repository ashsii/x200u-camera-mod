# blacktab.py <tuned.bin>... : black level the tuning file sets per sensor mode and gain (front end tfe and OFE), in 14-bit codes R Gr Gb B, offset included. Needs scripts/tunemod.py
import struct, sys
files = sys.argv[1:]
for tuned in files:
    sys.argv = ['scripts/tunemod.py', tuned]; g = {'__file__': __file__.replace('blacktab', 'tunemod')}
    exec(open(g['__file__']).read().split("\nif __name__")[0], g); b, sec, N, mods = g['b'], g['sec'], g['N'], g['mods']
    ts, tz = sec[3]; T = {e[0]: (e[1], e[2]) for e in (struct.unpack_from('<4I', b, ts+k*16) for k in range(tz//16))}
    I = lambda i: struct.unpack_from(f'<{T[i][1]//4}I', b, sec[1][0]+T[i][0]); F = lambda i: struct.unpack_from(f'<{T[i][1]//4}f', b, sec[1][0]+T[i][0])
    def mode(n):
        o = []
        while n > 0: t, v, p = N[n]; o.append(f'{"sensor usecase f1 scene effect".split()[min((t & 0xffff)-1, 4)] if t & 0xffff else "x"}={t >> 16}'); n = p
        return ' '.join(o[::-1][:-1]) or 'default'
    def leaves(i, rng):                                    # nested regions: (start, end, n, child, n, data)
        w, f = I(i), F(i)
        for k in range(0, len(w) - 5, 6):
            r = rng + [(round(f[k], 2), round(f[k+1], 2))]
            if w[k+4] and T.get(w[k+5], (0, 0))[1] == 20: yield r, F(w[k+5])
            elif w[k+2]: yield from leaves(w[k+3], r)
    print('=====', tuned.replace('\\', '/').split('/')[-1]); seen = {}
    for n in ('demuxblklevel142_tfe_v2', 'demuxblklevel142_ofe_v2'):
        for o, (node, off, size) in mods(n):
            w = struct.unpack_from('<16I', b, sec[1][0]+off); key = tuple((r[3], tuple(v)) for r, v in leaves(w[15], [])); s = seen.setdefault((n, w[0], key), []); s.append(mode(node))
    for (n, en, key), m in seen.items():
        print(n[17:20], 'on ' if en else 'off', '|', ' ; '.join(m[:14]), f'(+{len(m)-14})' if len(m) > 14 else '')
        out = {}
        for r, v in key: out.setdefault(r, []).append(v)
        print('     ', '  '.join(f'g{r[0]:g}-{r[1]:g}: ' + '/'.join(f'{x+v[0][0]:.0f}' for x in v[0][1:]) + ('' if v[0][0] == 0 else f'({v[0][0]:.0f})') for r, v in out.items()))
