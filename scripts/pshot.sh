# source after depth_lib.sh. pshot <label>: take one photo in the current mode, pull and list the new files, print logs
pshot() { local n; ls_cam > $B/a.txt; $A logcat -c; echo "== $1"; state; $A shell "input tap 540 2122; sleep ${2:-3.5}"; ls_cam > $B/b.txt
 for n in $(comm -13 $B/a.txt $B/b.txt); do echo "$1 $n" >> $B/mine.txt; $A pull "/sdcard/DCIM/Camera/$n" $B/ >/dev/null 2>&1; echo "$n $(stat -c %s $B/$n)"; done; $A shell 'logcat -d -s x200u-camera-mod:* AndroidRuntime:E | grep -v beginning | tail -6'; }
