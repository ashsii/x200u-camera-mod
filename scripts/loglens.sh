# loglens.sh <label> <zoom x>... : in Pro video, print the gains per lens from the driver log (needs logging on). Leaves the app in Pro photo.
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; L=$1; shift; start 3.5; tap 972 2007 3
for z in "$@"; do tap $z 1540 2.2; [ $z = $1 ] && snap ll_$L; echo "== $L zoom $z: $(km)"; $A exec-out "su -c 'tail -c 9000000 $DL'" > $P/ll_${L}_$z.log
for k in "AEC:ApplyGains" "AppliedGainsToAlgo" analogRegisterGain Cal_output printFrameControl; do LC_ALL=C grep -aF "$k" $P/ll_${L}_$z.log | tail -1 | grep -oE "(\[Long: [0-9.]+, [0-9]+)|(Sensor\[[0-9]\] AppliedGains.*)|(HP9 frameLen.*)|(ARealGain.{0,150})|(exifISO.{0,150})|(compenADRCGain [0-9.]+)"; done; done
tap 972 2007 2
