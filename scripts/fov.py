"""fov.py <4:3 photo> <video or photo>... : share of the photo's width and height (landscape) that each video frame covers, by feature matching."""
import sys, subprocess, numpy as np, cv2
def load(p):
    if p.endswith('.mp4'):
        w = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '1.0', '-i', p, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True, check=True).stdout
        i = cv2.imdecode(np.frombuffer(w, np.uint8), 0)
    else: i = cv2.imread(p, 0)
    if i.shape[0] > i.shape[1]: i = cv2.rotate(i, cv2.ROTATE_90_COUNTERCLOCKWISE)
    s = 1600 / i.shape[1]; return cv2.createCLAHE(3).apply(cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))
sift = cv2.SIFT_create(6000); ref = load(sys.argv[1]); H0, W0 = ref.shape; ka, da = sift.detectAndCompute(ref, None)
for p in sys.argv[2:]:
    im = load(p); h, w = im.shape; kb, db = sift.detectAndCompute(im, None)
    g = [m for m, n in cv2.BFMatcher().knnMatch(db, da, k=2) if m.distance < .75*n.distance]
    A, inl = cv2.estimateAffinePartial2D(np.float32([kb[m.queryIdx].pt for m in g]), np.float32([ka[m.trainIdx].pt for m in g]), ransacReprojThreshold=4)
    s = np.hypot(A[0, 0], A[1, 0]); print(f'{p.split("/")[-1]}: {int(inl.sum())}/{len(g)} matches, covers {100*s*w/W0:.1f} % of the width, {100*s*h/H0:.1f} % of the height, turned {np.degrees(np.arctan2(A[1,0], A[0,0])):.1f} deg')
