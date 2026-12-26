# poke.py <lib.so> <vaddr>=<hex word>[,<expected old word>] ... : change single instructions of the running camera driver in memory only (gone after a driver restart). "poke.py <lib> <vaddr>:<len>" reads.
import subprocess,sys,struct,re,os
A=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../rawr-x200u/.rawr-tools/platform-tools/adb.exe'))
def sh(c): return subprocess.run([A,'exec-out',f"su -c '{c}'"],capture_output=True).stdout
pid=sh('pidof vendor.qti.camera.provider-service_64').decode().split()[0]
M=[(int(m[1],16),int(m[3],16),m[4]) for m in re.finditer(r'([0-9a-f]+)-([0-9a-f]+) ..?.p ([0-9a-f]+) \S+ \d+ +(\S+)',sh(f'cat /proc/{pid}/maps').decode())]
base=min(a for a,o,n in M if n.endswith('/'+sys.argv[1]) and o==0)
def rd(a,n): d=sh(f'dd if=/proc/{pid}/mem bs=4096 skip={a//4096} count={(a%4096+n-1)//4096+1} 2>/dev/null')[a%4096:][:n]; assert len(d)==n,(hex(a),len(d)); return d
for q in sys.argv[2:]:
    if '=' not in q: a,n=q.split(':'); print(q,rd(base+int(a,16),int(n,0)).hex(' ',4)); continue
    a,v=q.split('='); v,_,old=v.partition(','); a=base+int(a,16); b=rd(a,4)[::-1].hex(); assert not old or b==old.lower().zfill(8),('differs',b)
    o=''.join('\\%03o'%x for x in bytes.fromhex(v.zfill(8))[::-1]); sh(f'printf "{o}" | dd of=/proc/{pid}/mem bs=1 seek={a} conv=notrunc 2>/dev/null'); r=rd(a,4)[::-1].hex(); print(q,b,'->',r,'OK' if r==v.zfill(8) else 'FAILED')
