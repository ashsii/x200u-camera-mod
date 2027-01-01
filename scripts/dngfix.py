"""Repairs DNG files that Lightroom shows black because BaselineExposure is -21474836 (front camera, 12-bit RAW, taken before the fix of 2027-01-01).
Sets the field to 0. Only these 4 bytes change, the picture data and all other fields stay. Files without the fault are left alone.
Usage: dngfix.py <dng or folder>...   corrects the files in place.   dngfix.py --check <dng or folder>...   only lists them."""
import os, struct, sys
def fault(f):                                            # offset of the field's value if it is broken, else None
    f.seek(0); h = f.read(8)
    if h[:4] != b'II*\0': return None
    o = struct.unpack('<I', h[4:])[0]; f.seek(o); n = struct.unpack('<H', f.read(2))[0]; d = f.read(12*n)
    for i in range(n):
        tag, typ, cnt, v = struct.unpack_from('<HHII', d, 12*i)
        if tag == 50730 and typ == 10 and cnt == 1: f.seek(v); return v if struct.unpack('<i', f.read(4))[0] == -2**31 else None
if __name__ == '__main__':
    a = sys.argv[1:]; check = '--check' in a; files = []
    for p in (x for x in a if x != '--check'): files += [os.path.join(r, x) for r, _, l in os.walk(p) for x in l if x.lower().endswith('.dng')] if os.path.isdir(p) else [p]
    bad = 0
    for p in files:
        with open(p, 'rb' if check else 'r+b') as f:
            v = fault(f)
            if v is None: continue
            bad += 1; print(('broken: ' if check else 'repaired: ') + p)
            if check: continue
            f.seek(v); f.write(struct.pack('<i', 0))
    print(f'{len(files)} files read, {bad} ' + ('broken' if check else 'repaired'))
