#!/system/bin/sh
# Usage: mount.sh on|off|status   (temporary: a reboot also restores stock)
T=/system/app/VivoCamera/VivoCamera.apk
D=/data/adb/x200u-camera-mod/VivoCamera.apk
STOCK=3c9dbba1ec676581c5827a6b7a06e0551b1ec5a6a85f2e133a8d3aea7f8593a1
mounted() { grep -q " $T " /proc/1/mountinfo; }
case "$1" in
on)
  mounted && { echo "already mounted"; exit 0; }
  [ "$(sha256sum < $T | cut -d' ' -f1)" = "$STOCK" ] || { echo "stock camera version differs, refusing"; exit 1; }
  am force-stop com.android.camera
  mount --bind $D $T && echo "patched camera mounted" ;;
off)
  am force-stop com.android.camera
  while mounted; do umount $T || umount -l $T || exit 1; done; echo "stock camera restored" ;;
*) mounted && echo mounted || echo stock ;;
esac
