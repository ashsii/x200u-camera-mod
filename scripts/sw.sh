# source after env.sh and hr.sh. Black flash when switching lenses in Pro photo.
# swvid <label> : records the screen while tapping 1.5x, 3.7x, 1.5x, 0.6x (2.6 s apart), saves bitdepth/sw/<label>.mp4 and prints the dark stretches of the preview's middle
SWX="${SWX:-526 651 526 428}"
swvid() { local x c=""; for x in $SWX; do c="$c echo tap $x \$(date +%s.%N); t $x 1540; sleep 2.6;"; done
 $A shell "$G rm -f /data/local/tmp/sw.mp4; (screenrecord --bit-rate 12000000 --time-limit 16 /data/local/tmp/sw.mp4 &) ; echo start \$(date +%s.%N); sleep 1.5; $c killall -2 screenrecord; sleep 1" | tr -d '\r' > x200u-camera-mod/bitdepth/sw/$1.txt
 $A pull /data/local/tmp/sw.mp4 x200u-camera-mod/bitdepth/sw/$1.mp4 >/dev/null; $A shell "rm -f /data/local/tmp/sw.mp4"; swrep $1; }
# swrep <label> : brightness of the preview's middle over time, dark stretches (below 45 % of the level before)
swrep() { ffmpeg -hide_banner -i x200u-camera-mod/bitdepth/sw/$1.mp4 -vf "crop=600:500:240:650,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -an -f null - 2>/dev/null | tr -d '\r' | awk '/pts_time/{sub(/.*pts_time:/,"");t=$1} /YAVG/{sub(/.*=/,""); print t,$1}' > x200u-camera-mod/bitdepth/sw/$1.y
 awk -v l="$1" '{t[NR]=$1;y[NR]=$2-16} END{printf "%s: %d screen frames, %.1f s\n",l,NR,t[NR]; for(i=1;i<=NR;i++){ if(!d&&i>3){ r=y[i-3]; if(y[i]<0.45*r&&r>8){d=1;s=t[i-1];ref=r;m=y[i]} } else if(d){ if(y[i]<m)m=y[i]; if(y[i]>0.6*ref||t[i]-s>1.2){ printf "   %.2f s: dark for %.0f ms, down to %.0f %% (level before %.0f)\n",s,(t[i]-s)*1000,100*m/ref,ref; d=0 } } } }' x200u-camera-mod/bitdepth/sw/$1.y; }
# fmt <RAW|JPG> <Default|High> : picture format and resolution of Pro photo, checked afterwards
fmt() { local w p i; for w in $1 $2; do for i in 1 2 3; do $A shell "$G t 540 171; sleep 1.2"; p=$(ui | grep -E "elected $w" | head -1); [ -n "$p" ] && break; $A shell "$G t 540 1000; sleep 0.6"; done; [ -n "$p" ] || { echo "no $w"; return 1; }
  case "$p" in *"Not selected"*) $A shell "$G t ${p##*|}; sleep 1.6";; esac; $A shell "$G t 540 1000; sleep 0.8"; done; $A shell "$G t 540 171; sleep 1.2"; ui | grep -E "\|Selected" | cut -d'|' -f2 | paste -sd','; $A shell "$G t 540 1000; sleep 0.8"; }
# hshot <label> <zoom x> [secs] : High Resolution photo and the driver's messages about it (needs logon, pset dbg=1), read right away because the log rotates every 4 s
hshot() { $A shell "su -c 'cd /data/bbklog/camera_log && rm -f cam_log_2026_*; : > cam_log_0.txt'"; hrshot "$@"; clog | cut -c1-190; }
# pmode <label> : which mode is open, from the labels on screen
pmode() { local u; u=$(ui); echo "$1: $(echo "$u" | grep -qE 'Switch to Pro Video' && echo 'Pro photo'; echo "$u" | grep -qE 'Switch to Pro Photo' && echo 'Pro video'; echo "$u" | grep -oE '\|[A-Za-z]+Mode\|' | tr -d '|' | paste -sd' ') $(echo "$u" | grep -oiE 'switch to (front|rear)[a-z ]*' | head -1)"; }
# intent <label> <am start arguments> : closes the camera, opens it that way
intent() { local l=$1; shift; $A shell "am force-stop com.android.camera; sleep 0.8; am start $* 2>&1 | grep -iE 'error|warn'; sleep 3.5"; pmode "$l"; }
# shvid <label> [secs] : records the screen while taking one photo, dark stretches of the preview as in swvid. The photo is added to mine.txt, not copied to the PC
shvid() { local f; $A shell "ls /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1; $G rm -f /data/local/tmp/sw.mp4; (screenrecord --bit-rate 12000000 --time-limit 12 /data/local/tmp/sw.mp4 &) ; sleep 2; t 540 1987; sleep ${2:-4}; killall -2 screenrecord; sleep 1"
 $A pull /data/local/tmp/sw.mp4 x200u-camera-mod/bitdepth/sw/$1.mp4 >/dev/null; $A shell "rm -f /data/local/tmp/sw.mp4"; for f in $($A shell 'ls /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -' | tr -d '\r'); do echo "sh_$1 $f" >> x200u-camera-mod/bitdepth/mine.txt; echo "   $f"; done; swrep $1; }
