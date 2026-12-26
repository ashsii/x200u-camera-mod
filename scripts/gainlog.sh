# gainlog.sh <label> <zoom x> : reopen the camera with driver logging on, tap the zoom button, log ~3 s, print gains requested, applied and published
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
$A shell "su -c 'getprop persist.sys.camera.log'" | grep -q yes || { $A shell "su -c 'setprop persist.sys.log.ctrl yes; setprop persist.sys.camera.log yes; stop hal_cameralog_default; start hal_cameralog_default'"; svc; }
start 4; tap $2 1530 2.5; snap gl_$1; km; $A shell 'am force-stop com.android.camera; sleep 0.8'; $A exec-out "su -c 'tail -c 30000000 $DL'" > $P/gl_$1.log
for k in "AEC:ApplyGains" "AppliedGainsToAlgo driver" "Cal_input" "Cal_output" "HP9 pVExposureInfo" "HP9 ARealGain" "HP9 " printFrameControl; do LC_ALL=C grep -aF "$k" $P/gl_$1.log | tail -1 | cut -c42-420; done
