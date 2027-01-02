"""x200u-camera-mod: Pro photo (UIMode 16) and Pro video (UIMode 51) use the ordinary 4:3 14-bit sensor modes that
driver/plain_modes.py adds. Up to 30 fps photo and video have their own mode: video reads
3024 rows (driver/video_rows.py), photo 3072. The usecases PRO14V_30 and PRO14_30 tell them apart by the ratio of the mode (width * 1000 / height:
4096x3024 is 1354, 4080x3024 1349, 4096x3072 1333, 4080x3072 1328). "Ratio" in a usecase accepts everything within 49 (sensormode_match_ratio in
libVivoModeSelector.so), so the numbers below are not ratios of a mode: VROWS accepts 1341 to 1439, PROWS 1246 to 1344. The front camera keeps vivo's 10-bit modes, for video its own copy with 3024 rows. LOG keeps vivo's DCG modes; 8K and 120/240 fps keep their own rules.
Usage: patch_selector.py dcg14/stock/etc/PD2454.json driver/stage/etc/PD2454.json"""
import json, re, sys
t = open(sys.argv[1], encoding='utf-8').read()
def load(s):
    s = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or '', s, flags=re.S)
    return json.loads(re.sub(r',(\s*[}\]])', r'\1', s))
load(t)
def sub(pat, rep, n):
    global t
    t, k = re.subn(pat, rep, t); assert k == n, (pat[:60], k)
ui = lambda v: r'("Type": "UIMode",\s*"Condition": \["int", "==%d"\],\s*"Result": )' % v
sub(ui(16) + r'"PHOTO_V2H2"', r'\1"PRO14_30_V2H2"', 1); sub(ui(16) + r'"PHOTO"', r'\1"PRO14_30"', 1)
i = t.index('//非后置200M摄像头'); a, c = t[:i], t[i:]                 # telephoto rules / other lenses
def one(s, pat, rep):
    s, k = re.subn(pat, rep, s); assert k == 1, (pat[:60], k); return s
# High Resolution in Pro photo keeps stock's 10-bit preview mode on every lens (tag advance_fullsize=1). The sensors have no 14-bit 50 MP mode, and only from
# stock's mode can they switch to 50 MP for the photo without stopping; from the 14-bit mode the photo fails or the camera service crashes.
hr = lambda r: '''
{ "Type": "Tag", "Parameter": ["vivo.control", "advance_fullsize"], "Condition": ["int", "==1"], "Result": "%s" },''' % r
m = re.search(ui(16) + r'"PRO14_30_V2H2",\s*"UsecaseSelector": \[', a); assert m; a = a[:m.end()] + hr('PHOTO_V2H2') + a[m.end():]
k = c.index('"Result": "PRO14_30"'); m = re.compile(r'"Type": "Camera ID",\s*"Condition": \["int", "==0", "==2"\],\s*"UsecaseSelector": \[').search(c, k); assert m and m.start() - k < 200
c = c[:m.end()] + '''
{ "Type": "Tag", "Parameter": ["vivo.control", "advance_fullsize"], "Condition": ["int", "==1"], "Result": "PHOTO", "UsecaseSelector": [
  { "Type": "Tag", "Parameter": ["vcf.parameter", "seamlessMode"], "Condition": ["int", "==2", "==259"], "Result": "DNGHWREMOSAIC", "UsecaseSelector": [
    { "Type": "Tag", "Parameter": ["vivo.control", "is_ProRaw_on"], "Condition": ["int", "==1"], "Result": "SATREMOSAIC" }] }] },''' + c[m.end():]
FRONT = "@FRONT@"                                                      # replaced below, at the end of that list
j = [m.end() for m in re.finditer(ui(51) + r'"VIDEO_V2H2"', a)]; assert len(j) == 1
h, a = a[:j[0]], a[j[0]:]
a = one(a, ui(51) + r'"VIDEO1610_V2H2"', r'\1"PRO14V_30_V2H2"')
a = re.sub(r'("Type": "FrameRate",\s*"Condition": \["int", "==60", "==50"\],\s*"Result": )"VIDEO16960_V2H2"', r'\1"PRO14_60_V2H2"', a, count=1); assert '"PRO14_60_V2H2"' in a
c = one(c, ui(51) + r'"VIDEO1610"', r'\1"PRO14V_30"')
# front video up to 30 fps: after vivo's own rules for cameras 1 and 4, so that it wins. Not tied to the ratio of the request: the driver asks a second time with the size of the mode
c = one(c, r'("Type": "Camera ID",\s*"Condition": \["int", "==1",\s*"==4"\],\s*"Result": "VIDEO1610",\s*"UsecaseSelector": \[)', lambda m: m.group(0) + FRONT)
# front camera (Camera ID 1): its sensor only has 10-bit modes. Asking for a 14-bit one gives mode 0 (50 MP at 10 fps), which crashes the driver.
# The photo in High Resolution (SCENARIO 2) does want mode 0: the same rule as in vivo's own photo mode (UIMode 1)
c = one(c, ui(16) + r'"PRO14_30",\s*"UsecaseSelector": \[', lambda m: m.group(0) + '''
{ "Type": "Camera ID", "Condition": ["int", "==1"], "Result": "PHOTO", "UsecaseSelector": [
  { "Type": "SCENARIO", "Condition": ["int", "==2"], "Result": "REMOSAIC" }] },''')
