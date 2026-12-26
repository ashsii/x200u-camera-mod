# sensor_regs.py <sensormodule .bin> <mode>... : final value of every sensor register written by each mode, side by side where they differ (all with one mode). Run with python -I
import struct, sys
u=lambda b,o:struct.unpack_from('<I',b,o)[0]
b=open(sys.argv[1],'rb').read(); so=u(b,0xA0); sec={k:(s,z) for k,s,z in (struct.unpack_from('<3I',b,so+i*12) for i in range(u(b,0xA4)))}
ts,tz=sec[3]; do=sec[1][0]; T={i:(r,z) for i,r,z,c in (struct.unpack_from('<4I',b,ts+k*16) for k in range(tz//16))}
V=lambda i:b[do+T[i][0]:do+T[i][0]+T[i][1]]
def load(m):
    o=do+T[35][0]+m*0x1A0; h=struct.unpack_from('<104I',b,o); st=struct.unpack(f'<{T[h[8]][1]//4}I',V(h[8])); t=V(h[0xAC//4]); d={}; n=0
    for r in range(len(t)//56):
        w=struct.unpack_from('<14I',t,r*56); vals=struct.unpack(f'<{T[w[8]][1]//4}I',V(w[8])) if w[8] in T else ()
        for k,v in enumerate(vals): d[w[6]+k]=v; n+=1
    return h,st,d,n
ms=[int(x) for x in sys.argv[2:]]; L=[load(m) for m in ms]
for m,(h,st,d,n) in zip(ms,L): print('mode',m,'fps',round(struct.unpack('<d',struct.pack('<2I',h[18],h[19]))[0],2),'line length',h[11],'frame length',h[12],'stream0',st[:21],'registers',len(d),'writes',n)
for a in sorted(set().union(*(x[2] for x in L))):
    v=[x[2].get(a) for x in L]
    if len(set(v))>1 or len(L)==1: print(f'{a:04x}',' '.join(' --' if x is None else f'{x:3x}' for x in v))
