# which copy of a function does each loaded library call? reads GOT slots of the running camera provider (read-only)
import subprocess,sys,struct,re
from elftools.elf.elffile import ELFFile
A=sys.argv[1]; sym=sys.argv[2]; W=sys.argv[3]
def sh(c): return subprocess.run([A,'exec-out',f"su -c '{c}'"],capture_output=True).stdout
pid=sh('pidof vendor.qti.camera.provider-service_64').decode().split()[0]
M=[(int(m[1],16),int(m[2],16),int(m[3],16),m[4]) for m in re.finditer(r'([0-9a-f]+)-([0-9a-f]+) \S+ ([0-9a-f]+) \S+ \d+ +(\S+)',sh(f'cat /proc/{pid}/maps').decode())]
base={}
for a,b,o,n in M:
    if o==0 and 'r--s' not in n: base.setdefault(n.split('/')[-1],[]).append(a)
for f in sys.argv[4:]:
    e=ELFFile(open(W+'/'+f,'rb')); ds=e.get_section_by_name('.dynsym')
    slot=[r['r_offset'] for s in e.iter_sections() if s['sh_type']=='SHT_RELA' for r in s.iter_relocations() if r['r_info_type'] in(1026,1025) and sym in ds.get_symbol(r['r_info_sym']).name]
    for bs in base.get(f,[]):
        for s in slot[:1]:
            ad=bs+s; d=sh(f'dd if=/proc/{pid}/mem bs=4096 skip={ad//4096} count=1 2>/dev/null')
            if len(d)<4096: continue
            v=struct.unpack_from('<Q',d,ad%4096)[0]; hit=[(n.split('/')[-1],hex(v-a+o)) for a,b,o,n in M if a<=v<b]; print(f,hex(ad),'->',hex(v),hit)
