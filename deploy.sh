# deploy.sh : copy mount.sh, targets.txt and the patched files to the phone (does not mount)
# new files replace old ones by rename, so a running app or service never sees a half-written file
cd "$(dirname "${BASH_SOURCE[0]}")"; export MSYS_NO_PATHCONV=1; A=../rawr-x200u/.rawr-tools/platform-tools/adb.exe; T=/data/local/tmp/x200u-camera-mod
$A shell "rm -rf $T; mkdir -p $T"; $A push mount.sh targets.txt driver/audio $T/ >/dev/null; [ -d driver/stage ] && $A push driver/stage $T/vendor 2>&1 | tail -1
[ "$1" = app ] && $A push vivocamera-13.0.55.17/VivoCamera-x200u-camera-mod.apk $T/VivoCamera.apk 2>&1 | tail -1
$A shell "su -c 'am force-stop com.android.camera; D=/data/adb/x200u-camera-mod; rm -rf \$D.new; mkdir -p \$D \$D.new && cp -r $T/* \$D.new/ && cd \$D.new && for f in \$(find . -type f); do mkdir -p \$D/\$(dirname \$f); mv -f \$f \$D/\$f; done; cd /; chmod 755 \$D/audio/audio.sh; rm -rf \$D.new $T && ls /data/adb/x200u-camera-mod /data/adb/x200u-camera-mod/vendor'"
