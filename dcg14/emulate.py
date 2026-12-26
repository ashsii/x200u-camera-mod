"""Run the hooked prologue of InitializeOverrideSession, stock vs patched, and compare every live register."""
import sys,struct
from unicorn import *; from unicorn.arm64_const import *
sys.path.insert(0,'tools-orig'); import hal_patcher as H
SELB=0x7100000000; OVRB=0x7200000000; HEAP=0x7300000000; STK=0x7400000000; TLS=0x7500000000
X=[globals()[f'UC_ARM64_REG_X{i}'] for i in range(29)]
sel=open('stage/com.qti.chiusecaseselector.so','rb').read(); si=H.analyze_chi_selector(open('stock/com.qti.chiusecaseselector.so','rb').read())
def load(uc,base,b):
    ph=H._parse_elf64_phdrs(b); top=max(p[4]+p[6] for p in ph if p[1]==1); uc.mem_map(base,(top+0xffff)&~0xffff)
    for p in ph:
        if p[1]==1: uc.mem_write(base+p[4],b[p[3]:p[3]+p[5]])
def run(path,fmts,start='LONG',mapret='real',null=False,cam=2):
    b=open(path,'rb').read(); uc=Uc(UC_ARCH_ARM64,UC_MODE_ARM); load(uc,OVRB,b); load(uc,SELB,sel)
    for a in (HEAP,STK,TLS): uc.mem_map(a,0x100000)
    s16=SELB+si.sink16_name_off; uc.mem_write(s16,struct.pack('<Q',SELB+(si.raw_long_str_vaddr if start=='LONG' else si.raw_out_str_vaddr)))
    uc.mem_write(OVRB+0x62aa60,b'\1'); cfg=HEAP+0x1000; arr=HEAP+0x2000
    uc.mem_write(cfg,struct.pack('<IIQ',len(fmts),0,arr))
    for i,f in enumerate(fmts): st=HEAP+0x3000+i*0x100; uc.mem_write(arr+8*i,struct.pack('<Q',st if f is not None else 0)); uc.mem_write(st,struct.pack('<IIII',0,4096,3072,f or 0))
    uc.mem_write(HEAP+0x100+0x1a80,struct.pack('<Q',HEAP+0x8000)); uc.mem_write(TLS+0x28,struct.pack('<Q',0x1122334455))
    for i,r in enumerate(X): uc.reg_write(r,0xA0000000+i)
    for r,v in ((0,HEAP+0x100),(1,cam),(2,HEAP+0x5000),(3,HEAP+0x6000),(4,0 if null else cfg)): uc.reg_write(X[r],v)
    uc.reg_write(UC_ARM64_REG_SP,STK+0x80000); uc.reg_write(UC_ARM64_REG_TPIDR_EL0,TLS); uc.reg_write(UC_ARM64_REG_X30,0xDEAD0000)
    calls=[]
    def h(u,a,sz,_):
        if a==OVRB+0x58ca70:
            calls.append(1)
            for i in range(19): u.reg_write(X[i],0xBAD0000+i)      # a real call trashes caller-saved registers
            u.reg_write(X[0],{'real':SELB+si.usecase_map_vaddr,'empty':OVRB+0x654220,'null':0}[mapret]); u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_X30))
    uc.hook_add(UC_HOOK_CODE,h); uc.emu_start(OVRB+0x3d82f4,OVRB+0x3d8364,count=2000)
    assert uc.reg_read(UC_ARM64_REG_PC)==OVRB+0x3d8364
    live={f'x{i}':uc.reg_read(X[i]) for i in list(range(0,6))+list(range(19,29))}; live['sp']=uc.reg_read(UC_ARM64_REG_SP); live['x29']=uc.reg_read(UC_ARM64_REG_X29)
    fr=bytes(uc.mem_read(live['sp'],0x13a0)); nm=struct.unpack('<Q',uc.mem_read(s16,8))[0]-SELB
    return live,fr,{si.raw_long_str_vaddr:'RAW_LONG_OUT',si.raw_out_str_vaddr:'RAW_OUT'}[nm],len(calls)
ok=True
for name,f,kw,want in [('stock preview+jpeg',[0x23,0x21],{},'RAW_LONG_OUT'),('RAWR raw16',[0x23,0x20],{},'RAW_OUT'),('raw16 first',[0x20,0x23],{},'RAW_OUT'),('stock after RAWR',[0x22,0x36],{'start':'OUT'},'RAW_LONG_OUT'),
 ('null stream entry',[None,0x20],{},'RAW_OUT'),('no streams',[],{'start':'OUT'},'RAW_LONG_OUT'),('null config',[0x20],{'null':True},'RAW_LONG_OUT'),('empty map',[0x20],{'mapret':'empty'},'RAW_LONG_OUT'),('null map',[0x20],{'mapret':'null'},'RAW_LONG_OUT')]:
    a=run('stock/hw/com.qti.chi.override.so',f,**kw); b=run('stage/hw/com.qti.chi.override.so',f,**kw)
    d={k:(hex(a[0][k]),hex(b[0][k])) for k in a[0] if a[0][k]!=b[0][k]}; good=not d and a[1]==b[1] and b[2]==want and b[3]==1; ok&=good
    print('PASS' if good else 'FAIL',name,'->',b[2],'register differences:',d or 'none','stack same:',a[1]==b[1])
print('ALL PASS' if ok else 'FAILED')
