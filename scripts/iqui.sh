# iqui.sh <digits> : set the LOG switches through the app's own settings page (1 = step off), like a user would, then go back to the viewfinder.
# Pro video must be open. Finds the switches by their label, reads the saved value first and only taps the ones that differ.
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"; W=$1; L=("RAW noise filter" "Noise reduction within frames" "Noise reduction across frames" "Extra noise reduction" "Sharpening" "Vignette correction" "Distortion correction")
saved() { local s=$($A shell "su -c 'grep -o \">[01]*<\" /data/data/com.android.camera/shared_prefs/x200u_camera_mod_iq.xml 2>/dev/null'" | tr -dc 01); echo ${s:-0000000}; }
at() { ui "^$1\\|" | head -1 | awk '{print $(NF-1), $NF}'; }
[ "$(front)" = 1 ] || { echo "camera not in front"; exit 1; }
tap 540 1000 0.6; tap 1008 171 1.2; p=$(at "More settings"); [ -n "$p" ] || { tap 1008 171 1.2; p=$(at "More settings"); }; [ -n "$p" ] || { echo "no settings menu"; exit 1; }
tap $p 1.5; p=$(at "Pro features"); [ -n "$p" ] || { echo "no Pro features"; exit 1; }; tap $p 1.2
$A shell "$G dumpsys window | grep mCurrentFocus | grep -q com.android.camera/ && input swipe 540 2000 540 500 400; sleep 1"; U=$(ui '\|'); S=$(saved)
for i in 0 1 2 3 4 5 6; do [ "${S:$i:1}" = "${W:$i:1}" ] && continue; y=$(grep "^${L[$i]}|" <<< "$U" | awk '{print $NF}'); tap 940 $((y+20)) 0.5; done
echo "saved $(saved)"; $A shell "$G for i in 1 2; do t 66 131; sleep 0.9; done"; sleep 1.5; [ "$(front)" = 1 ] && echo "property $($A shell getprop debug.x200u-camera-mod.iq)"
