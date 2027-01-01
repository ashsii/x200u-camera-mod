# iqclip.sh [-t] <digits>... : for each switch setting (see driver/iq_patcher.py) reopen the camera, record ~2.5 s and pull the clip as bitdepth/iq_<digits>.mp4. -t = only adds t to the name, for clips lit by the torch (the app remembers the torch: tap it once before, and once after)
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; T=; [ "$1" = -t ] && { T=1; shift; }
for v in "$@"; do $A shell "su -c 'setprop debug.x200u-camera-mod.iq $v'"; $A shell 'am force-stop com.android.camera; sleep 0.6; am start -n com.android.camera/.CameraActivity >/dev/null 2>&1; sleep 2.6; ls /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1'
 $A shell "$G t 540 2122; sleep 2.7; t 540 2122; sleep 1.3"
 for f in $($A shell 'ls /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -' | tr -d '\r'); do echo "iq_$v${T:+t} $f" | tee -a x200u-camera-mod/bitdepth/mine.txt; $A pull /sdcard/DCIM/Camera/$f x200u-camera-mod/bitdepth/iq_$v${T:+t}.mp4 >/dev/null; done; done
