# builds the front camera's RAW copy into the stock libvcf_features.so. Usage (from the folder above x200u-camera-mod): bash x200u-camera-mod/driver/front/build.sh
D=x200u-camera-mod/driver; U="rawr-x200u/.rawr-tools/uv/uv.exe run -q --no-project --with pyelftools --with keystone-engine --with capstone --with ziglang python -I"
$U $D/hdr50/inject.py $D/work/vcf/libvcf_features.so $D/stage/libvcf_features.so 9d6f5091f6806637 $D/front/copy.c prop=0xb4780 vlog=0xb4738 mem_new=0xb4600 mem_free=0xb45d0 state=0xc2ec0 hook:0x43f88:copy:call hook:0x44240:done:keep
