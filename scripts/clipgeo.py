# clipgeo.py <old.npz> <new.npz>: shift of the fixed pattern in blocks across the picture, then a linear fit: new = offset + scale * old
import sys,numpy as np
from scipy.ndimage import gaussian_filter as g
a,b=(np.load(f)['m'] for f in sys.argv[1:3]); hp=lambda m:np.clip(g(m,1.0)-g(m,6),-3*np.std(g(m,1.0)-g(m,6)),3*np.std(g(m,1.0)-g(m,6)))
A,B=hp(a),hp(b); H,W=A.shape; n=512; r=[]
for cy in np.linspace(n//2+40,H-n//2-40,7).astype(int):
    for cx in np.linspace(n//2+40,W-n//2-40,9).astype(int):
        w=np.hanning(n)[:,None]*np.hanning(n)[None]; s=(slice(cy-n//2,cy+n//2),slice(cx-n//2,cx+n//2)); X=np.fft.fft2((A[s]-A[s].mean())*w); Y=np.fft.fft2((B[s]-B[s].mean())*w)
        c=np.fft.ifft2(Y*np.conj(X)).real; c/=np.sqrt((abs(X)**2).sum()*(abs(Y)**2).sum())/n**2; c=np.fft.fftshift(c); m=c[n//2-70:n//2+71,n//2-70:n//2+71]; iy,ix=np.unravel_index(m.argmax(),m.shape); r.append((cx,cy,ix-70,iy-70,m.max(),m.max()/m.std()))
r=np.array(r); ok=r[:,5]>7; print('blocks with a clear match',ok.sum(),'of',len(r),'median correlation %.3f'%np.median(r[:,4]))
if ok.sum()>=6:
    for nm,p,d in (('across (4080)',0,2),('rows (3072)',1,3)):
        q=r[ok]; k=np.ones(len(q),bool)
        for _ in range(4): f=np.polyfit(q[k,p],q[k,d],1); e=q[:,d]-np.polyval(f,q[:,p]); k=abs(e)<max(1.5,2.5*np.median(abs(e[k])))
        L=(W,H)[p]; print(f'{nm}: scale {1+f[0]:.4f}, shift at the middle {np.polyval(f,L/2):+.1f}, at the edges {np.polyval(f,0):+.1f} / {np.polyval(f,L):+.1f} pixels, used {k.sum()}, spread {np.std(e[k]):.2f}')
