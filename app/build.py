"""Build the patched stock camera APK. Usage: build.py <work dir> <stock.apk> <out.apk>

<work dir>/c2 = apktool-decoded classes2.dex, <work dir>/c3 = apktool-decoded classes3.dex from patch.py (open gate sizes),
<work dir>/dex/classes.dex = compiled app/src. Adds hooks to classes2 and classes3, adds app/src as classes8.dex.
All other zip entries keep their exact bytes and offsets; new code is appended."""
import os, re, struct, subprocess, sys, zipfile, zlib
W, STOCK, OUT = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(W, 'c2', 'smali'); S3 = os.path.join(W, 'c3', 'smali')
PRO = 'Lx200ucameramod/Pro;->'; ISM = 'Lcom/android/camera/setting/api/ISettingManager;'
SC = 'com/android/camera/setting/SettingCameraCharacteristicsManager'; SIZE = 'Landroid/util/Size;'; RECT = 'Landroid/graphics/Rect;'

def method(path, sig, fn, S=S):
    """Apply fn(body) to the one method whose .method line contains sig."""
    f = os.path.join(S, path + '.smali'); t = open(f, encoding='utf-8').read()
    m = [x for x in re.finditer(r'(?ms)^\.method [^\n]*\n.*?^\.end method', t) if sig in x.group().split('\n', 1)[0]]
    assert len(m) == 1, (path, sig, len(m)); a, b = m[0].span(); new = fn(m[0].group())
    assert new != m[0].group(), (path, sig, 'unchanged')
    open(f, 'w', encoding='utf-8', newline='\n').write(t[:a] + new + t[b:]); print('hook', path, sig)

def enter(code):
    """Insert code at method entry."""
    def fn(body):
        i = re.search(r'(?m)^\.method[^\n]*\n\s*\.locals \d+\n(?:\s*\.(?:param|annotation)[\s\S]*?\.end (?:param|annotation)\n)*', body).end()
        return body[:i] + '\n    ' + code.strip().replace('\n', '\n    ') + '\n' + body[i:]
    return fn

def early(getmgr, call, ret):
    """At method entry: r = Pro.call(manager); if (r != null) return r;"""
    def fn(body):
        n = int(re.search(r'\.locals (\d+)', body).group(1)); assert n >= 1
        code = f'\n    move-object/from16 v0, p0\n    iget-object v0, v0, {getmgr}\n    invoke-static {{v0}}, {PRO}{call}({ISM}){ret}\n    move-result-object v0\n    if-eqz v0, :x200ucameramod_stock\n    return-object v0\n    :x200ucameramod_stock\n'
        i = re.search(r'(?m)^\.method[^\n]*\n\s*\.locals \d+\n(?:\s*\.(?:param|annotation)[\s\S]*?\.end (?:param|annotation)\n)*', body).end()
        return body[:i] + code + body[i:]
    return fn

def one(fn):                                                       # these methods have no free register
    return lambda b: fn(b.replace('    .locals 0\n', '    .locals 1\n', 1))

mset = f'L{SC};->mSetting:Lcom/android/camera/setting/SettingManager;'
method('r9/i', ' l0(Landroid/util/Size;Z)', early('Lw8/a;->q:' + ISM, 'videoSize', SIZE))
method(SC, ' getVideoVideoFilmSize(', early(mset, 'videoSize', SIZE))
method(SC, ' getPreviewSize(Lcom', early(mset, 'previewSize', SIZE))
method(SC, ' getDefaultPreviewArea(', early(mset, 'previewArea', RECT))

def dng(b):
    x = '    invoke-direct {v2, v3, v4}, Landroid/hardware/camera2/DngCreator;-><init>('; assert b.count(x) == 1
    return b.replace(x, f'    invoke-static {{p1, v3, v4}}, {PRO}dng(Lcom/android/camera/storage_ext/photo/bundle/RawPhotoStorageBundle;Landroid/hardware/camera2/CameraCharacteristics;Landroid/hardware/camera2/CaptureResult;)Landroid/hardware/camera2/CameraCharacteristics;\n\n    move-result-object v3\n\n' + x)
method('com/android/camera/storage_ext/photo/request/e', ' k(Lcom', dng)

# SuperRAW off: menu entry removed, its value never matches, and the Landscape mode shortcut hidden.
def menus(b):
    m = re.findall(r'invoke-virtual \{(\w+)\}, (Lcom/android/camera/setting/preference/UIListPreference;)->reloadValues\(\)V', b); assert len(m) == 1
    x = f'    invoke-virtual {{{m[0][0]}}}, {m[0][1]}->reloadValues()V'; assert b.count(x) == 1
    return b.replace(x, f'    invoke-static {{{m[0][0]}}}, {PRO}rawMenu({m[0][1]})V\n\n' + x)
method('com/android/camera/setting/SettingSupportManager', ' resetAdvanceRAWCloseToJPG(', menus)
method('com/android/camera/featureconfig/configuration/scenery/SceneryConfiguration', ' isSupportSideSrawButton(', lambda b: re.sub(r'(?m)^\s*iget-boolean p0,.*$', '    const/4 p0, 0x0', b))
f = os.path.join(S, 'i4/a.smali'); t = open(f).read(); assert t.count('= "2"') == 1; open(f, 'w', newline='\n').write(t.replace('= "2"', '= "x200u-camera-mod-off"'))


