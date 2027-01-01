# tunelog.sh <label> : reopen the app in Pro video (as last used, LOG off), 35 mm, with driver logging on; save the full session log
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
$A shell "su -c 'getprop persist.sys.camera.log'" | grep -q yes || { $A shell "su -c 'setprop persist.sys.log.ctrl yes; setprop persist.sys.camera.log yes; stop hal_cameralog_default; start hal_cameralog_default'"; svc; }
$A shell 'am force-stop com.android.camera; sleep 1'; SZ=$($A shell "su -c 'stat -c %s $DL'" | tr -d '\r')
$A shell "am start -n com.android.camera/.CameraActivity >/dev/null 2>&1; sleep 4; $G t 540 1797; sleep 2"; snap tl_$1; km; $A shell 'am force-stop com.android.camera; sleep 0.5'
$A exec-out "su -c 'ls -t /data/bbklog/camera_log/*.zip 2>/dev/null | head -4 | tac | while read z; do unzip -p \$z; done; cat $DL'" > $P/tl_$1.log; ls -la $P/tl_$1.log | awk '{print $5}'
