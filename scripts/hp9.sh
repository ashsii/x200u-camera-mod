# source from anywhere (loads front.sh). Experiments with the 85 mm sensor file, on temporary mounts: the mod's own files are never written.
# mk <name> <mode> <line> <frame> [exp_regs.py changes] builds a test file, tv <name> mounts it, opens 85 mm and measures, hvoff puts the normal files back. Run idle first.
# Needs Pro video with LOG at 60 fps, and debugfs on /data/local/tmp/camprobe/dbg (see WORKLOG.md, Kernel measuring).
. "$(dirname "${BASH_SOURCE[0]}")/front.sh" 2>/dev/null; XL=x200u-camera-mod/driver/work/exp/hp9; mkdir -p $XL
F=com.qti.sensormodule.pd2454_s5khp9sp; MB=/data/adb/x200u-camera-mod/vendor/camera; XD=/data/adb/x200u-camera-mod/debug/hp9exp; VC=/vendor/lib64/camera
provider() { $A shell "am force-stop com.android.camera; su -c 'killall -9 vendor.qti.camera.provider-service_64 vivocameraserver cameraserver'; sleep 1"; }
crash() { root 'ls -t /data/tombstones | grep -v pb | head -1'; }
# bindto <source on the phone> <name> : what mount.sh does for one file: unmount, label, bind
bindto() { root "T=$VC/$2; n=0; while grep -q \" $VC/$2 \" /proc/1/mountinfo && [ \$n -lt 9 ]; do umount \$T 2>/dev/null || umount -l \$T; n=\$((n+1)); done; chown 0:0 $1; chmod 644 $1; chcon u:object_r:vendor_file:s0 $1 && mount --bind $1 \$T; sha256sum < \$T" | grep -oE "^[0-9a-f]{64}"; }
# hvoff : the mod's normal files back, restart the camera services, compare checksums
hvoff() { local c; for c in "" _cnc; do [ "$(bindto $MB/$F$c.bin $F$c.bin)" = "$(sha256sum < x200u-camera-mod/driver/stage/camera/$F$c.bin | cut -c1-64)" ] && echo "normal $F$c.bin" || echo "NOT NORMAL $F$c.bin"; done; provider; root "grep -c hp9exp /proc/1/mountinfo"; }
# hv <dir> : mount the two 85 mm files of this folder in place of the normal ones, restart the camera services, open the camera
hv() { local c f h; root "mkdir -p $XD"; for c in "" _cnc; do f=$F$c.bin; [ -s "$1/$f" ] || { echo "MISSING $f"; return 1; }; h=$(sha256sum < "$1/$f" | cut -c1-64); $A push "$1/$f" /data/local/tmp/hp9x.bin >/dev/null 2>&1
  root "[ \$(sha256sum < /data/local/tmp/hp9x.bin | cut -c1-64) = $h ] && rm -f $XD/$f && cp /data/local/tmp/hp9x.bin $XD/$f"; [ "$(bindto $XD/$f $f)" = $h ] || { echo "MOUNT FAILED $f"; return 1; }; done
 provider; sleep 2; start ${2:-4} 2>/dev/null; km; }
# act <label> : 0.5 s of receiver messages, frame period, active time and gap
act() { [ "$(front)" = 1 ] || { echo "camera not in front"; return 1; }; root 'D=/data/local/tmp/camprobe/dbg/camera/ife/ife_csid_debug; dmesg -c > /dev/null; echo 755 > $D; sleep 0.6; echo 0 > $D; dmesg' > "$XL/act_$1.txt"; python -I x200u-camera-mod/scripts/rowtime.py "$XL/act_$1.txt" | tail -n +2; grep -oiE '[A-Z_]*(OVERFLOW|VIOLATION|CORRUPT|TRUNC|UNBOUNDED)[A-Z_]*' "$XL/act_$1.txt" | sort | uniq -c; }
# l85 : 3.7x button, checked with the sensor
l85() { $A shell "$G t 696 1797; sleep 2"; km; }
# tv <dir> : test files in, 85 mm, row time and gap
tv() { echo "== $1"; hv "$XL/$1" 3 > /dev/null; l85 && act $1; crash; }
mk () 
{ 
    mkdir -p "$XL/$1";
    for c in "" _cnc;
    do
        python -I x200u-camera-mod/driver/exp_hp9.py x200u-camera-mod/driver/stage/camera/$F$c.bin "$XL/$1/$F$c.bin" x200u-camera-mod/driver/exp_regs.py "${@:2}" > "$XL/$1/log.txt" || { 
            cat "$XL/$1/log.txt";
            return 1
        };
    done;
    tail -1 "$XL/$1/log.txt"
}
# idle : seconds since the phone was last touched
idle() { $A shell 'dumpsys power > /data/local/tmp/dc.txt; grep -oE "mLastUserActivityTime\(excludingAttention\)=[0-9]+" /data/local/tmp/dc.txt | cut -d= -f2; su -c "dmesg | tail -1"' | tr -d '\r' | awk 'NR==1{a=$1} NR==2{match($0,/[0-9]+\.[0-9]+/); print int(substr($0,RSTART,RLENGTH)-a/1000)}'; }
