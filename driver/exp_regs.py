"""exp_regs.py <in.bin> <out.bin> <base mode> <slot> [change ...] [-- <slot> [change ...]] ... : experiment. Every slot gets the
timing, streams and registers of the base mode with changed sensor registers, so one sensor file carries many variants (run with python -I). Changes:
  30a4=6             register 0x30a4 = 0x6 (all hex), added if the mode does not have it
  30a4=6,30          several values from that address on
  30a4=-             remove the register from the list
  like:10=3180,3182  take these registers (or ranges 38a0-38af) from another mode, removed if that mode does not have them
  bits=14 llp=N fll=N fps=x clk=N h=N (rows expected by the phone)  data format / line length / frame length / frame rate / pixel clock (decimal), header and registers"""
import struct, sys, importlib.util, zlib
from pathlib import Path
sp=importlib.util.spec_from_file_location('chromatix_patcher',Path(__file__).parent/'chromatix_patcher.py'); C=importlib.util.module_from_spec(sp); sys.modules['chromatix_patcher']=C; sp.loader.exec_module(C)
u=C._u32; orig=open(sys.argv[1],'rb').read(); b=bytearray(orig); do,T,V=C._parse_chromatix(orig); base=int(sys.argv[3]); tail=bytearray(); mt=do+T[35][1]; end=len(orig)-4
canon={V[i]:i for i in range(len(T)-1,0,-1) if T[i][3]==i}
def regs(m):
    v=V[u(orig,mt+m*0x1A0+0xAC)]; out=[]
    for i in range(len(v)//56):
        w=struct.unpack_from('<14I',v,i*56); out.append([w[6],list(struct.unpack(f'<{w[7]}I',V[w[8]])),v[i*56:i*56+56]])
    return out
flat=lambda R:{a+k:x for a,vs,_ in R for k,x in enumerate(vs)}
def store(i,data):
    e=C.TABLE_OFFSET+(i-1)*16; struct.pack_into('<3I',b,e+4,end-do+len(tail),len(data),i); tail.extend(data)
groups=[]; cur=[]
for s in sys.argv[4:]+['--']:
    if s=='--': groups.append(cur); cur=[]
    else: cur.append(s)
for g in groups:
    slot=int(g[0]); so=mt+slot*0x1A0; sid,rid=u(orig,so+32),u(orig,so+0xAC)
    for i in (sid,rid): assert T[i][3]==i and not [j for j in range(1,len(T)) if T[j][3]==i and j!=i],(slot,i)
    h=bytearray(orig[so:so+0x1A0])
    for w in [7,*range(11,20),*range(30,34)]: h[w*4:w*4+4]=orig[mt+base*0x1A0+w*4:mt+base*0x1A0+w*4+4]   # numbers only: every mode must keep its own sub-objects
    st=bytearray(V[u(orig,mt+base*0x1A0+32)]); R=regs(base); vcs=[]
    def put(a,xs):
        for k,x in enumerate(xs):
            for r in reversed(R):
                if r[0]<=a+k<r[0]+len(r[1]): r[1][a+k-r[0]]=x; break
            else: R.append([a+k,[x],R[0][2]])
    def drop(a): R[:]=[r for r in R if not (r[0]==a and len(r[1])==1)]
    for s in g[1:]:
        k,x=s.split('=')
        if k=='bits': x=int(x); struct.pack_into('<I',st,8,{10:43,12:44,14:45}[x]); struct.pack_into('<I',st,28,x); put(0x112,[x,x])
        elif k=='llp': struct.pack_into('<I',h,44,int(x)); put(0x342,[int(x)>>8,int(x)&255])
        elif k=='fll': struct.pack_into('<I',h,48,int(x)); put(0x340,[int(x)>>8,int(x)&255])
        elif k=='fps': struct.pack_into('<d',h,72,float(x))
        elif k=='h': struct.pack_into('<I',st,24,int(x)); struct.pack_into('<I',st,84+24,int(x)//2)   # rows of the picture and of the focus data the receiver expects
        elif k=='pd': struct.pack_into('<2I',st,84+20,*(int(q) for q in x.split('x')))   # focus data size expected
        elif k[:2]=='st':   # st1=vc,type,width,height,bits : what the phone expects in stream 0 or 1, on this virtual channel
            n=int(k[2:])*84; vc,dt,w,hh,bi=(int(q) for q in x.split(',')); vcs.append((n,struct.pack('<2I',vc,vc))); struct.pack_into('<I',st,n+8,dt); struct.pack_into('<2I',st,n+20,w,hh); struct.pack_into('<I',st,n+28,bi)
        elif k=='ph': struct.pack_into('<I',st,84+24,int(x))
        elif k=='clk': struct.pack_into('<I',h,60,int(x))
        elif k[:5]=='like:':
            F=flat(regs(int(k[5:]))); D=set(flat(R))
            for r in x.split(','):
                p=[int(q,16) for q in r.split('-')]
                for a in range(p[0],p[-1]+1):
                    if a in F: put(a,[F[a]])
                    elif a in D: drop(a)
        elif x=='-': drop(int(k,16))
        else: put(int(k,16),[int(q,16) for q in x.split(',')])
    free=[i for r in range(0,T[rid][2],56) for i in [struct.unpack_from('<I',V[rid],r+32)[0]] if T[i][3]!=i]
    was,now=flat(regs(base)),flat(R); print('slot',slot,'registers',len(R),' '.join(f'{a:04x}:{was.get(a,-1):x}>{now.get(a,-1):x}'.replace('-1','none') for a in sorted(was.keys()|now.keys()) if was.get(a)!=now.get(a)))
    for n,p in vcs:
        if p not in canon: f=free.pop(); store(f,p); canon[p]=f
        struct.pack_into('<2I',st,n,2,canon[p])
    t=b''
    for a,vs,raw in R:
        p=struct.pack(f'<{len(vs)}I',*vs)
        if p not in canon:   # a new value: use the number of a value that only this slot's old register list used
            f=free.pop(); store(f,p); canon[p]=f
        r=bytearray(raw); struct.pack_into('<3I',r,24,a,len(vs),canon[p]); t+=r
    struct.pack_into('<I',h,32,sid); struct.pack_into('<2I',h,168,len(R),rid); b[so:so+0x1A0]=h
    for m in range(T[35][2]//0x1A0):
        if u(orig,mt+m*0x1A0+0xAC)==rid and m!=slot: struct.pack_into('<I',b,mt+m*0x1A0+168,len(R)); print('  mode',m,'shares this register list')
    store(sid,st); store(rid,t)
b[end:]=tail+bytes(4); i=next(q for q in range(4) if u(b,0xA8+q*12)==1); struct.pack_into('<I',b,0xA8+i*12+8,len(b)-4-do); struct.pack_into('<I',b,0x1C,len(b)-4)
struct.pack_into('<I',b,len(b)-4,zlib.crc32(bytes(b[:-4]))); C._parse_chromatix(bytes(b)); open(sys.argv[2],'wb').write(b)
