"""Locate ExtensionModule::InitializeOverrideSession in chi.override.so and show its prologue."""
import sys,struct,re
sys.path.insert(0,'tools-orig'); import hal_patcher as H
from capstone import *
b=open('stock/hw/com.qti.chi.override.so','rb').read(); ph=H._parse_elf64_phdrs(b)
for p in ph:
    if p[1]==1: print('LOAD flags',p[2],'off',hex(p[3]),'va',hex(p[4]),'filesz',hex(p[5]),'memsz',hex(p[6]))
rx=next(p for p in ph if p[1]==1 and p[2]&1); lo,hi=rx[3],rx[3]+rx[5]
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
W=struct.unpack(f'<{(hi-lo)//4}I',b[lo:lo+(hi-lo)//4*4])
# candidates: ldarb followed within 12 insns by str x0,[sp,#..] / str w1,[sp,#..] / str x4,[sp,#..]
for i,w in enumerate(W):
    if (w&0xFFFFFC00)==0x08DFFC00:
        seg=W[i+1:i+14]
        a=[k for k,x in enumerate(seg) if (x&0xFFC003FF)==0xF90003E0]; c=[k for k,x in enumerate(seg) if (x&0xFFC003FF)==0xB90003E1]; d=[k for k,x in enumerate(seg) if (x&0xFFC003FF)==0xF90003E4]
        if a and c and d: print('candidate ldarb at',hex(lo+i*4),a,c,d)
s=[m.start() for m in re.finditer(b'InitializeOverrideSession\0',b)]; print('strings',[hex(x) for x in s])
for t in s:
    for i in range(len(W)-1):
        pc=lo+i*4; r=H._dec_adrp(W[i],pc)
        if r and r[1]==t&~0xFFF:
            for j in range(1,6):
                q=H._dec_add_imm12(W[i+j]) if i+j<len(W) else None
                if q and q[1]==r[0] and q[2]==t&0xFFF:
                    k=i
                    while W[k]!=0xD503233F and k>0: k-=1
                    print('xref',hex(pc),'fn',hex(lo+k*4)); break
