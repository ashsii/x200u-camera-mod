# dynsyms.py <so> : <so>.syms from the exported names, for libraries without a mini debug section (used by sdis.py)
import sys
from elftools.elf.elffile import ELFFile
f=ELFFile(open(sys.argv[1],'rb')); s={(x['st_value'],x['st_size'],x.name) for x in f.get_section_by_name('.dynsym').iter_symbols() if x['st_info']['type']=='STT_FUNC' and x['st_value']}
open(sys.argv[1]+'.syms','w',newline='\n').write('\n'.join(f'{a:x} {z} {n}' for a,z,n in sorted(s))); print(len(s))