# RAW+JPG and RAW (only the DNG) in Pro photo (Raw.java). d = PhotoSavingRequest, e = RawPhotoSavingRequest, f = ThumbnailSavingRequest.
RW = 'Lx200ucameramod/Raw;->'; REQ = 'com/android/camera/storage_ext/photo/request/'; D = f'L{REQ}d;'; BUN = 'Lcom/android/camera/storage_ext/photo/bundle/PhotoStorageBundle;'
CP = 'Lcom/android/camera/setting/api/CameraPreference;'; UL = 'Lcom/android/camera/setting/preference/UIListPreference;'; TOP = 'com/android/camera/advanced/ui/commonui/topui/'
def swap(a, b, n=1):
    def fn(t): assert t.count(a) == n, (a, t.count(a)); return t.replace(a, b)
    return fn
method(UL[1:-1], ' getCurrentItem()Ljava/util/HashMap;', enter(f'invoke-static {{p0}}, {RW}item({UL})Ljava/util/HashMap;\nmove-result-object v0\nif-eqz v0, :x200ucameramod_stock\nreturn-object v0\n:x200ucameramod_stock'))
def pick(b):
    b, n = re.subn(r'(invoke-static \{p2\}, Ljava/lang/String;->valueOf\(Ljava/lang/Object;\)Ljava/lang/String;\n(?:\s*\.line \d+\n|\s*\n)*\s*move-result-object p2\n)', rf'\1\n    invoke-static {{p1, p2}}, {RW}pick({CP}Ljava/lang/String;)Ljava/lang/String;\n\n    move-result-object p2\n', b); assert n == 1, n; return b
method(TOP + 'extension/domain/wrappers/MenuStateWrapper_ProRaw', ' changeSetting(', pick)
def button(b):
    b, n = re.subn(r'(?m)^(    invoke-virtual \{p0, \w+, \w+, v2\}, (L[\w/]+/AbstractViewPresenter;)->initButton\(.*)$', rf'\1\n\n    iget-object v0, p0, \2->mView:Landroid/view/View;\n\n    invoke-static {{v0, p0}}, {RW}button(Landroid/view/View;L{TOP}presenters/RawPresenter;)V', b); assert n == 2, n; return b
for m in (' update()V', ' onSettingChanged('): method(TOP + 'presenters/RawPresenter', m, button)
def last(b): a, k, z = b.rpartition('    return-void\n'); assert k; return f'{a}    invoke-static {{p0}}, {RW}made({D})V\n\n{k}{z}'
method(REQ + 'd', f' <init>({BUN}Ltd/j;)V', last)
method(REQ + 'd', f' preAddImageToMediaStore({BUN})', enter(f'invoke-static {{p0}}, {RW}skip({D})Z\nmove-result v0\nif-eqz v0, :x200ucameramod_go\nconst/4 v0, 0x0\nreturn-object v0\n:x200ucameramod_go'))
method(REQ + 'd', ' saveImageSyncIfNeed()V', enter(f'invoke-static {{p0}}, {RW}skip({D})Z\nmove-result v0\nif-eqz v0, :x200ucameramod_go\nreturn-void\n:x200ucameramod_go'))
for c in 'df': method(REQ + c, ' notifyStoreResult()V', enter(f'invoke-static {{p0}}, {RW}done({D})Z\nmove-result v0\nif-eqz v0, :x200ucameramod_go\nreturn-void\n:x200ucameramod_go'))
MOD = 'Lcom/android/camera/storage_ext/model/StorageCompleteModel;'
def dngdone(b): a, k, z = b.rpartition('    return-void\n'); return swap('    const/4 p0, 0x0\n', '    const/4 v0, 0x0\n')(a).replace(f'{{p1, p0}}, {MOD}->M(Z)V', f'{{p1, v0}}, {MOD}->M(Z)V') + f'    invoke-static {{p0, p1}}, {RW}dng({D}{MOD})V\n\n{k}{z}'
method(REQ + 'e', ' fillStorageCompleteModelData(', one(dngdone))
f = os.path.join(S, 'com/android/camera/module/photobase/k.smali'); t = open(f, encoding='utf-8').read(); x = '.field protected mThumbnailAddition:'; assert t.count(x) == 1; open(f, 'w', encoding='utf-8', newline='\n').write(t.replace(x, '.field public mThumbnailAddition:'))
SUP = f'    invoke-super {{p0}}, {D}->onImageSaveComplete()V\n'
method(REQ + 'e', ' onImageSaveComplete()V', swap(SUP, SUP + f'\n    invoke-static {{p0}}, {RW}saved({D})V\n'))
def path(b):
    x = 'invoke-virtual {p1}, Lcom/android/camera/storage_ext/photo/bundle/BasicStorageBundle;->d()Ljava/lang/String;'; a, k, z = b.rpartition(x); assert b.count(x) == 3
    return a + f'invoke-static {{p1}}, {RW}path({BUN})Ljava/lang/String;' + z
method('com/android/camera/module/photobase/a0', f' O2({BUN})V', path)
# at app start the gallery button shows the newest photo; stock looks only for JPGs. With a DNG and a JPG of the same second the JPG comes first (sorted by name).
method('com/android/camera/addition/thumbnail/ThumbnailHelper', ' getLastImageThumbnail(', swap(r"mime_type=\'image/jpeg\' AND", r"mime_type IN (\'image/jpeg\',\'image/x-adobe-dng\') AND"))
for c in ('a', 'b', 'd', 'e', 'f', 'SnapShotPhotoSavingRequest', 'AIVisionMotionPhotoSaveRequest'):      # members Raw.java uses
    f = os.path.join(S, REQ + c + '.smali'); t = open(f, encoding='utf-8').read(); t, n = re.subn(r'(?m)^(\.method )protected( abstract)?( fillStorageCompleteModelData\()', r'\1public\2\3', t); assert n == 1, (c, n)
    if c == 'd':
        t, n = re.subn(r'(?m)^(\.field )protected( (?:mCallback|storageCompleteModel|mPhotoStorageBundle):)', r'\1public\2', t); assert n == 3, n
        t = t.replace('\n# direct methods\n', '\n.field public x200uShot:Ljava/lang/Object;\n\n\n# direct methods\n', 1); assert 'x200uShot' in t
    open(f, 'w', encoding='utf-8', newline='\n').write(t)

