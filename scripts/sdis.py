# sdis.py <so> <regex of function names or 0xaddr[:len]>... : arm64 disassembly with names from <so>.syms (made by driver/work/iq/mini.py) and strings
import sys,re,bisect,struct
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
f=sys.argv[1]; raw=open(f,'rb').read(); e=ELFFile(open(f,'rb')); segs=[(s['p_vaddr'],s['p_filesz'],s['p_offset']) for s in e.iter_segments() if s['p_type']=='PT_LOAD']
def v2o(v):
    for a,z,o in segs:
        if a<=v<a+z: return v-a+o
def cstr(v):
    o=v2o(v)
    if o is None: return
    b=raw[o:o+300].split(b'\0')[0]
    if len(b)>2 and all(32<=c<127 or c in(9,10) for c in b): return b.decode()
S=[l.split(' ',2) for l in open(f+'.syms').read().split('\n')]; T={int(a,16):(n,int(s)) for a,s,n in S}
# PLT names
try:
    md0=Cs(CS_ARCH_ARM64,CS_MODE_ARM); plt=e.get_section_by_name('.plt'); rel=e.get_section_by_name('.rela.plt'); ds=e.get_section_by_name('.dynsym')
    got={r['r_offset']:ds.get_symbol(r['r_info_sym']).name for r in rel.iter_relocations()}; d=plt.data(); a=plt['sh_addr']
    for i in range(0,len(d)-12,4):
        w,x=struct.unpack_from('<2I',d,i)
        if w&0x9f00001f==0x90000010 and x&0xffc003ff==0xf9400211:
            im=((w>>5&0x7ffff)<<2|(w>>29&3)); im-= (im>>20&1)<<21; g=((a+i)&~0xfff)+(im<<12)+((x>>10&0xfff)<<3)
            if g in got: T[a+i]=(got[g]+'@plt',16)
            if g in got and i>=4 and struct.unpack_from('<I',d,i-4)[0]==0xd503245f: T[a+i-4]=T[a+i]
except Exception as ex: print('plt',ex)
K=sorted(T); md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
def nm(v):
    i=bisect.bisect_right(K,v)-1
    if i>=0:
        n,s=T[K[i]]
        if v<K[i]+max(s,4): return n+(f'+{v-K[i]:#x}' if v!=K[i] else '')
def dump(a,z):
    page={}
    print(f'\n### {a:#x} {nm(a)} len {z}')
    for i in md.disasm(raw[v2o(a):v2o(a)+z],a):
        c=''
        if i.mnemonic=='adrp': r,v=i.op_str.split(', '); page[r]=int(v[1:],16)
        elif i.mnemonic=='add' and i.op_str.count(',')==2:
            d,s,v=i.op_str.split(', ')
            if s in page and v.startswith('#'): t=page[s]+int(v[1:],0); x=cstr(t); c=f'; {t:#x} '+(repr(x) if x else nm(t) or ''); page[d]=t
        elif i.mnemonic in('bl','b') and i.op_str.startswith('#'): t=int(i.op_str[1:],16); c='; '+(nm(t) or '') if not(a<=t<a+z) else ''
        print(f'{i.address:#x}: {i.mnemonic:6} {i.op_str} {c}')
if __name__=='__main__':
    for q in sys.argv[2:]:
        if q.startswith('0x'): a,_,z=q.partition(':'); a=int(a,16); dump(a,int(z,0) if z else T[a][1])
        else:
            for a in K:
                if re.search(q,T[a][0]) and not T[a][0].endswith('@plt'): dump(a,T[a][1])
