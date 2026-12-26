# ev.py <dmesg text> : frame starts, ends and errors of the camera receiver, ms from the first one
import re,sys
z=None; out=[]
for l in open(sys.argv[1],errors='replace'):
    k=re.match(r'\[ *(\d+\.\d+)\]',l); t=float(k[1])*1000 if k else None
    m=re.search(r'IRQ (\w+) INFO_INPUT_(SOF|EOF) timestamp: \[(\d+):(\d+)\]',l); e=None
    if m: e=m[1]+' '+m[2]
    elif 'IMAGE_SIZE_VIOLATION' in l: e='SIZE VIOLATION'
    elif 'Actual[h' in l: e=re.search(r'Actual\[(.*?)\]',l)[1]+' ('+(re.search(r'name: (\w+)',l) or ['','?'])[1]+')'
    elif 'Frame Size Error' in l: e='size'
    elif re.search(r'print_format_measure_info.*res \[',l): e='measured '+re.search(r'name: (\w+)',l)[1]
    elif 'image_size' in l.lower() or 'wm' in l.lower() and 'violation' in l.lower(): e=l.strip()[-120:]
    if e and t:
        z=z or t; out.append(f'{t-z:.1f} {e}')
print('   '+' | '.join(out[:26]))