# High Resolution in Pro photo: tell the photo engine whether the format is RAW (property debug.x200u-camera-mod.raw50). With RAW, driver/vas_patcher.py then takes
# real 50 MP frames at every ISO; stock does so only up to ISO 500.
method('q3/d', ' o()Lcom/android/camera/cameradevice/api/param/SessionParam;', lambda b: b.replace('    return-object v0\n',
    '    invoke-static {v0}, Lx200ucameramod/Iq;->raw50(Lcom/android/camera/cameradevice/api/param/SessionParam;)V\n    return-object v0\n').replace(    # p0 is reused at the end, so the mode's id is read at the start
    f'    iget-object v1, p0, Lw8/a;->q:{ISM}\n', f'    iget-object v1, p0, Lw8/a;->q:{ISM}\n\n    invoke-static {{v1}}, Lx200ucameramod/Iq;->photo({ISM})V\n', 1) if b.count('return-object') == 1 else b)

# Front camera, RAW at default resolution: the 12.5 MP DNG is made from a 50 MP frame (Iq.raw50). The driver reports that frame as a 50 MP DNG and the app would then drop
# every smaller RAW buffer, here the only one, and wait forever.
method('com/android/vcamera/backend/capture/vo/CameraTarget', ' abortBufferForDngType(', enter('invoke-static {}, Lx200ucameramod/Iq;->summed()Z\nmove-result v0\nif-eqz v0, :x200ucameramod_go\nconst/4 v0, 0x0\nreturn v0\n:x200ucameramod_go'), S3)

# Flash with RAW in Pro photo. Stock forces the flash off while RAW is on (FlashRuleState) and sets the format to JPG when the flash is switched on (both RAW rules).
# The rules for manual ISO or shutter stay as they are. isNotNeedSpecialFlashDeal: on the telephoto lens RAW now follows the same flash rule as JPG.
RULE = 'com/android/camera/setting/rule/states/'
def flashraw(b):
    b, n = re.subn(r'(invoke-virtual \{v6, v(?:8|12)\}, Ljava/lang/String;->equals\(Ljava/lang/Object;\)Z\n(?:\s*\.line \d+\n|\s*\n)*\s*move-result v8\n(?:\s*\.line \d+\n|\s*\n)*)\s*if-nez v8, :cond_15\n', r'\1', b); assert n == 2, n; return b
method(RULE + 'FlashRuleState', ' changeState(', flashraw)
for r in ('ProRawRuleState', 'RawRuleSate'):
    method(RULE + r, ' changeState(', enter('const-string v0, "pref_camera_flashmode_key"\ninvoke-virtual {v0, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z\nmove-result v0\nif-eqz v0, :x200ucameramod_go\nconst/4 v0, 0x0\nreturn-object v0\n:x200ucameramod_go'))
method('com/android/camera/addition/flash/FlashAddition', ' isNotNeedSpecialFlashDeal()Z', enter('const/4 v0, 0x0\nreturn v0'))

# Switches for the processing steps in Pro video LOG (Iq.java).
IQ = 'Lx200ucameramod/Iq;->'; UI = 'com/android/camera/ui/settingsui/'; STR = 'Ljava/lang/String;'
method('x8/k', ' s()Lcom', enter(f'invoke-virtual {{p0}}, Lx8/k;->q()Lw8/a;\nmove-result-object v0\niget-object v0, v0, Lw8/a;->q:{ISM}\ninvoke-static {{v0}}, {IQ}session({ISM})V'))
method('com/android/camera/setting/SettingBusinessContext', ' updateCurrentModule(', enter(f'invoke-static {{}}, {IQ}idle()V'))
method('com/android/camera/globalclass/CameraActivityPauseState', ' setPause(Z)V', enter(f'invoke-static {{p0}}, {IQ}pause(Z)V'))
# Optical stabilization in Pro video asks Iq.optical() instead of the setting that also controls the digital one.
def optical(b):
    a, k, z = b.partition('"pref_video_advanced_eis"'); assert k and k not in z
    z, n = re.subn(r'invoke-interface \{(\w+), v0, \w+\}, ' + re.escape(ISM) + r'->getSettingValueFromKey\(Ljava/lang/String;\[Ljava/lang/Class;\)Ljava/lang/Object;', rf'invoke-static {{\1}}, {IQ}optical({ISM})Ljava/lang/Boolean;', z)
    assert n == 3, n; return a + k + z
method('com/android/camera/addition/ois/OisAddition', ' videoAdvancedNeedOis()Z', optical)
def rows(b):
    m = re.findall(r'(?m)^    invoke-virtual \{v\d+, (v\d+)\}, Lcom/android/camera/ui/settingsui/b0;->O\(Ljava/util/List;\)V$', b); assert len(m) == 1
    return re.sub(r'(?m)^(    invoke-virtual \{v\d+, v\d+\}, Lcom/android/camera/ui/settingsui/b0;->O\(Ljava/util/List;\)V)$', lambda x: f'    invoke-static {{{m[0]}}}, {IQ}rows(Ljava/util/List;)V\n\n' + x.group(1), b)