rule = '''
{ "Type": "Camera ID", "Condition": ["int", "==1"], "Result": "4k60" },
{ "Type": "UIMode", "Condition": ["int", "==51"], "Result": "PRO14_60", "UsecaseSelector": [
  { "Type": "Tag", "Parameter": ["org.codeaurora.qcamera3.sessionParameters", "EnableSHDR"], "Condition": ["int", "==1"], "Result": "DCGHDR60_LOG" }] },'''
m = re.search(r'"Type": "FrameRate",\s*"Condition": \["int", "==60", "==50"\],\s*"Result": "VIDEO161060",\s*"UsecaseSelector": \[', c); assert m
c = c[:m.end()] + rule + c[m.end():]
t = h + a + c
k = t.index(FRONT); t = t.replace(FRONT, ''); e, n = k, 1              # the end of the list that starts at k
while n: n += {'[': 1, ']': -1}.get(t[e], 0); e += 1
e -= 1; i = len(t[:e].rstrip()); t = t[:i] + (',' if t[i-1] != ',' else '') + '''
{ "Type": "UIMode", "Condition": ["int", "==51"], "UsecaseSelector": [
  { "Type": "Camera ID", "Condition": ["int", "==1"], "Result": "FRONTV_30" }] }''' + t[i:]
VROWS, PROWS = 1390, 1295
for w, h, r in ((4096, 3024, VROWS), (4080, 3024, VROWS), (4096, 3072, PROWS), (4080, 3072, PROWS)): assert [abs(w * 1000 // h - x) <= 49 for x in (VROWS, PROWS)] == [r == VROWS, r == PROWS]
d = f'"FRONTV_30": [{{"FrameRate": 30}}, {{"Ratio": {VROWS}}}, {{"Property": "Binning"}}],\n'
for w, r in (('PRO14_30', PROWS), ('PRO14V_30', VROWS)):
    p = '{"FrameRate": 30}, {"Property": "RAW14"}, {"Property": "Ratio4_3"}, {"Property": "FullFOV"}, {"Property": "VIDEOSURPEREIS"}'
    d += f'"{w}": [{p}, {{"Ratio": {r}}}, {{"Property": "Binning"}}],\n"{w}_V2H2": [{p}, {{"Ratio": {r}}}, {{"Property": "V2H2"}}, {{"Property": "isInternalTele"}}],\n'
d += '"PRO14V_30_V2H2_ExternalTele": [{"FrameRate": 30}, {"Property": "Ratio4_3"}, {"Property": "FullFOV"}, {"Property": "V2H2"}, {"Property": "isExternalTele"}],\n'
for f in (30, 60):
    p = f'{{"FrameRate": {f}}}, {{"Property": "RAW14"}}, {{"Property": "Ratio4_3"}}, {{"Property": "FullFOV"}}, {{"Property": "VIDEOSURPEREIS"}}'
    if f == 60: d += f'"PRO14_{f}": [{p}, {{"Property": "Binning"}}],\n"PRO14_{f}_V2H2": [{p}, {{"Property": "V2H2"}}, {{"Property": "isInternalTele"}}],\n'
    # teleconverter: its sensor file has no 14-bit 4:3 mode, so it keeps vivo's 10-bit 4:3 ones
    q = '{"Property": "FullFOV"}, {"Property": "V2H2"}' if f == 30 else '{"Property": "VIDEOSURPEREIS"}, {"Property": "FullFOV"}'
    d += f'"PRO14_{f}_V2H2_ExternalTele": [{{"FrameRate": {f}}}, {{"Property": "Ratio4_3"}}, {q}, {{"Property": "isExternalTele"}}],\n'
sub(r'("DCGHDR30_LOG": \[\{)', lambda m: d + m.group(1), 1)
load(t); open(sys.argv[2], 'w', encoding='utf-8', newline='\n').write(t); print('ok')
