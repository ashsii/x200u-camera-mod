# seam.py <merged.dng> : checks the change-over between the two frames of a merged 50 MP DNG (levels, gaps, noise per level)
import sys, numpy as np, tifffile
with tifffile.TiffFile(sys.argv[1]) as t:
    ps=[p for p in t.pages]+[s for p in t.pages for s in (p.pages or [])]
    a=max(ps,key=lambda p:p.imagewidth*p.imagelength).asarray().astype(np.int32)
v=a-1024
h=np.bincount(np.clip(v,0,15360).ravel(),minlength=15361)
print('top values', [(int(i+1024),int(h[i])) for i in np.nonzero(h)[0][-6:]])
for lo,hi in ((0,64),(64,256),(256,512),(512,640),(640,768),(768,896),(896,959),(959,1200),(1200,2000),(2000,4000),(4000,8000),(8000,14000),(14000,15361)):
    n=int(h[lo:hi].sum()); used=int((h[lo:hi]>0).sum()); print(f'{lo:6d}-{hi:6d}: {n:10d} pixels, {used} of {hi-lo} values used')
# noise by level: neighbouring pixels of the same colour, local difference
for c,(y,x) in {'00':(0,0),'01':(0,1),'11':(1,1)}.items():
    p=v[y::2,x::2]; d=(p[:,1:]-p[:,:-1]); m=(p[:,1:]+p[:,:-1])/2; r=[]
    for lo,hi in ((100,200),(300,500),(500,640),(640,760),(760,896),(896,1100),(1100,1500),(1500,2500),(2500,5000),(5000,10000)):
        k=(m>=lo)&(m<hi); q=d[k]; r.append('-' if q.size<200 else f'{np.median(np.abs(q))/0.6745/2**.5/np.sqrt(m[k].mean()):.2f}')
    print('noise/sqrt(level) colour',c,r)
