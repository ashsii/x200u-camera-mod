# matrix.sh <"res fps lens still"...> : res = 1080|4k|8k, fps, lens = 14|35|85. Pro video, records each combination.
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
declare -A R=([1080]=222 [4k]=540 [8k]=858) F=([24]=130 [25]=266 [30]=402 [50]=538 [60]=674) Z=([14]=417 [35]=540 [85]=663)
last=""
for c in "$@"; do set -- $c
 [ "$last" = "$1$2" ] || $A shell "$G t 765 163; sleep 0.8; t ${R[$1]} 387; sleep 0.8; t ${F[$2]} 509; sleep 0.8; t 540 1100; sleep 1.3" || exit 9; last="$1$2"
 tap ${Z[$3]} 1797 1.3 || exit 9; bash x200u-camera-mod/scripts/vid.sh "$1p$2_$3" $4 971 2122 2>&1 | grep -v "^$" | sed 's/capability: //g'
done; echo "front $(front)"
