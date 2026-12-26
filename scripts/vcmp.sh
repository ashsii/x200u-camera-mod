# vcmp.sh <out.png> <video>... : middle frame of each clip side by side, and its mean linear brightness (centre 16:9 part, so 4:3 and 16:9 clips compare)
cd "$(dirname "${BASH_SOURCE[0]}")/../bitdepth"; o=$1; shift; i=0; T="C:/Users/user/AppData/Local/Temp/claude/s/761629999838/scratchpad/vf"; mkdir -p "$T"; rm -f "$T"/*.png
for v in "$@"; do i=$((i+1)); ffmpeg -v error -y -ss 1.5 -i $v -frames:v 1 "$T/$(printf %02d $i).png" & done; wait
../../rawr-x200u/.rawr-tools/uv/uv.exe run --no-project --with pillow --with numpy python -I - "$T" "$o" "$@" <<'PY'
import sys, glob; from PIL import Image; import numpy as np
fs = sorted(glob.glob(sys.argv[1] + '/*.png')); W = 330; ims = []
for f, n in zip(fs, sys.argv[3:]):
    im = Image.open(f).convert('RGB'); w, h = im.size; ims.append(im.resize((W, h*W//w)))
    if h/w < 1.7 and h > w: c = int(h - w*16/9) if w*16/9 <= h else 0; im = im.crop((int((w - h*9/16)/2), 0, int((w + h*9/16)/2), h))    # same centre strip as a 16:9 crop
    a = np.asarray(im.resize((270, 480)), float)/255; l = np.where(a <= .081, a/4.5, ((a + .099)/1.099)**(1/.45)); print(n, (w, h), 'mean 8-bit', (255*a.mean((0, 1))).round(1), 'linear %', (100*l.mean((0, 1))).round(1))
s = Image.new('RGB', (sum(i.width + 8 for i in ims), max(i.height for i in ims)), 'white'); x = 0
for i in ims: s.paste(i, (x, 0)); x += i.width + 8
s.save(sys.argv[2])
PY
