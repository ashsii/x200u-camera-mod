ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd); ADB="$ROOT/rawr-x200u/.rawr-tools/platform-tools/adb.exe"; D="$ROOT/x200u-camera-mod/vivocamera-13.0.55.17"; mkdir -p "$D/clips"
tap() { "$ADB" shell "input tap $1 $2"; sleep "$3"; }
quality() { tap 765 163 1; tap $1 414 1.5; [ -n "$2" ] && tap $2 556 1.5; tap 540 1250 0.8; }   # x of resolution, x of fps
frame() { tap 995 163 1.2; tap $1 329 2; tap 540 1500 1; }                                       # 301=16:9 778=Wide
rec() { # label
  local a b n; a=$("$ADB" shell 'ls /sdcard/DCIM/Camera | sort' | tr -d '\r'); tap 540 2007 4.5; tap 540 2007 2.2
  b=$("$ADB" shell 'ls /sdcard/DCIM/Camera | sort' | tr -d '\r'); n=$(comm -13 <(echo "$a") <(echo "$b") | head -1)
  [ -z "$n" ] && { echo "$1: NO FILE, pid=$("$ADB" shell pidof com.android.camera)"; return; }
  echo "$n" >> "$D"/clips/mine.txt; "$ADB" pull "/sdcard/DCIM/Camera/$n" "$D"/clips/ >/dev/null 2>&1
  echo "$1: $n $(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of csv=p=0 "$D"/clips/$n) maxgap=$(ffprobe -v error -select_streams v:0 -show_entries packet=pts_time -of csv=p=0 "$D"/clips/$n | sort -n | awk -F, 'NR>1&&$1-p>m{m=$1-p}{p=$1}END{printf "%.1fms",m*1000}')"; }
