# iqflags.sh <label> : record ~3 s with the current settings and print which image processing stages the driver enabled (needs driver logging on, see WORKLOG).
# IPE0 = preview, IPE2 = recorded file with LOG on; with LOG off IPE0 feeds both. Saves the log to bitdepth/pro/log_<label>.txt (~380 MB, delete it afterwards).
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; [ "$(front)" = 1 ] || { echo "camera not in front"; exit 1; }
$A shell "ls /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1"; tap 540 2122 2.5; km; tap 540 2122 2
for f in $($A shell 'ls /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -' | tr -d '\r'); do echo "$1 $f" | tee -a x200u-camera-mod/bitdepth/mine.txt; $A pull /sdcard/DCIM/Camera/$f x200u-camera-mod/bitdepth/ >/dev/null; done
$A exec-out "su -c 'cd /data/bbklog/camera_log; for z in \$(ls -t *.zip 2>/dev/null | head -5 | tac); do unzip -p \$z; done; cat cam_log_0.txt'" > $P/log_$1.txt
LC_ALL=C grep -aF "FillStripingParams()" $P/log_$1.txt | LC_ALL=C grep -aF ipehwengine | sed -E 's/.*node ([A-Za-z0-9_]+),rt 1 (blob.*)request [0-9]+/\1 \2/' | sort | uniq -c
LC_ALL=C grep -aoE "nodes: PipelineRaw.*" $P/log_$1.txt | sort | uniq -c
