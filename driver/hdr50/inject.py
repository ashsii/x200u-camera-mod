"""Compiles a C file and puts it into the free space behind the code of an arm64 library, then points one or more instructions at it.
Usage: inject.py <stock .so> <out .so> <sha256 start of the stock file> <C file> [name=address ...] hook:<address>:<function>[:keep|call] ...
name=address  address of a function in the library that the C code may call (its PLT entry) or of free memory for variables
hook ... keep the C function is called before the instruction at the address, with all registers kept. It gets x0 = pointer to the saved registers (x0 to x30, then sp)
hook ... call the instruction must be a bl, the C function is called in its place (same arguments, its return value is passed on). The old target is <function>_orig
"""
import hashlib, io, os, struct, subprocess, sys, tempfile
from elftools.elf.elffile import ELFFile
from keystone import Ks, KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
src, out, sha, cfile, *rest = sys.argv[1:]
b = bytearray(open(src, 'rb').read()); assert hashlib.sha256(b).hexdigest().startswith(sha) and len(sha) >= 16, 'not the stock file'
ks = Ks(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN); cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
P = [(ph + i*56, struct.unpack_from('<IIQQQQQ', b, ph + i*56)) for i in range(n)]
i, x = next((o, s) for o, s in P if s[0] == 1 and s[1] & 1); d = x[3] - x[2]; at = x[3] + x[5] + 63 & ~63
nxt = min(s[2] for o, s in P if s[0] == 1 and s[2] > x[2]); assert x[5] == x[6]
syms = dict(a.split('=') for a in rest if '=' in a); hooks = [a.split(':')[1:] for a in rest if a.startswith('hook:')]
tramp = ''
for k, (addr, fn, how) in enumerate(hooks):
    addr = int(addr, 16); w = next(cs.disasm(bytes(b[addr-d:addr-d+4]), addr)); print('hook', hex(addr), w.mnemonic, w.op_str, '->', fn)
    if how == 'call': assert w.mnemonic == 'bl'; syms[fn + '_orig'] = w.op_str.strip('#'); continue
    assert not w.mnemonic.startswith(('b', 'cb', 'tb', 'adr', 'ret')) and 'sp' not in w.op_str.split(',')[0], 'cannot move this instruction'
    ins = w.op_str
    tramp += f'''.global tramp{k}\n.type tramp{k},%function\ntramp{k}:
 sub sp, sp, #768
''' + ''.join(f' stp x{r}, x{r+1}, [sp, #{r*8}]\n' for r in range(0, 30, 2)) + ' str x30, [sp, #240]\n add x9, sp, #768\n str x9, [sp, #248]\n mrs x9, nzcv\n str x9, [sp, #736]\n' + \
    ''.join(f' stp q{r}, q{r+1}, [sp, #{256 + j*32}]\n' for j, r in enumerate([0, 2, 4, 6, 16, 18, 20, 22, 24, 26, 28, 30])) + f' mov x0, sp\n bl {fn}\n ldr x9, [sp, #736]\n msr nzcv, x9\n' + \
    ''.join(f' ldp q{r}, q{r+1}, [sp, #{256 + j*32}]\n' for j, r in enumerate([0, 2, 4, 6, 16, 18, 20, 22, 24, 26, 28, 30])) + ''.join(f' ldp x{r}, x{r+1}, [sp, #{r*8}]\n' for r in range(0, 30, 2)) + \
    f' ldr x30, [sp, #240]\n add sp, sp, #768\n {w.mnemonic} {ins}\n b back{k}\n'
    syms[f'back{k}'] = hex(addr + 4)
with tempfile.TemporaryDirectory() as t:
    j = lambda f: os.path.join(t, f)
    open(j('t.S'), 'w').write('.text\n' + tramp + '\n')
    open(j('l.ld'), 'w').write(''.join(f'{k} = {v};\n' for k, v in syms.items()) + 'SECTIONS { . = %#x; .text : { KEEP(*(.text*)) KEEP(*(.rodata*)) } /DISCARD/ : { *(.eh_frame*) *(.comment*) *(.note*) *(.ARM*) } }' % at)
    r = subprocess.run([sys.executable, '-I', '-m', 'ziglang', 'cc', '-target', 'aarch64-freestanding-none', '-mcpu=generic+v8a', '-O3', '-ffreestanding', '-fno-stack-protector', '-ffixed-x18', '-fno-builtin', '-fno-sanitize=all', '-fomit-frame-pointer',
        '-fno-unwind-tables', '-fno-asynchronous-unwind-tables', '-fno-PIE', '-no-pie', '-nostdlib', '-static', '-Wall', '-o', j('o.elf'), '-Wl,-T,' + j('l.ld'), '-Wl,-e,0', '-Wl,--no-gc-sections', cfile, j('t.S')], capture_output=True, text=True)
    print(r.stderr[-3000:]) if r.stderr else None; assert r.returncode == 0
    e = ELFFile(io.BytesIO(open(j('o.elf'), 'rb').read()))
    bad = [s.name for s in e.iter_sections() if s['sh_flags'] & 2 and s.name != '.text' and s['sh_size']]; assert not bad, f'variables or relocations are not possible: {bad}'
    tx = e.get_section_by_name('.text'); code = tx.data(); assert tx['sh_addr'] == at
    sy = {s.name: s['st_value'] for s in e.get_section_by_name('.symtab').iter_symbols()}
o = at - d; end = at + len(code)
assert o + len(code) <= nxt and not any(b[o:o+len(code)]), f'no room for {len(code)} bytes at {at:#x}, next {nxt:#x}'
b[o:o+len(code)] = code
for k, (addr, fn, how) in enumerate(hooks):
    a = int(addr, 16); t = sy[fn] if how == 'call' else sy[f'tramp{k}']; b[a-d:a-d+4] = bytes(ks.asm(f'{"bl" if how == "call" else "b"} {t:#x}', a)[0])
struct.pack_into('<QQ', b, i + 32, end - x[3], end - x[3]); open(out, 'wb').write(b)
print('code', hex(at), len(code), 'of', nxt - o, 'bytes free', '->', out, hashlib.sha256(b).hexdigest()[:16])
