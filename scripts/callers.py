import sys,struct
from elftools.elf.elffile import ELFFile
f=ELFFile(open(sys.argv[1],'rb')); t=f.get_section_by_name('.text'); d=t.data(); a=t['sh_addr']; plt=int(sys.argv[2],16)
syms=sorted((s['st_value'],s.name) for s in f.get_section_by_name('.dynsym').iter_symbols() if s['st_info']['type']=='STT_FUNC' and s['st_value'])
import bisect; k=[s[0] for s in syms]
for i in range(0,len(d)-3,4):
    w=struct.unpack_from('<I',d,i)[0]
    if w>>26==0x25:
        o=w&0x3ffffff; o-= (1<<26) if o>>25 else 0
        if a+i+o*4==plt: j=bisect.bisect_right(k,a+i)-1; print(hex(a+i),syms[j][1][:140])
