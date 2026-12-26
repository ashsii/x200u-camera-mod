import sys
from PIL import Image
for f in sys.argv[1:]:
    e = Image.open(f).getexif(); x = e.get_ifd(0x8769); print(f, 'focal', x.get(37386), 'eq', x.get(41989), 'ISO', x.get(34855), 'time', x.get(33434), 'f/', x.get(33437), 'flash', x.get(37385))
