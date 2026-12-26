"""Lowest, mean and highest red, green and blue in the middle of the preview. Usage: lev.py <screenshot.png>..."""
import sys
from PIL import Image
for p in sys.argv[1:]:
    im=Image.open(p).convert('RGB').crop((200,600,900,1400)); d=list(im.getdata()); print(p.split('/')[-1],[(min(c),round(sum(c)/len(c),1),max(c)) for c in zip(*d)])

