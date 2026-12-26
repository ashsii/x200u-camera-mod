"""Port hal_patcher.py to PD2454C_A_17.2.13.3.W10.
Here InitializeOverrideSession keeps this=x23, cameraId=w20, callbacks=x27, priv=x26, streamConfig=x22, and x20 stops
holding the guard address right after the ldarb (mov w20, w1), so the stub reloads the guard through x17 only."""
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
E=[('seq = struct.pack("<3I", 0xF9009FE0, 0xB9010FE1, 0xF900A7E4)','seq = struct.pack("<4I", 0x2A0103F4, 0xF90093E0, 0xB9013FE1, 0xF900A7E4)  # mov w20,w1; str x0; str w1; str x4'),
('hook_off = seq_idx + 8  # `str x4, [sp, #0x148]`','hook_off = seq_idx + 12  # `str x4, [sp, #0x148]`'),
('assert (orig_ldarb & 0xFFFFFC1F) == 0x08DFFC05, f"Expected ldarb w5, [xN] before hook, got {hex(orig_ldarb)}"','assert orig_ldarb == 0x08DFFE85, f"Expected ldarb w5, [x20] before hook, got {hex(orig_ldarb)}"'),
('if da and da[0] == 17:','if da and da[0] == 20:'),
('if dadd and dadd[0] == 17 and dadd[1] == 17 and g_page:','if dadd and dadd[0] == 20 and dadd[1] == 20 and g_page:'),
('        orig_ldarb,                                          # 41: ldarb w5, [x17]','        0x08DFFE25,                                          # 41: ldarb w5, [x17]'),
('0x2A1A03E1,                                          # 43: mov   w1, w26','0x2A1403E1,                                          # 43: mov   w1, w20'),
('0xAA1403E2,                                          # 44: mov   x2, x20','0xAA1B03E2,                                          # 44: mov   x2, x27'),
('0xF9404BE3,                                          # 45: ldr   x3, [sp, #0x90]','0xAA1A03E3,                                          # 45: mov   x3, x26')]
for a,b in E:
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b,1)
open(p,'w',encoding='utf-8',newline='\n').write(s); print('edits',len(E))
