# source after env.sh and probe.sh. expw <mode> <changes...> : experimental 14 mm sensor file; exp35 the same for 35 mm; expoff : normal files back
MB=/data/adb/x200u-camera-mod/vendor/camera; X=x200u-camera-mod/driver
pyi() { rawr-x200u/.rawr-tools/uv/uv.exe run -q --no-project python -I "$@"; }
provider() { $A shell "am force-stop com.android.camera; su -c 'killall -9 vendor.qti.camera.provider-service_64 vivocameraserver cameraserver'; sleep 1"; }
swapin() { for f in "$@"; do [ $(stat -c %s "$f" 2>/dev/null || echo 0) -gt 40000 ] || { echo "MISSING $f"; return 1; }; n=$(basename "$f"); $A push "$f" /data/local/tmp/camprobe/x.bin >/dev/null
  $A shell "su -c 'cat /data/local/tmp/camprobe/x.bin > $MB/$n; sha256sum /vendor/lib64/camera/$n'" | grep -q "$(sha256sum "$f" | cut -c1-64)" || { echo "COPY FAILED $n"; return 1; }; done; }
_exp() { l=$1; shift; mkdir -p $X/work/exp; for n in $l; do f=com.qti.sensormodule.pd2454_$n.bin; pyi $X/exp_regs.py $X/stage/camera/$f $X/work/exp/$f "$@" > $X/work/exp/$n.log || { cat $X/work/exp/$n.log; return 1; }; swapin $X/work/exp/$f || return 1; done; cat $X/work/exp/${l%% *}.log; provider; }
expw() { _exp "imx06c_wide imx06c_wide_cnc" "$@"; }
exp35() { _exp "imx06c" "$@"; }
LASTT=$(root "ls -t /data/tombstones | head -1")
# slots <base mode> <slot> <changes> [-- <slot> <changes>]... : load many 14 mm variants with one driver restart
slots() { expw "$@" | grep -v pushed; [ ${PIPESTATUS[0]} = 0 ] || return 1; sleep 9; [ $(root 'ls -t /data/tombstones | head -1') = "$LASTT" ] || { echo "DRIVER CRASHED, normal files back"; expoff | grep -v pushed; LASTT=$(root 'ls -t /data/tombstones | head -1'); return 1; }; PL=3 probe warm 4 11 8192 6144 yw=0 | grep -E "^image|FAILED|error" | cut -c1-120; }
# try2 <name> <slot> [more probe options] : one 50 MP frame from a slot, second attempt if the first gives nothing
try2() { n=$1; m=$2; shift 2; for i in 1; do r=$(PL=3 probe $n 4 $m ${W:-8192} ${H:-6144} iso=${ISO:-3200} ms=${MS:-40} yw=0 skip=6 wait=3000 $*); echo "$r" | grep -q "^image" && break; done; echo "== $n slot $m"; echo "$r"; }
expoff() { for n in imx06c imx06c_wide; do swapin $X/stage/camera/com.qti.sensor.$n.so && echo "normal library back: $n"; done; for n in imx06c imx06c_wide imx06c_wide_cnc; do swapin $X/stage/camera/com.qti.sensormodule.pd2454_$n.bin && echo "normal file back: $n"; done; provider; }
# batch <changes for every slot> , then stdin lines "<label> <changes>": loads up to 10 variants into the slots that work and prints one line each
GOOD="1 2 3 4 6 8 15 17 21 30"
batch() { com="$*"; L=""; set -- $GOOD; n=0; : > $X/work/exp/batch.txt; while read -r lab ch; do [ -n "$lab" ] || continue; L="$L -- $1 $com $ch"; echo "$1 $lab $ch" >> $X/work/exp/batch.txt; shift; done
  slots ${BASE:-4} ${L# -- } > $X/work/exp/slots.txt || { grep -vE "^slot|pushed" $X/work/exp/slots.txt; echo "NOT LOADED"; return 1; }; while read -r m lab ch <&3; do echo "$lab [$ch]: $(try2 $lab $m wait=2500 < /dev/null | grep -E "^image|FAILED|error [fd]" | sed -E 's/image [0-9x]+ stride [0-9]+ //' | cut -c1-${WID:-170} | tr '\n' '|')"; done 3< $X/work/exp/batch.txt; root 'ls -t /data/tombstones | head -1'; }
# csid <slot> [probe options] : what the sensor sends in this slot, as the receiver sees it (needs debugfs on /data/local/tmp/camprobe/dbg and ife_csid_debug = 0x2f3)
csid() { m=$1; shift; root 'dmesg -c > /dev/null'; r=$(PL=3 probe csid 4 $m ${W:-8192} ${H:-6144} iso=3200 ms=${MS:-40} yw=0 wait=1500 $* | grep -E "^image|^frames|FAILED|down" | cut -c1-135 | tr '\n' '|'); root dmesg > $X/work/exp/csid.txt; echo "slot $m: $r"
  echo "   sent: $(grep -oE 'Virtual Channel: [0-9]+, Data Type: [0-9]+, Word Count: [0-9]+' $X/work/exp/csid.txt | sort | uniq -c | awk '{printf "%s  ", $0}' | tr -s ' ')"
  echo "   errors: $(grep -oE 'Entry CSID.*error [0-9]+|Actual.h: [0-9]+ w: [0-9]+|BUS IRQ status_0: 0x[1-9a-f]+|[A-Z_]*(OVERFLOW|VIOLATION|CORRUPT|TRUNC|UNDERFLOW|MISSING|UNBOUNDED|FIFO)[A-Z_]*' $X/work/exp/csid.txt | sort | uniq -c | sort -rn | head -6 | awk '{printf "%s | ", $0}' | tr -s ' ')"
  echo "   frame starts (ms): $(grep -oE 'IPP INFO_INPUT_SOF timestamp: .[0-9]+:[0-9]+' $X/work/exp/csid.txt | grep -oE '[0-9]+:[0-9]+' | awk -F: '{t=$1*1000+$2/1e6; if(p) printf "%.1f ", t-p; p=t}' | cut -c1-80)"; }
# load <common changes>, then lines "<label> <changes>" : like batch, but only loads the slots
load() { com="$*"; L=""; set -- $GOOD; : > $X/work/exp/batch.txt; while read -r lab ch; do [ -n "$lab" ] || continue; L="$L -- $1 $com $ch"; echo "$1 $lab $ch" >> $X/work/exp/batch.txt; shift; done
  slots ${BASE:-4} ${L# -- } > $X/work/exp/slots.txt || { grep -vE "^slot|pushed" $X/work/exp/slots.txt; echo "NOT LOADED"; return 1; }; cut -c1-150 $X/work/exp/batch.txt; }
# ev : order and time (ms) of frame starts, ends and errors in the last csid run
ev() { pyi x200u-camera-mod/scripts/ev.py $X/work/exp/csid.txt; }
# scan <common>, lines "<label> <changes>": loads and prints for each variant rows measured, streams sent and picture values on one line
scan() { load "$@" > $X/work/exp/scan.txt || { cat $X/work/exp/scan.txt; return 1; }; while read -r m lab ch <&3; do r=$(csid $m wait=1200 $PO < /dev/null); echo "$lab [$ch]: $(echo "$r" | grep -oE 'Actual.h: [0-9]+ w: [0-9]+|image .*|Virtual Channel: [0-9]+, Data Type: [0-9]+' | sed -E 's/Virtual Channel: /VC/; s/, Data Type: /:DT/; s/image [0-9x]+ stride [0-9]+/IMAGE/; s/low4 (.{34}).*/low4 \1/; s/Actual.h: /rows /' | sort -u | tr '\n' ' ') $(ev < /dev/null | grep -oE '[0-9.]+ IPP SOF' | sed -n 2p)"; done 3< $X/work/exp/batch.txt; root 'ls -t /data/tombstones | head -1'; }
