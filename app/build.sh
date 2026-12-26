# build.sh : rebuild VivoCamera-x200u-camera-mod.apk from the stock APK (about 1.5 minutes)
cd "$(dirname "${BASH_SOURCE[0]}")/.." && set -e; V=vivocamera-13.0.55.17; PY="../rawr-x200u/.rawr-tools/uv/uv.exe run --no-project python -I"; W=app/work
rm -rf $W && mkdir -p $W/cls $W/dex && cp -r $V/smali-classes2.dex $W/c2
javac -nowarn --release 11 -d $W/cls $(find app/stubs app/src -name '*.java') || { echo 'JAVA ERRORS, no app built'; exit 1; }
java -cp re-tools/r8/r8-8.9.35.jar com.android.tools.r8.D8 --release --min-api 29 --classpath $W/cls --output $W/dex $W/cls/x200ucameramod/*.class 2>&1 | grep -iE "error" && exit 1
$PY patch.py $V/VivoCamera.apk $W/opengate.apk | tail -1
$PY -c "import sys, zipfile; z = zipfile.ZipFile(sys.argv[2], 'w'); z.writestr('classes.dex', zipfile.ZipFile(sys.argv[1]).read('classes3.dex')); z.close()" $W/opengate.apk $W/c3in.apk
rm -f $W/opengate.apk; java -jar re-tools/apktool/apktool.jar d -f -o $W/c3 $W/c3in.apk > /dev/null
$PY app/build.py $W $V/VivoCamera.apk $V/VivoCamera-x200u-camera-mod.apk
sha256sum $V/VivoCamera-x200u-camera-mod.apk
