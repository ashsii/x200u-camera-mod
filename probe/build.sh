# build.sh : builds probe.jar (test tool, not part of the mod). Run on the phone as shell:
#   CLASSPATH=/data/local/tmp/camprobe/probe.jar app_process / camprobe.Main cam=4 row=4 w=8192 h=6144 iso=400 ms=20
cd "$(dirname "${BASH_SOURCE[0]}")" && set -e; rm -rf work && mkdir -p work/cls work/stubs
../../rawr-x200u/.rawr-tools/uv/uv.exe run -q --no-project python -I mkstubs.py work/stubs
javac -nowarn --release 11 -d work/cls $(find work/stubs src -name '*.java') 2>&1 | grep -v ^Note || true
java -cp ../re-tools/r8/r8-8.9.35.jar com.android.tools.r8.D8 --release --min-api 33 --classpath work/cls --output work/probe.jar work/cls/camprobe/*.class
ls -la work/probe.jar
