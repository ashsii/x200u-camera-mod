#!/system/bin/sh
# x200u-camera-mod. Usage: mount.sh on|off|status [app|driver|audio|all]   (temporary: a reboot also restores stock)
# audio: the sound file for Pro video, made here from the phone's own by audio/audio.sh, which then watches for changed settings. Camera services keep running.
# targets.txt lines: <app|driver|audio> <file under this folder> <target path> <stock sha256> <selinux label>
D=/data/adb/x200u-camera-mod; L=$D/targets.txt; WHAT=${2:-all}
[ "$(readlink /proc/self/ns/mnt)" = "$(readlink /proc/1/ns/mnt)" ] || { echo "not in the global mount namespace"; exit 3; }
mounted() { grep -q " $1 " /proc/1/mountinfo; }
pick() { [ "$WHAT" = all ] || [ "$WHAT" = "$1" ]; }
undo() { pick audio && [ -f $D/audio/audio.sh ] && sh $D/audio/audio.sh stop; while read -r k f t s l; do pick "$k" || continue; n=0; while mounted "$t" && [ $n -lt 9 ]; do umount "$t" 2>/dev/null || umount -l "$t"; n=$((n+1)); done; done < $L; }
# read dumpsys to the end: closing its pipe early (grep -q, head) kills the camera provider with SIGPIPE
restart() { am force-stop com.android.camera; case "$WHAT" in app|audio) return;; esac
  killall -9 vendor.qti.camera.provider-service_64 vivocameraserver cameraserver 2>/dev/null
  n=0; until dumpsys media.camera 2>/dev/null | grep -E "vendor_qti.*static info: ([5-9]|1[0-9]) devices" >/dev/null || [ $n -ge 30 ]; do sleep 1; n=$((n+1)); done; sleep 2; echo "camera services ready after ${n}s"; }
case "$1" in
on)
  undo
  while read -r k f t s l; do pick "$k" || continue
    [ "$(sha256sum < "$t" | cut -d' ' -f1)" = "$s" ] || { echo "stock file differs, refusing: $t"; restart; exit 1; }
    [ "$k" = audio ] && { chmod 755 $D/audio/audio.sh; cp "$t" "$D/${f%.txt}.stock.txt"; cp "$t" "$D/$f"; }
    [ -s "$D/$f" ] || { echo "missing $f"; exit 1; }
  done < $L
  while read -r k f t s l; do pick "$k" || continue
    chown 0:0 "$D/$f"; chmod 644 "$D/$f"; chcon "$l" "$D/$f" && mount --bind "$D/$f" "$t" || { echo "mount failed, undoing: $t"; undo; restart; exit 1; }
  done < $L
  pick audio && sh $D/audio/audio.sh watch
  restart; echo "MOUNTED $WHAT" ;;
off) undo; restart; echo "STOCK RESTORED $WHAT" ;;
*) while read -r k f t s l; do mounted "$t" && echo "patched $t" || echo "stock   $t"; done < $L ;;
esac
