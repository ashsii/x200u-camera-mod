"""exp_gain.py <stock dir> <out dir> <first mode> : experiment, the 16x gain correction of gain_patcher.py for another pair of modes (first, first+1)"""
import sys, importlib.util
from pathlib import Path
sp=importlib.util.spec_from_file_location('gp',Path(__file__).parent/'gain_patcher.py'); G=importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
for n in ('com.qti.sensor.imx06c.so','com.qti.sensor.imx06c_wide.so'):
    s,m,p=G.JOBS[n]; G.JOBS[n]=(s,int(sys.argv[3]),p); b,o=G.build(n,(Path(sys.argv[1])/n).read_bytes()); (Path(sys.argv[2])/n).write_bytes(b); print(n,'modes',sys.argv[3],int(sys.argv[3])+1)
