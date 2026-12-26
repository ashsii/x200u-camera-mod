# plt.py <so> <name regex> : address of the PLT entry of each imported function
import sys, re, bisect
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
e = ELFFile(open(sys.argv[1], 'rb')); ds = e.get_section_by_name('.dynsym'); pl = e.get_section_by_name('.plt')
got = {r['r_offset']: ds.get_symbol(r['r_info_sym']).name for r in e.get_section_by_name('.rela.plt').iter_relocations()}
cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM); pg = st = 0; last = ''
for w in cs.disasm(pl.data(), pl['sh_addr']):
    if w.mnemonic == 'adrp': pg = int(w.op_str.split('#')[1], 16); st = w.address - 4 if last == 'bti' else w.address
    if w.mnemonic == 'ldr':
        o = int(w.op_str.split('#')[1].rstrip(']'), 16) if '#' in w.op_str else 0; g = got.get(pg + o)
        if g and re.search(sys.argv[2], g): print(hex(st), g)
    last = w.mnemonic
