cd "$(dirname "$0")/../.."; rawr-x200u/.rawr-tools/uv/uv.exe run --no-project --with pyelftools --with capstone --with numpy python -I x200u-camera-mod/scripts/dis.py "$@" </dev/null
