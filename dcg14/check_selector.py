"""Check every assumption the HAL patch makes about chiusecaseselector.so on this build."""
import sys,struct
sys.path.insert(0,'tools-orig'); import hal_patcher as H
b=open('stock/com.qti.chiusecaseselector.so','rb').read(); ph=H._parse_elf64_phdrs(b); s=H.analyze_chi_selector(b)
print({k:hex(v) for k,v in s.__dict__.items()})
for p in ph:
    if p[1] in (1,0x6474e552): print({1:'LOAD',0x6474e552:'GNU_RELRO'}[p[1]],'flags',p[2],'off',hex(p[3]),'va',hex(p[4]),'filesz',hex(p[5]),'memsz',hex(p[6]))
w=[p for p in ph if p[1]==1 and p[3]<=s.sink16_name_off<p[3]+p[5]][0]; print('sink16 va',hex(s.sink16_name_off-w[3]+w[4]),'flags',w[2],'file off==va',w[3]==w[4])
rel=[p for p in ph if p[1]==0x6474e552]; va=s.sink16_name_off-w[3]+w[4]
print('sink16 inside RELRO (read-only at runtime):',any(p[4]<=va<p[4]+p[6] for p in rel))
# relocation kinds
sho=struct.unpack_from('<Q',b,40)[0]; se,sn,ss=struct.unpack_from('<3H',b,58); S=[struct.unpack_from('<IIQQQQIIQQ',b,sho+i*se) for i in range(sn)]; st=S[ss]
for x in S:
    n=b[st[4]+x[0]:].split(b'\0',1)[0].decode(); 
    if x[1] in (4,19,0x60000001,0x60000002,0x6fffff00) or 'rel' in n: print('sec',n,'type',hex(x[1]),'va',hex(x[3]),'size',hex(x[5]))
    if x[1]==1 and x[3]<=va<x[3]+x[5]: print('  sink16 lives in section',n)
# RELR membership
relr=[x for x in S if x[1]==19 or x[1]==0x6fffff00]; cov=set()
for x in relr:
    base=0
    for i in range(x[5]//8):
        e=struct.unpack_from('<Q',b,x[4]+i*8)[0]
        if e&1==0: cov.add(e); base=e+8
        else:
            for j in range(63):
                if e>>(j+1)&1: cov.add(base+j*8)
            base+=63*8
nt=next(p for p in ph if p[1]==1 and p[3]<=s.named_target_off<p[3]+p[5]); nva=s.named_target_off-nt[3]+nt[4]
print('RELR covers sink16 name:',va in cov,'| NamedTarget va',hex(nva),'pFormats at',hex(nva+24),'covered',nva+24 in cov)
print('NamedTarget raw',b[s.named_target_off:s.named_target_off+40].hex())
# all sinks naming RAW_LONG_OUT / RAW_OUT
def cs(v):
    try: o=H._vaddr_to_offset(ph,v); e=b.index(b'\0',o); t=b[o:e]; return t.decode() if 2<len(t)<80 and all(32<=c<127 for c in t) else None
    except Exception: return None
for nm,o in (('LONG',s.raw_long_str_vaddr),('OUT',s.raw_out_str_vaddr)):
    pos=0; n=struct.pack('<Q',o)
    while (i:=b.find(n,pos))>=0:
        pos=i+8; q=struct.unpack_from('<4Q',b,i)
        try:
            pr=struct.unpack_from('<I',b,H._vaddr_to_offset(ph,q[3])+8)[0]; nf,fa=struct.unpack_from('<IQ',b,H._vaddr_to_offset(ph,q[1])+20); f=struct.unpack_from(f'<{nf}I',b,H._vaddr_to_offset(ph,fa)) if nf<20 else None
            print(nm,hex(i),'ports',q[2],'port',pr,'formats',f)
        except Exception as e: pass
print('usecase tables containing sink16:'); 
for d in range(0,0x4000,8):
    t=struct.unpack_from('<Q',b,s.sink16_name_off-d)[0]; n=cs(t)
    if n and not n.startswith('TARGET'): print('  -',hex(d),n)
    if n and d>0x3000: break
