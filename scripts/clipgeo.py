# clipgeo.py <old.npz> <new.npz>: shift of scene and fixed pattern in blocks across the picture, then a linear fit: new = offset + scale * old. 1.0000 = same scale.
# The clips may differ in size, both are cut to the common size around the middle. Then how much of the detail of each size the new clip has (1.00 = the same).
import sys,numpy as np
from scipy.ndimage import gaussian_filter as g
a,b=(np.load(f)['m'] for f in sys.argv[1:3]); H,W=(min(x,y) for x,y in zip(a.shape,b.shape)); print('sizes',*(f'{m.shape[1]}x{m.shape[0]}' for m in (a,b)))
a,b=(m[(m.shape[0]-H)//2:(m.shape[0]+H)//2,(m.shape[1]-W)//2:(m.shape[1]+W)//2] for m in (a,b))
def hp(m): d=g(m,1.0)-g(m,6); s=3*np.std(d); return np.clip(d,-s,s)
A,B=hp(a),hp(b); n=512; r=[]; w=np.hanning(n)[:,None]*np.hanning(n)[None]; f=np.fft.fftfreq(n); R=np.hypot(f[:,None],f[None]); pa=np.zeros((n,n)); pb=np.zeros((n,n))
for cy in np.linspace(n//2+40,H-n//2-40,7).astype(int):
    for cx in np.linspace(n//2+40,W-n//2-40,9).astype(int):
        s=(slice(cy-n//2,cy+n//2),slice(cx-n//2,cx+n//2)); X=np.fft.fft2((A[s]-A[s].mean())*w); Y=np.fft.fft2((B[s]-B[s].mean())*w)
        c=np.fft.ifft2(Y*np.conj(X)).real; c/=np.sqrt((abs(X)**2).sum()*(abs(Y)**2).sum())/n**2; c=np.fft.fftshift(c); m=c[n//2-70:n//2+71,n//2-70:n//2+71]; iy,ix=np.unravel_index(m.argmax(),m.shape)
        def sub(v): d=v[0]-2*v[1]+v[2]; return 0 if d==0 else .5*(v[0]-v[2])/d                          # peak between the pixels
        dy=sub(m[iy-1:iy+2,ix]) if 0<iy<140 else 0; dx=sub(m[iy,ix-1:ix+2]) if 0<ix<140 else 0; r.append((cx,cy,ix-70+dx,iy-70+dy,m.max(),m.max()/m.std()))
        pa+=abs(np.fft.fft2((a[s]-a[s].mean())*w))**2; pb+=abs(np.fft.fft2((b[s]-b[s].mean())*w))**2
r=np.array(r); ok=r[:,5]>7; print('blocks with a clear match',ok.sum(),'of',len(r),'median correlation %.3f'%np.median(r[:,4]))
if ok.sum()>=6:
    for nm,p,d in ((f'across ({W})',0,2),(f'rows ({H})',1,3)):
        q=r[ok]; k=np.ones(len(q),bool)
        for _ in range(4): z=np.polyfit(q[k,p],q[k,d],1); e=q[:,d]-np.polyval(z,q[:,p]); k=abs(e)<max(.3,2.5*np.median(abs(e[k])))
        L=(W,H)[p]; print(f'{nm}: scale {1+z[0]:.5f}, shift at the middle {np.polyval(z,L/2):+.2f}, at the edges {np.polyval(z,0):+.2f} / {np.polyval(z,L):+.2f} pixels, used {k.sum()}, spread {np.std(e[k]):.2f}')
print('detail, new/old by size in pixels:',', '.join(f'{1/hi:.1f}-{1/lo:.1f}: {np.sqrt(pb[(R>=lo)&(R<hi)].sum()/pa[(R>=lo)&(R<hi)].sum()):.3f}' for lo,hi in ((.4,.5),(.3,.4),(.2,.3),(.1,.2),(.04,.1))))
