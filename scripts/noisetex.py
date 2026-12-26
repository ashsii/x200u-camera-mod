# tex.py <dng> <video>... : noise texture in flat central patches. grain = pixel noise / noise after averaging 8x8 px (8 = fully independent pixels, lower = smoothed)
import sys,subprocess,numpy as np,tifffile
from scipy.ndimage import convolve
B=32; yy,xx=np.mgrid[:B,:B].astype(np.float32); yy-=yy.mean(); xx-=xx.mean()
def res(a):
    h,w=a.shape; q=a[:h//B*B,:w//B*B].reshape(h//B,B,w//B,B).transpose(0,2,1,3)
    m=q.mean((2,3),keepdims=True); return q-m-(q*xx).sum((2,3),keepdims=True)/(xx**2).sum()*xx-(q*yy).sum((2,3),keepdims=True)/(yy**2).sum()*yy
def stat(name,r,ok):
    r=r[ok]; v=(r**2).mean(); ac=[(r[...,:-k]*r[...,k:]).mean()/v for k in (1,2,3,4)]
    s=r.reshape(-1,4,B//4,4,B//4).mean((2,4)); print(f'{name:34s} sd {np.sqrt(v):6.2f}  grain {np.sqrt(v/(s**2).mean()):.2f}  autocorr dx1-4',' '.join(f'{x:.2f}' for x in ac))
def crop(a): h,w=a.shape; return a[h//2-704:h//2+704,w//2-832:w//2+832]
t=tifffile.TiffFile(sys.argv[1]); ps=[p for p in t.pages]+[s for p in t.pages if p.pages for s in p.pages]
p=max((q for q in ps if q.tags.get('PhotometricInterpretation') and int(q.tags['PhotometricInterpretation'].value)==32803),key=lambda q:q.shape[0]*q.shape[1])
a=p.asarray().astype(np.float32)-1024; H,W=a.shape
n=np.array(t.pages[0].tags[50728].value if 50728 in t.pages[0].tags else p.tags[50728].value,float); n=n[::2]/n[1::2] if len(n)==6 else n
ch=np.empty((H,W),int); ch[0::2,0::2]=0; ch[0::2,1::2]=1; ch[1::2,0::2]=1; ch[1::2,1::2]=2
kg=np.array([[0,1,0],[1,4,1],[0,1,0]],np.float32)/4; kc=np.array([[1,2,1],[2,4,2],[1,2,1]],np.float32)/4
rgb=[convolve(np.where(ch==c,a,0),kg if c==1 else kc)/n[c] for c in range(3)]; L=crop(0.2126*rgb[0]+0.7152*rgb[1]+0.0722*rgb[2])
def flat(a,lo):
    r=res(a); q=a.reshape(a.shape[0]//B,B,a.shape[1]//B,B).mean((1,3)); s=r.reshape(*r.shape[:2],4,B//4,4,B//4).mean((3,5)).std((2,3)); f=s/r.std((2,3)); return r,(f<=np.percentile(f[q>lo],50))&(q>lo)
r,ok=flat(L,150); print('flat patches',ok.sum()); stat('RAW, plain demosaic',r,ok)
g=crop(a)[0::2,1::2]; g=np.pad(g,0)[:g.shape[0]//B*B,:g.shape[1]//B*B]; rg=res(g); okg=(g.reshape(g.shape[0]//B,B,-1,B).mean((1,3))>150)
f=rg.reshape(*rg.shape[:2],4,8,4,8).mean((3,5)).std((2,3))/rg.std((2,3)); okg&=f<=np.percentile(f[okg],50); stat('RAW, one green plane (is it raw?)',rg,okg)
for x in sys.argv[2:]:
    w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',x],capture_output=True,text=True).stdout.strip().strip('x').split('x')[:2])
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-noautorotate','-ss','1','-i',x,'-frames:v','1','-vf','format=gray10le','-f','rawvideo','-'],capture_output=True).stdout,'<u2').reshape(h,w).astype(np.float32)
    v=crop(v); r,k=flat(v,np.percentile(v,55)); stat(x.split('_')[-1]+f' {w}x{h}',r,k)