method(UI + 'i2', ' h0(Ljava/util/ArrayList;)V', rows, S3)
method(UI + 'ae', f' o({STR}Landroid/widget/TextView;', enter(f'invoke-static/range {{p0 .. p0}}, {IQ}summary({STR}){STR}\nmove-result-object v0\nif-eqz v0, :x200ucameramod_stock\nreturn-object v0\n:x200ucameramod_stock'), S3)
method(UI + 'SettingsAdapter', f' T1({STR}{STR}{STR})V', enter(f'invoke-static {{p0, p2, p3}}, {IQ}set(Landroidx/recyclerview/widget/RecyclerView$Adapter;{STR}{STR})Z\nmove-result v0\nif-eqz v0, :x200ucameramod_stock\nreturn-void\n:x200ucameramod_stock'), S3)
method(UI + 'SettingsViewPagerUI', ' M()V', enter(f'invoke-static {{}}, {IQ}closed()V'), S3)
method(UI + 'SettingsUI', ' L6()V', enter(f'invoke-static {{}}, {IQ}reset()V'), S3)

# Red border around the preview while recording (Border.java). f = CameraPreviewCover, which also draws the grid lines.
BO = 'Lx200ucameramod/Border;->'; COVER = 'com/android/camera/ui/commonui/coverui/f'; STATE = 'Lcom/android/camera/constant/common/StateType;'
method(COVER, f' onModuleStateChange({STATE})V', enter(f'invoke-static {{p0, p1}}, {BO}state(L{COVER};{STATE})V'), S3)
method(COVER, f' M({RECT})V', enter(f'invoke-static {{p0, p1}}, {BO}area(L{COVER};{RECT})V'), S3)
f = os.path.join(S3, COVER + '.smali'); t = open(f, encoding='utf-8').read(); x = '.field private final r:Landroid/view/ViewGroup;'; assert t.count(x) == 1
open(f, 'w', encoding='utf-8', newline='\n').write(t.replace(x, '.field public final r:Landroid/view/ViewGroup;'))

# Only Pro mode, mode bar hidden (Modes.java).
MO = 'Lx200ucameramod/Modes;->'; SET = 'com/android/camera/setting/'; stop = lambda a: f'invoke-static {{{a}}}, {MO}ignore(%s)Z\nmove-result v0\nif-eqz v0, :x200ucameramod_go\nreturn-void\n:x200ucameramod_go'
for m in ('changeSetting', 'changeSettingOnCameraActivityPause'): method(SET + 'SettingManager', f' {m}({STR}{STR})V', one(enter(stop('p1, p2') % (STR + STR))))
method(SET + 'SettingManager', ' batchChange(Ljava/util/List;)V', one(enter(stop('p1') % 'Ljava/util/List;')))
method(SET + 'SettingBusinessContext', f' createModuleInfo({STR}Z)', enter(f'invoke-static {{p1}}, {MO}id({STR}){STR}\nmove-result-object p1'))
def lists(b):
    b, n = re.subn(r'(?m)^(    invoke-direct \{v\d+, (v\d+), (v\d+)\}, Lcom/android/camera/setting/SettingBusinessContext;->removeSpecialModuleFromMore\(Ljava/util/ArrayList;Ljava/util/ArrayList;\)V\n)',
        rf'\1\n    invoke-static {{\2, \3}}, {MO}lists(Ljava/util/List;Ljava/util/List;)V\n', b); assert n == 1, n; return b
method(SET + 'SettingBusinessContext', ' filterBottomOrMoreModule()V', lists)
BAR = 'com/android/camera/ui/commonui/ModeIndicatorView'
method(BAR, ' k0(Ljava/util/ArrayList;)V', enter('invoke-virtual/range {p0 .. p0}, Landroid/view/View;->getVisibility()I\nmove-result v0\ninvoke-virtual {p0, v0}, Landroid/view/View;->setVisibility(I)V'), S3)
method(BAR, ' e0(Landroid/view/MotionEvent;Z)Z', enter(f'invoke-static {{}}, {MO}hidden()Z\nmove-result v0\nif-eqz v0, :x200ucameramod_go\nconst/4 v0, 0x0\nreturn v0\n:x200ucameramod_go'), S3)
f = os.path.join(S3, BAR + '.smali'); t = open(f, encoding='utf-8').read(); assert 'setVisibility(I)V\n    .locals' not in t
open(f, 'w', encoding='utf-8', newline='\n').write(t + f'\n.method public setVisibility(I)V\n    .locals 0\n\n    invoke-static {{p1}}, {MO}bar(I)I\n\n    move-result p1\n\n    invoke-super {{p0, p1}}, Landroid/view/View;->setVisibility(I)V\n\n    return-void\n.end method\n')

# Front camera in Pro photo and Pro video (Front.java).
FR = 'Lx200ucameramod/Front;->'; SSP = 'Lcom/android/camera/setting/SettingSharePreference;'
yes = lambda call, then: f'{call}\nmove-result v0\nif-eqz v0, :x200ucameramod_go\n{then}\n:x200ucameramod_go'
method('com/android/camera/featureconfig/FeatureConfig_meat_PD2454', f' isSupportModule(Z{STR})Z', enter(yes(f'invoke-static {{p1, p2}}, {FR}supports(Z{STR})Z', 'return v0')))
INFO = 'com/android/vcamera/core/VCameraInfo'
def modes(b):
    n = b.count('    return-object v0\n'); assert n > 20 and n == b.count('return-object'), n
    return b.replace('    return-object v0\n', f'    move-object/from16 v1, p0\n\n    move-object/from16 v2, p1\n\n    invoke-static {{v1, v2, v0}}, {FR}modes(L{INFO};{STR}Ljava/util/List;)Ljava/util/List;\n\n    move-result-object v0\n\n    return-object v0\n')
