# source after lab.sh, hr.sh and fmt.sh. Red border while recording.
# bshot <label> [seconds] [phone commands while recording]: records a clip in the open video mode with screenshots before, during and after, prints the border's log lines, pulls the clip as bitdepth/<label>.mp4
bshot() { local f; $A shell "logcat -c; ls /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1; $G screencap -p /data/local/tmp/s0.png; t 540 2122; sleep ${2:-2}; ${3:-:}; screencap -p /data/local/tmp/s1.png; t 540 2122; sleep 1.8; screencap -p /data/local/tmp/s.png"; local i; for i in s0:b s1:r s:a; do $A pull /data/local/tmp/${i%:*}.png $P/$1_${i#*:}.png >/dev/null; done
 for f in $($A shell 'ls /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -' | tr -d '\r'); do echo "$1 $f" | tee -a x200u-camera-mod/bitdepth/mine.txt; [ -n "$NOPULL" ] || $A pull /sdcard/DCIM/Camera/$f x200u-camera-mod/bitdepth/$1.mp4 >/dev/null; done; blog
 ffmpeg -v error -y -i $P/$1_b.png -i $P/$1_r.png -i $P/$1_a.png -filter_complex "[0]scale=420:-1[a];[1]scale=420:-1[b];[2]scale=420:-1[c];[a][b][c]hstack=3" x200u-camera-mod/bitdepth/green/$1.png; }
# blog: the border's log lines and crashes since the last logcat -c
blog() { root 'logcat -d -s x200u-camera-mod:* AndroidRuntime:E' | grep -iE "border|AndroidRuntime" | cut -c7-190; }
# pv / pp : go to Pro video / Pro photo, if not there already
pv() { ui | grep -q "Switch to Pro Video" && sw; ui | grep -E "Switch to Pro Photo"; }
pp() { ui | grep -q "Switch to Pro Photo" && sw; ui | grep -E "Switch to Pro Video"; }
# profeat : opens the Pro features page. bset : taps the border switch there and goes back to the viewfinder, prints the saved value. Screenshot of the page: green/<label>.png
profeat() { $A shell "$G t 540 1000; sleep 0.6; t 1008 171; sleep 1.4"; local p=$(ui | grep -E "^More settings\|" | head -1); [ -n "$p" ] || { echo "no settings menu"; return 1; }; tap ${p##*|} 1.8; p=$(ui | grep -E "^Pro features\|" | head -1); [ -n "$p" ] || { echo "no Pro features"; return 1; }; tap ${p##*|} 1.3; }
bset() { profeat || return 1; local p=$(ui | grep -E "^Red border" | head -1); echo "$p"; [ -n "$p" ] || return 1; local y=${p##* }; tap 940 $((y+15)) 0.8; [ -n "$1" ] && { snap $1; ffmpeg -v error -y -i $P/$1.png -vf scale=480:-1 x200u-camera-mod/bitdepth/green/$1.png; }; root 'grep -o "border\">[01]" /data/data/com.android.camera/shared_prefs/x200u_camera_mod_iq.xml'; $A shell "$G t 66 131; sleep 0.9; t 66 131; sleep 1.3"; }
