# source from anywhere (loads env.sh, hr.sh, fmt.sh, border.sh). Front camera.
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; for f in hr fmt border; do . x200u-camera-mod/scripts/$f.sh; done
SCR="${SCR:-x200u-camera-mod/bitdepth/green}"
# flog : the mod's front log lines and crashes since the last logcat -c
flog() { root 'logcat -d -s x200u-camera-mod:* AndroidRuntime:E' | grep -iE "front|rear|AndroidRuntime|FATAL|at com|Caused" | cut -c7-230 | tail -${1:-25}; }
# shotf <label> : screenshot, scaled to 480 wide, in $SCR
shotf() { [ "$(front)" = 1 ] || { echo "STOP: camera not in front"; return 9; }; $A exec-out screencap -p > "$SCR/$1.full.png"; ffmpeg -v error -y -i "$SCR/$1.full.png" -vf scale=480:-1 "$SCR/$1.png"; }
# app : copy the app to the phone and mount it
app() { bash x200u-camera-mod/deploy.sh app 2>&1 | grep -iE "error|pushed"; root 'sh /data/adb/x200u-camera-mod/mount.sh on app' | tail -${1:-2}; }
# cams : cameras open now, with the streams
cams() { $A shell 'dumpsys media.camera > /data/local/tmp/dc.txt; grep -E "Device [0-9]+ is open|Camera ID:|Dims:|Client package" /data/local/tmp/dc.txt' | tr -d '\r' | sed 's/^ *//' | cut -c1-150 | sort | uniq -c | head -${1:-20}; }
# st : crash records
st() { root 'ls /data/tombstones | grep -vc pb; ls -t /data/tombstones | grep -v pb | head -1'; }
# bld : build the app, copy it to the phone, mount it, open the camera. Under a minute.
bld() { bash x200u-camera-mod/app/build.sh > "$SCR/build.log" 2>&1; tail -1 "$SCR/build.log" | cut -c1-90; grep -q "^wrote" "$SCR/build.log" || { grep -vE "^hook" "$SCR/build.log" | head -30; return 1; }; app 1; $A shell 'logcat -c'; start ${1:-4} 2>/dev/null; }
# dlogon / dlogoff : app and driver logging (the user's phone has both off)
dlogon() { root 'setprop persist.sys.log.ctrl yes; setprop persist.sys.camera.log yes; stop hal_cameralog_default; start hal_cameralog_default'; }
dlogoff() { root 'setprop persist.sys.log.ctrl no; setprop persist.sys.camera.log ""; setprop persist.vendor.camera.log ""; stop hal_cameralog_default; am force-stop com.android.camera; rm -rf /data/bbklog/camera_log'; }
# tofront [seconds] : from Pro on a rear lens, tap the front button. Leaves the driver log of the front session in $SCR/hal.log and the logcat in $SCR/lc.txt
tofront() { SZ=$($A shell "su -c 'stat -c %s $DL 2>/dev/null || echo 0'" | tr -d '\r'); $A shell 'logcat -c'; tap 387 1797 ${1:-3}; root 'logcat -d' > "$SCR/lc.txt"; $A exec-out "su -c 'tail -c +$((SZ+1)) $DL'" > "$SCR/hal.log"; wc -l < "$SCR/hal.log"; flog 12; }
# drv [sec] : copy all patched files to the phone, mount them (camera services restart), open the camera on the front camera
drv() { bash x200u-camera-mod/deploy.sh 2>&1 | grep -iE "error|pushed"; root 'sh /data/adb/x200u-camera-mod/mount.sh on all' | tail -2; start 4 2>/dev/null; $A shell 'logcat -c'; tap 387 1797 ${1:-3}; km; }
# plog <label> <hh:mm:ss from> <to> : the driver log of that time as $SCR/<label>.log
plog() { (cd x200u-camera-mod && ../rawr-x200u/.rawr-tools/uv/uv.exe run -q --no-project python -I "$SCR/pull.py" "$SCR/$1.log" $2 $3); }
# lev <label>... : lowest, mean and highest red, green and blue in the middle of the preview, from the screenshots of shotf
lev() { local f=(); for l in "$@"; do f+=("$SCR/$l.full.png"); done; rawr-x200u/.rawr-tools/uv/uv.exe run -q --no-project --with pillow python -I x200u-camera-mod/scripts/lev.py "${f[@]}"; }