method(INFO, f' C({STR})Ljava/util/List;', modes, S3)
# which settings a mode accepts. The list for the front camera has no Pro branch and drops EV, shutter and ISO, so the front camera gets the rear one's list
def caps(b):
    b, n = re.subn(r'(?m)^(    invoke-virtual \{\w+, \w+, (\w+), (\w+)\}, Lcom/android/vcamera/mode/manager/s;->m\()', rf'    invoke-static {{\2, \3}}, {FR}list({STR}Z)Z\n\n    move-result \3\n\n\1', b); assert n == 1, n; return b
method('com/android/vcamera/mode/manager/b2', ' D(Lcom/android/vcamera/mode/manager/t1$a;)Z', caps, S3)
method(SET + 'VivoCharacteristicsManager', ' getCameraIdInfo(Lcom/android/vcamera/mode/manager/VCameraManager$CameraFacing;', enter(f'invoke-static {{p1, p2, p3}}, {FR}lens(Ljava/lang/Object;{STR}{STR}){STR}\nmove-result-object p2'))
# own values per mode for the front camera: the app stores them under the mode's name, the front camera gets a name of its own
method(SET + 'SettingBusinessContext', ' updateCurrentCamera(', enter(f'invoke-static {{p1}}, {FR}camera(Lcom/android/camera/setting/CameraIdInfo;)V'))
method(SET + 'SettingBusinessContext', ' updateCurrentModule(', enter(f'invoke-static {{p1}}, {FR}module(Lcom/android/camera/setting/CameraModuleIdInfo;)V'))
method(SET + 'SettingGroupsManager', ' onCameraFacingChange()V', enter(f'invoke-virtual {{p0}}, L{SET}SettingGroupsManager;->onCameraModuleChange()V'))
def named(scope, front, group, mode): return enter((f'invoke-static {{{scope}, {front}, {group}, {mode}}}, {FR}group(IZ{STR}{STR}){STR}\nmove-result-object {group}\n' if group else '') + f'invoke-static {{{scope}, {front}, {mode}}}, {FR}key(IZ{STR}){STR}\nmove-result-object {mode}')
method(SSP[1:-1], f' getPersistentValue({STR}{STR}IZ{STR})', named('p3', 'p4', None, 'p5'))
method(SSP[1:-1], f' setPersistentValue({STR}{STR}IZZ{STR}{STR})', named('p3', 'p4', 'p6', 'p7'))
method(SSP[1:-1], f' setSharePreferenceValue({STR}{STR}IZ{STR}{STR})', named('p3', 'p4', 'p5', 'p6'))
method(SSP[1:-1], f' removeSharePreferenceValue({STR}IZ{STR}{STR})', named('p2', 'p3', 'p4', 'p5'))
method(SSP[1:-1], f' setPersistentValue({STR}{STR}IZZ{STR})', enter(yes(f'invoke-static/range {{p0 .. p6}}, {FR}save({SSP}{STR}{STR}IZZ{STR})Z', 'return-void')))
method(SSP[1:-1], f' clearPersistentValue({STR}I{STR}Z)', enter(f'invoke-static {{p2, p3}}, {FR}key(I{STR}){STR}\nmove-result-object p3'))
# the front camera stays in use when switching between Pro photo and Pro video
method(SET + 'SettingSupportManager', f' isSupportModuleForFacing({STR}Z)Z', one(enter(yes(f'invoke-static {{p2, p1}}, {FR}supports(Z{STR})Z', 'return v0'))))
method(SET + 'CameraTypeZoomManager', f' getRealSupportCameraType(Z{STR})', one(enter(f'invoke-static {{p1, p2}}, {FR}lenses(Z{STR})Ljava/util/List;\nmove-result-object v0\nif-eqz v0, :x200ucameramod_go\nreturn-object v0\n:x200ucameramod_go')))
# LOG on the front camera: 2 stops less exposure, ISO shown as chosen
INT = 'Ljava/lang/Integer;'; OBJ = 'Ljava/lang/Object;'; CMD = 'com/android/vcamera/command/function/base/'
method(CMD + 'ExposureCompensationCommand', ' execute(', enter(f'invoke-static {{p4}}, {FR}ev({OBJ}){INT}\nmove-result-object p4'), S3)
method(CMD + 'SensitivityCommand', ' execute(', enter(f'invoke-static {{p2, p4}}, {FR}iso(Lzl/i;{OBJ}){INT}\nmove-result-object p4'), S3)
def shown(b): x = f'    check-cast p1, {INT}\n'; assert b.count(x) == 1; return b.replace(x, x + f'\n    invoke-static {{p1}}, {FR}shown({INT}){INT}\n\n    move-result-object p1\n')
method('com/android/camera/addition/postdata/CommonMetadata', ' getSensorSensitivity(', shown)
# own "Default video quality" for the front camera: a second row, as the normal video mode has it on stock
UT = 'com/android/camera/utils/Utils'
method(UT, f' getCurrentVideoQualityFpsDefaultKey({STR}Z){STR}', enter(f'invoke-static {{p0, p1}}, {FR}defaultKey({STR}Z){STR}\nmove-result-object v0\nif-eqz v0, :x200ucameramod_go\nreturn-object v0\n:x200ucameramod_go'), S3)
method(UT, f' getVideoQualityFpsDefaultRelativeList({STR})', enter(f'invoke-static {{p0}}, {FR}rearKey({STR}){STR}\nmove-result-object p0'), S3)
method('com/android/camera/videoadvanced/setting/config/VideoAdvancedDefaultFpsQualityConfigurer', ' doConfig(', enter(f'invoke-static {{p1}}, {FR}defaults(Lcom/android/camera/setting/api/BaseFunctionSettingController;)V'), S3)
method(UI + 'i2', f' k0(Ljava/util/List;{STR})V', swap('    const/16 v3, 0x9\n', '    const/4 v3, 0x4\n'), S3)      # row layout of "video" (rear and front) for Pro video
def limit(name): return lambda b: re.sub(r'(?m)^    return (\w+)$', lambda m: f'    invoke-static {{{m[1]}}}, {FR}{name}(I)I\n\n    move-result {m[1]}\n\n    return {m[1]}', b)
method(SET + 'SettingSupportManager', ' videoAdvancedSupportUpFrameRate(Z)I', limit('fps')); method(SET + 'SettingSupportManager', ' videoAdvancedSupportUpQuality(Z)I', limit('top'))
# Flash mode of the front camera: the app's flash button switches the white screen (Flash.java)
FL = 'com/android/camera/ui/commonui/topui/presenters/FlashPresenter'
for m in (' update()V', ' initButton(', ' onSettingChanged(', ' onFirstFrameAvailable()V', ' onModuleStateChange('):
    method(FL, m, one(enter('move-object/from16 v0, p0\niget-object v0, v0, Lcom/android/camera/ui/commonui/topui/base/AbstractViewPresenter;->mView:Landroid/view/View;\ninvoke-static {v0}, Lx200ucameramod/Flash;->button(Landroid/view/View;)V')), S3)
