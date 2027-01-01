# man85.sh <label> <zoom x> : Pro photo, manual ISO (about 200) and shutter (about 1/125), one RAW photo, then back to auto. Needs driver logging on (gainlog.sh).
# Prints the gains the sensor library got for the photo and the RAW level per real gain x second.
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
AUTO='t 449 1965; sleep 0.7; t 88 1859; sleep 0.7; t 449 1965; sleep 0.7; t 269 1965; sleep 0.7; t 88 1859; sleep 0.7; t 269 1965; sleep 0.7;'
W='w() { dumpsys window | grep mCurrentFocus | grep -q com.android.camera/ || { echo STOP; exit 9; }; input swipe $1 1826 $2 1826 $3; };'
start 3.5; $A shell "$G $W $AUTO ls /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1; t $2 1797; sleep 1.5; t 269 1965; sleep 0.8; w 900 735 900; sleep 0.8; t 449 1965; sleep 0.8; w 900 435 1100; sleep 1.2"; snap man_$1
$A shell "$G t 540 2122; sleep 2.5"; km; $A exec-out "su -c 'tail -c 20000000 $DL'" > $P/man_$1.log
start 3.5; $A shell "$G $AUTO"; snap man_$1_end
for f in $($A shell 'ls /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -' | tr -d '\r'); do $A pull /sdcard/DCIM/Camera/$f x200u-camera-mod/bitdepth/ >/dev/null; echo "man_$1 $f" | tee -a x200u-camera-mod/bitdepth/mine.txt; done
for k in "AEC:ApplyGains" "AppliedGainsToAlgo driver" analogRegisterGain printFrameControl; do LC_ALL=C grep -aF "$k" $P/man_$1.log | tail -1 | cut -c42-380; done
