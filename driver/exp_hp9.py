# exp_hp9.py <base.bin> <out.bin> <exp_regs.py> <mode> <llp> <fll> [extra exp_regs changes] : one 85 mm mode with another row and frame length, header and registers. Environment HFPS = frame rate written to the header
import os,struct,sys,subprocess,zlib
src,out,ex,mode,llp,fll,*more=sys.argv[1:]; mode,llp,fll=int(mode),int(llp),int(fll)
subprocess.run([sys.executable,'-I',ex,src,out,str(mode),str(mode),f'342={llp:x}',f'340={fll:x}',*more],check=True)
b=bytearray(open(out,'rb').read()); u=lambda o:struct.unpack_from('<I',b,o)[0]
secs={u(u(0xA0)+i*12):u(0xA0)+i*12 for i in range(u(0xA4))}; ts,tz,do=u(secs[3]+4),u(secs[3]+8),u(secs[1]+4)
T={u(ts+k*16):u(ts+k*16+4) for k in range(tz//16)}; o=do+T[35]+mode*0x1A0
old=(u(o+0x2c),u(o+0x30),struct.unpack_from('<d',b,o+0x48)[0]); mul=next((int(x[4:],16) for x in more if x.startswith('306=')),313); fps=old[2]*old[0]*old[1]/(llp*fll)*mul/313; fps=float(os.environ.get('HFPS') or fps)
op=next((int(x[4:],16) for x in more if x.startswith('30e=')),140); pc=u(o+0x3c); struct.pack_into('<I',b,o+0x3c,round(pc*op/140)); struct.pack_into('<2I',b,o+0x2c,llp,fll); struct.pack_into('<d',b,o+0x48,fps); struct.pack_into('<I',b,len(b)-4,zlib.crc32(bytes(b[:-4]))); open(out,'wb').write(b)
print(f'header line {old[0]}->{llp} frame {old[1]}->{fll} fps {old[2]:.2f}->{fps:.2f} link {pc}->{u(o+0x3c)}')
