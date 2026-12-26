# builds the 50 MP two-frame patches from the stock files in driver/work. Usage (from the folder above x200u-camera-mod): bash x200u-camera-mod/driver/hdr50/build.sh [vas aec merge restore]
D=x200u-camera-mod/driver; U="rawr-x200u/.rawr-tools/uv/uv.exe run -q --no-project --with pyelftools --with keystone-engine --with capstone --with ziglang python -I"; O=$D/work/hdr; mkdir -p $O
inj() { $U $D/hdr50/inject.py "$@"; }
for w in ${*:-vas aec merge restore}; do case $w in
vas) inj $D/work/vas/libvivo.vas.adapter.vcf.so $O/libvivo.vas.adapter.vcf.so 1e06fbed4e3e1406 $D/hdr50/vas.c prop=0x12ee00 hook:0xf61a4:plan:keep;;
aec) inj $D/work/iq/camera.qcom.so $O/camera.qcom.so 89dd3d55a4991809 $D/hdr50/aec.c prop=0x91f2a0 state=0xa70fc0 alog=0x91fb58 hook:0x38d29c:shot:keep hook:0x336e34:sensor:keep;;
merge) inj $D/work/vcf/libvcf_session.so $O/libvcf_session.so 31a93a656e0367a5 $D/hdr50/merge.c prop=0x2f4170 vlog=0x2f2fb8 hook:0x1d31f4:merge:keep;;
restore) inj $D/work/vcf/libvcf_features.so $O/libvcf_features.so 9d6f5091f6806637 $D/hdr50/restore.c prop=0xb4780 vlog=0xb4738 state=0xc2ec0 hook:0x43f88:copy:call hook:0x44240:restore:keep;;
esac; done
