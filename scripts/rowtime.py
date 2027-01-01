# rowtime.py <dmesg text of the camera receiver, debug 755> : frame period, active time (start to end) and gap (end to next start), median and spread, in ms
import re,sys,statistics as st
for f in sys.argv[1:]:
    sof=[];eof=[];ts=[]
    for l in open(f,errors='replace'):
        t=re.match(r'\[ *(\d+\.\d+)\]',l)
        if not t: continue
        t=float(t[1])*1000
        if 'CAMIF SOF' in l: sof.append(t)
        elif 'CAMIF EOF' in l: eof.append(t)
        m=re.search(r'SOF time stamp:(\d+)',l)
        if m and int(m[1]): ts.append(int(m[1])/1e6)
    per=[b-a for a,b in zip(ts,ts[1:])]
    act=[min(e-s for e in eof if e>s) for s in sof if any(e>s for e in eof)]
    gap=[min(s-e for s in sof if s>e) for e in eof if any(s>e for s in sof)]
    g=lambda n,v:print(f'  {n:7} median {st.median(v):.3f}  min {min(v):.3f}  max {max(v):.3f}  n={len(v)}') if v else print('  ',n,'none')
    print(f); g('period',per); g('active',act); g('gap',gap)
