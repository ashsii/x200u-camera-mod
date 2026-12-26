"""Per sensor mode: link bit depth plus the capability names (DCG, SHDR...) stored in the QTI sensormodule .bin."""
import struct,sys,re
u=lambda b,o:struct.unpack_from('<I',b,o)[0]
for p in sys.argv[1:]:
    b=open(p,'rb').read(); so=u(b,0xA0); sec={k:(s,z) for k,s,z in (struct.unpack_from('<3I',b,so+i*12) for i in range(u(b,0xA4)))}
    ts,tz=sec[3]; do=sec[1][0]; T={i:(r,z) for i,r,z,c in (struct.unpack_from('<4I',b,ts+k*16) for k in range(tz//16))}
    r,z=T[35]; print('\n###',p.replace('\\','/').split('_',1)[1])
    for m in range(z//0x1A0):
        o=do+r+m*0x1A0; names=[]
        for k in range(0,0x1A0,4):
            i=u(b,o+k)
            if i in T and i>35:
                rr,zz=T[i]; raw=b[do+rr:do+rr+zz]
                if 2<zz<400:
                    s=[x.decode() for x in re.findall(rb'[A-Za-z][A-Za-z0-9_]{2,}',raw)]
                    if s: names+=s
                    elif zz%4==0:
                        for q in range(0,zz,4):
                            j=u(raw,q)
                            if j in T and j>35 and 2<T[j][1]<60:
                                t=b[do+T[j][0]:do+T[j][0]+T[j][1]].rstrip(b'\0')
                                if re.fullmatch(rb'[A-Za-z][A-Za-z0-9_ +]+',t): names.append(t.decode())
        print(m,' '.join(dict.fromkeys(names))[:260])
