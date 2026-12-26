# strs.py <regex> <file>... : printable strings in binary files that match (like strings | grep -i)
import re, sys
r = re.compile(sys.argv[1].encode(), re.I)
for f in sys.argv[2:]:
    d = open(f, 'rb').read(); s = sorted({m.group() for m in re.finditer(rb'[\x20-\x7e]{5,300}', d) if r.search(m.group())})
    print('==', f, len(s)); [print('  ', x.decode()[:200]) for x in s]