# flash off at every switch between photo and video or front and rear
LP = SET + 'preference/ListPreference'
method(SET + 'SettingGroupsManager', ' onCameraModuleChange()V', enter(f'iget-object v0, p0, L{SET}SettingGroupsManager;->mLocalScopList:Ljava/util/ArrayList;\ninvoke-static {{v0}}, Lx200ucameramod/Flash;->switched(Ljava/util/List;)V'))
f = os.path.join(S, LP + '.smali'); t = open(f, encoding='utf-8').read(); x = '.field protected mSharePerference:'; assert t.count(x) == 1
open(f, 'w', encoding='utf-8', newline='\n').write(t.replace(x, '.field public mSharePerference:'))
# one tap in Pro photo: at the place where the app opens the flash menu, after its own checks (heat, battery, manual ISO or shutter)
def onetap(b):
    i = b.rindex('Lpf/u;->g(Landroid/view/View;['); a, k, z = b[:i].rpartition('    iget-object p1, p0, Lcom/android/camera/ui/commonui/topui/base/AbstractViewPresenter;->mTopBarInner:Lpf/u;\n'); assert k and re.search(r':cond_\w+\n(\s*\.line \d+\n|\s*\n)*$', a) and z.count('invoke') == 1, z
    P = 'Lcom/android/camera/ui/commonui/topui/base/AbstractViewPresenter;'
    return a + f'    iget-object p1, p0, {P}->mSettingManager:{ISM}\n\n    iget-object v1, p0, {P}->mPreference:{CP}\n\n    invoke-static {{p1, v1}}, Lx200ucameramod/Flash;->oneTap({ISM}{CP})Z\n\n    move-result p1\n\n    if-eqz p1, :x200ucameramod_menu\n\n    return-void\n\n    :x200ucameramod_menu\n' + k + z + b[i:]
method(FL, f' b(L{FL};Landroid/view/View;)V', onetap, S3)
# button in the zoom bar
ZB = 'com/android/camera/ui/commonui/zoomui/widget/circlegroup/a'; ZT = f'L{ZB};'
method(ZB, ' H0()V', enter(f'invoke-static {{p0}}, {FR}bar({ZT})V'), S3)
method(ZB, f' onModuleStateChange({STATE})V', enter(f'invoke-static {{p0, p1}}, {FR}state({ZT}{STATE})V'), S3)
method(ZB, ' Q(Landroid/view/MotionEvent;)Z', enter(yes(f'invoke-static {{p0, p1}}, {FR}touch({ZT}Landroid/view/MotionEvent;)Z', 'return v0')), S3)
def width(b):      # R0() is the only place that uses F(), the width of the app's buttons
    b, n = re.subn(rf'(invoke-direct \{{p0\}}, {re.escape(ZT)}->F\(\)I\n(?:\s*\.line \d+\n|\s*\n)*\s*move-result (v\d+)\n)', rf'\1\n    invoke-static {{p0, \2}}, {FR}width({ZT}I)I\n\n    move-result \2\n', b); assert n == 1, n; return b
method(ZB, ' R0()V', width, S3)
f = os.path.join(S3, ZB + '.smali'); t = open(f, encoding='utf-8').read(); assert t.count('->F()I') == 1
for a in ('protected B:Landroid/widget/LinearLayout;', 'protected x:', 'protected y:', 'protected o:', 'private K0:', 'protected final r:'):
    assert t.count('.field ' + a) == 1, a; t = t.replace('.field ' + a, '.field public ' + a.split(' ', 1)[1])
