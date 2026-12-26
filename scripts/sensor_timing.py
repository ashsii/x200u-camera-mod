"""Dump timing fields and key registers of chosen sensor modes: sensor_timing.py <file.bin> <mode>..."""
import struct,sys
u=lambda b,o:struct.unpack_from('<I',b,o)[0]
b=open(sys.argv[1],'rb').read(); so=u(b,0xA0); sec={k:(s,z) for k,s,z in (struct.unpack_from('<3I',b,so+i*12) for i in range(u(b,0xA4)))}
ts,tz=sec[3]; do=sec[1][0]; T={i:(r,z) for i,r,z,c in (struct.unpack_from('<4I',b,ts+k*16) for k in range(tz//16))}
V=lambda i:b[do+T[i][0]:do+T[i][0]+T[i][1]]
print('###',sys.argv[1][-22:])
for m in map(int,sys.argv[2:]):
    o=do+T[35][0]+m*0x1A0; st=V(u(b,o+0x20))
    print(f'mode {m}: size {u(st,20)}x{u(st,24)} head',[u(b,o+k) for k in range(0x24,0x48,4)],'dbl',[round(struct.unpack_from("<d",b,o+k)[0],3) for k in (0x48,0x50,0x58) if 1e-3<abs(struct.unpack_from("<d",b,o+k)[0])<1e12])
    R={}; t=V(u(b,o+0xAC))
    for r in range(len(t)//56):
        a,n,c=struct.unpack_from('<3I',t,r*56+24)
        if c in T: 
            vals=struct.unpack_from(f'<{T[c][1]//4}I',V(c)); 
            for k,v in enumerate(vals): R[a+k]=v
    g=lambda a:(R.get(a,-1)<<8|R.get(a+1,0)) if a in R else None
    print('   regs',len(R),{n:g(a) for n,a in dict(FLL=0x340,LLP=0x342,xs=0x344,ys=0x346,xe=0x348,ye=0x34a,xo=0x34c,yo=0x34e,fmt=0x112,vtpxdiv=0x300,vtsys=0x302,prediv=0x304,mult=0x306,oppx=0x308,opsys=0x30a,oppre=0x30c,opmul=0x30e,binm=0x900).items()})
