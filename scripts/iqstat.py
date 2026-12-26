# iqstat.py <video>...: per clip: noise in flat areas (frame-to-frame, 10-bit codes), repeat of the noise in the next frame/pixel, fine detail energy of the
# time-averaged picture, brightness and colour of the corners relative to the centre, bitrate, dropped frames
import subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
def one(f):
    P=lambda *a:subprocess.run(['ffprobe','-v','error','-select_streams','v:0',*a,f],capture_output=True,text=True).stdout
    w,h=map(int,P('-show_entries','stream=width,height','-of','csv=p=0:s=x').strip().strip('x').split('x')[:2])
    t=np.sort([float(x.split(',')[0]) for x in P('-show_entries','packet=pts_time','-of','csv=p=0').split() if x[0].isdigit()]); dt=np.diff(t); med=np.median(dt)
    br=int(P('-show_entries','stream=bit_rate','-of','csv=p=0').strip().strip(',') or 0)/1e6
    W=H=1024; N=20
    raw=subprocess.run(['ffmpeg','-v','error','-noautorotate','-ss','1','-i',f,'-frames:v',str(N),'-vf',f'crop={W}:{H}:{(w-W)//2}:{(h-H)//2},format=gray10le','-f','rawvideo','-'],capture_output=True).stdout
    v=np.frombuffer(raw,'<u2').reshape(-1,H,W).astype(np.float32); n=len(v); m=v.mean(0); B=32
    bm=m.reshape(H//B,B,W//B,B).transpose(0,2,1,3); sd=bm.std((2,3)); mask=np.kron(sd<=np.percentile(sd,40),np.ones((B,B),bool)); r=v-m
    var=(r**2).mean(0)[mask].mean(); ac=(r[:-1]*r[1:]).mean(0)[mask].mean()/var; ac+=1/n*(1+ac); d=np.diff(v,axis=0); dv=(d**2).mean(0)[mask].mean(); sp=(d[:,:,:-1]*d[:,:,1:]).mean(0)[mask[:,1:]&mask[:,:-1]].mean()/dv
    hp=m[1:-1,1:-1]*4-m[:-2,1:-1]-m[2:,1:-1]-m[1:-1,:-2]-m[1:-1,2:]; e=sd>=np.percentile(sd,90); em=np.kron(e,np.ones((B,B),bool))[1:-1,1:-1]
    raw=subprocess.run(['ffmpeg','-v','error','-noautorotate','-ss','1','-i',f,'-frames:v','8','-vf','scale=64:48:flags=area,format=yuv444p10le','-f','rawvideo','-'],capture_output=True).stdout
    c=np.frombuffer(raw,'<u2').reshape(-1,3,48,64).astype(np.float32).mean(0); np.save(f+'.npy',c)
    co=lambda p:np.mean([p[:5,:6].mean(),p[:5,-6:].mean(),p[-5:,:6].mean(),p[-5:,-6:].mean()]); ce=lambda p:p[20:28,27:37].mean()
    return f"{f.split('/')[-1]:14s} {len(t)} fr {1/med:.1f} fps gaps {int((dt>1.5*med).sum())} {br:4.0f} Mbit | noise {np.sqrt(var*n/(n-1)):5.2f} next-frame {ac:.2f} next-pixel {sp:.2f} | detail {np.sqrt((hp[em]**2).mean()):.1f} | Y centre {ce(c[0]):.0f} corners {co(c[0]):.0f}, Cb {ce(c[1]):.0f}/{co(c[1]):.0f} Cr {ce(c[2]):.0f}/{co(c[2]):.0f}"
with ThreadPoolExecutor(4) as ex:
    for l in ex.map(one,sys.argv[1:]): print(l,flush=True)
