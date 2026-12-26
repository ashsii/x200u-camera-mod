"""Compare two modes of a sensormodule .bin: header words, stream records and register writes. sensor_regdiff.py <bin> <modeA> <modeB>"""
import struct,sys
u=lambda b,o:struct.unpack_from('<I',b,o)[0]
b=open(sys.argv[1],'rb').read(); so=u(b,0xA0); sec={k:(s,z) for k,s,z in (struct.unpack_from('<3I',b,so+i*12) for i in range(u(b,0xA4)))}
ts,tz=sec[3]; do=sec[1][0]; T={i:(r,z) for i,r,z,c in (struct.unpack_from('<4I',b,ts+k*16) for k in range(tz//16))}
V=lambda i:b[do+T[i][0]:do+T[i][0]+T[i][1]]
def load(m):
    o=do+T[35][0]+m*0x1A0; h=struct.unpack_from('<104I',b,o); st=struct.unpack(f'<{T[h[8]][1]//4}I',V(h[8])); t=V(h[0xAC//4]); R=[]
    for r in range(len(t)//56):
        w=struct.unpack_from('<14I',t,r*56); vals=struct.unpack(f'<{T[w[8]][1]//4}I',V(w[8])) if w[8] in T else (); R.append((w[6],w[7],vals,w[2] if w[2] in (0,) else 0))
    return h,st,R
A,B=load(int(sys.argv[2])),load(int(sys.argv[3]))
print('header diffs',{hex(i*4):(x,y) for i,(x,y) in enumerate(zip(A[0],B[0])) if x!=y})
print('stream A',A[1]); print('stream B',B[1])
fa={}; fb={}
for f,R in ((fa,A[2]),(fb,B[2])):
    for a,n,v,_ in R: f.setdefault(a,[]).append((n,v))
print('records',len(A[2]),len(B[2]))
for a in sorted(set(fa)|set(fb)):
    if fa.get(a)!=fb.get(a): print(hex(a),'A',[(n,[hex(x) for x in v][:60]) for n,v in fa.get(a,[])],'\n      B',[(n,[hex(x) for x in v][:60]) for n,v in fb.get(a,[])])
