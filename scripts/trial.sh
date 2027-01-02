# source from "vscode Projects" (loads front.sh and hp9.sh). Trial of any of the mod's files on temporary mounts: the installed files are never written.
# trial <dir> : mounts every file in <dir> over its target. <dir> has the layout of the phone folder (VivoCamera.apk, vendor/...), targets and labels come from targets.txt
# trialoff [dir] : puts the installed files back (all files that the trial replaced), compares checksums. Run idle first.
. "$(dirname "${BASH_SOURCE[0]}")/hp9.sh"; TD=/data/adb/x200u-camera-mod/trial; MD=/data/adb/x200u-camera-mod
tline() { awk -v f="$1" '$2==f{print $3, $5}' x200u-camera-mod/targets.txt; }
# tbind <file on the phone> <target> <label> : unmount, label, bind, print the checksum the target has now
tbind() { root "n=0; while grep -q \" $2 \" /proc/1/mountinfo && [ \$n -lt 9 ]; do umount $2 2>/dev/null || umount -l $2; n=\$((n+1)); done; chown 0:0 $1; chmod 644 $1; chcon $3 $1 && mount --bind $1 $2; sha256sum < $2" | grep -oE '^[0-9a-f]{64}'; }
# tfree <target> : only unmount (a file that is new to the mod has no installed copy), print the checksum
tfree() { root "n=0; while grep -q \" $1 \" /proc/1/mountinfo && [ \$n -lt 9 ]; do umount $1 2>/dev/null || umount -l $1; n=\$((n+1)); done; sha256sum < $1" | grep -oE '^[0-9a-f]{64}'; }
trial() { local f t l h n=0; $A shell 'am force-stop com.android.camera'
  for f in $(cd "$1" && find . -type f | sed 's|^\./||'); do read -r t l <<< "$(tline $f)"; [ -n "$t" ] || { echo "NOT A TARGET $f"; return 1; }
    h=$(sha256sum < "$1/$f" | cut -c1-64); $A push "$1/$f" /data/local/tmp/trial.x > /dev/null 2>&1
    root "[ \$(sha256sum < /data/local/tmp/trial.x | cut -c1-64) = $h ] && mkdir -p $TD/$(dirname $f) && rm -f $TD/$f && cp /data/local/tmp/trial.x $TD/$f; rm -f /data/local/tmp/trial.x"
    [ "$(tbind $TD/$f $t $l)" = $h ] || { echo "MOUNT FAILED $f"; return 1; }; n=$((n+1)); done; echo "trial files mounted: $n"; provider; }
trialoff() { local f t l a b; $A shell 'am force-stop com.android.camera'
  for f in $(root "cd $TD 2>/dev/null && find . -type f" | tr -d '\r' | sed 's|^\./||'); do read -r t l <<< "$(tline $f)"
    if [ "$(root "[ -f $MD/$f ] && echo yes" | tr -d '\r')" != yes ]; then a=$(tfree $t); b=$(awk -v f="$f" '$2==f{print $4}' x200u-camera-mod/targets.txt); [ -n "$a" ] && [ "$a" = "$b" ] && echo "stock file back: $f ${a:0:8}" || echo "NOT NORMAL $f"; continue; fi
    a=$(tbind $MD/$f $t $l); b=$(root "sha256sum < $MD/$f" | grep -oE '^[0-9a-f]{64}'); [ -n "$a" ] && [ "$a" = "$b" ] && echo "installed file back: $f ${a:0:8}" || echo "NOT NORMAL $f"; done
  provider; echo "trial mounts left: $(root "grep -c /trial/ /proc/1/mountinfo")"; }