open(f, 'w', encoding='utf-8', newline='\n').write(t)
# the front camera's button turns like the app's own (p0 = the part of a lens button that turns)
f = os.path.join(S3, os.path.dirname(ZB), 'ZoomCircleButton.smali'); t = open(f, encoding='utf-8').read(); a = '.field private p0:Landroid/widget/RelativeLayout;'; assert t.count(a) + t.count(a.replace('private', 'public')) == 1
open(f, 'w', encoding='utf-8', newline='\n').write(t.replace(a, a.replace('private', 'public')))

# Page "Audio" (Audio.java, AudioPage.java): opened by its row on the Pro features page. Locked level: sent instead of the bar's, and the bar does not move.
AU = 'Lx200ucameramod/Audio;->'; BARV = 'com/android/camera/advanced/ui/moduleui/customview/AudioLevelView'
method(UI + 'SettingsAdapter$u', ' onClick(Landroid/view/View;)V', enter(yes(f'iget-object v0, p0, L{UI}SettingsAdapter$u;->l:L{UI}b0;\ninvoke-static {{v0, p1}}, {AU}click(L{UI}b0;Landroid/view/View;)Z', 'return-void')), S3)
method('com/android/camera/videoadvanced/addition/AudioLevelAddition', ' setVolumeToAudioManager(I)V', enter(f'invoke-static {{p1}}, {AU}send(I)I\nmove-result p1'), S3)
method(BARV, ' a(Landroid/view/MotionEvent;)V', enter(yes(f'invoke-static {{}}, {AU}fixed()Z', 'return-void')))
method(BARV, ' d()V', enter(f'invoke-static {{p0}}, {AU}show(L{BARV};)V'))

# 4:3 picture right below the top bar, exposure settings, dials and zoom bar between the picture and the shutter button (Gate.java).
GA = 'Lx200ucameramod/Gate;->'; DIM = 'Lcom/android/camera/res/utils/DimensUtils;->'; M3A = 'com/android/camera/ui/moduleui/additionui/manualPro/Manual3AUIManager'
def adjust(field, call, n, kind='I'):
    """After each of the n reads of field in the method: value = Gate.call(value)."""
    def fn(b):
        b, k = re.subn(rf'(?m)^(    [si]get (\w+), (?:\w+, )?{re.escape(field)}:{kind})$', rf'\1\n\n    invoke-static/range {{\2 .. \2}}, {GA}{call}({kind}){kind}\n\n    move-result \2', b); assert k == n, (field, k); return b
    return fn
def result(call, kind): return lambda b: re.sub(r'(?m)^    return (\w+)$', lambda m: f'    invoke-static/range {{{m[1]} .. {m[1]}}}, {GA}{call}({kind}){kind}\n\n    move-result {m[1]}\n\n    return {m[1]}', b)
def places(b):
    for call, mine in (('initNormalScreenDimens(Landroid/content/Context;)V', 'picture'), ('initBaseDimens(Landroid/content/res/Resources;)V', 'controls')):
        b, n = re.subn(rf'(?m)^(    invoke-static \{{\w+\}}, {re.escape(DIM + call)})$', rf'\1\n\n    invoke-static {{}}, {GA}{mine}()V', b); assert n == 1, call
    return b
method('com/android/camera/res/utils/DimensUtils', ' init(Landroid/content/Context;)V', places)
BAR = DIM + 'BOTTOM_BAR_HEIGHT_4_3'; AZO = DIM + 'ADVANCED_ZOOM_OFFSET'; FMB = DIM + 'FOCUS_MARGIN_BOTTOM_OFFSET'; ZW = 'com/android/camera/ui/commonui/zoomui/widget/'
method('com/android/camera/res/utils/SizeParamUtil', ' initSizeUtilsParams(', adjust(BAR, 'below', 1))      # size and place of the picture, area for taps
for f, m, n in (('ia/c', ' V0()I', 1), ('wa/c', ' q1()I', 1), ('xb/c', ' L0(ZZ)I', 2)): method(f, m, adjust(BAR, 'below', n))      # vivo's modes, for another app
for f, m in (('fg/o', ' V('), ('com/android/camera/ui/commonui/hint/m', ' y()V'), ('com/android/camera/ui/moduleui/videomoduleui/RotateLimitTextIndicator', ' <init>(Landroid/content/Context;Landroid/util/AttributeSet;)V')): method(f, m, adjust(BAR, 'below', 1), S3)      # messages
method(ZB, ' y0(Ljava/lang/String;)V', adjust(AZO, 'zoom', 1), S3); method(ZW + 'k', ' R(Ljava/lang/String;)V', adjust(AZO, 'zoom', 2), S3)      # zoom bar, its ruler
P43 = DIM + 'PREVIEW_4_3_BOTTOM'
for m in (' d(Z)V', ' onMeasure(II)V', ' onModuleStateChange(', ' setIsRecording(Z)V', ' u0(FF)V'): method(ZW + 'ZoomCircleRuler', m, adjust(P43, 'dial', 1), S3)      # round zoom dial
for m, n in ((' A(Landroid/graphics/Canvas;)V', 1), (' A0()V', 2), (' E(Landroid/graphics/Canvas;)V', 1), (' z(Landroid/graphics/Canvas;)V', 2)): method(ZW + 'ZoomCircleRuler', m, adjust(P43, 'edge', n), S3)
method('com/android/camera/ui/commonui/sidebuttonui/SideButtonManager', ' calculateSideButtonBottomMargin()I', adjust(AZO, 'free', 1), S3)      # button "Filters"
OF = 'com/android/camera/ui/moduleui/additionui/track/ObjectFocusAdditionUI'; both = lambda n: lambda b: adjust(AZO, 'free', 1)(adjust(FMB, 'free', n)(b))
method(OF, ' isInRange(FF)Z', both(1), S3); method('hf/b', ' a()Z', both(2), S3); method('hf/b', ' x(FF)Z', adjust(FMB, 'free', 1), S3)      # area for taps
for m, n in ((' a0(FF)Z', 1), (' n(IIII)Z', 2), (' r0(Landroid/view/MotionEvent;FF)V', 1)): method('gf/k', m, adjust(FMB, 'free', n), S3)
method(M3A, ' getTranslateDown(Landroid/view/View;)F', result('down', 'F'), S3); method('sk/a', ' d()F', result('down', 'F'), S3); method(ZB, ' F0(ZZ)V', adjust(ZT + '->Q', 'down', 1), S3)      # start of a recording
P3A = 'com/android/camera/ui/moduleui/additionui/manualPro/Progress3AGroup'; RL = ';->%s:Landroid/widget/RelativeLayout;'
def sliders(b):
    x = f'    iput-object v0, p0, L{P3A}{RL % "C"}\n'; assert b.count(x) == 1
    return b.replace(x, x + f'\n    iget-object v0, p0, L{P3A}{RL % "E"}\n\n    iget-object v1, p0, L{P3A}{RL % "D"}\n\n    invoke-static {{p0, v0, v1}}, {GA}sliders(Landroid/view/View;Landroid/view/View;Landroid/view/View;)V\n\n    iget-object v0, p0, L{P3A}{RL % "C"}\n')
