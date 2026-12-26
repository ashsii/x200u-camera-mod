# sheet.sh <out.png> <in.png>... : put screenshots side by side (360 px wide each)
"$(dirname "${BASH_SOURCE[0]}")/../../rawr-x200u/.rawr-tools/uv/uv.exe" run --no-project --with pillow python -I -c "
import sys
from PIL import Image
a=[Image.open(p).convert('RGB').resize((360,792)) for p in sys.argv[2:]]
w=Image.new('RGB',(370*len(a)-10,792),'white')
for i,x in enumerate(a): w.paste(x,(370*i,0))
w.save(sys.argv[1])" "$@"
