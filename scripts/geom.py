# geom.py <raw.dng or reference video> <video>...: compares the geometry of a video frame with an uncorrected RAW photo of the same static scene. Prints the radial shift (px at 4096 wide)
# by distance from the centre, after removing shift, rotation and overall scale fitted on the centre. All near 0 = the video has no lens correction the RAW lacks.
import sys,subprocess,numpy as np,cv2,tifffile
def dng(f):
    t=tifffile.TiffFile(f); ps=[p for p in t.pages]+[s for p in t.pages if p.pages for s in p.pages]
    p=max((q for q in ps if q.tags.get('PhotometricInterpretation') and int(q.tags['PhotometricInterpretation'].value)==32803),key=lambda q:q.shape[0]*q.shape[1])
    a=p.asarray().astype(np.float32); b=np.percentile(a,.5); a=np.clip(a-b,0,None); a=cv2.blur(a,(2,2)); return a
def vid(f):
    P=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',f],capture_output=True,text=True).stdout.strip().strip('x').split('x'); w,h=int(P[0]),int(P[1])
    r=subprocess.run(['ffmpeg','-v','error','-noautorotate','-ss','1.2','-i',f,'-frames:v','12','-vf','format=gray16le','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(r,'<u2').reshape(-1,h,w).astype(np.float32).mean(0)
def norm(a):
    a=np.log(a+np.percentile(a,30)+1); l=cv2.GaussianBlur(a,(0,0),40); s=np.sqrt(cv2.GaussianBlur((a-l)**2,(0,0),40)); return np.clip((a-l)/(s+1e-3)*40+128,0,255).astype(np.uint8)
ref=dng(sys.argv[1]) if sys.argv[1].endswith('.dng') else vid(sys.argv[1]); R=norm(ref); sift=cv2.SIFT_create(20000,contrastThreshold=.02); k0,d0=sift.detectAndCompute(R,None); H,W=R.shape
for f in sys.argv[2:]:
    v=vid(f); V=norm(v); k1,d1=sift.detectAndCompute(V,None); m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d0,k=2) if a.distance<.75*b.distance]
    p=np.float32([k1[a.queryIdx].pt for a in m]); q=np.float32([k0[a.trainIdx].pt for a in m]); 
    if len(p)<30: print(f,'only',len(p),'matches'); continue
    _,ok=cv2.findHomography(p,q,cv2.RANSAC,25); ok=ok.ravel()>0; p,q=p[ok],q[ok]; c=np.float32([W/2,H/2]); r=np.hypot(*(q-c).T)
    cen=r<np.percentile(r,40); A,_=cv2.estimateAffinePartial2D(p[cen],q[cen],ransacReprojThreshold=2); s=np.hypot(A[0,0],A[0,1]); e=q-(p@A[:,:2].T+A[:,2]); rad=(e*(q-c)).sum(1)/np.maximum(r,1)
    print(f"{f.split('/')[-1]} {V.shape[1]}x{V.shape[0]} vs RAW {W}x{H}: {len(p)} matches, centre scale {s:.4f}, rotation {np.degrees(np.arctan2(A[1,0],A[0,0])):.2f}")
    for a,b in zip(range(0,2600,300),range(300,2900,300)):
        z=(r>=a)&(r<b)
        if z.sum()>4: print(f'   {a:4d}-{b:4d} px from centre: radial {np.median(rad[z]):+6.1f}  (middle half {np.percentile(rad[z],25):+.1f}..{np.percentile(rad[z],75):+.1f}, n {z.sum()})')