method(P3A, ' O(Lcom/android/camera/ui/core/u;)V', sliders, S3)      # colour temperature and tone
method('zh/i', ' a(ILandroid/view/View;Landroid/view/View;)V', adjust('Lzh/i;->h', 'middle', 4, 'F'), S3)      # recording time

APKTOOL = os.path.join(HERE, '../re-tools/apktool/apktool.jar')
jobs = [subprocess.Popen(['java', '-jar', APKTOOL, 'b', os.path.join(W, c), '-o', os.path.join(W, c + '.apk')], stdout=subprocess.DEVNULL) for c in ('c2', 'c3')]
assert all([j.wait() == 0 for j in jobs]), 'apktool failed'
z, c2, c3 = zipfile.ZipFile(STOCK), zipfile.ZipFile(os.path.join(W, 'c2.apk')), zipfile.ZipFile(os.path.join(W, 'c3.apk'))
new = {'classes2.dex': c2.read('classes.dex'), 'classes3.dex': c3.read('classes.dex'), 'classes8.dex': open(os.path.join(W, 'dex/classes.dex'), 'rb').read()}
assert 'classes8.dex' not in z.namelist() and all(b[:7] == b'dex\n039' or b[:7] == b'dex\n035' for b in new.values()), {k: b[:8] for k, b in new.items()}
last = max(z.infolist(), key=lambda i: i.header_offset)
with open(STOCK, 'rb') as f, open(OUT, 'wb') as o:
    f.seek(last.header_offset); h = f.read(30); n, e = struct.unpack_from('<HH', h, 26)
    end = last.header_offset + 30 + n + e + last.compress_size + (24 if last.flag_bits & 8 else 0)   # keeps a possible data descriptor
    f.seek(0); left = end
    while left: b = f.read(min(left, 1 << 24)); o.write(b); left -= len(b)
    f.seek(z.start_dir); cd = f.read(sum(46 + len(i.filename.encode()) + len(i.extra) + len(i.comment) for i in z.infolist())); offs = {}
    for name, b in new.items():
        nb = name.encode(); pad = -(o.tell() + 30 + len(nb)) % 4; offs[name] = (o.tell(), zlib.crc32(b), len(b))
        o.write(struct.pack('<4s5H3I2H', b'PK\3\4', 10, 0x800, 0, 0, 0x21, zlib.crc32(b), len(b), len(b), len(nb), pad) + nb + b'\0' * pad + b)
    start = o.tell(); p = cnt = 0; seen = set()
    while cd[p:p+4] == b'PK\1\2':
        a, x, c = struct.unpack_from('<HHH', cd, p + 28); rec = bytearray(cd[p:p+46+a+x+c]); nm = bytes(rec[46:46+a]).decode()
        if nm in offs:
            off, crc, ln = offs[nm]; seen.add(nm); struct.pack_into('<H', rec, 8, 0x800); struct.pack_into('<III', rec, 16, crc, ln, ln); struct.pack_into('<I', rec, 42, off)
        o.write(rec); p += 46 + a + x + c; cnt += 1
    for nm in offs.keys() - seen:
        off, crc, ln = offs[nm]; nb = nm.encode(); o.write(struct.pack('<4s6H3I5H2I', b'PK\1\2', 20, 10, 0x800, 0, 0, 0x21, crc, ln, ln, len(nb), 0, 0, 0, 0, 0, off) + nb); cnt += 1
    size = o.tell() - start; assert cnt == len(z.infolist()) + 1; o.write(struct.pack('<4s4H2IH', b'PK\5\6', 0, 0, cnt, cnt, size, start, 0))
v = zipfile.ZipFile(OUT); assert all(v.read(k) == b for k, b in new.items()); assert len(v.namelist()) == cnt
print('wrote', OUT, os.path.getsize(OUT), {k: len(b) for k, b in new.items()})
