#!/system/bin/sh
# x200u-camera-mod: puts the sound settings of the camera app into the phone's tuning file for Pro video. Started by mount.sh as root.
# audio.sh watch : apply now, then again whenever the app saves new settings (sleeps in between, inotifyd). audio.sh stop. audio.sh apply.
# ID7.txt is bind-mounted over /vendor/etc/lvacfs_params/4mic/ID7_AC16_CameraPro.txt, so it is rewritten in place. audioserver reads it at the start of each recording.
# Only the names listed below with a whole number are taken from the app's file, everything else is ignored.
D=/data/adb/x200u-camera-mod; F=$D/audio/ID7.txt; S=$D/audio/ID7.stock.txt; P=/data/data/com.android.camera/files/x200u_audio; PID=$D/audio/watch.pid
apply() {
  [ -s "$S" ] || { echo "no stock file"; return 1; }
  I=$P/params; [ -f "$I" ] && [ ! -L "$I" ] || I=/dev/null
  awk 'FNR == 1 { file++ }
    file == 1 && FILENAME != stock { if (NF == 2 && $2 ~ /^-?[0-9][0-9]?[0-9]?[0-9]?[0-9]?$/ && $1 ~ /^LVAC_(LVAC_WNS_OperatingMode|LVAC_OutputGain_Gain|LVEQNB_BandDefinition_LVEQNB_BAND_[05789]_(OperatingMode|FilterType|Gain|Frequency|QFactor))$/) v[$1] = $2; next }
    { n = $3; sub(/\r$/, "", n); if ($2 == "//" && n in v) sub(/^-?[0-9]+/, v[n]); print }' stock="$S" "$I" "$S" > "$F.new"
  [ "$(wc -l < "$F.new")" = "$(wc -l < "$S")" ] || { echo "bad result, kept the old file"; rm -f "$F.new"; return 1; }
  cmp -s "$F.new" "$F" || cat "$F.new" > "$F"; rm -f "$F.new"
}
stop() { [ -f $PID ] && for p in $(cat $PID); do tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -q "x200u-camera-mod/audio" && kill $p; done; rm -f $PID; }
case "$1" in
watch) stop; mkdir -p $P; chown $(stat -c %u:%g /data/data/com.android.camera/files) $P; chcon $(ls -dZ /data/data/com.android.camera/files | cut -d' ' -f1) $P; chmod 700 $P
  apply; setsid inotifyd $D/audio/audio.sh $P:y < /dev/null > /dev/null 2>&1 & echo $! > $PID ;;
stop) stop ;;
apply|y) apply ;;
esac
