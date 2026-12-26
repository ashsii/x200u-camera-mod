# tunemod.py <tuned.bin> <module name>... : every version of an image processing module in a CamX tuning file: tree path (type, value; type 0 = sensor mode, 1 use case, 2-3 features, 4 scene), data offset, size and first words
import re, struct, sys
av = sys.argv[1:]; sys.argv = ['x', av[0]]; exec(open(__file__.replace('tunemod', 'tunetree')).read().split('if __name__')[0])
def mods(name):
    a, z = sec[0]
    for m in re.finditer(re.escape(name.encode()) + rb'\0', b[a:a+z]):
        o = a + m.start()
        if b[o-1] == 0 or not chr(b[o-1]).isalnum(): yield o, struct.unpack_from('<3I', b, o + 40)          # node, data offset, size
if __name__ == '__main__':
    for n in av[1:]:
        print('##', n)
        for o, (node, off, size) in mods(n):
            print(hex(o), 'node', node, [f'{"sensor usecase f1 f2 scene effect".split()[t]}={v}' for t, v in path(node)] if node in N else '?', 'data', hex(sec[1][0]+off), size, [hex(x) for x in struct.unpack_from(f'<{min(size, 160)//4}I', b, sec[1][0]+off)])
