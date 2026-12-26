# hrinfo.py <file>... : size, levels, code range and ISO of DNG and JPG files
import sys,numpy as np,tifffile
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
for f in sys.argv[1:]:
    n=f.replace('\\','/').split('/')[-1]
    if f.lower().endswith('.jpg'):
        i=Image.open(f); e=i._getexif() or {}; print(n,'JPG',i.size,'ISO',e.get(34855),'exp',e.get(33434),'focal',e.get(37386)); continue
    t=tifffile.TiffFile(f); ps=[q for p in t.pages for q in [p]+list(p.pages or [])]
    p=max((q for q in ps if 'PhotometricInterpretation' in q.tags and int(q.tags['PhotometricInterpretation'].value) in (32803,34892)),key=lambda q:q.shape[0]*q.shape[1])
    g=lambda k:(p.tags[k].value if k in p.tags else t.pages[0].tags[k].value if k in t.pages[0].tags else None)
    x=t.pages[0].tags.get('ExifTag'); x=x.value if x else {}; a=p.asarray(); u=np.unique(a[::5]); bl=g('BlackLevel')
    print(n,'DNG',p.shape[::-1],'bits',g('BitsPerSample'),'black',str(bl)[:30],'white',g('WhiteLevel'),'ISO',x.get('ISOSpeedRatings') or x.get('PhotographicSensitivity'),'exp',x.get('ExposureTime'),'focal',x.get('FocalLength'),'codes %d..%d, %d different'%(a.min(),a.max(),len(u)))
