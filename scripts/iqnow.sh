# phone side (push to /data/local/tmp, run as root): what the driver did with each switchable step in the last seconds. Needs driver logging.
# IPE lines: counts of on/off per step over the last frames; OFE lines: RAW filter (ABFBincorr) and vignette (LSC), status 0 = off
L=/data/bbklog/camera_log/cam_log_0.txt; T=/data/local/tmp/t.txt; echo "switches $(getprop debug.x200u-camera-mod.iq)"
sleep 1.5; tail -c 9000000 $L > $T
grep -aF "FillStripingParams()" $T | grep -aF ipehwengine | tail -60 | grep -aoE "node [A-Za-z0-9_]+,|(anr|tf|hnr|asf34/35) *[:=]? *[^a-z]*" | tr -d '\n' | sed 's/node/\n&/g' | sort | uniq -c
grep -a "final module enable" $T | grep -aE "OFE3.*(ABFBincorr|LSC)" | tail -40 | grep -aoE "Module \[[A-Za-z0-9_]+\]|status.*" | paste - - | sort | uniq -c
rm $T
