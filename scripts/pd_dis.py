import sys,hashlib
from elftools.elf.elffile import ELFFile
from capstone import *
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
for p in sys.argv[1:]:
    d=open(p,'rb').read(); e=ELFFile(open(p,'rb')); print('==',p,len(d),hashlib.sha256(d).hexdigest()[:16])
    for s in e.get_section_by_name('.dynsym').iter_symbols():
        if s['st_info']['type']!='STT_FUNC' or not s['st_value']: continue
        a,n=s['st_value'],s['st_size']; o=next(a-g['p_vaddr']+g['p_offset'] for g in e.iter_segments() if g['p_type']=='PT_LOAD' and g['p_vaddr']<=a<g['p_vaddr']+g['p_filesz'])
        print(s.name,hex(a),n)
        for q in md.disasm(d[o:o+min(n,140)],a): print('  ',hex(q.address),q.mnemonic,q.op_str)
