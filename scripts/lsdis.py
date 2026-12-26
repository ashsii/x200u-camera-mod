# lsdis.py <so> <start> <end> : plain arm64 listing of an address range (addresses as in the file's code segment)
import sys
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
d = open(sys.argv[1], 'rb').read(); a, z = int(sys.argv[2], 16), int(sys.argv[3], 16)
s = next(s for s in ELFFile(open(sys.argv[1], 'rb')).iter_segments() if s['p_type'] == 'PT_LOAD' and s['p_flags'] & 1); o = s['p_vaddr'] - s['p_offset']; z = min(z, s['p_vaddr'] + s['p_filesz'])
cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM); cs.skipdata = True
for w in cs.disasm(d[a-o:z-o], a): print(f'{w.address:#x} {w.mnemonic} {w.op_str}')
