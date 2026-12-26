import sys
from capstone import *
b=open(sys.argv[1],'rb').read(); a,z=int(sys.argv[2],16),int(sys.argv[3],16)
for i in Cs(CS_ARCH_ARM64,CS_MODE_ARM).disasm(b[a:z],a): print(hex(i.address),i.bytes[::-1].hex(),i.mnemonic,i.op_str)
