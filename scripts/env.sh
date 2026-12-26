# source from anywhere: phone helpers, working directory = the folder that holds x200u-camera-mod and rawr-x200u (which has the tools)
cd "$(dirname "${BASH_SOURCE[0]}")/../.."; export MSYS_NO_PATHCONV=1; . x200u-camera-mod/scripts/depth_lib.sh; . x200u-camera-mod/scripts/lab.sh
root() { $A shell "su -c '$1'"; }
km() { root 'dmesg | grep handle_res_info | tail -1' | grep -oE "res index.*" | cut -c1-150; }
