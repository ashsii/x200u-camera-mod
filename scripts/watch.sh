# watch.sh start|stop|show : read live sensor mode/DCG tags of the open camera (Android's own tag monitor; off after stop)
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd); ADB="$ROOT/rawr-x200u/.rawr-tools/platform-tools/adb.exe"; export MSYS_NO_PATHCONV=1
Q=org.codeaurora.qcamera3; T="$Q.sensor_meta_data.sensor_mode_index,$Q.sensor_meta_data.sensor_mode_info,$Q.bayer_exposure.bitDepth,$Q.sessionParameters.DCGMode,$Q.sessionParameters.EnableHDRDCGMode,$Q.sessionParameters.EnableSHDR,$Q.sessionParameters.HDRMode,$Q.sessionParameters.numHDRexposure,$Q.sessionParameters.HDRModePreference,vivo.control.EnableDCGHDR,vivo.control.forceSensorMode,vivo.control.sensorMode,vivo.control.is_ProRaw_on,vivo.control.is_pro_mode,vivo.preview.sensorMode,vivo.feedback.AlgoRAWHDRMode,android.logicalMultiCamera.activePhysicalId,android.sensor.dynamicWhiteLevel,android.sensor.dynamicBlackLevel,android.control.videoStabilizationMode,org.codeaurora.qcamera3.sessionParameters.EnableAutoHDR,org.quic.camera2.streamconfigs.HDRVideoMode,vivo.feedback.hdrChoosedFrame"
case "$1" in
 start) "$ADB" shell "cmd media.camera watch start -m $T -c com.android.camera" ;;
 stop) "$ADB" shell 'cmd media.camera watch stop' ;;
 show) "$ADB" shell 'cmd media.camera watch dump' ;;
esac
