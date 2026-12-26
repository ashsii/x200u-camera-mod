# syms.py <so> : address, size and name of every exported function
import sys
from elftools.elf.elffile import ELFFile
e=ELFFile(open(sys.argv[1],'rb'))
for s in sorted(e.get_section_by_name('.dynsym').iter_symbols(),key=lambda s:s['st_value']):
    if s['st_value'] and s['st_info']['type']=='STT_FUNC': print(hex(s['st_value']),s['st_size'],s.name)
