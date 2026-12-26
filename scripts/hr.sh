# source after lab.sh. High Resolution photos in Pro photo.
# hron / hroff: resolution menu. hrshot <label> <zoom x>: select the lens, take one photo, pull the files as bitdepth/hr/<label>.{jpg,dng}, print sensor modes seen and new crash records
hron() { $A shell "$G t 540 171; sleep 1.3; t 782 437; sleep 2"; km; }
hroff() { $A shell "$G t 540 171; sleep 1.3; t 296 437; sleep 2"; km; }
hrshot() { mkdir -p x200u-camera-mod/bitdepth/hr; tap $2 1540 1.8; $A shell "su -c 'ls /data/tombstones | sort > /data/local/tmp/ts1; ls -t /data/tombstones | head -1 > /data/local/tmp/ts1n; dmesg -c > /dev/null'; ls /sdcard/DCIM/Camera | sort > /data/local/tmp/ls1; $G t 540 1987; sleep ${3:-5}"
 echo "$1 modes: $($A shell "su -c dmesg" | grep -oE "res index: [0-9]+, width: [0-9]+, height: [0-9]+" | sort | uniq -c | tr -s ' \n' ' ;') last crash $($A shell "su -c 'ls -t /data/tombstones | head -1'") was $($A shell 'cat /data/local/tmp/ts1n')" | tr -d '\r'
 local f; for f in $($A shell 'ls /sdcard/DCIM/Camera | sort | comm -13 /data/local/tmp/ls1 -' | tr -d '\r'); do echo "hr_$1 $f" >> x200u-camera-mod/bitdepth/mine.txt; [ -n "$NOPULL" ] || $A pull /sdcard/DCIM/Camera/$f x200u-camera-mod/bitdepth/hr/$1.${f##*.} >/dev/null 2>&1; echo "   $f"; done; }
# ui: name and centre of every labelled item on screen. pick <x> <y> <regex>: open the menu at x,y and tap the item whose description or text matches (taps nothing if there is none)
ui() { $A shell "uiautomator dump /data/local/tmp/ui.xml >/dev/null 2>&1; cat /data/local/tmp/ui.xml" | tr '>' '\n' | sed -nE 's/.* text="([^"]*)".* content-desc="([^"]*)".* bounds="\[([0-9]+),([0-9]+)\]\[([0-9]+),([0-9]+)\]".*/\1|\2|\3 \4 \5 \6/p' | awk -F'|' '$1$2!=""{split($3,b," "); printf "%s|%s|%d %d\n",$1,$2,(b[1]+b[3])/2,(b[2]+b[4])/2}'; }
pick() { $A shell "$G t $1 $2; sleep 1.2"; local p; p=$(ui | grep -E "$3" | head -1); [ -n "$p" ] && { $A shell "$G t ${p##*|}; sleep 1.5"; echo "picked $p"; } || echo "no item $3"; }
# dial iso|s <value> : turns the ISO or shutter dial in Pro photo to that value (shutter as 1/30 or 2, in the app's steps). dial iso|s auto : back to automatic
dial() { local x n v w d i; [ $1 = iso ] && { x=270; n=ISO; } || { x=450; n="Shutter speed"; }; $A shell "$G t $x 1680; sleep 1"; if [ $2 = auto ]; then $A shell "$G t 88 1503; sleep 0.8"; ui | grep "|$n.*|$x"; return; fi
 val() { awk -v v="$1" 'BEGIN{n=split(v,a,"/"); print (n>1? a[1]/a[2] : v+0)}'; }
 for i in 1 2 3 4 5 6 7 8; do v=$(ui | grep -E "\|$n[0-9/.]+\|$x" | sed -E "s/^[^|]*\|$n([0-9\/.]+)\|.*/\1/"); [ "$v" = "$2" ] && break
  d=$(awk -v a=$(val $v) -v b=$(val $2) 'BEGIN{d=log(b/a)/log(2)*3*22; if(d>420)d=420; if(d<-420)d=-420; if(d>0&&d<22)d=22; if(d<0&&d>-22)d=-22; printf "%d",d}'); $A shell "input swipe 540 1500 $((540-d)) 1500 500; sleep 0.8"; done; echo "$n = $v"; $A shell "$G t $x 1680; sleep 0.6"; }
# tab <Photo|Video|Pro|More> : opens that mode (the tabs move after each switch, so the place is looked up). sw : the button beside the shutter (Pro photo <-> Pro video, elsewhere front camera)
tab() { local p; p=$(ui | grep -E "^\|$1Mode\|" | head -1); [ -n "$p" ] && $A shell "$G t ${p##*|}; sleep 2.5" || echo "no tab $1"; }
sw() { local p; p=$(ui | grep -E "Switch to Pro" | head -1); [ -n "$p" ] && { $A shell "$G t ${p##*|}; sleep 3"; echo "$p"; } || echo "no Pro switch"; }
