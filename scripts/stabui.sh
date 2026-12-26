# source after lab.sh. The two stabilisation switches on the Pro features page, tapped as a user would.
# propage: open the page from the viewfinder; proclose: back to the viewfinder (exactly two taps, a third one toggles the flash)
propage() { tap 1008 171 1.3; go "More settings" 1.4; go "Pro features" 1.2; }
proclose() { $A shell "$G for i in 1 2; do t 66 131; sleep 0.9; done"; sleep ${1:-2}; }
# press optical|digital : tap this switch on the open page
press() { local q; case $1 in optical) q="Optical stabilization";; digital) q="Digital stabilization";; esac; q=$(ui "^$q\|" | head -1 | awk '{print $NF}'); [ -n "$q" ] || { echo "row not found: $1"; return 1; }; tap 940 $q ${2:-1.2}; }
# saved: what the app has stored for the two switches (optical missing = never set = on)
saved() { $A shell "su -c 'cat /data/data/com.android.camera/shared_prefs/x200u_camera_mod_iq.xml /data/data/com.android.camera/shared_prefs/com.android.camera_global.xml'" | tr -d '\r' | grep -oE 'name="optical">[01]|pref_video_advanced_eis&quot;:&quot;[^&]*' | sed 's/name="optical">/optical=/; s/pref_video_advanced_eis&quot;:&quot;/digital=/' | tr '\n' ' '; echo; }
