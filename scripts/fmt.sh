# source after lab.sh and hr.sh. Pro photo formats.
# fmt both|raw|jpg : pick the format in the menu, then print what the button says
fmt() { local x; case $1 in both) x=215;; raw) x=540;; jpg) x=864;; esac; $A shell "$G t 540 171; sleep 1.3; t $x 315; sleep 1.8"; ui | grep -E "\|RAW" | head -1; }
# fshot <label> [seconds] [taps] : close the menu if open, take photos, print the new files, unfinished media entries and the mod's log lines. FPULL=1 also pulls the files to bitdepth/fmt
fshot() { local n="for i in $(seq -s ' ' ${3:-1}); do input tap 540 1987; sleep 0.45; done"
 $A shell "ls -A /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1; logcat -c; $G t 540 1100 >/dev/null; sleep 0.8; $n; sleep ${2:-4}"; local f all; all=$($A shell 'ls -A /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -' | tr -d '\r')
 echo "== $1: $(echo "$all" | grep -c dng) dng, $(echo "$all" | grep -c jpg) jpg, other: $(echo "$all" | grep -vE '^[^.].*(dng|jpg)$' | tr '\n' ' ')"
 for f in $all; do case $f in IMG_2*) echo "fmt_$1 $f" >> x200u-camera-mod/bitdepth/mine.txt;; *) echo "NOT MINE? $f";; esac; [ -n "$FPULL" ] && { mkdir -p x200u-camera-mod/bitdepth/fmt; $A pull /sdcard/DCIM/Camera/$f x200u-camera-mod/bitdepth/fmt/$1.${f##*.} >/dev/null 2>&1; }; done
 root 'logcat -d -s x200u-camera-mod:* AndroidRuntime:E' | grep -E 'raw only|W x200|E Android' | cut -c20-200; $A shell "content query --uri content://media/external/images/media --projection _display_name:is_pending --sort '_id DESC' 2>/dev/null | head -${ROWS:-3}; logcat -b crash -d | grep -c 'FATAL\|backtrace'"; }
# galbtn : taps the gallery button, prints the name of the file it opens, goes back to the camera
galbtn() { local u; u=$($A shell "$G t 92 1987; sleep ${1:-2}; dumpsys activity activities | grep -oE 'gallery.camera.ACTION_VIEW dat=[^ ]*' | head -1; input keyevent 4; sleep 1.2" | grep -oE '[0-9]+' | tail -1)
 echo "gallery button opens: $($A shell "content query --uri content://media/external/images/media/$u --projection _display_name" | tr -d '\r')"; }
# fquick <label> [seconds] : shutter, then the gallery button shortly after. Prints the new files and the file that opened
fquick() { local o u f; o=$($A shell "ls -A /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1; $G t 540 1987; sleep ${2:-0.3}; t 92 1987; sleep 4; if dumpsys window | grep mCurrentFocus | grep -q gallery; then dumpsys activity activities | grep -oE 'gallery.camera.ACTION_VIEW dat=[^ ]*' | head -1; input keyevent 4; sleep 1; else echo gallery-not-opened; fi; ls /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -" | tr -d '\r')
 for f in $(echo "$o" | grep ^IMG_2); do echo "fmt_$1 $f" >> x200u-camera-mod/bitdepth/mine.txt; done; u=$(echo "$o" | grep -oE 'media/[0-9]+$' | grep -oE '[0-9]+')
 echo "== $1: new $(echo "$o" | grep ^IMG_2 | tr '\n' ' ')| $(echo "$o" | grep not-opened) opened $([ -n "$u" ] && $A shell "content query --uri content://media/external/images/media/$u --projection _display_name" | tr -d '\r')"; }
