# rawdirect.py <dng>... : is the RAW data the sensor's own? Which codes are used (steps of 1, 2, 4 ...), and in the flattest 128 px patches of one colour plane
# the noise and how much of it is shared with the neighbour of the same colour (0 = every pixel measured on its own, higher = smoothed or enlarged)
import sys, numpy as np, tifffile
for f in sys.argv[1:]:
    t=tifffile.TiffFile(f); ps=[q for p in t.pages for q in [p]+list(p.pages or [])]; p=max((q for q in ps if q.photometric==32803),key=lambda q:q.imagewidth*q.imagelength)
    a=p.asarray().astype(np.int32); u=np.unique(a); s=np.diff(u); step=int(np.gcd.reduce(s)) if len(s) else 0
    mid=u[(u>np.percentile(a,5))&(u<np.percentile(a,60))]; g=np.bincount(np.diff(mid)) if len(mid)>2 else []
    g1=a[0::2,1::2].astype(np.float32); H,W=g1.shape; r=[]
    for y in range(64,H-192,128):
        for x in range(64,W-192,128):
            c=g1[y:y+128,x:x+128]; m=c.mean(); 
            if c.max()>=p.tags['WhiteLevel'].value if 'WhiteLevel' in p.tags and not isinstance(p.tags['WhiteLevel'].value,tuple) else False: continue
            yy,xx=np.mgrid[-1:1:128j,-1:1:128j]; A=np.stack([np.ones(128*128),xx.ravel(),yy.ravel(),(xx*xx).ravel(),(yy*yy).ravel(),(xx*yy).ravel()],1); z=c.ravel()-A@np.linalg.lstsq(A,c.ravel(),rcond=None)[0]; z=z.reshape(128,128); v=z.var()
            if v>0: r.append((v/max(m-1000 if a.max()>1100 else m,1),m,v**.5,(z[:,1:]*z[:,:-1]).mean()/v,(z[1:]*z[:-1]).mean()/v))
    r=np.array(sorted(r)[len(r)//20:len(r)//5])
    print(f.split('/')[-1],a.shape[::-1],'codes %d..%d'%(u[0],u[-1]),'different',len(u),'common step',step,'gaps between used codes',{i:int(n) for i,n in enumerate(g) if n and i} if len(g) else '','| patch mean %.0f noise %.1f shared with next px %.2f, next row %.2f'%tuple(np.median(r[:,1:],0)))
