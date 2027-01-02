# clipavg.py <clip> <out.npz> [frames]: mean and temporal noise of the luma, unrotated. Any size, 8 or 10 bits, both read from the clip
import sys,subprocess,numpy as np
f,o,n=sys.argv[1],sys.argv[2],int((sys.argv+['40'])[3])
W,H,fmt=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,pix_fmt','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(',').split(','); W,H=int(W),int(H); ten='10' in fmt
p=subprocess.Popen(['ffmpeg','-v','error','-noautorotate','-ss','0.7','-i',f,'-frames:v',str(n),'-vf','extractplanes=y,format=gray10le' if ten else 'extractplanes=y','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=1<<24)
sz=W*H*(2 if ten else 1); s=np.zeros((H,W),np.float32); q=np.zeros((H,W),np.float32); k=0; prev=None
while True:
    b=p.stdout.read(sz)
    if len(b)<sz: break
    a=np.frombuffer(b,np.uint16 if ten else np.uint8).reshape(H,W).astype(np.float32); s+=a
    if prev is not None: d=a-prev; q+=d*d
    prev=a; k+=1
assert k>2,'too few frames'
m=s/k; v=q/(k-1)/2; np.savez(o,m=m,v=v); c=(slice(H//4,3*H//4),slice(W//4,3*W//4)); print(f.split('/')[-1],f'{W}x{H}','10-bit' if ten else '8-bit',k,'frames, mean %.2f centre %.2f, noise (frame to frame) %.3f centre %.3f'%(m.mean(),m[c].mean(),np.sqrt(v.mean()),np.sqrt(v[c].mean())))
