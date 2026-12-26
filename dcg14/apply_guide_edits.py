"""Apply the 15 hal_patcher edits from the PD2454_A_17.2.14.3 setup guide (step 3)."""
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
E=[('seq = struct.pack("<3I", 0xF9009FE0, 0xB9010FE1, 0xF900A7E4)','seq = struct.pack("<3I", 0xF9008FE0, 0xB9012FE1, 0xF900A7E4)'),
('assert (orig_ldarb & 0xFFFFFC1F) == 0x08DFFC05, f"Expected ldarb w5, [xN] before hook, got {hex(orig_ldarb)}"','assert (orig_ldarb & 0xFFFFFC00) == 0x08DFFC00, f"Expected ldarb before hook, got {hex(orig_ldarb)}"\n    guard_reg = (orig_ldarb >> 5) & 0x1F'),
('for scan in range(seq_idx - 0x40, seq_idx, 4):','for scan in range(seq_idx - 0x50, seq_idx, 4):'),
('if da and da[0] == 17:','if da and da[0] == guard_reg:'),
('if dadd and dadd[0] == 17 and dadd[1] == 17 and g_page:','if dadd and dadd[0] == guard_reg and dadd[1] == guard_reg and g_page:'),
('_enc_cbz_x(22, s + 16 * 4, set_long_pc),','_enc_cbz_x(26, s + 16 * 4, set_long_pc),'),
('0xB94002C9,','0xB9400349,'),('0xF94006CB,','0xF940074B,'),
('_enc_adrp(17, restore_pc, guard_vaddr & ~0xFFF),','_enc_adrp(guard_reg, restore_pc, guard_vaddr & ~0xFFF),'),
('_enc_add_imm12(17, 17, guard_vaddr & 0xFFF),','_enc_add_imm12(guard_reg, guard_reg, guard_vaddr & 0xFFF),'),
('0xAA1703E0,','0xAA1B03E0,'),('0x2A1A03E1,','0x2A1303E1,'),('0xAA1403E2,','0xAA1803E2,'),('0xF9404BE3,','0xAA1403E3,'),('0xAA1603E4,','0xAA1A03E4,')]
for a,b in E:
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b,1)
open(p,'w',encoding='utf-8',newline='\n').write(s); print('guide edits applied',len(E))
