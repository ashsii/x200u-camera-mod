# every code reference (adr, or adrp+add) to given strings
import sys,re,numpy as np
from elftools.elf.elffile import ELFFile
p=sys.argv[1]; d=open(p,'rb').read(); e=ELFFile(open(p,'rb'))
S=[s for s in e.iter_segments() if s['p_type']=='PT_LOAD']
o2v=lambda o: next(o-s['p_offset']+s['p_vaddr'] for s in S if s['p_offset']<=o<s['p_offset']+s['p_filesz'])
W={o2v(m.start()+1):t for t in sys.argv[2:] for m in re.finditer(b'\0'+re.escape(t.encode())+b'\0',d)}
for s in S:
    if not s['p_flags']&1: continue
    a=np.frombuffer(d[s['p_offset']:s['p_offset']+s['p_filesz']//4*4],dtype='<u4').astype(np.int64); pc=s['p_vaddr']+4*np.arange(len(a))
    imm=((a>>5&0x7ffff)<<2|(a>>29&3)); imm=np.where(imm>>20,imm-(1<<21),imm)
    for i in np.nonzero((a&0x9f000000)==0x10000000)[0]:
        t=int(pc[i]+imm[i])
        if t in W: print(W[t],hex(pc[i]),'adr')
    for i in np.nonzero((a&0x9f000000)==0x90000000)[0]:
        g=int((pc[i]&~0xfff)+(imm[i]<<12)); r=int(a[i])&31
        for j in range(i+1,min(i+10,len(a))):
            x=int(a[j])
            if x&0xffc00000==0x91000000 and (x>>5&31)==r:
                if g+(x>>10&0xfff) in W: print(W[g+(x>>10&0xfff)],hex(pc[j]),'adrp')
                break
