# dis.py <so> <symbol|0xaddr>[:len] ... | -x <string> ... : arm64 disassembly with strings, PLT and dynsym names (needs pyelftools capstone numpy)
import sys, re, bisect, numpy as np
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
data=open(sys.argv[1],'rb').read(); e=ELFFile(open(sys.argv[1],'rb')); segs=[s for s in e.iter_segments() if s['p_type']=='PT_LOAD']
def v2o(v):
    for s in segs:
        if s['p_vaddr']<=v<s['p_vaddr']+s['p_filesz']: return v-s['p_vaddr']+s['p_offset']
def o2v(o):
    for s in segs:
        if s['p_offset']<=o<s['p_offset']+s['p_filesz']: return o-s['p_offset']+s['p_vaddr']
ds=e.get_section_by_name('.dynsym'); S=list(ds.iter_symbols()); fn={s['st_value']:s for s in S if s['st_value'] and s['st_info']['type']=='STT_FUNC'}
keys=sorted(fn); got={}
def aps2(b):
    # Android packed relocations
    if b[:4]!=b'APS2': return []
    p=4; out=[]
    def nx():
        nonlocal p
        r=sh=0
        while 1:
            c=b[p]; p+=1; r|=(c&127)<<sh; sh+=7
            if c<128: return r-(1<<sh) if c&64 else r
    n=nx(); off=nx(); info=add=0
    while len(out)<n:
        g=nx(); fl=nx(); gd=nx() if fl&2 else 0
        if fl&1: info=nx()
        if fl&8 and fl&4: add+=nx()
        if not fl&8: add=0
        for _ in range(g):
            off+=gd if fl&2 else nx()
            if not fl&1: info=nx()
            if fl&8 and not fl&4: add+=nx()
            out.append((off,info>>32,add))
    return out
for n in ('.rela.plt','.rela.dyn'):
    r=e.get_section_by_name(n)
    if not r: continue
    if hasattr(r,'iter_relocations'): it=[(x['r_offset'],x['r_info_sym'],x['r_addend']) for x in r.iter_relocations()]
    else: it=aps2(r.data())
    for o,i,ad in it: got[o]=S[i].name if i else hex(ad)
def words(s): return np.frombuffer(data[s['p_offset']:s['p_offset']+s['p_filesz']//4*4],dtype='<u4')
def adrp(w,pc):
    imm=((w>>5&0x7ffff)<<2|(w>>29&3)); imm-=(1<<21) if imm>>20 else 0
    return (pc&~0xfff)+(imm<<12)
plt={}
for s in segs:
    if s['p_flags']&1:
        a=words(s)
        for i in np.nonzero((a&0x9f00001f)==0x90000010)[0]:
            if i+1<len(a) and int(a[i+1])&0xffc003ff==0xf9400211:
                pc=s['p_vaddr']+4*int(i); plt[pc]=got.get(adrp(int(a[i]),pc)+((int(a[i+1])>>10&0xfff)<<3))
def name(v):
    if v in plt: return 'plt:'+str(plt[v])
    i=bisect.bisect_right(keys,v)-1
    if i<0: return hex(v)
    s=fn[keys[i]]; d=v-keys[i]
    return (s.name if d<max(s['st_size'],1) else '?after '+s.name)+(f'+{d:#x}' if d else '')
def st(v):
    o=v2o(v)
    if o is None: return ''
    m=re.match(rb'[\x20-\x7e\n]{2,160}\0',data[o:o+170]); return repr(m.group()[:-1].decode()) if m else ''
if sys.argv[2]=='-x':
    want={o2v(m.start()):p for p in sys.argv[3:] for m in re.finditer(re.escape(p.encode()),data)}
    for s in segs:
        if not s['p_flags']&1: continue
        a=words(s)
        for i in np.nonzero((a&0x9f000000)==0x90000000)[0]:
            i=int(i); rd=int(a[i])&31; pc=s['p_vaddr']+4*i; pg=adrp(int(a[i]),pc)
            for j in range(i+1,min(i+14,len(a))):
                x=int(a[j])
                if x&0xffc00000==0x91000000 and (x>>5&31)==rd:
                    t=pg+(x>>10&0xfff)
                    if t in want: print(want[t][:50],hex(pc),name(pc))
                    break
    sys.exit()
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
for q in sys.argv[2:]:
    q,_,ln=q.partition(':')
    if q.startswith('0x'): v=int(q,16); n=int(ln or '0x100',16)
    else:
        c=[k for k in keys if q in fn[k].name]
        if not c: print('no symbol',q); continue
        v=c[0]; n=int(ln,16) if ln else fn[v]['st_size']
    print('=====',name(v),hex(v),hex(n)); reg={}
    for i in md.disasm(data[v2o(v):v2o(v)+n],v):
        note=''
        if i.mnemonic in('bl','b') : note=name(int(i.op_str[1:],16)) if i.op_str.startswith('#') else ''
        elif i.mnemonic=='adrp': r,p=i.op_str.split(', '); reg[r]=int(p[1:],16)
        elif i.mnemonic in('add','ldr') :
            m=re.match(r'(\w+), \[?(\w+)(?:, #(0x[0-9a-f]+|\d+))?\]?$',i.op_str)
            if m and m.group(2) in reg:
                t=reg[m.group(2)]+int(m.group(3) or '0',0)
                note=(st(t) or got.get(t,'') or hex(t))
                if i.mnemonic=='add': reg[m.group(1)]=t
        print(f'{i.address:#x} {i.mnemonic:6} {i.op_str:34} {("; "+note) if note else ""}')
