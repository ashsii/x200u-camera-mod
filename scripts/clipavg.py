# clipavg.py <clip> <out.npz> [frames]: mean and temporal noise of the luma, unrotated
import sys,subprocess,numpy as np
f,o,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); W,H=4080,3072
p=subprocess.Popen(['ffmpeg','-v','error','-noautorotate','-ss','0.7','-i',f,'-frames:v',str(n),'-vf','extractplanes=y,format=gray10le' if 'auto' in f or 's125' in f else 'extractplanes=y','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=1<<24)
ten='auto' in f or 's125' in f; sz=W*H*(2 if ten else 1); s=np.zeros((H,W),np.float32); q=np.zeros((H,W),np.float32); k=0; prev=None
while True:
    b=p.stdout.read(sz)
    if len(b)<sz: break
    a=np.frombuffer(b,np.uint16 if ten else np.uint8).reshape(H,W).astype(np.float32); s+=a
    if prev is not None: d=a-prev; q+=d*d
    prev=a; k+=1
m=s/k; v=q/(k-1)/2; np.savez(o,m=m,v=v); c=(slice(H//4,3*H//4),slice(W//4,3*W//4)); print(f.split('/')[-1],k,'frames, mean %.2f centre %.2f, noise (frame to frame) %.3f centre %.3f'%(m.mean(),m[c].mean(),np.sqrt(v.mean()),np.sqrt(v[c].mean())))
