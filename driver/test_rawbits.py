"""Emulate both stubs of rawbits_patcher.py. Usage: test_rawbits.py <patched.so>"""
import sys
from unicorn import *; from unicorn.arm64_const import *
d=open(sys.argv[1],'rb').read(); ok=True
def run(start, regs, stops, mem=None):
    m=Uc(UC_ARCH_ARM64,UC_MODE_ARM); m.mem_map(0,0x400000); m.mem_write(0x74000,d[0x74000:0x2f6000]); m.mem_map(0x800000,0x1000)
    for k,v in (mem or {}).items(): m.mem_write(0x800000+k,v.to_bytes(4,'little'))
    for r,v in regs.items(): m.reg_write(r,v)
    hit=[]
    def h(uc,a,s,_):
        if a in stops: hit.append(a); uc.emu_stop()
    m.hook_add(UC_HOOK_CODE,h); m.emu_start(start,0x3ffffc,count=60); return hit[0],m
for mode,width,fmt,flag0,bits,want in [(0x100,4096,32,0,10,0x1edf38),(0x100,4080,32,1,10,0x1edf38),(0x100,8192,32,0,10,0x1edde4),(0x100,4096,35,0,10,0x1edde4),(0,4096,32,0,10,0x1edde4),(0,4096,32,1,0,0x1edf28),(0x200,4096,32,0,10,0x1edde4),(0x100,8192,32,0,0,0x1edf28)]:
    _,m=run(0x1edc14,{UC_ARM64_REG_X8:0x800000,UC_ARM64_REG_X26:mode,UC_ARM64_REG_X24:flag0},{0x1edc18},{8:width,16:fmt})
    w24,w26=m.reg_read(UC_ARM64_REG_X24),m.reg_read(UC_ARM64_REG_X26); assert w26==fmt and w24&1==flag0
    for site in (0x1edddc,0x1edf20):
        got,_=run(site,{UC_ARM64_REG_X23:bits,UC_ARM64_REG_X24:w24,UC_ARM64_REG_X26:w26},{0x1edf38,0x1edde4,0x1edf28})
        r=got==want; ok&=r; print('PASS' if r else 'FAIL',hex(mode),width,fmt,bits,'->',hex(got))
sys.exit(not ok)
