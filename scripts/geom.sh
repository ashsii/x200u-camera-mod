# geom.sh <reference> <video>... : runs geom.py with its libraries
cd "$(dirname "${BASH_SOURCE[0]}")/.."; ../rawr-x200u/.rawr-tools/uv/uv.exe run -q --no-project --with opencv-python-headless --with tifffile --with numpy --with imagecodecs python -I scripts/geom.py "$@"
