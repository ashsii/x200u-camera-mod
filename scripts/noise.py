# noise.py <video>...: temporal and spatial character of the noise in a static clip (luma), 10-bit scale
import subprocess,sys,numpy as np
W,H,N=1024,1024,24
for f in sys.argv[1:]:
    w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',f],capture_output=True,text=True).stdout.strip().strip('x').split('x')[:2])
    raw=subprocess.run(['ffmpeg','-v','error','-ss','0.8','-i',f,'-frames:v',str(N),'-vf',f'crop={W}:{H}:{(w-W)//2}:{(h-H)//2},format=gray10le','-f','rawvideo','-'],capture_output=True).stdout
    v=np.frombuffer(raw,'<u2').reshape(-1,H,W).astype(np.float32); n=len(v)
    m=v.mean(0); r=v-m                      # residual around the temporal mean
    # flat blocks only: 32x32 blocks whose temporal mean has a small gradient
    B=32; bm=m.reshape(H//B,B,W//B,B).transpose(0,2,1,3); sd=bm.std((2,3)); flat=sd<=np.percentile(sd,40)
    mask=np.kron(flat,np.ones((B,B),bool))
    var=(r**2).mean(0)
    ts=np.sqrt(var[mask].mean()*n/(n-1))
    ac=[((r[:-k]*r[k:]).mean(0)[mask].mean())/var[mask].mean() for k in (1,2,3,5,8)]
    ac=[a+1/n*(1+a) for a in ac]             # small bias correction for the removed mean
    d=(r[1:]-r[:-1]); dv=(d**2).mean(0)
    def sp(dy,dx):
        a=d[:, :H-dy, :W-dx]*d[:, dy:, dx:]; mk=mask[:H-dy,:W-dx]&mask[dy:,dx:]
        return a.mean(0)[mk].mean()/dv[mask].mean()
    print(f.split('/')[-1],f'{w}x{h} frames {n} mean {m[mask].mean():.0f} temporal sd {ts:.2f}')
    print('   temporal autocorr lag 1,2,3,5,8:',' '.join(f'{a:.2f}' for a in ac))
    print('   spatial autocorr of frame difference, dx 1,2,3,4,8,16:',' '.join(f'{sp(0,k):.2f}' for k in (1,2,3,4,8,16)))
