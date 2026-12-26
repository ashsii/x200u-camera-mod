# hires.sh <zoom x>... : Pro photo RAW: per lens select it, switch to High Resolution, photo, back to default resolution. Shows sensor modes and driver crashes.
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; $A shell 'ls /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1'
for z in "$@"; do tap $z 1520 1.5 || { start 4; tap $z 1520 1.5; }; a=$(root 'ls -t /data/tombstones | head -1' | tr -d '\r'); $A shell "$G t 539 163; sleep 0.8; t 780 435; sleep 2"; m=$(km); $A shell "$G t 540 1100; sleep 1; t 540 2007; sleep 3; t 539 163; sleep 0.8; t 295 435; sleep 0.8; t 540 1100; sleep 1"
 b=$(root 'ls -t /data/tombstones | head -1' | tr -d '\r'); echo "zoom $z High Res: $m $([ "$a" = "$b" ] && echo "no crash" || echo "CRASH $b")"; done
for f in $($A shell 'sleep 1; ls /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -' | tr -d '\r'); do echo $f | tee -a x200u-camera-mod/bitdepth/mine.txt; done
