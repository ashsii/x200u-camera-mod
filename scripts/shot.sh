# shot.sh <zoom x>... : in Pro photo, take one photo per zoom button, report the sensor mode, crashes and new files, pull them
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
$A shell 'ls /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1'; c0=$($A shell 'logcat -d -b crash | grep -c "backtrace:\|FATAL EXCEPTION"' | tr -d '\r')
for z in "$@"; do tap $z 1797 1.5; echo "zoom $z: $(km)"; tap 540 2122 2.5; done
echo "new crashes: $(( $($A shell 'logcat -d -b crash | grep -c "backtrace:\|FATAL EXCEPTION"' | tr -d '\r') - c0 )), in front: $(front)"
for f in $($A shell 'sleep 1; ls /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -' | tr -d '\r'); do $A pull /sdcard/DCIM/Camera/$f x200u-camera-mod/bitdepth/ >/dev/null; echo $f | tee -a x200u-camera-mod/bitdepth/mine.txt; done
